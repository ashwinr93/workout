# The scan man, option B: his upper back straightened (staging only)

The picked man (`design/scan-body/`, look F) with one change, shown with `?body=scan&back=straight` (app.js, staging only),
e.g. `/staging/index.html?review=model:rdl&body=scan&back=straight`. Option B of `design/anatomy/options/scan-back.html`,
for the owner to choose between A (F as it is), B and C. Not on main: regenerate rather than edit, in one go:

    WRAP=wrap-sb zsh design/anatomy/options/build-scan.sh <out dir> <this folder>

after making the wrap `sources/blender/export/wrap-sb` with `design/anatomy/tools/wrap-man.py`, options
`hishead,flatgroin,shoulderlift=3.5,backstraight=1.5/2/2.5` (the command in build-scan.sh's header, with that option
added). What differs from `design/scan-body/`: in the wrap's rest pose, front to back only, the skin over his shoulder
blades eased forward up to 1.5 cm, the base of his neck back 2 cm and his head back 2.5 cm, whole (with his hair, brows,
eyes and lashes). The skeleton fitted inside him is not moved, so the skull sits 2.5 cm further forward in his head than
in A. Everything his build sets in `skin.mjs` is as in A (RDL_FIT.neck 0). Every exercise draws this body.
Measured at the deadlift's bottom (options/scan-back.html): the upper back's bulge and the head's drop as the default body's.
