# Task routing

## First question

Identify which output the user actually needs:

| Request | Read next | Deliver |
| --- | --- | --- |
| Prompt only | `image-analysis.md`, `reconstruction-spec.md`, one model guide | Prompt package |
| Tags or tag explanation | `catalogs/tags.md` | Small verified tag set and notes |
| Style / artist matching | `catalogs/artists.md`, optionally `catalogs/style-recipes.md` | Optional style anchors plus non-artist visual descriptors |
| Local generation | `models/local.md`; add `comfyui-adapter.md` only for ComfyUI | Model-native prompt and controls |
| Online generation | `models/online.md` | Provider-native prompt language and settings |
| Iterative reconstruction | `auto-reconstruction-loop.md` after approval | Per-round log and best result |

## Questions to resolve before generating

Ask only what materially changes the result:

1. Which generator/model and interface will run the image?
2. Is prompt-only sufficient, or may the skill submit jobs / use a local workflow?
3. Should exact composition, subject identity, or style be prioritized when trade-offs occur?
4. Are mature/NSFW terms allowed by both the user and the destination service?

If no target model is supplied, provide a neutral reconstruction spec and ask the user to choose a target. Do not make a speculative multi-platform dump.

## Load budget

- Load this file and the analysis/spec guide for every image task.
- Load one target-model guide.
- Search catalog indexes before opening a shard.
- Do not open raw source repositories except for provenance, a missing record, or a catalog rebuild.
