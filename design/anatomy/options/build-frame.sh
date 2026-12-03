#!/bin/zsh
# Step 1 of the fit body (design/muscle-visuals.md, "The fit body, driven overnight"): the frame. A copy of design/anatomy
# in <out dir> where the model's body ("fittedLean", the shape every table keys on) is MakeHuman's young man as its
# artists made him (the cause test's b: his three ethnic targets at a third each, nothing else), and the skeleton is
# fitted inside him rather than he onto it:
#   - the shoulder girdle and ribs lowered DROP cm at the shoulder's centre (from-opensim.py --trunk-drop, with the
#     hand-placed trunk points in skeleton.mjs moved as option 2 moved them), to his own shoulder joint's height
#   - the frame (the collarbone, engine.mjs pose.frame) lengthened to his own shoulder joint's width: frameOf() returns
#     how far his shoulder joint, scaled to our stature, stands out past ours
#   - his chest neither deepened nor moved forward (FIT_DEPTH [dx, 1, 0])
#   - no survey fit: none of the Leaner shape's targets (so none of its wider hips and thighs)
#   - his head's pieces refitted to his own head; the look's relief RELIEF (the player's 0.5 by default; step 1 drew 0),
#     the skin following the muscles at half as now
# The arm's bones keep de Leva's lengths: Arm26's shoulder blade is scaled with the upper arm in from-opensim.py, so a
# shorter humerus would shrink the shoulder blade too; his upper arm's skin is stretched to them as before (reported).
# Usage: design/anatomy/options/build-frame.sh <out dir> [DROP=3.3] [MIX=python dict expr over ETHNIC etc.] [RELIEF=0.5] [RELIEF_PARTS=part,part,...]
# RELIEF_PARTS keeps the relief on those parts only (tools/relief-mask.mjs), e.g. thorax,lumbar,pelvis for the trunk.
# The body on staging (design/fit-body/, ?body=fit), "trained" after one pass (options/trained-pass.html): MIX
# '{**ETHNIC, "universal-male-young-maxmuscle-averageweight": 1.0, **region(0.5, 0.15, 0.5, 0.0), "torso-muscle-pectoral-incr": 0.0}',
# RELIEF 0.5, RELIEF_PARTS thorax,lumbar,pelvis
# Blender's man by route B, stage 1 (design/scan-body/, ?body=scan; options/wrapped-man.html): DROP 4.97, MIX
# '{**SHAPES["fittedLean"], "blenderman-wrap": 1.0}' (the present body's mix with the wrap on top), RELIEF 0, RELIEF_PARTS none
# Route B stage 2 (options/scan-look.html): the same with WRAP=wrap-b (our head, the groin flattened: the scan body on
# staging) or WRAP=wrap-a (his head with our face's parts), each made by tools/wrap-man.py (its options say how)
set -e
R=$(cd "$(dirname $0)/.." && pwd); OUT=${1:?out dir}; DROP=${2:-3.3}; MIX=${3:-'dict(ETHNIC)'}; RELIEF=${4:-0.5}; RELIEF_PARTS=${5:-}
V=$OUT/design/anatomy
mkdir -p $V
rsync -a --delete --exclude sources --exclude .git $R/ $V/
ln -sfn $R/sources $V/sources
ln -sf "$R/../../library.js" "$OUT/library.js"
cd $R/sources/opensim
python3 -I $R/tools/from-opensim.py gait2392.osim arm26.osim Geometry $V/bones.mjs ../tsm/dl/TSM.osim ../tsm/dl/Geometry $V/tsm.mjs $V/allmuscles.mjs --trunk-drop=$DROP > $V/gait2392.mjs 2>/dev/null
cd $V
python3 - "$DROP" "$MIX" "$RELIEF" <<'PY'
import sys
d, mix, relief = float(sys.argv[1]), sys.argv[2], sys.argv[3]
def patch(p, old, new):
    s = open(p).read()
    if old not in s: raise SystemExit(p + ": not found: " + old[:70])
    open(p, 'w').write(s.replace(old, new, 1))
# skeleton.mjs: the hand-placed trunk points moved as the generator moves the trunk under them (as build-option2.sh)
y0, gh = 14.76, 51.91
drop = lambda y: 0 if y <= y0 else d * min(1, (y - y0) / (gh - y0))
k = 1 - d / (gh - y0)
patch('skeleton.mjs', 'Y.xiph = Y.supra - BODY.upperTrunk;', 'Y.supra -= %.3f; Y.xiph = Y.supra - BODY.upperTrunk * %.4f;' % (drop(53.19), (53.19 - drop(53.19) - (36.12 - drop(36.12))) / 17.07))
patch('skeleton.mjs', 'Y.navel = Y.xiph - BODY.middleTrunk;', 'Y.navel = 14.57 + 0;')
patch('skeleton.mjs', 'clavicle: [5.5, 52.4, 2.3],', 'clavicle: [5.5, %.2f, 2.3],' % (52.4 - drop(52.4)))
patch('skeleton.mjs', 'scapula: [-1.0, 55.0, 17.2],', 'scapula: [-1.0, %.2f, 17.2],' % (55.0 - d))
patch('skeleton.mjs', 'export const RIBCAGE = { c: [-1.5, 36, 0], r: [10.5, 23, 13.5] };', 'export const RIBCAGE = { c: [-1.5, %.2f, 0], r: [10.5, %.2f, 13.5] };' % (36 - drop(36), 23 * k))
# the model's shape is MakeHuman's own man (or MIX, for step 2's silhouettes)
for p, at in (('tools/from-makehuman.py', 'TARGET_DIRS = ['), ('tools/person.py', 'MIX = SHAPES[shape_name]')):
    patch(p, at, 'SHAPES["fittedLean"] = ' + mix + '\n' + at)
# route B's wrap (tools/wrap-man.py writes sources/blender/export/wrap/blenderman-wrap.target): one more place to find a
# target; a MIX without "blenderman-wrap" finds nothing there, so every other build is as before
import os; wrap = os.environ.get("WRAP", "wrap")    # stage 2's wraps: WRAP=wrap-a (his head) or wrap-b (our head), both with the groin flattened
patch('tools/from-makehuman.py', 'src + "/../measure-more/"]', 'src + "/../measure-more/", src + "/../blender/export/%s/"]' % wrap)
patch('tools/person.py', 'src + "/../measure-more/"):', 'src + "/../measure-more/", src + "/../blender/export/%s/"):' % wrap)
# his own head's pieces
patch('person.mjs', 'const HEADS = Object.fromEntries(WOMEN.map((w) => [w, `./person-head-${w}.mjs`]));', 'const HEADS = Object.fromEntries(WOMEN.map((w) => [w, `./person-head-${w}.mjs`])); HEADS.fittedLean = "./person-head-fittedLean.mjs";')
# skin.mjs: his chest as made; his own shoulder width as the frame
import os; fit = os.environ.get("FIT") or "-6, 1, 0"    # FIT=dx,sx,tx: another fit for the body (the picked man's, options/build-scan.sh)
patch('skin.mjs', 'fitted: [-7, 1, 1], fittedLean: [-7, 1.05, 2],', 'fitted: [-7, 1, 1], fittedLean: [%s],' % fit)
patch('skin.mjs', 'export function frameOf(shape) {\n', 'export function frameOf(shape) {\n  if (shape === "fittedLean") { const S = shapeOf(shape), k = STATURE / (S.hi - S.lo); return k * S.bones["upperarm01.R"][0][2] - JOINT.humerus[2]; }\n')
# the look's relief (the skin still follows the muscles at half)
s = open('sheet.mjs').read(); n = s.count('shape: "fittedLean", relief: 0.5, moves: 0.5')
open('sheet.mjs', 'w').write(s.replace('shape: "fittedLean", relief: 0.5, moves: 0.5', 'shape: "fittedLean", relief: %s, moves: 0.5' % relief))
print('patched; looks with relief', relief + ':', n)
PY
t0=$(date +%s)
python3 -I tools/from-makehuman.py sources/makehuman 3500 body-women.mjs > body.mjs
python3 -I tools/person.py sources/makehuman fittedLean short02 body > person-body-fittedLean.mjs
python3 -I tools/person.py sources/makehuman fittedLean short02 head > person-head-fittedLean.mjs
echo "body $(( $(date +%s) - t0 )) s"
python3 -I tools/from-bodyparts3d.py $R/sources/bodyparts3d bones.mjs > bp3d.mjs 2>$OUT/var-bp3d.log; echo "bp3d $(( $(date +%s) - t0 )) s"
python3 -I tools/from-bodyparts3d.py $R/sources/bodyparts3d bones.mjs --skin $OUT/var-skin.json > /dev/null 2>$OUT/var-skin.log; echo "skin $(( $(date +%s) - t0 )) s"
node tools/relief.mjs $OUT/var-skin.json fittedLean > relief-fittedLean.mjs 2>$OUT/var-relief.log; echo "relief $(( $(date +%s) - t0 )) s"
if [ -n "$RELIEF_PARTS" ]; then node tools/relief-mask.mjs relief-fittedLean.mjs person-body-fittedLean.mjs body.mjs $RELIEF_PARTS > $OUT/relief-masked.mjs && mv $OUT/relief-masked.mjs relief-fittedLean.mjs; fi
node tools/moves.mjs $OUT/var-skin.json fittedLean 0.5 > moves-fittedLean.mjs 2>$OUT/var-moves.log; echo "moves $(( $(date +%s) - t0 )) s"
node -e 'import(process.argv[1]).then((m) => { const r = m.fitInfluences(undefined, undefined, "fittedLean").report; console.log("frame (cm a side):", m.frameOf("fittedLean").toFixed(2)); console.log(JSON.stringify(r.joints?.R ?? r.joints)); })' $V/skin.mjs
