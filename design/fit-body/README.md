# The fit body (staging only)

A copy of what the player loads from `design/anatomy/`, built by `design/anatomy/options/build-frame.sh` with
MIX `{**ETHNIC, "universal-male-young-maxmuscle-averageweight": 1.0, **region(0.5, 0.15, 0.5, 0.0)}`, RELIEF 0.5 and
RELIEF_PARTS `thorax,lumbar,pelvis`: "trained", MakeHuman's young man with its muscle setting at the top and its region
muscle shapes at half (his own neck), the muscles' relief at half on the trunk only (none on the arms and legs), the
skeleton fitted inside him (shoulders lowered 3.3 cm, the frame 2.56 cm wider a side). Shown in the player with
`?body=fit` (app.js, staging only), e.g. `/staging/index.html?review=model:sarow&body=fit`. The stills and the report:
`design/anatomy/options/fit-body.html`. Not on main: regenerate rather than edit.
