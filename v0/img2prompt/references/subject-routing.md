# Subject-specific analysis routing

Read this after `image-analysis.md` when the reference has a dominant image type. Apply the matching checklist before selecting tags or compiling prompts. For mixed images, use the primary type first and take only the relevant checks from a second type.

## People, characters, or portraits

Prioritize: subject count, body visibility/crop, body orientation, head angle, eye direction, hand/prop interaction, silhouette, hair mass, garment layers, and expression intensity.

- Separate **identity-like visible features** (hair, face shape, clothing) from an unsupported named identity.
- If pose, hands, or framing is a must-match, use structural/reference control before adding facial-detail tags.
- Score incorrect count, pose, crop, or limb placement as subject/structure failures, not as style failures.

## Landscape, architecture, or interiors

Prioritize: horizon/vanishing point, camera height, foreground/midground/background layers, major geometry, leading lines, weather, time of day, and key-light direction.

- Name relative placement: "bridge crossing lower third", not just "bridge".
- Preserve perspective and silhouette with a structure/depth/edge reference when available.
- Do not add people, windows, signs, or landmarks absent from the reference merely to make the scene more interesting.

## Product, food, fashion object, or still life

Prioritize: object count, exact silhouette, viewpoint, scale relation, material response, colorway, visible seams/parts, support surface, and shadow direction.

- Treat logo, packaging copy, and brand marks as high-risk local details; transcribe only legible text and use an edit/inpaint stage when accuracy matters.
- Use a clean background only if it is observed or explicitly requested.
- Score geometry/material mismatch before decorative styling.

## Graphic design, poster, UI, or text-heavy image

Prioritize: canvas ratio, grid, text block hierarchy, alignment, whitespace, color blocks, iconography, and exact legible strings.

- Text generation is not reliably deterministic. Preserve text as a separate requirement and prefer edit, inpaint, or post-layout tools when exact spelling matters.
- Do not invent unreadable words. Mark them as unresolved or use a neutral placeholder only if the user allows it.
- For the image prompt, describe typography *appearance* (font class, weight, size hierarchy, placement) separately from text content.

## Anime, stylized illustration, or comic frame

Prioritize: line hierarchy, cel/soft rendering boundary, facial simplification, eye treatment, palette discipline, background detail level, panel/crop, and effect layers.

- Use artist/style anchors only after content and composition are fully described.
- Do not use a large artist string to compensate for an unobserved pose or scene.

## Photoreal / cinematic image

Prioritize: lens perspective, camera height, focal plane, depth of field, exposure, key/fill/rim relation, material realism, and color grade.

- Describe visible photographic evidence, not a guessed camera brand or lens model.
- If the target model does not accept camera syntax well, retain the observable effect: "shallow depth of field, low-angle close shot".
