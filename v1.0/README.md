# Img2Prompt v1.0

一个面向**参考图复现**的轻量 Skill。上传图片后，它先建立复现规格，再为一个目标模型或工作流输出可执行的 prompt 与建议。

## 目录

```text
v1.0/
└── img2prompt/
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    └── references/
        ├── image-analysis.md
        ├── reconstruction-workflow.md
        ├── model-routing.md
        └── common-tags.md
```

## 模块分派

| 需求 | 读取内容 |
| --- | --- |
| 所有图片反推任务 | `SKILL.md` + `image-analysis.md` |
| 决定文生图、图生图或本地控制路径 | `reconstruction-workflow.md` |
| 用户指定或未指定目标模型 | `model-routing.md` |
| 需要 Stable Diffusion / NovelAI 风格的精确常用 tag | `common-tags.md` |

不要一次性加载全部 reference。`common-tags.md` 只是小型 SFW 常用词库；只有需要精确 tag 时才使用。

## 标签来源

标签名称按 [NovelAI Tags](https://tags.novelai.dev/) 的常见 Danbooru / NovelAI 语法整理，并只保留高频、通用、适合 V1 的小型子集。该库不复制上游说明文本或完整数据集；扩充前请确认上游数据许可与目标平台规则。
