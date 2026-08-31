# Prompt compiler

Build an internal reconstruction spec first. Compile it into one target dialect only after selecting the model.

The compiler is defensive even when called without `prepare_reconstruction.py`: it removes reference-only controls from a `t2i` package and records them in `unsupported_controls`. It also warns when a natural or unweighted tag profile would discard requested emphasis. Treat those warnings as a required prompt/spec correction, not harmless noise.

## Internal blocks

```text
anchor_layout: aspect ratio, camera, crop, subject count, placement, pose
anchor_subject: visible attributes, clothing, prop, expression
scene_light: environment, depth layers, weather, light direction, palette
medium: photo/illustration/3D, lens/line/material/rendering cues
style_optional: verified compatible style or artist anchors
exclude: only observed failure modes or user constraints
controls: reference/control images, mask, seed, strength, sampler
```

Do not collapse these blocks into a long unstructured tag list before comparison. The blocks are the units changed by an iteration.

## Compile by dialect

### Natural-language hosted models

Use two to five short clauses in this order: layout → subject → scene/light → medium. Use direct spatial language (for example, "three-quarter view from below"), not comma-stuffed tag syntax. Add exclusions only if the service exposes a negative field or edit instruction.

### Tag-oriented diffusion models

Use comma-separated canonical tags or model-recognized aliases from `tag_terms`. Keep the same semantic order. Do **not** treat prose from `anchor_layout` or `scene_light` as a verified tag list. Map every `must_match` anchor through `tag_coverage`; an unrepresented anchor must be handled by i2i controls or be marked unresolved. Use weights only for one to three anchors whose failure is demonstrated; preserve an unweighted baseline in the round log.

### ComfyUI / local workflow

Compile positive prompt, negative prompt, seed, dimensions, and controls separately. Send them through a user-verified mapping file; never assume node IDs.

### NovelAI V4

Use verified comma-separated tags and the `novelai-tags` profile. The compiler converts a verified emphasis item into V4 numeric syntax such as `1.15::umbrella::`; it does not emit SD parentheses. Keep unverified prose out of `tag_terms`, and map i2i controls through the selected NovelAI Image2Image surface rather than assuming local UI parameter names.

## Prompt quality gate

Before generation, reject a prompt that:

- lacks a camera/crop instruction when framing is an anchor;
- names an unobserved character, artist, or identity as fact;
- has mutually contradictory pose, count, lighting, or medium clauses;
- uses a generic negative-prompt dump without a known failure target;
- adds a style string before defining the main subject and composition.
