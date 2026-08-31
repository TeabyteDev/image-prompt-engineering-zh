# Iteration session schema

Use a session file when generation is approved. It preserves the best candidate and makes the stop decision deterministic; it does **not** replace multimodal visual judgment.

```json
{
  "reference": "reference.png",
  "target": "sdxl-comfyui",
  "target_score": 60,
  "max_rounds": 5,
  "min_best_improvement": 5,
  "rounds": []
}
```

Each new round file needs only the candidate locator, the four rubric component scores, and the evidence/deltas that explain the change:

```json
{
  "candidate": "outputs/round-2.png",
  "breakdown": {
    "composition": 18,
    "subject": 20,
    "light_environment": 14,
    "style_material": 12
  },
  "largest_mismatches": ["camera is too high", "umbrella is opaque"],
  "prompt_delta": ["added low camera angle"],
  "parameter_delta": {"seed": 12345},
  "control_delta": {"denoise": 0.38}
}
```

Run `scripts/update_reconstruction_session.py init` once, then `add` after each reviewed candidate. The tool calculates the total, tracks the best candidate, and reports `continue`, `target_reached`, `stalled`, or `max_rounds_reached`.

Every new round must include at least one observed mismatch and one prompt delta. `add` rejects a reused candidate path and refuses to extend a session whose deterministic invariants are already broken. Use `scripts/update_reconstruction_session.py audit --session run.json` at handoff or before resuming a loop; it verifies sequential rounds, score totals, best-candidate selection, stop decision, and duplicate candidates without editing the session.
