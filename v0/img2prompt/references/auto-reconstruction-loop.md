# Automatic reconstruction loop

Run only after the user explicitly approves image generation and confirms the destination model/workflow.

## Defaults

- **Target score:** 60 / 100
- **Maximum rounds:** 5
- **Stop early:** best-score improvement is under 5 points across two consecutive rounds
- **Selection:** preserve the best candidate, never simply the newest candidate

## Per-round procedure

1. Freeze the reconstruction spec, target aspect ratio, control inputs, and baseline settings. If the seed is unknown and the budget permits, make a declared exploration batch only in round 0 using `run_comfyui_workflow.py --seeds`; then lock the best seed.
2. Compare reference and candidate with a multimodal visual review using `evaluation-rubric.md`.
3. Record concise evidence for every deduction. The score is a heuristic decision aid, **not** an objective similarity percentage.
4. Change only the largest causal mismatch. For i2i, decide whether the defect is structure, subject, scene/light, or medium before changing text; use `i2i-control-strategy.md`.
5. Keep a prompt delta and a control delta. Do not make unrelated prompt, seed, denoise, control, and sampler changes in the same diagnostic round.
6. Stop at target, max rounds, early-stop rule, or an execution/safety failure.

Use [iteration-diagnosis.md](iteration-diagnosis.md) and scripts/diagnose_iteration.py after recording the round to select a constrained next change scope.

Before resuming a saved loop, run `scripts/update_reconstruction_session.py audit --session <session.json>`. Do not continue an invalid session or reuse a candidate as a new round; correct the log or create a new session instead.

## Required round log

```text
round:
candidate:
score:
breakdown: {composition, subject, light_environment, style_material}
largest_mismatches:
prompt_delta:
parameter_delta:
control_delta:
best_so_far:
```

For an on-disk version of this log and deterministic stop handling, read [iteration-session-schema.md](iteration-session-schema.md) and use `scripts/update_reconstruction_session.py`.

If the loop ends below target, return the best candidate and ask the user for one concrete priority (for example: pose, face, palette, or background) before extending the run.
