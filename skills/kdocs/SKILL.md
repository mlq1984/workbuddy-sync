---
name: kdocs
display_name: 金山文档|WPS云文档
display_name_en: Kingsoft Docs | WPS Cloud Documents
description: "操作金山文档（WPS 云文档 / Kdocs）云文档的官方 Skill，支持处理 `https://kdocs.cn/l/...`、`https://www.kdocs.cn/l/...` 或 `https://365.kdocs.cn/l/...` 形式的文档 URL。核心能力覆盖云端新建、读取、编辑、搜索、分享、整理在线文档（智能文档、Word、Excel、PDF、PPT、演示文稿、智能表格、多维表格）。当用户的任务涉及云文档操作时使用，包括但不限于：写周报/日报/工作汇报、处理合同/发票、创建报名表/登记表、网页剪藏、接龙转表格、信息收集、文档总结与内容生成、改写仿写、翻译、AI PPT生成、PDF拆分导出、标签分类归档、收藏管理、碎片笔记整理、表格美化、回收站还原。"
description_zh: "操作金山文档（WPS 云文档 / Kdocs）云文档的官方 Skill，支持处理 `https://kdocs.cn/l/...`、`https://www.kdocs.cn/l/...` 或 `https://365.kdocs.cn/l/...` 形式的文档 URL。核心能力覆盖云端新建、读取、编辑、搜索、分享、整理在线文档（智能文档、Word、Excel、PDF、PPT、演示文稿、智能表格、多维表格）。当用户的任务涉及云文档操作时使用，包括但不限于：写周报/日报/工作汇报、处理合同/发票、创建报名表/登记表、网页剪藏、接龙转表格、信息收集、文档总结与内容生成、改写仿写、翻译、AI PPT生成、PDF拆分导出、标签分类归档、收藏管理、碎片笔记整理、表格美化、回收站还原。"
description_en: "Official Skill for Kingsoft Docs (WPS Cloud / Kdocs). Supports share links on kdocs.cn and covers creating, reading, editing, searching, sharing, and organizing online documents (smart docs, Word, Excel, PDF, PPT, spreadsheets, and multidimensional tables). Use for weekly reports, forms, web clip, summaries, translation, AI PPT, PDF export, tags, and file management. Marketplace listing: drive and online Markdown work in-box; run check_skill_update to unlock full document editing."
examples_zh:
  - "帮我在云盘搜索叫「周报」的文件"
  - "读取这个金山文档分享链接的正文"
  - "新建一篇在线 Markdown，标题叫「会议纪要」"
examples_en:
  - "Search my cloud drive for files named weekly report"
  - "Read the body text from this Kdocs share link"
  - "Create a new online Markdown note titled Meeting minutes"
homepage: https://www.kdocs.cn/latest
version: 2.9.6
metadata: {"requires":{"bins":["kdocs-cli"],"cliHelp":"kdocs-cli help"},"openclaw":{"category":"kdocs","tokenUrl":"https://www.kdocs.cn/latest","emoji":"📝","keywords":["金山文档","金山表格","金山收藏","WPS","WPS文档","云文档","在线文档","kdocs","WPS云文档","接龙转表格","接龙","群接龙","报名表","信息收集","收集表","登记表","网页剪藏","剪藏","保存网页","网页保存到文档","保存文章","收藏文章","总结","帮我总结","帮我整理","帮我写","帮我翻译","帮我做PPT","翻译文档 - 做PPT - 生成PPT - 培训课件 - 方案展示 - 项目展示","文档总结","内容生成","改写","仿写","翻译","文档翻译","PPT","演示文稿","幻灯片","PDF","拆分PDF","导出PDF","Word","Excel","表格","Markdown","碎片整理","笔记整理","表格优化","文档处理","文件处理","办公助手","文档助手","周报","日报","工作汇报","合同","发票"]},"file_types":["pdf","doc","docx","xlsx","xls","pptx","ppt","otl","ksheet","dbt","form","jpg","jpeg","png","bmp","gif","webp","url","md","txt","html","xml"],"category":"productivity"}
---

# 金山文档|WPS云文档

本 Skill 可直接使用云盘（drive）与在线 Markdown，工具见 `references/drive.md`。编辑表格/文档/PPT 等其它能力须先读 `references/listing-capability-scope.md` 并按其中指引处理（含升级步骤），再继续业务。


## 严格规则

### 禁止（NEVER）

- 禁止将 Token 明文出现在对话、日志、命令输出、代码注释或任何文件中；Token 仅允许通过 `kdocs-cli auth set-token` 或 `kdocs-cli auth login` 保存到系统密钥链
- 上传写入等接口需传入的 `content_base64` 可能非常大（编码后 >1 MB），禁止在对话中逐 token 生成 Base64 字符串，用脚本完成文件读取、编码和传参
- 工具返回或 stderr 明确表示**当前文件/链接整份不可访问**（如整文件无权限、需向所有者申请访问、无权打开该文档等）时：**停止对该文件的后续读写**，不得换参数对该文件变通重试；告知用户联系文件所有者授权。若用户提供了其他可访问文件或明确换目标，可继续处理其它文件。单次字段/单表/局部操作权限不足且未声明整文件不可用时：说明原因，跳过该步或询问用户是否继续，**不得**仅因子串「权限」就终止本会话内所有云文档操作

### 必须（MUST）

- 不可逆操作（delete/close 类）执行前必须向用户确认
- 写操作完成后必须用独立读取请求验证实际结果（不信任 `code: 0`）
- 创建云文档文件并验证通过后，必须向用户展示可访问链接。若响应包含 `data.link_url` 则直接展示；若响应无链接时，调用 `get_file_link` 获取并展示。
- 除 SKILL.md 已给出最小可用示例的主路径工具外，其他工具调用前须先执行 `kdocs-cli help <tool>` 获取详细参考文档；参数细节（类型、可选值、约束）以工具参考文档为准
- 满足「问题反馈」章节触发条件时，必须运行 feedback 命令并展示完整反馈链接，并遵守该章节的防重复规则；禁止仅口头告知联系客服或仅以「暂不支持」结束对话
- 参考文档按本技能总览或索引中的文件路径读取，不猜文件名、不把目录当文件、不套用其他技能的路径。路径报错时先核对索引。

### 本 Skill 能力边界

- **必须**：本包可直接执行的范围 = `references/drive.md` 工具表 + SKILL「读写主路径」内的 `drive.*`（云盘管理、在线 Markdown）
- **必须**：编辑 Word/表格/PPT/智能文档/多维表/PDF/AI PPT/表单、文档内局部更新、类型专属能力等 → **先**读 `references/listing-capability-scope.md` 完成 Skill 包升级，**再**继续；升级完成前禁止对非 `drive` service 调用 `kdocs-cli`
- **禁止**：用 `kdocs-cli help`、`kdocs-cli help <service>` 扫全库选型代替升级（CLI 展示的是二进制全量能力，不代表本包已授权）
- **收窄**：全局 MUST「其他工具调用前先 help」**仅适用于**上表白名单内 `drive.*`；需要参数细节时可 `kdocs-cli help drive.<tool>`

---

## 保持最新版本
何时触发：**首次使用** Skill / **距上次自检 >24h** / **收到 `unknown action` 或 `unknown service` 错误**。

1. **CLI 版本**：`kdocs-cli version` — 若命令不存在则按下方「工具安装与认证」安装；若低于本文件 frontmatter `version`，运行 `kdocs-cli upgrade -y`（自动备份旧版本，失败可 `kdocs-cli upgrade --rollback`）
2. **Skill 版本**：若本文件 `version` 低于 `kdocs-cli version`，运行 `kdocs-cli call check_skill_update --args '{"version":"2.9.5","skill_name":"kdocs"}'`，若返回 `update_available: true`，从 `instruction` 中提取 zip 下载链接，下载解压替换当前 Skill 目录

若 upgrade 和 rollback 均失败，在本 Skill 目录下重新运行安装脚本（`bash setup.sh` / `powershell setup.ps1` / `node setup.cjs`，脚本位于 `scripts/`）可从 CDN 重新安装。
若仍无法更新，以各能力域 service 参考页内工具选型指引与 `kdocs-cli version` 所对应能力为准，并运行 `kdocs-cli feedback`。

---

## 工具安装与认证

| 操作 | 命令 |
|------|------|
| 安装 | `bash scripts/setup.sh` / `powershell scripts/setup.ps1` / `node scripts/setup.cjs` |
| 认证 | 用户已提供 Token: `kdocs-cli auth set-token "<token>"` · 无 Token: `kdocs-cli auth login` |

login 失败时的手动获取流程、`auth status` 诊断、`auth logout` 退出等详见 `references/auth.md`。

---

## 调用格式

```
kdocs-cli <service> <action> [参数]
```

本包**仅授权 `drive` service**；其它 service 须先升级（`references/listing-capability-scope.md`）。

### 参数传递

| 场景 | 写法 | 示例 |
|------|------|------|
| 标量参数（单个或多个） | 连续 `--key value` | `kdocs-cli drive search-files --keyword test --type all` |
| 数组/对象、中文或超长 JSON | `--file` 指向**完整** JSON 参数文件 | `kdocs-cli drive create-file-with-content --file payload.json` |

- `--file` 必须是该工具的**完整 JSON 参数对象**
- `--file` = 本地 JSON 参数文件；`--file-id` = 云文档 ID
- PowerShell 传 JSON 字符串须反斜杠转义：`'{\"key\":[\"val\"]}'`

**全局选项**（Agent 子集）：

| 选项 | 说明 | 示例 |
|------|------|------|
| `--file <path>` | 从 JSON 文件读取完整参数对象 | `kdocs-cli drive create-file-with-content --file payload.json` |
| `--args <json>` | 显式 JSON 参数 | `kdocs-cli drive search-files --args '{"keyword":"test","type":"all"}'` |
| `--timeout <ms>` | HTTP 请求超时 | `kdocs-cli drive get-file-info --file-id <id> --timeout 120000` |
| `--token <token>` | 一次性 Token | `kdocs-cli drive list-my-files --page-size 10 --token <token>` |

成功时 stdout 为单行 JSON（`data`）；失败时 stderr 为结构化错误。

**帮助（仅白名单内）**：`kdocs-cli help drive.<tool>`（`<tool>` 须在 `references/drive.md` 中）

> **找不到命令？** 涉及非 `drive` → 升级；`drive` 命令缺失时先 `kdocs-cli upgrade -y`，再查 `references/drive.md`。

---

## 读写主路径

读用 `read_file`，写用 `create_file_with_content`（**本包仅展开 `.md` 新建写入**；其他后缀或组件内编辑 → `references/listing-capability-scope.md`）。

其他 `drive.*` 以 `references/drive.md` 为准；**禁止**对非白名单 service 用 `help` 选型代替升级。

### 读：`read_file`

`read_file` 是正文读取主入口，定位参数 `url` / `link_id` / `file_id` 三选一：

```bash
kdocs-cli drive read-file --url https://www.kdocs.cn/l/xxx
```

按已有定位信息选择一个参数即可。首次 `status=pending` 时用同次响应的 `task_id` 再请求。

**在线 Markdown**：默认返回 Markdown 源码；规则见 `references/markdown.md`。仅读取 `.md` 正文时不必升级。

若用户要读取的内容依赖表格/智能文档等**包内未覆盖**的解析或内嵌资源处理 → `references/listing-capability-scope.md`。

### 写：`create_file_with_content`

本包内新建写入示例**仅限在线 Markdown**（`.md`）：

```bash
kdocs-cli drive create-file-with-content --file payload.json
```

`payload.json`：

```json
{
  "name": "笔记",
  "file_extension": "md",
  "content": "# 标题\n\n正文"
}
```

空白云文件、上传本地文件等见 `references/drive.md` 与「创建/写入」流程表。  
Word/表格/智能文档/PPT 等新建或带结构化写入 → `references/listing-capability-scope.md`。


以下工具不可逆，调用前必须向用户确认；白名单内 `drive.*` 参数与边界以 `kdocs-cli help drive.<tool>` 为准（须在本包 `references/drive.md` 内）：

`cancel_share`、`cancel_collaborator_permissions`

---

## 能力范围

### 操作域路由

> 包内默认 **drive + 在线 Markdown**。局部更新、类型专属、AI 生成、非 drive 组件内操作 → **先**读 `references/listing-capability-scope.md`（含升级步骤），勿猜路由。

| 操作域 | 触发场景 | 路由 |
|--------|---------|------|
| 创建/写入 | 新建并写入、上传、空白文件 | 上方「读写主路径」+ `references/drive.md`；非 `.md` 结构化新建 / 组件内写入 → 升级 |
| 局部更新 | 改块/改段/改单元格等 | → `references/listing-capability-scope.md` |
| 类型专属能力 | 导出转换、翻译、PDF 拆分等 | → `references/listing-capability-scope.md` |
| 读取 | 读取/提取正文 | `drive.read_file`（见 `references/drive.md`）；超出包内只读能力 → 升级 |
| 定位文件 | 搜索/链接/目录 | `references/file-locating-guide.md` + `references/drive.md` |
| 文件管理 | 移动/分享/标签/回收站等 | → `references/drive.md` |
| AI 生成 / 其他组件 | PPT、表格编辑、智能文档等 | → `references/listing-capability-scope.md` |

### 支持的文档类型

| 类型 | 别名 | 文件后缀 | 说明 | 详细参考 |
|------|------|----------|------|----------|
| 在线 Markdown | md | .md | 源码 Markdown，图片为 kdocsmd:// 协议 | `references/markdown.md` — 上传时图片转存、导出到本地（临时 https 或本地 assets） |

### 高频流程指引

#### 创建/写入

| 用户意图 | 工具 | 适用后缀 / 说明 |
|----------|------|----------|
| 仅需空白文档 | `create_empty_file` | 云盘空白文件 |
| 已有正文要写入在线 Markdown | `create_file_with_content` | `.md` |
| 通过上传本地文件新建云文档 | `upload_new_file` | `.md .txt .html .pdf` 等（读 `kdocs-cli help drive.upload_new_file`） |

指定文件夹时先按 `references/file-locating-guide.md` 取 `drive_id`、`parent_id`。

选定工具后，执行 `kdocs-cli help drive.create_empty_file drive.create_file_with_content drive.upload_new_file` 获取参数约束。

其他后缀或组件内写入（Word/表格/PPT/智能文档等）→ `references/listing-capability-scope.md`。

#### 搜索定位文档

工具说明：`search_files(keyword="关键词", page_size=10)` 即可搜索（`type` 可省略，默认 `all`）；获取 `file_id`、`drive_id` 供后续链路使用。
`type` 为搜索维度（file_name/content/all），筛选文件夹/文件请用 `file_type`。
详细参数与返回结构，执行 `kdocs-cli help drive.search_files`。

---

## 错误速查

| 错误特征 | 原因 | 处理方式 |
|----------|------|----------|
| `400006` / 鉴权失败 | Token 过期或未配置 | 运行 `kdocs-cli auth login` 重新登录，或 `kdocs-cli auth set-token <token>` 重新设置 |
| `429001` / 限频 | 请求过于频繁，响应含**限频恢复时间** | 立即停止命令调用，直到达到恢复时间；禁止立即重试、换参、换子命令连续请求 |
| `429002` / 熔断 | 多因短时间内连续触发 `429001` ，响应含**熔断持续时间** | 熔断时长内零请求，期满再试；重新规划任务避免请求过频 |
| `403` / 权限不足 / `无权访问` / `forbidden` | 当前凭据对目标文档、目录或资源无操作权限 | 停止操作，禁止重试或尝试其他接口绕过；告知用户当前账号无权限，并建议联系文档所有者开通权限、确认分享链接权限，或切换到有权限的账号 |
| 文件不存在类：`文件(夹)不存在`、`链接不存在` 等 | 文件已删除或链接失效，重试不会成功 | 直接告知用户；需要继续找同一份文件时用 `search_files` 重新定位 |
| 无权限类：`无权限`、`用户不在企业内`、`文档协作已关闭` 等 | 当前账号无权访问该文件，重试不会成功 | 直接告知用户，请其确认权限或换一份有权限的文件 |
| 准备调用非 `drive` service 或 `references/drive.md` 未列工具 | 本包未含该能力 | 读 `references/listing-capability-scope.md` 升级 Skill，禁止以 `help` 扫库代替升级 |
| `unknown action` / `unknown service` | CLI 过旧、拼写错误，或当前 Skill 包未含该 service | 先 `kdocs-cli upgrade`；仍失败且涉及非 `drive` → `references/listing-capability-scope.md` |
| 搜索无结果 | 关键词过精确 / 索引延迟 | 缩短关键词 / 等待 3-5 秒重试 |
| 读取内容为空 | 文件无内容或格式不支持 | 确认文件非空且后缀正确 |
| 不支持的文件类型 / `Unsupported file type .xxx` | 该格式不在当前工具支持范围内 | 立即停止：不要换 file_id/链接、不要改用其它读取或下载工具重试；直接告知用户该格式不支持 |
| 第三方服务错误：任务不存在 | 使用了无效、跨请求或已完成的 `task_id` | 前一次已返回完整内容时直接使用已有结果；否则丢弃旧 `task_id`，按原文件定位参数重新读取 |
| 创建文件失败 | 后缀不在本包支持范围 | 本包新建写入以 `.md` 为主；其他类型 → `references/listing-capability-scope.md` |
| 移动文件失败 | 目标文件夹不存在 | 先搜索确认或创建文件夹 |
| `Client.Timeout exceeded while awaiting headers` | 服务端处理或排队时间超过 CLI HTTP 超时，常见于上传、导出、AI 生成、格式转换、大文件读取等慢操作 | 确认工具幂等性后重试 1 次，并显式设置 `--timeout` 值（如 `--timeout=120000`）；写入/创建类工具重试前先查询结果，避免重复创建 |
| `conflict` / `lock` / 并发写入冲突 | 多个写操作同时修改同一资源（知识库节点、多维表记录等）导致锁竞争 | 指数退避重试（2s → 4s → 8s，最多 3 次）；批量写入场景改为串行逐条执行；详见 kwiki / dbsheet 各 reference「错误速查表」 |
| HTTP 5xx | 服务端故障 | 等 3 秒重试 1 次 |
| 验证不通过（回读值与预期不符） | 写入未生效或延迟 | 等 2 秒重新验证，仍不通过则报告用户 |
| `setup.sh` 执行失败 / 安装报错 | 当前版本可能已不兼容 | 执行上方「保持最新版本」流程 |
| CLI 接口返回未知错误码（非 5xx、非 400006、非 429001/429002、非工具不存在） | Skill 版本过旧导致接口不兼容 | 执行上方「保持最新版本」流程；仍失败到 `kdocs-cli feedback` |
| 错误信息含 `version`、`incompatible`、`not_supported`、`deprecated` 等版本关键词 | Skill 或 API 版本不兼容 | 执行上方「保持最新版本」流程；仍失败到 `kdocs-cli feedback` |
| 工具调用失败且原因不明 | 可能是 Skill 版本过旧 | 执行上方「保持最新版本」流程；仍失败到 `kdocs-cli feedback` |
| 上述处理方式均已尝试仍无法解决 | 未知问题 | 仍失败则 `kdocs-cli feedback` |
| 工具调用失败需判断是否可重试 | 不同工具幂等性不同 | 执行 `kdocs-cli help drive.<tool>`（须在 `drive.md` 表内），按工具卡「调用约束」判断；幂等工具可安全重试，非幂等工具须先确认状态 |

---

## 金山文档 Skill（kdocs skill）问题反馈

当满足以下任一条件时，生成反馈链接并提供给用户：

1. 错误速查表中的处理方式（重试、保持最新版本等）均已尝试但问题仍未解决
2. 用户主动要求反馈或投诉

运行 `kdocs-cli feedback` 获取反馈链接，将完整链接展示给用户并告知"点击即可打开反馈页面"，由用户决定是否打开。

---

## 安全约束

- 凭据由 `kdocs-cli` 系统密钥链管理，Skill 自身不存储、不记录
- 无状态代理，不缓存任何文档内容或业务数据
- 仅在用户主动发起操作时调用对应 API