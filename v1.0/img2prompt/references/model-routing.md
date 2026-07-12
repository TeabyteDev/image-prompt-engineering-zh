# Model Routing

Choose one output dialect. Do not output multiple dialects by default.

## A. Tag-oriented local workflows

Use for Stable Diffusion 1.5-era anime checkpoints, NovelAI, and compatible ComfyUI / WebUI workflows.

- Write concise English tags in priority order.
- Use [common-tags.md](common-tags.md) only for exact common vocabulary.
- Include a separate negative prompt only when the selected workflow supports it.
- Add weighting only when the user confirms a syntax-aware local workflow and needs emphasis.

## B. Hybrid local workflows

Use for modern local models that accept both short descriptive phrases and selected tags.

- Keep the reconstruction brief's order.
- Prefer clear subject, composition, lighting, and style phrases over a long tag dump.
- Do not carry over model-specific quality tokens or weighting syntax by habit.

## C. Prose-oriented online workflows

Use for hosted generators that work best from natural-language instructions.

- Write one compact, subject-first paragraph.
- State framing, pose, spatial layout, light, palette, and rendering style explicitly.
- Do not append SD-only quality tokens, a Danbooru tag dump, or unsupported weighting syntax.
- Supply a negative prompt only if that specific service exposes one.

## D. Target not specified

Use the **SD/ComfyUI tag-compatible baseline** as the primary result and label it as an assumption. Also state that a model-specific rewrite can improve results.

## E. Unknown or custom model

Return the reconstruction brief plus a concise natural-language prompt. Ask for the model name only if a second pass is needed.

## Prompt length

Use only enough detail to preserve the locked and salient features. If the prompt becomes a catalogue, remove supporting features before removing structure, pose, composition, lighting, or style.
