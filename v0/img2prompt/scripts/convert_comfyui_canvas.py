#!/usr/bin/env python3
"""Convert a supported ComfyUI canvas workflow JSON into API prompt JSON.

Supports the standard nodes used by the bundled reconstruction workflow. Review
the generated API JSON and mapping with run_comfyui_workflow.py --dry-run before
submitting a job.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


WIDGET_INPUTS = {
    "CheckpointLoaderSimple": ["ckpt_name"],
    "LoraLoader": ["lora_name", "strength_model", "strength_clip"],
    "CLIPTextEncode": ["text"],
    "EmptyLatentImage": ["width", "height", "batch_size"],
    "KSampler": ["seed", "control_after_generate", "steps", "cfg", "sampler_name", "scheduler", "denoise"],
    "VAEDecode": [],
    "SaveImage": ["filename_prefix"],
}


def read_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return value


def convert(canvas: dict[str, Any]) -> dict[str, Any]:
    nodes = canvas.get("nodes")
    links = canvas.get("links")
    if not isinstance(nodes, list) or not isinstance(links, list):
        raise ValueError("Canvas JSON needs nodes and links arrays.")
    link_map: dict[int, list[Any]] = {}
    for link in links:
        if not isinstance(link, list) or len(link) < 5:
            raise ValueError("Invalid canvas link.")
        link_map[int(link[0])] = link

    api: dict[str, Any] = {}
    unsupported: list[str] = []
    for node in nodes:
        if not isinstance(node, dict):
            raise ValueError("Invalid canvas node.")
        node_id = str(node.get("id"))
        node_type = node.get("type")
        if node_type not in WIDGET_INPUTS:
            unsupported.append(f"{node_id}:{node_type}")
            continue
        inputs: dict[str, Any] = {}
        for input_spec in node.get("inputs", []):
            if not isinstance(input_spec, dict) or input_spec.get("link") is None:
                continue
            link = link_map.get(int(input_spec["link"]))
            if not link:
                raise ValueError(f"Node {node_id} references a missing link {input_spec['link']}.")
            inputs[str(input_spec["name"])] = [str(link[1]), link[2]]
        values = node.get("widgets_values") or []
        if not isinstance(values, list):
            raise ValueError(f"Node {node_id} has non-list widgets_values.")
        for key, value in zip(WIDGET_INPUTS[node_type], values, strict=False):
            inputs[key] = value
        api[node_id] = {"class_type": node_type, "inputs": inputs}
    if unsupported:
        raise ValueError("Unsupported canvas node types: " + ", ".join(unsupported))
    return api


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("canvas", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    api = convert(read_object(args.canvas))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(api, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"canvas": str(args.canvas), "output": str(args.output), "nodes": len(api)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
