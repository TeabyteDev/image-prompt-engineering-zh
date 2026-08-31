# Target-model capability profile

When a model or UI is not already covered by a precise adapter, identify capabilities before compiling a prompt. Record unknown values as `unknown`; do not assume SD syntax applies.

```text
provider_or_ui:
exact_model_or_checkpoint:
mode: t2i | img2img | edit | inpaint
prompt_dialect: natural_language | tags | weighted_tags | mixed
negative_prompt: yes | no | unknown
weights: yes | no | unknown
image_reference: yes | no | unknown
structural_control: none | pose | depth | edge | line | other | unknown
identity_reference: yes | no | unknown
masking: yes | no | unknown
seed: yes | no | unknown
aspect_ratio_or_dimensions:
workflow_or_api_mapping:
```

## Use the profile

- If `prompt_dialect` is unknown, begin with concise natural language rather than parenthesized weights.
- If `image_reference` or `structural_control` is available, use `i2i-control-strategy.md` before lengthening the prompt.
- If negative prompts or weights are unsupported, omit them rather than emulating them with incompatible syntax.
- If seed support exists, lock it after the first candidate selected for diagnosis.
- Refresh the profile when the provider changes model/version or when a UI exposes different controls.

For repeatable execution, encode a confirmed profile as [model-adapter-schema.md](model-adapter-schema.md) and pass it to `scripts/compile_prompt.py --adapter`.
