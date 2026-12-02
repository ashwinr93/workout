#!/bin/zsh
# The cause test (options/cause.html): did our fitting spoil MakeHuman's man, or is MakeHuman's man the limit?
# Builds a copy of design/anatomy in <out dir> with two more bodies beside the present one (fittedLean):
#   mhBase      MakeHuman's young man as its artists made him: its three "<ethnic>-male-young" targets at a third each
#               (MakeHuman's default mix), nothing else: no survey fit, no Leaner shape, no per-region sliders, no
#               girth shapes, no shoulder-width shape
#   mhAthletic  that man with MakeHuman's muscle slider at three-quarters (half of
#               universal-male-young-maxmuscle-averageweight): stage 6's round one "Athletic man"
# and, for those two only, a fit that does not pull him onto the OpenSim skeleton: scaled whole to our stature and stood
# on our floor (as every body is), his chest neither deepened nor moved forward, his limbs turned from MakeHuman's A-pose
# to our joints' directions about his own joints but never stretched to our bones' lengths, his feet set back on the
# floor. Neither gets the muscle relief or the skin following the muscles (relief, moves). The present body is untouched.
# Two reference bodies split our fitting in two: mhBasePulled (mhBase on our skeleton, with the present body's own fit:
# limbs stretched to our bones, the chest deepened 1.05 times and moved 2 cm forward) and fittedLeanFree (the present
# body's shape fitted freely as mhBase is, no relief). Their heads: mhBase's and the present one's.
# Usage: design/anatomy/options/build-cause.sh <out dir>; then serve <out dir> and open
# design/anatomy/tools/cause-still.html (tools/cause-shoot.mjs does it). Nothing in the real tree is changed.
set -e
R=$(cd "$(dirname $0)/.." && pwd); OUT=${1:?out dir}
V=$OUT/design/anatomy
mkdir -p $V
rsync -a --delete --exclude sources --exclude .git $R/ $V/
ln -sfn $R/sources $V/sources
ln -sf "$R/../../library.js" "$OUT/library.js"
cd $V
python3 - <<'PY'
import re
ADD = 'SHAPES.update({"mhBase": dict(ETHNIC), "mhAthletic": {**ETHNIC, "universal-male-young-maxmuscle-averageweight": 0.5}, "mhBasePulled": dict(ETHNIC), "fittedLeanFree": dict(SHAPES["fittedLean"])})\n'
def patch(p, old, new, count=1):
    s = open(p).read()
    if old not in s: raise SystemExit(p + ": not found: " + old[:60])
    open(p, 'w').write(s.replace(old, new, count))
patch('tools/from-makehuman.py', 'TARGET_DIRS = [', ADD + 'TARGET_DIRS = [')
patch('tools/person.py', 'MIX = SHAPES[shape_name]', ADD + 'MIX = SHAPES[shape_name]')
patch('person.mjs', 'fittedLean: "./person-body-fittedLean.mjs" };', 'fittedLean: "./person-body-fittedLean.mjs", mhBase: "./person-body-mhBase.mjs", mhAthletic: "./person-body-mhAthletic.mjs", mhBasePulled: "./person-body-mhBasePulled.mjs", fittedLeanFree: "./person-body-fittedLeanFree.mjs" };')
patch('person.mjs', 'const HEADS = Object.fromEntries(WOMEN.map((w) => [w, `./person-head-${w}.mjs`]));', 'const HEADS = Object.fromEntries(WOMEN.map((w) => [w, `./person-head-${w}.mjs`])); HEADS.mhBase = "./person-head-mhBase.mjs"; HEADS.mhAthletic = "./person-head-mhAthletic.mjs"; HEADS.mhBasePulled = "./person-head-mhBase.mjs";')
# skin.mjs: their own depth pair (the body moved back as today's; the chest kept as MakeHuman made it), and the free fit
patch('skin.mjs', 'export const FIT_DEPTH = { today: [-6, 1.15],', 'export const FREE = new Set(["mhBase", "mhAthletic", "fittedLeanFree"]);\nexport const FIT_DEPTH = { today: [-6, 1.15], mhBase: [-6, 1, 0], mhAthletic: [-6, 1, 0], fittedLeanFree: [-7, 1, 0], mhBasePulled: [-7, 1.05, 2],')
patch('skin.mjs', '  const FIT = {}, REPORT = { stature: STATURE, scale: SCALE, joints: {} };', '  const FIT = {}, REPORT = { stature: STATURE, scale: SCALE, joints: {}, free: {} }; let lift = 0;')
FREE = '''
    if (FREE.has(shape)) {   // the cause test: MakeHuman's own limbs, turned to our joints' directions about his own joints, never stretched
      const to = (P, dir, l) => add(P, mul(unit(dir), l));
      const hum2 = segMap(sh, el, hinge, sh, to(sh, sub(ours("forearm", side), ours("humerus", side)), len(sub(el, sh))), hinge1), el1 = apply(hum2, el);
      const fa2 = segMap(el, wr, hinge, el1, to(el1, sub(ours("hand", side), ours("forearm", side)), len(sub(wr, el))), hinge1), wr1 = apply(fa2, wr);
      const hand2 = segMap(wr, tip, sub(ix, lt), wr1, to(wr1, sub(tip1, ours("hand", side)), len(sub(tip, wr))), [0, 0, s], null);
      const vf2 = across(linear(fa2, r0)), vh2 = across(linear(hand2, r0)), tw2 = Math.atan2(dot(cross(vf2, vh2), unit(axis)), dot(vf2, vh2)) * 180 / Math.PI;
      FIT["humerus" + side] = compose(hum2, G); FIT["forearm" + side] = compose(fa2, G); FIT["hand" + side] = compose(hand2, G);
      FIT["forearm2" + side] = compose(compose(turnAbout(el1, axis, tw2 / 2), fa2), G);
      for (const f of B.influences) if (/^f\\d\\d[LR]$/.test(f) && f.endsWith(side)) FIT[f] = FIT["hand" + side];
      const kn1 = to(hip, sub(ours("tibia", side), hip), len(sub(knee, hip)));
      const fem2 = segMap(hip, knee, [1, 0, 0], hip, kn1, [1, 0, 0]);
      const an1 = to(kn1, sub(ours("foot", side), ours("tibia", side)), len(sub(ankle, knee)));
      const tib2 = segMap(knee, ankle, [1, 0, 0], kn1, an1, [1, 0, 0]);
      const ft = sub(toe, heel), oft = sub(oursLm("toe", side), oursLm("heel", side));
      const foot2 = segMap(ankle, add(ankle, ft), [0, 1, 0], an1, to(an1, oft, len(ft)), [0, 1, 0]);
      FIT["femur" + side] = compose(fem2, G); FIT["tibia" + side] = compose(tib2, G); FIT["foot" + side] = compose(foot2, G);
      lift = an1[1] - ankle[1];
      if (side === "R") REPORT.free = { upperArm: [len(sub(el, sh)), len(sub(ours("forearm", side), ours("humerus", side)))], forearm: [len(sub(wr, el)), len(sub(ours("hand", side), ours("forearm", side)))],
        hand: [len(sub(tip, wr)), len(sub(tip1, ours("hand", side)))], thigh: [len(sub(knee, hip)), len(sub(ours("tibia", side), hip))], shank: [len(sub(ankle, knee)), len(sub(ours("foot", side), ours("tibia", side)))],
        foot: [len(ft), len(oft)], lift: an1[1] - ankle[1] };
    }
'''
patch('skin.mjs', '''    FIT["femur" + side] = compose(fem, G); FIT["tibia" + side] = compose(tib, G); FIT["foot" + side] = compose(foot, G);\n''',
      '''    FIT["femur" + side] = compose(fem, G); FIT["tibia" + side] = compose(tib, G); FIT["foot" + side] = compose(foot, G);\n''' + FREE)
patch('skin.mjs', 'export function frameOf(shape) {\n', 'export function frameOf(shape) {\n  if (FREE.has(shape)) return 0;\n')
# the free fit's feet: the whole body set down (or up) by what his own legs lack (or have over) ours, so his soles are on the floor
patch('skin.mjs', '  const influences = B.influences.map((n) => {', '  if (lift) for (const k of Object.keys(FIT)) FIT[k] = compose({ L: [1, 0, 0, 0, 1, 0, 0, 0, 1], t: [0, -lift, 0] }, FIT[k]);\n  const influences = B.influences.map((n) => {')
print("patched")
PY
t0=$(date +%s)
python3 -I tools/from-makehuman.py sources/makehuman 3500 body-women.mjs > body.mjs; echo "body.mjs $(( $(date +%s) - t0 )) s"
for s in mhBase mhAthletic mhBasePulled fittedLeanFree; do
  python3 -I tools/person.py sources/makehuman $s short02 body > person-body-$s.mjs
  python3 -I tools/person.py sources/makehuman $s short02 head > person-head-$s.mjs
done
echo "people $(( $(date +%s) - t0 )) s"
# the present body's shape must come out of the regenerated body.mjs exactly as the real tree has it
node -e 'Promise.all([import(process.argv[1]), import(process.argv[2])]).then(([a, b]) => { const x = a.BODY_MESH, y = b.BODY_MESH; for (const k of ["pos", "idx", "inf", "wt"]) if (x[k] !== y[k]) throw new Error("body.mjs differs: " + k); if (JSON.stringify(x.shapes.fittedLean) !== JSON.stringify(y.shapes.fittedLean)) throw new Error("fittedLean differs"); console.log("body.mjs: the present body unchanged; shapes", Object.keys(y.shapes).join(" ")); })' $R/body.mjs $V/body.mjs
