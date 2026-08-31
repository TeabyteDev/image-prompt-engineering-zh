# ComfyUI adapter

## Preconditions

Before executing:

1. Confirm the local ComfyUI server URL and that the user authorizes a job submission.
2. Obtain an API-format workflow or a verified canvas-to-API conversion.
3. Identify the positive prompt node, negative prompt node (if any), sampler, seed, dimensions, image output node, and—when doing i2i—the `LoadImage`/mask loader plus sampler denoise input.
4. Query server capabilities when available. Do not hard-code checkpoint names, LoRAs, node IDs, or output paths from a previous workflow.

For a canvas workflow containing only supported standard nodes, use scripts/convert_comfyui_canvas.py to create API JSON, then inspect it with scripts/run_comfyui_workflow.py --dry-run. Do not assume arbitrary canvas workflows can be converted safely.

For an API workflow, start with `scripts/inspect_comfyui_workflow.py workflow-api.json`. It reports all candidate text encoders, image loaders, sampler controls, dimensions, and output prefixes without selecting their roles. After reviewing that report, write a mapping only with explicit selections:

```powershell
python scripts/inspect_comfyui_workflow.py workflow-api.json `
  --mapping-output workflow-mapping.json `
  --map positive_prompt=9:text --map negative_prompt=6:text `
  --map seed=3:seed --map denoise=3:denoise
```

The inspector rejects missing nodes/inputs and never submits a workflow. It deliberately does not infer whether a text encoder is positive or negative.

## Execution contract

The adapter may:

- submit an API workflow to `/prompt`;
- poll `/history/{prompt_id}`;
- locate the generated image in the returned output metadata;
- return a candidate path and round manifest.

The adapter must not:

- start or stop ComfyUI;
- mutate the user's saved canvas workflow;
- assume a canvas JSON is API-ready;
- silently replace unavailable models or custom nodes.

## Iteration mapping

Store a small mapping file per workflow, outside the universal skill, such as:

```json
{
  "positive_prompt": {"node_id": "6", "input": "text"},
  "negative_prompt": {"node_id": "7", "input": "text"},
  "seed": {"node_id": "3", "input": "seed"},
  "width": {"node_id": "5", "input": "width"},
  "height": {"node_id": "5", "input": "height"}
}
```

Use `scripts/run_comfyui_workflow.py --dry-run` before the first live submission. Only then can `auto-reconstruction-loop.md` apply prompt and parameter deltas reproducibly.

### i2i mapping and uploads

For i2i, extend the mapping with only inputs that have been inspected in that exact API workflow:

```json
{
  "reference_image": {"node_id": "12", "input": "image"},
  "mask_image": {"node_id": "14", "input": "image"},
  "denoise": {"node_id": "3", "input": "denoise"},
  "steps": {"node_id": "3", "input": "steps"},
  "cfg": {"node_id": "3", "input": "cfg"},
  "sampler": {"node_id": "3", "input": "sampler_name"},
  "scheduler": {"node_id": "3", "input": "scheduler"}
}
```

`run_comfyui_workflow.py` uploads an explicitly passed `--reference-image` or `--mask-image` to the selected local ComfyUI server and inserts the returned input filename through the corresponding mapping key. It never guesses a loader node or uploads a reference image unless the caller explicitly supplies the argument. Use `--denoise`, `--steps`, `--cfg`, `--sampler`, `--scheduler`, or repeated `--set KEY=VALUE` only for keys declared in that mapping. Run `--dry-run` first: dry-run validates paths and mappings but does not upload or submit.

### Deliberate seed exploration

For a t2i first round where layout is uncertain, a user-approved small batch can explore explicitly declared seeds while holding every other mapped input constant:

```powershell
python scripts/run_comfyui_workflow.py ... --seeds 101,202,303 --dry-run
```

`--seeds` is mutually exclusive with `--seed`, accepts at most eight unique integers, submits jobs sequentially after dry-run approval, and writes a batch manifest containing each seed's individual manifest. Compare the batch, select one candidate/seed, then lock that seed for diagnosis. Do not use a seed batch to conceal simultaneous prompt, LoRA, sampler, or control changes.
