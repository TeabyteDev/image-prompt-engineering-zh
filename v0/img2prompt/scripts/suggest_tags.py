#!/usr/bin/env python3
"""Suggest verified tag-catalog candidates for observed visual concepts.

Candidates are evidence aids, not automatic prompt terms. Confirm the concept is
visible and that the target model understands the tag before using it.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


SKILL_ROOT = Path(__file__).resolve().parents[1]


def tag_catalog_paths(root: Path) -> list[Path]:
    return [
        root / "catalogs" / "tags" / "tag-supermarket.jsonl",
        root / "catalogs" / "tags" / "gelbooru" / "tags.jsonl",
        root / "catalogs" / "tags" / "dressing-doll" / "terms.jsonl",
    ]


def load_tag_records(root: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    seen: set[str] = set()
    for catalog in tag_catalog_paths(root):
        if not catalog.exists():
            continue
        for line in catalog.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(record, dict) or not isinstance(record.get("tag"), str):
                continue
            key = normalize(record["tag"])
            if not key or key in seen:
                continue
            seen.add(key)
            copied = dict(record)
            copied["catalog"] = catalog.relative_to(root).as_posix()
            records.append(copied)
    return records


def resolve_data_root(override: str | None) -> Path:
    candidates: list[Path] = []
    if override:
        candidates.append(Path(override).expanduser())
    if os.getenv("IMG2PROMPT_DATA_ROOT"):
        candidates.append(Path(os.environ["IMG2PROMPT_DATA_ROOT"]).expanduser())
    candidates.append(SKILL_ROOT.parent)
    candidates.extend(parent / "v0" for parent in [Path.cwd(), *Path.cwd().parents])
    for candidate in candidates:
        candidate = candidate.resolve()
        if (candidate / "catalogs" / "tags" / "tag-supermarket.jsonl").exists():
            return candidate
    raise FileNotFoundError("Could not find tag catalog. Set IMG2PROMPT_DATA_ROOT to the v0 directory.")


def normalize(value: str) -> str:
    value = value.casefold().replace("_", " ").replace("-", " ")
    return re.sub(r"\s+", " ", value).strip()


def candidate_score(concept: str, record: dict[str, Any]) -> tuple[int, str]:
    query = normalize(concept)
    canonical = str(record.get("tag", ""))
    label = str(record.get("label") or "")
    aliases = [str(alias) for alias in record.get("aliases") or []]
    terms = [(canonical, "canonical"), (label, "label"), *[(alias, "alias") for alias in aliases]]
    best = (0, "")
    for term, source in terms:
        normalized = normalize(term)
        if not normalized:
            continue
        if normalized == query:
            score = 100 if source == "canonical" else 98 if source == "label" else 96
        elif query in normalized:
            score = 82
        elif normalized in query and len(normalized) >= 4:
            score = 72
        else:
            score = round(difflib.SequenceMatcher(a=query, b=normalized).ratio() * 70)
        if score > best[0]:
            best = (score, source)
    return best


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--concept", action="append", required=True, help="Observed visual concept; repeat for multiple concepts.")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--min-score", type=int, default=70)
    parser.add_argument("--exact-only", action="store_true")
    parser.add_argument("--data-root")
    args = parser.parse_args()
    if args.limit < 1 or not 0 <= args.min_score <= 100:
        parser.error("--limit must be positive and --min-score must be 0–100.")
    try:
        root = resolve_data_root(args.data_root)
    except FileNotFoundError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    records = load_tag_records(root)
    output: list[dict[str, Any]] = []
    for concept in args.concept:
        matches: list[dict[str, Any]] = []
        for record in records:
            score, matched_on = candidate_score(concept, record)
            if args.exact_only and score < 96:
                continue
            if score < args.min_score:
                continue
            matches.append(
                {
                    "tag": record["tag"],
                    "label": record.get("label"),
                    "aliases": record.get("aliases", []),
                    "post_count": record.get("post_count"),
                    "score": score,
                    "matched_on": matched_on,
                }
            )
        matches.sort(key=lambda item: (-item["score"], -(item["post_count"] or 0), item["tag"]))
        output.append({"concept": concept, "candidates": matches[: args.limit]})
    print(json.dumps({"data_root": str(root), "suggestions": output}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
