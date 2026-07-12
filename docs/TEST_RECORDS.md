# 测试记录规范

本文档只定义测试记录格式，不记录具体业务测试内容。

## 记录要求

每次验证至少记录以下字段：

- **测试目的**：要确认什么，为什么验证。
- **输入**：使用的文件、参数、数据或前置条件。
- **环境**：工作区、分支、工具版本和其他必要环境信息。
- **操作**：按顺序记录实际执行的操作。
- **输出**：实际观察到的结果、日志或产物位置。
- **结果**：通过、失败、部分通过或未执行。
- **已知偏差**：与预期不一致的地方、限制和未覆盖内容。
- **关联版本和 commit**：对应版本、分支、commit；如有 PR 一并记录。

## 测试记录模板

```markdown
## [日期] [测试名称]

- 测试目的：
- 输入：
- 环境：
- 操作：
- 输出：
- 结果：通过 / 失败 / 部分通过 / 未执行
- 已知偏差：
- 关联版本和 commit：
- 关联 PR：
```

## 2026-07-12 `img2prompt-v1.0` 初始校验

- 测试目的：确认新建 Skill 具备最小结构，并明确图片到首个 ComfyUI Prompt 的单次手动流程。
- 输入：`img2prompt-v1-0/SKILL.md`、`img2prompt-v1-0/agents/openai.yaml`。
- 环境：工作区 `C:\Users\Voldm\Desktop\image-prompt-engineering-zh`，分支 `codex/img2prompt-mvp`。
- 操作：运行 `skill-creator` 的 `init_skill.py` 创建 Skill；编辑最小指令；先直接运行 `quick_validate.py`，因环境缺少 `PyYAML` 失败；再用临时最小 YAML shim 运行同一校验脚本。
- 输出：`Skill is valid!`
- 结果：通过。
- 已知偏差：尚无真实参考图片和 ComfyUI 工作流，暂不能验证视觉分析质量或实际出图；原生 Python 环境缺少 `PyYAML`，校验使用了临时 shim。
- 关联版本和 commit：`img2prompt-v1.0`；暂无 commit。
- 关联 PR：暂无。

## 2026-07-12 `img2prompt-v1.0` ComfyUI 首次实跑

- 测试目的：用真实参考图验证“图片分析 -> ComfyUI Prompt -> 手动首张图”的最小闭环。
- 输入：`C:\Users\Voldm\Desktop\美图\a45abc8eb52ba5ce79615157940fdbfa_720.png`；本地 ComfyUI `http://127.0.0.1:8188/`。
- 环境：ComfyUI `0.27.0`；Python `3.13.11`；PyTorch `2.9.1+cu130`；NVIDIA GeForce RTX 5060 Laptop GPU；分支 `codex/img2prompt-mvp`。
- 操作：读取现有工作流；将正向 Prompt 和负向 Prompt 写入两个 `CLIP Text Encode` 节点；点击一次“运行”；等待任务结束。
- 输出：任务进入队列并开始执行；在 `CLIPTextEncode` 阶段失败，界面报错 `RuntimeError: hostbuf_file_reader_read failed`；未生成首张图。
- 结果：部分通过（Skill 输出和手动排队流程通过，ComfyUI 实际出图失败）。
- 已知偏差：当前失败发生在 ComfyUI/运行环境的 CLIP 编码阶段，不足以证明 Prompt 本身有问题；尚未进一步排查模型、显存/内存或自定义节点状态。
- 关联版本和 commit：`img2prompt-v1.0`；暂无 commit。
- 关联 PR：暂无。

## 2026-07-12 `img2prompt-v1.0` ComfyUI 重跑

- 测试目的：确认首次失败是否可以通过不改 Prompt、直接再次运行恢复。
- 输入：同一参考图 `C:\Users\Voldm\Desktop\美图\a45abc8eb52ba5ce79615157940fdbfa_720.png`；同一 ComfyUI 工作流和 Prompt；本地端口 `8188`。
- 环境：ComfyUI `0.27.0`；Python `3.13.11`；PyTorch `2.9.1+cu130`；NVIDIA GeForce RTX 5060 Laptop GPU；分支 `codex/img2prompt-mvp`。
- 操作：重新打开 ComfyUI；确认正向/负向 Prompt 仍在两个 `CLIP Text Encode` 节点；点击一次“运行”；等待运行状态。
- 输出：任务从 `CLIP文本编码` 推进到 `50% - UNet加载器`；随后界面进入 `Reconnecting`，队列显示为 0；后续读取本地 `8188/queue` 已无法连接；未生成图片；用户要求停止继续运行。
- 结果：失败。
- 已知偏差：未确认 ComfyUI 后端断连的根因；本次没有修改 Prompt、模型或节点配置。
- 关联版本和 commit：`img2prompt-v1.0`；暂无 commit。
- 关联 PR：暂无。

## 记录边界

- 测试会话只记录实际执行过的验证。
- 不用测试记录替代版本验收标准。
- 失败或部分通过必须说明复现条件和下一步，不得只写结论。
