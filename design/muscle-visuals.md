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
