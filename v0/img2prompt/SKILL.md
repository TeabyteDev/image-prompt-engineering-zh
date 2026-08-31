---
name: img2prompt
description: Use when a user provides a reference image and wants a reconstruction-oriented prompt for a specified image-generation model, optionally with iterative generation, visual scoring, tag lookup, artist/style lookup, or ComfyUI execution. This skill prioritizes visual similarity over recovering an unknowable original prompt.
---

# Img2prompt

## Overview

Turn a reference image into a compact, target-model-specific reconstruction package: prompt, negative prompt or exclusions, parameters, and (when approved) a bounded generate → compare → refine loop.

Do **not** load the whole tag or artist catalog. This skill routes to small indexes first and only opens the relevant shard or raw-source record when needed.

## Required workflow

1. Confirm the reference image and target generator. If no target is given, ask for one rather than emitting every platform's syntax.
2. Read [task-routing.md](references/task-routing.md), then [image-analysis.md](references/image-analysis.md). When the reference has a dominant subject type, also read [subject-routing.md](references/subject-routing.md).
3. Create a reconstruction spec using [reconstruction-spec.md](references/reconstruction-spec.md). Treat visible evidence as stronger than guessed semantic labels.
4. Read [model-routing.md](references/model-routing.md), then load exactly one matching model guide. If the exact model/UI capabilities are uncertain, read [adapter-capabilities.md](references/adapter-capabilities.md) before compiling:
   - [models/online.md](references/models/online.md) for hosted image models;
   - [models/local.md](references/models/local.md) for SDXL, SD Forge, or other local diffusion UIs;
   - [comfyui-adapter.md](references/comfyui-adapter.md) when the target is ComfyUI.
5. For i2i, image-reference, ControlNet, inpainting, or layout-preservation work, read [i2i-control-strategy.md](references/i2i-control-strategy.md) before choosing prompt changes. For t2i, skip it unless the user will use a reference/control image.
6. Resolve the catalog root with [data-access.md](references/data-access.md). Use scripts/search_catalog.py for a narrow lookup and scripts/propose_tags_from_spec.py for high-confidence tag-block proposals; do not manually load a whole catalog or artist shard. For an explicit artist/style hypothesis, read [artist-style.md](references/artist-style.md) and use `scripts/resolve_artist_terms.py`; do not identify an artist from visual resemblance alone.
7. Produce the prompt package using [prompt-compiler.md](references/prompt-compiler.md). For a reproducible artifact or dialect conversion, read [reconstruction-schema.md](references/reconstruction-schema.md), [prompt-layering.md](references/prompt-layering.md), [spec-lint.md](references/spec-lint.md), and [prepare-reconstruction.md](references/prepare-reconstruction.md); use `scripts/prepare_reconstruction.py` to lint, compile, and initialize the session without generating. For a named provider/UI, prefer a confirmed [model-adapter-schema.md](references/model-adapter-schema.md) file over an assumed model family. Preserve uncertainty as alternatives, not invented detail.
8. Run the loop only when the user explicitly approves generation. Follow [auto-reconstruction-loop.md](references/auto-reconstruction-loop.md), [evaluation-rubric.md](references/evaluation-rubric.md), [iteration-session-schema.md](references/iteration-session-schema.md), and [iteration-diagnosis.md](references/iteration-diagnosis.md). For ComfyUI execution, also read [comfyui-adapter.md](references/comfyui-adapter.md). Use `scripts/inspect_comfyui_workflow.py` on an API workflow before creating its mapping; select every mapping explicitly rather than guessing a positive/negative encoder or an image loader.

## Output contract

Unless the user asks for a different format, output:

- **Target and assumptions** — model, aspect ratio, seed policy, and unresolved visual facts.
- **Positive prompt** — ordered by composition, subject, environment, lighting, visual medium, then optional style/artist terms.
- **Negative prompt / exclusions** — only if the target supports one.
- **Suggested controls** — model-native parameters, not fake universal parameters.
- **Iteration delta** — only after a generated candidate has been compared to the reference.

## Safety and accuracy rules

- The objective is approximate visual reconstruction, not a claim to recover the original prompt or exact artist identity.
- Use artist names only as optional style anchors when the selected target accepts them. Do not imply endorsement, provenance, or training-data certainty.
- Keep NSFW tags in the catalog as reference data, but only use them when the user asks for an allowed adult-oriented reconstruction and the chosen service permits it. Otherwise omit them and explain the platform constraint briefly.
- Do not send a reference image, prompt, or personal data to an online provider without the user's approval.
- Do not start ComfyUI, alter a workflow, or submit a generation job merely because the user asked for a prompt.

## Catalog locations

In this workspace, runtime catalogs are at `../catalogs/` and immutable upstream materials are at `../sources/`. When the Skill is copied into Codex's global skill directory, set `IMG2PROMPT_DATA_ROOT` to the absolute `v0` directory before attempting catalog lookup. Consult [data-access.md](references/data-access.md) before using them.
