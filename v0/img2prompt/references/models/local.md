# Local diffusion adapters

## SDXL and SD Forge / A1111-compatible UIs

Use a structured tag-oriented positive prompt and a focused negative prompt. Recommend sampler, steps, CFG, seed, denoise, resolution, checkpoint, VAE, and LoRA only after the user identifies the actual local model assets and workflow.

Suggested initial reconstruction policy:

- retain the reference aspect ratio;
- use a fixed seed during diagnosis;
- make composition changes through prompt / ControlNet / image-reference controls, not indiscriminate weights;
- change one high-impact setting per round;
- document checkpoint and LoRA versions in the round log.

## SDXL caveat

SDXL responds differently across checkpoints. Avoid legacy prompt boilerplate and huge negative lists by default. If the image requires exact pose, layout, or identity, recommend an appropriate approved control/reference mechanism rather than claiming text alone will lock it.

## SD Forge

SD Forge is an interface/runtime family, not a single prompt dialect. Its compatibility depends on selected backend, checkpoint, and extensions. Inspect the actual UI/workflow before prescribing API field names or extension syntax.
