---
name: img2prompt
description: Analyze an uploaded reference image and create a reconstruction-oriented prompt, parameters, and workflow for one target image-generation model or local setup. Use when a user asks to reverse-engineer a prompt, recreate an image, make an image-to-prompt result, or obtain an SD, ComfyUI, NovelAI, Flux, Midjourney, DALL-E, Seedream, or other model-specific reconstruction plan from an image.
---

# Img2Prompt

Create the most useful **reconstruction plan**, not a fictional claim about the exact original prompt. Optimize for visual similarity within the selected generator's capabilities.

## Core rules

- Treat the image as the source of truth. Do not add distinctive subjects, objects, text, or style claims that are not visible.
- Separate observations into **locked features**, **salient features**, **supporting features**, and **uncertain details**.
- Produce one primary target-model result. Do not generate a pile of platform variants unless the user explicitly asks.
- Prefer high-impact structure over filler: subject identity, pose, spatial layout, camera, lighting, palette, medium, and signature details.
- State that a text prompt alone cannot guarantee a near-identical image. When the user can upload the reference to the generator, recommend the strongest supported image-reference or local image-to-image route.
- Never use a tag merely because it is present in the tag library. Select only tags supported by the image and useful for the target model.

## Inputs

- **Required:** an image, or a detailed textual description if no image can be attached.
- **Preferred:** target model or platform, and whether the user can use an image reference / local image-to-image workflow.
- **Optional:** requested aspect ratio, checkpoint, LoRA, style constraint, or desired similarity priority.

If the image is missing, ask for it. If only text is supplied, proceed but clearly label the result as text-derived.

## Workflow

1. Read [image-analysis.md](references/image-analysis.md) for every image task. Build the reconstruction brief before drafting a prompt.
2. Read [model-routing.md](references/model-routing.md) to choose the output dialect. If no target is supplied, use the **SD/ComfyUI tag-compatible baseline** and state that assumption; do not block the user with a question.
3. Read [reconstruction-workflow.md](references/reconstruction-workflow.md) to choose the appropriate t2i, image-reference, i2i, or local-control path.
4. Read [common-tags.md](references/common-tags.md) only when composing a tag-oriented prompt and an exact common tag is needed.
5. Translate the same reconstruction brief into the selected target's prompt style. Preserve the priority order rather than mechanically translating every word.

## Output

Use these sections, omitting sections that do not apply:

1. **复现判断** — target assumption, recommended route, and the largest unavoidable limitation.
2. **复现规格** — locked features; salient features; supporting features; uncertain details.
3. **Prompt (target: …)** — one copy-ready prompt in the selected model's appropriate format.
4. **Negative Prompt** — include only for tools or workflows that accept a separate negative prompt.
5. **参数与控制建议** — aspect ratio, generation mode, and only the controls the user can plausibly use.
6. **首轮检查点** — the two or three visual mismatches to inspect first and the matching adjustment direction.

Put copy-ready prompts in fenced code blocks. Keep explanations concise enough that the prompt remains the focal deliverable.

## Boundaries

- Do not perform OCR, identify real people, or fabricate a hidden backstory for the image.
- Do not claim the result will be pixel-identical.
- Do not invent tool flags, control nodes, checkpoint names, or parameters that the user did not establish.
- When a request is only a general caption, object-identification question, or unrelated image edit, do not apply this Skill.
