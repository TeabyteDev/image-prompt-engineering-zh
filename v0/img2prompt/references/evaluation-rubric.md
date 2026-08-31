# Reconstruction evaluation rubric

Use this after every approved generated candidate. The numeric score guides iteration; it is not an objective image-similarity claim.

## Score and gates

Score four dimensions:

- composition and spatial layout: 30;
- subject, pose, and key objects: 30;
- lighting, palette, and environment: 20;
- style, materials, and finish: 20.

Apply these gates before declaring success:

1. A candidate cannot pass 60/100 if a declared `must_match` anchor is absent or materially wrong.
2. A composition or subject score below 15/30 means fix structure/subject before adding style terms.
3. If a later round scores lower, retain the prior best and carry forward only the validated improvement.

## Comparison method

1. Compare coarse silhouette, crop, horizon, and subject placement at reduced detail.
2. Compare main subject count, pose, body orientation, costume, and key props.
3. Compare lighting direction, dark/light mass, palette, and environmental depth.
4. Compare linework, texture, lens, rendering density, and optional style anchors.

For each mismatch, record: **visible evidence → likely cause → one change**. Do not make multiple unrelated changes in one round unless the user deliberately requests a broader exploration batch.
