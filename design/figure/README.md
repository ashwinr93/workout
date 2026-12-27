# The studio figure (trial, 2026-12-27; look picked by the owner, not in the app yet)

A review of the 3D body asked for by the owner ("i still feel the body looks weird"). Instead of drawing a coarse body live on the phone, this films a detailed one offline in Blender and would play in the app as a short muted video.

- **Body:** Blender Studio's realistic man (CC0, already in `../anatomy/sources/blender/bundle/`), never bent to fit a skeleton. The realistic woman is the same mesh point for point, so his rig, muscle map and poses carry over (`BODY=woman`).
- **Poses:** joint rotations from the existing exercises (`data/frames.json`, written by `t/export.mjs` from staging's `design/scan-body`; rerunning it needs that folder's path). Hands, weights, bench and feet are placed in `t/pose.py`.
- **Muscles:** `t/reg.py` lays his surface over BodyParts3D's own skin; `t/labels.py` reads which muscle lies under each point (45 groups); `t/fields.py` smooths the outlines and works out the fibre direction (approximate, by rule per muscle, not measured).

Run one Blender at a time (copies started together clash over the graphics cache). In order, each under a minute: `t/b.sh t/reg.py`, `t/b.sh t/labels.py`, `python3 t/fields.py`, `BODY=woman t/b.sh t/w2m.py`. Then:

- a still: `t/b.sh t/render.py g:0,r:6,sf:40` → `out/` (view:step; views in `CAMS`; `PX=1130` for full size, `LOOK=skin`, `BODY=woman`)
- a rep: `PX=1130 t/b.sh t/render.py film,g,0,40,61,0,1`, then `python3 t/film.py out/film-m-g page/squat.mp4`

**Colours (owner, 2026-12-27; the films since use `navy` on `night`).** First the pale body was "almost the same colour as the background"; then, with a grey body on near-black, "the bench itself is similar to background now ... think of this from scratch". The rule that came out of it: **backdrop, body, kit and working muscles all touch each other, so each needs its own level or colour, and a change to one is checked against all the others.** Greys alone give only three levels.

- Three schemes in `t/tones.py` (`SCH`), shown in `page/scheme-options.jpg` and, at the phone panel's real 450×280, in a bright room and colour-blind, in `page/scheme-conditions.jpg`: `navy` on `night` (recommended), `mid` on `mid`, `pale` on `pale`.
- Everything a person holds, sits, lies or stands on is one colour (weights, bench, mat, band, bar); checked so far on dumbbells, a bench and a mat.
- `t/tonecheck.py` measures the difference along every line where two things meet, also washed out as on a TV in a bright room and for red-green colour blindness. The two pairs the owner called out scored 14 and 18; the new schemes' outlines and kit score 23 or more (median, as is), except the kit against the body in `navy` (19), where the colour differs too.
- Run: `t/b.sh t/tones.py g:0,r:6,sf:40,s:40 mid,navy,pale`, `python3 t/tonecheck.py g,r,sf,s mid=mid,navy=night,pale=pale`; a rep: `t/b.sh t/tones.py film s,navy,0,40,61`, then `TONE=night python3 t/film.py …`.

**How a working muscle is shown (owner, 2026-12-27: "Go with red").** Flat green and stripes came first: "it feels unnatural ... would a new user know what the stripes and other colour mean? are we losing out on the muscle detail". Picked over the same muscle in green and a warm glow (`page/muscle-options.jpg`):

- The body stays a plain grey figure; only the main working muscles come out as real muscle, in red: raised, with fibres and pale tendons (`t/tissue.py`). `t/form.py` (run once, after `fields.py`) works out how far each point is from its muscle's edge, along which fibre, and where tendon begins (tendon lengths set by eye).
- Helpers aren't drawn: striped or faded, they read as sleeves, sunburn or a glitch. Name them in words.
- Names on the picture (`t/names.py`), so no colour needs explaining. In the app they'd be real text over the film, placed from `out/anchors-<view>.json`.
- Weights are a lighter blue than what you lie or sit on, since the two merged.
- If this goes into the app, its green muscle map has to change to match.

**The hard cases (2026-12-27).** Two exercises posed from scratch in `t/moves.py`, since the old data has only four:

- the dumbbell glute bridge (floor) and the couch stretch (knee bent about 140 degrees). `t/contacts.py` checks that head, back, hips, feet, knee and cushion rest where they should all through the rep.
- A bent knee is wrapped round its joint (`deform` in `t/moves.py`): plain skinning pulled the front of a fully bent knee in behind the joint.
- **Joints** (`t/joints.py`): BodyParts3D's real spine, pelvis, thigh, shin and kneecap, fitted to his joints and moving with the pose, seen through the body on the near side. The kneecap's path is approximate; there are no ribs, arms, feet or skull bones.
- Each film is three reps: plain (how to move), muscles named, then the bones with what to do (`t/reveal.py`, words and timing in `SHOW`).
- **A label must be true of the pose on screen**, and says what to do, in the words of the exercise's own text where they fit. Measured: the deadlift's back keeps its shape exactly (but a cold viewer saw the spine's natural curve and thought they might round, so it says "Don't round here"); the bridge's lower back flattens about 9 degrees on the way up, so it says "Don't arch here", not "stays steady"; the couch stretch's pelvis tips from 15 degrees forward to 6 back, so "Tailbone tucks under". "Hip opens" meant nothing to a cold viewer and went.
- Pointers have a dark edge, or they vanish on pale bone.
- Run: `t/b.sh t/contacts.py`; a still `t/b.sh t/joints.py b:0,b:40`; a film `PX=904 t/b.sh t/joints.py film b,0,40,41` (about 10 s a step), then `python3 t/reveal.py b page/bridge.mp4`. Views: `b` bridge, `c` couch stretch, `r` deadlift, `s` row, `g` squat; `SPP=12` for a quick draft.

`page/` is the comparison page shown to the owner.

**Still weak, from cold viewers (AI stand-ins, not real people):** from the bridge's side view the glutes read as the side of the waist; the head-side hands and dumbbell look tangled; the first rep has no words, so how far to go and how to get in must come from the coach; some still find red meat-like.

**Not done:** the other exercises, arm and shoulder bones, playing in the app or on the TV. The lower back is a drawn strip (the real muscle lies under a sheath). BodyParts3D's files are share-alike (CC BY-SA 2.1 JP): credit and label anything made from them.
