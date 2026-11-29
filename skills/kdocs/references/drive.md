# 文件管理（工具路由索引）

> **通用返回字段**：所有接口均返回 `code`（状态码，0 表示成功）和 `msg`（人可阅读的文本信息）。

> **工具填参**：下表每行 `<tool>` 选定后须 `kdocs-cli help <tool>`（可批量：`kdocs-cli help drive.create_empty_file drive.list_document_comments`）。

## 一、文档创建与上传

> 新建云文档、上传本地文件、网页剪藏与附件上传

| 工具 | 功能 | 必填参数 |
|------|------|----------|
| `drive.create_empty_file` | 新建空白在线文档 | `name`, `file_extension` |
| `drive.create_file_with_content` | 新建并写入内容 | `name`, `file_extension` |
| `drive.create_folder` | 在云盘下新建文件夹 | `name` |
| `drive.scrape_progress` | 查询网页剪藏任务进度 | `job_id` |
| `drive.scrape_url` | 网页剪藏，抓取网页内容并自动保存为智能文档 | `url` |
| `drive.upload_new_file` | 上传本地文件新建云文档 | `name`, `content_base64` |
| `drive.upload_mindmap` | 上传本地思维导图或 Mermaid 为原生 .pof | `mermaid`, `content_base64` |
| `drive.upload_replace_file` | 通过上传本地文件全量覆盖已有云文档 | `file_id`, `content_base64` |
| `drive.upload_attachment` | 向已有文档上传附件，支持 URL 或 Base64 | `file_id`, `filename`, `url`, `content_base64` |

## 二、文档读取与下载

> 列出目录、读取正文、获取下载信息与文件详情

| 工具 | 功能 | 必填参数 |
|------|------|----------|
| `drive.list_my_files` | 浏览我的云文档根目录 |  |
| `drive.search_folders` | 按路径或关键词查找文件夹 | `path` / `keyword`（至少一个） |
| `drive.list_files` | 获取指定文件夹下的子文件列表 | `parent_id` |
| `drive.download_file` | 获取文件下载信息 | `url`, `link_id`, `file_id` |
| `drive.download_attachment` | 获取文档附件的下载信息 | `url`, `link_id`, `file_id`, `attachment_id` |
| `drive.get_file_info` | 获取文件（夹）详细信息 | `url`, `link_id`, `file_id` |
| `drive.read_file` | 读取云文档正文为 Markdown/纯文本/结构化数据 | `url`, `link_id`, `file_id` |

## 三、文件组织

> 移动、重命名、复制以及同名检查

| 工具 | 功能 | 必填参数 |
|------|------|----------|
| `drive.move_file` | 批量移动文件(夹) | `file_ids`, `dst_parent_id` |
| `drive.rename_file` | 重命名文件（夹） | `file_id`, `dst_name` |
| `drive.copy_file` | 复制文件到指定目录（可跨盘） | `url`, `link_id`, `file_id`, `dst_parent_id` |
| `drive.check_file_name` | 检查目录下文件名是否已存在 | `name` |
| `drive.save_as_file` | 文件另存为到指定目录 | `url`, `link_id`, `file_id`, `dst_parent_id` |

## 四、分享

> 分享链接开启/权限/取消/查询，以及协作者查询与授权管理

| 工具 | 功能 | 必填参数 |
|------|------|----------|
| `drive.share_file` | 开启文件分享 | `url`, `link_id`, `file_id`, `scope` |
| `drive.set_share_permission` | 修改分享链接属性 | `url`, `link_id`, `file_id` |
| `drive.cancel_share` | 取消文件分享 | `url`, `link_id`, `file_id` |
| `drive.get_share_info` | 获取分享链接信息 | `url`, `link_id`, `file_id` |
| `drive.list_drive_roles` | 获取文档权限角色列表 | `drive_id` |
| `drive.list_document_collaborators` | 获取文档最近协作成员 | `url`, `link_id`, `file_id`, `limit` |
| `drive.search_document_collaborators` | 搜索文档协作者 | `url`, `link_id`, `file_id`, `key` |
| `drive.get_file_link` | 获取文件的云文档在线访问链接 | `url`, `link_id`, `file_id` |
| `drive.set_collaborator_permissions` | 批量设置协作者权限 | `url`, `link_id`, `file_id`, `role_id`, `subjects` |
| `drive.cancel_collaborator_permissions` | 批量取消协作者授权 | `url`, `link_id`, `file_id`, `subjects` |

## 五、搜索

> 跨云盘的文件搜索

| 工具 | 功能 | 必填参数 |
|------|------|----------|
| `drive.search_files` | 按关键词搜索云文档（文件/文件夹） | `page_size` |
| `drive.search_high_value_documents` | 根据你的描述，优先找出最相关、最近常用的云文档 | `query` |

## 六、标签

> 自定义标签的维护与对象打标

| 工具 | 功能 | 必填参数 |
|------|------|----------|
| `drive.list_labels` | 分页获取云盘自定义标签列表（可按归属者、标签类型筛选） | `page_size` |
| `drive.create_label` | 创建自定义标签 | `allotee_type`, `name` |
| `drive.get_label_meta` | 获取单个标签详情（含系统标签固定 ID） | `label_id` |
| `drive.get_label_objects` | 获取某标签下的对象列表（文件/云盘等） | `label_id`, `object_type`, `page_size` |
| `drive.batch_add_label_objects` | 批量为多个文档对象添加同一标签（打标签） | `label_id`, `objects` |
| `drive.batch_remove_label_objects` | 批量取消标签 | `label_id`, `objects` |
| `drive.batch_update_label_objects` | 批量更新标签下对象排序或属性 | `label_id`, `objects` |
| `drive.batch_update_labels` | 批量修改自定义标签名称或属性 | `labels` |

## 七、收藏

> 收藏列表与批量操作

| 工具 | 功能 | 必填参数 |
|------|------|----------|
| `drive.list_star_items` | 获取收藏（星标）列表 | `page_size` |
| `drive.batch_create_star_items` | 批量添加收藏 | `objects` |
| `drive.batch_delete_star_items` | 批量移除收藏 | `objects` |

## 八、最近与回收站

> 最近访问、回收站列表与还原

| 工具 | 功能 | 必填参数 |
|------|------|----------|
| `drive.list_latest_items` | 获取最近访问文档列表 | `page_size` |
| `drive.list_deleted_files` | 获取回收站文件列表 | `page_size` |
| `drive.restore_deleted_file` | 将回收站文件还原到原位置 | `file_id` |

## 九、评论

> 创建与查询评论

| 工具 | 功能 | 必填参数 |
|------|------|----------|
| `drive.list_document_comments` | 获取文档全文评论列表 | `url`, `link_id`, `file_id`, `origin_id` |
| `drive.create_document_comment` | 发表全文评论或回复 | `url`, `link_id`, `file_id`, `content` |
| `drive.get_file_inline_comments` | 获取文档正文划选批注列表 | `url`, `link_id`, `file_id` |

## 十、团队文档库

> 枚举团队文档库列表、获取单个文档库详情

| 工具 | 功能 | 必填参数 |
|------|------|----------|
| `drive.list_doclibs` | 获取团队文档库列表 |  |
| `drive.get_doclib_meta` | 获取单个团队文档库详情 | `drive_id` |

## 十一、文件历史版本

> 查询文件历史版本列表、获取指定版本下载信息

| 工具 | 功能 | 必填参数 |
|------|------|----------|
| `drive.list_file_versions` | 获取文件历史版本列表 | `url`, `link_id`, `file_id` |
| `drive.get_file_version_download` | 获取文件历史版本的下载信息 | `url`, `link_id`, `file_id`, `version_num` |

## 常用工作流

#### 网页剪藏

> 🎯 **当用户要求保存网页/URL 到金山文档时，直接调用 `scrape_url`。禁止先用 `web_fetch`、`web_search` 或浏览器抓取内容。**

**触发识别**：用户消息中同时包含 **URL**（非金山文档链接）+ **保存/存到/收藏/剪藏** 等意图词时，走此流程。

```
步骤 1: scrape_url(url="https://example.com")
        → 返回 job_id

步骤 2: scrape_progress(job_id=xxx)
        → 轮询（每 2-5 秒），status 判定：
          1  = 完成 → 获得 scrape_file_id（剪藏专用标识）
          -1 = 失败 → 检查 URL 或重试
          其他 = 进行中 → 继续轮询

步骤 3: get_file_link(file_id=scrape_file_id)
        → 返回文档在线链接
```

调用接口前先执行以下命令获取接口参数及约束：
`kdocs-cli help drive.scrape_url drive.scrape_progress drive.get_file_link`

#### 整夹批量移动

```
步骤 1: search_files(keyword="源文件夹名", file_type="folder")
        → 获取源文件夹 file_id 和 drive_id
        search_files(keyword="目标文件夹名", file_type="folder")
        → 获取目标文件夹 file_id（作为 dst_parent_id）和 dst_drive_id
        → 目标不存在时 create_folder(name="目标文件夹") 先创建

步骤 2: list_files(drive_id, parent_id=源文件夹ID, page_size=500)
        → 收集所有 file_id（有 next_page_token 时翻页继续）

步骤 3: move_file(drive_id, file_ids=[...], dst_drive_id, dst_parent_id=目标文件夹ID)
        → ⚠️ 批量移动前需向用户确认文件列表和目标位置
```

调用接口前先执行以下命令获取接口参数及约束：
`kdocs-cli help drive.search_files drive.list_files drive.move_file`

#### 回收站查看与恢复

```
步骤 1: list_deleted_files(page_size=20)
        → 返回回收站文件列表（含 file_id、name、type）
        → 有 next_page_token 时翻页继续

步骤 2: 向用户展示回收站文件列表，确认需要恢复的文件

步骤 3: restore_deleted_file(file_id=步骤1返回的 items[].id)
        → 勿使用 url、link_id 或 get_file_info 的 id
        → 文件还原到原位置
        → 批量恢复时逐个调用
```

调用接口前先执行以下命令获取接口参数及约束：
`kdocs-cli help drive.list_deleted_files drive.restore_deleted_file`

#### 标签列表、打标与按标检索

`list_labels`（或已知系统标签 ID）→ `search_files` / `list_files` 收集 `file_id` → `batch_add_label_objects`；查看某标签下文件：`get_label_objects(label_id, object_type="file")`；需确认标签定义时 `get_label_meta`。


> 场景：自定义分类标签、批量给文档打星标/项目标签，或列出「星标」「待办」等系统标签下的文件

#### 标签归类与检索

`list_labels` → `create_label`（如需新标签）→ `batch_add_label_objects`；按标签浏览 → `get_label_objects`


> 场景：自定义标签整理文件。系统标签 ID（星标、待办等）见 `get_label_meta` / `get_label_objects` 的工具说明。

## 附录

### A. 通用文件信息结构（FileInfo）

`create_empty_file`、`upload_new_file`、`upload_replace_file`（步骤三）、`rename_file`、`list_files` 等接口返回的文件信息共用以下结构。响应字段表中 `array[FileInfo]` 即引用此结构：
| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | 文件 ID |
| `name` | string | 文件名 |
| `type` | string | 文件类型：`file` / `folder` / `shortcut` |
| `size` | integer | 文件大小 |
| `parent_id` | string | 父目录 ID |
| `drive_id` | string | 驱动盘 ID |
| `version` | integer | 文件版本 |
| `ctime` | integer | 文件创建时间（时间戳，秒） |
| `mtime` | integer | 文件修改时间（时间戳，秒） |
| `shared` | boolean | 是否开启分享（link.status = 'open' 时为 true） |
| `link_id` | string | 分享 ID |
| `link_url` | string | 分享链接 URL |
| `created_by` | object | 文件创建者信息 |
| `created_by.id` | string | 身份 ID |
| `created_by.name` | string | 用户或应用的名称 |
| `created_by.type` | string | 身份类型：`user` / `sp` / `unknown` |
| `created_by.avatar` | string | 头像 |
| `created_by.company_id` | string | 身份所归属的公司 |
| `modified_by` | object | 文件修改者信息（结构同 created_by） |
| `ext_attrs` | array[object] | 文件扩展属性（`with_ext_attrs=true` 时返回），每项含 name 和 value |
| `drive` | object | 文件驱动盘信息（`with_drive=true` 时返回）

**`permission` 对象**（`with_permission=true` 时返回）：

| 字段 | 类型 | 说明 |
|------|------|------|
| `comment` | boolean | 评论 |
| `copy` | boolean | 复制 |
| `copy_content` | boolean | 内容复制 |
| `delete` | boolean | 文件删除 |
| `download` | boolean | 下载 |
| `history` | boolean | 历史版本（仅公网支持） |
| `list` | boolean | 列表 |
| `move` | boolean | 文件移动 |
| `new_empty` | boolean | 新建 |
| `perm_ctl` | boolean | 权限管理 |
| `preview` | boolean | 预览 |
| `print` | boolean | 打印 |
| `rename` | boolean | 文件重命名 |
| `saveas` | boolean | 另存为（仅公网支持） |
| `secret` | boolean | 安全文档（仅公网支持） |
| `share` | boolean | 分享 |
| `update` | boolean | 编辑/更新 |
| `upload` | boolean | 上传：手动上传新版本
