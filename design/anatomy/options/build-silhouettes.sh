#!/bin/zsh
# Step 2 of the fit body (the silhouette): more shapes in a tree built by options/build-frame.sh, each fitted to its frame
# as the frame's own body is (his chest as made, his own shoulder joint's width as the frame), for standing stills
# (tools/body-still.html?shape=<name>&relief=0&moves=0). Changes the tree in place: its from-makehuman.py and person.py
# (the shapes), body.mjs and person-body/head-<name>.mjs (regenerated), person.mjs (BODIES, HEADS), skin.mjs (FIT_DEPTH,
# frameOf). The player's look is untouched: to put a silhouette in the player, rebuild with build-frame.sh's MIX.
#   full        MakeHuman's muscle setting at the top ("universal-male-young-maxmuscle-averageweight" at 1)
#   fullRegions full, with the per-region muscle shapes (shoulders, back, arms, chest, legs) at the top, and the V-shape,
#               stomach-tone and neck shapes as round two's "built" had them (from-makehuman.py: built())
# Run again to add more (each name once).
# Usage: design/anatomy/options/build-silhouettes.sh <tree from build-frame.sh> [name 'python dict expr' ...]
set -e
OUT=${1:?tree}; shift; V=$OUT/design/anatomy
if [ $# -eq 0 ]; then set -- full '{**ETHNIC, "universal-male-young-maxmuscle-averageweight": 1.0}' fullRegions 'built(1.0)'; fi
cd $V
python3 - "$@" <<'PY'
import sys
a = sys.argv[1:]; names = a[0::2]; mixes = a[1::2]
def patch(p, old, new):
    s = open(p).read()
    if old not in s: raise SystemExit(p + ": not found: " + old[:70])
    open(p, 'w').write(s.replace(old, new, 1))
add = "".join('SHAPES["%s"] = %s\n' % (n, m) for n, m in zip(names, mixes))
for p, at in (('tools/from-makehuman.py', 'TARGET_DIRS = ['), ('tools/person.py', 'MIX = SHAPES[shape_name]')):
    patch(p, at, add + at)
patch('person.mjs', 'fittedLean: "./person-body-fittedLean.mjs"', 'fittedLean: "./person-body-fittedLean.mjs", ' + ", ".join('%s: "./person-body-%s.mjs"' % (n, n) for n in names))
patch('person.mjs', 'HEADS.fittedLean = "./person-head-fittedLean.mjs";', 'HEADS.fittedLean = "./person-head-fittedLean.mjs"; ' + " ".join('HEADS.%s = "./person-head-%s.mjs";' % (n, n) for n in names))
patch('skin.mjs', 'fitted: [-7, 1, 1], fittedLean: [-6, 1, 0],', 'fitted: [-7, 1, 1], fittedLean: [-6, 1, 0], ' + ", ".join('%s: [-6, 1, 0]' % n for n in names) + ',')
if 'if (shape === "fittedLean") {' in open('skin.mjs').read(): patch('skin.mjs', 'if (shape === "fittedLean") {', 'if (["fittedLean"].includes(shape)) {')
patch('skin.mjs', 'if (["fittedLean"', 'if (["fittedLean", %s' % ", ".join('"%s"' % n for n in names))
print("added:", ", ".join(names))
PY
python3 -I tools/from-makehuman.py sources/makehuman 3500 body-women.mjs > body.mjs
for s in "${(@)argv[1,-1]:#*[{(]*}"; do
  python3 -I tools/person.py sources/makehuman $s short02 body > person-body-$s.mjs
  python3 -I tools/person.py sources/makehuman $s short02 head > person-head-$s.mjs
done
node -e 'import(process.argv[1]).then((m) => { for (const s of process.argv.slice(2)) { const r = m.fitInfluences(undefined, undefined, s).report.joints; console.log(s, "frame", m.frameOf(s).toFixed(2), "his shoulder", r.shoulder[0].map((x) => x.toFixed(1)).join(","), "ours", r.shoulder[1].join(",")); } })' $V/skin.mjs "${(@)argv[1,-1]:#*[{(]*}"
