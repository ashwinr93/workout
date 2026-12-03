# The picked man (staging only)

A copy of what the player loads from `design/anatomy/`, shown with `?body=scan` (app.js, staging only), e.g.
`/staging/index.html?review=model:rdl&body=scan`. Not on main: regenerate rather than edit, in one go:

    zsh design/anatomy/options/build-scan.sh <out dir> <this folder>

Route B: our MakeHuman mesh (same points, order and faces) wrapped onto Blender's CC0 scan-based man at sculpt level 3,
scaled to 177.7 cm, with his head (our face's eyes, brows, lashes and hair fitted to it) and the shorts flattened at the
groin (`design/anatomy/tools/wrap-man.py`, options `hishead,flatgroin`, the target `blenderman-wrap` in
`sources/blender/export/wrap-a`). The skeleton is fitted inside him (shoulders lowered 4.97 cm). His sculpt's definition is
a normal map, `person/skin-normals.jpg` (tools/bake-normals.py, tools/normals-image.py), and the skin is always the plain
one, `person/skin-plain.jpg` (tools/plain-skin.py): the owner's picks of stage 2 (plain skin, his head; 2026-12-03).

History: stage 1 the wrap (options/wrapped-man.html), 1b the normal map (options/scan-definition.html), 2 the look options
(options/scan-look.html, when `&skin=` and `&head=his` chose among trees; those switches are gone), 3a the one tree, the
shorts' tear and the refit (options/scan-refit.html).
