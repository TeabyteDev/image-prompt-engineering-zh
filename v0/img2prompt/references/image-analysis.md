# Image analysis for reconstruction

Describe what can be seen before choosing tags. Work from high-impact, observable features to lower-impact decoration.

## Evidence order

1. **Canvas and composition:** aspect ratio, crop, camera distance/angle, subject count, placement, pose silhouette, depth layers.
2. **Main subject:** type, approximate age presentation, body proportions, face direction, hair, clothing, held objects, defining traits.
3. **Scene:** location, horizon, background objects, weather, time of day, atmosphere.
4. **Lighting and palette:** key direction, contrast, dominant colors, bloom/rim light, fog, color grade.
5. **Image making:** photo/illustration/3D, line quality, brush texture, rendering density, lens or perspective cues.
6. **Fine detail:** accessories, patterns, text (only when legible), micro-effects.

## Confidence labels

Mark each consequential observation as:

- **Observed:** directly visible.
- **Likely:** visible but ambiguous.
- **Hypothesis:** used only as a controlled alternative in a later iteration.

Never convert an uncertainty into a confident named character, franchise, artist, camera model, or material.

## Minimum reconstruction spec

```text
canvas:
composition:
subjects:
environment:
lighting_palette:
medium_style:
must_match:
uncertainties:
avoid:
```

`must_match` should contain no more than 3–6 image-defining constraints. It drives the first prompt and the scoring loop.
