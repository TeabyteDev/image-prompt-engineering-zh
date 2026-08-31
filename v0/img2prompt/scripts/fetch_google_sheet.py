#!/usr/bin/env python3
"""Download the user-supplied public style sheet and rebuild its row catalog."""

from __future__ import annotations

import argparse
from pathlib import Path
from urllib.request import Request, urlopen

from _data_root import resolve_v0_root

V0_ROOT = resolve_v0_root("sources")
SHEET_ID = "1eGBy8WKavBtG2SKz8p8coP4k-kMilweR70zCMj-QGbM"
DEFAULT_GID = "1674089997"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gid", default=DEFAULT_GID)
    parser.add_argument("--name", default="ai-drawing-style-table")
    args = parser.parse_args()

    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&gid={args.gid}"
    destination = V0_ROOT / "sources" / "google-sheet" / f"{args.name}-{args.gid}.csv"
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = Request(url, headers={"User-Agent": "img2prompt-v0 catalog importer"})
    with urlopen(request, timeout=45) as response:  # nosec B310: fixed HTTPS endpoint
        data = response.read()
    destination.write_bytes(data)
    print(f"Downloaded {len(data)} bytes to {destination}")
    print("Run build_catalogs.py to normalize this source into the runtime style-recipe catalog.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
