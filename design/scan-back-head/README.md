# The scan man, option C: his head drawn back at the deadlift's hinge (staging only)

The picked man (`design/scan-body/`, look F) with one change, shown with `?body=scan&back=head` (app.js, staging only),
e.g. `/staging/index.html?review=model:rdl&body=scan&back=head`. Option C of `design/anatomy/options/scan-back.html`, for
the owner to choose between A (F as it is), B and C. Not on main: regenerate rather than edit, in one go:

    RDLNECK=12 zsh design/anatomy/options/build-scan.sh <out dir> <this folder>

(or copy `design/scan-body/` and set `neck: 12` in its `skin.mjs` RDL_FIT, with main's `exercises.mjs`). What differs
from `design/scan-body/`: `skin.mjs` RDL_FIT.neck 12 and `exercises.mjs`'s Romanian deadlift reading it: as his trunk
leans, his lower neck extends and his head bends forward on it by the same, up to 12 degrees when the trunk is level, so
the head keeps the ribcage's line and moves back along the trunk (a chin tuck). His body, his other exercises and his
standing deadlift set-up are A's exactly.
