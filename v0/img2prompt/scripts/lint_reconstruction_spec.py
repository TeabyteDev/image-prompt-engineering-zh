#!/usr/bin/env python3
"""Statically lint an Img2Prompt reconstruction specification before generation."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


TEXT_FIELDS = ["anchor_layout", "anchor_subject", "scene_light", "medium", "style_optional", "tag_terms", "negative", "negative_tag_terms"]
TAG_BLOCK_FIELDS = ["layout", "subject", "scene_light", "medium", "style_optional"]
POLAR_PAIRS = [("day", "night"), ("indoors", "outdoors"), ("monochrome", "colorful")]


def normalize(value: str) -> str:
    return " ".join(value.casefold().replace("_", " ").replace("-", " ").split())


def strings(value: Any) -> list[str]:
    return [item.strip() for item in value if isinstance(item, str) and item.strip()] if isinstance(value, list) else []


def issue(code: str, message: str, severity: str = "warning") -> dict[str, str]:
    return {"severity": severity, "code": code, "message": message}


def lint(spec: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    groups = {field: strings(spec.get(field, [])) for field in TEXT_FIELDS}
    all_terms = [(field, term) for field, terms in groups.items() for term in terms]
    seen: dict[tuple[str, str], str] = {}
    for field, term in all_terms:
        key = normalize(term)
        field_key = (field, key)
        if field_key in seen:
            prior_term = seen[field_key]
            issues.append(issue("duplicate_term", f"'{term}' duplicates '{prior_term}' within {field}."))
        else:
            seen[field_key] = term

    visible_text = " ".join(normalize(term) for field, term in all_terms if field not in {"negative", "negative_tag_terms"})
    for left, right in POLAR_PAIRS:
        if re.search(rf"\b{re.escape(left)}\b", visible_text) and re.search(rf"\b{re.escape(right)}\b", visible_text):
            issues.append(issue("conflicting_anchor", f"Visible terms contain both '{left}' and '{right}'."))

    counts: dict[str, set[str]] = {}
    for term in groups["tag_terms"]:
        match = re.fullmatch(r"(\d+)(girl|girls|boy|boys|woman|women|man|men)", normalize(term))
        if match:
            counts.setdefault(match.group(2).rstrip("s"), set()).add(match.group(1))
    for subject_type, values in counts.items():
        if len(values) > 1:
            issues.append(issue("conflicting_subject_count", f"tag_terms contain conflicting {subject_type} counts: {', '.join(sorted(values))}."))

    mode = str(spec.get("mode", "t2i"))
    controls = spec.get("controls", {})
    if not isinstance(controls, dict):
        issues.append(issue("invalid_controls", "controls must be an object.", "error"))
        controls = {}
    i2i_controls = [key for key in ["reference_strength", "denoise", "structural_control", "mask", "mask_path"] if controls.get(key) is not None]
    if mode == "t2i" and i2i_controls:
        issues.append(issue("t2i_with_i2i_controls", f"t2i spec contains image-control fields: {', '.join(i2i_controls)}."))
    if mode == "inpaint" and not any(controls.get(key) for key in ["mask", "mask_path"]):
        issues.append(issue("inpaint_without_mask", "inpaint mode has no mask or mask_path."))

    raw_blocks = spec.get("tag_blocks", {})
    if raw_blocks is not None and not isinstance(raw_blocks, dict):
        issues.append(issue("invalid_tag_blocks", "tag_blocks must be an object.", "error"))
    elif isinstance(raw_blocks, dict):
        unknown = set(raw_blocks) - set(TAG_BLOCK_FIELDS)
        if unknown:
            issues.append(issue("unknown_tag_block", f"Unknown tag_blocks keys: {', '.join(sorted(unknown))}.", "error"))
        flattened = [term for key in TAG_BLOCK_FIELDS for term in strings(raw_blocks.get(key, []))]
        declared = {normalize(term) for term in groups["tag_terms"]}
        blocked = {normalize(term) for term in flattened}
        if blocked and declared and blocked != declared:
            missing = sorted(declared - blocked)
            extra = sorted(blocked - declared)
            parts = []
            if missing:
                parts.append("not in tag_blocks: " + ", ".join(missing))
            if extra:
                parts.append("not in tag_terms: " + ", ".join(extra))
            issues.append(issue("tag_blocks_mismatch", "; ".join(parts)))
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--fail-on-warning", action="store_true")
    args = parser.parse_args()
    value = json.loads(args.spec.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        parser.error("spec must be a JSON object")
    issues = lint(value)
    print(json.dumps({"spec": str(args.spec), "issues": issues}, ensure_ascii=False, indent=2))
    has_error = any(item["severity"] == "error" for item in issues)
    return 1 if has_error or (args.fail_on_warning and issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
