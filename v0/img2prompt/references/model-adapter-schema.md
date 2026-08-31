# Model adapter schema

Use an adapter file when a target model/UI has known capabilities that differ from the default family mapping. This lets the Skill adapt to provider changes without claiming that every model accepts the same syntax.

```json
{
  "name": "my-hosted-image-model",
  "profile": "natural",
  "supports_negative_prompt": false,
  "supports_weights": false,
  "supports_reference_image": true,
  "supports_seed": false,
  "supports_mask": false,
  "supported_modes": ["t2i", "img2img"],
  "supported_controls": ["aspect_ratio", "reference_strength"],
  "notes": "Confirm these values against the selected UI/model version."
}
```

`profile` must be `natural`, `tags`, or `weighted-tags`.

- If `supports_negative_prompt` is false, the compiler returns negative concepts as `excluded_concepts`, not fake syntax.
- If `supports_weights` is false, a weighted profile is rejected rather than silently emitting unsupported weights.
- Reference, seed, and mask flags inform the agent's control strategy; they are recorded in the compiled package instead of being invented.
- When an adapter says a control is unsupported, the compiler moves its supplied value to `unsupported_controls` and emits a warning instead of sending it as an assumed parameter.
- `supported_modes` is optional but, when supplied, restricts the package to the listed `t2i`, `img2img`, `edit`, and/or `inpaint` modes.
- `supported_controls` is optional but, when supplied, is a strict allow-list for known controls: `aspect_ratio`, `image_size`, `resolution`, `width`, `height`, `seed`, `reference_strength`, `denoise`, `structural_control`, `mask`, `mask_path`, `steps`, `cfg`, `sampler`, `scheduler`, `checkpoint`, `vae`, and `lora`. It prevents a broad capability such as “reference image supported” from falsely implying support for every local-diffusion setting.

Pass the file with `scripts/compile_prompt.py <spec.json> --adapter <adapter.json>`.
