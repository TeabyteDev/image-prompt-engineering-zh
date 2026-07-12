# Image Analysis for Reconstruction

Use this file before writing a prompt. Describe what is visible, then decide what most affects similarity.

## Build a reconstruction brief

### 1. Locked features

List the features that must survive the first generation:

- subject count, type, and identity cues;
- pose, viewpoint, crop, and left/right placement;
- dominant silhouette and major clothing shapes;
- setting type and major foreground/background objects;
- lighting direction, time, and dominant palette;
- medium or style family.

### 2. Salient features

List features that make the reference recognizable but can tolerate small variation:

- hairstyle, eye color, expression, accessories, texture;
- gesture, interaction, weather, atmosphere, and depth cues;
- material treatment, linework, shading, and secondary objects.

### 3. Supporting features

Include only details that reinforce the composition without competing with it:

- minor decorations, background texture, distant objects, particles, and subtle color accents.

### 4. Uncertain details

Mark blurred, cropped, occluded, stylized, or ambiguous details. Use a broader description rather than inventing a precise tag.

## Inspect in this order

1. **Layout:** count, placement, scale, overlap, empty space, horizon, and crop.
2. **Subject:** body orientation, face direction, pose, expression, hair, clothing, and held objects.
3. **Camera:** distance, angle, perspective, focal emphasis, and depth of field.
4. **Scene:** location, time, weather, architecture, props, and background complexity.
5. **Light and color:** source direction, softness, contrast, temperature, palette, and glow.
6. **Rendering:** realism level, line quality, shading, texture, medium, and stylization.

## Prioritization test

For every candidate detail, ask:

> If this detail changes, would a viewer immediately say the generated image is no longer the same scene?

If yes, place it in locked or salient features. Do not pad the prompt with low-impact observations.

## Prompt-ready ordering

When a tag-oriented prompt is appropriate, preserve this order:

`subject → appearance → clothing → pose/action → scene/layout → lighting/color → style → camera`

For prose-oriented prompts, lead with the locked subject and composition, then add lighting, style, and supporting details in descending importance.
