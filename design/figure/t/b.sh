#!/bin/zsh
# b.sh <script.py> [args]: runs one of these scripts inside Blender, showing only its own lines
# Two lines to wait in, shared by every work folder. Whatever draws pictures needs up to 8 GB, so one at a time. The checks draw none and need 2 GB, so they have a line of their own and run beside a film (measured 2026-12-28).
Q=${FIGURE_LOCKS:-/private/tmp/claude-501}; LOCK=$Q/figure-blender.lock; mkdir -p $Q; case ${1:t} in contacts.py|measure.py|turns.py) LOCK=$Q/figure-check.lock;; esac
# The graphics cache is off: Blender 4.5 fills it from many threads at once, which can scramble a cache file's name, and then it aborts (or leaves a folder called source/kernel/... wherever it was started). Off costs no time: 6-7 s for a small render either way (2026-12-28).
export CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1
export FIG=${0:A:h:h}; mkdir -p $FIG/out $FIG/data; B=$FIG/../anatomy/sources/blender; [[ -d $B/app ]] || { echo "Blender is not at $B"; exit 1 }
BLENDER=${BLENDER:-$B/app/Blender.app/Contents/MacOS/Blender}
# A still goes before a film (2026-12-29: stills waited ten minutes and more behind one part of a film). It leaves a note with its process number; a film that sees one stops its Blender, waits for the still, and carries on where it was (resume.py keeps every finished picture), so it loses one picture and the start-up.
WANT=$Q/figure-still; ME=$Q/figure-run-$$; FILM=
[[ ( ${1:t} == joints.py && $2 == film ) || ( ${1:t} == flex.py && ( $2 == film || $2 == lesson ) ) ]] && FILM=1
trap 'rm -f $WANT-$$ $ME.pid $ME.way' EXIT; trap 'exit 130' INT TERM
[[ -n $FILM || $LOCK == *check* ]] || : > $WANT-$$
wanted() { local f; for f in $WANT-*(N); do kill -0 ${f##*-} 2>/dev/null && return 0; done; return 1 }
giveway() {      # beside a film, from the moment it has its turn: just begun, it has nothing to lose; after that it gets most of a minute at a time
  local t0
  while kill -0 $$ 2>/dev/null; do
    if [[ -s $ME.pid ]]; then
      : ${t0:=$SECONDS}
      if wanted && (( SECONDS-t0 < 6 || SECONDS-t0 > 45 )); then : > $ME.way; kill $(<$ME.pid); return; fi
    fi
    sleep 1
  done
}
run() {
  local r w
  while :; do
    rm -f $ME.pid $ME.way
    if [[ -n $FILM ]]; then while wanted; do sleep 1; done; giveway & w=$!; fi
    /usr/bin/lockf -k $LOCK /bin/sh -c 'echo $$ > "$0"; exec "$@"' $ME.pid $BLENDER -b --factory-startup --disable-autoexec --python-exit-code 3 $B/bundle/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend --python ${1:A} -- ${@:2} 2>&1 | grep -E '^(SHOT|RIG|LOG|Traceback|  File|[A-Za-z]*Error)'
    r=${pipestatus[1]}; [[ -n $w ]] && kill $w 2>/dev/null
    [[ -e $ME.way ]] || break
    echo 'LOG gave way to a still, and carries on after it'
  done
  [[ $r == 0 ]] || echo "Blender stopped with code $r"; return $r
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
