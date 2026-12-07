# The scan man's bent shoulder, option O7 (staging only)

Shown with `?body=scan&shoulder=o7` (app.js, staging only), e.g. `/staging/index.html?review=model:gobletsquat&body=scan&shoulder=o7`;
the page is `design/anatomy/options/scan-shoulder.html`. Everything is `design/scan-body` (its README says how he is
built) except four files: `person-body-fittedLean.mjs` and `body.mjs` (his rest places at the shoulder, upper arm,
armpit, the top of the shoulder and the shoulder blade beside it, and C's second weighting re-solved to them),
`person/skin-normals.jpg` (his sculpt's grooves faded flat there) and `skin.mjs`: FLOOR_SKIN's upper back 0.78 cm (was
0.6) and FLOOR_FIT re-solved for it by tools/floor-fit.mjs, { y: 13.18, lean: 5.49, neck: -14.73, ankle: 56.37,
slope: -0.01 } to { y: 13.2, lean: 6.44, neck: -18.51, ankle: 56.37, slope: 14.8 }. Why: his upper back now stands
further back, so on B's fit it pressed 1.56 cm into the floor and the upper arms stood 0.03 cm off it (failing "lower
the dumbbells until your upper arms rest on the floor"). FLOOR_SKIN is the same share of his flesh on every body: B's
and O4's 0.6 cm is 21% of the 2.9 cm under his upper back; O7 has 3.76 cm there, and 21% is 0.78. Solved for B's 0.6
instead, the fit leans him more (lean 6.67) and his low back arches 1.00 cm, failing "keep it flat" (limit 1); at 0.78
it arches 0.93. Either way his head lies a little more tipped back than O4's (neck -18.5 against -14.7).

O7, "the whole shoulder with a cap": option O6 with the back taken 2 cm back. For every vertex within the region (any
humerus share, smoothstep 0 to 0.15; or within 8 cm of a shoulder joint fading out by 15 cm; or within 18 cm fading
out by 26 cm over the top of the shoulder and the upper back beside it, not the chest in front of and below the joint;
never the neck, head or forearm; then six rounds of averaging with the neighbours: 1844 vertices of the whole mesh,
951 of the reduced one), where the default man stands in the neutral pose, posed on this man's broader frame, replaces
where he stands; behind the shoulder joint (fading in from 4 cm in front of it to 1 cm behind) that place is taken 2 cm
further back with the vertex's trunk weight share (thorax, neck, clavicles, shoulder blades), since the default man's
skin is fitted about 2 cm further forward over the back's muscles than his (skin.mjs FIT_DEPTH). His rest place is
re-solved so that, standing, it lies there (his own weights kept). The region's back stands up to 0.85 cm further back
than his own most posterior point, so the rest places' quantizing box is widened (both files).

Why: O4's shoulder top stayed one rounded mass. O6's wider region gave a deltoid cap below a straight slope from the
neck, as the default man's, but put the row's rhomboids and middle trapezius outside the skin (muscle-fit 52% and 42%):
that is the default man's own fit offset (he has the rhomboids 55% outside his skin). The 2 cm keeps them under it.

Regenerate from `design/scan-body` (Node and Python with numpy and Pillow; ~10 s):

    cp -R design/scan-body design/scan-shoulder-o7
    node design/anatomy/tools/keep-shoulder.mjs design/scan-shoulder-o7 design/anatomy '{"H":[0,0.15],"rounds":6,"D":[8,15],"U":[18,26],"BK":2,"BKX":[-4,1]}' r.json
    node design/anatomy/tools/dumpuv.mjs $PWD/design/scan-shoulder-o7 uv.json
    python3 -P design/anatomy/tools/fade-normals.py uv.json r.json design/scan-shoulder-o7/person/skin-normals.jpg design/scan-shoulder-o7/person/skin-normals.jpg
    # in its skin.mjs set FLOOR_SKIN = { buttocks: 1.73, back: 0.78 }, then
    node design/anatomy/tools/floor-fit.mjs design/scan-shoulder-o7    # put the printed FLOOR_FIT in its skin.mjs

Then put this README back.
