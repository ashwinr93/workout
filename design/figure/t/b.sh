#!/bin/zsh
# One at a time: copies started together clash over the graphics cache and one of them aborts.
# b.sh <script.py> [args]: runs one of these scripts inside Blender, showing only its own lines
export FIG=${0:A:h:h}; mkdir -p $FIG/out $FIG/data; B=$FIG/../anatomy/sources/blender; [[ -d $B/app ]] || { echo "Blender is not at $B"; exit 1 }
$B/app/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec $B/bundle/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend --python ${1:A} -- ${@:2} 2>&1 | grep -E '^(SHOT|RIG|LOG|Traceback|  File|[A-Za-z]*Error)'
r=${pipestatus[1]}; [[ $r == 0 ]] || echo "Blender stopped with code $r"; exit $r
