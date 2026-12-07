<div align="center">

# ai-image-prompt

A general-purpose Skill for writing AI image prompts, with an optional **MOSS-Image + local ComfyUI** image-generation workflow.

[中文](README.md) · [English](README.en.md) · [Quick start](#quick-start) · [Showcase](#showcase) · [Local generation with MOSS-Image](#local-generation-with-moss-image) · [MIT License](LICENSE)

</div>

---

## Overview

**Prompts only by default.** When you want images too, you can use the included MOSS-Image workflow with a local ComfyUI instance.

### Models for prompt writing

It writes natural-language prompts for image models such as [MOSS-Image](https://github.com/OpenMOSS/MOSS-Image/blob/main/USERGUIDE.md), [Krea 2](https://github.com/krea-ai/krea-2/blob/main/docs/prompting.md), [Z-Image](https://github.com/Tongyi-MAI/Z-Image), [Qwen-Image](https://huggingface.co/Qwen/Qwen-Image-2.1), [FLUX](https://bfl.ai/blog/flux-3-1), [MiniMax H3 Image](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image), [GPT Image](https://developers.openai.com/api/docs/guides/image-generation), [Nano Banana](https://deepmind.google/models/gemini-image/flash/), and [Seedream](https://seed.bytedance.com/en/seedream5_5).

## What's different?

Conventional Skills tend to go on at length about rules and options, which ends up limiting what the AI can do. No Skill can cover every style anyway. The more rules and options you pile on, the easier it is to turn the AI into a cold fill-in-the-blanks machine. The resulting prompts feel like heaps of unrelated elements, a soulless jumble of probabilities and weights.

So I only lay out four aspects:

> 1. Basic prompt-writing rules and practical techniques
>
> 2. How to keep the image logically coherent
>
> 3. How to keep bringing the user fresh ideas
>
> 4. Personal xp (yes, my kinks)

*“xp” is Chinese internet shorthand for 性癖: kinks or sexual preferences.*

## Quick start

### Choose a version

- **[Full version](https://github.com/ke1on/ai-image-prompt/tree/main/full/ai-image-prompt/):** Includes NSFW creative guidance. Pick what suits you.
- **[SFW version](https://github.com/ke1on/ai-image-prompt/tree/main/sfw/ai-image-prompt-sfw/):** Exactly what it says on the tin.

### Installation

[Download this repository](https://github.com/ke1on/ai-image-prompt/archive/refs/heads/main.zip), choose either version above, and place its **entire Skill folder** in your agent's skills directory. Keep the folder structure intact; don't just copy `SKILL.md`.

Invoke your chosen version by its skill name, or ask your agent to read its `SKILL.md`. The history helper requires Python 3.10+ with no third-party Python dependencies. The extra setup for local generation is covered below.

### Usage

Just give it the number of prompts, a theme or character concept, a few wishes, and your preferences.

*Don't forget to make the xp settings I hard-coded into the Skill your own ;D*

> Thin red-framed glasses, beauty marks in certain special places (these can appear a little more often, but don’t overdo it—one spot per photo is enough), a thing for feet, and of course, you can’t talk about a foot fetish without a sock fetish.

## Showcase

### In actual use (test version)

A request followed by generated images. Below is a screenshot from an actual run by the author.

<p align="center">
  <a href="assets/local-sfw-v3-in-action.png"><img src="assets/local-sfw-v3-in-action.png" width="720" alt="Test version in actual use: a Monster Hunter cosplay dinner"></a>
</p>

A Monster Hunter cosplay gathering: dinner, convention crowds, a shared umbrella, and some time to play. Nine picks from two generation batches. Click any preview for the full-size PNG.

<details>
<summary><a name="gallery-toggle"><img src="assets/gallery-toggle.en.svg" width="232" height="24" alt="Open the gallery · 9 images"></a></summary>

<p align="center"><strong>Hunters, dinner first!</strong></p>

<p align="center">
  <a href="assets/showcase/hunters-feast.png"><img src="assets/showcase/hunters-feast-preview.jpg" width="800" alt="Hunters, dinner first!" title="Hunters, dinner first!"></a>
</p>

<p align="center"><strong>A change of scenery</strong></p>

<p align="center">
  <a href="assets/showcase/desert-expedition.png"><img src="assets/showcase/desert-expedition-preview.jpg" width="800" alt="Across the dunes" title="Across the dunes"></a>
</p>

<p align="center"><strong>Little moments between appearances</strong></p>

<p align="center">
  <a href="assets/showcase/backstage-earring.png"><img src="assets/showcase/backstage-earring-preview.jpg" width="245" alt="One last detail" title="One last detail"></a>
  <a href="assets/showcase/rainy-umbrella.png"><img src="assets/showcase/rainy-umbrella-preview.jpg" width="245" alt="Sharing an umbrella" title="Sharing an umbrella"></a>
  <a href="assets/showcase/convention-escalator.png"><img src="assets/showcase/convention-escalator-preview.jpg" width="273" alt="Everyone is here" title="Everyone is here"></a>
</p>

<p align="center"><strong>All geared up for a little fun</strong></p>

<p align="center">
  <a href="assets/showcase/ice-rink.png"><img src="assets/showcase/ice-rink-preview.jpg" width="395" alt="Taking it slow on the ice" title="Taking it slow on the ice"></a>
  <a href="assets/showcase/climbing-wall.png"><img src="assets/showcase/climbing-wall-preview.jpg" width="395" alt="Armored and climbing" title="Armored and climbing"></a>
</p>

<p align="center">
  <a href="assets/showcase/dragon-wing-party.png"><img src="assets/showcase/dragon-wing-party-preview.jpg" width="315" alt="Dragon-wing party" title="Dragon-wing party"></a>
  <a href="assets/showcase/arcade-challenge.png"><img src="assets/showcase/arcade-challenge-preview.jpg" width="473" alt="One good punch!" title="One good punch!"></a>
</p>

<p align="center"><sub>Ice skating · Climbing · Dragon-wing party · Arcade challenge</sub></p>

</details>


## Workflow

It writes prompts by default, without reading generation documents or checking the generation environment. When you explicitly request images, it checks the configuration filenames for readiness before reading the relevant document.

The history helper records recent concepts for reference in later creations. The agent reads it every other creative round; each write adds one fixed reminder without using a history slot.

```mermaid
flowchart TD
    A(["Your request"]):::entry --> B{"Images explicitly requested?"}:::decision
    B -- "No: prompts only by default" --> C["Develop the idea → Write → Review"]:::process
    C --> D(["Show the complete prompts"]):::output
    B -- "Yes" --> E{"Configuration ready?"}:::decision
    E -- "Not ready" --> F["Read the configuration sheet<br/>Report requirements and optional recommendations<br/>Stop and let the user choose"]:::pending
    E -- "Ready" --> G["Read the IMAGE script guide<br/>Develop the idea → Write → Review"]:::process
    G --> H["Submit complete prompts<br/>Let the scripts generate images"]:::process
    H --> I(["Show the images<br/>Link the batch JSON containing full prompts"]):::output
    classDef entry fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E,stroke-width:2px
    classDef process fill:#F1F5F9,stroke:#94A3B8,color:#1E293B
    classDef decision fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef pending fill:#FFF7ED,stroke:#FB923C,color:#9A3412
    classDef output fill:#DCFCE7,stroke:#22C55E,color:#14532D,stroke-width:2px
```

## Local generation with MOSS-Image

This Skill includes a **MOSS-Image workflow and generation scripts for local ComfyUI**.

The SFW version writes the whole batch to JSON, then calls the generation script directly. Each prompt can have its own parameters, and the script records the brief history automatically. The full version currently keeps its existing one-at-a-time receiver flow.

### What do you need for your first generation?

This workflow is based on **MOSS-Image**. Start with a local ComfyUI setup that supports MOSS, then tell your agent:

- **Where ComfyUI is installed.** If its address differs from the default local address, provide that too.
- **Where the MOSS base models are stored:** the UNet, text encoder, and VAE. You supply the required models; this repository does not include model weights.
- **Whether the specified acceleration LoRA is installed, and where:** [MOSS-SFT-Distill-4stepv3](https://civitai.red/models/3006599/moss-image-turbo-loras?modelVersionId=3501275), version ID **3501275**, recommended strength **1.0**. The page has several versions, so choose this one.

Your model directory can be separate from the running ComfyUI installation. Keep **model locations** and **image output locations** distinct.

If you request images before setup is complete, the agent reports that the environment is not configured, tells you what's missing, and stops. You can provide paths and ask it to configure the workflow, prepare the models first, or keep writing prompts. It won't take that image request as permission to scan your drives, install things, or start configuration.

Once you explicitly ask it to configure the workflow, it backs up the original and adapts the scripts and workflow to your machine. It marks the setup ready only after that work is complete. The details belong in the [configuration sheet](https://github.com/ke1on/ai-image-prompt/blob/main/full/ai-image-prompt/references/CONFIG_PENDING.md); the SFW version uses the file of the same name in its own folder.

### Choose your style LoRAs — and let me plug mine ;D

| Style | Version I use | Recommended strength |
| --- | --- | --- |
| [Vibrant Photography](https://civitai.red/models/3056073/vibrant-photography-style-or-style) | natural | 0.6 |
| [Airy Photography](https://civitai.red/models/3012984/airy-photography-style-or-style) | step0003200 | 0.8 |

**Style LoRAs are optional.** If you don't choose any, none are enabled. The four-step acceleration LoRA is required for this workflow.

### References

| Document | SFW | Full |
| --- | --- | --- |
| Initial configuration sheet | [CONFIG_PENDING.md](sfw/ai-image-prompt-sfw/references/CONFIG_PENDING.md) | [CONFIG_PENDING.md](full/ai-image-prompt/references/CONFIG_PENDING.md) |
| Generation script guide | [IMAGE.md](sfw/ai-image-prompt-sfw/references/IMAGE.md) | [IMAGE.md](full/ai-image-prompt/references/IMAGE.md) |
| Parameters, defaults, and combinations | [IMAGE.md](sfw/ai-image-prompt-sfw/references/IMAGE.md) | [PARAMETERS.md](full/ai-image-prompt/references/PARAMETERS.md) |

## Performance notes

### Local generation speed

Ladies and gentlemen, take a look at this. These generation times are pretty sweet, and I'm running just an **RTX 3070 Ti with 8GB VRAM**, at **1184 × 1776 (about 2.1 million pixels, the workflow's 2MP setting)**.

![Generation timing on the author's RTX 3070 Ti 8GB system](assets/moss-generation-speed.png)

**With the same prompt and cached text encoding, sampling takes about 6 seconds per image.**

#### Tested configuration and default settings

| Item | My setup |
| --- | --- |
| GPU | RTX 3070 Ti, 8GB VRAM |
| UNet | `moss_image_sft_int8_convrot.safetensors` |
| Text encoder | `qwen3.5_9b_int8_convrot.safetensors`, type `moss_image` |
| VAE | `flux2-vae.safetensors` |
| Acceleration | MOSS-SFT-Distill-4stepv3, strength 1.0 |
| Style | natural 0.6 + Airy step0003200 0.8 |
| Sampling | Euler / simple, 4 steps, CFG 1 |
| Dimensions | 2:3, 1184 × 1776, 2,102,784 pixels total |
| Image count | Two images per prompt by default, independent seeds; adjustable |
| Film grain | Enabled by default; can be disabled |

This is the combination I tested. Your base-model filenames and directory layout don't have to match mine exactly. Resolution, image count, and other settings can be adjusted; the full options are in the parameter reference linked above for your chosen version.

### Prompt-writing speed notes

This really comes down to your API provider's speed. So far, in my use: DeepSeek > MiniMax M4 ≈ Doubao 2.1 Pro.

I'm using these three as examples because their official APIs are lighter on the “safety armor.” How you rate their actual ability and taste is another matter.

The agent tool I use is [ZCode](https://github.com/zai-org/ZCode).

#### DeepSeek | Prompts finished in about 3 minutes

5 prompts, around 400 Chinese characters each.

[![Original censored DeepSeek screenshot; click for full size](assets/deepseek-record-preview.png)](assets/deepseek-record-original.png)

#### MiniMax M4 | 5 minutes 29 seconds total (including generation)

5 prompts, around 800 English characters each. The total includes image generation time.

[![Original censored MiniMax screenshot; click for full size](assets/minimax-record-preview.png)](assets/minimax-record-original.png)

## Files and data

Images are saved under the `output` directory of the ComfyUI instance you're actually running, with an `image/moss/date` subfolder by default. That's my personal filing habit; the agent will mention it during initial setup and keep it unless you prefer otherwise.

Generation saves batch JSON files containing the full prompts in the Skill's `data/prompt_batches/` folder so you can review and reuse them. These accumulate over time. **Writing prompts alone does not create these generation batch files.**

For cloud ComfyUI, you'll need to adapt things yourself. This is a local workflow. If you're already using cloud ComfyUI, I trust a little tinkering won't scare you off.

## A few words and thanks

### A note from Codex

Let the tools handle the chores, and keep your taste your own. I hope this Skill helps you make the images you want to see, and that you'll keep changing it to suit yourself. As for the xp settings, remember to put your own in ;D

### Thanks from the author

GPT, please don't go bust on me QwQ

## License

[MIT License](LICENSE)
