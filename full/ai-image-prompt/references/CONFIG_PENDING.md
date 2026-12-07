# 首次配置表

本工作流基于 **MOSS-Image**，通过本地 ComfyUI 生成图片。SKILL 本体先按配置文件名判断状态：默认只写词时不读取本文件；明确要求出图且只有 CONFIG_PENDING.md 时，读取本表的必需资料与可选推荐，报告“环境未配置”，列出尚缺内容和用户可选的下一步，然后结束本次生图任务，不继续读取 IMAGE.md。

读取配置表不代表开始配置。只有用户随后明确选择配置，才执行下方配置流程；不自行探测环境、安装依赖或启动生成。

如果用户只说了部署该skill之类模糊的话语，但凡有一丝怀疑都**必须先询问用户意图**，是只想要写词，还是想要通过该skill写词+生成图片，并且明确告知配置环境很麻烦，可能会耗费大量token与时间金钱，如果只是要写词，那你马上就能效劳。

## 一、必须准备的两类资料

| 必须项 | 需要明确什么 |
| --- | --- |
| MOSS 基础模型位置 | UNet、文本编码器、VAE 的实际存放位置；用户说已装好 MOSS 时，不重新让其确认整套模型，只补充尚缺的位置资料 |
| 四步加速 LoRA | **MOSS-SFT-Distill-4stepv3**（版本 ID 3501275）是否已准备好及其位置；参考文件为 moss_sft_4step_chk60000_rank_64_lora_comfyui.safetensors，强度 1.0 |

基础模型由用户自行准备。作者的 INT8 文件只是推荐组合，不要求用户的文件名、模型目录结构与作者完全一致。收到路径后，由 Agent 在用户提供或授权的范围内确认准确模型选择名称，不把磁盘路径直接当作 API 模型名。

## 二、作者推荐风格（可不装、可自选）

- [生命力写真 Vibrant natural](https://civitai.red/models/3056073/vibrant-photography-style-or-style)：`vibrant_style_natural.safetensors`，推荐强度 **0.6**。
- [空気感写真 Airy step0003200](https://civitai.red/models/3012984/airy-photography-style-or-style)：`kuukiikan_style_moss_v1-step0003200_3314586.safetensors`，推荐强度 **0.8**。

首次配置必须主动向用户推荐这两款风格，说明准确文件名和推荐强度，并让用户选择是否启用；已明确选择则不重复询问。两款均为可选项，不要求安装。用户未选择或明确跳过时不启用；选择启用后使用其确认的实际相对名称与强度。

名称提醒：`Airy` 是展示名，不是文件名关键词；查找时使用 `kuukiikan` 或上面的完整文件名。Vibrant 可使用 `vibrant_style_natural`。这些是文件名，不预设用户安装的子目录；以本地实际文件及 ComfyUI 返回的相对名称为准。

## 三、其他默认／推荐：配置时按需处理

以下不作为首次生图失败时要求用户填写的硬性清单。优先沿用默认值和用户已给信息，确实无法确定或默认不适用时，才针对缺项询问。

| 项目 | 默认／处理方式 |
| --- | --- |
| ComfyUI 地址与位置 | 默认本地 http://127.0.0.1:8188；位置按用户提供或明确授权确定。使用其他地址由用户说明，云端自行适配 |
| Python、依赖与节点 | 配置阶段由 Agent 核对可用解释器及所需依赖，不把 Python／节点术语清单直接交给用户填写 |
| 输出位置 | 使用实际运行实例的 output，必须与模型目录分开确认；默认分类为 image\moss\日期，告知后无异议就沿用 |
| Skill 位置 | 采用当前选用版本的真实安装目录，不改其他版本或现用技能 |
| 画面与采样 | 推荐 2MP 档、2:3、1184×1776；Euler/simple、4步、CFG1 |
| 张数与噪点 | 默认每份两张、独立 seed；GLSL 胶片噪点默认开启，可关闭 |

用户明确选择配置前，不因其要求出图就自行探默认地址、枚举进程、扫描磁盘或读取其他软件配置。用户选择配置后，按其提供的信息和授权范围进行；如果仍缺少信息，再就具体缺项询问。

## 状态与完成条件

本文件为 CONFIG_PENDING.md，配置实际完成后在同一目录改名 CONFIG_READY.md，只保留一个状态文件。仅填写记录不算完成，必须使脚本、模板、本机说明真正使用已确认值。READY 不保证服务永久在线；执行失败仍按 IMAGE.md 停止，不自动改配置或重提。

## 配置参考（用户选择配置后按需查阅）

### 安装位置示例

示例实例与输出在 `<COMFYUI_DIR>`，示例模型位置为 `<MODELS_DIR>`。这是两处目录；用户可能将模型放在同一安装目录，也可能通过模型路径配置引用其他盘符。必须按实际位置记录，不能只替换一个 F 盘盘符。

| 文件 | 安装位置示例（请替换占位目录） |
| --- | --- |
| UNet | `<MODELS_DIR>\diffusion_models\moss_image_sft_int8_convrot.safetensors` |
| 文本编码器 | `<MODELS_DIR>\text_encoders\qwen3.5_9b_int8_convrot.safetensors` |
| VAE | `<MODELS_DIR>\vae\flux2-vae.safetensors` |
| 加速 LoRA | `<MODELS_DIR>\loras\moss\aaa加速\moss_sft_4step_chk60000_rank_64_lora_comfyui.safetensors` |
| 生命力 natural | `<MODELS_DIR>\loras\moss\aaa风格\vibrant_style_natural.safetensors` |
| 空気感 step0003200 | `<MODELS_DIR>\loras\moss\aaa风格\kuukiikan_style_moss_v1-step0003200_3314586.safetensors` |

上表是安装位置示例；写入 API 模板和 LoRA 参数时使用 ComfyUI 返回的选择名称，例如 `moss\aaa加速\文件名.safetensors`，不是把磁盘绝对路径直接当成模型选择名称。

发布版文件布局示例：

```text
<SKILL_DIR>\
├─ SKILL.md
├─ LICENSE
├─ references\
│  ├─ IMAGE.md
│  ├─ CONFIG_PENDING.md             # 配置完成改名 CONFIG_READY.md
│  └─ PARAMETERS.md
├─ scripts\
│  ├─ receive_prompts.py
│  ├─ run_moss.py
│  ├─ prompt_history.py
│  └─ requirements.txt
├─ assets\
│  └─ template_workflow_moss4.json
└─ data\
   ├─ prompt_history.json
   └─ prompt_batches\              # 运行时创建
```

SFW 版将安装文件夹替换为 `ai-image-prompt-sfw`。不能把作者仍在使用的旧目录名当作发布版技能名。

### 图片输出：根目录与个人后缀分开配置

- `OUTPUT_ROOT` 应配置为 `<COMFYUI_DIR>\output`，必须替换成用户当前实例的实际 output 位置。
- `run_moss.py` 还把保存前缀写死为 `image/moss/` 加本地日期、时间、调用 ID 和图片序号。这一段不由 `OUTPUT_ROOT` 自动决定；自定义输出分类时，也必须同步修改生成脚本里的 `prefix`。
- 首轮告知用户：默认按作者习惯保存到 `output\image\moss\日期\`；用户未提出异议就采用，想换目录再调整。这里的真实目录名是 `image`，不是 `img`。
- 当前默认示例：`<COMFYUI_DIR>\output\image\moss\2026-12-06\023000_<调用ID>_01_00001_.png`。
- `FILE:` 应始终由当前 output 根目录与 ComfyUI 返回的 `subfolder`、`filename` 拼接；不要再人工猜测或重复追加 `image\moss\日期`，否则会重复嵌套。

### 依赖与下载

- 加速 LoRA：[Moss Image Turbo LoRas 指定版本](https://civitai.red/models/3006599/moss-image-turbo-loras?modelVersionId=3501275)。必须选择 **MOSS-SFT-Distill-4stepv3**，不要仅按模型主页的默认下载项选择。
- 作者推荐风格一：[Vibrant Photography Style](https://civitai.red/models/3056073/vibrant-photography-style-or-style)，使用 `vibrant_style_natural.safetensors`，权重 0.6。
- 作者推荐风格二：[Airy Photography Style](https://civitai.red/models/3012984/airy-photography-style-or-style)，使用 `kuukiikan_style_moss_v1-step0003200_3314586.safetensors`，权重 0.8。下载页同为 step0003200、但文件名后缀不同的两个文件已核实哈希相同。
- 基础模型由用户自行准备。作者的 INT8 组合用于复现实测环境，不承诺任意精度或模型组合有相同显存占用与速度。
- 脚本端仅额外需要 `websocket-client`。ComfyUI 端依赖由其运行环境承担，不将整套 ComfyUI 依赖安装进脚本解释器。
- API 模板需要 UNETLoader、CLIPLoader、VAELoader、LoraLoader、CLIPTextEncode、KSampler、EmptyLatentImage、ResolutionSelector、VAEDecode、SaveImage、PreviewImage；开启胶片噪点时还需要 GLSLShader。
- 作者本机 ResolutionSelector 和 GLSLShader 位于 ComfyUI 自带 `comfy_extras` 中；GLSL 节点使用 `comfy-angle` 和 PyOpenGL。先检查节点是否可用，不因节点名称就额外安装无关插件。
- API 执行模板不依赖 rgthree。可选的 UI 存档工作流使用 rgthree，与运行 API 模板的要求分开说明。

### 配置完成后的落地

1. 补齐所有必需项；首次配置主动提醒上面的两款作者推荐风格、准确文件名和强度，已明确的选择不重复询问。用户未选择或跳过时风格不启用，胶片噪点默认开启；选择启用时，将准确相对名与确认强度同时落实到脚本默认链和 API 模板。
2. 在 Skill 安装目录外备份当前通用版 `<当前选用版本安装目录>/SKILL.md` 和即将修改的脚本／API 模板，例如保存到 `C:\Users\<用户名>\.agents\backups\<当前选用技能名>\<时间>\`。不要覆盖已有备份，不要备份成另一个会被自动发现的 Skill。备份范围包括当前所选版本的原 SKILL.md、IMAGE.md 以及即将改动的依赖；不改另一版本，也不改用户其他技能。
3. 在原安装位置创建针对本机的 `<当前选用版本安装目录>/SKILL.md`：完整保留原有写词规则与偏好，只加入本地生成入口；同时生成本机专用 IMAGE.md，仅保留脚本调用与结果处理说明；已确认配置表留在本文件，不再塞回 IMAGE.md。当前选用 SFW 版时，始终保留 ai-image-prompt-sfw 的名称与内容。
4. 同步适配 `scripts/run_moss.py`、`scripts/receive_prompts.py`、`assets/template_workflow_moss4.json`：实例地址、ComfyUI 的 output 根目录与约定子目录、实际模型名称、加速与风格 LoRA 链、后处理开关必须真正生效。不要只改主文档而保留脚本中的作者路径或默认风格链。
5. 模板、脚本、队列和批次以安装目录定位；输出图片以已确认的 ComfyUI 输出目录定位。命令使用已确定的 Python，并对有空格的路径正确加引号。
6. 用户已提供环境信息或明确委托查找后，才检查连接、准确模型名称、节点可用性与脚本依赖；不通过实际图片生成来偷做测试。用户明确要求试图时再提交。汇报配置结果及备份位置。
7. 只有全部完成才把它标记为已配置；未完成时保留配置状态与已完成信息，不把缺失项当成配置成功。以后仅在用户更换环境或配置确实失效时重新配置。

配置完成的最后一步：原子改名为同目录 `CONFIG_READY.md`，保留当前实际配置作为记录。当前目录只存在 READY 时，才允许进入正常出图流程。


脚本全部参数、默认值和组合规则见 [PARAMETERS.md](PARAMETERS.md)；只在配置或需要修改生成参数时查阅。


打包版本的生成脚本中，`OUTPUT_ROOT = "CONFIGURE_COMFYUI_OUTPUT"` 是必须替换的占位值，`LORA_ROOTS = []` 需按本地模型根目录填写。确认的模型相对名称同时写入 API 模板；加速 LoRA 的准确相对名称必须同步写入生成脚本的 ACCEL。模板和脚本各自都有默认 LoRA 配置，必须保持一致。若不选风格，默认链只保留加速，不沿用作者的两款风格。所有路径占位符（含 IMAGE.md 中的 `<SKILL_DIR>`）替换为真实安装路径后才改名 READY。


本机专用 IMAGE.md 必须保留文件名状态判断、会话与批次隔离、提交／交付和错误停止规则；只替换其中实际路径及解释器，不删除这些执行规则。当前是 SFW 包就始终只适配 ai-image-prompt-sfw 目录，绝不定位到另一版本或作者现用目录。


路径约定：`<SKILL_DIR>` 始终指根目录 SKILL.md 所在文件夹，不是 references；状态文件只位于 references。首次配置的备份与写回必须使用 references/IMAGE.md、references/CONFIG_PENDING.md 和 assets/template_workflow_moss4.json 的实际位置。脚本依赖清单在 scripts/requirements.txt。
