# The wrapped man (staging only)

A copy of what the player loads from `design/anatomy/`, built by `design/anatomy/options/build-frame.sh` with
MIX `{**SHAPES["fittedLean"], "blenderman-wrap": 1.0}`, RELIEF 0 and no relief parts: route B, stage 1. Our MakeHuman
mesh (same points, order and faces) wrapped onto the surface of Blender's scan-based man at sculpt level 3, scaled to
177.7 cm, by `design/anatomy/tools/wrap-man.py` (the target `blenderman-wrap`). Our head, kept, rides on his neck; his
hands are wrapped and our feet kept. The skeleton is fitted inside him (shoulders lowered 4.97 cm, the frame 2.19 cm a
side). Shown in the player with `?body=scan` (app.js, staging only), e.g. `/staging/index.html?review=model:rdl&body=scan`.
Assessed in `design/anatomy/options/wrapped-man.html`. Not on main: regenerate rather than edit.

Stage 1b: his sculpt's definition as a normal map, `person/skin-normals.jpg` (1024, 91 KB; tools/bake-normals.py and
tools/normals-image.py), named by `PERSON_BODY_NORMALS` in `person-body-fittedLean.mjs` and drawn by this tree's gl.mjs and
person.mjs (the same as design/anatomy's). Assessed in design/anatomy/options/scan-definition.html.

Stage 2: rebuilt from the wrap with the shorts flattened at the groin (tools/wrap-man.py option `flatgroin`;
`WRAP=wrap-b` build-frame.sh) and its normal map re-baked. `&skin=even` or `&skin=plain` (with `?body=scan`) picks the
skin picture; this tree's person.mjs reads it from the page's address. `&head=his` loads the sibling tree
`design/scan-head/` instead (app.js). Assessed in design/anatomy/options/scan-look.html.
