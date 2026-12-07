# 生图参数

JSON 顶层＝数组；每项＝以下四字段；份数＝数组长度；一次写齐整批：

```json
[
  {"title":"标题","prompt":"完整提示词","history":"一句话构思","params":{}},
  {"title":"另一标题","prompt":"另一份完整提示词","history":"另一句构思","params":{"count":1,"landscape":true}}
]
```

`title`＝标题；`prompt`＝完整正文；`history`＝交给履历工具的简短构思；`params`＝主会话为本份选择的参数。四字段必填；`params` 省略字段＝脚本默认值。写入下述最终留存路径后直接调用，不另存正文、不单独记履历、不把生图参数重复放到命令行。

```powershell
& "<Python>" -X utf8 -u "<技能目录>\scripts\run_moss.py" --batch-file "<技能目录>\data\prompt_batches\<会话ID>_任务批次1.json" --batch 1
```

`Python`＝同目录 `CONFIG_READY.md` 中的解释器路径；`技能目录`＝当前这份 `SKILL.md` 的所在目录，不是工作目录。执行者＝主会话；无子代理、无接收器。

| 命令参数 | 值 |
| --- | --- |
| `--batch-file` | 最终留存 JSON；UTF-8；新文件；禁止覆盖；路径必须匹配会话 ID、批次号 |
| `--session-id` | 优先显式值，其次 `CODEX_THREAD_ID`，都没有则读批次文件名；1–128 字符，首位英文或数字，其余可含 `_`、`-` |
| `--batch` | 正整数；未传则读批次文件名；同会话递增 |
| `--list-lora [关键词]` | 独立只读查询；与 `--batch-file` 互斥；多个关键词＝同时满足 |

无 `CODEX_THREAD_ID`：agent 首轮自定唯一归档 ID（如 `zcode-<UUID>`），记在本对话中，后续原样沿用；只递增批次号，不每轮换 ID，不借用其他对话的 ID。忘记时从本对话先前的文件路径恢复；无法确定则创建新 ID，不取全局“最新文件”冒充本会话。文件名与显式参数／客户端 ID 冲突＝拒绝执行；自定 ID 可用 `--session-id` 明确指定。

留存命名＝`data/prompt_batches/<会话ID>_任务批次N.json`；主会话直接写入此文件，脚本原位读取、保留，不再复制正文。查下一批次时仅匹配本 ID 的 `*_任务批次N.json`，排除 `*.run.json`；后者仅存防重状态与图片结果，不存提示词正文。

| JSON 参数 | 默认／约束 |
| --- | --- |
| `count` | `2`；正整数；每份图片数 |
| `steps` / `cfg` | `4` / `1.0`；正整数 / 非负有限数 |
| `seed` | `null`＝独立随机；整数＝本份从该值递增；范围 0 至 2⁶⁴−1 |
| `sampler` / `scheduler` | `"euler"` / `"simple"` |
| `negative` | `null`＝模板；字符串＝整段替换；`""`＝清空 |
| `megapixels` | `2`；正有限数；节点按 N×1024² 计算、16 倍数取整 |
| `aspect_ratio` | `"2:3 (Portrait Photo)"`；可选名称见下 |
| `landscape` | `false`；`true`＝3:2；与显式 `aspect_ratio` 互斥 |
| `width` / `height` | `null`；必须成对正整数；优先于比例和像素；取整至 16 倍数，最小 16 |
| `grain` | `true`；`false`＝关闭胶片噪点 |
| `no_style` | `false`；`true`＝移除默认双风格，保留加速 |
| `no_lora` | `false`；`true`＝清空默认 LoRA 链；不自动增加步数 |
| `lora` | `[]`；字符串数组，例如 `["实际相对文件名:0.6"]`；已有项改强度，新项追加；未写强度时已有项保留、新项为 1.0；在上述移除操作后应用 |

`aspect_ratio`＝`1:1 (Square)`、`2:3 (Portrait Photo)`、`3:2 (Photo)`、`3:4 (Portrait Standard)`、`4:3 (Standard)`、`9:16 (Portrait Widescreen)`、`16:9 (Widescreen)`、`21:9 (Ultrawide)`。

作者参考链（实际启用与相对名称以首次配置结果为准）：

1. `moss\aaa加速\moss_sft_4step_chk60000_rank_64_lora_comfyui.safetensors`，强度 `1.0`。
2. `moss\aaa风格\vibrant_style_natural.safetensors`，强度 `0.6`。
3. `moss\aaa风格\kuukiikan_style_moss_v1-step0003200_3314586.safetensors`，强度 `0.8`。

按配置后的脚本默认值直接用，不搜索、不重复添加。公开包默认仅含加速，双风格是可选推荐；用户选择后由配置流程落实到默认链。更换 LoRA 才查实际文件名。默认尺寸 `1184×1776`；模型、实例、输出目录沿用 CONFIG_READY.md 中已落实的配置，不是命令参数。

执行约束：仅 `CONFIG_READY.md` 存在 → 整批校验 → 一次记录简短履历（最近 15 条）→ 整批提交 → WebSocket 等待；无正文回显、无回读正文交付。`*.run.json`＝防重与结果状态；已有则拒绝重提，禁止自动删除绕过；失败可能已有任务在跑，不自动重试。

输出：`BATCH:`＝原 JSON；`RESULT:`＝编号／标题；`FILE:`＝本地图片；`IMAGE:`＝图片 URL；`COMPLETE:` 且进程退出 `0`＝成功。最终交付图片、编号／标题、原 JSON 链接。错误／非零 → 报告并停止。
