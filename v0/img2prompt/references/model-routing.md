# Model routing

Choose the guide by the generator actually selected. Syntax, weighting, negative prompts, image-reference handling, seeds, and parameter names are not portable.

| Target family | Guide | Key principle |
| --- | --- | --- |
| Image2, Banana2, Grok, NovelAI, other hosted image models | `models/online.md` | Use concise natural language unless that product explicitly supports tag syntax. |
| SDXL checkpoint, SD Forge, AUTOMATIC1111-compatible UIs | `models/local.md` | Use tag blocks, model-native negative prompt, and reproducible sampler settings. |
| ComfyUI | `comfyui-adapter.md` plus `models/local.md` | Treat workflow nodes and prompt-node mappings as configuration, not assumptions. |
| Unknown local model | `models/local.md` | Ask for checkpoint family and UI before recommending settings. |

When a provider/model name is ambiguous, ask for its exact displayed model name or API/UI. Do not invent current product capabilities.
