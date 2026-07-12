# Automatic Reconstruction Loop

Use this module only when the user explicitly asks to generate, compare, and refine automatically.

## Consent and capability gate

Before generating anything, verify all of the following:

1. the original reference image is visible;
2. the environment can generate an image from the prompt or reference image;
3. the environment can inspect the generated result afterward;
4. the user explicitly agrees to repeated generation calls and any associated time or cost.

If any capability is missing, do not simulate an automatic loop. Produce the initial prompt and ask the user to upload the generated candidate for manual comparison.

Ask one concise consent question when the user has not already supplied consent:

> I can generate and compare up to 5 candidates, stopping at a weighted similarity score of 60/100 or when improvement stalls. This may use generation quota or cost. Do you want to start?

## Defaults

- target score: **60 / 100**;
- maximum rounds: **5**;
- plateau rule: stop after **two consecutive** rounds improve the best score by fewer than **5 points**;
- winner: retain the best-scoring candidate, not simply the newest candidate.

Allow the user to override the score or round cap before the loop begins.

## Round 0: establish the baseline

1. Read the core image-analysis, model-routing, and reconstruction-workflow references.
2. Create the reconstruction brief and the first prompt.
3. Prefer image-reference or image-to-image generation when the target supports it and fidelity is the goal.
4. Record the prompt, available parameters, and chosen generation path as `v0`.
5. Generate one candidate image.

## Compare the candidate to the original

Score each dimension from 0 to 100 based on visible similarity:

| Dimension | Weight | Evaluate |
| --- | ---: | --- |
| Composition and spatial layout | 30% | crop, camera angle, placement, scale, overlap, and silhouette |
| Subject and key objects | 30% | pose, appearance, clothing, held objects, and high-salience details |
| Light, palette, and environment | 20% | source direction, time, color balance, atmosphere, and background |
| Style and material treatment | 20% | realism level, linework, shading, texture, and rendering medium |

Calculate the weighted score:

`composition × 0.30 + subject × 0.30 + light × 0.20 + style × 0.20`

Use the score as a consistent decision aid, not as objective proof of a literal percentage match.

## Refine one cause at a time

When the target score is not reached:

1. Find the lowest-scoring dimension and identify the largest visible mismatch.
2. Change only the prompt or parameter group that addresses that mismatch.
3. Preserve all locked features that already match; do not rewrite the entire prompt.
4. Record a short patch: **remove**, **replace**, **add**, **emphasize**, or **adjust control**.
5. Generate the next candidate and rescore it.

Typical routing:

- layout / pose mismatch → correct crop, viewpoint, spatial wording, or available structure control;
- subject / clothing mismatch → correct the locked appearance or garment details;
- light / environment mismatch → correct light direction, time, palette, and background priority;
- style mismatch → correct medium, linework, shading, and the transformation strength if image-to-image is available.

## Stop conditions

Stop immediately when any condition is true:

1. the best weighted score reaches the target;
2. the maximum round cap is reached;
3. the plateau rule is met;
4. generation fails, quota is exhausted, or the user cancels;
5. the remaining mismatch requires a human choice, such as whether to prioritize face, pose, clothing, composition, or style.

## Final handoff

Always report:

- best candidate round and weighted score;
- score breakdown;
- best prompt and relevant parameters;
- iteration patches;
- reason the loop stopped.

If the target was not reached, ask one focused question:

> For the next attempt, which should take priority: face/identity, pose/composition, clothing/props, or style/lighting?
