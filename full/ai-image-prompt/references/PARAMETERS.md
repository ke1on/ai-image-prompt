# 生成脚本参数说明

下列参数对应当前脚本实际实现。`<PYTHON_EXE>`、`<SKILL_DIR>`、`<QUEUE_DIR>` 分别替换为配置好的 Python、Skill 安装目录和本批次队列目录；示例不使用作者的私人路径。

## 接收器：receive_prompts.py

接收器负责批次、输入通道和结果收集。生成参数统一写在最后的 `--` 后，作用于本批次的每份提示词。

| 参数 | 默认／要求 | 作用 |
| --- | --- | --- |
| `-h`、`--help` | 可选 | 显示接收器帮助并退出，不生成 |
| `--session-id ID` | 默认读取 `CODEX_THREAD_ID`，两者都没有则报错 | 批次命名前缀；1–128 字符，首位英文字母或数字，其余还可用下划线、连字符；显式值优先 |
| `--batch N` | 必填，正整数 | 本会话任务批次号，不会自动递增；已有非空批次不覆盖 |
| `--total N` | 必填，正整数 | 本批次提示词份数，不是图片张数 |
| `--queue-dir DIR` | 不传则使用 stdin | 按序接收目录中的 `1.json` 至 `N.json`；目录必须由调用者按批次隔离，不要复用旧队列 |
| `--` 后的参数 | 默认无覆盖 | 原样传给每份 `run_moss.py` 调用；不要再加 `--prompt`、`--list-lora`、`-h` 或 `--help`，接收器会拒绝 |

stdin 每行是一份非空提示词的 JSON 字符串；队列文件可以是原文或 JSON 字符串，需先写临时文件再原子改名。`--total 3 -- --count 2` 表示三份提示词、共六张图片。`ABORT` 是队列中的取消标记文件，不是命令行参数；取消接收器不保证已提交的 ComfyUI 任务被撤销。

```powershell
& "<PYTHON_EXE>" -u "<SKILL_DIR>\scripts\receive_prompts.py" --session-id example-session --batch 1 --total 1 --queue-dir "<QUEUE_DIR>" -- --count 1
```

## 生成器：run_moss.py

正常出图由接收器调用生成器；Agent 不要在提交接收器后再手动重复调用。查帮助、列举 LoRA 时可单独运行生成器，不需要提示词。

| 参数 | 默认／要求 | 作用 |
| --- | --- | --- |
| `-h`、`--help` | 可选 | 显示生成器帮助并退出，不连接 ComfyUI 生成图片 |
| `--prompt TEXT` | 生成图片时必填且非空 | 正向提示词，中英文均可；使用接收器时由它自动传入 |
| `--negative TEXT` | 使用 API 模板中的负面词 | 替换整段负面词，不是追加；空字符串表示清空 |
| `--steps N` | `4` | 采样步数；不会根据 LoRA 自动调整 |
| `--cfg N` | `1.0` | CFG 数值，允许小数 |
| `--count N` | `2`，必须至少为 1 | 每份提示词提交 N 个图片任务，每张独立任务；不是提示词份数 |
| `--seed N` | 每张独立随机 | 指定时首张为 N，后续为 N+1、N+2……；同一批次使用统一覆盖值时，每份提示词都会从 N 开始 |
| `--sampler NAME` | `euler` | ComfyUI 采样器名称 |
| `--scheduler NAME` | `simple` | ComfyUI 调度器名称 |
| `--aspect-ratio NAME` | 使用模板，当前为 `2:3 (Portrait Photo)` | 从下方完整选项名选择，不能只写 `9:16` |
| `--megapixels N` | 使用模板，当前为 `2` | 修改分辨率节点的像素档位，允许小数；节点按 N×1024×1024 计算后取整，并非严格 N 百万像素 |
| `--landscape` | 不启用 | 将比例设为 `3:2 (Photo)`；与显式 `--aspect-ratio` 互斥 |
| `--width W` | 与 `--height` 同时提供 | 显式宽度，优先于比例和像素档位；就近取整到 16 的倍数，最小 16 |
| `--height H` | 与 `--width` 同时提供 | 显式高度，同上；不是严格按输入整数原样输出 |
| `--grain` | 开启 | 开启模板中的 GLSL 胶片噪点后处理 |
| `--no-grain` | 不启用 | 关闭后处理；同时写两种开关时，当前解析器以最后一个为准，正常使用只选一个 |
| `--no-style` | 不启用 | 去掉已配置默认链中的预设风格 LoRA，保留加速；默认未启用风格时没有额外效果 |
| `--no-lora` | 不启用 | 清空默认 LoRA 链，包括加速；后续 `--lora` 仍可重新添加。不会自动增加步数 |
| `--lora "NAME[:STRENGTH]"` | 可重复使用 | 按名称解析 LoRA；默认链中已有的只修改强度，新的追加到链尾。省略强度时已有项保留原强度，新增项使用 1.0；不能用它重新排列默认链 |
| `--list-lora [KEYWORD ...]` | 不传则正常生成 | 单独列举 LoRA 并退出；不带关键词列出全部，多个关键词逐个过滤，结果必须同时满足。不会生成图片 |

`--aspect-ratio` 支持的完整名称：

```text
1:1 (Square)
2:3 (Portrait Photo)
3:2 (Photo)
3:4 (Portrait Standard)
4:3 (Standard)
9:16 (Portrait Widescreen)
16:9 (Widescreen)
21:9 (Ultrawide)
```

显式宽高会绕过分辨率节点，因此此时 `--megapixels` 不参与计算；但 `--landscape` 与 `--aspect-ratio` 同时出现仍会先报互斥错误。默认 2MP、2:3、16 倍数取整的结果为 1184×1776。

LoRA 名称优先精确匹配，否则按不区分大小写的名称片段匹配；必须唯一命中，零个或多个均报错。名称采用 ComfyUI 清单中的相对名称，不是模型磁盘绝对路径。清单优先来自当前实例，服务不可达时回退到配置的本地 LoRA 根目录。

作者推荐的两款风格（首次配置时提醒用户选择，不自动启用）：

| 展示名 | 准确文件名 | 推荐强度 |
| --- | --- | --- |
| Vibrant natural | `vibrant_style_natural.safetensors` | 0.6 |
| Airy step0003200 | `kuukiikan_style_moss_v1-step0003200_3314586.safetensors` | 0.8 |

`airy` 不包含在上述 Airy 文件名中，不能用它做文件名片段匹配；使用 `kuukiikan` 或完整文件名，取得实际相对名后再传给 `--lora`。

```powershell
# 仅列举，不生成
& "<PYTHON_EXE>" "<SKILL_DIR>\scripts\run_moss.py" --list-lora vibrant
# 查看全部生成参数，不生成
& "<PYTHON_EXE>" "<SKILL_DIR>\scripts\run_moss.py" --help
```

## 目前没有命令行参数的配置

当前脚本没有 `--url`、`--output-dir`、`--model`、`--vae`、`--clip`、`--template`、`--lora-root` 等选项。ComfyUI 地址、输出根目录、LoRA 回退扫描根目录、默认链由脚本配置；基础模型和负面词等来自 API 模板。图片分类前缀另写在生成脚本中。首次配置应实际适配这些位置，不要假设表格填好后脚本就会自动读取。

参数解释不代表任意组合都经过验证。尤其移除加速 LoRA 后仍默认四步，不能据此推断与默认配置效果等价。模型和节点接受的具体值仍以当前 ComfyUI 环境为准；脚本本身没有为所有数值检查范围，拒绝时可能由 ComfyUI 返回错误。
