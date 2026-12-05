---
name: agnes-ai-media
description: 用 Agnes AI 当前全部 6 个免费模型完成文本、图片、视频任务，不消耗 WorkBuddy 积分。当用户要求用 agnes / agnes-2.5-flash / agnes-3.0-flash / agnes-image-2.x-flash / agnes-video-2.5-flash 做对话、写作、生图、图生图、多图合成、生视频、首尾帧视频，或明确提到「免费生图」「免费生视频」「不花积分」时使用本技能。也用于替代内置 ImageGen / VideoGen 完成批量或可复现的媒体生成。
agent_created: true
---

# Agnes AI 全部 6 个免费模型

## 概述

Agnes AI 天使用户体验价当前为 $0 的模型共 6 个，本技能覆盖全部：

| 类型 | 模型 ID | 能力 | 调用路径 |
| --- | --- | --- | --- |
| 文本 | `agnes-2.5-flash` | 对话、工具调用、写代码（默认开思考） | WorkBuddy 模型下拉 或 `chat` |
| 文本 | `agnes-3.0-flash` | 对话、工具调用、512K 上下文、65K 输出 | WorkBuddy 模型下拉 或 `chat` |
| 图片 | `agnes-image-2.0-flash` | 文生图 / 图生图 / 多图合成 | `image --model` |
| 图片 | `agnes-image-2.1-flash` | 同上 | `image --model` |
| 图片 | `agnes-image-2.5-flash` | 同上，质量最优（默认） | `image --model` |
| 视频 | `agnes-video-2.5-flash` | 文生视频 / 首尾帧 / 参考图音，720P | `video` |

两条路径怎么选：

- **文本工作**（写文档、做 PPT、写代码、查资料）：直接在 WorkBuddy 右下角模型下拉选 `agnes-3.0-flash`，让整个 Agent 跑在免费模型上，不消耗 WorkBuddy 积分。这是「免费工作」的主路径。
- **图片 / 视频**、或需要脚本化批量调用：用本技能的 `scripts/agnes.py`，或者直接用自然语言让我调用。

## 前置：API Key

优先级：`--api-key` > 环境变量 `AGNES_API_KEY` > `~/.workbuddy/agnes-ai/config.json`。

```bash
S=~/.workbuddy/skills/agnes-ai-media/scripts/agnes.py
python3 $S set-key sk-你的key
python3 $S check          # 返回 free_count=6 即 6 个模型全部可用
```

Windows 上路径为 `C:\Users\king\.workbuddy\skills\agnes-ai-media\scripts\agnes.py`；bash 里用 `python3` 直接可调。环境只需 Python 3.8+ 标准库，**无需 pip 安装**（脚本纯 urllib 实现）。

不要向用户回显完整 Key，日志与产物中不要写入 Key。

## 重要：为什么选了免费对话模型仍弹「产生积分消耗」

WorkBuddy 有两套独立计费层：

- **对话/思考层**：由下拉框选中的模型负责（如 `agnes-3.0-flash`），走免费 Key。
- **工具执行层**：内置 ImageGen / VideoGen 等工具，按次扣 WorkBuddy 积分（图片约 5–10 分/张），与选中的对话模型无关。

因此用户即使选了免费模型，只要话里出现「生成图片」而触发内置 ImageGen，就会弹积分确认框。遇到此情况：

1. 告知用户点「拒绝」，不要确认（确认会扣分）。
2. 改用本技能的 `image` / `video` 命令走 Agnes 免费模型，不经过内置工具。
3. 以后回答此类需求时，默认明确使用 agnes 脚本路径，并在话术里带上「用 agnes」字样，避免触发内置工具。

同理，内置 ImageGen 的「生成图片」产物卡片与本技能脚本生成的本地文件是两条完全不同的链路，不要混用。

## WorkBuddy 对话模型配置（文本）

`~/.workbuddy/models.json` 中已配置两条（改前备份 `models.json.bak-20261204`）：

- `id`/`name`: `agnes-3.0-flash`、`agnes-2.5-flash`
- `url`: `https://apihub.agnes-ai.com/v1/chat/completions`（必须含完整路径；WorkBuddy 的 `normalizeChatCompletionsUrl` 会归一化，写全最稳）
- `supportsToolCall: true`、`supportsImages: false`、`maxInputTokens: 512000`、`maxOutputTokens: 65536`

实测结论：

- 两个模型都能正常对话和工具调用（WorkBuddy 执行任务的关键）。
- `agnes-2.5-flash` 默认开启思考，`max_tokens` 过小时正文会被思考吃掉；脚本已默认加 `chat_template_kwargs.enable_thinking=false`。若用原生配置遇到空回复，调大输出上限即可。
- 图片输入实测失败（Agnes 侧抓取图床报 403/超时），故 `supportsImages` 保守设为 `false`；图片任务走 `image` 命令。
- 配置改动支持热重载；若下拉列表没出现，重启 WorkBuddy。

## 脚本用法

```bash
S=~/.workbuddy/skills/agnes-ai-media/scripts/agnes.py

# 文本（可单独验证，不必切换 WorkBuddy 模型）
python3 $S chat --prompt "解释一下工具调用" --model agnes-3.0-flash
python3 $S chat --prompt "写一段产品介绍" --model agnes-2.5-flash

# 图片：3 个模型任选，默认 2.5-flash
python3 $S image --prompt "赛博朋克雨夜街道" --size 2K --ratio 16:9 --out ./out/a.png
python3 $S image --model agnes-image-2.0-flash --prompt "极简 logo" --out ./out/b.png
python3 $S image --model agnes-image-2.1-flash --prompt "改成水彩风格" --ref ./in.png --out ./out/c.png

# 视频（异步，自动轮询下载）
python3 $S video --prompt "镜头缓慢推近，霓虹灯闪烁" --seconds 5 --out ./out/v.mp4

# 任务状态 / 补下载
python3 $S status --video-id VIDEO_ID --download ./out/late.mp4
```

所有命令输出一行 JSON，含 `file`（本地产物）或 `content`（文本回复）。

## 关键约束

- **视频队列经常满**：`POST /videos` 常返回 503 `video queue is full`。脚本已自动退避重试（默认 5 次/60s，`--retries`/`--retry-delay` 可调）；持续满只能过几分钟再试，与 Key 无关。
  - **实测（2026-11-26 与 2026-12-04 两次，Windows）**：免费档 `agnes-video-2.5-flash` 队列**长期满**——单次跑 6 次递增退避（60→300s，共 15 分钟）全部 503，无一次入队成功。**不要把免费视频当作可靠通道**：需要动态素材时优先内置 VideoGen（扣积分，用前告知用户）或本地 ffmpeg Ken Burns（免费、秒级）；Agnes 视频只做「顺手试一次」，试不通立刻换路，别挂长重试。
- **视频参考素材必须公网可访问**：`--first-frame`/`--last-frame`/`--image`/`--audio` 只接受 HTTP(S) URL。本地文件不能直接用；图片模型无此限制（`--ref` 支持本地文件，自动转 Data URI）。
- **视频仅 720P**，`--seconds` 限定 4–12。
- **频控**：免费档生图约 10–20 次/分钟、生视频约 1–2 次/分钟，限流时脚本自动重试。
- **产物 URL 是临时的**：脚本已立即下载到本地，只需保留 `file` 路径。

## 出错处理

| 现象 | 处理 |
| --- | --- |
| `HTTP 401` | Key 无效，重新 `set-key` |
| `HTTP 503 video queue is full` | 平台队列满，脚本已自动重试；仍失败就过几分钟再试 |
| `HTTP 429` | 频控，脚本已自动退避重试 |
| `HTTP 400 detail: size must be 720P` | 视频 size 固定 720P，去掉自定义 size |
| `chat` 返回空内容 | 2.5-flash 思考吃掉了预算，调大 `--max-tokens` 或用 3.0-flash |
| 模型下拉没出现 | 检查 models.json URL 是否含 `/chat/completions`，重启 WorkBuddy |

## 迁移到新电脑

整体复制 `agnes-ai-media/` 到新机器的 `~/.workbuddy/skills/`（Windows 为 `C:\Users\<用户>\.workbuddy\skills\`），重启 WorkBuddy，然后重新配置 Key（Key 存在技能外的 `~/.workbuddy/agnes-ai/config.json`，不随包走；对话模型还要在新机器的 `~/.workbuddy/models.json` 里重新添加两条，URL 同上）。环境只需 Python 3.8+ 标准库，无需 pip 安装。打包分发时不要带 `.DS_Store`、`__pycache__` 或任何 Key 文件。

## 资源

- `scripts/agnes.py` — 唯一入口，纯标准库。
- `references/api_reference.md` — 接口字段、尺寸对照、错误码、定价速查（含 6 个免费模型清单与官方定价页链接）。
