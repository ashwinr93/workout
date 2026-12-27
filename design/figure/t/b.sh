#!/bin/zsh
# One at a time, across work folders too: each needs several GB of memory, so a second one waits here for its turn.
LOCK=/private/tmp/claude-501/figure-blender.lock; mkdir -p ${LOCK:h}
# The graphics cache is off: Blender 4.5 fills it from many threads at once, which can scramble a cache file's name, and then it aborts (or leaves a folder called source/kernel/... wherever it was started). Off costs no time: 6-7 s for a small render either way (2026-12-28).
export CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1
# b.sh <script.py> [args]: runs one of these scripts inside Blender, showing only its own lines
export FIG=${0:A:h:h}; mkdir -p $FIG/out $FIG/data; B=$FIG/../anatomy/sources/blender; [[ -d $B/app ]] || { echo "Blender is not at $B"; exit 1 }
/usr/bin/lockf -k $LOCK $B/app/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec $B/bundle/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend --python ${1:A} -- ${@:2} 2>&1 | grep -E '^(SHOT|RIG|LOG|Traceback|  File|[A-Za-z]*Error)'
r=${pipestatus[1]}; [[ $r == 0 ]] || echo "Blender stopped with code $r"; exit $r
