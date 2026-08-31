#!/usr/bin/env python3
"""Propose high-confidence canonical tag candidates from reconstruction-spec fields."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from suggest_tags import candidate_score, load_tag_records, resolve_data_root


FIELD_TO_BLOCK = {
    "anchor_layout": "layout",
    "anchor_subject": "subject",
    "scene_light": "scene_light",
    "medium": "medium",
    "style_optional": "style_optional",
}

BLOCKS = tuple(FIELD_TO_BLOCK.values())


def strings(value: Any) -> list[str]:
    return [item.strip() for item in value if isinstance(item, str) and item.strip()] if isinstance(value, list) else []


def collect_queries(spec: dict[str, Any]) -> tuple[dict[str, list[str]], str]:
    """Prefer explicitly atomised lookup queries over prose reconstruction blocks."""
    raw = spec.get("tag_queries")
    if raw is None:
        return ({block: strings(spec.get(field, [])) for field, block in FIELD_TO_BLOCK.items()}, "semantic_blocks_fallback")
    if not isinstance(raw, dict):
        raise ValueError("'tag_queries' must be an object keyed by tag block.")
    unknown = set(raw) - set(BLOCKS)
    if unknown:
        raise ValueError(f"Unknown tag_queries blocks: {', '.join(sorted(unknown))}.")
    return ({block: strings(raw.get(block, [])) for block in BLOCKS}, "tag_queries")


def best_candidate(concept: str, records: list[dict[str, Any]]) -> dict[str, Any] | None:
    candidates: list[tuple[int, str, dict[str, Any]]] = []
    for record in records:
        score, matched_on = candidate_score(concept, record)
        if score:
            candidates.append((score, matched_on, record))
    if not candidates:
        return None
    score, matched_on, record = max(
        candidates,
        key=lambda item: (item[0], item[2].get("post_count") or 0, item[2]["tag"]),
    )
    return {
        "tag": record["tag"],
        "label": record.get("label"),
        "score": score,
        "matched_on": matched_on,
        "post_count": record.get("post_count"),
        "wiki_url": record.get("wiki_url"),
        "source_file": record.get("source_file"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--min-score", type=int, default=96, help="96 accepts exact alias/label/canonical matches only.")
    parser.add_argument("--data-root")
    args = parser.parse_args()
    if not 0 <= args.min_score <= 100:
        parser.error("--min-score must be 0–100.")
    spec = json.loads(args.spec.read_text(encoding="utf-8-sig"))
    if not isinstance(spec, dict):
        parser.error("spec must be a JSON object")
    root = resolve_data_root(args.data_root)
    records = load_tag_records(root)

    try:
        queries, query_source = collect_queries(spec)
    except ValueError as error:
        parser.error(str(error))
    proposals: dict[str, list[dict[str, Any]]] = {block: [] for block in BLOCKS}
    unresolved: list[dict[str, str]] = []
    for block in BLOCKS:
        for concept in queries[block]:
            candidate = best_candidate(concept, records)
            if candidate is None or candidate["score"] < args.min_score:
                unresolved.append({"block": block, "concept": concept})
                continue
            proposals[block].append({"concept": concept, **candidate})
    for block in proposals:
        proposals[block].sort(key=lambda item: (-item["score"], -(item["post_count"] or 0), item["tag"]))
    print(
        json.dumps(
            {
                "data_root": str(root),
                "spec": str(args.spec),
                "min_score": args.min_score,
                "query_source": query_source,
                "proposals": proposals,
                "unresolved": unresolved,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
