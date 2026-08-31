# Style recipe catalog

Style recipes are a separate, editable layer that maps coarse visual intent to optional artist/tag combinations. Raw Google Sheet data and normalized recipes are kept under `../../../sources/google-sheet/` and `../../../catalogs/style-recipes/`.

## Rules

- A recipe is a starting hypothesis, not a magic style string.
- Normalize punctuation, artist prefixes, weighting syntax, and duplicate terms before using a recipe.
- Verify each artist term against the artist index where possible.
- Retain the source row and normalization warnings for every derived recipe.
- If no imported sheet is present, explain that style-recipe lookup is unavailable and use visual tags instead.
