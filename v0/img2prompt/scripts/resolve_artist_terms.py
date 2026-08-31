#!/usr/bin/env python3
"""Resolve explicit artist-name requests to verified prompt terms and recipe evidence.

This tool does not identify an artist from an image. Use it only for an artist
term supplied or explicitly selected by the user/agent after visual analysis.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from search_catalog import read_jsonl, resolve_data_root, search_artists


def exact_artist_records(root: Path, query: str) -> list[dict[str, Any]]:
    """Resolve a canonical name first, then conservatively search aliases if needed."""
    records = search_artists(root, query, exact=True, limit=12, all_shards=False)
    return records or search_artists(root, query, exact=True, limit=12, all_shards=True)


def recipe_examples(root: Path, canonical_names: set[str], limit: int) -> list[dict[str, Any]]:
    if not canonical_names:
        return []
    catalog = root / "catalogs" / "style-recipes" / "google-sheet-rows.jsonl"
    examples: list[dict[str, Any]] = []
    for record in read_jsonl(catalog):
        terms = {str(term).casefold() for term in record.get("artist_terms") or []}
        overlap = sorted(canonical_names & terms)
        if not overlap:
            continue
        examples.append(
            {
                "source_file": record.get("source_file"),
                "row": record.get("row"),
                "style_label": record.get("style_label"),
                "recipe": record.get("recipe"),
                "matched_artists": overlap,
                "warnings": record.get("warnings") or [],
            }
        )
        if len(examples) >= limit:
            break
    return examples


def resolve(root: Path, queries: list[str], recipe_limit: int) -> dict[str, Any]:
    resolved: list[dict[str, Any]] = []
    unresolved: list[str] = []
    canonical_names: set[str] = set()
    for query in queries:
        records = exact_artist_records(root, query)
        if not records:
            unresolved.append(query)
            continue
        canonical = sorted({str(record["name"]) for record in records if record.get("name")}, key=str.casefold)
        canonical_names.update(name.casefold() for name in canonical)
        resolved.append(
            {
                "query": query,
                "canonical_names": canonical,
                "records": records,
                "danbooru_prompt_terms": [f"artist:{name}" for name in canonical],
            }
        )
    return {
        "resolved": resolved,
        "unresolved": unresolved,
        "recipe_examples": recipe_examples(root, canonical_names, recipe_limit),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artist", action="append", required=True, help="Exact canonical artist name or known alias; may be repeated.")
    parser.add_argument("--recipe-limit", type=int, default=5)
    parser.add_argument("--data-root")
    args = parser.parse_args()
    if args.recipe_limit < 0:
        parser.error("--recipe-limit must be zero or greater.")
    root = resolve_data_root(args.data_root)
    result = resolve(root, [value.strip() for value in args.artist if value.strip()], args.recipe_limit)
    print(
        json.dumps(
            {
                "data_root": str(root),
                "requested_artists": args.artist,
                **result,
                "usage_note": "Use returned artist terms only with a selected model/UI confirmed to accept them. Recipe examples are style hypotheses, not provenance claims.",
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
