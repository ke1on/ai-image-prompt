<div align="center">

# ai-image-prompt

一个通用的AI生图提示词写作SKILL，配套提供基于 **MOSS-Image + 本地 ComfyUI** 的图片生成流程。

[中文](README.md) · [English](README.en.md) · [快速开始](#快速开始) · [作品展示](#作品展示) · [MOSS-Image 本地出图](#moss-image-本地出图) · [MIT License](LICENSE)

</div>

---

## 项目概览

**默认只写词。** 需要时，也可以搭配本地 ComfyUI，用配套的 MOSS-Image 工作流直接出图。

### 提示词适用模型

可为 [MOSS-Image](https://github.com/OpenMOSS/MOSS-Image/blob/main/USERGUIDE.md)、[Krea 2](https://github.com/krea-ai/krea-2/blob/main/docs/prompting.md)、[Z-Image](https://github.com/Tongyi-MAI/Z-Image)、[Qwen-Image](https://huggingface.co/Qwen/Qwen-Image-2.1)、[FLUX](https://bfl.ai/blog/flux-3-1)、[MiniMax H3 Image](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image)、[GPT Image](https://developers.openai.com/api/docs/guides/image-generation)、[Nano Banana](https://deepmind.google/models/gemini-image/flash/)、[Seedream](https://seed.bytedance.com/en/seedream5_5) 等生图模型编写自然语言提示词。

## 有什么不同

传统的SKILL大多喜欢长篇幅的写规矩与选项，实际上这限制了AI的发挥，况且skill不可能囊括所有风格，选项和规矩越多，越容易让AI变成冰冷的填空机器，导致写出来的词几乎只是元素堆砌，概率与权重的失魂感扑面而来。

所以我只规定了4个方面

> 1、基本写词规则与实战技巧
>
> 2、如何保证画面逻辑性
>
> 3、如何保持给用户带来新鲜感
>
> 4、个人xp

## 快速开始

### 选择版本

- **[全能力版](https://github.com/ke1on/ai-image-prompt/tree/main/full/ai-image-prompt/)：** 包含NSFW创作指导，按需选择。
- **[SFW版](https://github.com/ke1on/ai-image-prompt/tree/main/sfw/ai-image-prompt-sfw/)：** 字面意思。

### 安装

[下载本仓库](https://github.com/ke1on/ai-image-prompt/archive/refs/heads/main.zip)，选择上方任一版本，将对应的**整个 Skill 文件夹**放入所用 Agent 的技能目录。保留文件夹结构，不要只复制 `SKILL.md`。

通过所选版本的技能名称调用，也可以直接请 Agent 读取它的 `SKILL.md`。履历工具需要 Python 3.10+，不需要第三方 Python 依赖；本地出图的额外准备见后文。

### 使用

只需要提示词数量，主题或者人设、适当许愿，以及你的偏好

*记得改SKILL里我写死的xp系统 ;D*

> 红色细框眼镜、某些特殊地方的痣（这个出现频率可以高一点，但不要太多，一张照片一个点就行）、足控、当然提起足控就离不开袜子控了

## 作品展示

### 实际操作截图（测试版）

给出需求，返回成图。下面是作者的一次实际操作截图。

<p align="center">
  <a href="assets/local-sfw-v3-in-action.png"><img src="assets/local-sfw-v3-in-action.png" width="720" alt="测试版实际操作：怪物猎人 Coser 聚餐"></a>
</p>

这次是《怪物猎人》Coser 大聚会：吃饭、赶场、躲雨，再一起玩个痛快。九张选图，来自两轮生成。点击预览图可查看原尺寸 PNG。

<details>
<summary><a name="gallery-toggle"><img src="assets/gallery-toggle.zh.svg" width="184" height="24" alt="展开作品画廊 · 9 张"></a></summary>

<p align="center"><strong>猎人们，先吃饭！</strong></p>

<p align="center">
  <a href="assets/showcase/hunters-feast.png"><img src="assets/showcase/hunters-feast-preview.jpg" width="800" alt="猎人们，先吃饭！" title="猎人们，先吃饭！"></a>
</p>

<p align="center"><strong>换个地方，像拍大片一样</strong></p>

<p align="center">
  <a href="assets/showcase/desert-expedition.png"><img src="assets/showcase/desert-expedition-preview.jpg" width="800" alt="沙海集结" title="沙海集结"></a>
</p>

<p align="center"><strong>赶场路上，也有小故事</strong></p>

<p align="center">
  <a href="assets/showcase/backstage-earring.png"><img src="assets/showcase/backstage-earring-preview.jpg" width="245" alt="出场前的小事" title="出场前的小事"></a>
  <a href="assets/showcase/rainy-umbrella.png"><img src="assets/showcase/rainy-umbrella-preview.jpg" width="245" alt="同撑一把伞" title="同撑一把伞"></a>
  <a href="assets/showcase/convention-escalator.png"><img src="assets/showcase/convention-escalator-preview.jpg" width="273" alt="全员到齐" title="全员到齐"></a>
</p>

<p align="center"><strong>装备穿好了，玩什么都行</strong></p>

<p align="center">
  <a href="assets/showcase/ice-rink.png"><img src="assets/showcase/ice-rink-preview.jpg" width="395" alt="冰场慢慢来" title="冰场慢慢来"></a>
  <a href="assets/showcase/climbing-wall.png"><img src="assets/showcase/climbing-wall-preview.jpg" width="395" alt="攀岩也要穿装备" title="攀岩也要穿装备"></a>
</p>

<p align="center">
  <a href="assets/showcase/dragon-wing-party.png"><img src="assets/showcase/dragon-wing-party-preview.jpg" width="315" alt="龙翼派对" title="龙翼派对"></a>
  <a href="assets/showcase/arcade-challenge.png"><img src="assets/showcase/arcade-challenge-preview.jpg" width="473" alt="来一拳！" title="来一拳！"></a>
</p>

<p align="center"><sub>冰场 · 攀岩 · 龙翼派对 · 街机挑战</sub></p>

</details>


## 工作流程

默认只写词，不读取生图文档、不检查生成环境。明确要求出图时，先按配置文件名判断是否就绪，再读取对应文档。

履历工具用于记录近期构思，供之后创作时参考。每两轮创作读取一次；写入时自动补上一条固定提醒，不占履历条数。

```mermaid
flowchart TD
    A(["用户需求"]):::entry --> B{"明确要求出图？"}:::decision
    B -- "否，默认只写词" --> C["构思画面 → 写词 → 整体检查"]:::process
    C --> D(["展示完整提示词"]):::output
    B -- "是" --> E{"配置是否就绪？"}:::decision
    E -- "未就绪" --> F["读取配置表<br/>报告必需资料与可选推荐<br/>结束，交由用户选择"]:::pending
    E -- "已就绪" --> G["读取 IMAGE 脚本说明书<br/>构思画面 → 写词 → 整体检查"]:::process
    G --> H["提交完整提示词<br/>脚本执行生成"]:::process
    H --> I(["展示图片<br/>附完整提示词批次 JSON 链接"]):::output
    classDef entry fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E,stroke-width:2px
    classDef process fill:#F1F5F9,stroke:#94A3B8,color:#1E293B
    classDef decision fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef pending fill:#FFF7ED,stroke:#FB923C,color:#9A3412
    classDef output fill:#DCFCE7,stroke:#22C55E,color:#14532D,stroke-width:2px
```

## MOSS-Image 本地出图

本 SKILL 有配套的 **MOSS-Image 工作流与本地 ComfyUI 生成流程**。

SFW 版一次写好整批 JSON，再直接调用脚本生成；每份可单独设置参数，履历由脚本自动记录。全能力版暂时保留原有逐份接收流程。

### 首次出图，需要准备什么？

这个工作流基于 **MOSS-Image**。先有能使用 MOSS 的本地 ComfyUI，再把这些信息告诉 Agent：

- **ComfyUI 在哪里**：安装位置；使用的地址不是默认本地地址时，也请说明。
- **MOSS 基础模型在哪里**：UNet、文本编码器、VAE 的实际位置。配套模型由你自行准备，仓库不附带模型权重。
- **指定加速 LoRA 是否已安装、放在哪里**：[MOSS-SFT-Distill-4stepv3](https://civitai.red/models/3006599/moss-image-turbo-loras?modelVersionId=3501275)，版本 ID **3501275**，推荐强度 **1.0**。页面有很多版本，注意选这个。

模型目录和运行中的 ComfyUI 可以分开，别把**模型位置**与**图片保存位置**混为一谈。

首次直接请求出图，如果还没配置好，Agent 会先报告“环境未配置”，告诉你缺什么，然后停下来。你可以提供路径并让它配置，也可以先准备模型，或者继续只写词；它不会顺势扫描磁盘、安装或替你启动配置。

确认让 Agent 配置后，它会备份原版，将脚本和工作流适配到你的本机环境；实际完成后才标记为就绪。具体配置交给 [配置表](https://github.com/ke1on/ai-image-prompt/blob/main/full/ai-image-prompt/references/CONFIG_PENDING.md)，SFW 版使用自己目录内的同名文件。

### 风格 LoRA 自选，顺便打个广告 ;D

| 风格 | 作者使用的版本 | 推荐强度 |
| --- | --- | --- |
| [生命力写真 Vibrant](https://civitai.red/models/3056073/vibrant-photography-style-or-style) | natural | 0.6 |
| [空気感写真 Airy](https://civitai.red/models/3012984/airy-photography-style-or-style) | step0003200 | 0.8 |

**风格 LoRA 可选，不是必装。** 不选就不启用；四步加速 LoRA 则是这套流程需要的。

### 配套文档

| 文档 | SFW 版 | 全能力版 |
| --- | --- | --- |
| 首次配置表 | [CONFIG_PENDING.md](sfw/ai-image-prompt-sfw/references/CONFIG_PENDING.md) | [CONFIG_PENDING.md](full/ai-image-prompt/references/CONFIG_PENDING.md) |
| 图片生成脚本说明 | [IMAGE.md](sfw/ai-image-prompt-sfw/references/IMAGE.md) | [IMAGE.md](full/ai-image-prompt/references/IMAGE.md) |
| 参数、默认值和组合规则 | [IMAGE.md](sfw/ai-image-prompt-sfw/references/IMAGE.md) | [PARAMETERS.md](full/ai-image-prompt/references/PARAMETERS.md) |

## 性能记录

### 本地出图速度

诸君瞩目一下这张图片，可以看到我的生成速度非常的哇塞，而我的配置只是简单的 **RTX 3070 Ti，8GB 显存**，跑的分辨率还是 **1184 × 1776（约 210 万像素，工作流的 2MP 档）**。

![作者 RTX 3070 Ti 8GB 本机生成耗时记录](assets/moss-generation-speed.png)

**同一提示词复用编码缓存后，采样约 6 秒一张。**

#### 实测配置与默认参数

| 项目 | 作者使用的配置 |
| --- | --- |
| 显卡 | RTX 3070 Ti，8GB 显存 |
| UNet | `moss_image_sft_int8_convrot.safetensors` |
| 文本编码器 | `qwen3.5_9b_int8_convrot.safetensors`，类型 `moss_image` |
| VAE | `flux2-vae.safetensors` |
| 加速 | MOSS-SFT-Distill-4stepv3，强度 1.0 |
| 风格 | natural 0.6 ＋ Airy step0003200 0.8 |
| 采样 | Euler / simple，4 步，CFG 1 |
| 尺寸 | 2:3，1184 × 1776，共 2,102,784 像素 |
| 张数 | 默认每份提示词两张，独立 seed，可调整 |
| 胶片噪点 | 默认开启，可关闭 |

这是我的实测组合，基础模型的文件名和目录不要求与你的一模一样。分辨率、张数等可按需调整，完整选项见上方所选版本的参数文档。

### 写词速度记录

其实这个还是看api提供方的速度，目前来看，DeepSeek > Minimax m4 ≈ Doubao2.1 pro

举例这三个的模型是因为它们的官方api甲比较薄，模型实际能力与审美因人而异。

我使用的agent工具是[ZCode](https://github.com/zai-org/ZCode)。

#### DeepSeek｜约3分钟完成写词

5份提示词，每份约400汉字。

[![DeepSeek 原始打码截图，点击查看原图](assets/deepseek-record-preview.png)](assets/deepseek-record-original.png)

#### MiniMax M4｜总计5分29秒（含出图）

5份提示词，每份约800个英文字符，包含生成图片的时间。

[![MiniMax 原始打码截图，点击查看原图](assets/minimax-record-preview.png)](assets/minimax-record-original.png)

## 文件与数据

图片保存到你实际运行的 ComfyUI 的 `output` 下，默认再按 `image/moss/日期` 分类；这是我的个人习惯，首次配置时会告知你，没有异议就沿用。

出图时会在 Skill 的 `data/prompt_batches/` 保留完整提示词批次 JSON，方便回看和复用，长期使用会逐渐积累。**只写词不会生成这些出图批次文件**；

云端 ComfyUI 请自行适配，这里提供的是本地流程。都用云端了，这点折腾想必难不倒诸君。

## 寄语与致谢

### Codex 想说的话

让工具替你省事，把审美留在自己手里。希望你用这份 Skill 做出自己想看的画面，也愿意按自己的喜好继续修改它。至于 xp，记得换成自己的 ;D

### 作者致谢

GPT你不要倒闭了啊QwQ

## 许可证

[MIT License](LICENSE)
