# Tag proposals from a reconstruction spec

Use scripts/propose_tags_from_spec.py after decomposing visible facts into small concepts. Prefer the optional `tag_queries` object in the reconstruction spec: it keeps lookup atoms separate from the readable semantic blocks. The script searches the local tag catalog and returns only high-confidence candidate canonical tags grouped by the originating spec block, including the catalog source and wiki URL when present.

Example command: python scripts/propose_tags_from_spec.py reconstruction-spec.json

The tool does not modify the spec and does not accept fuzzy candidates by default.

- A proposal with score 96–100 matched a canonical tag, localized label, or declared alias exactly.
- Unresolved concepts need manual tag search, decomposition into smaller visual facts, an i2i control strategy, or a natural-language adapter. If `tag_queries` is absent, the script falls back to the prose semantic blocks and marks that lower-quality source explicitly.
- Copy accepted proposals into tag_terms and tag_blocks only after confirming they describe the reference image and are supported by the selected model.
