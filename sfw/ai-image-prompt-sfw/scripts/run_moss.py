#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run the MOSS-Image 4-step workflow on local ComfyUI.

生成：
  python run_moss.py --prompt "提示词" --count 2 [options]

LoRA 嗅探（只列出确切名称，不生成）：
  python run_moss.py --list-lora [关键词 ...]

默认（与 moss极简 工作流一致，无需任何额外参数）：
  moss_image_sft_int8_convrot + qwen3.5 文本编码器 + flux2-vae；
  4 步 / cfg 1 / euler / simple；2:3 竖版 2MP（1184x1776）；GLSL 胶片噪点；
  默认 LoRA：4步加速 1.0；风格 LoRA 在首次配置中按用户选择加入。
  默认连续提交两次，种子独立随机；通过 WebSocket 等待全部完成，不轮询。
  图片保存到配置的 ComfyUI output 根目录下 image/moss/<本地日期>/；首次部署必须填写 OUTPUT_ROOT。

LoRA 调整：
  --lora 名称片段[:强度]   可重复。名称片段走模糊匹配（唯一命中才生效）；
                           命中默认 LoRA 时改其强度，否则追加到链尾。
  --no-style               去掉两个风格 LoRA，保留 4 步加速。
  --no-lora                关闭全部 LoRA（含加速）。

其它可选参数：
  --negative "..."         覆盖模板内置负面词
  --count N               生成次数，默认 2
  --steps N / --cfg N / --seed N / --sampler NAME / --scheduler NAME
  --seed N               指定首张种子，后续按 N+1、N+2 递增
  --aspect-ratio "3:2 (Photo)"   分辨率比例（ResolutionSelector 的完整选项名）
  --megapixels N                  目标百万像素，默认 2
  --landscape                     横版 3:2 快捷开关（与 --aspect-ratio 互斥）
  --width W --height H            显式尺寸（必须同时给，自动取整到 16 的倍数）
  --grain / --no-grain            胶片噪点后处理，默认开启（更真实，文件更大）

全部完成后按提交顺序为每张输出 IMAGE: <url> 与 FILE: <绝对路径>；失败输出 ERROR: 并以非零码退出。
"""

import argparse
from contextlib import closing
import json
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

import websocket

BASE = "http://127.0.0.1:8188"
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(SKILL_DIR, "assets", "template_workflow_moss4.json")
OUTPUT_ROOT = "CONFIGURE_COMFYUI_OUTPUT"
# /object_info 不可用时的本地回退扫描根；首次配置时填写。
LORA_ROOTS = []

# 模板里的默认 LoRA 链（节点 101/102/103），顺序即加载顺序。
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
    return [img for pid in prompt_ids for img in results[pid]]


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


def main():
    ap = argparse.ArgumentParser(description="Run the MOSS-Image 4-step workflow on local ComfyUI.")
    ap.add_argument("--prompt", help="正向提示词（中英皆可，自然语言）")
    ap.add_argument("--negative", default=None, help="覆盖模板内置负面词")
    ap.add_argument("--steps", type=int, default=4)
    ap.add_argument("--cfg", type=float, default=1.0)
    ap.add_argument("--count", type=int, default=2, help="连续生成次数，默认 2")
    ap.add_argument("--seed", type=int, default=None, help="默认每张独立随机；指定时后续按种子+1递增")
    ap.add_argument("--sampler", default="euler")
    ap.add_argument("--scheduler", default="simple")
    ap.add_argument("--aspect-ratio", default=None, help="完整选项名，如 '3:2 (Photo)'")
    ap.add_argument("--megapixels", type=float, default=None, help="默认 2")
    ap.add_argument("--landscape", action="store_true", help="横版 3:2 快捷开关")
    ap.add_argument("--width", type=int, default=None)
    ap.add_argument("--height", type=int, default=None)
    ap.add_argument("--grain", action=argparse.BooleanOptionalAction, default=True,
                    help="胶片噪点后处理，默认开启（更真实，但 PNG 文件更大）；--no-grain 关闭")
    ap.add_argument("--no-style", action="store_true", help="去掉两个风格 LoRA（保留 4 步加速）")
    ap.add_argument("--no-lora", action="store_true", help="关闭全部 LoRA")
    ap.add_argument("--lora", action="append", default=[], metavar="NAME[:STRENGTH]",
                    help="启用/追加 LoRA，可重复；名称片段模糊匹配")
    ap.add_argument("--list-lora", nargs="*", default=None, metavar="KEYWORD",
                    help="只列出确切 LoRA 名（可加关键词过滤），不生成")
    args = ap.parse_args()

    if args.list_lora is not None:
        cmd_list(args.list_lora)
        return

    if not args.prompt:
        fail("--prompt 为必填；仅列出 LoRA 请用 --list-lora")
    if args.count < 1:
        fail("--count 必须至少为 1")
    if args.landscape and args.aspect_ratio:
        fail("--landscape 与 --aspect-ratio 互斥")
    if (args.width is None) != (args.height is None):
        fail("--width 与 --height 必须同时给出")
    if args.aspect_ratio is not None and args.aspect_ratio not in ASPECTS:
        fail("未知比例 %r，可选：%s" % (args.aspect_ratio, " / ".join(ASPECTS)))

    with open(TEMPLATE, encoding="utf-8") as f:
        wf = json.load(f)

    # LoRA 计划：默认链 → --no-style / --no-lora 裁剪 → --lora 覆盖或追加（模糊解析）。
    available = list_loras() if args.lora else []
    if args.no_lora:
        loras = []
    else:
        loras = [(n, s) for n, s in DEFAULT_LORAS if not (args.no_style and n in STYLE_LORAS)]
    for spec in args.lora:
        raw, strength = parse_lora_spec(spec)
        name = resolve_lora(raw, available)
        for idx, (existing, old_strength) in enumerate(loras):
            if existing == name:
                if strength is not None:
                    loras[idx] = (name, strength)
                break
        else:
            loras.append((name, 1.0 if strength is None else strength))
    rebuild_loras(wf, loras)

    wf["3"]["inputs"]["text"] = args.prompt
    if args.negative is not None:
        wf["13"]["inputs"]["text"] = args.negative

    seeds = ([args.seed + index for index in range(args.count)] if args.seed is not None
             else random.sample(range(2 ** 63 - 1), args.count))
    wf["2"]["inputs"].update({
        "steps": args.steps,
        "cfg": args.cfg,
        "sampler_name": args.sampler,
        "scheduler": args.scheduler,
    })

    # 尺寸：显式宽高优先；否则走 ResolutionSelector（横版快捷开关 / 比例 / 像素覆盖）。
    if args.width is not None:
        wf["6"]["inputs"]["width"] = round_multiple(args.width)
        wf["6"]["inputs"]["height"] = round_multiple(args.height)
        size_desc = "%dx%d（显式）" % (wf["6"]["inputs"]["width"], wf["6"]["inputs"]["height"])
        wf.pop("7", None)
    else:
        if args.landscape:
            wf["7"]["inputs"]["aspect_ratio"] = "3:2 (Photo)"
        elif args.aspect_ratio is not None:
            wf["7"]["inputs"]["aspect_ratio"] = args.aspect_ratio
        if args.megapixels is not None:
            wf["7"]["inputs"]["megapixels"] = args.megapixels
        size_desc = "%s @ %sMP" % (wf["7"]["inputs"]["aspect_ratio"], wf["7"]["inputs"]["megapixels"])

    if not args.grain:
        wf.pop("474", None)
        wf["10"]["inputs"]["images"] = ["8", 0]
        wf["460"]["inputs"]["images"] = ["8", 0]

    client_id = uuid.uuid4().hex
    prefix = "image/moss/" + time.strftime("%Y-%m-%d/%H%M%S") + "_" + client_id

    print("count=%d size=%s grain=%s" % (
        args.count, size_desc, "off" if not args.grain else "on"
    ), file=sys.stderr)
    if loras:
        print("LORA: " + " -> ".join("%s (%.2f)" % (n, s) for n, s in loras), file=sys.stderr)
    else:
        print("LORA: none", file=sys.stderr)

    ws_url = BASE.replace("http://", "ws://").replace("https://", "wss://") + "/ws?clientId=" + client_id
    try:
        # 先连接再提交，避免快速完成的任务通知丢失。
        with closing(websocket.create_connection(ws_url, timeout=30)) as ws:
            ws.settimeout(None)
            prompt_ids = []
            for index, seed in enumerate(seeds, 1):
                wf["2"]["inputs"]["seed"] = seed
                wf["10"]["inputs"]["filename_prefix"] = "%s_%02d" % (prefix, index)
                pid = submit_prompt(wf, client_id)
                prompt_ids.append(pid)
                print("TASK: %d/%d prompt_id=%s seed=%d" % (index, args.count, pid, seed),
                      file=sys.stderr, flush=True)
            images = wait_for_images(ws, prompt_ids)
    except Exception as e:
        fail("generation failed: %s" % e)
    print_images(images)


if __name__ == "__main__":
    main()
