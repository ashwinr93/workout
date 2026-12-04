# The picked man with his shoulders squared (staging only, a preview)

The same man as `design/scan-body/`, built with his shoulder corners and arms raised 3.5 cm in the wrap's rest pose and
our skeleton's trunk drop cut from 4.97 to 1.41 cm, so our shoulder bones sit where the raised skin is. Shown with
`?body=scan&shoulders=lift` (app.js, staging only), e.g. `/staging/index.html?review=model:gobletsquat&body=scan&shoulders=lift`.
The other preview switches (`&hair=thin`, `&hem=up`, `&band=low`) work here too; `&groin=lift` does not combine with it
(this tree wins). Not on main: regenerate rather than edit, in one go:

    B=design/anatomy/sources/blender/app/Blender.app/Contents/MacOS/Blender; E=design/anatomy/sources/blender/export
    $B -b --factory-startup --disable-autoexec --python design/anatomy/tools/wrap-man.py -- $E/mh-fittedLean.json $E $E/wrap-s 3 feet hishead,flatgroin,shoulderlift=3.5
    WRAP=wrap-s DROP=1.41 zsh design/anatomy/options/build-scan.sh <out dir> <this folder>

The lift (`wrap-man.py` option `shoulderlift`) is made in the rest pose after the joints are placed: each point rises by
the larger of how much it belongs to the arm (MakeHuman's weights; the arm and its joints rise whole) and a corner field,
full from the shoulder joint outward and from its height up, fading to nothing at the neck's side, 8 cm below the joint
(the armpit, chest and back) and above the neck's base. DROP 1.41 puts our shoulder joint where his lifted one lands
(4.97 less 3.5 cm at the tree's scale, 1.027). Route B stage 3a, the shoulders (`design/anatomy/options/scan-shoulders.html`).
