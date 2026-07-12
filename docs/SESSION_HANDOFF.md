# 会话交接入口

新会话必须先完成启动确认，再开始讨论或修改文件。交接内容以 `PROJECT_STATE.md` 为当前状态依据。

## 新会话启动模板

可复制以下内容作为新会话第一条消息：

```text
我将作为【总协调会话 / 版本实现会话 / 实验/测试会话】处理【版本名或任务名】。

开始前我会：
1. 确认工作区为：C:\Users\Voldm\Desktop\image-prompt-engineering-zh
2. 运行并确认：
   git status -sb
   git branch --show-current
3. 阅读：
   docs/PROJECT_STATE.md
   docs/ROADMAP.md
   docs/DECISIONS.md
   docs/PROJECT_WORKFLOW.md
   docs/CONTRIBUTING_FOR_CODEX.md
4. 复述本次唯一任务：【填写唯一任务】
5. 在范围未确认前，不修改无关文件。

完成后我会更新：
- docs/PROJECT_STATE.md
- docs/SESSION_HANDOFF.md
- 与本次工作相关的测试记录或决策记录
```

## 交接时必须说明

- 会话角色和负责版本。
- 工作区路径、当前分支和 Git 状态。
- 已完成内容。
- 未完成内容。
- 阻塞项。
- 下一步唯一任务。
- 未提交变更、关联 commit 和 PR（如有）。
- 是否可以由下一会话继续修改。

## 当前版本交接

- 版本：`img2prompt-v1.0`
- 目标：保存并交接最小 Img2Prompt Skill 的当前阶段版本。
- 范围：上传图片、视觉分析、Positive/Negative Prompt、首轮参数和手动 ComfyUI 跑图说明。
- 明确不做：标签库、画师串、自动循环、复杂文档、自动控制 ComfyUI。

## 2026-07-12 会话进度

- 已完成：创建隔离目录 `img2prompt-v1-0/`；其中包含 `SKILL.md`、`README.md` 和 `agents/openai.yaml`；Skill 本体标记为 v1.0；通过结构校验。
- 已完成：使用 `C:\Users\Voldm\Desktop\美图\a45abc8eb52ba5ce79615157940fdbfa_720.png` 生成并填入一组 ComfyUI 正向/负向 Prompt。
- 已完成：在本地 `http://127.0.0.1:8188/` 实际点击运行两次。
- 未完成：尚未生成首张图。
- 阻塞项：首次运行报 `RuntimeError: hostbuf_file_reader_read failed`；重跑到 `50% - UNet加载器` 后进入 `Reconnecting`；随后端口 `8188` 无法连接。
- 当前决定：本轮停止继续跑图，不修改 v1.0 Prompt 逻辑；后续先排查 ComfyUI 模型/运行时状态。
- 工作区：`C:\Users\Voldm\Desktop\image-prompt-engineering-zh`
- 分支：`codex/img2prompt-mvp`
- Git：存在未提交变更；暂无 commit 或 PR。
- 可继续性：可以由下一会话从运行环境排查继续，不需要重建 Skill 结构。
- 版本隔离规则：后续版本新建独立目录，例如 `img2prompt-v1-1/`，不得覆盖 `img2prompt-v1-0/`。

## 交接边界

- 未确认范围前不得修改无关文件。
- 不把旧资料库中的文件直接复制为当前结构。
- 不把未验证内容写成已完成。
- 交接完成前不得隐瞒未提交变更或工作区占用情况。
