#!/usr/bin/env python3
"""Recommend a tightly scoped next change from a reviewed reconstruction round."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


LIMITS = {
    "composition": 30,
    "subject": 30,
    "light_environment": 20,
    "style_material": 20,
}
PRIORITY = ["composition", "subject", "light_environment", "style_material"]
RECOMMENDATIONS = {
    "composition": {
        "prompt_layer": "core",
        "change_scope": ["anchor_layout", "crop_or_aspect_ratio", "structural_or_reference_control"],
        "hold_steady": ["style_optional", "artist_anchors", "material_detail"],
        "next_action": "Correct framing, camera angle, placement, or structural control before changing style.",
    },
    "subject": {
        "prompt_layer": "core",
        "change_scope": ["anchor_subject", "subject_count", "pose", "key_prop", "identity_or_reference_control"],
        "hold_steady": ["style_optional", "unrelated_scene_light"],
        "next_action": "Correct count, pose, silhouette, visible attributes, or key prop before changing style.",
    },
    "light_environment": {
        "prompt_layer": "core",
        "change_scope": ["scene_light", "depth_layers", "lighting_direction", "palette"],
        "hold_steady": ["anchor_layout", "anchor_subject"],
        "next_action": "Correct environment, depth, light direction, or dominant palette while retaining layout and subject.",
    },
    "style_material": {
        "prompt_layer": "full",
        "change_scope": ["medium", "style_optional", "material_rendering"],
        "hold_steady": ["anchor_layout", "anchor_subject", "scene_light", "structural_control"],
        "next_action": "Retain the validated core and adjust only rendering, material, or compatible style anchors.",
    },
}


def read_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return value


def diagnose(round_data: dict[str, Any], mode: str = "img2img") -> dict[str, Any]:
    breakdown = round_data.get("breakdown")
    if not isinstance(breakdown, dict) or set(breakdown) != set(LIMITS):
        raise ValueError(f"Round breakdown must have exactly: {', '.join(LIMITS)}.")
    normalized = {
        key: float(breakdown[key]) / LIMITS[key]
        for key in PRIORITY
        if isinstance(breakdown[key], (int, float)) and 0 <= float(breakdown[key]) <= LIMITS[key]
    }
    if len(normalized) != len(LIMITS):
        raise ValueError("Round scores must be numeric and within their rubric limits.")
    weakest = min(PRIORITY, key=lambda key: (normalized[key], PRIORITY.index(key)))
    result = dict(RECOMMENDATIONS[weakest])
    result.update(
        {
            "focus": weakest,
            "mode": mode,
            "breakdown": breakdown,
            "normalized_scores": normalized,
            "largest_mismatches": round_data.get("largest_mismatches", []),
        }
    )
    if mode == "t2i" and "structural_or_reference_control" in result["change_scope"]:
        result["change_scope"] = [item for item in result["change_scope"] if item != "structural_or_reference_control"]
        result["change_scope"].append("layout_anchor_prompt_and_seed_policy")
        result["next_action"] += " Target is t2i, so use layout anchors and available seed policy rather than assuming reference control."
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--session", type=Path)
    group.add_argument("--round-file", type=Path)
    parser.add_argument("--mode", choices=["t2i", "img2img", "edit", "inpaint"])
    args = parser.parse_args()
    if args.session:
        session = read_object(args.session)
        rounds = session.get("rounds")
        if not isinstance(rounds, list) or not rounds:
            parser.error("Session has no reviewed rounds.")
        round_data = rounds[-1]
        mode = args.mode
        if not mode:
            package_path = session.get("prompt_package")
            if isinstance(package_path, str) and Path(package_path).exists():
                package_doc = read_object(Path(package_path))
                mode = package_doc.get("package", {}).get("mode")
            mode = mode or "img2img"
    else:
        round_data = read_object(args.round_file)
        mode = args.mode or "img2img"
    print(json.dumps(diagnose(round_data, mode), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
