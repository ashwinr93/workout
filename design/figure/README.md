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

- **What the picture shows, and what is left to the coach.** Shown: where the feet and weight go, how many weights, the end point (a dashed line or a named place), how to get into the couch stretch in four numbered steps, and out of it again, the mistake and its fix. Left to the coach's voice: sets, reps, how long to hold, breathing, how heavy, the towel under the dumbbell, pressing through the feet, and changing sides. Every viewer asked for some of these.
- **Bones only where they help:** use them when the main mistake is in the back or a joint *and* a line on the body can't show it. Then show the mistake first and the fix straight after, in the same pose: "Don't round here" and "Don't arch here" meant little to viewers who couldn't see what rounding or arching looks like.
  - Deadlift: yes (back rounded, then flat). Couch stretch: yes (back arched, then tailbone tucked), close up and side on, **with a dashed line for the hips** that tips and levels. The bones alone looked the same in both to every viewer; with the line all five saw the difference. The line is drawn 5.7 degrees off the pelvis's own level, which is how a pelvis slopes when he stands, so "Hips level" is true of it. How to tuck is the exercise's own Focus, "Squeeze this glute", with an arrow; "tuck your tailbone" alone left them asking how.
  - Bridge: yes, since 2026-12-27 (it was no): its mistake is arching the lower back to push higher, which the body's outline hides. The shoulder, hip and knee line does the teaching: it stays straight from shoulder to knee while the hips rise 7 cm above it (lower back arched 24 degrees more than in the right position) and come back down to it in the fix, "lower to the line", with the exercise's own Focus, "Squeeze your glutes". Pose: `toohigh` in `t/moves.py`. A line that bent along with the body hid the mistake: fresh viewers scored spotting it 3 out of 10, and 8 once the line stayed straight with the gap marked. The weight is over the hip joints, but half the viewers take it for the stomach, so the film says "Hold it on your hips" at the top.
  - Row: no by the rule (its mistakes, twisting and swinging, show from outside). Its bones film exists to prove the arm, shoulder and rib bones.
- **A label must be true of the pose on screen**, and says what to do in the exercise's own words where they fit. `t/measure.py` prints the numbers: bridge at the top, shoulder to hip to knee 177 degrees; deadlift at the bottom, knees bent 26 degrees, weights 47% of the way down the shin (22 and 34% in `page/deadlift-reveal.mp4`, made before it was deepened), the lower back within 2 degrees of its standing shape; couch stretch, front knee within 1 cm of the ankle on stepping forward (7 cm past it once risen), pelvis from 15 degrees forward to 6 back.
- **A true label can still look false.** The deadlift's spine kept its standing shape exactly, yet viewers saw a rounded back, because the shoulders hung forward. The shoulders are now drawn back and down and the chest a little open, as `library.js` says. It is taught from the side (106 degrees), since from the front the hips can't be seen going back and even a flat back looks humped; the film opens from the front for a moment, to show two dumbbells. Its knees bent 38 degrees in the old data, too much for "slightly bent"; now 26, with his weight still over mid-foot.
- `t/contacts.py` checks that everything that should rest on something does, and that the deadlift's weights stay within 3 cm of the legs without sinking in. Run it and `measure.py` after any pose change.
- A bent knee is wrapped round its joint (`deform` in `t/moves.py`): plain skinning pulled the front of a fully bent knee in behind the joint.
- **Joints** (`t/joints.py`): BodyParts3D's real spine, ribs, breastbone, pelvis, thigh, shin, kneecap, collarbone, shoulder blade and arm bones to the wrist, on the near side; all were already on disk. In the row the ribs are dimmed so the shoulder blade can be picked out.
  - The kneecap turns two thirds as far as the knee bends, held by a tendon of fixed length. The two-thirds figure is from a published study (PMC3728417) of which only the search extract could be read. Its exact path is still approximate.
  - The shoulder blade slides round the ribs to follow the shoulder; approximate, not from a measured path.
  - Fibre directions are unchanged and approximate: no readable source gave a usable figure.
- **A heading changes only once the body has got there.** "This: back flat" over a back still unrolling was read as the mistake.
- The couch stretch is entered holding a chair, which is also in the exercise's own text now (`library.js`, source in `docs/sources.md`); the hand lets go only once the front foot has stepped forward and is planted.
- On one leg his weight sits over the standing foot (hips 8 cm across, chest tipped a little to the chair): dead centre looked fine in a still but left the rail out of his reach, so the hand hovered. `contacts.py` now fails if the rail is out of reach, a finger is 1 cm into the wood, or the free hand touches the thigh.
- The couch stretch opens stood on both feet, the foot going up behind on to the sofa (`couchup` in `t/moves.py`), and ends with the way out: the way in backwards, the chair held before anything else moves. **The way out is our own reasoning, not a sourced instruction:** of eight pages read (2026-12-27), only one mentions it, saying just "ease out of the stretch and swap sides" (Fitness Volt, P. Dale, "PT", probably a personal trainer). So it is not in the exercise's text, and needs a source or the owner's yes before the coach says it.
- Pointers have a dark edge, or they vanish on pale bone.
- The deadlift's muscles come from `t/flex.py`, not `joints.py`: `PX=904 t/b.sh t/joints.py film deadlift`, then `NAME=deadlift PART=work LOOKS=real VIEW=DW PX=904 t/b.sh t/flex.py film`. It is rendered in clear red only.
- `LOOKS= t/b.sh t/joints.py film couch` works out where the names go again without rendering a picture.
- **Run:** the parts of each film are listed in `t/shots.py`, the cuts, words and timing in `t/reveal.py` (`FILMS`).
  - a quick draft: `STEPS=5 SPP=12 PX=565 t/b.sh t/joints.py film bridge`; the real thing: `PX=904 t/b.sh t/joints.py film bridge` (or one part, `couch/in`), a few seconds a picture. Without `PX=904` it renders at draft size without saying so; check the finished film is 904 wide
  - then `python3 t/reveal.py bridge page/bridge.mp4`, or single moments: `python3 t/reveal.py bridge <folder> 1,4.5`
  - a still: `t/b.sh t/joints.py deadlift/rep:1:real+bone`; camera angles: `t/angles.py`

`page/` is the comparison page shown to the owner.

**Viewers** are fresh AI agents told nothing about the films and shown stills at 304×280. They are stand-ins, not real people, and they saw stills, not movement.

**Muscles that contract (trial on the deadlift, 2026-12-27; now in the deadlift's film, the owner still to confirm).** The owner asked "do you think the muscle fibres are contracting and relaxing properly in our model?" They weren't: a fixed swell stuck to the skin.

- `t/lengths.mjs` takes the lengths from the project's published leg model (Delp's paths, `../anatomy`), turned to this film's softer knees: hamstrings' flesh 20-26% shorter standing than at the bottom, glutes 24% (whole muscle). `t/flex.py` draws them: the fibres slide and stretch by that much (less what the skin already stretches), and the muscle thins and thickens to keep its volume.
- **The thickness is drawn 3 times true** (`GAIN`): true to life it is about 5 mm on the thigh, invisible on a phone. Even at 3 times it is subtle; the arrow and the words carry the meaning.
- The glutes' fibres now run at Delp's angles (44 to 68 degrees below level); before, too flat.
- The arrow's length follows the hamstring's. Headings say "working" both ways: "Down: muscles lengthen" made a cold viewer think they were resting.
- **The bridge (same day):** its glutes are 26% shorter at the top than on the floor. `t/turns.py` writes how far the film turns his pelvis and thigh, and `lengths.mjs` reads it. Run: `t/b.sh t/turns.py`, `node t/lengths.mjs`, `PX=904 t/b.sh t/joints.py film bridge`, then `EX=bridge NAME=bridge PART=work LOOKS=real VIEW=BZ PX=904 t/b.sh t/flex.py film`.
- Run (the deadlift trial): `node t/lengths.mjs`; `PX=904 t/b.sh t/flex.py film`; `python3 t/flexcut.py work page/deadlift-work.mp4`; `... compare page/deadlift-compare.mp4` (today's look beside it).

**A lesson, then a loop (format approved by the owner on the deadlift, 2026-12-27; the dumbbell glute bridge is the second).** About a minute of teaching before the set, the picture following the coach's voice, then a calm, silent loop to train beside. `page/lesson/<exercise>/` holds what the app uses, 904×832: `lesson.mp4` with the voice, `loop.mp4`, `lesson.json`. `page/lesson/index.html` plays them for the owner, with a button per exercise (`#dbglutebridge` opens on the bridge).

- **One engine, one small file per exercise.** `t/lesson.py` cuts, draws and times; `t/lessons/<exercise>.py` holds the beats (one or two of the coach's lines and what is shown while they're said), the loop's rep and reminders, and any mark only that exercise needs. The parts to render are in `t/shots.py` under the same name (the key in `library.js`).
- The coach's lines and clips come from `library.js`, `speech.js` and `audio/` when it runs, so a changed line only needs the cut run again; it stops if a clip is missing or no longer fits its beat (then lengthen that beat). No wording was changed for either lesson.
- **The words on the picture aren't in the films.** `lesson.json` lists them (`words`, `loopWords`: from when to when, a title, a quieter line, `bad` for a mistake) and the app or the page draws them, top left. That corner is kept free of him and the marks. Single moments and contact sheets have them drawn on as the app draws them.
- **Marks are quiet** (the owner's choice from `page/line-styles.jpg`): thin white lines, one thing at a time; amber only for a mistake, since red means muscle and blue the weights. A line that shows what's right stays put and the body leaves it. Two arrows apart: a muscle working as it lengthens; two arrows meeting: as it shortens. Drawn by `t/marks.py`; the other films still use `t/names.py`.
- **Marks keep clear of the body and the weights** unless they have to lie on them (`ON` in `lesson.py`: a ring on the stomach, the line through shoulder, hip and knee). They know where he is from a flat-colour picture rendered beside each frame (the `mask` look: him red, weights green, mat black). `behind` draws a line as if it passed behind him.
- A mark needs a view where its place can be seen: "Brace" is shown from the front in the deadlift and from above in the bridge, because an arm or a thigh hides the stomach from the side.
- Keep him and the marks off the outer 8% of each side: the app fades the picture's sides into the screen.
- **The loop reminds, silently:** five reps, one reminder each, the fifth clean (`REMIND`), always in the same corner. In the deadlift it is up before the rep starts, because at the bottom you should be looking at the floor; in the bridge it comes up as its own part of the rep starts, so "Lower" never shows while he is rising.
- **The deadlift** runs 76 s: the coach's clips alone are 57 s. The weights stop 47% of the way from knee to ankle, the coach's "around mid-shin": the sourced text decides the picture. Most of that depth is hinge (his back ends level, 89 degrees), the rest knee (bent 26 degrees, shins upright), set by `DEEP` in `t/pose.py` and the same three numbers in `t/lengths.mjs`. His weight and the dumbbells' stays within 5 cm of mid-foot. Its own poses are `slumped` and `strayed` in `t/moves.py`.
- **The bridge** runs 72 s, its loop 37 s (lowering takes over 3 s). He sits down with the weight, lies back, holds it, lifts it for a folded towel, draws his feet in, braces, and lifts. In `t/moves.py` the body (`bridge_at`), the weight (`laid`) and the hands (`grasp`, `held`) are separate, so the bodyweight bridge can use the body alone.
  - The weight lies across the front of his hips: its middle is 4 cm above the hip joints from half way up. Lying down with his feet in, the thighs push it up to 11 cm, into the crease where they meet his belly; his feet are kept a little beyond his knees at the top (`SHIN`) so it goes no higher.
  - His whole body is in the picture throughout, the muscle and bones views too.
  - The mistake: shoulder, hip and knee bend to 158 degrees (177 when right), hips 7 cm above the straight line, which stays put while an amber one follows them.
- In both, the second mistake in the text isn't spoken by the app (the deadlift's squatting, the bridge's knees caving in), so the lesson doesn't show it.
- **An elbow can be right in the skeleton and wrong to the eye** (the owner saw it, 2026-12-27): his base mesh's arm is modelled with its joints bent 37 degrees but looks almost straight, so posing the joints near straight (9.5) made the forearm you see bend 19 degrees backwards. The deadlift now uses 35, which looks 0 to 3 degrees soft; `t/measure.py` prints the bend you can see and says OFF if it goes backwards. The row and the older deadlift film haven't been re-rendered.
- **Run** (about 45 minutes an exercise, nearly all rendering):
  - `PX=904 t/b.sh t/joints.py film rdl` (or one part, `rdl/brace`), then `PX=904 t/b.sh t/flex.py lesson rdl` for the contracting muscles. A quick draft: `STEPS=7 SPP=12 PX=565` before each (`STEPS=9` for the second). After a change of pose, first `t/b.sh t/turns.py` and `node t/lengths.mjs`.
  - then, in `t/`: `python3 lesson.py rdl` writes its folder; single moments: `python3 lesson.py rdl <folder> 1,4.5,r2` (`r` for the loop).
- **Check:** `contacts.py` and `measure.py` after any change of pose; then, in `t/`: `python3 check/lesson.py rdl` (every mark inside the picture and clear of him and the weights, the words' corner free, every clip whole and on time against the recordings, size and length), `python3 check/sheet.py rdl` (to look at: `out/sheet-rdl-lesson.jpg`, a frame a second, and `-loop.jpg`), `node check/page.mjs <folder>` (the page plays each lesson through to its loop, in Chrome and WebKit at phone, landscape and TV size).
- **Not checked:** a real phone or TV, or any viewer, real or AI.

**What the stand-ins chose (2026-12-27).** Nine fresh AI viewers over three rounds, shown each film as a frame every half second, versions unnamed and in shuffled order.

- **Red:** clear red, first choice of all three who voted, on every film. Slightly ahead of the deeper one ("raw meat", "bruise"), clearly ahead of the quieter one ("sunburn", "rash").
- **Bridge and couch stretch:** the new cuts, over the round before, by all three. The old couch stretch looked tidier; the chair and the hips line won on teaching.
- **Couch stretch with the foot going up and the way out (same day, later):** two more fresh viewers, shown one frame a second, could both retell every step in order. They found a hand hovering over the chair instead of holding it, and the lowering and standing up too fast; all three are put right since, and those fixes have been checked by measuring and by eye, not by a fresh viewer.
- **Deadlift muscles:** all seven who compared said the contracting close-up shows the work best, and most said the full-body view looks best. So the film joins them: the contracting muscles and growing arrow, his whole body in frame, from slightly behind (`DW`). That exact mix, with the words and arrow length of the last cut, hasn't been shown to a fresh viewer.
- Words that failed: "Protect your back" (says nothing), "Down: muscles slow you" and "stretch and hold you" (baffling), "Belt level" (he wears none), "Now fix it" (how?), "Down to mid-shin" (said when the weights stopped 34% down the shin; the lesson now reaches 47% and says "Down, around mid-shin").

**Still weak:**

- Getting out of the couch stretch is a one-leg stand-up, the back foot still on the couch. A stand-in asked to look as a physiotherapist would take that foot down first; another called the stand-up hard. With the couch 24 cm behind his knee and a 44 cm shin, the foot can't come down behind him unless the knee first shuffles off the cushion, so the film shows the way in backwards. Ask a physiotherapist, or the owner after trying both, before the app teaches it.
- The muscle names (glutes, hamstrings, quads, hip flexors, lats) are jargon to a beginner. They stay, by the owner's rule on real muscle names; the coach can say where they are.
- "Working as they lengthen" sounds odd to a beginner; every simpler wording tried did worse.
- At the bottom of the deadlift his arms slope about 17 degrees back to the weights instead of hanging straight down: hips far enough back for that would need a squat or tip him over.
- The older `page/bridge.mp4`: its muscle close-up cuts off his head, and half the viewers took the weight to be on his stomach. The bridge lesson replaces it.
- The arched and rounded backs are clear from the dashed line and the bones; the body's outline alone still changes little.
- Red means "working" in one film and "stretching" in another; only the heading and the arrow say which.
- In the row, at the top, the dumbbell overlaps the hand on the bench.
- From behind, the deadlift's red can look like shorts, and a few find the unclothed figure or the bones a little creepy.

**Not done:** the other exercises; the left arm, hand, foot and skull bones; playing in the app or on the TV. The woman's body hasn't been tried on the new poses. The lower back is a drawn strip (the real muscle lies under a sheath). BodyParts3D's files are share-alike (CC BY-SA 2.1 JP): credit and label anything made from them, and settle the credit before any release.
