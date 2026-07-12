# Img2Prompt v1.0

## 目的

本文件夹保存第一个最小可用版本的 Img2Prompt Skill。

文件夹名使用 `img2prompt-v1-0`，因为 Skill 名称必须使用小写字母、数字和连字符。产品版本仍记作 **v1.0**。

v1.0 只验证这一条流程：

`上传图片 -> 视觉分析 -> ComfyUI Positive/Negative Prompt -> 手动跑一次首图`

## 已包含

- 分析一张上传的参考图。
- 输出简短的图片分析。
- 输出可直接复制的英文 `Positive Prompt`。
- 输出短而有针对性的英文 `Negative Prompt`。
- 只给出首轮运行所需的最少参数建议。
- 说明如何把 Prompt 填入现有的 ComfyUI 工作流。

## 明确不包含

- 标签库。
- 画师串或画风链。
- 自动生成循环。
- Prompt 数据库。
- 自动控制 ComfyUI。
- 复杂的 workflow JSON 或节点图。

## 文件说明

- `SKILL.md`：Skill 的核心指令和 v1.0 行为。调用名为 `$img2prompt-v1-0`。
- `agents/openai.yaml`：Skill 列表和调用入口所需的 UI 元数据。

## 当前测试状态

Skill 结构和 Prompt 交接流程已通过校验。已使用真实参考图尝试连接本地 ComfyUI，但当前运行环境在执行阶段失败：

`RuntimeError: hostbuf_file_reader_read failed`

重跑时推进到 `50% - UNet加载器`，随后界面显示 `Reconnecting`，没有生成首张图。运行环境排查暂时延期。

## 版本隔离规则

每个版本都必须使用独立文件夹，不覆盖旧版本。例如：

- `img2prompt-v1-0/`
- `img2prompt-v1-1/`

新版本应复制并独立演进，不直接修改已经冻结的旧版本。
