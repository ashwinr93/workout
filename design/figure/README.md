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
- **Not raw meat (same day, later):** no dark outline; neighbouring muscles share one swell, so there is no lump where the hip flexors meet the quads; the edges and the tendon ends fade into the body (pale, ragged tips read as skinned flesh); less shine. Three shades in `page/red-options.jpg` (`RED=soft|muted|deep`): clear red is used, because viewers called it "highlight" or "alarm" and it stands out best; the quieter one read as sunburn, the deeper one as meat.
- If this goes into the app, its green muscle map has to change to match.

**The films (2026-12-27, second round).** `page/bridge.mp4`, `couch-stretch.mp4`, `deadlift-reveal.mp4`, and `row-bones.mp4` (proof of the arm bones); the first round against this one, at phone size, in `page/before-after-*.jpg`. New exercises are posed in `t/moves.py`; the app's old data has only four.

Each film goes: how to do it, with how far to go; the main muscles, named; then, only where the rule below says so, the bones.

- **What the picture shows, and what is left to the coach.** Shown: where the feet and weight go, how many weights, the end point (a dashed line or a named place), how to get into the couch stretch in four numbered steps, the mistake and its fix. Left to the coach's voice: sets, reps, how long to hold, breathing, how heavy, the towel under the dumbbell, pressing through the feet, changing sides, getting out of a stretch, and holding on to something while getting into it. Every viewer asked for some of these.
- **Bones only where they help:** use them when the main mistake is in the back or a joint *and* a line on the body can't show it. Then show the mistake first and the fix straight after, in the same pose: "Don't round here" and "Don't arch here" meant little to viewers who couldn't see what rounding or arching looks like.
  - Deadlift: yes (back rounded, then flat). Couch stretch: yes (back arched, then tailbone tucked under), on trial and from close up: at whole-body size viewers could barely see the pelvis tip (see Still weak). How to tuck is the exercise's own Focus, "Squeeze this glute", with an arrow; "tuck your tailbone" alone left them asking how.
  - Bridge: no; the shoulder, hip and knee line says when to stop, which is also the fix for arching.
  - Row: no by the rule (its mistakes, twisting and swinging, show from outside). Its bones film exists to prove the arm, shoulder and rib bones.
- **A label must be true of the pose on screen**, and says what to do in the exercise's own words where they fit. `t/measure.py` prints the numbers: bridge at the top, shoulder to hip to knee 178 degrees; deadlift at the bottom, knees bent 22 degrees, weights 41% of the way down the shin, the lower back within 2 degrees of its standing shape; couch stretch, front knee within 1 cm of the ankle on stepping forward (7 cm past it once risen), pelvis from 15 degrees forward to 6 back.
- **A true label can still look false.** The deadlift's spine kept its standing shape exactly, yet viewers saw a rounded back, because the shoulders hung forward. The shoulders are now drawn back and down and the chest a little open, as `library.js` says. The first view is turned to 52 degrees from the front, since seen more head-on even a flat back looks humped. Its knees bent 38 degrees in the old data, too much for "slightly bent"; now 22, with his weight still over mid-foot.
- `t/contacts.py` checks that everything that should rest on something does, and that the deadlift's weights stay within 3 cm of the legs without sinking in. Run it and `measure.py` after any pose change.
- A bent knee is wrapped round its joint (`deform` in `t/moves.py`): plain skinning pulled the front of a fully bent knee in behind the joint.
- **Joints** (`t/joints.py`): BodyParts3D's real spine, ribs, breastbone, pelvis, thigh, shin, kneecap, collarbone, shoulder blade and arm bones to the wrist, on the near side; all were already on disk. In the row the ribs are dimmed so the shoulder blade can be picked out.
  - The kneecap turns two thirds as far as the knee bends, held by a tendon of fixed length. The two-thirds figure is from a published study (PMC3728417) of which only the search extract could be read. Its exact path is still approximate.
  - The shoulder blade slides round the ribs to follow the shoulder; approximate, not from a measured path.
  - Fibre directions are unchanged and approximate: no readable source gave a usable figure.
- Pointers have a dark edge, or they vanish on pale bone.
- **Run:** the parts of each film are listed in `t/shots.py`, the cuts, words and timing in `t/reveal.py` (`FILMS`).
  - a quick draft: `STEPS=5 SPP=12 PX=565 t/b.sh t/joints.py film bridge`; the real thing: `PX=904 t/b.sh t/joints.py film bridge` (or one part, `couch/in`), a few seconds a picture
  - then `python3 t/reveal.py bridge page/bridge.mp4`, or single moments: `python3 t/reveal.py bridge <folder> 1,4.5`
  - a still: `t/b.sh t/joints.py deadlift/rep:1:real+bone`; camera angles: `t/angles.py`

`page/` is the comparison page shown to the owner.

**Viewers** are fresh AI agents told nothing about the films and shown stills at 304×280. They are stand-ins, not real people, and they saw stills, not movement.

**Muscles that contract (trial on the deadlift, 2026-12-27; not picked yet).** The owner asked "do you think the muscle fibres are contracting and relaxing properly in our model?" They weren't: a fixed swell stuck to the skin.

- `t/lengths.mjs` takes the lengths from the project's published leg model (Delp's paths, `../anatomy`), turned to this film's softer knees: hamstrings' flesh 20-26% shorter standing than at the bottom, glutes 24%. `t/flex.py` draws them: the fibres slide and stretch by that much (less what the skin already stretches), and the muscle thins and thickens to keep its volume.
- **The thickness is drawn 3 times true** (`GAIN`): true to life it is about 5 mm on the thigh, invisible on a phone. Even at 3 times it is subtle; the arrow and the words carry the meaning.
- The glutes' fibres now run at Delp's angles (44 to 68 degrees below level); before, too flat.
- The arrow's length follows the hamstring's. Headings say "working" both ways: "Down: muscles lengthen" made a cold viewer think they were resting.
- Run: `node t/lengths.mjs`; `PX=904 t/b.sh t/flex.py film`; `python3 t/flexcut.py work page/deadlift-work.mp4`; `... compare page/deadlift-compare.mp4` (today's look beside it).

**Still weak:**

- The couch stretch's arched and tucked backs still look nearly alike to viewers in stills, even close up; the pelvis moves about 30 degrees, and more would be untrue. The bones stay there only until a real person has watched the film move; if they can't see it either, drop them and leave the tuck to the coach.
- Getting into the couch stretch looks like a balance risk. The exercise's text doesn't mention holding on to anything while the foot goes up.
- With the camera turned to show a flat back, the deadlift's two dumbbells overlap more; the words "A dumbbell in each hand" carry it.
- The bridge's glutes: seen from the side they are a small patch low on the hip, and some still call it a sore. The dumbbell is seen end-on, and can look as if it sits on the belly.
- The muscle names (glutes, hamstrings, quads, hip flexors, lats) are jargon to a beginner. They stay, by the owner's rule on real muscle names; the coach can say where they are.
- Red means "working" in one film and "stretching" in another; only the heading says which.
- In the row, at the top, the dumbbell overlaps the hand on the bench.
- From behind, the deadlift's red can look like shorts, in any shade.

**Not done:** the other exercises; the left arm, hand, foot and skull bones; playing in the app or on the TV. The woman's body hasn't been tried on the new poses. The lower back is a drawn strip (the real muscle lies under a sheath). BodyParts3D's files are share-alike (CC BY-SA 2.1 JP): credit and label anything made from them, and settle the credit before any release.
