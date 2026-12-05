# The scan man, bent-arm option B (staging only)

A copy of `design/scan-body/` shown with `?body=scan&arm=b` (app.js, staging only), e.g.
`/staging/index.html?review=model:gobletsquat&body=scan&arm=b`; an option for the owner, not a pick (design/anatomy/options/scan-arm.html).
It differs from `design/scan-body/` in three files only:

- `body.mjs` and `person-body-fittedLean.mjs`: the skin behind his shoulder and at the back of his armpit weighted to the
  shoulder blade by all of its upper-arm weight (full), its rest place moved so he stands exactly as before (within 0.002 cm): made by
      node design/anatomy/tools/armpit-weights.mjs design/scan-arm-b 1
  run once on a fresh copy of design/scan-body/ (a second run refuses)
- `skin.mjs`: main's change that lets a shape carry its own weights (shapeOf, poseBody), and `FLOOR_FIT` re-solved on
  this tree by `node design/anatomy/tools/floor-fit.mjs design/scan-arm-b` ({ y: 13.18, lean: 5.66, neck: -15.43, ankle: 56.37, slope: 8.64 }): the skin that rested his upper arms
  on the floor now moves with the shoulder blade, so the fit lowers his upper arms at the floor press's bottom

Everything else is `design/scan-body/` (README there).
