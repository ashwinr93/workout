# Muscle visualisations: research (Nov 2026)

Goal (owner): while exercising, see the muscles an exercise works, in an anatomical, moving view, to help the mind-muscle connection. Inspiration: AnatoBase. Status: researched, not started; next step is a style prototype (below).

## What the evidence says the visual is for
- Focusing on the target muscle (an "internal focus") grew the elbow flexors more than focusing on the weight did, in an 8-week trial with 30 untrained men: 12.4% vs 6.9% thicker. The quads showed no clear difference, and strength gains didn't differ ([PubMed 29533715](https://pubmed.ncbi.nlm.nih.gov/29533715/)).
- Trained lifters could raise a target muscle's activity by focusing on it, but only up to about 60% of their one-rep max ([PubMed 26700744](https://pubmed.ncbi.nlm.nih.gov/26700744/)). For heavy, balance or power work, focusing on the movement's outcome generally performs better.
- What that means for the design: show the muscle **before the set** (rest screen, "Up next") and in the exercise preview, where picturing it helps most and costs nothing. Make it optional during the set, and never put it over the demo video. For stretches, show the muscle **lengthening**, not working.

## Sources surveyed
| Source | What it is | Can the app use it? |
|---|---|---|
| [AnatoBase](https://anatobase.com/en/pages/product-video) | 261 anatomy animations and 186 plates, **organised by muscle and joint movement, not by exercise**; Motion Library photos of real models moving one joint | **No.** The [licence](https://anatobase.com/en/pages/license) forbids screen capture, downloading, automated collection, tracing, and posting on any website or app ("contact us"). Fine for the owner's personal study; inspiration only. |
| [Everkinetic](https://github.com/everkinetic/data) | 289 exercises, CC BY-SA 4.0 | Licence OK, but it's **plain line art with no muscles highlighted**, so it's not useful here |
| [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) / BodyParts3D | Open 3D atlas of every muscle and bone (Blender), CC BY-SA 4.0 (a few parts are non-commercial) | Yes, with attribution; renders stay CC BY-SA. Static anatomy, no exercise poses |
| [CGTrader "Muscle Anatomy Rigged, 43 exercises"](https://www.cgtrader.com/3d-models/character/human-anatomy/muscle-anatomy-rigged-animated-43-exercise-highlights) | Écorché 3D man, 43 gym exercises animated, primary muscles in colour and the rest grey, Blender control rig, 20 muscle groups; $49 ($14.70 in the Nov 2026 sale), royalty-free licence | Probably, as rendered clips: the listing says it's made for fitness apps. **Ask the seller in writing first**: CGTrader's standard terms are unclear on renders of a single model, and shipping the GLB file itself is likely not allowed. Covers 15 of our exercises exactly and 17 closely (table below) |
| WorkoutLabs | Illustrated exercises with muscles highlighted | Paid: from $1,200 a year, or $3,500+ for perpetual rights |
| Muscle & Motion | Best-in-class 3D exercise anatomy app | No app or embedding licence offered publicly; you'd have to ask them |
| ExerciseDB, MuscleWiki | Exercise GIF and video APIs | Paid APIs. The licence for the media differs from the licence for the data; none is per-muscle anatomy |

No open set of per-exercise anatomical "muscles working" visuals exists for our library. So the realistic choices are: render them from open or bought 3D assets, or generate them ourselves.

## CGTrader rig: coverage of our 60 exercises
- **Exact (15):** sarow, rdl, seatedohp, triceps, bwsquat, pushup, legpress, latpulldown, cablerow, chestpress, deadlift, benchpress, ohp, bbrow, legext
- **Close, same muscles (17):** inclinepress, floorpress, csrow, boxsquat, hammercurl, dbrevlunge, gobletsquat, splitsquat, inclinepushup, bandpulldown, bandrow, glutebridge, slbridge, bbsquat (Smith squat), legcurl, calfraise, planktaps
- **None (28):** all mobility work (catcow, armcircles, threadneedle, hip9090, revlungetwist, wallslide), all stretches (couch, doorway, pigeon, crossbody, tricepsstretch, hamstring, lyinghamstring), most core (deadbug, birddog, sideplank, curlup, copenhagen), plus facepull, tibraise, pullover, ytw, sumodl, stepup, suitcase, tablerow, lowjacks, nordic
- Any new exercise needs someone to animate the rig by hand in Blender.

## Our own generator (owner's request: "add an exercise → its visual is generated")
The idea: a diagram rather than a portrait, in the spirit of AnatoBase's "simplified shapes":
- Bones are drawn as simple shapes, and joints as pivots.
- Each muscle is drawn from its **origin to its insertion**, with fibres running in the direction it pulls.
- It shortens and fills with colour as it contracts, and stretches out thin as it lengthens.
- A small whole-body locator shows where on the body it is.

Everything is generated from data:
1. **Anatomy (shared by all exercises):** the skeleton's segment lengths, and each muscle's origin, insertion and via-points. Sources: OpenStax *Anatomy & Physiology 2e* (CC BY 4.0) and *Gray's Anatomy* 1918 (public domain) for the attachments; OpenSim musculoskeletal models (Delp 1990 lower limb, Holzbaur 2005 upper limb, Rajagopal 2016 full body) for measured muscle paths (check each model's licence). About 30 named muscles cover our 19 on-screen groups.
2. **Per exercise:** the view, plus 2–4 keyframes of joint angles, taken from the biomechanics literature for that lift (e.g. squat and deadlift joint ranges, Escamilla). The `main`/`help` muscles we already store say what to colour.
3. **An automatic accuracy check:** compute each muscle's length across the keyframes. A main muscle must shorten during the lifting phase, lengthen in a stretch, and stay about the same in a hold (plank, carry). A wrong attachment or a wrong muscle fails the self-test, the same way the Wording check works today.

The output is SVG plus a small script: kilobytes, drawn live, synced to rep tempo, in our colours, with dark mode. A new exercise means writing keyframes; the drawing comes for free.

### Risks
- **This project's own history:** the owner rejected about six hand-drawn SVG bodies before the traced figure worked. This has to be a deliberate schematic (like an anatomy textbook diagram), not an attempt at a realistic body. Prove it with 2–3 styles on two exercises before building the pipeline.
- **2D views:** roughly two-thirds of our library reads well from the side (squats, hinges, lunges, presses, rows, curls, calves, bridges, planks). Exercises that move sideways (side plank, Copenhagen, carries, Y-T-W, wall slides, jacks) need a front view. Twisting movements (thread the needle, 90/90, lunge + twist, doorway and cross-body stretches) need a top or 3D view; leave those for last.
- **It's not 3D:** muscles hidden behind others (deep hip rotators, rotator cuff) can't be shown well in one 2D view. Keep to the main movers.

### Prototype first (one round)
Two exercises, Goblet Squat (side view, glutes and quads) and Single-Arm Row (lats and upper back), each in three styles:
- (a) AnatoBase-like: red-brown fibres over pale bones
- (b) the app's own green-on-dark, matching the muscle map
- (c) the muscle map's figure with an inset anatomical close-up

Each animates one rep and shows on the rest screen at 852×320 and 402×700.

## Prototype plan (owner said go, 2026-11-29; handoff for the session that builds it)
Nothing is built yet. Everything below was worked out in the research session. **Check every number against its source before relying on it**: they were recalled, not looked up.

### Where it shows
- **Rest screen:** the left panel (the video area) already shows the next exercise as a dimmed still with "Tap to watch the demo" (`rest-cover`, `index.html`, around line 211). The animation goes there, with the tap-to-watch text kept. That panel is about 450×265 CSS px in landscape (852×393).
- **Exercise preview:** later, the same animation.
- The prototype is a standalone page, `design/anatomy/index.html`. It doesn't touch the app, and it goes to staging so the owner can open it on the phone.

### Files (ES modules, so Node and the browser load the same code)
- `skeleton.mjs`: segments, joints, landmarks, bone shapes
- `muscles.mjs`: attachments, wrap obstacles, group mapping, sources
- `exercises.mjs`: keyframes, camera, contacts, props, phase labels
- `engine.mjs`: forward kinematics, muscle paths and lengths, projection, SVG drawing by style
- `index.html`: the prototype page
- `check.mjs`: the accuracy checks

### Coordinates
- ISB convention: X forward, Y up, Z to the person's right. Units are cm. The origin is the midpoint between the hip joint centres (MIDH). The neutral posture is standing in the anatomical position.
- **All landmarks are written in neutral global coordinates**, as in an atlas. Local = point − joint(segment). World position = world(parent) + R_world(parent)·(joint(seg) − joint(parent)).
- Rotation signs:
  - Hip, knee, shoulder and elbow flexion, and ankle dorsiflexion, are rotations about Z. They are positive, except knee flexion, which is negative.
  - Trunk and pelvis forward lean is negative about Z.
  - Abduction is rotX(−s·a), with s = +1 for right and −1 for left. External rotation is rotY(−s·e); internal is the opposite.
  - Shoulder girdle at the sternoclavicular (SC) joint: retraction rotY(−s·r), elevation rotX(−s·e).
  - Joint rotation order: Rz(flex)·Rx(abd)·Ry(rot).
- Segments:
  - pelvis (root) → lumbar → thorax → head
  - thorax → girdle L/R (at the SC joint) → humerus → forearm → hand
  - pelvis → femur → tibia → foot
  - A patella "follower" segment on the femur, at the knee joint centre (KJC), rotating by half the knee angle. It carries the quads' end point.
- Keep the spine in **at least lumbar, thorax and neck**, so cat-cow and curl-ups are possible later.

### Body size and landmarks (right side; mirror Z for left)
- **Segment lengths, de Leva 1996 (male):** thigh 42.2, shank 43.4, foot 25.8, upper arm 28.2, forearm 26.9, hand 8.6, MIDH to C7 53.2. Masses as % of body: trunk 43.5, thigh 14.2, shank 4.3, foot 1.4, upper arm 2.7, forearm 1.6, hand 0.6, head 6.9.
- Hip joint centres (HJC) at (0,0,±8.75). From Bell 1990: ASIS (3.4,7.2,12); AIIS (3,4,10.5).
- Iliac crest, posterior (−8,9,9); PSIS (−9.5,6,4.5); sacrum (−11,2,1.5); coccyx (−9,−3,1); ischial tuberosity (−5,−5.5,6); inferior pubic ramus (0,−6,3.5).
- Femur: greater trochanter (−1,−1.5,14); gluteal tuberosity (−2.5,−9,12.5); KJC (0,−42.2,9); adductor tubercle (−1,−39,5.5); patella at standing (5,−40,9); tibial tuberosity (3.5,−49,9).
- Ankle joint centre (0,−85.6,9.5); floor at y −92.6; heel x −5; toe tip x +20.
- Spine, spinous processes:
  - C7 (−8,52); T3 (−12,46); T5 (−13.5,42); T7 (−14,38); T10 (−13,32); T12 (−12,26); L3 (−11,17); L5 (−10,10)
  - Vertebral bodies about 6 cm in front of these. Lumbar joint (L5/S1) at (−4,9,0).
- Ribcage ellipsoid: centre (−1,39,0), radii (11,13,15).
- Shoulder girdle:
  - SC joint (8,46.5,2.5); AC joint (−1,50.5,16.5); shoulder joint centre (GH) (0,47,18)
  - Scapula: superior angle (−9,47,7.5); root of the spine of the scapula (−11,45,7); inferior angle (−11.5,35.5,9)
- Arm: elbow joint centre (0,18.8,19); wrist joint centre (0,−8.1,19).
- Head: vertex at y 81.4, for a stature of 174 cm.

### Muscles
| Muscle | Origin | Insertion | Wraps around |
|---|---|---|---|
| Gluteus maximus | crest (−8,9,9.5), PSIS (−10,6,5), sacrum (−11,2,2), coccyx (−9,−3,1) | iliotibial tract (−1,−5,14.8), gluteal tuberosity (−2.5,−10,12.5) | sphere at HJC, r 6 |
| Gluteus medius | outer ilium | greater trochanter | — |
| Vastus lateralis | (0,−4,14), (−2,−14,12.5), (−2.5,−24,11.5) | patella | femur capsule, r 3.5 |
| Vastus medialis | (1,−8,8.5), (−1.5,−18,8.5), (−2,−28,8) | patella | femur capsule, r 3.5 |
| Rectus femoris | AIIS | patella | — |
| Patellar ligament (tendon only) | patella | tibial tuberosity | — |
| Adductor magnus | pubic ramus, ischial ramus, ischial tuberosity | linea aspera, adductor tubercle | — |
| Biceps femoris (long head) | ischial tuberosity | fibular head (−2,−45,12.5) | sphere at KJC, r 3.5 |
| Semitendinosus | ischial tuberosity | medial tibia (2,−48,6.5) | sphere at KJC, r 3.5 |
| Latissimus dorsi | T7, T10, L1, L4, posterior iliac crest, lower ribs (−5,26,13.5) | intertubercular groove (2,42,16) | ribcage ellipsoid, slightly enlarged |
| Rhomboids | C7–T5 | medial border of the scapula | — |
| Middle trapezius | C7–T3 | spine of the scapula | — |
| Posterior deltoid | spine of the scapula | deltoid tuberosity (0.5,33,19.5) | sphere at GH, r 3.5 |
| Biceps brachii | coracoid (4,46,15), supraglenoid tubercle (0.5,49,17.5) | radial tuberosity | — |
| Brachioradialis | (−0.5,24,20.5) | (0.5,−6.5,21.5) | — |

- **Mapping to our on-screen groups:** glutes = gluteus maximus and medius; quads = vasti and rectus femoris; hamstrings; adductors; lats; upper back = rhomboids and middle trapezius; rear delts; biceps; forearms. The other groups come later.
- **Wrapping:** each fibre is sampled into about 24 points. Any point inside an obstacle is pushed back out to its surface ×1.02, then the path is smoothed. Repeat three times. A muscle's length is the length of that polyline.

### Drawing
- Orthographic camera with a yaw and pitch per exercise: squat seen from the front-right, a 3/4 view; row from the working side, behind and above.
- Each muscle is a ribbon between its two edge fibres. The belly width is belly·sin(πt)^0.7·√(L0/L), so it thickens as it shortens. Tendons are drawn pale at the ends, with fibre lines inside the belly.
- Body outline: draw every flesh capsule with a thick stroke, then every fill on top, which leaves only the outer outline.
- Draw back to front by depth. Fix the frame to the whole rep, so the camera doesn't jump. The close-up frames the main muscles across the whole rep.
- For one-sided exercises, draw only the working side's muscles.
- **Which muscles get full colour:** a main group's muscles that change length by at least 5% in the lifting phase. The rest of that group, and the helping groups, are drawn lighter.
- Caption from the phase and the length change, e.g. "Standing up: glutes and quads shorten".

### Keyframes
- **Goblet squat:**
  - Top: ankle 0, knee 3, lean 3, hip abduction 10, hip external rotation 15.
  - Bottom: ankle dorsiflexion 32, knee 115, lean 30, so hip flexion = knee − ankle + lean = 113. That's within the bodyweight and back-squat ranges (hip about 110°; Schoenfeld 2010, [PubMed 20182386](https://pubmed.ncbi.nlm.nih.gov/20182386/); [PMC8439674](https://pmc.ncbi.nlm.nih.gov/articles/PMC8439674)). No goblet-specific kinematics study was found.
  - Arms: shoulder flexion 20, elbow 145, internal rotation about 40, so the hands meet at the chest holding an upright dumbbell.
- **Single-arm row:**
  - Left knee and left hand on a 45 cm bench, right foot on the floor. Lean about 78°: the shoulders sit a little higher than the hips because the arm is longer than the thigh.
  - Right arm, start: shoulder flexion 85 (hanging), elbow 10, scapula protracted 10°.
  - Right arm, top: flexion −15, abduction 15, elbow 95, retraction 18. At the top the forearm is vertical and the elbow travels toward the hip.
  - No EMG study of the one-arm dumbbell row specifically was found. The lats and rhomboids are the prime movers by anatomy (shoulder extension and retraction), and one row reached 79% of maximum middle-trapezius activity (secondhand, [PMC449729](https://pmc.ncbi.nlm.nih.gov/articles/PMC449729)). Let the length check confirm it.

### Checks (`check.mjs`; later in the self-test)
- **Main muscles shorten while lifting.** Expected: rectus femoris barely changes in the squat (it crosses both the hip and the knee). That matches its lower activity than the vasti in squats (Escamilla 2001), and it's a good proof the model is right.
- **Balance:** the centre of mass, with de Leva masses plus the dumbbell, stays over the feet.
- **Contacts:** feet, knee and hand stay within 3 cm of the floor or bench. Feet stay flat in the squat.
- **Joint angles** stay inside the cited ranges.

### Styles for the owner to compare (one round)
- (a) AnatoBase-like: red-brown fibres over pale bones, on a light background
- (b) the app's green on dark, with helping muscles striped like the muscle map
- (c) the muscle-map badge with an animated anatomical close-up beside it
- Plus a **form-only view**: the solid body outline with the dumbbell and bench, no anatomy. It tests whether this could one day be the demo itself.
- Show each at 852×320 and 402×700.

### Replacing the YouTube demos (owner asked, 2026-11-29)
**Not now, and not all at once.**
- A real person shows set-up, equipment, how to get into position and the tempo, which beginners need. The cues are written to match what the demo shows.
- A generated figure can't yet show twisting or the spine moving segment by segment.

**But build toward it.** Generated demos would end ads, deleted videos, stalls and the sound conflicts, and would match the cues exactly. So the generator gets a segmented spine, props, contacts and the form-only view from the start. Then, **per exercise**, a generated demo replaces YouTube only when both of these pass:
1. the sound-off first-time-user walkthrough shows someone can do the exercise from it alone
2. the owner approves it

Until then, YouTube stays as the real-person alternate behind ‹ ›.
