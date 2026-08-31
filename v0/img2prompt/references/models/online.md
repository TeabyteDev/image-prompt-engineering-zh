# Hosted image-model adapters

Hosted models vary rapidly. Use the provider's current UI/API documentation for exact controls; do not assume a model accepts Danbooru tags, weights, negative prompts, seeds, or artist strings.

## General hosted prompt strategy

1. Lead with the image-defining composition and subject.
2. Use short natural-language clauses with unambiguous visual details.
3. Include only one optional visual-style clause after composition, scene, and lighting.
4. Use image-reference strength, aspect ratio, seed, or edit controls only when the chosen provider exposes them.
5. If an online service rejects a term, remove or replace that term rather than disguising it.

## Named target families

| User label | Adapter behavior |
| --- | --- |
| Image2 / GPT Image 2 | Use concise natural-language clauses. Start from `assets/model-adapter-gpt-image-2.example.json`; do not invent seed, weight, negative-prompt, or local-diffusion parameters. |
| Banana2 / Nano Banana 2 | Use concise natural-language clauses. Start from `assets/model-adapter-nano-banana-2.example.json`; retain only its confirmed aspect/image-size controls. |
| Grok image generation / Grok Imagine | Confirm the exact Grok image surface and its current controls. Start from `assets/model-adapter-grok-imagine.example.json`; avoid SD-style weights. |
| NovelAI V4 image generation | Use `assets/model-adapter-novelai-v4.example.json` and the `novelai-tags` compiler profile. It emits V4 numeric tag emphasis such as `1.15::umbrella::`, not SD parentheses. |
| Other online provider | Identify whether it is natural-language, tag-oriented, or edit/reference-driven before emitting a prompt. |

Do not promise deterministic reconstruction on a hosted generator. Record the model/version, aspect ratio, reference-image setting, and any visible seed field for iteration.

## Adapter freshness

These examples are conservative starting points based on provider documentation available when this Skill was updated. Before a live submission, confirm the exact displayed model/API version and use a model-specific adapter file when controls differ. A capability absent from an adapter must remain absent from the compiled package rather than being guessed from another provider.
