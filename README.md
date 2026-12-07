<div align="center">

# ai-image-prompt

**让灵感成为有逻辑、有新鲜感的画面。**

通用 AI 图片提示词写作 Skill · 配套 MOSS-Image 本地 ComfyUI 生图流程

[中文](README.md) · [English](README.en.md) · [快速开始](#快速开始) · [作品展示](#作品展示) · [本地出图](#本地出图) · [MIT License](LICENSE)

</div>

---

## 项目概览

`ai-image-prompt` 帮助 Agent 将主题、人设、情绪或一个模糊的想法，展开为完整的自然语言图片提示词。它关注画面为什么成立、元素如何相互引出，以及多次创作如何持续带来新意。

**默认只写词。** 需要自动出图时，可使用配套的 **MOSS-Image + 本地 ComfyUI** 工作流。写词与生成是两种使用方式，安装 Skill 不会自动启动生图。

| 使用方式 | 你提供什么 | 交付内容 |
| --- | --- | --- |
| 提示词创作 | 数量、主题或人设、偏好；也可以允许自由构思 | 可直接复制的完整提示词 |
| 本地生成 | 明确提出出图要求，并完成 MOSS 本地环境配置 | 图片、编号／标题，以及保存完整提示词的批次 JSON 链接 |

提示词写作面向自然语言生图模型；**仓库内置的自动生成流程针对本地 MOSS-Image**，不代表已集成所有模型的生成 API。

<details>
<summary><strong>查看提示词适用的模型与创作类型</strong></summary>

可为 [MOSS-Image](https://github.com/OpenMOSS/MOSS-Image/blob/main/USERGUIDE.md)、[Krea 2](https://github.com/krea-ai/krea-2/blob/main/docs/prompting.md)、[Z-Image](https://github.com/Tongyi-MAI/Z-Image)、[Qwen-Image](https://huggingface.co/Qwen/Qwen-Image-2.1)、[FLUX](https://bfl.ai/blog/flux-3-1)、[MiniMax H3 Image](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image)、[GPT Image](https://developers.openai.com/api/docs/guides/image-generation)、[Nano Banana](https://deepmind.google/models/gemini-image/flash/)、[Seedream](https://seed.bytedance.com/en/seedream5_5) 等模型编写自然语言提示词。

创作方向可覆盖摄影写真、角色呈现、插画、海报、信息图和含文字的画面；具体表达应结合目标模型的能力调整。

</details>

## 作品展示

下面是作者提供的六张生成示例。画廊默认收起，可按需展开；点击预览图可查看原始 PNG。最终成图与所用模型、LoRA 和采样参数共同有关。

<details>
<summary><strong>展开作品画廊 · 6 张</strong></summary>

<p align="center">
  <a href="assets/showcase/paddy-dragon.png"><img src="assets/showcase/paddy-dragon-preview.jpg" width="250" alt="稻田暮色" title="稻田暮色"></a>
  <a href="assets/showcase/golden-cavern.png"><img src="assets/showcase/golden-cavern-preview.jpg" width="250" alt="黄金洞窟" title="黄金洞窟"></a>
  <a href="assets/showcase/flower-meadow.png"><img src="assets/showcase/flower-meadow-preview.jpg" width="250" alt="花海晴光" title="花海晴光"></a>
</p>
<p align="center">
  <a href="assets/showcase/snowy-shrine.png"><img src="assets/showcase/snowy-shrine-preview.jpg" width="250" alt="雪夜篝火" title="雪夜篝火"></a>
  <a href="assets/showcase/underwater-ruins.png"><img src="assets/showcase/underwater-ruins-preview.jpg" width="250" alt="水下遗迹" title="水下遗迹"></a>
  <a href="assets/showcase/market-chase.png"><img src="assets/showcase/market-chase-preview.jpg" width="250" alt="市集追逐" title="市集追逐"></a>
</p>

<p align="center"><sub>稻田暮色 · 黄金洞窟 · 花海晴光 · 雪夜篝火 · 水下遗迹 · 市集追逐</sub></p>

</details>

## 快速开始

### 1. 选择版本并安装

| 版本 | Skill 名称 | 选择说明 |
| --- | --- | --- |
| [SFW 版](sfw/ai-image-prompt-sfw/) | `ai-image-prompt-sfw` | 面向常规图片提示词创作 |
| [全能力版](full/ai-image-prompt/) | `ai-image-prompt` | 包含 NSFW 创作指导，按需选择 |

[下载仓库 ZIP](https://github.com/ke1on/ai-image-prompt/archive/refs/heads/main.zip)，将所选版本的**整个 Skill 文件夹**放入所用 Agent 的技能目录。保留 `references/`、`scripts/`、`assets/` 和 `data/`，不要只复制 `SKILL.md`。安装位置依所用 Agent 而定，两个版本选择一个即可。

履历工具需要 **Python 3.10+**，不依赖第三方 Python 包。本地出图的额外要求见[本地出图](#本地出图)。

### 2. 给出创作方向

通过所选版本的技能名称调用，也可以直接让 Agent 读取其 `SKILL.md`。例如使用 SFW 版：

```text
/ai-image-prompt-sfw
请写三份图片提示词，主题由你自由构思。
方向：女孩、高质量摄影写真。
希望人物、摄影方式和情绪有明显差异。
只写提示词，不生成图片。
```

数量、主题／人设、用途与偏好越明确，越方便 Agent 回应你的意图；未指定的部分交给它设计即可。

### 3. 按需请求图片

环境配置完成后，可以这样使用：

```text
/ai-image-prompt-sfw
请创作五份随机写真提示词，并用本地 MOSS 工作流出图。
每份两张；逐份构思、写完即提交，不等待前一份图片完成。
```

未配置时，Agent 会报告所缺资料并结束本次生图任务，由你选择是否进入配置流程。它不会把一次出图请求直接视为安装或配置授权。

## 有什么不同

传统的SKILL大多喜欢长篇幅的写规矩与选项，实际上这限制了AI的发挥，况且skill不可能囊括所有风格，选项和规矩越多，越容易让AI变成冰冷的填空机器，导致写出来的词几乎只是元素堆砌，概率与权重的失魂感扑面而来。

所以我只规定了4个方面：

| 方面 | 在创作中解决什么问题 |
| --- | --- |
| **基本写词规则与实战技巧** | 先写出完整画面，再展开关键细节；按表达需要运用自然语言、摄影术语与模型熟悉的词汇。 |
| **如何保证画面逻辑性** | 从感受和情境引出元素，再由元素关系带出动作；让叙事成为画面线索，避免只有文字成立、画面无法表达。 |
| **如何持续带来新鲜感** | 参考近期履历，对照本批已完成构思，警惕人物、摄影方式、创意和情绪固化为同一种公式。 |
| **个人 xp** | 保留作者的审美与偏好作为创作口味；不对味就改，当前用户要求优先。 |

*记得改 SKILL 里我写死的 xp 系统 ;D*

## 工作流程

**只写词时**，不读取生图文档、不检查生成环境，完成构思与检查后直接交付提示词。

**明确要求出图时**，先按配置文件名判断状态。仅有 `CONFIG_READY.md` 才进入脚本说明书；未配置则读取配置表、说明所需资料并停止，交由用户决定下一步。状态缺失或冲突时同样停止并报告。

多份新提示词按“构思一份 → 写完检查 → 独立提交 → 再考虑下一份”进行。结合已读履历与本批已有构思检查新鲜度，不预先锁定整批主题，也不等待前一份图片完成。已有完整提示词则按原文提交。

出图时，提示词写入队列／批次 JSON 即完成正文交付。**最终只展示图片、编号／标题和 JSON 链接，不再完整复述正文**；用户明确索取提示词时再展示。

<details>
<summary><strong>查看流程图</strong></summary>

```mermaid
flowchart TD
    A[用户需求] --> B{明确要求出图？}
    B -- 否 --> C[构思 · 写词 · 检查]
    C --> D[交付完整提示词]
    B -- 是 --> E{配置状态}
    E -- 未配置或状态异常 --> F[报告所需资料或异常 · 结束]
    E -- 已就绪 --> G[读取脚本说明书]
    G --> H[构思一份 · 写词 · 检查]
    H --> I[独立提交 · 后台生成]
    I -- 还有下一份 --> J[对照已完成构思 · 检查新鲜度]
    J --> H
    I -- 全部提交 --> K[等待完成 · 展示图片与 JSON 链接]
```

</details>

## 本地出图

配套流程基于 **MOSS-Image + 本地 ComfyUI**。模型权重由用户自行准备，仓库不附带权重；云端 ComfyUI 需要自行适配。

### 首次配置需要什么

| 项目 | 需要提供的信息 | 是否必须 |
| --- | --- | --- |
| ComfyUI | 安装位置；实例地址不是默认本地地址时一并说明 | 必须 |
| MOSS 基础模型 | UNet、文本编码器、VAE 的实际位置 | 必须 |
| 四步加速 LoRA | 指定版本是否安装，以及实际位置 | 必须 |
| 风格 LoRA | 你的选择、文件位置和强度 | 可选，不选则不启用 |

加速 LoRA 使用 [MOSS-SFT-Distill-4stepv3](https://civitai.red/models/3006599/moss-image-turbo-loras?modelVersionId=3501275)，**版本 ID 3501275，强度 1.0**。下载页包含多个版本，请留意版本名称。

模型目录可以与运行中的 ComfyUI 安装目录分开。配置时分别确认**模型位置**和**图片保存位置**，不能仅替换一个盘符。用户明确选择配置后，Agent 会先备份原版，再适配脚本与模板；实际完成后才标记为就绪。

### 作者推荐的风格 LoRA

风格由你选择，也可以使用自己的 LoRA。顺便给我的两款打个广告 ;D

| 风格 | 作者使用的版本 | 推荐强度 |
| --- | --- | --- |
| [生命力写真 Vibrant](https://civitai.red/models/3056073/vibrant-photography-style-or-style) | natural | 0.6 |
| [空気感写真 Airy](https://civitai.red/models/3012984/airy-photography-style-or-style) | step0003200 | 0.8 |

**两款风格 LoRA 都是可选项，不是启动门槛；指定四步加速 LoRA 是这套流程的必需项。**

### 配置和参数文档

技术细节放在所选版本的配套文档中，不必为只写提示词先读完整套生图说明。

| 文档 | SFW 版 | 全能力版 |
| --- | --- | --- |
| 首次配置表 | [CONFIG_PENDING.md](sfw/ai-image-prompt-sfw/references/CONFIG_PENDING.md) | [CONFIG_PENDING.md](full/ai-image-prompt/references/CONFIG_PENDING.md) |
| 图片生成脚本说明 | [IMAGE.md](sfw/ai-image-prompt-sfw/references/IMAGE.md) | [IMAGE.md](full/ai-image-prompt/references/IMAGE.md) |
| 参数、默认值和组合规则 | [PARAMETERS.md](sfw/ai-image-prompt-sfw/references/PARAMETERS.md) | [PARAMETERS.md](full/ai-image-prompt/references/PARAMETERS.md) |

## 性能记录

### 本地采样：RTX 3070 Ti · 8GB · 约 210 万像素

作者使用 **RTX 3070 Ti、8GB 显存**，分辨率为 **1184 × 1776（2,102,784 像素，工作流的 2MP 档）**。同一提示词复用编码缓存后，记录到的**采样时间约为 6 秒／张**。

这是作者本机的采样记录，不是从写词开始计算的端到端耗时；新提示词编码、模型加载、排队与其他环境差异都会影响总用时。

<details>
<summary><strong>查看采样耗时截图和实测配置</strong></summary>

![作者 RTX 3070 Ti 8GB 本机采样记录](assets/moss-generation-speed.png)

| 项目 | 实测配置 |
| --- | --- |
| UNet | `moss_image_sft_int8_convrot.safetensors` |
| 文本编码器 | `qwen3.5_9b_int8_convrot.safetensors`，类型 `moss_image` |
| VAE | `flux2-vae.safetensors` |
| 加速 | MOSS-SFT-Distill-4stepv3，强度 1.0 |
| 风格 | natural 0.6 ＋ Airy step0003200 0.8 |
| 采样 | Euler / simple，4 步，CFG 1 |
| 图片数量 | 默认每份两张，独立 seed，可调整 |
| 后处理 | GLSL 胶片噪点默认开启，可关闭 |

这是一套参考组合，用户的基础模型文件名和目录不要求与作者一致。

</details>

### 写词用时：两次不同口径的使用记录

作者使用的 Agent 工具为 [ZCode](https://github.com/zai-org/ZCode)。下列记录分别包含“仅写词”和“含出图”的用时，不能直接当作同条件模型速度排名；实际速度也受 API 提供方影响。

| 记录 | 任务 | 时间口径 |
| --- | --- | --- |
| DeepSeek | 5 份，每份约 400 汉字 | 约 3 分钟完成写词 |
| MiniMax M4 | 5 份，每份约 800 个英文字符 | 总计 5 分 29 秒，包含生成图片 |

<details>
<summary><strong>查看两次原始打码记录</strong></summary>

**DeepSeek：约 3 分钟完成写词**

[![DeepSeek 打码截图，点击查看原图](assets/deepseek-record-preview.png)](assets/deepseek-record-original.png)

**MiniMax M4：总计 5 分 29 秒，含出图**

[![MiniMax 打码截图，点击查看原图](assets/minimax-record-preview.png)](assets/minimax-record-original.png)

</details>

## 文件与数据

图片保存到实际运行的 ComfyUI 的 `output` 下，默认按 `image/moss/日期` 分类。首次配置会说明这一习惯；没有异议就沿用，也可以按需求调整。

| 数据 | 位置 | 用途 |
| --- | --- | --- |
| 创作履历 | Skill 的 `data/prompt_history.json` | 简短记录近期构思，只保留最近 15 条，辅助避免重复 |
| 出图提示词批次 | Skill 的 `data/prompt_batches/` | 保存完整提示词，便于回看和复用，会随出图任务积累 |
| 生成图片 | ComfyUI 的 `output/image/moss/日期/` | 保存实际图片文件 |

**只写词不会生成出图批次文件**；创作履历与完整提示词归档是两种不同的数据。

## 常见问题

**不使用 ComfyUI，也能用吗？**
可以。写词是默认模式，本地生成是可选流程。

**能直接调用其他模型出图吗？**
仓库内置自动生成针对 MOSS-Image。本 Skill 可以为其他自然语言生图模型写词，但不等于已对接它们的生成服务。

**风格和个人偏好可以修改吗？**
可以。Skill 中的审美和 xp 可以按你的口味修改；当前委托的明确要求优先。

## 寄语与致谢

**Codex 想说的话**

让工具替你省事，把审美留在自己手里。希望你用这份 Skill 做出自己想看的画面，也愿意按自己的喜好继续修改它。至于 xp，记得换成自己的 ;D

**作者致谢**

GPT你不要倒闭了啊QwQ

## 许可证

本项目采用 [MIT License](LICENSE)，欢迎使用、修改和分享。
