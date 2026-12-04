# The scan man, the neck's lift option "taper" (staging only)

An option for the owner (design/anatomy/options/scan-neck.html): the picked man (design/scan-body/, look F) with his
shoulder lift changed at the neck only: none of the lift next to the neck, rising to all of it at the shoulder joint (wrap-man.py `shoulderneck=0`). The shoulder corner, the arms, the
skeleton (shoulder girdle lowered 1.41 cm) and everything else of F are as in design/scan-body/. Shown with
`?body=scan&neck=taper` (app.js, staging only), e.g. `/staging/index.html?review=model:rdl&body=scan&neck=taper`.
Not on main: regenerate rather than edit:

    B=design/anatomy/sources/blender/app/Blender.app/Contents/MacOS/Blender; E=design/anatomy/sources/blender/export
    $B -b --factory-startup --disable-autoexec --python design/anatomy/tools/wrap-man.py -- $E/mh-fittedLean.json $E $E/wrap-sn0 3 feet hishead,flatgroin,shoulderlift=3.5,shoulderneck=0
    WRAP=wrap-sn0 zsh design/anatomy/options/build-scan.sh <out dir> <this folder>
