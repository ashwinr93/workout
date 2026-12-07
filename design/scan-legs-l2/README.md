# The scan man's legs, option L2, "more defined" (staging only)

Shown with `?body=scan&legs=l2` (app.js, staging only), e.g. `/staging/index.html?review=model:boxsquat&body=scan&legs=l2`;
the page is `design/anatomy/options/scan-legs.html`. Everything is `design/scan-body` (its README says how he is
built) except three files: `person-body-fittedLean.mjs` and `body.mjs` (his rest places over the thighs, knees, shins
and calves: the whole mesh, and the reduced one the checks use) and `person/skin-normals.jpg` (his sculpt's grooves faded flat
there). `skin.mjs` is unchanged: FLOOR_FIT is kept, since tools/floor-fit.mjs --measure moves the floor press's buttocks
press from 1.73 to 1.76 (L1) or 1.77 (L2) cm, under 0.05.

L2, "more defined": the same, half as much again (amount 1.5): a deeper knee pit, a fuller calf and hamstring, a teardrop above the knee from the front; 1453 vertices of the whole mesh, 791 of the reduced one, standing places moved up to 12.0 cm.

How: for every vertex with a femur and tibia weight share (smoothstep 0.5 to 0.95), then four rounds of averaging with
the neighbours, times the amount, where the default man stands in the neutral pose, posed on this man's frame, replaces
where he stands; the feet and shoes stay his. His rest place is re-solved so that, standing, it lies there (his own
weights kept) (`design/anatomy/tools/keep-legs.mjs`, keep-shoulder.mjs with the region swapped).

Why: his lower legs were straight tubes, no knee pit and no calf in the outline, which shows at a glance in the box
squat's standing close view. The cause is the scan's own leg shape (the scan at sculpt level 3 already lacks it), not
the wrap, the refits or the skin.

Regenerate from `design/scan-body` (Node and Python with numpy and Pillow; a few seconds):

    cp -R design/scan-body design/scan-legs-l2
    node design/anatomy/tools/keep-legs.mjs design/scan-legs-l2 design/anatomy '{"L":[0.5,0.95],"rounds":4,"amount":1.5}' r.json
    node design/anatomy/tools/dumpuv.mjs $PWD/design/scan-legs-l2 uv.json
    python3 -P design/anatomy/tools/fade-normals.py uv.json r.json design/scan-legs-l2/person/skin-normals.jpg design/scan-legs-l2/person/skin-normals.jpg

Then put this README back.
