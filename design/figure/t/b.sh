#!/bin/zsh
# b.sh <script.py> [args]: runs one of these scripts inside Blender, showing only its own lines
# Two lines to wait in, shared by every work folder. Whatever draws pictures needs up to 8 GB, so one at a time. The checks draw none and need 2 GB, so they have a line of their own and run beside a film (measured 2026-12-28).
LOCK=/private/tmp/claude-501/figure-blender.lock; mkdir -p ${LOCK:h}; case ${1:t} in contacts.py|measure.py|turns.py) LOCK=${LOCK:h}/figure-check.lock;; esac
# The graphics cache is off: Blender 4.5 fills it from many threads at once, which can scramble a cache file's name, and then it aborts (or leaves a folder called source/kernel/... wherever it was started). Off costs no time: 6-7 s for a small render either way (2026-12-28).
export CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1
export FIG=${0:A:h:h}; mkdir -p $FIG/out $FIG/data; B=$FIG/../anatomy/sources/blender; [[ -d $B/app ]] || { echo "Blender is not at $B"; exit 1 }
run() {
  /usr/bin/lockf -k $LOCK $B/app/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec $B/bundle/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend --python ${1:A} -- ${@:2} 2>&1 | grep -E '^(SHOT|RIG|LOG|Traceback|  File|[A-Za-z]*Error)'
  local r=${pipestatus[1]}; [[ $r == 0 ]] || echo "Blender stopped with code $r"; return $r
}
# a film gives up its turn after every part, so a still waits minutes and not the whole film
if [[ ${1:t} == joints.py && $2 == film ]]; then
  parts=(${(f)"$(cd $FIG/t && python3 -c 'import sys; from shots import PARTS,FLEX
for x in sys.argv[1].split(","):
    f,_,p=x.partition("/")
    for q in PARTS[f]:
        if (not p or q[0]==p) and not (f in FLEX and q[0]=="work"): print(f+"/"+q[0])' $3)"})
  [[ -n $parts ]] || { echo "no such film or part: $3"; exit 1 }
  for p in $parts; do run $1 film $p || exit $?; done
else run $@; fi
