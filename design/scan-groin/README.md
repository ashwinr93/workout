# The picked man with his crotch raised (staging only, a preview)

The same man as `design/scan-body/`, built with his crotch raised 4 cm (78.2 → 82.2 cm of 173 in the wrap's rest pose,
45.2% → 47.5% of height; the default body is 48.2%), shown with `?body=scan&groin=lift` (app.js, staging only), e.g.
`/staging/index.html?review=model:gobletsquat&body=scan&groin=lift`. The other preview switches (`&hair=thin`, `&hem=up`,
`&band=low`) work here too. Not on main: regenerate rather than edit, in one go:

    B=design/anatomy/sources/blender/app/Blender.app/Contents/MacOS/Blender; E=design/anatomy/sources/blender/export
    $B -b --factory-startup --disable-autoexec --python design/anatomy/tools/wrap-man.py -- $E/mh-fittedLean.json $E $E/wrap-g 3 feet hishead,flatgroin,groinlift=4
    WRAP=wrap-g zsh design/anatomy/options/build-scan.sh <out dir> <this folder>

The lift (`wrap-man.py` option `groinlift`) is made in the rest pose after the joints are placed, so the hips, knees and
skeleton are where they are on `scan-body`; it fades out at the hip joints' height and at mid-thigh, and past 12 cm from
the middle. Against `scan-body` only `body.mjs`, `person-body-fittedLean.mjs`, `relief-fittedLean.mjs`,
`moves-fittedLean.mjs` and (by 0.5% of texels) `person/skin-normals.jpg` differ. Route B stage 3a, the previews
(`design/anatomy/options/scan-previews.html`).
