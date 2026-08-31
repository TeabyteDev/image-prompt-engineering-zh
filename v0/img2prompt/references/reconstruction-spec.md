# Reconstruction spec to prompt

## Prompt assembly

Convert the analysis into target-neutral semantic blocks:

```text
[composition], [primary subject and pose], [important costume/prop],
[environment and depth], [light and palette], [medium/rendering],
[optional style anchors]
```

Keep composition and the main subject early. Add style anchors after the visible mechanics of the image. Remove decorative tags that do not change the frame.

## Tag selection rules

- Prefer stable, literal tags for pose, count, framing, objects, materials, lighting, and environment.
- Use aliases only if the target model recognizes them better than the canonical tag.
- Add a tag only when it corresponds to an observed or deliberately tested visual feature.
- Treat artist strings as a *style hypothesis*, never the sole description of the picture.
- Preserve an unweighted base prompt. Add weights only for models that support them and only on high-value constraints.

## Catalog lookup plan

Keep the prose semantic blocks readable, then add an optional `tag_queries` object for **small observed visual concepts** to be checked against the local catalog. Do not submit whole descriptive sentences as one lookup query.

```json
{
  "tag_queries": {
    "layout": ["full body", "low angle"],
    "subject": ["1girl", "long hair", "umbrella"],
    "scene_light": ["rain", "night", "backlighting"],
    "medium": [],
    "style_optional": []
  }
}
```

Use `scripts/propose_tags_from_spec.py` to resolve those queries. Its output is evidence with catalog provenance, not an automatic change to `tag_terms`; accept only terms that are visible and appropriate for the selected target model.

## Negative / exclusion construction

Use exclusions to block known failure modes, not as a generic wall of tokens:

- incorrect count or anatomy;
- a composition-breaking crop;
- unwanted text, logo, watermark, or frame;
- model-specific artifacts known from a prior round.

For models without a negative field, express exclusions as short positive constraints where their documentation supports it, or leave them out.
