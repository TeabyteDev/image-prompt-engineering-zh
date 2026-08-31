# Tag catalogs

The runtime tag search also includes optional source-specific catalogs under `catalogs/tags/`, including Gelbooru imports and the user-supplied Dressing-doll description catalog. These sources are reference aids, not proof that every term is canonical for every target model. Prefer existing Danbooru canonical terms when a name overlaps; retain a source-specific term when it adds visible vocabulary the canonical catalog lacks.

## Available data

- ../../../catalogs/tags/tag-supermarket.jsonl — normalized tags from the full checked-out Danbooru Diffusion Prompt Builder tag YAML collection.
- ../../../catalogs/tags/tag-supermarket-aliases.jsonl — alias-to-canonical lookup records.
- ../../../catalogs/tags/gelbooru/ — populated only after an authenticated user-run Gelbooru import.
- ../../../catalogs/indexes/tags-index.json — counts and source state.

The complete upstream tag-supermarket source remains in ../../../sources/danbooru-diffusion-prompt-builder/, including its license.

## Lookup

1. Run scripts/search_catalog.py tags TERM for an exact/narrow lookup.
2. Run scripts/suggest_tags.py with an observed concept when translating an English phrase, a Chinese label, or a known alias into possible canonical tags.
3. Run scripts/propose_tags_from_spec.py SPEC.json to group exact high-confidence proposals into layout, subject, scene/light, medium, and style blocks.
4. Accept a candidate only when it matches an observed feature and the selected model is tag-oriented. Lower-confidence fuzzy candidates are leads for inspection, not prompt material.
5. Use canonical tag spelling in a tag-oriented diffusion prompt.
6. Retain source attribution internally; do not claim a tag is universally supported by every model.
7. NSFW records are cataloged, not default prompt material. Apply the safety rule in SKILL.md.
