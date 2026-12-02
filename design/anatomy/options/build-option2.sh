#!/bin/zsh
# Option 2 for the owner (index.html #options-body): a copy of design/anatomy with the trunk lowered DROP cm at the shoulder
# joint and the shoulder girdle's skin lowered with it. Usage: design/anatomy/options/build-option2.sh <out dir> [DROP=2.7]
# Then serve <out dir>/.. with library.js beside design/ and open design/anatomy/tools/still.html. Takes about 10 minutes.
set -e
R=$(cd "$(dirname $0)/.." && pwd); OUT=${1:?out dir}; DROP=${2:-2.7}
V=$OUT/design/anatomy; S=$OUT
mkdir -p $V
rsync -a --delete --exclude sources --exclude .git $R/ $V/
ln -sfn $R/sources $V/sources
cd $R/sources/opensim
python3 -I $R/tools/from-opensim.py gait2392.osim arm26.osim Geometry $V/bones.mjs ../tsm/dl/TSM.osim ../tsm/dl/Geometry $V/tsm.mjs $V/allmuscles.mjs --trunk-drop=$DROP > $V/gait2392.mjs 2>/dev/null
cd $V
python3 - "$DROP" <<'PY'
import sys, re
d = float(sys.argv[1]); p = 'skeleton.mjs'; s = open(p).read()
y0, gh = 14.76, 51.91
drop = lambda y: 0 if y <= y0 else d * min(1, (y - y0) / (gh - y0))
k = 1 - d / (gh - y0)
# the hand-placed trunk points ([m] in skeleton.mjs), moved as the generator moves the trunk under them
s = s.replace('Y.xiph = Y.supra - BODY.upperTrunk;', 'Y.supra -= %.3f; Y.xiph = Y.supra - BODY.upperTrunk * %.4f;' % (drop(53.19), (53.19 - drop(53.19) - (36.12 - drop(36.12))) / 17.07), 1)
s = s.replace('Y.navel = Y.xiph - BODY.middleTrunk;', 'Y.navel = 14.57 + 0;', 1)
s = s.replace('clavicle: [5.5, 52.4, 2.3],', 'clavicle: [5.5, %.2f, 2.3],' % (52.4 - drop(52.4)), 1)
s = s.replace('scapula: [-1.0, 55.0, 17.2],', 'scapula: [-1.0, %.2f, 17.2],' % (55.0 - d), 1)
s = s.replace('export const RIBCAGE = { c: [-1.5, 36, 0], r: [10.5, 23, 13.5] };', 'export const RIBCAGE = { c: [-1.5, %.2f, 0], r: [10.5, %.2f, 13.5] };' % (36 - drop(36), 23 * k), 1)
open(p, 'w').write(s)
print('skeleton.mjs patched: supra -%.2f, xiph, clavicle -%.2f, scapula -%.2f, ribcage c -%.2f r x%.3f' % (drop(53.19), drop(52.4), d, drop(36), k))
PY
patch -s -p3 -d "$V" --forward < <(sed -n "/^--- a\/design\/anatomy\/skin.mjs/,\$p" "$R/options/option2.patch")
t0=$(date +%s)
python3 -I tools/from-bodyparts3d.py $R/sources/bodyparts3d bones.mjs > bp3d.mjs 2>$OUT/var-bp3d.log; echo "bp3d $(( $(date +%s) - t0 )) s"
python3 -I tools/from-bodyparts3d.py $R/sources/bodyparts3d bones.mjs --skin $OUT/var-skin.json > /dev/null 2>$OUT/var-skin.log; echo "skin $(( $(date +%s) - t0 )) s"
node tools/relief.mjs $OUT/var-skin.json fittedLean > relief-fittedLean.mjs 2>$OUT/var-relief.log; echo "relief $(( $(date +%s) - t0 )) s"
node tools/moves.mjs $OUT/var-skin.json fittedLean 0.5 > moves-fittedLean.mjs 2>$OUT/var-moves.log; echo "moves $(( $(date +%s) - t0 )) s"
ln -sf "$R/../../library.js" "$OUT/library.js"
