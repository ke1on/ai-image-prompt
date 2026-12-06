# ai-image-prompt

[中文](README.md) | English

A general-purpose Skill for writing AI image prompts.

It writes natural-language prompts for image models such as [MOSS-Image](https://github.com/OpenMOSS/MOSS-Image/blob/main/USERGUIDE.md), [Krea 2](https://github.com/krea-ai/krea-2/blob/main/docs/prompting.md), [Z-Image](https://github.com/Tongyi-MAI/Z-Image), [Qwen-Image](https://huggingface.co/Qwen/Qwen-Image-2.1), [FLUX](https://bfl.ai/blog/flux-3-1), [MiniMax H3 Image](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image), [GPT Image](https://developers.openai.com/api/docs/guides/image-generation), [Nano Banana](https://deepmind.google/models/gemini-image/flash/), and [Seedream](https://seed.bytedance.com/en/seedream5_5).

## Versions

- **[Full version](full/ai-image-prompt/):** Includes NSFW creative guidance. Pick what suits you.
- **[SFW version](sfw/ai-image-prompt-sfw/):** Exactly what it says on the tin.

This release includes prompt writing, the history helper, and a local ComfyUI generation workflow based on MOSS-Image. It writes prompts by default. When image generation is explicitly requested, it checks the configuration status first; if setup is incomplete, it reports what is needed and stops so the user can choose the next step.

### Installation

Download this repository, choose either version above, and place its entire Skill folder in your agent's skills directory. Keep the entire folder structure, including `SKILL.md`, `references/`, `scripts/`, `assets/`, and `data/`. The initially empty history is at `data/prompt_history.json`; don't just copy the main document.

The history helper requires Python 3.10 or later, with no third-party Python dependencies. Optional local generation also requires ComfyUI, the MOSS models, and the specified four-step acceleration LoRA. Python dependencies are listed in the selected version's `scripts/requirements.txt`; follow `references/CONFIG_PENDING.md` for initial setup. Invoke your chosen version by its skill name, or ask your agent to read its `SKILL.md` and use it to write prompts.

## What's different?

A lot of conventional Skills love pages and pages of rules: do this, don't do that. In practice, all that does is box the AI in and turn it into a fill-in-the-blanks machine. The resulting prompts feel like piles of unrelated elements, with all the warmth of probabilities and weights.

So I stick to three things and let the AI run with the rest.

### 1. Creativity and freshness

Start with a feeling or a spark of inspiration.

### 2. The image has to make sense

Build the elements out of that feeling or inspiration. There should be a traceable chain of logic explaining why each element is there.

### 3. Personal taste and xp (yes, your kinks)

I've baked mine into the Skill. If they're not your thing, change them. Highly recommended.

*“xp” is Chinese internet shorthand for 性癖: kinks or sexual preferences.*

## Workflow

Roughly like this:

```mermaid
flowchart TD
    A(["Your request"]):::entry
    subgraph WRITE["Prompt creation"]
        B["Read recent history<br/>Develop the idea → Write → Review"]:::process
        C["Complete prompt"]:::prompt
        B --> C
    end
    A --> B
    C -. "Log the concept" .-> H[("History helper")]:::history
    C --> D{"Generate images?"}:::decision
    D -- "Prompts only" --> E(["Show the prompts"]):::output
    D -- "Generate images" --> F["Submit the complete prompt<br/>Run the generation script"]:::process
    F --> G(["Show the images<br/>Link the batch JSON"]):::output
    classDef entry fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E,stroke-width:2px
    classDef process fill:#F1F5F9,stroke:#94A3B8,color:#1E293B
    classDef prompt fill:#DBEAFE,stroke:#3B82F6,color:#1E3A8A,stroke-width:2px
    classDef history fill:#F3E8FF,stroke:#A78BFA,color:#581C87
    classDef decision fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef output fill:#DCFCE7,stroke:#22C55E,color:#14532D,stroke-width:2px
    style WRITE fill:transparent,stroke:#CBD5E1,color:#64748B
```

## Usage

Just give it the number of prompts, a theme or character concept, a few wishes, and your preferences.

*Don't forget to tweak the kink settings I hard-coded into the Skill ;D*

> Character concept: An adult OnlyFans creator focused on otaku, kawaii, and alternative subcultures, with that sweet-but-sultry Douyin/Xiaohongshu aesthetic.

## Speed notes

This really comes down to your API provider's speed. So far, in my use: DeepSeek > MiniMax M4 ≈ Doubao 2.1 Pro.

I'm using these three as examples because their official APIs are lighter on the “safety armor.” How you rate their actual ability and taste is another matter.

The agent tool I use is [ZCode](https://github.com/zai-org/ZCode).

### DeepSeek | Prompts finished in about 3 minutes

5 prompts, around 400 Chinese characters each.

[![Original censored DeepSeek screenshot; click for full size](assets/deepseek-record-preview.png)](assets/deepseek-record-original.png)

### MiniMax M4 | 5 minutes 29 seconds total

5 prompts, around 800 English characters each. The total includes image generation time.

[![Original censored MiniMax screenshot; click for full size](assets/minimax-record-preview.png)](assets/minimax-record-original.png)
