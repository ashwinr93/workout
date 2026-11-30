# Following along: what the first real session showed (2026-11-30)

**Status: agreed by the owner on 2026-11-30 ("Yes, as recommended"), being built in the order under "Order of work". A and B are built (B: one step per exercise, Up next, the coach's walkthrough, and the three trial exercises, on staging for the owner to try); the decisions and rules they replaced now live in `docs/decisions.md` and `CLAUDE.md`. C (every exercise's text) is done: the demo stamp is built (`tests/e2e/demo-text.mjs`), and the first batch, the Lower A day of Build Muscle: Dumbbells (goblet squat, Romanian deadlift, split squat, standing calf raise, plank with shoulder taps), is written, compared with its demos and stamped, on staging. The second batch, the whole warm-up and cool-down (thread the needle, 90/90 hip swivels, arm circles, reverse lunge and twist; cross-body shoulder, doorway chest, couch and lying hamstring stretches), is written, compared and stamped too, on staging; `docs/sources.md` now opens with general principles for breathing and tempo. The third batch, the upper-body days of Build Muscle: Dumbbells (Upper A: neutral-grip incline press, seated overhead press, chest-supported row, incline hammer curls, floor triceps extensions; Upper B: floor press, push-up, pullovers, face pulls and band pull-aparts), is written, compared and stamped, on staging. The fourth batch, that plan's Lower B day (sumo deadlift and its goblet demo, reverse lunges, step-ups, single-leg glute bridge and its leg-straight demo, suitcase carries), is written, compared and stamped, on staging, so Build Muscle: Dumbbells and the warm-up and cool-down are complete. The fifth batch, the rest of the two beginner home plans, Start Here: Full Body and Lose Weight at Home (bodyweight squat, incline push-up, table row, glute bridge, dead bug, bird dog; kneeling side plank, McGill curl-up, band seated row and its feet-loop demo, band pulldown, low-impact jacks), is written, compared and stamped, on staging, so both plans are complete. The sixth batch, the three gym plans (Gym First Steps, Build Muscle: Gym, Barbell Strength Basics), is written, compared and stamped, on staging: first the machines (leg press, machine chest press, lat pulldown, seated cable row, seated leg curl, leg extension), each set up for your body with the reason, then the five barbell lifts (back squat, deadlift, bench press, overhead press, bent-over row), each with the rack (hook height, safety arms, unracking and reracking). The seventh and last batch (2026-12-01), the eight exercises left (box squat to bench, tibialis raises, Y-T-W raises and its demo with an A, Nordic hamstring curl; Copenhagen plank, wall slides, overhead triceps stretch, hamstring doorway stretch), is written, compared and stamped, on staging, so C's content pass is complete: all 60 exercises are written to the new standard and all 83 demos compared with their text and stamped. Nothing reads the old `cues` any more; the fallback for them in `describe()` and `variant()` is still in place, to retire in its own change.** The owner did his first full follow-along (Build Muscle: Dumbbells) and asked for his feedback to be thought through as one problem, "not as patchwork fixes". This doc is that thinking, and the brief for any session that builds part of it. Each session that builds a part moves that part's decisions into `docs/decisions.md` and changes the rules in `CLAUDE.md` it replaces; a rule stands until the build that replaces it lands.

The owner's bar (his words): the app should "set a high bar for properly guiding users to do workouts in accordance with the best research"; at the end the user should feel they have "done something backed by science" and "learned about biomechanics and workout science through this". Not tidbits: "the act of saying how to do something, why to do something in a particular way and not in some other way etc should be enlightening in itself".

## What he said, and what it is in the code

| He said | What was found |
|---|---|
| Picking a workout, I'd like to know what equipment it needs | A plan's card says "Dumbbells and a bench". The day screen, where you press Start, says nothing, and the cool-down's needs (a doorway, a couch or wall, a cushion) appear nowhere before you reach them. `equip` is free text in 36 different wordings, so nothing can add it up. |
| Cat-cow → child's pose says 8 reps; the demo does several cat-cows, then one child's pose | The name is two movements and the fourth cue makes child's pose part of every rep, which the demo doesn't. Nothing says what one rep is. It breaks two existing rules: one movement per exercise, and cues match the demo. |
| The audio is clipped after "Remember," | All 558 phrases have a recording. Any change of step stops the sentence being spoken (`Workout.render` → `Voice.plan` → `reset`), and the Focus is scheduled last: 39 s into a first set with four cues (48 s on the incline press, 22–29 s in the warm-up), which is about when a set of 8–12 reps ends. Done cuts it just after "Remember,". Inferred from the timing; no phone log was read. |
| Arm circles: the text says palms down, the demo shows palms up | "Palms down" is in the Focus and the first cue. "Cues match the demo" is a rule nothing checks. |
| A finished day can't be opened again | My week's "This round" rows are plain text; only days still to come open. |
| I don't want to tap Done for every set and then the rest | `Workout.build` makes a step per set and a step per rest. A six-exercise day is 18 Done taps and 17 rests, before the warm-up and cool-down. |
| Where do the other limbs go? What range, what path? Why this way? What's the common mistake? | An exercise has a Focus, 3–5 short cues and a safety line. Nothing covers the limbs that aren't working, the range, the reasons or the mistakes. A `why` line exists on 34 of the 60 exercises and is never shown or spoken. |
| Not enough time to change position in the cool-down; some stretches are surprisingly long | "Get in position" is 10 s the first time and 6 s for the second side, for every stretch; the gap between stretches is 10 s. The holds are 2 minutes for the doorway stretch and 2 minutes a side for the couch stretch and pigeon (13 minutes of holding in all). They arrived with the first version, from the owner's PDF; nobody has weighed them since (`docs/decisions.md` records the cool-down's contents and order, not its lengths). |

## One cause

The app was built to step through a workout: small steps, a tap for each, a coach on a timetable. The session showed the person needs a teacher: someone who sets them up, explains the movement and its reasons, then gets out of the way while they do their sets.

And each exercise is described three times, by three things that don't know about each other: the text we wrote, a stranger's video, and timings in the code. So they disagree (arm circles), leave gaps nobody owns (the other arm in a row; what one rep of cat-cow is; how long it takes to get into pigeon), and the reasons, where we had them, were never used.

## The proposal

### 1. One description per exercise

Everything the app shows, says and times for an exercise comes from one description in `library.js`. It grows from today's `key` / `cues` / `stop` / `why` to answer the questions a newcomer has, in the order they have them:

| Part | Answers | Notes |
|---|---|---|
| `kit` | What do I need? | From a fixed list (`KIT`: dumbbells, a bench, an adjustable bench, a doorway, a cushion…), so a day can add it up. A short note where the set-up of the kit matters ("bench set flat"). Replaces the free-text `equip`. |
| `setup` | Where does everything go? | Every part of the body that touches something or could be put wrong: the working side, the supporting side, the feet, the head. |
| `move` | What moves, from where to where, how far, how fast? | Start, end, the path between, the pace, the breath. |
| `rep` | What counts as one? | Only where it isn't obvious (cat-cow, 90/90 swivels, anything "each direction"). |
| `feel` | Where should I feel it, and where not? | The quickest self-check a beginner has. |
| `watch` | What goes wrong? | The one or two common mistakes: what it looks like, what it costs, the fix. |
| `focus` | The one thing | Today's `key`. |
| `stop` | When to back off | Today's `stop`. |
| `getIn`, `swap` | How long to get into position, and to change sides | Holds only, in seconds, written per exercise by picturing a newcomer doing it. |

**Every line carries its reason.** A line is an instruction and the reason for it, written as one sentence the coach can say: "Left hand under your shoulder, left knee under your hip: that keeps your back level." This is the owner's point that the how and the why should arrive together. The screen shows the instruction, with the reason quieter beside it.

**Mistakes are described so you can spot them, then fixed:** "If your shoulder rolls open at the top, a swing is doing your back's work: go lighter." Not a list of don'ts: the Focus and the movement lines always say what to do, and a mistake is named as a mistake before it is described or shown (see Evidence).

**Reasons come from sources.** The rule that joints are "verified against published biomechanics / physio guidance, never guessed" extends to every reason and every mistake; each exercise's sources are recorded (a list beside the exercise, or `docs/sources.md`). Where the evidence is thin, the line says less, not more.

**More to say, not more at once.** Coaching practice is one or two things at a time (no study tests the number; see Evidence), so the parts are spread over the time the exercise is on screen (section 4), and the screen shows one line at a time as it does now. Trim copy rather than squeeze still holds on a landscape phone.

### 2. One step per exercise

You land on an exercise, do all its sets at your own pace, and tap once.

- **Counted exercises:** the screen says "3 sets · 10–12 reps each side" and "Rest a minute or two between sets", and stays for the whole exercise with the demo looping. One button: **All sets done**. No rest timer in the first build: how long you rest matters little for this audience (see Evidence). If it's missed, a small optional one can follow (one tap after a set, counts down on the same screen); nothing would depend on it.
- **Holds** (planks, stretches): the app keeps the time, because you can't count 30 seconds and hold a plank. One screen runs the whole exercise hands-free: get in position → hold → change sides → hold → (rest → next hold). **I'm ready** starts a hold early; **+15 s** gives more time to get in.
- The set tracker goes. It existed because three identical-looking steps once read as a bug; with one step per exercise that can't happen. The screen still says, with the sound off, which exercise you're on (2 of 6), how much of it there is, and whether you're setting up, working or holding.
- A plan link is unchanged (`v1`): sets and reps are still the plan's.

### 3. The window between exercises: "Up next"

The rest after an exercise becomes the time to get ready for the next one. It counts down the rest (as now), and shows, in this order:

1. the next exercise and how much of it ("3 sets · 10–12 reps each side") and what it works;
2. **You need:** its kit, with the note that matters ("bench set flat"), so you change the bench while you rest;
3. **Set up:** the `setup` lines, with the picture showing the set-up position held still, then one slow rep.

The demo is in view here, not hidden behind a still: learning the next movement is what this window is for. The coach says the same things in the same order ("Next up, single-arm row. Three sets of ten to twelve each side. It works your lats and upper back. You need one dumbbell and a flat bench." then the set-up lines). **I'm ready** ends it early; +15 s extends it.

For a hold, this window is also the time to get into position: it lasts at least the exercise's `getIn`, and the hold starts when it ends. Changing sides gets the exercise's `swap`, on the same screen.

### 4. What the coach says, and when

The commentary doesn't loop. It walks through the description once, spaced out, then goes quiet; the picture loops.

- **Up next:** what, how much, what it works, the kit, the set-up.
- **On the exercise:** the `move` lines over about the first 40 seconds (the first set); then, with gaps, where to `feel` it and one thing to `watch` for (they land in the rest between sets as often as not, which is a good time to hear a reason); then "Remember," and the Focus. All inside about two and a half minutes. After that the coach is silent.
- **Again** replays the movement lines and the Focus. Tapping a section on screen (Movement · Watch for · Feel) shows its lines.
- **A sentence is never cut.** A tap drops what's queued; the sentence being spoken finishes, and the next screen's first line waits for it. (This is the "Remember," bug.)
- **Later (not in the first build): shorter the next time.** Once an exercise has been done a few times on this phone, the coach gives the name, the amount, the Focus and one `watch` line in rotation; **Again** gives the full walkthrough. So each session teaches one new thing instead of repeating all of it.

Looping the commentary was weighed and rejected: the coach can't know whether you're mid-set or resting, a repeated voice gets tuned out within a session, and what a newcomer needs after the first walkthrough is one reminder, not the whole text again.

### 5. Stretches: the lengths, and the time to get into them

- **Time to get in and change sides** is written per exercise (`getIn`, `swap`), by picturing a newcomer doing it with the demo in front of them. First estimates, to be tried on the floor: cross-body shoulder 8 / 5 s; doorway chest 20 s (you walk to a doorway); couch stretch 30 / 20 s (cushion down, foot up behind you, settle); pigeon 25 / 15 s; figure-4 15 / 8 s; lying hamstring 12 / 6 s; planks 10 s; side plank 10 / 8 s. Today every one of these gets 10 and 6.
- **How long to hold** is the owner's decision (below). The 2-minute holds came from the PDF with no reason written down; the evidence gives them one (the weekly total), and gives none for thinking a single long hold is special.

### 6. Before and after

- **Day screen:** a "You'll need" line under the title, added up from the day's own exercises; the warm-up and cool-down headers say what they add ("5 stretches · about 9 min · a doorway, a couch or wall, a cushion").
- **My week:** a finished day in "This round" opens like any other day (kicker "Done · Thursday"); Start there reads "Start again".

### 7. Text and picture can't disagree

- **While the demos are YouTube:** each demo carries a stamp of the text and trim it was last compared with. A tool writes a strip of frames across the demo beside the exercise's text for a session to compare; the self-test fails when the text or the trim changes without a new stamp. That makes "cues match the demo" a rule something checks. (Arm circles and cat-cow were both this; two corrections of the same kind get an automated check.)
- **When the picture is our own:** it is generated from the same description, so palm direction, bench angle, where the supporting hand goes and what one rep is are one fact, not two. See the brief below.

## Evidence

Checked on 2026-11-30 by a research pass that read each source's PubMed abstract (through NCBI's own text of the record), and the full text where marked. Numbers in brackets are PubMed ids. Two of the checks changed what this doc first proposed; both are noted.

**Stretch holds.**
- A longer single hold is not better. 30 s and 60 s holds gave the same gain (Bandy & Irion 1994 [8066111]; Bandy et al. 1997 [9327823]); with the same total, 9 × 10 s equalled 3 × 30 s (Johnson et al. 2014 [23896197]).
- What counts is the total. ACSM's position stand asks for 60 s per muscle group per session on 2 or more days a week (Garber et al. 2011 [21694556]; its table was read only in a university summary). A review of 23 studies found the weekly total drives the gain, at least 5 minutes per muscle a week, and that time within one session doesn't (Thomas et al. 2018 [29506306]). A 2025 expert consensus gives 2–3 sets a day of 30–120 s per muscle (Warneke et al. [40513717], full text).
- Older adults: 60 s holds beat 30 s in one study of people around 85 (Feland et al. 2001 [11319936]).
- So: a 2-minute hold has no merit as a hold, but it is how a plan with 3 or 4 sessions a week reaches 5 minutes a week for that muscle (3 × 2 min = 6; 4 × 2 min = 8). 60 s a side reaches 3 to 4 minutes. **This reverses the first draft's lean towards 60 s.** Confidence is moderate: small trials, mostly hamstrings, mostly young adults.

**Rest between sets.**
- For beginners and intermediates the length matters little unless it is very short. Untrained people: 60–120 s is enough (Grgic et al. 2018 [28933024]). For growth, a small gain from resting more than 60 s and nothing detectable past about 90 s (Singer et al. 2024 [39205815]). The 2026 ACSM position stand found rest doesn't change strength (under against over a minute) and couldn't say for size (Currier et al. [41843416], full text). The well-known 3-minute result was in trained men (Schoenfeld et al. 2016 [26605807]).
- So: say "rest a minute or two" on the screen; timing it adds little. **This supports the owner's instinct and weakens the case for a rest timer.** Confidence is moderate to low.

**How to cue.**
- An outcome cue ("push the floor away") against a body cue: long reported as better, but a 2024 re-analysis that corrects for publication bias finds almost no effect (McKay et al. [39480294], against Chua et al. 2021 [34843301]). Thinking of the muscle grew the biceps more in one 8-week trial of untrained men, and not the quads (Schoenfeld et al. 2018 [29533715]). Either kind is fine; neither is a rule.
- "One or two cues at a time" has no direct study. It is coaching practice with indirect support: novices given many explicit rules fell apart under a second task, those given one analogy didn't (Liao & Masters 2001 [11354610]). This doc spreads the lines out and shows one at a time on that basis, and shouldn't claim more.
- Giving the reason: people feel more in charge, and programmes built on that idea shift health behaviour a little (Sheeran et al. 2020 [32437175]), but a preregistered replication found no gain in skill (St Germain et al. 2024 [39589568]). **The reasons are there because the owner wants people to understand what they're doing, and they may help people keep going; they are not claimed to make anyone move better.**

**Mistakes.**
- Watching a wrong and a right version together helps only when the learner is told beforehand which is which (Rohbanfard & Proteau 2011 [21986667]; Andrieux & Proteau 2016 [26858682]; Domuracki et al. 2015 [25626749]). These are timing tasks and one clinical skill, not lifting.
- "Don't…" instructions: the evidence is mixed. They sometimes produce the forbidden error under pressure, and more reliably an overcorrection the other way (de la Peña et al. 2008 [18819030]; Nakamoto et al. 2024 [38688469]). No study is on exercise technique.
- So, as rules for the text: the Focus and the movement lines always say what to do. A mistake appears only under "Watch for", named as a mistake before it is described or shown, and followed at once by the fix.

Not read beyond the abstract: Thomas 2018, Grgic 2017 and 2018, Singer 2024. Wegner's 1998 study of "don't" instructions was seen only in a search summary. Nothing was found that tests how many cues a novice can use, or that tests giving a reason on its own.

## Decided by the owner (2026-11-30)

The owner was shown these four with a recommendation each and answered "Yes, as recommended".

1. **Rest between sets:** no timer in the first build, just "Rest a minute or two between sets" on the screen (the evidence check: the length matters little). An optional Rest timer can follow if it's missed. Weighed: an optional timer from the start.
2. **The coach during an exercise:** one spaced walkthrough, then quiet, with Again on request. Weighed and rejected: a loop.
3. **Stretch lengths:** the 2-minute holds for the couch stretch, pigeon and the doorway stretch stay, now for a recorded reason: over 3 or 4 sessions they reach the 5 minutes a week per muscle that drives the gain. Weighed: a shorter cool-down, 60 s a side (about 8 minutes of holding instead of 13), which meets the per-session figure but not the weekly one. The lying hamstring stretch (60 s a side) and the cross-body stretch (30 s) sit below the weekly figure and are left as they are; raising the hamstring stretch to 2 minutes a side (2 more minutes) was mentioned, not recommended, and not asked for.
4. **Shorter coaching the next time you meet an exercise:** built after the main change (session B), not with it.

## Rules this changes (in `CLAUDE.md` and `docs/decisions.md`, once decided)

- *The screen alone says where you are:* which exercise, how much of it, and whether you're setting up, working or holding; no set tracker.
- *Coach pacing:* replaced by section 4.
- *Player hierarchy:* name > amount > Focus > current line > quiet safety line still holds; the current line now comes from Movement, Watch for or Feel.
- *Quick facts:* the kit moves from a line of facts to "You need" in Up next.
- *One movement per exercise* and *cues match the demo* stay, and gain checks (`rep`; the demo stamp).
- New: every instruction carries its reason; reasons and mistakes are sourced.

## Order of work

Each is a session of its own, in this order; the brief for each is this doc plus the section named.

- **A. Needs no decision.** Kit: the `KIT` list, "You'll need" on the day screen (section 6). Finished days open (section 6). Holds: `getIn` / `swap` per exercise, I'm ready and +15 s (section 5). A sentence is never cut (section 4). Arm circles and cat-cow corrected against their demos, clips re-recorded.
- **B. After A has landed (both change `app.js` and `library.js`).** The flow: one step per exercise, Up next, the coach's walkthrough (sections 2–4), with the description's new parts in place and three exercises written to the new standard as a trial: single-arm row, cat-cow, pigeon. The owner tries them on staging before anything else is written. The self-test, the walkthrough, the README and the decisions doc change with it.
- **C. The content.** Every exercise to the new standard, sources recorded, in batches by plan (Build Muscle: Dumbbells and the warm-up and cool-down first), re-recorded; the demo stamp (section 7).
- **D. Our own pictures** replace demos exercise by exercise, under the gate already in `design/muscle-visuals.md` (the sound-off walkthrough, then the owner's approval).

## Brief for the generated-picture work (`design/anatomy/`, `design/muscle-visuals.md`)

What the owner's session adds to that work. None of it changes the current stage; it sharpens the third test of the bar ("instructive for a new user") and says what the picture will be asked to do in the app.

1. **The picture has to teach how, not only which muscle.** With one step per exercise it is on screen for minutes, and the owner expects it to fix what YouTube couldn't. From the picture alone a first-timer should be able to answer the questions he had in the session: where do my other hand, knee and foot go? Where does the weight start and end, and along what path? Which way do my palms face? What is one rep? Those are the acceptance questions for each exercise; the single-arm row is where he asked them.
2. **Three shots per exercise, from one pose description:** the set-up held still (whole person, the kit, every contact: hand on the bench, knee on the bench, foot on the floor); the rep, whole person, at the pace the text asks for (the path and both ends readable); the close view of the working muscles (the current stage 4 work). Later, a fourth: the common mistake beside the right way, labelled as the mistake before it plays (an unlabelled wrong version teaches nothing; see Evidence).
3. **One description, not two.** `design/anatomy/exercises.mjs` and the exercise's text in `library.js` must come to describe the same facts. Until they are one file, `check.mjs` should assert the facts the text states: supporting hand under the shoulder, palms' direction, bench angle, range at each end.
4. **Where it shows:** Up next (set-up still, then one slow rep, then the muscles: the "before the set" moment the evidence in `muscle-visuals.md` already points to), and the exercise screen (the rep, looping calmly for minutes). Panel sizes are as measured in that doc.
5. **Stretches and holds need the way in:** getting into pigeon or the couch stretch, and changing sides, not only the held pose.
6. **"Each side" exercises** need the mirrored picture, or a clear statement of which side is shown.
7. **Which exercises next:** the ones this session exposed, since they test the hardest parts: single-arm row (already one of the two), arm circles (palm direction), cat-cow (the spine moving segment by segment, and what one rep is), pigeon (getting in, changing sides).
8. **Nothing waits on this.** The app's flow and text are built on the YouTube demos first; the description's parts are designed so a generated picture can take a demo's place one exercise at a time.

## Not examined

- No log from the owner's phone: the "Remember," diagnosis follows from the code's timing and wasn't reproduced on the device.
- The demos for arm circles and cat-cow were not watched in this session; the owner's account is taken as given, and session A compares them frame by frame.
- The owner's PDF isn't in the repository, so "the 2-minute holds came from the PDF" rests on their being in the first commit.
- The time-to-get-in estimates are pictured, not timed on a person.
