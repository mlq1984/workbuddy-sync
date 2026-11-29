# 完整 Skill 升级（跨 drive 能力）

本 Skill 当前仅含 **云盘 + 在线 Markdown**，可直接使用；其余文档类型或组件内编辑须先升级为 `check_skill_update` 返回的最新完整包，再按升级后 Skill 路由。

| 情况 | 动作 |
|---|---|
| 云盘管理、在线 Markdown（`.md`） | `references/drive.md` + SKILL「读写主路径」 |
| 上表以外（含局部更新、类型专属、AI 生成等） | **本节升级**，勿在未升级时调用非 `drive` CLI |

### 升级步骤

1. 读本目录相邻 `SKILL.md` frontmatter 的 `version`、`name`，执行：  
   `kdocs-cli call check_skill_update --args '{"version":"<version>","skill_name":"<name>"}'`
2. `update_available: true` → 按返回 `instruction` 下载 zip，解压**替换当前 Skill 根目录**（保留 Token），重读本 Skill 后再执行业务
3. 升级完成前：勿声称已完成跨域编辑；勿用本包文档猜测非 drive 工具

### 向用户说明（仅此时）

当前为精简包，仅含云盘与在线 Markdown；要完成表格/文档编辑等需先更新到完整 Skill（可按上一步自动处理）。
