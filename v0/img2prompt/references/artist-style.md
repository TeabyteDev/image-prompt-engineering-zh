# Artist and style lookup

Treat artist terms as optional, model-specific **style hypotheses**. Do not claim to identify an artist from visual resemblance, recover original provenance, or use artist strings to replace composition, subject, lighting, and medium description.

## Safe lookup

When the user explicitly requests an artist, or after selecting a tentative term for an adapter confirmed to support it, resolve it before use:

```powershell
python scripts/resolve_artist_terms.py --artist wlop
```

The script only accepts exact canonical names or aliases from the local artist catalog. It returns canonical `artist:name` terms plus any spreadsheet recipes containing that verified artist. A missing match stays unresolved; do not invent a near match.

## Prompt placement

1. Build and test a composition/subject/scene-only baseline first.
2. Add at most one confirmed artist/style hypothesis in `style_optional`.
3. Record it in the round delta and retain the baseline for comparison.
4. Remove it if composition, identity, or material fidelity worsens.

For hosted/natural-language models, include artist wording only when the selected surface explicitly supports it. Do not transfer Danbooru `artist:` syntax to a model that has not confirmed tag support.
