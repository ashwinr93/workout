# The picked man (staging only)

A copy of what the player loads from `design/anatomy/`, shown with `?body=scan` (app.js, staging only), e.g.
`/staging/index.html?review=model:rdl&body=scan`. Not on main: regenerate rather than edit, in one go:

    zsh design/anatomy/options/build-scan.sh <out dir> <this folder>

Route B: our MakeHuman mesh (same points, order and faces) wrapped onto Blender's CC0 scan-based man at sculpt level 3,
scaled to 177.7 cm, with his head (our face's eyes, brows, lashes and hair fitted to it) and the shorts flattened at the
groin, his shoulder corners and arms raised 3.5 cm, his upper back straightened (the owner's pick B, 2026-12-05,
options/scan-back.html: the skin over his shoulder blades 1.5 cm forward, his neck's base 2 and his head 2.5 back)
(`design/anatomy/tools/wrap-man.py`, options `hishead,flatgroin,shoulderlift=3.5,backstraight=1.5/2/2.5`, the target
`blenderman-wrap` in `sources/blender/export/wrap-sbk`), with our own hands kept on his wrists (2026-12-05,
tools/keep-hands.py: his hands are closed and curled, so wrapping ours onto them squeezed our little finger to a sliver
and the flat hand on the row's bench splayed like a claw; the hands and their blend into the forearm come from a wrap
run with `hands,feet` kept, everything else from `wrap-sb`). The skeleton is
fitted inside him (the shoulder girdle lowered 1.41 cm). His sculpt's definition is a normal map,
`person/skin-normals.jpg` (tools/bake-normals.py, tools/normals-image.py), and the skin is always the plain one,
`person/skin-plain.jpg` (tools/plain-skin.py): the owner's picks of stage 2 (plain skin, his head; 2026-12-03). His look
is the owner's pick F (2026-12-04): the shoulder lift, his hair pulled in towards his scalp (tools/thin-hair.mjs rewrites
`person-head-fittedLean.mjs`), the hem 2.5 cm up (`skin.mjs` SHORTS.hemUp) and the waistband at spine04.
His own exercise fits, set by options/build-scan.sh in `skin.mjs`: GOBLET (the goblet squat's dumbbell and palms) and
FLOOR_FIT (how the floor press lays him on the floor, solved on his skin by tools/floor-fit.mjs for FLOOR_SKIN, the
flesh pressed: the buttocks the default's share of his own, the upper back 0.78 cm, 21% of his flesh there, as 0.6 was
before O7, so his elbows rest on the floor and his low back stays flat; build-scan.sh says why), FLOOR_VIEW (the close view's margin; options/floor-press-fit.html),
RDL_FIT (the Romanian deadlift's shin rod for his slimmer shin, and his balance, 0.38 heel to toe; options/rdl-fit.html),
BOX_FIT (the box squat on his wider framed shoulders: ankles 17.8 cm out, feet turned 15, the arms placed from his
framed shoulders; options/box-squat-fit.html), ROW_VIEW (the row's rep camera for him, turned 13 and raised 46; options/row-fit.html), COUCH_FIT (the couch
stretch's right palm 1.4 cm lower, onto his thigh, since his hands are ours; GOBLET.palm 1.5 since then too).
His bent upper arm is the owner's pick C (2026-12-05, options/scan-arm.html): the skin behind his shoulder and at the
back of his armpit carries a second weighting, to the shoulder blade ("alt" on the fittedLean shape in `body.mjs` and
`person-body-fittedLean.mjs`; `skin.mjs` unpackAlt/altShare), taken as the upper arm comes forward of the blade (none
at 5 degrees or less, all from 20, fading back to his own weights between 35 and 50), so the goblet squat's hold shows
no mass behind the arm and the row's top no fold (build-scan.sh runs `tools/armpit-weights.mjs <tree> 1 5 20 35,50`).
His bent shoulder is the owner's pick O7 (2026-12-07, options/scan-shoulder.html): over his shoulder, upper arm, armpit,
the top of the shoulder and the shoulder blade beside it (not the chest in front of and below the joint, the neck, head or
forearm; 1844 vertices of the whole mesh, 951 of the reduced one), where the default man stands in the neutral pose, posed
on this man's broader frame, replaces where he stands, and behind the shoulder joint that place is taken 2 cm further back
(the default man's skin is fitted about 2 cm further forward over the back's muscles); his rest places, and C's second
weighting, are re-solved so that, standing, he lies there (`body.mjs`, `person-body-fittedLean.mjs`; the quantizing box
widened), his sculpt's grooves are faded flat there in `person/skin-normals.jpg`, and the floor press's FLOOR_FIT is
re-solved for his new upper back with FLOOR_SKIN's back at 0.78. So the goblet squat's bottom shows a deltoid cap below a
straight slope from the neck, and the box squat a cap with a crease behind the shoulder, where before one rounded mass.
build-scan.sh runs, after armpit-weights:

    node tools/keep-shoulder.mjs <tree> design/anatomy '{"H":[0,0.15],"rounds":6,"D":[8,15],"U":[18,26],"BK":2,"BKX":[-4,1]}' r.json
    node tools/dumpuv.mjs <absolute tree> uv.json
    python3 -P tools/fade-normals.py uv.json r.json <tree>/person/skin-normals.jpg <tree>/person/skin-normals.jpg
    node tools/floor-fit.mjs <tree>    # its printed FLOOR_FIT into the tree's skin.mjs

(on this tree before O7, with FLOOR_SKIN's back 0.78, these reproduce the four files byte for byte).

History: stage 1 the wrap (options/wrapped-man.html), 1b the normal map (options/scan-definition.html), 2 the look options
(options/scan-look.html, when `&skin=` and `&head=his` chose among trees; those switches are gone), 3a the one tree, the
shorts' tear and the refit (options/scan-refit.html), the previews and the shoulders (options/scan-previews.html,
scan-shoulders.html, when `&hair=`, `&hem=`, `&band=`, `&groin=` and `&shoulders=` switched among looks and trees; F folded
in on 2026-12-04, those switches are gone; the refit's high waistband was dropped with F), the back at the deadlift's
bottom (options/scan-back.html, when `&back=straight|head` chose among trees; B folded in on 2026-12-05 with the floor
press refitted on him, C dropped), the bent upper arm (options/scan-arm.html, when `&arm=c|d` chose among trees; C folded in on 2026-12-05, D dropped), the arms and hands held less stiffly (options/scan-arms.html, when `&arms=b` and `&hands=closed`
switched them on both men; B with the fingers closed folded in on 2026-12-07: the deadlift's arms long with a soft 6 degree
elbow, and hands laid flat draw their fingers together; shared with the default body, in `exercises.mjs` and `person.mjs`),
the bent shoulder (options/scan-shoulder.html, when `&shoulder=o4|o6|o7` chose among trees; O7 folded in on 2026-12-07
with the floor press refitted on him, O4 and O6 dropped).
