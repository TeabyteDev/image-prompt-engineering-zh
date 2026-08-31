#!/usr/bin/env python3
"""Search a narrow Img2Prompt catalog without loading it into model context.

Examples:
  python scripts/search_catalog.py tags "backlighting"
  python scripts/search_catalog.py artists "wlop" --exact
  python scripts/search_catalog.py styles "cyberpunk"

Set IMG2PROMPT_DATA_ROOT to the v0 directory when this skill is installed
outside the workspace.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Iterable


SKILL_ROOT = Path(__file__).resolve().parents[1]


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
        if (candidate / "catalogs").is_dir():
            return candidate
    raise FileNotFoundError(
        "Could not find catalog data. Run inside the workspace v0 directory or set IMG2PROMPT_DATA_ROOT to its absolute path."
    )


def read_jsonl(path: Path) -> Iterable[dict[str, Any]]:
    if not path.exists():
        return []
    def rows() -> Iterable[dict[str, Any]]:
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                try:
                    value = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(value, dict):
                    yield value
    return rows()


def artist_prefix(name: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]", "", name.casefold())
    if not cleaned:
        return "other"
    if cleaned[0].isdigit():
        return f"digit-{cleaned[0]}"
    return cleaned[:2] if len(cleaned) > 1 else f"{cleaned[0]}_"


def matches(value: str, query: str, exact: bool) -> bool:
    return value.casefold() == query.casefold() if exact else query.casefold() in value.casefold()


def search_tags(root: Path, query: str, exact: bool, limit: int) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    catalogs = [
        root / "catalogs" / "tags" / "tag-supermarket.jsonl",
        root / "catalogs" / "tags" / "gelbooru" / "tags.jsonl",
        root / "catalogs" / "tags" / "dressing-doll" / "terms.jsonl",
    ]
    for catalog in catalogs:
        for record in read_jsonl(catalog):
            tag = str(record.get("tag") or record.get("name") or "")
            aliases = record.get("aliases") or []
            if matches(tag, query, exact) or any(matches(str(alias), query, exact) for alias in aliases):
                result = dict(record)
                result["catalog"] = catalog.relative_to(root).as_posix()
                results.append(result)
                if len(results) >= limit:
                    return results
    return results


def search_artists(root: Path, query: str, exact: bool, limit: int, all_shards: bool) -> list[dict[str, Any]]:
    index_path = root / "catalogs" / "indexes" / "artists-index.json"
    index = json.loads(index_path.read_text(encoding="utf-8"))
    shards = index.get("shards", {})
    prefixes = list(shards) if all_shards else [artist_prefix(query), "other"]
    seen_paths: set[str] = set()
    results: list[dict[str, Any]] = []
    for prefix in prefixes:
        spec = shards.get(prefix)
        if not spec or spec["path"] in seen_paths:
            continue
        seen_paths.add(spec["path"])
        catalog = root / spec["path"]
        for record in read_jsonl(catalog):
            name = str(record.get("name") or "")
            aliases = record.get("other_names") or []
            if matches(name, query, exact) or any(matches(str(alias), query, exact) for alias in aliases):
                result = dict(record)
                result["catalog"] = spec["path"]
                results.append(result)
                if len(results) >= limit:
                    return results
    return results


def search_styles(root: Path, query: str, exact: bool, limit: int) -> list[dict[str, Any]]:
    catalog = root / "catalogs" / "style-recipes" / "google-sheet-rows.jsonl"
    results: list[dict[str, Any]] = []
    for record in read_jsonl(catalog):
        haystack = " ".join(
            [str(record.get("style_label", "")), str(record.get("recipe", "")), *map(str, record.get("artist_terms") or [])]
        )
        if matches(str(record.get("style_label", "")), query, exact) if exact else matches(haystack, query, False):
            result = dict(record)
            result["catalog"] = catalog.relative_to(root).as_posix()
            results.append(result)
            if len(results) >= limit:
                return results
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["tags", "artists", "styles"])
    parser.add_argument("query")
    parser.add_argument("--exact", action="store_true")
    parser.add_argument("--limit", type=int, default=12)
    parser.add_argument("--all-shards", action="store_true", help="Search all artist shards; use for an alias that was not found normally.")
    parser.add_argument("--data-root", help="Absolute path to the v0 data root.")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    try:
        root = resolve_data_root(args.data_root)
    except FileNotFoundError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    if args.kind == "tags":
        records = search_tags(root, args.query, args.exact, args.limit)
    elif args.kind == "artists":
        records = search_artists(root, args.query, args.exact, args.limit, args.all_shards)
    else:
        records = search_styles(root, args.query, args.exact, args.limit)
    print(json.dumps({"data_root": str(root), "kind": args.kind, "query": args.query, "records": records}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
