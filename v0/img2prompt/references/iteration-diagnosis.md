# Iteration diagnosis

After scoring a candidate, use scripts/diagnose_iteration.py with the reconstruction session before changing the next prompt.

The tool chooses the weakest normalized rubric dimension and returns a constrained change scope:

| Weakest dimension | Prompt layer | Change first | Hold steady |
| --- | --- | --- | --- |
| Composition | core | crop, framing, structural/reference control, layout anchors | style, artist terms, material detail |
| Subject | core | subject count, pose, key prop, verified identity/reference control | style and unrelated lighting |
| Light/environment | core | scene/light block, depth layer, palette, lighting direction | layout and subject block |
| Style/material | full | medium, rendering, material, optional style anchors | core composition/subject/scene |

The diagnosis is a guardrail, not a visual evaluator. Confirm its recommendation against the reference and the recorded largest mismatches. It never edits prompts, starts generation, or overrides user priorities.
