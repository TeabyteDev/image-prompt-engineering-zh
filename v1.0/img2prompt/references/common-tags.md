# Common Tag Library

Small SFW lookup library for tag-oriented workflows. The tags are selected as common, broadly useful vocabulary from the NovelAI / Danbooru-style taxonomy; they are not a prompt template.

Use only the tags visible in the reference. Prefer one precise tag over several vague synonyms. Keep tags in English; use spaces in normal prompt text.

## Subject and count

`1girl`, `1boy`, `solo`, `2girls`, `2boys`, `multiple girls`, `multiple boys`, `group`, `animal`, `cat`, `dog`, `bird`, `robot`

## Hair

`long hair`, `short hair`, `medium hair`, `very long hair`, `ponytail`, `twintails`, `braid`, `bun`, `bob cut`, `bangs`, `sidelocks`, `ahoge`, `hair over one eye`, `black hair`, `brown hair`, `blonde hair`, `white hair`, `silver hair`, `gray hair`, `red hair`, `blue hair`, `green hair`, `purple hair`, `pink hair`, `multicolored hair`

## Eyes and expression

`blue eyes`, `brown eyes`, `green eyes`, `gray eyes`, `red eyes`, `purple eyes`, `yellow eyes`, `heterochromia`, `looking at viewer`, `looking away`, `closed eyes`, `smile`, `gentle smile`, `open mouth`, `serious`, `frown`, `surprised`, `blush`, `crying`

## Clothing and accessories

`dress`, `sundress`, `school uniform`, `shirt`, `t-shirt`, `jacket`, `coat`, `hoodie`, `sweater`, `skirt`, `pleated skirt`, `shorts`, `pants`, `jeans`, `suit`, `kimono`, `armor`, `swimsuit`, `socks`, `thighhighs`, `pantyhose`, `shoes`, `boots`, `sneakers`, `gloves`, `hat`, `hair ribbon`, `hair ornament`, `earrings`, `necklace`, `glasses`

## Pose and action

`standing`, `sitting`, `lying`, `walking`, `running`, `kneeling`, `arms up`, `hand up`, `hand on hip`, `hands in pockets`, `crossed arms`, `holding`, `reaching`, `pointing`, `looking back`, `from side`, `profile`, `facing viewer`

## Framing and camera

`portrait`, `close-up`, `upper body`, `cowboy shot`, `full body`, `medium shot`, `wide shot`, `from above`, `from below`, `dutch angle`, `dynamic angle`, `depth of field`, `bokeh`, `foreshortening`

## Places and environment

`indoors`, `outdoors`, `bedroom`, `classroom`, `cafe`, `library`, `street`, `city`, `rooftop`, `forest`, `flower field`, `beach`, `park`, `mountain`, `lake`, `sky`, `night sky`, `rain`, `snow`, `sunset`, `sunrise`

## Light, color, and atmosphere

`daylight`, `sunlight`, `golden hour`, `backlighting`, `rim light`, `soft lighting`, `dramatic lighting`, `cinematic lighting`, `neon lights`, `volumetric lighting`, `dappled sunlight`, `light rays`, `warm colors`, `cool colors`, `vibrant colors`, `pastel colors`, `monochrome`, `high contrast`, `soft focus`, `atmospheric`, `dreamy`

## Rendering and style

`anime style`, `illustration`, `photorealistic`, `3d`, `pixel art`, `watercolor`, `oil painting`, `sketch`, `lineart`, `cel shading`, `painterly`, `flat color`, `detailed background`

## Avoid automatic filler

Do not add `masterpiece`, `best quality`, score tokens, long negative lists, or quality tags merely because they are common. Their usefulness depends on the selected model and the user's workflow.

## Source

Vocabulary selection: [tags.novelai.dev](https://tags.novelai.dev/). Consult the source for long-tail tags, aliases, and taxonomy expansion rather than enlarging this V1 file indiscriminately.
