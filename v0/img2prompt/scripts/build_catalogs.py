#!/usr/bin/env python3
"""Build small runtime indexes from the isolated v0 upstream sources.

No third-party Python packages are required. Upstream source folders remain
unchanged; derived files are written only below v0/catalogs/.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Iterable

from _data_root import resolve_v0_root

V0_ROOT = resolve_v0_root("sources")
SOURCES = V0_ROOT / "sources"
CATALOGS = V0_ROOT / "catalogs"


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def git_revision(path: Path) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-c", f"safe.directory={path.resolve()}", "-C", str(path), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip() or None


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, records: Iterable[dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
            count += 1
    return count


def read_json_or(path: Path, fallback: Any) -> Any:
    if not path.exists():
        return fallback
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return fallback


def unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def parse_tag_yaml(path: Path) -> list[dict[str, Any]]:
    """Parse the simple entry pattern used by the tag-supermarket YAML files.

    This intentionally extracts only canonical tag, localized label, wiki URL,
    and aliases. The original YAML remains the source of truth for fields not
    represented here.
    """

    records: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    in_aliases = False
    header = re.compile(r"^  (?P<tag>\S[^:]*):\s*(?:#.*)?$")
    field = re.compile(r"^    (?P<name>name|wikiURL|alias):\s*(?P<value>.*?)\s*$")
    alias_item = re.compile(r"^      -\s*(?P<value>.+?)\s*$")

    def flush() -> None:
        nonlocal current
        if current is None:
            return
        tag = str(current["tag"]).strip()
        if tag:
            current["aliases"] = sorted(set(current.get("aliases", [])))
            records.append(current)
        current = None

    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        entry = header.match(raw_line)
        if entry:
            flush()
            current = {
                "tag": unquote(entry.group("tag")),
                "label": None,
                "wiki_url": None,
                "aliases": [],
                "source_file": path.relative_to(SOURCES).as_posix(),
            }
            in_aliases = False
            continue
        if current is None:
            continue
        match = field.match(raw_line)
        if match:
            key, value = match.group("name"), unquote(match.group("value"))
            in_aliases = key == "alias"
            if key == "name":
                current["label"] = value or None
            elif key == "wikiURL":
                current["wiki_url"] = value or None
            elif key == "alias" and value:
                current["aliases"].append(value)
            continue
        alias = alias_item.match(raw_line)
        if in_aliases and alias:
            current["aliases"].append(unquote(alias.group("value")))
            continue
        if raw_line.startswith("    ") and not raw_line.startswith("      "):
            in_aliases = False
    flush()
    return records


def build_tag_supermarket() -> dict[str, Any]:
    source_root = SOURCES / "danbooru-diffusion-prompt-builder"
    yaml_files = sorted((source_root / "data" / "tags").rglob("*.yaml"))
    records: dict[str, dict[str, Any]] = {}
    for file in yaml_files:
        for record in parse_tag_yaml(file):
            records.setdefault(record["tag"], record)

    popularity_file = source_root / "data" / "danbooru_tag_post_count.json"
    popularity = json.loads(popularity_file.read_text(encoding="utf-8"))
    for tag, post_count in popularity.items():
        record = records.setdefault(
            tag,
            {
                "tag": tag,
                "label": None,
                "wiki_url": None,
                "aliases": [],
                "source_file": popularity_file.relative_to(SOURCES).as_posix(),
            },
        )
        record["post_count"] = post_count

    normalized = sorted(records.values(), key=lambda item: item["tag"].casefold())
    tag_path = CATALOGS / "tags" / "tag-supermarket.jsonl"
    alias_path = CATALOGS / "tags" / "tag-supermarket-aliases.jsonl"
    write_jsonl(tag_path, normalized)
    aliases = (
        {"alias": alias, "tag": record["tag"], "source_file": record["source_file"]}
        for record in normalized
        for alias in record.get("aliases", [])
    )
    alias_count = write_jsonl(alias_path, aliases)
    return {
        "records": len(normalized),
        "aliases": alias_count,
        "yaml_files": len(yaml_files),
        "source_hash": sha256_file(popularity_file),
        "catalog": tag_path.relative_to(V0_ROOT).as_posix(),
    }


def artist_prefix(name: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]", "", name.casefold())
    if not cleaned:
        return "other"
    if cleaned[0].isdigit():
        return f"digit-{cleaned[0]}"
    return cleaned[:2] if len(cleaned) > 1 else f"{cleaned[0]}_"


def build_artist_catalog() -> dict[str, Any]:
    source = SOURCES / "artist-generator" / "public" / "data" / "artists.json"
    artists = json.loads(source.read_text(encoding="utf-8"))
    shards: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for artist in artists:
        record = {
            "name": artist.get("name"),
            "other_names": artist.get("other_names") or [],
            "post_count": artist.get("post_count"),
            "danbooru_url": artist.get("danbooru_url"),
            "source_file": source.relative_to(SOURCES).as_posix(),
        }
        shards[artist_prefix(str(record["name"] or ""))].append(record)

    locations: dict[str, dict[str, Any]] = {}
    for prefix, entries in sorted(shards.items()):
        entries.sort(key=lambda item: str(item["name"]).casefold())
        relative = Path("catalogs") / "artists" / "shards" / f"{prefix}.jsonl"
        write_jsonl(V0_ROOT / relative, entries)
        locations[prefix] = {"path": relative.as_posix(), "records": len(entries)}
    return {
        "records": len(artists),
        "shards": locations,
        "source_hash": sha256_file(source),
        "catalog_root": "catalogs/artists/shards",
    }


def normalize_recipe_cell(value: str) -> str:
    value = value.replace("，", ",").replace("；", ";").replace("：", ":")
    value = re.sub(r"\s+", " ", value).strip()
    value = re.sub(r"\s*,\s*", ", ", value)
    return value


def build_style_recipes() -> dict[str, Any]:
    raw_dir = SOURCES / "google-sheet"
    raw_files = sorted(raw_dir.glob("*.csv"))
    destination = CATALOGS / "style-recipes" / "google-sheet-rows.jsonl"
    records: list[dict[str, Any]] = []
    for raw_file in raw_files:
        with raw_file.open("r", encoding="utf-8-sig", newline="") as handle:
            for row_number, cells in enumerate(csv.reader(handle), start=1):
                while cells and not cells[-1].strip():
                    cells.pop()
                if not any(cell.strip() for cell in cells):
                    continue
                normalized = [normalize_recipe_cell(cell) for cell in cells]
                warnings: list[str] = []
                if any("(" in cell and ")" not in cell for cell in normalized):
                    warnings.append("unbalanced_parenthesis")
                recipe = normalized[1] if len(normalized) > 1 else ""
                artist_terms = sorted(
                    {
                        match.strip().rstrip("]")
                        for match in re.findall(r"artist:([^\],]+)", recipe, flags=re.IGNORECASE)
                        if match.strip()
                    },
                    key=str.casefold,
                )
                records.append(
                    {
                        "source_file": raw_file.relative_to(SOURCES).as_posix(),
                        "row": row_number,
                        "cells": cells,
                        "normalized_cells": normalized,
                        "style_label": normalized[0] if normalized else "",
                        "recipe": recipe,
                        "artist_terms": artist_terms,
                        "warnings": warnings,
                    }
                )
    write_jsonl(destination, records)
    return {
        "source_files": len(raw_files),
        "records": len(records),
        "catalog": destination.relative_to(V0_ROOT).as_posix(),
    }


def gelbooru_summary() -> dict[str, Any]:
    output = CATALOGS / "tags" / "gelbooru" / "tags.jsonl"
    if not output.exists():
        return {"status": "pending_authenticated_import", "records": 0}
    records = sum(1 for line in output.read_text(encoding="utf-8").splitlines() if line.strip())
    manifest_path = output.parent / "import-manifest.json"
    manifest: dict[str, Any] = {}
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            manifest = {"warning": "invalid_import_manifest"}
    status = "imported" if manifest.get("complete") is True else "partial_import"
    return {"status": status, "records": records, "last_import": manifest}


def dressing_doll_summary() -> dict[str, Any]:
    directory = CATALOGS / "tags" / "dressing-doll"
    catalog = directory / "terms.jsonl"
    if not catalog.exists():
        return {"status": "not_imported", "records": 0}
    records = sum(1 for line in catalog.read_text(encoding="utf-8").splitlines() if line.strip())
    manifest_path = directory / "import-manifest.json"
    manifest: dict[str, Any] = {}
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            manifest = {"warning": "invalid_import_manifest"}
    return {"status": "imported_reference_only", "records": records, "last_import": manifest}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-tags", action="store_true")
    parser.add_argument("--skip-artists", action="store_true")
    args = parser.parse_args()

    CATALOGS.mkdir(parents=True, exist_ok=True)
    previous_manifest = read_json_or(CATALOGS / "manifests" / "sources.json", {"sources": {}})
    previous_sources = previous_manifest.get("sources", {}) if isinstance(previous_manifest, dict) else {}
    tag_summary = build_tag_supermarket() if not args.skip_tags else previous_sources.get("danbooru_diffusion_prompt_builder", {}).get("summary", {})
    artist_summary = build_artist_catalog() if not args.skip_artists else previous_sources.get("artist_generator", {}).get("summary", {})
    style_summary = build_style_recipes()
    gelbooru = gelbooru_summary()
    dressing_doll = dressing_doll_summary()

    tag_source = SOURCES / "danbooru-diffusion-prompt-builder"
    artist_source = SOURCES / "artist-generator"
    tag_source_record = previous_sources.get("danbooru_diffusion_prompt_builder") if args.skip_tags else None
    artist_source_record = previous_sources.get("artist_generator") if args.skip_artists else None
    source_manifest = {
        "schema_version": 1,
        "generated_at": utc_now(),
        "sources": {
            "danbooru_diffusion_prompt_builder": tag_source_record or {
                "url": "https://github.com/wfjsw/danbooru-diffusion-prompt-builder",
                "revision": git_revision(tag_source),
                "license": "AGPL-3.0 (upstream LICENSE retained in sources/)",
                "status": "imported",
                "summary": tag_summary,
            },
            "artist_generator": artist_source_record or {
                "url": "https://github.com/Tera-Dark/artist-generator",
                "revision": git_revision(artist_source),
                "license": "No license file found in checked-out upstream repository; reference-only pending clarification.",
                "status": "imported_reference_only",
                "summary": {key: value for key, value in artist_summary.items() if key != "shards"},
            },
            "gelbooru": {
                "url": "https://gelbooru.com/index.php?page=dapi&s=tag&q=index",
                "license": "Not verified by this project.",
                "status": gelbooru["status"],
                "requirements": ["GELBOORU_USER_ID", "GELBOORU_API_KEY"],
                "summary": gelbooru,
            },
            "dressing_doll_tags": {
                "license": "User-supplied local reference; no license file found at import time. Preserve provenance and verify redistribution rights.",
                "status": dressing_doll["status"],
                "summary": dressing_doll,
            },
            "google_sheet_style_recipes": {
                "url": "https://docs.google.com/spreadsheets/d/1eGBy8WKavBtG2SKz8p8coP4k-kMilweR70zCMj-QGbM/edit?gid=1674089997",
                "license": "User-supplied public reference; preserve source rows and verify reuse rights before redistribution.",
                "status": "imported" if style_summary["source_files"] else "pending_public_import",
                "summary": style_summary,
            },
        },
    }
    write_json(CATALOGS / "manifests" / "sources.json", source_manifest)
    tags_index = read_json_or(CATALOGS / "indexes" / "tags-index.json", {}) if args.skip_tags else {
            "schema_version": 1,
            "catalog": tag_summary.get("catalog"),
            "records": tag_summary.get("records", 0),
            "aliases": tag_summary.get("aliases", 0),
            "gelbooru": gelbooru,
        }
    tags_index["dressing_doll"] = dressing_doll
    write_json(CATALOGS / "indexes" / "tags-index.json", tags_index)
    artists_index = read_json_or(CATALOGS / "indexes" / "artists-index.json", {}) if args.skip_artists else {
            "schema_version": 1,
            "records": artist_summary.get("records", 0),
            "shards": artist_summary.get("shards", {}),
            "license_note": "Source repository had no license file at import time.",
        }
    write_json(CATALOGS / "indexes" / "artists-index.json", artists_index)
    write_json(CATALOGS / "indexes" / "style-recipes-index.json", style_summary)
    print(json.dumps({"tags": tag_summary, "artists": {"records": artist_summary.get("records", 0)}, "style_recipes": style_summary}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
