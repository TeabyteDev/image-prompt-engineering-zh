# Catalog data access

## Credentials

Do not store API keys, user IDs, cookies, `.env` files, or other credentials inside the Skill, its catalog, experiment logs, or a committed workflow. The Gelbooru importer reads `GELBOORU_USER_ID` and `GELBOORU_API_KEY` only from the process environment and never prints them. Keep any local credential file outside this Skill; `v0/.gitignore` excludes common secret paths as an additional safeguard.

`../../sources/` contains upstream materials. Do not edit them manually. `../../catalogs/` contains derived runtime indexes built by `scripts/build_catalogs.py`.

## Source status

| Source | Runtime location | Status |
| --- | --- | --- |
| Danbooru Diffusion Prompt Builder | `catalogs/tags/tag-supermarket.jsonl` | Imported from the checked-out upstream source; upstream is AGPL-3.0. |
| Artist Generator | `catalogs/artists/shards/` | Imported from the checked-out public artist index. Its repository did not include a license file at import time; treat as reference-only and preserve provenance. |
| Gelbooru tags | `catalogs/tags/gelbooru/` | Requires the user's Gelbooru API credentials and an explicit import run. The importer writes a resumable `next_pid` manifest after every full page; use `--resume` after interruption. |
| Dressing-doll tags | `catalogs/tags/dressing-doll/` | Parsed only from user-supplied `.desc.txt` metadata; no image files are copied. License was not present in the supplied folder, so use as reference-only and retain provenance. |
| Google Sheet style recipes | `catalogs/style-recipes/` | Import through the public-sheet script; raw input remains separate from normalized output. |

Always inspect `../../catalogs/manifests/sources.json` for exact source URLs, revisions, timestamps, hashes, and license notes.

## Search sequence

1. Read the small index in `catalogs/indexes/`.
2. Open only the matching JSONL shard.
3. Use a raw source only to verify a missing/ambiguous record.

Never load an entire JSONL catalog into model context.
