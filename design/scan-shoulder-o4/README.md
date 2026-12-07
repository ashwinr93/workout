# The scan man's bent shoulder, option O4 (staging only)

Shown with `?body=scan&shoulder=o4` (app.js, staging only), e.g. `/staging/index.html?review=model:gobletsquat&body=scan&shoulder=o4`;
the page is `design/anatomy/options/scan-shoulder.html`. Everything is `design/scan-body` (its README says how he is
built) except four files: `person-body-fittedLean.mjs` and `body.mjs` (his rest places at the shoulder, upper arm and
armpit, and C's second weighting re-solved to them), `person/skin-normals.jpg` (his sculpt's grooves faded flat there) and `skin.mjs` (FLOOR_FIT re-solved by
tools/floor-fit.mjs, { y: 13.18, lean: 5.48, neck: -14.69, ankle: 56.37, slope: 12.65 }, from slope -0.01: with his thinner upper arm the floor press's
upper arms stood 0.68 cm off the floor, failing "lower the dumbbells until your upper arms rest on the floor").

O4, "the whole shoulder": the default man's shoulder and upper-arm shape put on him. For every vertex within the
region (any humerus share, smoothstep 0 to 0.15, or within 8 cm of a shoulder joint fading out by 15 cm, not the neck,
head or forearm; then six rounds of averaging with the neighbours: 1614 vertices of the whole mesh, 863 of the reduced
one), where the default man stands in the neutral pose, posed on this man's broader frame, replaces where he stands;
his rest place is re-solved so that, standing, it lies there (his own weights kept). Why: the bent shoulder and upper
arm became one smooth balloon with the back and chest whenever the arm came forward; the cause is the wrap's skin shape
there (not the shading, weights or C), and the default man's shape bends real (realism audit, 2026-12-07).

Regenerate from `design/scan-body` (Node and Python with numpy and Pillow; ~10 s):

    cp -R design/scan-body design/scan-shoulder-o4
    node design/anatomy/tools/keep-shoulder.mjs design/scan-shoulder-o4 design/anatomy '{"H":[0,0.15],"rounds":6,"D":[8,15]}' r.json
    node design/anatomy/tools/dumpuv.mjs $PWD/design/scan-shoulder-o4 uv.json
    python3 -P design/anatomy/tools/fade-normals.py uv.json r.json design/scan-shoulder-o4/person/skin-normals.jpg design/scan-shoulder-o4/person/skin-normals.jpg
    node design/anatomy/tools/floor-fit.mjs design/scan-shoulder-o4    # put the printed FLOOR_FIT in its skin.mjs

Then put this README back.
