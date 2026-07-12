# image-prompt-engineering-zh

## 当前项目状态

- **当前稳定版本**：未发布
- **当前开发版本**：`img2prompt-v1.0`
- **当前分支**：`codex/img2prompt-mvp`
- **下一步唯一任务**：按版本隔离规则维护 `img2prompt-v1-0`，后续版本使用独立目录

完整状态以 [`docs/PROJECT_STATE.md`](docs/PROJECT_STATE.md) 为准。

## 新会话必须先读

进入仓库后，先确认工作区、分支和 Git 状态，再阅读：

1. [`docs/PROJECT_STATE.md`](docs/PROJECT_STATE.md)
2. [`docs/ROADMAP.md`](docs/ROADMAP.md)
3. [`docs/DECISIONS.md`](docs/DECISIONS.md)
4. [`docs/PROJECT_WORKFLOW.md`](docs/PROJECT_WORKFLOW.md)
5. [`docs/CONTRIBUTING_FOR_CODEX.md`](docs/CONTRIBUTING_FOR_CODEX.md)

新会话必须复述本次唯一任务；范围未确认前，不得修改无关文件。

## 长期协作文档

- [`docs/PROJECT_WORKFLOW.md`](docs/PROJECT_WORKFLOW.md)：会话角色和版本流程
- [`docs/PROJECT_STATE.md`](docs/PROJECT_STATE.md)：唯一当前状态页
- [`docs/ROADMAP.md`](docs/ROADMAP.md)：版本级路线图
- [`docs/DECISIONS.md`](docs/DECISIONS.md)：关键决策记录
- [`docs/SESSION_HANDOFF.md`](docs/SESSION_HANDOFF.md)：新会话启动模板和交接入口
- [`docs/TEST_RECORDS.md`](docs/TEST_RECORDS.md)：测试记录规范
- [`docs/CONTRIBUTING_FOR_CODEX.md`](docs/CONTRIBUTING_FOR_CODEX.md)：Git 和文件操作规则

## 旧资料库

旧资料库位于：

`C:\Users\Voldm\Desktop\image-prompt-engineering-zh-handoff`

旧资料只作参考，不直接搬运其结构或旧版本文件。

## 当前 Skill 版本

- [`img2prompt-v1-0/`](img2prompt-v1-0/)：Img2Prompt v1.0，当前最小可用版本。
- 后续版本必须使用新的独立目录，例如 `img2prompt-v1-1/`，不得覆盖旧版本。

## 如何新开一个版本会话

1. 由总协调会话先在 `docs/ROADMAP.md` 登记版本目标、包含项、不包含项和验收标准。
2. 为该版本准备独立分支；并行工作必须使用独立 worktree 或独立目录。
3. 使用 [`docs/SESSION_HANDOFF.md`](docs/SESSION_HANDOFF.md) 的启动模板。
4. 第一条消息应说明会话角色、负责版本、工作区、分支、Git 状态和本次唯一任务。
5. 版本实现会话完成后，更新状态、测试记录和交接文档；未经明确要求不提交、推送或创建 PR。
