#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""v3：读取最终批次 JSON 数组 → 全批校验 → 一次记履历 → 提交并等待。
生成：python run_moss.py --batch-file <会话ID>_任务批次1.json --batch 1
查名：python run_moss.py --list-lora [文件名关键词]
作者参考（非安装默认；首次配置时按用户选择设置）：
  moss\aaa加速\moss_sft_4step_chk60000_rank_64_lora_comfyui.safetensors，1.0；
  moss\aaa风格\vibrant_style_natural.safetensors，0.6；
  moss\aaa风格\kuukiikan_style_moss_v1-step0003200_3314586.safetensors，0.8。
无接收器、无子代理、不重复存正文；参数见 references/IMAGE.md。
"""
import copy
import math
import tempfile
import argparse
from contextlib import closing
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

import websocket
import prompt_history

BASE = "http://127.0.0.1:8188"
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(SKILL_DIR, "assets", "template_workflow_moss4.json")
OUTPUT_ROOT = "CONFIGURE_COMFYUI_OUTPUT"
# /object_info 不可用时的本地回退扫描根；首次配置时填写。
LORA_ROOTS = []

# 运行时默认 LoRA 链：从节点 101 起重建，顺序即加载顺序。
ACCEL = "moss_sft_4step_chk60000_rank_64_lora_comfyui.safetensors"
VIBRANT = "vibrant_style_natural.safetensors"
KUKIIKAN = "kuukiikan_style_moss_v1-step0003200_3314586.safetensors"
STYLE_LORAS = {VIBRANT, KUKIIKAN}
DEFAULT_LORAS = [(ACCEL, 1.0)]

ASPECTS = [
    "1:1 (Square)", "2:3 (Portrait Photo)", "3:2 (Photo)",
    "3:4 (Portrait Standard)", "4:3 (Standard)",
    "9:16 (Portrait Widescreen)", "16:9 (Widescreen)", "21:9 (Ultrawide)",
]


def fail(message):
    print("ERROR: " + message, file=sys.stderr)
    sys.exit(1)


def http_get(path, timeout=10):
    return json.loads(urllib.request.urlopen(BASE + path, timeout=timeout).read().decode("utf-8"))


def scan_lora_files():
    """从磁盘模型根递归收集 LoRA 相对名（反斜杠归一）。"""
    names = set()
    for root in LORA_ROOTS:
        if not os.path.isdir(root):
            continue
        for dirpath, _dirs, files in os.walk(root):
            for fn in files:
                if fn.lower().endswith(".safetensors"):
                    rel = os.path.relpath(os.path.join(dirpath, fn), root).replace("/", "\\")
                    names.add(rel)
    return sorted(names, key=lambda s: s.lower())


def list_loras():
    """优先取服务端合并后的 LoRA 清单；服务不可达时回退扫盘。"""
    try:
        info = http_get("/object_info/LoraLoader", timeout=10)
        names = list(info["LoraLoader"]["input"]["required"]["lora_name"][0])
        return sorted(names, key=lambda s: s.lower())
    except Exception:
        return scan_lora_files()


def resolve_lora(query, available):
    """把模糊名称解析成唯一的确切 LoRA 名；不唯一或找不到即报错退出。"""
    q = query.strip().lower()
    for name in available:
        if name == query.strip():
            return name
    hits = [n for n in available if q in n.lower()]
    if len(hits) == 1:
        return hits[0]
    if not hits:
        fail("找不到匹配 %r 的 LoRA；用 --list-lora [关键词] 查看确切名称" % query)
    show = "\n".join("  " + n for n in hits[:12])
    more = "\n  ...（共 %d 条）" % len(hits) if len(hits) > 12 else ""
    fail("%r 匹配到 %d 个 LoRA，请用更长的关键词唯一定位：\n%s%s" % (query, len(hits), show, more))


def parse_lora_spec(spec):
    """NAME 或 NAME:STRENGTH → (name, strength|None)。名字本身带冒号时按原名保留。"""
    name = str(spec).strip()
    strength = None
    if ":" in name:
        head, tail = name.rsplit(":", 1)
        try:
            strength = float(tail)
            name = head.strip()
        except ValueError:
            pass
    return name, strength


def round_multiple(value, multiple=16):
    return max(multiple, int(round(value / multiple)) * multiple)


def cmd_list(keywords):
    names = list_loras()
    for kw in keywords:
        k = kw.lower()
        names = [n for n in names if k in n.lower()]
    if not names:
        fail("没有匹配 %r 的 LoRA" % " ".join(keywords))
    for name in names:
        print(name)


def rebuild_loras(wf, loras):
    """删掉模板默认 LoRA 节点 101-103，按给定清单重建标准 LoraLoader 链。"""
    for nid in ("101", "102", "103"):
        wf.pop(nid, None)
    if not loras:
        wf["2"]["inputs"]["model"] = ["1", 0]
        wf["3"]["inputs"]["clip"] = ["4", 0]
        wf["13"]["inputs"]["clip"] = ["4", 0]
        return
    model_src = ["1", 0]
    clip_src = ["4", 0]
    for idx, (name, strength) in enumerate(loras):
        nid = str(101 + idx)
        wf[nid] = {
            "class_type": "LoraLoader",
            "inputs": {
                "model": model_src,
                "clip": clip_src,
                "lora_name": name,
                "strength_model": strength,
                "strength_clip": strength,
            },
        }
        model_src = [nid, 0]
        clip_src = [nid, 1]
    wf["2"]["inputs"]["model"] = model_src
    wf["3"]["inputs"]["clip"] = clip_src
    wf["13"]["inputs"]["clip"] = clip_src


def submit_prompt(wf, client_id):
    body = json.dumps({"prompt": wf, "client_id": client_id}).encode("utf-8")
    req = urllib.request.Request(BASE + "/prompt", data=body, headers={"Content-Type": "application/json"})
    try:
        result = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        fail("submit failed (HTTP %s): %s" % (e.code, e.read()[:2000].decode("utf-8", "replace")))
    except Exception as e:
        fail("cannot reach ComfyUI at %s: %s" % (BASE, e))
    if "error" in result:
        fail(json.dumps(result, ensure_ascii=False)[:2000])
    return result["prompt_id"]


def wait_for_images(ws, prompt_ids):
    pending = set(prompt_ids)
    results = {}
    while pending:
        message = ws.recv()  # 阻塞等待服务端事件，不轮询 HTTP。
        if not message:
            fail("ComfyUI WebSocket closed; pending prompt_ids: %s" % ", ".join(sorted(pending)))
        if not isinstance(message, str):
            continue  # 二进制预览不作为最终结果。
        event = json.loads(message)
        data = event.get("data", {})
        pid = data.get("prompt_id")
        if pid not in pending:
            continue
        if event.get("type") in ("execution_error", "execution_interrupted"):
            fail(json.dumps(event, ensure_ascii=False)[:3000])
        # main.py 在 history 写入完成后发出该事件；execution_success 早于写入。
        if event.get("type") != "executing" or data.get("node") is not None:
            continue
        hist = http_get("/history/" + pid)[pid]
        if hist.get("status", {}).get("status_str") != "success":
            fail(json.dumps(hist.get("status", {}), ensure_ascii=False)[:3000])
        images = [img for img in hist.get("outputs", {}).get("10", {}).get("images", [])
                  if img.get("type") == "output"]
        if not images:
            fail("no output image found for prompt_id %s" % pid)
        results[pid] = images
        pending.remove(pid)
    return results


def print_images(images):
    for img in images:
        query = urllib.parse.urlencode({
            "filename": img["filename"],
            "subfolder": img.get("subfolder", ""),
            "type": "output",
        })
        print("IMAGE: %s/view?%s" % (BASE, query))
        local = os.path.join(
            OUTPUT_ROOT,
            img.get("subfolder", "").replace("/", os.sep).replace("\\", os.sep),
            img["filename"],
        )
        print("FILE: %s" % local)



DEFAULT_PARAMS = {
    "count": 2, "steps": 4, "cfg": 1.0, "seed": None,
    "sampler": "euler", "scheduler": "simple", "negative": None,
    "aspect_ratio": None, "megapixels": None, "landscape": False,
    "width": None, "height": None, "grain": True,
    "no_style": False, "no_lora": False, "lora": [],
}


def validate_params(raw, number):
    if not isinstance(raw, dict) or set(raw) - set(DEFAULT_PARAMS):
        fail("第 %d 份 params 不是对象或含未知参数" % number)
    p = dict(DEFAULT_PARAMS, **raw)
    for key in ("count", "steps", "width", "height"):
        value = p[key]
        if value is None and key in ("width", "height"):
            continue
        if type(value) is not int or value < 1:
            fail("第 %d 份 %s 必须为正整数" % (number, key))
    for key in ("cfg", "megapixels"):
        value = p[key]
        if value is None and key == "megapixels":
            continue
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0 or (key == "megapixels" and value == 0):
            fail("第 %d 份 %s 数值无效" % (number, key))
    for key in ("grain", "landscape", "no_style", "no_lora"):
        if type(p[key]) is not bool:
            fail("第 %d 份 %s 必须为布尔值" % (number, key))
    if p["seed"] is not None and (type(p["seed"]) is not int or p["seed"] < 0 or p["seed"] + p["count"] > 2 ** 64):
        fail("第 %d 份 seed 超出无符号 64 位范围" % number)
    for key in ("sampler", "scheduler"):
        if not isinstance(p[key], str) or not p[key].strip():
            fail("第 %d 份 %s 必须为非空字符串" % (number, key))
    if p["negative"] is not None and not isinstance(p["negative"], str):
        fail("第 %d 份 negative 必须为字符串" % number)
    if p["aspect_ratio"] is not None and p["aspect_ratio"] not in ASPECTS:
        fail("第 %d 份 aspect_ratio 必须为支持的完整名称" % number)
    if p["landscape"] and p["aspect_ratio"] is not None:
        fail("第 %d 份 landscape 与 aspect_ratio 互斥" % number)
    if (p["width"] is None) != (p["height"] is None):
        fail("第 %d 份 width、height 必须同时提供" % number)
    if not isinstance(p["lora"], list) or any(not isinstance(s, str) or not s.strip() for s in p["lora"]):
        fail("第 %d 份 lora 必须为非空字符串组成的数组" % number)
    for spec in p["lora"]:
        name, strength = parse_lora_spec(spec)
        if not name or (strength is not None and not math.isfinite(strength)):
            fail("第 %d 份 LoRA 名称或强度无效" % number)
    return p


def load_batch(path):
    try:
        items = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, ValueError):
        fail("批次文件必须是可读取的 UTF-8 JSON 数组")
    if not isinstance(items, list) or not items:
        fail("批次必须为非空数组")
    params = []
    for number, item in enumerate(items, 1):
        if not isinstance(item, dict) or set(item) != {"title", "prompt", "history", "params"}:
            fail("第 %d 份必须包含且只包含 title、prompt、history、params" % number)
        if any(not isinstance(item[k], str) or not item[k].strip() for k in ("title", "prompt", "history")):
            fail("第 %d 份 title、prompt、history 必须为非空字符串" % number)
        params.append(validate_params(item["params"], number))
    return items, params


def build_plan(template, item, p, available):
    wf = copy.deepcopy(template)
    loras = [] if p["no_lora"] else [(n, s) for n, s in DEFAULT_LORAS if not (p["no_style"] and n in STYLE_LORAS)]
    for spec in p["lora"]:
        name, strength = parse_lora_spec(spec)
        name = resolve_lora(name, available)
        for index, (old_name, old_strength) in enumerate(loras):
            if old_name == name:
                loras[index] = (name, old_strength if strength is None else strength)
                break
        else:
            loras.append((name, 1.0 if strength is None else strength))
    rebuild_loras(wf, loras)
    wf["3"]["inputs"]["text"] = item["prompt"]
    if p["negative"] is not None:
        wf["13"]["inputs"]["text"] = p["negative"]
    wf["2"]["inputs"].update(steps=p["steps"], cfg=p["cfg"], sampler_name=p["sampler"], scheduler=p["scheduler"])
    if p["width"] is not None:
        wf["6"]["inputs"].update(width=round_multiple(p["width"]), height=round_multiple(p["height"]))
        wf.pop("7", None)
    else:
        if p["landscape"]:
            wf["7"]["inputs"]["aspect_ratio"] = "3:2 (Photo)"
        elif p["aspect_ratio"] is not None:
            wf["7"]["inputs"]["aspect_ratio"] = p["aspect_ratio"]
        if p["megapixels"] is not None:
            wf["7"]["inputs"]["megapixels"] = p["megapixels"]
    if not p["grain"]:
        wf.pop("474", None)
        wf["10"]["inputs"]["images"] = ["8", 0]
        wf["460"]["inputs"]["images"] = ["8", 0]
    return wf


def save_state(path, state):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=path.name + ".", suffix=".tmp", delete=False) as f:
            temporary = Path(f.name)
            json.dump(state, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main():
    ap = argparse.ArgumentParser(description="v3 整批生图：参数放在每份 JSON 的 params 内")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--batch-file", help="最终留存 JSON 文件绝对路径")
    mode.add_argument("--list-lora", nargs="*", metavar="关键词", help="只查 LoRA 实际文件名，不生成")
    ap.add_argument("--session-id", help="归档 ID；无 CODEX_THREAD_ID 时由 agent 首轮自定并沿用；也可从文件名恢复")
    ap.add_argument("--batch", type=int, help="正整数；同会话递增；未传则从文件名读取")
    args = ap.parse_args()
    if args.list_lora is not None:
        cmd_list(args.list_lora)
        return
    refs = Path(SKILL_DIR) / "references"
    if not (refs / "CONFIG_READY.md").is_file() or (refs / "CONFIG_PENDING.md").exists():
        fail("环境未配置或配置状态冲突")
    path = Path(args.batch_file).resolve()
    identity = re.fullmatch(r"([A-Za-z0-9][A-Za-z0-9_-]{0,127})_任务批次([1-9][0-9]*)\.json", path.name)
    # 优先显式 ID，其次客户端 ID；无客户端 ID 时沿用 agent 写入文件名的归档 ID。
    if args.session_id is None:
        args.session_id = os.environ.get("CODEX_THREAD_ID") or (identity.group(1) if identity else None)
    if not args.session_id or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}", args.session_id):
        fail("需要有效归档 ID；无客户端 ID 时自定一次并沿用，写入 --session-id 或批次文件名")
    if args.batch is None and identity:
        args.batch = int(identity.group(2))
    if args.batch is None or args.batch < 1:
        fail("需要正整数批次号；传入 --batch 或使用规范批次文件名")
    expected = Path(SKILL_DIR) / "data" / "prompt_batches" / ("%s_任务批次%d.json" % (args.session_id, args.batch))
    if path != expected.resolve():
        fail("输入必须直接写入最终留存路径：%s" % expected)
    items, params = load_batch(path)
    with open(TEMPLATE, encoding="utf-8") as f:
        template = json.load(f)
    available = list_loras() if any(p["lora"] for p in params) else []
    # 所有项均构建成功才记录履历、连接 WebSocket 或提交任务。
    plans = [build_plan(template, item, p, available) for item, p in zip(items, params)]
    prompt_history.load_entries()
    state_path = path.with_suffix(".run.json")
    state = {"状态": "准备", "会话ID": args.session_id, "批次": args.batch, "已提交": [], "结果": []}
    try:
        with state_path.open("x", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False)
    except FileExistsError:
        fail("本批已有执行记录；拒绝重复记履历或重提：%s" % state_path)
    print("BATCH: %s" % path, flush=True)
    try:
        added, _ = prompt_history.add_items([{"标题": i["title"], "概括": i["history"]} for i in items])
        state["状态"] = "履历已记录"
        save_state(state_path, state)
        print("HISTORY: %d 条" % added, flush=True)
        total = sum(p["count"] for p in params)
        random_seeds = iter(random.sample(range(2 ** 63 - 1), total))
        client_id = uuid.uuid4().hex
        prefix = "image/moss/" + time.strftime("%Y-%m-%d/%H%M%S") + "_" + client_id
        ws_url = BASE.replace("http://", "ws://").replace("https://", "wss://") + "/ws?clientId=" + client_id
        groups = []
        with closing(websocket.create_connection(ws_url, timeout=30)) as ws:
            ws.settimeout(None)
            state["状态"] = "提交中"
            for number, (wf, p) in enumerate(zip(plans, params), 1):
                ids = []
                for index in range(p["count"]):
                    seed = next(random_seeds) if p["seed"] is None else p["seed"] + index
                    wf["2"]["inputs"]["seed"] = seed
                    wf["10"]["inputs"]["filename_prefix"] = "%s_p%02d_%02d" % (prefix, number, index + 1)
                    pid = submit_prompt(wf, client_id)
                    ids.append(pid)
                    state["已提交"].append({"编号": number, "任务ID": pid, "seed": seed})
                    save_state(state_path, state)
                groups.append(ids)
            state["状态"] = "等待结果"
            save_state(state_path, state)
            print("SUBMITTED: %d 份；%d 张" % (len(items), total), flush=True)
            results = wait_for_images(ws, [pid for group in groups for pid in group])
        for number, (item, ids) in enumerate(zip(items, groups), 1):
            images = [img for pid in ids for img in results[pid]]
            state["结果"].append({"编号": number, "标题": item["title"], "图片": images})
        state["状态"] = "完成"
        save_state(state_path, state)
        for result in state["结果"]:
            print("RESULT: %d %s" % (result["编号"], result["标题"]), flush=True)
            print_images(result["图片"])
        print("COMPLETE: %d 份；%d 张" % (len(items), total), flush=True)
    except BaseException:
        state["状态"] = "失败或中断"
        save_state(state_path, state)
        raise


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        main()
    except KeyboardInterrupt:
        fail("已中断；已提交的任务可能继续，禁止自动重提")
    except Exception as exc:
        fail("%s；不自动重试" % exc)
