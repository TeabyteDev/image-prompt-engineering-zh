# Reconstruction spec lint

Run `scripts/lint_reconstruction_spec.py <spec.json>` before compiling a reusable package or starting an iteration session.

The linter flags likely mistakes; it does not decide visual truth. Resolve or consciously accept each warning before generation:

- duplicated prompt/tag terms;
- mutually exclusive simple anchors (for example day/night or indoors/outdoors);
- conflicting subject-count tags;
- t2i specs that contain i2i-only controls;
- inpaint mode with no mask control;
- mismatch between `tag_terms` and `tag_blocks`.

Do not suppress a warning merely to obtain a clean report. Update the reconstruction spec, target mode, or control plan with evidence from the reference image.
