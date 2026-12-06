#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Receive prompts one by one; save each and launch run_moss immediately.

Two client-agnostic input transports:

1. stdin (interactive terminals / piped shells):
   python -u receive_prompts.py --batch 1 --total 5 [--session-id ID] [-- --count 1]
   Keep this process open and write one JSON-encoded prompt string followed by a
   newline at a time. Total counts prompts, not images. No prompt body is echoed.

2. file queue (background shells / clients without a PTY, recommended when
   you cannot keep a writable stdin attached to a long-running process):
   python -u receive_prompts.py --batch 1 --total 5 --queue-dir DIR
   The process polls DIR for 1.json, 2.json ...; each file is either a JSON-encoded
   string or raw prompt text. Write to a temp name in DIR and atomically rename to
   N.json. Consumed files move to DIR/done/. Drop an ABORT file to stop early.
"""

import argparse
import json
import os
from pathlib import Path
import queue
import re
import subprocess
import sys
import tempfile
import threading
import time

SKILL_DIR = Path(__file__).resolve().parent.parent
BATCH_DIR = SKILL_DIR / "data" / "prompt_batches"
RUNNER = SKILL_DIR / "scripts" / "run_moss.py"


def say(message):
    print(message, flush=True)


def positive(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def save(path, prompts):
    """Only this receiver writes this batch. Replace atomically for concurrent readers."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                         dir=path.parent, prefix=path.name + ".",
                                         suffix=".tmp", delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(prompts, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def read_input(stream, events):
    # Read raw bytes, not a buffered readline: a waiting daemon must not hold a
    # buffered stdin lock when the process exits after the declared prompt count.
    pending = b""
    try:
        while True:
            chunk = stream.read(4096)
            if not chunk:
                if pending.strip():
                    events.put(("input", pending))
                events.put(("eof", None))
                return
            pending += chunk
            # Raw Windows consoles deliver Enter as CR; pipes normally use LF.
            # JSON string newlines are escaped, so either byte is a safe frame
            # delimiter. Empty frames also absorb the second byte of CRLF.
            while b"\n" in pending or b"\r" in pending:
                line, pending = re.split(br"[\r\n]", pending, maxsplit=1)
                if line.strip():
                    events.put(("input", line))
    except Exception as exc:
        events.put(("input_error", str(exc)))


def watch_child(number, child, events):
    lines = []
    for line in child.stdout:
        line = line.rstrip("\r\n")
        lines.append(line)
        if line.startswith("TASK:"):
            events.put(("task", (number, line)))
    child.stdout.close()
    code = child.wait()
    events.put(("done", (number, code, lines)))


def decode_prompt(raw, strict_json):
    """stdin transport requires one JSON string; queue files also accept raw text."""
    text = raw.decode("utf-8")
    if not strict_json:
        try:
            value = json.loads(text)
        except (json.JSONDecodeError, ValueError):
            # Raw prompt text: normalise Windows CRLF so file-written prompts
            # match what an agent would type in an interactive terminal.
            return text.replace("\r\n", "\n").replace("\r", "\n").strip()
    else:
        value = json.loads(text)
    if not isinstance(value, str) or not value.strip():
        raise ValueError("each prompt must be a non-empty string")
    return value


def watch_queue(queue_dir, total, events):
    """Feed the main loop from numbered files instead of stdin.

    Files must appear in order as 1.json .. total.json. A file is consumed only
    after its size stays identical across two polls, so non-atomic writers are
    tolerated; atomic temp+rename remains recommended. Consumed files move to
    done/. An ABORT marker ends the run with an error.
    """
    done_dir = queue_dir / "done"
    pending_number = 1
    last = None  # (path, size) seen on the previous poll
    while pending_number <= total:
        abort = queue_dir / "ABORT"
        if abort.exists():
            events.put(("input_error", "ABORT marker found in queue dir"))
            return
        path = queue_dir / ("%d.json" % pending_number)
        try:
            stat = path.stat()
        except OSError:
            last = None
            time.sleep(0.2)
            continue
        signature = (path, stat.st_size)
        if last != signature:
            last = signature
            time.sleep(0.2)
            continue
        try:
            raw = path.read_bytes()
        except OSError as exc:
            events.put(("input_error", str(exc)))
            return
        events.put(("input", raw))
        done_dir.mkdir(parents=True, exist_ok=True)
        try:
            path.replace(done_dir / path.name)
        except OSError:
            pass
        pending_number += 1
        last = None
    # All declared prompts arrived; generator completions are tracked separately.
    events.put(("eof", None))


def claim_batch_file(path):
    """Exclusive-create the batch file; reclaim an empty placeholder from a crash.

    An earlier receiver that died before receiving prompt 1 leaves a bare {}.
    Move it aside and take over rather than wedging the batch number. A batch
    containing any saved prompts is never touched.
    """
    try:
        handle = path.open("x", encoding="utf-8", newline="\n")
    except FileExistsError:
        try:
            stale = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            stale = None
        if isinstance(stale, dict) and not stale:
            backup = path.with_name("%s.empty-%d.bak" % (path.name, time.time_ns()))
            try:
                path.replace(backup)
                say("RECLAIMED: empty stale batch moved to %s" % backup)
                handle = path.open("x", encoding="utf-8", newline="\n")
            except OSError as exc:
                raise ValueError("cannot reclaim stale batch %s: %s" % (path, exc))
        else:
            raise ValueError(
                "batch file already exists: %s — pick another --batch number "
                "(only an empty {} placeholder may be reclaimed)" % path)
    handle.write("{}\n")
    handle.close()


def silence_terminal_echo():
    """PTY input should not echo full prompts back into agent context."""
    if not sys.stdin.isatty():
        return lambda: None
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.GetStdHandle.argtypes = [wintypes.DWORD]
        kernel.GetStdHandle.restype = wintypes.HANDLE
        handle = kernel.GetStdHandle(-10 & 0xffffffff)
        mode = wintypes.DWORD()
        if not kernel.GetConsoleMode(handle, ctypes.byref(mode)):
            raise OSError("cannot disable terminal input echo; use piped stdin")
        # Disable cooked line input as well as echo. Windows console line editing
        # can split long pasted JSON at its input buffer limit, injecting CR/LF.
        # read_input already performs newline framing on the raw byte stream.
        if not kernel.SetConsoleMode(handle, mode.value & ~(0x0002 | 0x0004)):
            raise OSError("cannot disable terminal input echo")
        return lambda: kernel.SetConsoleMode(handle, mode.value)
    import termios
    original = termios.tcgetattr(sys.stdin.fileno())
    changed = original[:]
    changed[3] &= ~(termios.ECHO | termios.ECHONL)
    termios.tcsetattr(sys.stdin.fileno(), termios.TCSANOW, changed)
    return lambda: termios.tcsetattr(sys.stdin.fileno(), termios.TCSANOW, original)


def receive(args):
    if not args.session_id or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}", args.session_id):
        raise ValueError("provide --session-id or CODEX_THREAD_ID (letters, digits, _ and - only)")
    extra = args.generator_args
    if extra[:1] == ["--"]:
        extra = extra[1:]
    if any(arg.split("=", 1)[0] in ("--prompt", "--list-lora", "--help", "-h") for arg in extra):
        raise ValueError("generator arguments may only override generation settings")

    # Set up the input transport first; a process that cannot receive input must
    # not create (and then orphan) a batch file.
    queue_dir = Path(args.queue_dir) if args.queue_dir else None
    restore = lambda: None
    if queue_dir is not None:
        queue_dir.mkdir(parents=True, exist_ok=True)
        strict_json = False
    else:
        strict_json = True
        if sys.stdin is None:
            raise ValueError(
                "this process has no stdin (typical of detached/background shells); "
                "rerun with --queue-dir DIR and drop prompt files there instead")
        restore = silence_terminal_echo()
        raw = sys.stdin.buffer.raw

    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    path = BATCH_DIR / ("%s_任务批次%d.json" % (args.session_id, args.batch))
    # Exclusive creation prevents another receiver from owning this same batch;
    # an empty {} from a crashed run is reclaimed inside claim_batch_file.
    claim_batch_file(path)

    children = {}
    active = set()
    prompts = {}
    events = queue.Queue()
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    try:
        if queue_dir is not None:
            threading.Thread(target=watch_queue, args=(queue_dir, args.total, events),
                             daemon=True).start()
        else:
            threading.Thread(target=read_input, args=(raw, events), daemon=True).start()
        say("BATCH: %s" % path)
        if queue_dir is not None:
            say("READY: 0/%d; drop %s/1.json ... %d.json (JSON string or raw text)"
                % (args.total, queue_dir, args.total))
        else:
            say("READY: 0/%d; send one JSON string per line" % args.total)
        while len(prompts) < args.total or active:
            kind, data = events.get()
            if kind == "input":
                if len(prompts) >= args.total:
                    raise ValueError("received more prompts than --total")
                prompt = decode_prompt(data, strict_json)
                number = len(prompts) + 1
                prompts[str(number)] = prompt
                save(path, prompts)
                child = subprocess.Popen(
                    [sys.executable, "-u", str(RUNNER), "--prompt", prompt, *extra],
                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, encoding="utf-8", errors="replace", env=env,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
                )
                children[number] = child
                active.add(number)
                threading.Thread(target=watch_child, args=(number, child, events), daemon=True).start()
                say("RECEIVED: %d/%d; generator started" % (number, args.total))
                if number == args.total:
                    say("SEALED: all prompts received; waiting for remaining images")
            elif kind == "task":
                number, line = data
                say("PROMPT %d %s" % (number, line))
            elif kind == "done":
                number, code, lines = data
                active.remove(number)
                if code or any(line.startswith("ERROR:") for line in lines):
                    say("FAILED: prompt %d" % number)
                    for line in lines:
                        say(line)
                    raise RuntimeError("generator failed for prompt %d (exit %d); not retried" % (number, code))
                say("RESULT: prompt %d" % number)
                for line in lines:
                    if line.startswith(("IMAGE:", "FILE:")):
                        say(line)
            elif kind == "eof":
                # stdin: closed pipe before all prompts arrived is fatal.
                # queue dir: eof is only emitted after every numbered file landed,
                # so reaching here below total can only come from the stdin path.
                if len(prompts) < args.total:
                    source = "queue dir" if queue_dir is not None else "stdin"
                    raise ValueError("%s ended after %d/%d prompts"
                                     % (source, len(prompts), args.total))
            elif kind == "input_error":
                raise ValueError(data)
        say("COMPLETE: %d prompts; JSON: %s" % (args.total, path))
    finally:
        for child in children.values():
            if child.poll() is None:
                child.terminate()
                child.wait()
        restore()


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session-id", default=os.environ.get("CODEX_THREAD_ID"))
    parser.add_argument("--batch", type=positive, required=True)
    parser.add_argument("--total", type=positive, required=True)
    parser.add_argument("--queue-dir",
                        help="poll this directory for 1.json..N.json instead of reading stdin; "
                             "for background shells and clients without an interactive terminal")
    parser.add_argument("generator_args", nargs=argparse.REMAINDER,
                        help="run_moss settings after --, e.g. -- --count 1 --landscape")
    args = parser.parse_args()
    try:
        receive(args)
        return 0
    except KeyboardInterrupt:
        say("ERROR: receiver interrupted; saved prompts remain; submitted ComfyUI tasks may continue")
        return 1
    except Exception as exc:
        say("ERROR: %s" % exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
