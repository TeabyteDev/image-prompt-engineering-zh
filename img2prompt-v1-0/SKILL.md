---
name: img2prompt-v1-0
description: Analyze an uploaded reference image and turn it into a concise, copyable ComfyUI positive prompt, negative prompt, and first-run settings. Use when the user wants to recreate, study, or derive an image-generation prompt from an attached image, while keeping the workflow manual and limited to one initial generation.
---

# Img2Prompt

**Version:** v1.0

## Goal

Convert one uploaded image into the smallest useful handoff for a first ComfyUI run:

`image -> visual analysis -> positive prompt + negative prompt -> manual first run`

Do not build tag libraries, artist-style chains, automatic loops, prompt databases, or complex workflow files unless the user explicitly expands the scope.

## Workflow

### 1. Check the input

- Confirm that an image is attached and visible.
- If no image is available, ask the user to upload one before analyzing.
- Treat the image as the only source of truth. Mark uncertain details as uncertain instead of inventing them.

### 2. Analyze only what helps the first generation

- Identify the main subject and count, pose/action, framing, camera angle, composition, environment, lighting, color palette, materials, and overall visual language.
- Preserve salient image-specific traits such as silhouette, wardrobe, object placement, mood, and aspect ratio.
- Ignore metadata, hidden backstory, and unsupported identity claims.
- Keep the analysis short: a few bullets, not a taxonomy.

### 3. Generate the ComfyUI prompt

Output in this order:

1. **Positive Prompt** - one copyable English paragraph, using concrete visual attributes rather than vague praise. Order it as subject -> composition -> environment -> lighting/color -> style/material -> camera/quality.
2. **Negative Prompt** - a short, image-specific list. Include only likely failure modes; avoid a huge generic tag dump.
3. **First-run settings** - give only the minimum useful assumptions:
   - Match the source aspect ratio.
   - Use the user's existing checkpoint/workflow when available.
   - Otherwise suggest a neutral baseline of 25-30 steps, CFG 5-7, random seed, and denoise 1.0 for a text-to-image first pass.
   - Tell the user to adjust resolution to the selected model family rather than pretending one size fits every checkpoint.

Explain the result in the user's language, but keep prompts in English by default for ComfyUI compatibility. Use fenced code blocks for both prompts so the user can paste them directly into ComfyUI. Do not add LoRAs, ControlNet, IP-Adapter, artist names, or complex node graphs unless the user asks for them.

### 4. Hand off for one manual run

- Explain briefly where to paste the positive and negative prompts: the two `CLIP Text Encode` nodes feeding the `KSampler`.
- Tell the user to queue one prompt and inspect the result.
- Stop there. Ask them to return with the generated image or a concrete mismatch before proposing a second iteration.

## Response Template

Use this compact structure:

````markdown
## Image analysis
- Subject:
- Composition:
- Lighting / palette:
- Style / material:
- Uncertain details:

## ComfyUI prompt

### Positive Prompt
```text
...
```

### Negative Prompt
```text
...
```

## First manual run
- Workflow:
- Resolution / aspect ratio:
- Steps / CFG / seed:
- Paste prompts into the two CLIP Text Encode nodes, queue one image, then compare.
````

If the user asks only for a prompt, keep the same order but omit the manual instructions. If the image is ambiguous, state the ambiguity and provide the safest usable approximation.
