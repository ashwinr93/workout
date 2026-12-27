# The studio figure (trial, 2026-12-27; the owner has not picked it yet)

A review of the 3D body asked for by the owner ("i still feel the body looks weird"). Instead of drawing a coarse body live on the phone, this films a detailed one offline in Blender and would play in the app as a short muted video.

- **Body:** Blender Studio's realistic man (CC0, already in `../anatomy/sources/blender/bundle/`), never bent to fit a skeleton. The realistic woman is the same mesh point for point, so his rig, muscle map and poses carry over (`BODY=woman`).
- **Poses:** joint rotations from the existing exercises (`data/frames.json`, written by `t/export.mjs` from staging's `design/scan-body`; rerunning it needs that folder's path). Hands, weights, bench and feet are placed in `t/pose.py`.
- **Muscles:** `t/reg.py` lays his surface over BodyParts3D's own skin; `t/labels.py` reads which muscle lies under each point (45 groups); `t/fields.py` smooths the outlines and works out the fibre direction (approximate, by rule per muscle, not measured).

Run one Blender at a time (copies started together clash over the graphics cache). In order, each under a minute: `t/b.sh t/reg.py`, `t/b.sh t/labels.py`, `python3 t/fields.py`, `BODY=woman t/b.sh t/w2m.py`. Then:

- a still: `t/b.sh t/render.py g:0,r:6,sf:40` → `out/` (view:step; views in `CAMS`; `PX=1130` for full size, `LOOK=skin`, `BODY=woman`)
- a rep: `PX=1130 t/b.sh t/render.py film,g,0,40,61,0,1`, then `python3 t/film.py out/film-m-g page/squat.mp4`

**Colours (owner, 2026-12-27; awaiting their pick).** First the pale body was "almost the same colour as the background"; then, with a grey body on near-black, "the bench itself is similar to background now ... think of this from scratch". The rule that came out of it: **backdrop, body, kit and working muscles all touch each other, so each needs its own level or colour, and a change to one is checked against all the others.** Greys alone give only three levels.

- Three schemes in `t/tones.py` (`SCH`), shown in `page/scheme-options.jpg` and, at the phone panel's real 450×280, in a bright room and colour-blind, in `page/scheme-conditions.jpg`: `navy` on `night` (recommended), `mid` on `mid`, `pale` on `pale`.
- (Replaced, see below.) Main muscles solid, helpers striped, as on the app's muscle map: two solid greens either blurred together or made the helpers louder than the main muscles.
- Everything a person holds, sits, lies or stands on is one colour (weights, bench, mat, band, bar); checked so far on dumbbells, a bench and a mat.
- `t/tonecheck.py` measures the difference along every line where two things meet, also washed out as on a TV in a bright room and for red-green colour blindness. The two pairs the owner called out scored 14 and 18; the new schemes' outlines and kit score 23 or more (median, as is), except the kit against the body in `navy` (19), where the colour differs too.
- Run: `t/b.sh t/tones.py g:0,r:6,sf:40,s:40 mid,navy,pale`, `python3 t/tonecheck.py g,r,sf,s mid=mid,navy=night,pale=pale`; a rep: `t/b.sh t/tones.py film s,navy,0,40,61`, then `TONE=night python3 t/film.py …`.

**How a working muscle is shown (owner, 2026-12-27; awaiting their pick).** On the flat green and stripes: "it feels unnatural ... would a new user know what the stripes and other colour mean? are we losing out on the muscle detail". What replaced them (`t/tissue.py`):

- The rest of the body stays a plain grey figure; only the working muscles come out as real muscle: raised, with fibres along their length and pale tendons. `t/form.py` (run once, after `fields.py`) works out how far each point is from its muscle's edge, along which fibre, and where tendon begins (tendon lengths set by eye).
- Main muscles only. Helpers, striped or faded, were read as sleeves, sunburn or a glitch; they are better named in words.
- Names on the picture (`t/names.py`), so no colour needs explaining; in the app they would be real text over the film, placed from `out/anchors-<view>.json`.
- First rep plain (how to move), then the muscles appear with their names (what it works): `t/reveal.py`.
- Three looks in `page/muscle-options.jpg`: real muscle red (recommended), the same in green, a warm glow. Weights are a lighter blue than the bench, since the two merged.
- Read cold by an AI playing a beginner (one viewer a picture, not real people): stripes 5/10 sure of their meaning; red alone 7-8, with "pain or danger" as another guess; red with names 9/10, "clear without a legend". Still open: "Lats" means nothing to a beginner, and red looks "a bit anatomy-class or raw-meat".
- Run: `t/b.sh t/tissue.py r:6,g:0,s:40 real,green,warm`; `t/b.sh t/tissue.py anchors r,6,40,41`; `t/b.sh t/tissue.py film r,real,6,40,41` and again with `plain`; `python3 t/reveal.py page/deadlift-reveal.mp4`.

`page/` is the comparison page shown to the owner.

`t/hard.py` is a stress test: arms overhead and a fully bent knee. The skin holds in both; the kneeling pose itself is rough.

**Not done:** bones and joints, other exercises, floor work, playing in the app or on the TV. The lower back is a drawn strip (the real muscle lies under a sheath). BodyParts3D's files are share-alike (CC BY-SA 2.1 JP): credit and label anything made from them.
