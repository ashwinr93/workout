#!/bin/zsh
# Route B, stage 3a: the picked man, built in one go (design/muscle-visuals.md, "The picked man: plain skin, his head").
# Blender's scan-based man's shape on our mesh with his head (tools/wrap-man.py, options "hishead,flatgroin": the wrap in
# sources/blender/export/$WRAP), his sculpt's definition as a normal map (tools/bake-normals.py, tools/normals-image.py)
# and the plain skin (tools/plain-skin.py), shown with that skin always: the one tree the player loads with ?body=scan on
# staging (design/scan-body/). Nothing here touches design/anatomy itself, so the default body is unchanged.
#   zsh design/anatomy/options/build-scan.sh <out dir> [<tree to fill, e.g. a staging checkout's design/scan-body>]
# The wrap is made first, when it changes (about 20 s, 1.1 GB):
#   B=design/anatomy/sources/blender/app/Blender.app/Contents/MacOS/Blender; E=design/anatomy/sources/blender/export
#   $B -b --factory-startup --disable-autoexec --python design/anatomy/tools/wrap-man.py -- $E/mh-fittedLean.json $E $E/wrap-a 3 feet hishead,flatgroin
# Times on this Mac: the build about 11 minutes (345 MB), the bake 14 s (2.7 GB). DROP (cm, the shoulder girdle lowered to
# his shoulder joint, stage 1) and FIT (skin.mjs FIT_DEPTH for him: body shift, chest depth, chest forward) may be set.
set -e
R=$(cd "$(dirname $0)/.." && pwd); OUT=${1:?out dir}; DEST=${2:-}
WRAP=${WRAP:-wrap-a}; DROP=${DROP:-4.97}
B=$R/sources/blender/app/Blender.app/Contents/MacOS/Blender; E=$R/sources/blender/export
[ -f $E/$WRAP/blenderman-wrap.target ] || { echo "no wrap in $E/$WRAP: make it first (above)"; exit 1; }
WRAP=$WRAP FIT=${FIT:-} zsh $R/options/build-frame.sh $OUT $DROP '{**SHAPES["fittedLean"], "blenderman-wrap": 1.0}' 0
V=$OUT/design/anatomy
# his shorts on our pelvis (stage 3a, the refit; skin.mjs SHORTS.overHip): the waistband OVERHIP cm over the hip joints,
# the present body's height, not at his spine04 joint (4.3 cm lower), so the glute stays under it. Only the shorts' field
# moves: it is read at run time (the build's one use, tools/moves.mjs, is near the elbows, outside the shorts)
python3 - $V/skin.mjs ${OVERHIP:-10.81} <<'PY'
import sys
p, h = sys.argv[1], sys.argv[2]; s = open(p).read(); at = 'export const SHORTS = { hem: 0.5, overHip: null, previews: false };'
if at not in s: raise SystemExit(p + ": SHORTS not found")
open(p, "w").write(s.replace(at, 'export const SHORTS = { hem: 0.5, overHip: %s, previews: true };' % h, 1))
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
# the &hair=thin preview's hair (stage 3a, the previews; skin.mjs PREVIEW): his own hair pulled in towards his scalp
node $R/tools/thin-hair.mjs $V
(cd $V && node tools/player-files.mjs > player-files.json)
echo "built $V"
# the tree the player loads: the modules, their file list and the pictures (its README kept)
if [ -n "$DEST" ]; then
  mkdir -p $DEST
  rsync -a --delete --filter 'P README.md' --include '*.mjs' --include 'player-files.json' --include 'person/***' --exclude '*' $V/ $DEST/
  echo "copied into $DEST"
fi
