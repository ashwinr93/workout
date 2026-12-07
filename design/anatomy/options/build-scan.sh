#!/bin/zsh
# Route B, stage 3a: the picked man, built in one go (design/muscle-visuals.md, "The picked man: plain skin, his head",
# and "The look is picked: F"). Blender's scan-based man's shape on our mesh with his head, his shoulders lifted and his
# upper back straightened (the owner's pick B, 2026-12-05, options/scan-back.html; tools/wrap-man.py, options
# "hishead,flatgroin,shoulderlift=3.5,backstraight=1.5/2/2.5": the wrap in sources/blender/export/$WRAP, wrap-sbk: wrap-sb with our hands kept), his
# sculpt's definition as a normal map (tools/bake-normals.py, tools/normals-image.py), the plain skin (tools/plain-skin.py)
# and the owner's pick F (2026-12-04): his hair pulled in (tools/thin-hair.mjs), the hem 2.5 cm up (skin.mjs
# SHORTS.hemUp), the waistband at spine04 as on every body, his bent upper arm, C (2026-12-05; tools/armpit-weights.mjs),
# our hands kept on his wrists (2026-12-05; tools/keep-hands.py: his own hands do not wrap: our little finger was squeezed
# to a sliver, a three-fingered hand that splayed like a claw flat on the row's bench), and his bent shoulder, O7
# (2026-12-07; tools/keep-shoulder.mjs, tools/fade-normals.py, the floor press re-solved by tools/floor-fit.mjs). The one tree the player loads with ?body=scan on staging
# (design/scan-body/). Nothing here touches design/anatomy itself, so the default body is unchanged.
# Shared with the default body, so they come with design/anatomy's files: the owner's pick B with the fingers closed
# (2026-12-07, options/scan-arms.html; exercises.mjs LOOSE, person.mjs): the deadlift's arms long, hands laid flat closed.
#   zsh design/anatomy/options/build-scan.sh <out dir> [<tree to fill, e.g. a staging checkout's design/scan-body>]
# The wrap is made first, when it changes (about 25 s, 1.1 GB each run): his hands wrapped (wrap-sb), his hands kept as
# ours (wrap-sbh), then the two joined, the hands from the second and everything else from the first (wrap-sbk; the
# second run alone also moves his lower legs, keep-hands.py says why):
#   B=design/anatomy/sources/blender/app/Blender.app/Contents/MacOS/Blender; E=design/anatomy/sources/blender/export
#   $B -b --factory-startup --disable-autoexec --python design/anatomy/tools/wrap-man.py -- $E/mh-fittedLean.json $E $E/wrap-sb 3 feet hishead,flatgroin,shoulderlift=3.5,backstraight=1.5/2/2.5
#   $B -b --factory-startup --disable-autoexec --python design/anatomy/tools/wrap-man.py -- $E/mh-fittedLean.json $E $E/wrap-sbh 3 hands,feet hishead,flatgroin,shoulderlift=3.5,backstraight=1.5/2/2.5
#   python3 design/anatomy/tools/keep-hands.py $E/mh-fittedLean.json $E/wrap-sb $E/wrap-sbh $E/wrap-sbk
# (WRAP=wrap-sb builds him with his own hands, as before 2026-12-05's kept hands; WRAP=wrap-s the man before B, his upper
# back as the scan has it; its wrap without backstraight)
# (Blender exits 0 even on a Python traceback: grep its output.) Needs Node, and Python with numpy and Pillow (fade-normals.py
# runs with -P, not -I, since -I hides the user-site numpy). Times on this Mac: the build about 10 minutes (345 MB),
# the bake 14 s (2.8 GB). DROP (cm, the shoulder girdle lowered to his shoulder joint: 4.97 for the unlifted wrap-a, 1.41
# with the lift, options/scan-shoulders.html) and FIT (skin.mjs FIT_DEPTH for him: body shift, chest depth, chest
# forward) may be set.
set -e
R=$(cd "$(dirname $0)/.." && pwd); OUT=${1:?out dir}; DEST=${2:-}
WRAP=${WRAP:-wrap-sbk}; DROP=${DROP:-1.41}
B=$R/sources/blender/app/Blender.app/Contents/MacOS/Blender; E=$R/sources/blender/export
[ -f $E/$WRAP/blenderman-wrap.target ] || { echo "no wrap in $E/$WRAP: make it first (above)"; exit 1; }
WRAP=$WRAP FIT=${FIT:-} zsh $R/options/build-frame.sh $OUT $DROP '{**SHAPES["fittedLean"], "blenderman-wrap": 1.0}' 0
V=$OUT/design/anatomy
# his hem 2.5 cm up (F; skin.mjs SHORTS.hemUp). Only the shorts' field moves: it is read at run time (the build's one
# use, tools/moves.mjs, is near the elbows, outside the shorts)
python3 - $V/skin.mjs <<'PY'
import sys
p = sys.argv[1]; s = open(p).read(); at = 'export const SHORTS = { hem: 0.5, hemUp: 0 };'
if at not in s: raise SystemExit(p + ": SHORTS not found")
s = s.replace(at, 'export const SHORTS = { hem: 0.5, hemUp: 2.5 };', 1)
# the goblet squat's dumbbell 2.9 cm nearer his chest and 0.7 lower (skin.mjs GOBLET; read at run time by exercises.mjs
# BELL): his chest stands 2.96 cm further back at the dumbbell than the default body's, so the lower head rests on his
# skin (check.mjs, within 1 cm), and its top stays under his chin through the rep (0.4 cm at the top, standing); his palms
# 1.5 cm further up the handle, where his hand's skin cups the top head as the default's does (check.mjs, the cup;
# measured: with our hands kept on his wrists, 2026-12-05, his palm's skin sat 2.19 cm under the head at 0.6, his own
# hand's 0.17; the default's 1.50)
at = 'export const GOBLET = { nearer: 0, lower: 0, palm: 0 };'
if at not in s: raise SystemExit(p + ": GOBLET not found")
s = s.replace(at, 'export const GOBLET = { nearer: 2.9, lower: 0.7, palm: 1.5 };', 1)
# the floor press's lying fit on his own skin (skin.mjs FLOOR_FIT; read at run time by exercises.mjs FLOOR_PRESS): he has
# less flesh under the buttocks than the default body (3.6 cm against 5.5) and more under the upper back (4.0 against
# 2.4), so the default's fit pressed his back 2.65 cm into the floor, his buttocks 0.34 and his upper arms 1.77, his head
# off it. FLOOR_SKIN: the buttocks the default's share of his flesh (45%: 1.73 cm; the default's own 2.5 pressed 65%).
# The upper back 0.78 cm since O7 (2026-12-07): the same share, 21%, of his flesh there, which O7 made 3.76 cm (on 0.6
# the re-solved fit leaned him more and his low back arched 1.00 cm, against "keep it flat", limit 1; at 0.78 it arches
# 0.93). Before O7 it was 0.6 cm (21% of his 2.9 cm), since B (2026-12-05): B flattens the skin of his upper back between the
# shoulder blades 1.1 cm nearer its bones (4.0 -> 2.9 cm of flesh) and leaves the back of his shoulders where they were,
# whose lowest skin is what the solver holds 0.3 cm into the floor for the upper arms (skin weighted to the upper arm and
# the ribcage, 12 cm from the shoulder joint). So pressing B's upper back the default's share (44%: 1.22 cm) or A's 1.67
# lowers his trunk and the solve lifts his elbows to keep the back of his shoulders at 0.3: the elbow's skin 10.0 / 12.3
# cm off the floor at the bottom (A 5.5, the default 3.8), against "lower until your upper arms rest on the floor". At
# 0.6 his upper back and the back of his shoulders both rest on the floor pressed a touch and the elbows stay where A's
# were (5.4 cm); the head came 2.77 cm into the floor on A's fit (B moved his head's back 2.5 cm out), so the neck is
# re-solved (-22.05 -> -14.73). FLOOR_FIT solved by tools/floor-fit.mjs on this tree for those, the head 0.3 and the
# upper arms 0.3, the knees at 100: re-run it when his body or the floor press's pose changes. The FLOOR_FIT set here is
# the fit before O7, which floor-fit.mjs starts from once his shoulder is put on (below), so the build gives O7's fit. FLOOR_VIEW: the close view's margin 0.035 (the default's 0.06), his chest then as large in it as the
# default's, so his triceps shows its 0.5% (check.mjs; skin.mjs FLOOR_VIEW says why)
# RDL_FIT: the Romanian deadlift's shin rod 3.5 cm at the knee to 0 at the ankle (the default's 4 to 2.5): his shin's front
# stands 1.2 cm nearer its bones than the default's from 26 to 35 cm up, so the default's rod held his dumbbells 2.1 cm off
# his shin's surface at the bottom (2.7 to its nearest vertex, check.mjs's reading; his shin's mesh is coarser). With it
# they sit 0.9-1.1 cm off the surface there, as the default's do (1.0-1.1). The rod pulls the dumbbells back, so his
# balance goes back: held at the default's com 0.4 heel to toe his shins tipped 5.1 degrees (limit 5), so his
# centre of mass is held at 0.38 (about 0.5 cm further back along his foot; com is [m], unsourced): gap -0.4 to 1.9, shin 4.7
# BOX_FIT: the box squat on his shoulders. His frame puts his shoulder joints 38.0 cm apart (the default's 34.7), so the
# default's stance (ankles 17 cm out) stood him 0.89x his shoulders apart (check.mjs 0.9-1.15), and his arms, placed from
# the frameless shoulder, bent 16 degrees at the elbow when the frame moved the shoulder out (limit 15; at the bottom,
# where the hands are furthest out). framed: the arms placed from his framed shoulders (elbow 4, as set). stance: ankles
# 17.8 cm out (0.94x), each foot turned 15 (heel-to-toe 9.2 degrees, limit 10): a wider stance alone tipped his knees
# inside the line of his feet (18.6 at 13: -1.5 cm at the bottom, limit 0.5); turned 15 they sit -0.3 cm off it
# ROW_VIEW: the row's rep camera for him, turned 13 and raised 46 (the default's 6 and 40). From the default's view his
# fuller back and working arm hid his working muscles (74% of round five's at mid-lift, limit 80) and the skeleton fitted
# inside him (girdle 1.41 lower) hid more of his supporting arm (25% at the bottom, limit 26): now 82-101% and 41-44%
# COUCH_FIT: the couch stretch's right palm 1.4 cm lower on his front thigh. With our hands kept on his wrists (2026-12-05)
# the right hand, nearer his hip, stood 1.46-1.62 cm off his thigh's skin (check.mjs, limit 1); lowered 1.4 it rests
# 0.41-0.46 off, as the left (0.38-0.41) and the default's (0.07-0.47); 1.7 sank it (0.54 at the hold)
for at, to in [('export const FLOOR_SKIN = { buttocks: 2.5, back: 1 };', 'export const FLOOR_SKIN = { buttocks: 1.73, back: 0.78 };'),
               ('export const FLOOR_FIT = { y: 14.65, lean: 2.08, neck: -11.75, ankle: 56.18, slope: 1.27 };', 'export const FLOOR_FIT = { y: 13.18, lean: 5.49, neck: -14.73, ankle: 56.37, slope: -0.01 };'),
               ('export const FLOOR_VIEW = { pad: 0.06 };', 'export const FLOOR_VIEW = { pad: 0.035 };'),
               ('export const RDL_FIT = { com: 0.4, leg: { thigh: [9.5, 4.5, 2], shank: [4, 2.5, 1] } };', 'export const RDL_FIT = { com: 0.38, leg: { thigh: [9.5, 4.5, 2], shank: [3.5, 0, 1] } };'),
               ('export const BOX_FIT = { stance: { z: 17.0, toeOut: 13 }, framed: false };', 'export const BOX_FIT = { stance: { z: 17.8, toeOut: 15 }, framed: true };'),
               ('export const ROW_VIEW = { yaw: -6, pitch: 40 };', 'export const ROW_VIEW = { yaw: -13, pitch: 46 };'),
               ('export const COUCH_FIT = { palm: { L: 0, R: 0 } };', 'export const COUCH_FIT = { palm: { L: 0, R: -1.4 } };')]:
    if at not in s: raise SystemExit(p + ": " + at + " not found")
    s = s.replace(at, to, 1)
open(p, "w").write(s)
PY
# his sculpt's definition, baked onto our skin's layout
node $R/tools/dump-body.mjs $V/person-body-fittedLean.mjs $OUT/bake
$B -b --factory-startup --disable-autoexec --python $R/tools/bake-normals.py -- $E/$WRAP $OUT/bake $OUT/bake/nm2048.npy 2048 > $OUT/var-bake.log
python3 -I $R/tools/normals-image.py $OUT/bake/nm2048.npy $V/person/skin-normals.jpg 1024 90
echo 'export const PERSON_BODY_NORMALS = "person/skin-normals.jpg";' >> $V/person-body-fittedLean.mjs
# the plain skin, and this tree always draws it (the owner's pick)
python3 -I $R/tools/plain-skin.py $V/person-body-fittedLean.mjs $V/person/skin-even.jpg $V/person/skin-plain.jpg
python3 - $V/person.mjs <<'PY'
import sys
p = sys.argv[1]; s = open(p).read(); at = 'skinPlain: "person/skin-plain.jpg", hair: "person/hair.png", brows: "person/brows.png", lashes: "person/lashes.png", eyes: "person/eyes.jpg" };\n'
if at not in s: raise SystemExit(p + ": TEXTURES not found")
open(p, "w").write(s.replace(at, at + '// the picked man (route B, stage 3a; built by options/build-scan.sh): the plain skin always\nTEXTURES.skin = TEXTURES.skinPlain;\n', 1))
PY
# his own hair pulled in towards his scalp (F): the head file rewritten
node $R/tools/thin-hair.mjs $V
# his bent upper arm, the owner's pick C (2026-12-05, options/scan-arm.html): the skin behind his shoulder gets a second
# weighting, to the shoulder blade, taken as the upper arm comes forward (all of it, 5 to 20 degrees, fading back 35 to
# 50). On scan-body before C this gives C's tree byte for byte (body.mjs, person-body-fittedLean.mjs)
node $R/tools/armpit-weights.mjs $V 1 5 20 35,50
# his bent shoulder, the owner's pick O7 (2026-12-07, options/scan-shoulder.html): where the default man stands in the
# neutral pose replaces where he stands over the shoulder, upper arm, armpit, the top of the shoulder and the shoulder
# blade beside it (behind the joint taken 2 cm further back), his rest places re-solved to it and C's second weighting
# with them; his sculpt's grooves faded flat there in the normal map; the floor press's lying fit re-solved on his new
# upper back (FLOOR_SKIN above). On scan-body before O7 (with FLOOR_SKIN's back 0.78) these give O7's tree byte for byte
# (body.mjs, person-body-fittedLean.mjs, person/skin-normals.jpg, skin.mjs). About 5 s
node $R/tools/keep-shoulder.mjs $V $R '{"H":[0,0.15],"rounds":6,"D":[8,15],"U":[18,26],"BK":2,"BKX":[-4,1]}' $OUT/shoulder-r.json
node $R/tools/dumpuv.mjs ${V:A} $OUT/shoulder-uv.json
python3 -P $R/tools/fade-normals.py $OUT/shoulder-uv.json $OUT/shoulder-r.json $V/person/skin-normals.jpg $V/person/skin-normals.jpg
node $R/tools/floor-fit.mjs $V > $OUT/floor-fit.txt
python3 - $V/skin.mjs $OUT/floor-fit.txt <<'PY'
import sys, re
p, log = sys.argv[1:3]; s = open(p).read()
fit = [l for l in open(log).read().splitlines() if l.startswith("FLOOR_FIT = ")]
if not fit: raise SystemExit(log + ": floor-fit.mjs printed no FLOOR_FIT")
s, n = re.subn(r"^export const FLOOR_FIT = \{[^\n]*\};$", lambda m: "export const " + fit[-1] + ";", s, count=1, flags=re.M)
if n != 1: raise SystemExit(p + ": FLOOR_FIT not found")
open(p, "w").write(s)
PY
(cd $V && node tools/player-files.mjs > player-files.json)
echo "built $V"
# the tree the player loads: the modules, their file list and the pictures (its README kept)
if [ -n "$DEST" ]; then
  mkdir -p $DEST
  rsync -a --delete --filter 'P README.md' --include '*.mjs' --include 'player-files.json' --include 'person/***' --exclude '*' $V/ $DEST/
  echo "copied into $DEST"
fi
