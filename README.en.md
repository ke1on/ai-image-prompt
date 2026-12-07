<div align="center">

# ai-image-prompt

**Turn an idea into an image with coherence and something new to see.**

A general-purpose image-prompt Skill · Includes an optional MOSS-Image workflow for local ComfyUI

[中文](README.md) · [English](README.en.md) · [Quick start](#quick-start) · [Showcase](#showcase) · [Local generation](#local-generation) · [MIT License](LICENSE)

</div>

---

## Overview

`ai-image-prompt` helps an agent develop a theme, character concept, mood, or vague idea into a complete natural-language image prompt. It focuses on why the image makes sense, how its elements lead to one another, and how successive creations can keep offering something fresh.

**It writes prompts by default.** For automatic image generation, use the included **MOSS-Image + local ComfyUI** workflow. These are two modes of use; installing the Skill does not automatically start generation.

| Mode | What you provide | What you receive |
| --- | --- | --- |
| Prompt creation | A count, theme or character, preferences—or permission to improvise | Complete prompts you can copy |
| Local generation | An explicit image request and a configured local MOSS environment | Images, numbers/titles, and a batch JSON link containing the full prompts |

Prompt writing targets natural-language image models. **The included generation integration is for local MOSS-Image**, not an API integration for every model listed below.

<details>
<summary><strong>Models and creative formats</strong></summary>

It can write natural-language prompts for [MOSS-Image](https://github.com/OpenMOSS/MOSS-Image/blob/main/USERGUIDE.md), [Krea 2](https://github.com/krea-ai/krea-2/blob/main/docs/prompting.md), [Z-Image](https://github.com/Tongyi-MAI/Z-Image), [Qwen-Image](https://huggingface.co/Qwen/Qwen-Image-2.1), [FLUX](https://bfl.ai/blog/flux-3-1), [MiniMax H3 Image](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image), [GPT Image](https://developers.openai.com/api/docs/guides/image-generation), [Nano Banana](https://deepmind.google/models/gemini-image/flash/), and [Seedream](https://seed.bytedance.com/en/seedream5_5).

Creative uses include photographic portraits, character imagery, illustration, posters, infographics, and images containing text. Adapt the wording to the capabilities of the target model.

</details>

## Showcase

Six generation examples supplied by the author. The gallery is collapsed by default; expand it when you want to browse. Click any preview for the original PNG. Results also depend on the model, LoRAs, and sampling settings used.

<details>
<summary><strong>Open the gallery · 6 images</strong></summary>

<p align="center">
  <a href="assets/showcase/paddy-dragon.png"><img src="assets/showcase/paddy-dragon-preview.jpg" width="250" alt="Dusk in the paddies" title="Dusk in the paddies"></a>
  <a href="assets/showcase/golden-cavern.png"><img src="assets/showcase/golden-cavern-preview.jpg" width="250" alt="Golden cavern" title="Golden cavern"></a>
  <a href="assets/showcase/flower-meadow.png"><img src="assets/showcase/flower-meadow-preview.jpg" width="250" alt="Sunlit meadow" title="Sunlit meadow"></a>
</p>
<p align="center">
  <a href="assets/showcase/snowy-shrine.png"><img src="assets/showcase/snowy-shrine-preview.jpg" width="250" alt="Firelight in the snow" title="Firelight in the snow"></a>
  <a href="assets/showcase/underwater-ruins.png"><img src="assets/showcase/underwater-ruins-preview.jpg" width="250" alt="Underwater ruins" title="Underwater ruins"></a>
  <a href="assets/showcase/market-chase.png"><img src="assets/showcase/market-chase-preview.jpg" width="250" alt="Market chase" title="Market chase"></a>
</p>

<p align="center"><sub>Dusk in the paddies · Golden cavern · Sunlit meadow · Firelight in the snow · Underwater ruins · Market chase</sub></p>

</details>

## Quick start

### 1. Choose a version and install

| Version | Skill name | Intended use |
| --- | --- | --- |
| [SFW](sfw/ai-image-prompt-sfw/) | `ai-image-prompt-sfw` | General image-prompt creation |
| [Full](full/ai-image-prompt/) | `ai-image-prompt` | Includes NSFW creative guidance; choose as appropriate |

[Download the repository ZIP](https://github.com/ke1on/ai-image-prompt/archive/refs/heads/main.zip) and place the **entire chosen Skill folder** in your agent's skills directory. Keep `references/`, `scripts/`, `assets/`, and `data/` intact; don't copy only `SKILL.md`. The installation location depends on your agent. Choose either version.

The history helper requires **Python 3.10+**, without third-party Python packages. Extra requirements for image generation are covered under [Local generation](#local-generation).

### 2. Give it a creative direction

Invoke the Skill by its chosen name, or ask your agent to read its `SKILL.md`. For example, with the SFW version:

```text
/ai-image-prompt-sfw
Write three image prompts. Choose the themes freely.
Direction: women, high-quality photographic portraits.
Make the people, photographic approaches, and moods noticeably different.
Prompts only; do not generate images.
```

A clear count, theme/character, purpose, and preferences help the agent respond to your intent. Leave unspecified choices open for it to design.

### 3. Request images when you want them

Once the local environment is configured:

```text
/ai-image-prompt-sfw
Create five freely themed portrait prompts and generate images with the local MOSS workflow.
Two images per prompt. Develop and submit each prompt separately;
do not wait for the preceding images to finish.
```

If setup is incomplete, the agent reports what is missing and ends that generation task so you can choose whether to configure it. An image request is not automatically treated as permission to install or configure things.

## What's different?

Conventional Skills tend to go on at length about rules and options, which ends up limiting what the AI can do. No Skill can cover every style anyway. The more rules and options you pile on, the easier it is to turn the AI into a cold fill-in-the-blanks machine. The resulting prompts feel like heaps of unrelated elements, a soulless jumble of probabilities and weights.

So I only lay out four aspects:

| Aspect | What it addresses |
| --- | --- |
| **Basic prompt-writing rules and practical techniques** | Establish a complete image before expanding its important details; use natural language, photographic terminology, and familiar model vocabulary as needed. |
| **Image coherence** | Develop elements from a feeling and situation, then actions from their relationships. Turn narrative into visible clues rather than a story that exists only in the prose. |
| **Continued freshness** | Refer to recent history and the concepts already completed in this batch. Watch for people, photographic approaches, ideas, and moods becoming the same formula. |
| **Personal xp** | Treat the author's taste and preferences as creative flavor. Change what doesn't suit you; the user's explicit current request takes priority. |

*Remember to make the xp settings I hard-coded into the Skill your own ;D*
*“xp” is Chinese internet shorthand for 性癖: kinks or sexual preferences.*

## Workflow

**For prompts only**, it does not read generation documents or check the generation environment. It develops and reviews the image concept, then delivers the prompt.

**When images are explicitly requested**, it checks configuration filenames first. It reads the script guide only when `CONFIG_READY.md` is the sole state file. Otherwise, it reads the pending configuration sheet where applicable, reports requirements, and stops for the user's choice. Missing or conflicting state files also cause it to stop and report.

For multiple new prompts: develop one → write and review → submit independently → consider the next. Compare against already-read history and completed concepts, without locking in every theme upfront or waiting for preceding images to finish. Existing complete prompts are submitted as supplied.

During generation, writing a prompt into the queue/batch JSON completes delivery of its text. **The final reply shows images, numbers/titles, and the JSON link without repeating the full prompts**, unless the user explicitly requests them.

<details>
<summary><strong>View the flowchart</strong></summary>

```mermaid
flowchart TD
    A[User request] --> B{Images explicitly requested?}
    B -- No --> C[Develop · Write · Review]
    C --> D[Deliver complete prompts]
    B -- Yes --> E{Configuration state}
    E -- Not ready or invalid --> F[Report requirements or state issue · Stop]
    E -- Ready --> G[Read the script guide]
    G --> H[Develop one concept · Write · Review]
    H --> I[Submit independently · Generate in background]
    I -- More prompts --> J[Compare completed concepts · Check freshness]
    J --> H
    I -- All submitted --> K[Wait for completion · Show images and JSON link]
```

</details>

## Local generation

The included workflow uses **MOSS-Image + local ComfyUI**. You supply the model weights; they are not included in this repository. Cloud ComfyUI requires your own adaptation.

### What initial setup needs

| Item | Information to provide | Required? |
| --- | --- | --- |
| ComfyUI | Installation location; instance address if it differs from the local default | Yes |
| MOSS base models | Actual locations of the UNet, text encoder, and VAE | Yes |
| Four-step acceleration LoRA | Whether the specified version is installed, and where | Yes |
| Style LoRAs | Your choice, file locations, and strengths | Optional; none enabled if unselected |

Use [MOSS-SFT-Distill-4stepv3](https://civitai.red/models/3006599/moss-image-turbo-loras?modelVersionId=3501275), **version ID 3501275, strength 1.0**. The download page has several versions, so check the version name.

The model directory may be separate from the running ComfyUI installation. Configure **model locations** and **image output locations** separately rather than just changing a drive letter. Once you explicitly choose setup, the agent backs up the original and adapts the scripts and template. It marks the environment ready only after that work is complete.

### The author's style LoRAs

Choose the styles you want, or use your own. And let me plug my two while we're here ;D

| Style | Version used by the author | Recommended strength |
| --- | --- | --- |
| [Vibrant Photography](https://civitai.red/models/3056073/vibrant-photography-style-or-style) | natural | 0.6 |
| [Airy Photography](https://civitai.red/models/3012984/airy-photography-style-or-style) | step0003200 | 0.8 |

**Both style LoRAs are optional. The specified four-step acceleration LoRA is required for this workflow.**

### Configuration and parameter references

Technical details live in your chosen version's references. Writing prompts alone does not require reading the full generation documentation.

| Document | SFW | Full |
| --- | --- | --- |
| Initial configuration sheet | [CONFIG_PENDING.md](sfw/ai-image-prompt-sfw/references/CONFIG_PENDING.md) | [CONFIG_PENDING.md](full/ai-image-prompt/references/CONFIG_PENDING.md) |
| Generation script guide | [IMAGE.md](sfw/ai-image-prompt-sfw/references/IMAGE.md) | [IMAGE.md](full/ai-image-prompt/references/IMAGE.md) |
| Parameters, defaults, and combinations | [PARAMETERS.md](sfw/ai-image-prompt-sfw/references/PARAMETERS.md) | [PARAMETERS.md](full/ai-image-prompt/references/PARAMETERS.md) |

## Performance notes

### Local sampling: RTX 3070 Ti · 8GB · about 2.1MP

The author's setup uses an **RTX 3070 Ti with 8GB VRAM**, at **1184 × 1776 (2,102,784 pixels, the workflow's 2MP setting)**. With the same prompt and reused text-encoding cache, the recorded **sampling time is about 6 seconds per image**.

This is a local sampling measurement, not an end-to-end time beginning with prompt writing. Encoding a new prompt, loading models, queueing, and differences between environments affect total time.

<details>
<summary><strong>View the timing screenshot and tested configuration</strong></summary>

![Sampling timing on the author's RTX 3070 Ti 8GB system](assets/moss-generation-speed.png)

| Item | Tested configuration |
| --- | --- |
| UNet | `moss_image_sft_int8_convrot.safetensors` |
| Text encoder | `qwen3.5_9b_int8_convrot.safetensors`, type `moss_image` |
| VAE | `flux2-vae.safetensors` |
| Acceleration | MOSS-SFT-Distill-4stepv3, strength 1.0 |
| Style | natural 0.6 + Airy step0003200 0.8 |
| Sampling | Euler / simple, 4 steps, CFG 1 |
| Image count | Two per prompt by default, independent seeds; adjustable |
| Post-processing | GLSL film grain on by default; can be disabled |

This is a reference combination; your base-model filenames and directories do not have to match the author's.

</details>

### Prompt-writing times: two records with different scopes

The author uses [ZCode](https://github.com/zai-org/ZCode). These records measure prompt writing alone and a task that includes image generation, respectively. They are not a controlled model-speed ranking; the API provider also affects actual speed.

| Record | Task | What the time includes |
| --- | --- | --- |
| DeepSeek | Five prompts, about 400 Chinese characters each | Prompt writing finished in about 3 minutes |
| MiniMax M4 | Five prompts, about 800 English characters each | 5 minutes 29 seconds total, including image generation |

<details>
<summary><strong>View the two original censored records</strong></summary>

**DeepSeek: prompts finished in about 3 minutes**

[![Censored DeepSeek screenshot; click for full size](assets/deepseek-record-preview.png)](assets/deepseek-record-original.png)

**MiniMax M4: 5 minutes 29 seconds total, including generation**

[![Censored MiniMax screenshot; click for full size](assets/minimax-record-preview.png)](assets/minimax-record-original.png)

</details>

## Files and data

Images go under the running ComfyUI instance's `output` folder, grouped by `image/moss/date` by default. Initial setup explains that filing convention; keep it or choose another location.

| Data | Location | Purpose |
| --- | --- | --- |
| Creative history | Skill's `data/prompt_history.json` | Brief recent concepts; retains the latest 15 entries to help avoid repetition |
| Generation prompt batches | Skill's `data/prompt_batches/` | Full prompts for review and reuse; accumulate with generation tasks |
| Generated images | ComfyUI's `output/image/moss/date/` | The actual image files |

**Writing prompts alone does not create generation batch files.** Creative history and full-prompt archives are different data.

## FAQ

**Can I use it without ComfyUI?**
Yes. Prompt writing is the default; local generation is optional.

**Can it generate directly with other models?**
The included integration targets MOSS-Image. It can write prompts for other natural-language image models without being connected to their generation services.

**Can I change the style and preferences?**
Yes. Change the Skill's taste and xp settings to suit yourself. The user's explicit current request takes priority.

## A few words and thanks

**A note from Codex**

Let the tools handle the chores, and keep your taste your own. I hope this Skill helps you make the images you want to see, and that you'll keep changing it to suit yourself. As for the xp settings, remember to put your own in ;D

**Thanks from the author**

GPT, please don't go bust on me QwQ

## License

This project uses the [MIT License](LICENSE). You are welcome to use, modify, and share it.
