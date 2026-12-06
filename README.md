# ai-image-prompt

中文 | [English](README.en.md)

一个通用的AI生图提示词写作SKILL。

可为 [MOSS-Image](https://github.com/OpenMOSS/MOSS-Image/blob/main/USERGUIDE.md)、[Krea 2](https://github.com/krea-ai/krea-2/blob/main/docs/prompting.md)、[Z-Image](https://github.com/Tongyi-MAI/Z-Image)、[Qwen-Image](https://huggingface.co/Qwen/Qwen-Image-2.1)、[FLUX](https://bfl.ai/blog/flux-3-1)、[MiniMax H3 Image](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image)、[GPT Image](https://developers.openai.com/api/docs/guides/image-generation)、[Nano Banana](https://deepmind.google/models/gemini-image/flash/)、[Seedream](https://seed.bytedance.com/en/seedream5_5) 等生图模型编写自然语言提示词。

## 版本

- **[全能力版](full/ai-image-prompt/)：** 包含NSFW创作指导，按需选择。
- **[SFW版](sfw/ai-image-prompt-sfw/)：** 字面意思。

本次发布包含提示词写作、履历工具，以及基于 MOSS-Image 的本地 ComfyUI 出图流程。默认只写词；明确要求出图时，先检查配置状态，未配置则报告所需资料并结束，由用户选择下一步。

### 安装

下载本仓库，选择上方任一版本，将对应的整个 Skill 文件夹放入所用 Agent 的技能目录。请保留整个目录结构，包括 `SKILL.md`、`references/`、`scripts/`、`assets/` 和 `data/`；初始空履历位于 `data/prompt_history.json`，不要只复制主文档。

履历工具需要 Python 3.10 或更高版本，无第三方 Python 依赖。可选的本地出图流程还需要 ComfyUI、MOSS 配套模型和指定的四步加速 LoRA，Python 依赖见所选版本的 `scripts/requirements.txt`；首次配置时按 `references/CONFIG_PENDING.md` 提示处理。通过所选版本的技能名称调用，也可以直接请 Agent 读取其 `SKILL.md` 并按它写词。

## 有什么不同

目前来讲，传统的SKILL大多喜欢长篇幅的规定这规定那的，实际上这反倒限制了AI的思维，让它变成了一台填空机器，导致写出来的词几乎只是元素堆砌，概率与权重的冰冷感扑面而来。

所以我只约定了三件事，其余都交给AI自由发挥。

### 1、创意与新鲜感

先思考一个感觉\灵感。

### 2、画面要讲逻辑

由这个感觉\灵感出发，思考元素的出现，元素的出现必须要有逻辑链条可以验证。

### 3、个人喜好与xp

这点我写进了SKILL里，如果你觉得不对味，可以修改，非常建议。

## 工作流程

大体如下

```mermaid
flowchart TD
    A(["用户需求"]):::entry
    subgraph WRITE["提示词创作"]
        B["读取近期履历<br/>构思画面 → 写词 → 整体检查"]:::process
        C["完整提示词"]:::prompt
        B --> C
    end
    A --> B
    C -. "记录本次构思" .-> H[("履历工具")]:::history
    C --> D{"是否需要跑图？"}:::decision
    D -- "仅写词" --> E(["展示提示词"]):::output
    D -- "需要跑图" --> F["提交完整提示词<br/>调用生成脚本"]:::process
    F --> G(["展示图片<br/>附本批次 JSON 链接"]):::output
    classDef entry fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E,stroke-width:2px
    classDef process fill:#F1F5F9,stroke:#94A3B8,color:#1E293B
    classDef prompt fill:#DBEAFE,stroke:#3B82F6,color:#1E3A8A,stroke-width:2px
    classDef history fill:#F3E8FF,stroke:#A78BFA,color:#581C87
    classDef decision fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef output fill:#DCFCE7,stroke:#22C55E,color:#14532D,stroke-width:2px
    style WRITE fill:transparent,stroke:#CBD5E1,color:#64748B
```

## 使用

只需要提示词数量，主题或者人设、适当许愿，以及你的偏好

*记得改SKILL里我写死的xp系统 ;D*

> 人设：成年only fans 博主，主攻宅、 Kawaii、亚文化，且符合抖音小红书的纯欲风格。

## 速度记录

其实这个还是看api提供方的速度，目前来看，DeepSeek > Minimax m4 ≈ Doubao2.1 pro

举例这三个的模型是因为它们的官方api甲比较薄，模型实际能力与审美因人而异。

我使用的agent工具是[ZCode](https://github.com/zai-org/ZCode)。

### DeepSeek｜约3分钟完成写词

5份提示词，每份约400汉字。

[![DeepSeek 原始打码截图，点击查看原图](assets/deepseek-record-preview.png)](assets/deepseek-record-original.png)

### MiniMax M4｜总计5分29秒

5份提示词，每份约800个英文字符，包含生成图片的时间。

[![MiniMax 原始打码截图，点击查看原图](assets/minimax-record-preview.png)](assets/minimax-record-original.png)

