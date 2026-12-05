# Agnes AI 接口速查

## 端点

| 用途 | 方法与地址 |
| --- | --- |
| 探活 / 模型列表 | `GET https://apihub.agnes-ai.com/v1/models` |
| 文本对话 | `POST https://apihub.agnes-ai.com/v1/chat/completions` |
| 图片生成 | `POST https://apihub.agnes-ai.com/v1/images/generations` |
| 视频提交 | `POST https://apihub.agnes-ai.com/v1/videos`（异步，返回 `video_id`） |
| 视频查询 | `GET https://apihub.agnes-ai.com/agnesapi?video_id=...&model_name=...`（回落 `GET /v1/videos/{id}`） |

国内站域名 `https://apihub.agnes-ai.cn/v1` 同源可用（Agnes 2026 年年中完成域名切换，国际站 `.com`、国内站 `.cn`）。本技能默认 `.com`；若国内网络访问 `.com` 不稳，把 `scripts/agnes.py` 里的 `API_BASE` / `API_ROOT` 换成 `.cn` 即可。

## 图片：字段与坑位

```json
{
  "model": "agnes-image-2.5-flash",
  "prompt": "把物体改成哑光黑，保留原构图",
  "size": "2K",
  "ratio": "9:16",
  "extra_body": {
    "image": ["data:image/png;base64,..."],
    "response_format": "url"
  }
}
```

- `response_format`（`url` / `b64_json`）**必须放 `extra_body` 内**，放顶层会 400。
- 图生图 / 多图合成的输入必须放 `extra_body.image`（不是顶层 `image`），**不需要** `tags:["img2img"]`。
- `size` 可以是档位 `1K/2K/3K/4K`（配合 `ratio`），也可以是精确尺寸如 `1024x768`。
- 输入图可以是公网 HTTPS URL 或 Data URI；URL 抓不到（403/超时）就改用 Data URI。
- 客户端超时建议 60–360s（脚本默认 180s）。

### 尺寸对照（档位 × ratio → 像素）

| 档位 | 1:1 | 3:4 | 4:3 | 16:9 | 9:16 | 2:3 | 3:2 | 21:9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1K | 1024×1024 | 864×1152 | 1152×864 | 1312×736 | 736×1312 | 832×1248 | 1248×832 | 1568×672 |
| 2K | 2048×2048 | 1728×2304 | 2304×1728 | 2624×1472 | **1472×2624** | 1664×2496 | 2496×1664 | 3136×1344 |
| 3K | 3072×3072 | 2592×3456 | 3456×2592 | 3936×2208 | 2208×3936 | 2496×3744 | 3744×2496 | 4704×2016 |
| 4K | 4096×4096 | 3456×4608 | 4608×3456 | 5248×2944 | 2944×5248 | 3328×4992 | 4992×3328 | 6272×2688 |

海报默认 2K + 9:16 = **1472×2624**（比智谱 768×1344 高 4 倍像素），无水印。

### 提示词结构（官方推荐）

- 文生图：`[主体] + [场景/环境] + [风格] + [光照] + [构图] + [质量要求]`
- 图生图：`[改变要求] + [新风格/场景] + [需添加或移除的元素] + [需保留的元素]`
- 多图合成：`[每张参考图的角色] + [目标场景] + [图之间的关系] + [风格/光照/构图]`

## 视频：字段与坑位

- `mode`：`text` / `keyframe`（首尾帧 `first_frame`、`last_frame`）/ `reference`（`images`、`audios`、`videos`）。
- `size` 对 `agnes-video-2.5-flash` **只有 720P**；`--seconds` 4–12。
- 参考素材必须是**公网 HTTP(S) URL**，本地文件与 Data URI 不接受（与图片模型不同）。
- 队列常满：`HTTP 503 {"code":"video_queue_full"}`，与 Key 无关，退避后重试。
- 完成后的 `metadata.url` 是临时地址，脚本会立即下载到本地。

## 错误码

| 现象 | 含义 | 处理 |
| --- | --- | --- |
| `401` / `403` | Key 无效或无权限 | 重新 `set-key` |
| `400 ... size must be 720P` | 视频档位写错 | 固定 `720P` |
| `400` 顶层 `response_format` | 字段位置错 | 移进 `extra_body` |
| `429` | 频控 | 脚本自动退避重试 |
| `503 video_queue_full` | 平台视频队列满 | 等几分钟再试（脚本已重试） |
| `chat` 正文空 | 2.5-flash 思考吃掉输出预算 | 调大 `max_tokens` 或换 3.0-flash |

## 定价速查（截至 2026-12）

- **免费（$0，天使用户体验价）**：`agnes-3.0-flash`、`agnes-2.5-flash`、`agnes-image-2.0-flash`、`agnes-image-2.1-flash`、`agnes-image-2.5-flash`、`agnes-video-2.5-flash`（720P）。图片所有分辨率档位输出免费，输入参考图也不收费；视频 720P 当前 $0/秒。
- **收费**：`agnes-2.5-pro` 系列、`agnes-video-2.5`（720P 刊例 $0.025/秒，1080P 与 1K $0.040/秒，2K $0.055/秒，第 6 张起输入图 $0.005/张）。图片刊例价：1K $0.010/张、2K $0.018/张、3K $0.021/张、4K $0.024/张，第 4 张起输入图 $0.003/张。
- 免费层文本请求约 10 次/分钟；生图约 10–20 次/分钟；生视频约 1–2 次/分钟。
- 免费层提示词与输出可能被用于改进模型（可选择退出）；付费 Token Plan 与企业版默认排除。
- 定价页：<https://wiki.agnes-ai.com/zh-Hans/docs/pricing>　图片模型文档：<https://www.agnes-ai.com/doc/agnes-image-25-flash>

免费政策与额度以官方账号页面为准，刊例价与优惠随时调整——用前若涉及成本，重新核对定价页。
