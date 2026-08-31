# Reconstruction spec schema

Use this compact JSON shape when a prompt must be reproducible, compiled into multiple target dialects, or carried through an iteration session. Omit empty fields rather than inventing detail.

```json
{
  "mode": "t2i",
  "target": "sdxl",
  "anchor_layout": ["vertical 2:3 frame", "full-body subject centered"],
  "anchor_subject": ["one adult woman", "long black hair", "white coat"],
  "scene_light": ["rainy neon street", "blue-magenta backlight"],
  "medium": ["cinematic digital illustration"],
  "style_optional": ["clean detailed rendering"],
  "tag_terms": ["1girl", "umbrella", "rain", "night", "backlighting"],
  "tag_blocks": {
    "layout": [],
    "subject": ["1girl", "umbrella"],
    "scene_light": ["rain", "night", "backlighting"],
    "medium": [],
    "style_optional": []
  },
  "negative": ["extra person", "cropped feet", "text watermark"],
  "negative_tag_terms": ["multiple_girls", "text", "watermark"],
  "emphasis": [{"text": "umbrella", "weight": 1.15}],
  "controls": {
    "aspect_ratio": "2:3",
    "seed": 12345,
    "reference_strength": null,
    "denoise": null,
    "structural_control": null
  },
  "must_match": ["one adult woman", "transparent umbrella", "rainy night"],
  "tag_coverage": {
    "one adult woman": ["1girl"],
    "transparent umbrella": ["umbrella"],
    "rainy night": ["rain", "night", "backlighting"]
  },
  "uncertainties": ["exact garment material is unclear"]
}
```

## Field rules

- `mode`: `t2i`, `img2img`, `edit`, or `inpaint`.
- `anchor_*`: observed image facts, ordered from high to low importance.
- `style_optional`: optional enhancement, never a substitute for subject/layout.
- `tag_terms`: canonical or explicitly verified aliases gathered from the tag catalog. Required for a high-confidence `tags` or `weighted-tags` package; do not copy free-form natural-language clauses here.
- `tag_blocks`: optional ordered subdivision of verified `tag_terms`. It enables a structural `core` tag prompt and a style-expanded `full` prompt.
- `negative`: model-independent concepts; the compiler decides whether they become a negative prompt or an exclusion list.
- `negative_tag_terms`: tag-oriented equivalents of negative concepts. Use only where the selected model accepts a negative field.
- `emphasis`: only demonstrated high-value anchors. Keep the list to three or fewer. In tag profiles, emphasize a canonical item already present in `tag_terms`.
- `controls`: record parameters; do not invent unavailable controls.
- `must_match` and `uncertainties`: evaluation facts, not prompt filler.
- `tag_coverage`: for tag profiles, map every `must_match` anchor to the exact verified `tag_terms` that carry it. If an anchor cannot be expressed in tags, keep it in the i2i control plan or record it as unresolved; do not pretend it is covered.

Use `scripts/compile_prompt.py <spec.json>` to turn the spec into one target prompt package.
