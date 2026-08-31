#!/usr/bin/env python3
"""Import Dressing-doll descriptions as a separate reference-only tag catalog.

The importer reads only *.desc.txt files. It does not copy source images or
mutate the supplied source tree.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from _data_root import resolve_v0_root


V0_ROOT = resolve_v0_root("catalogs")
DEFAULT_DESTINATION = V0_ROOT / "catalogs" / "tags" / "dressing-doll"


def now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def normalize_tag(value: str) -> str:
    return " ".join(value.replace(r"\(", "(").replace(r"\)", ")").split())


def description_files(source: Path) -> list[Path]:
    files = sorted(path for path in source.rglob("*.desc.txt") if path.is_file())
    if not files:
        raise FileNotFoundError(f"No *.desc.txt files found below: {source}")
    return files


def collect(source: Path) -> tuple[Counter[str], list[Path], str]:
    files = description_files(source)
    counts: Counter[str] = Counter()
    tree_hash = hashlib.sha256()
    for path in files:
        relative = path.relative_to(source).as_posix()
        content = path.read_bytes()
        tree_hash.update(relative.encode("utf-8"))
        tree_hash.update(b"\0")
        tree_hash.update(hashlib.sha256(content).digest())
        tree_hash.update(b"\n")
        for raw_tag in content.decode("utf-8-sig", errors="replace").split(","):
            tag = normalize_tag(raw_tag)
            if tag:
                counts[tag] += 1
    return counts, files, tree_hash.hexdigest()


def write_catalog(source: Path, destination: Path) -> dict[str, object]:
    counts, files, source_tree_sha256 = collect(source)
    destination.mkdir(parents=True, exist_ok=True)
    catalog = destination / "terms.jsonl"
    records = [
        {
            "tag": tag,
            "label": None,
            "aliases": [],
            "occurrences": count,
            "source_file": "dressing-doll/*.desc.txt",
            "source_kind": "user_supplied_reference_only",
        }
        for tag, count in sorted(counts.items(), key=lambda item: (-item[1], item[0].casefold()))
    ]
    catalog.write_text(
        "".join(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n" for record in records),
        encoding="utf-8",
    )
    manifest = {
        "source": "user-supplied local Dressing-doll reference",
        "source_root_name": source.name,
        "license": "No license file found in the supplied folder; reference-only, do not redistribute without verification.",
        "imported_at": now(),
        "description_files": len(files),
        "unique_terms": len(counts),
        "occurrences": sum(counts.values()),
        "source_tree_sha256": source_tree_sha256,
        "catalog": catalog.name,
    }
    (destination / "import-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Dressing-doll asset directory containing *.desc.txt files.")
    parser.add_argument("--destination", type=Path, default=DEFAULT_DESTINATION)
    args = parser.parse_args()
    if not args.source.is_dir():
        parser.error(f"Source is not a directory: {args.source}")
    print(json.dumps(write_catalog(args.source, args.destination), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
