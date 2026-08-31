#!/usr/bin/env python3
"""Inspect an API-format ComfyUI workflow and create an explicit safe mapping.

The script is read-only unless --mapping-output is supplied. It reports editable
inputs; it does not infer which text encoder is positive or negative, alter a
workflow, upload an image, or submit a job.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


SAMPLER_KEYS = ("seed", "steps", "cfg", "sampler_name", "scheduler", "denoise")


def load_workflow(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected an API-workflow object: {path}")
    return value


def mapping_target(node_id: str, class_type: str, input_name: str, current_value: Any) -> dict[str, Any]:
    return {
        "node_id": node_id,
        "class_type": class_type,
        "input": input_name,
        "current_value": current_value,
    }


def inspect(workflow: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """Return categorised editable inputs without assigning semantic roles."""
    report: dict[str, list[dict[str, Any]]] = {
        "text_inputs": [],
        "image_loaders": [],
        "mask_loaders": [],
        "sampler_controls": [],
        "dimensions": [],
        "outputs": [],
    }
    for raw_id, node in workflow.items():
        node_id = str(raw_id)
        if not isinstance(node, dict):
            continue
        class_type = node.get("class_type")
        inputs = node.get("inputs")
        if not isinstance(class_type, str) or not isinstance(inputs, dict):
            continue
        lowered = class_type.lower()
        for input_name, current_value in inputs.items():
            if not isinstance(input_name, str):
                continue
            target = mapping_target(node_id, class_type, input_name, current_value)
            if input_name in {"text", "prompt"} and ("textencode" in lowered or "cliptext" in lowered):
                report["text_inputs"].append(target)
            if input_name == "image" and "loadimage" in lowered:
                if "mask" in lowered:
                    report["mask_loaders"].append(target)
                else:
                    report["image_loaders"].append(target)
            if input_name in SAMPLER_KEYS and ("sampler" in lowered or input_name == "denoise"):
                report["sampler_controls"].append(target)
            if class_type == "EmptyLatentImage" and input_name in {"width", "height", "batch_size"}:
                report["dimensions"].append(target)
            if class_type in {"SaveImage", "SaveImageWebsocket"} and input_name == "filename_prefix":
                report["outputs"].append(target)
    return report


def parse_map_argument(value: str) -> tuple[str, str, str]:
    key, separator, target = value.partition("=")
    node_id, colon, input_name = target.partition(":")
    key, node_id, input_name = key.strip(), node_id.strip(), input_name.strip()
    if not separator or not colon or not key or not node_id or not input_name:
        raise ValueError("Each --map value must use KEY=NODE_ID:INPUT, for example seed=3:seed.")
    return key, node_id, input_name


def build_mapping(workflow: dict[str, Any], selections: list[str]) -> dict[str, dict[str, str]]:
    mapping: dict[str, dict[str, str]] = {}
    for raw_selection in selections:
        key, node_id, input_name = parse_map_argument(raw_selection)
        node = workflow.get(node_id)
        if not isinstance(node, dict) or not isinstance(node.get("inputs"), dict):
            raise ValueError(f"Mapped node '{node_id}' for '{key}' is not an API workflow node with inputs.")
        if input_name not in node["inputs"]:
            raise ValueError(f"Node '{node_id}' has no existing '{input_name}' input for '{key}'.")
        if key in mapping:
            raise ValueError(f"Mapping key '{key}' was supplied more than once.")
        mapping[key] = {"node_id": node_id, "input": input_name}
    return mapping


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workflow_api", type=Path, help="Verified API-format ComfyUI workflow JSON.")
    parser.add_argument("--mapping-output", type=Path, help="Write a mapping file only from explicit --map selections.")
    parser.add_argument(
        "--map",
        action="append",
        default=[],
        metavar="KEY=NODE_ID:INPUT",
        help="Declare one mapping after reviewing the inspector report; may be repeated.",
    )
    args = parser.parse_args()

    workflow = load_workflow(args.workflow_api)
    report: dict[str, Any] = {
        "workflow": str(args.workflow_api),
        "nodes": len(workflow),
        "candidates": inspect(workflow),
    }
    if args.mapping_output:
        mapping = build_mapping(workflow, args.map)
        args.mapping_output.parent.mkdir(parents=True, exist_ok=True)
        args.mapping_output.write_text(json.dumps(mapping, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        report["mapping_output"] = str(args.mapping_output)
        report["mapping"] = mapping
    elif args.map:
        raise ValueError("--map requires --mapping-output so the reviewed mapping is persisted.")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
