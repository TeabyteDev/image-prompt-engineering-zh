# Prompt layering and ablation

Generate with a **core** prompt before a **full** prompt when composition, pose, subject count, or scene layout is still uncertain.

- **Core layer:** layout + subject + scene/light. It diagnoses structural fidelity with the fewest style variables.
- **Full layer:** core + medium + optional style + only the required emphasis. Use after core anchors are stable, or when the reference clearly requires the rendering treatment from round 1.

For tag-oriented models, use `tag_blocks` in the reconstruction spec to preserve the same order. If blocks are unavailable, the compiler keeps `core` equal to the verified tag list and warns that a style ablation is not possible.

## Iteration rule

1. If composition or subject is below 15/30, use the core layer and adjust controls/crop/subject anchors.
2. If composition and subject are stable but medium/style is weak, retain the core layer and add or revise only the full layer's medium/style terms.
3. Keep core and full strings in the round log. Never rewrite both layers without recording the reason.
