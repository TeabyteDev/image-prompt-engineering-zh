#!/usr/bin/env python3
"""Authenticated, resumable Gelbooru tag importer.

Usage (PowerShell):
  $env:GELBOORU_USER_ID = '...'
  $env:GELBOORU_API_KEY = '...'
  python ./v0/img2prompt/scripts/fetch_gelbooru_tags.py

This script never prints credentials and does not attempt anonymous bypasses.
"""

from __future__ import annotations

import argparse
import json
import os
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from _data_root import resolve_v0_root

V0_ROOT = resolve_v0_root("catalogs")
DEFAULT_DESTINATION = V0_ROOT / "catalogs" / "tags" / "gelbooru"
ENDPOINT = "https://gelbooru.com/index.php"


def now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def read_manifest(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}
    return value if isinstance(value, dict) else {}


def read_seen(output: Path) -> set[str]:
    seen: set[str] = set()
    if not output.exists():
        return seen
    for line in output.read_text(encoding="utf-8").splitlines():
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(record, dict) and record.get("name"):
            seen.add(str(record["name"]))
    return seen


def resume_state(output: Path, manifest_path: Path, limit: int) -> tuple[set[str], int, bool]:
    """Return known names, the next page, and whether a prior import completed."""
    seen = read_seen(output)
    manifest = read_manifest(manifest_path)
    next_pid = manifest.get("next_pid")
    page = next_pid if isinstance(next_pid, int) and next_pid >= 0 else len(seen) // limit
    return seen, page, manifest.get("complete") is True


def write_manifest(path: Path, *, output: Path, records_total: int, records_written: int, next_pid: int, complete: bool) -> dict:
    manifest = {
        "source": ENDPOINT,
        "imported_at": now(),
        "records_total": records_total,
        "records_written_this_run": records_written,
        "next_pid": next_pid,
        "complete": complete,
        "output": output.name,
    }
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)
    return manifest


def request_page(user_id: str, api_key: str, page: int, limit: int) -> list[dict]:
    query = urlencode(
        {
            "page": "dapi",
            "s": "tag",
            "q": "index",
            "json": "1",
            "limit": str(limit),
            "pid": str(page),
            "user_id": user_id,
            "api_key": api_key,
        }
    )
    request = Request(f"{ENDPOINT}?{query}", headers={"User-Agent": "img2prompt-v0 catalog importer"})
    with urlopen(request, timeout=45) as response:  # nosec B310: fixed HTTPS endpoint
        payload = json.loads(response.read().decode("utf-8"))
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        records = payload.get("tag") or payload.get("tags") or []
        return records if isinstance(records, list) else []
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=DEFAULT_DESTINATION)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--max-pages", type=int, default=0, help="0 means continue until the API returns no records.")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--delay", type=float, default=0.12, help="Seconds between API requests (0.12 stays below a 10 req/s limit).")
    args = parser.parse_args()
    if not 1 <= args.limit <= 100:
        parser.error("--limit must be between 1 and 100 (Gelbooru caps this endpoint at 100).")

    user_id = os.getenv("GELBOORU_USER_ID")
    api_key = os.getenv("GELBOORU_API_KEY")
    if not user_id or not api_key:
        parser.error("Set GELBOORU_USER_ID and GELBOORU_API_KEY before importing.")

    args.destination.mkdir(parents=True, exist_ok=True)
    output = args.destination / "tags.jsonl"
    manifest_path = args.destination / "import-manifest.json"
    page = 0
    seen: set[str] = set()
    mode = "w"
    if args.resume and output.exists():
        seen, page, complete = resume_state(output, manifest_path, args.limit)
        if complete:
            print(json.dumps({"status": "already_complete", "records_total": len(seen), "next_pid": page, "output": output.name}))
            return 0
        mode = "a"

    total = 0
    complete = False
    try:
        with output.open(mode, encoding="utf-8", newline="\n") as handle:
            pages_processed = 0
            while args.max_pages == 0 or pages_processed < args.max_pages:
                try:
                    records = request_page(user_id, api_key, page, args.limit)
                except HTTPError as error:
                    if error.code in {401, 403}:
                        raise RuntimeError("Gelbooru rejected the supplied credentials; no authentication bypass was attempted.") from error
                    raise
                if not records:
                    complete = True
                    break
                for record in records:
                    name = str(record.get("name", ""))
                    if not name or name in seen:
                        continue
                    handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
                    seen.add(name)
                    total += 1
                handle.flush()
                print(f"page={page} imported={total}")
                page += 1
                pages_processed += 1
                if len(records) < args.limit:
                    complete = True
                    break
                write_manifest(
                    manifest_path,
                    output=output,
                    records_total=len(seen),
                    records_written=total,
                    next_pid=page,
                    complete=False,
                )
                time.sleep(max(args.delay, 0))
    except RuntimeError as error:
        print(f"ERROR: {error}")
        return 2

    manifest = write_manifest(
        manifest_path,
        output=output,
        records_total=len(seen),
        records_written=total,
        next_pid=page,
        complete=complete,
    )
    print(json.dumps(manifest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
