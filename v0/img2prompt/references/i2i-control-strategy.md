# I2I and reference-control strategy

Use text to describe **what must remain visible**; use an image/control mechanism to preserve **where it is and how it is shaped**. Do not promise that prompt wording alone can reproduce an exact layout.

## Choose the control channel first

| Dominant mismatch / goal | Prefer | Prompt role |
| --- | --- | --- |
| Keep the same image, change details or finish quality | img2img / image edit with low-to-medium denoise | Describe retained anchors and the one intended change. |
| Preserve pose, silhouette, or composition | pose/depth/edge/line control if available | Describe subject and scene; do not fight control with contradictory pose text. |
| Preserve face/character appearance | approved identity/reference adapter | Describe visible attributes, not an assumed real identity. |
| Preserve palette and rendering feel | style/reference adapter or low-denoise img2img | Use medium/style descriptors after composition. |
| Replace one local area | mask/inpainting | Describe the masked replacement and explicitly retain surrounding context. |
| Build from text only | t2i | Put camera/layout and subject anchors first; expect more iteration. |

## Initial i2i policy

1. Freeze resolution and aspect ratio to the reference unless a crop is intentional.
2. Start with the least destructive control setting that can preserve the required anchor.
3. Change one control family at a time: denoise/strength, structural control, identity/reference strength, then prompt.
4. When the candidate drifts in composition, lower generative freedom or strengthen structural control before adding more text.
5. When the candidate is structurally correct but visually flat, adjust medium, lighting, materials, or style after preserving anchors.

## i2i parameter discipline

- Record image strength/denoise, control weight, start/end timing, seed, and resize/crop mode for every round.
- Do not copy SD-family numeric ranges to hosted models; use the provider's named strength controls.
- Do not use an unmasked edit to solve a local defect when masking is available.
- If a subject's pose and camera framing are the top two anchors, score them before face detail or texture.

## Prompt changes after an i2i comparison

Classify the failure before editing:

- **Structure failure:** change control or crop, not style words.
- **Subject failure:** correct count, pose, distinguishing clothing/prop, and spatial relation.
- **Scene/light failure:** correct depth layer, time, key-light direction, and dominant palette.
- **Medium failure:** adjust rendering descriptors or compatible style anchor only after the first three are stable.
