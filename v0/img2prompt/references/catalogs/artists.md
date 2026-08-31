# Artist catalog

`../../../catalogs/artists/shards/` contains the complete normalized Artist Generator index, sharded by name prefix. `../../../catalogs/indexes/artists-index.json` maps a prefix to a shard.

Each record preserves:

- `name` — canonical index name;
- `other_names` — aliases;
- `post_count` — source-supplied popularity signal, not quality;
- `danbooru_url` — source-supplied link when present.

## Use

- Run `scripts/search_catalog.py artists <name-or-alias>` first; it reads only candidate shards unless a non-Latin query requires the fallback shard.
- Prefer visual descriptors when a named artist is uncertain or unsupported by the selected model.
- Do not infer the creator of the reference image from nearest-neighbor catalog matches.
- The upstream Artist Generator repository had no license file at import time. Keep these records as provenance-preserving local reference data; do not redistribute them independently without resolving permission.
