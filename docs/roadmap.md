# What's being worked on, in order

One place to look. Kept up to date by the session that runs the project; last updated 2027-01-02. Detail lives in the files named here, not in this one.

**The aim:** each exercise taught by our own film: a lesson of about a minute that follows the coach's voice, then a calm silent loop to train beside. Every exercise has one since 2027-01-02; the YouTube demos stay behind ‹ ›.

## The path

| | Step | State |
|---|---|---|
| 1 | **One version of the app**, the live one and the working copy joined | Done, live |
| 2 | **The format:** two finished lessons, playing in the app | Done, approved, live |
| 3 | **The warm-up, the cool-down and the ready-made plans done at home** | Done, live |
| 4 | **The barbell exercises** | Done, live: the deadlift, the row, the squat, the bench press and the overhead press |
| 5 | **The six gym machines**, which share one set of machine parts | Done, live: the leg extension, the seated leg curl, the lat pulldown, the chest press, the cable row and the leg press |
| 6 | **The older lessons again**, with the softer body lines the newer ones have, and the weak spots noted on the way | Done, all ten. Live: the one-arm row, the goblet squat, the floor press, the Romanian deadlift and the two glute bridges. On staging, waiting for the next release: the box squat, the sumo deadlift, the incline push-up and the couch stretch |
| 7 | **The six exercises no ready-made plan uses:** pullover, triceps stretch, hamstring stretch, wall push-up, push-up, Nordic curl | The pullover, the doorway hamstring stretch, the overhead triceps stretch, the Nordic curl, the wall push-up and the push-up are on staging, waiting for the next release. With these every exercise in the library has its own lesson |
| 8 | **The woman's body** in the same lessons | Not started, not decided |

Which exercises have a lesson: the ones with `film: true` in `library.js`.

Each step goes to staging. Nothing goes live without the owner's yes.

## A lesson is finished when

- every line the coach says is shown while it is said, and every label is true of the pose and looks true;
- each joint, hand, foot and contact has been looked at close up, and measured by what the eye sees, not only the skeleton;
- lines and arrows stand clear of the body and the weights, stay inside the picture, and point at the thing they name;
- it has been looked at in phone, Mac and TV size, and a fresh viewer who knows nothing can retell it.

## Waiting on a person

- On a real Android phone cast to the TV: the "Easier or harder" button, and whether the picture keeps up with the coach. Both are live.
- The voice stutter: a fix is live, its cause unconfirmed. If it is heard again, copy the phone's log first (Home → Diagnostics → Copy log).
- Getting out of the couch stretch: no source describes it. It stays out of the app's text until a physiotherapist, or the owner after trying it, agrees.
- The lessons on a real Android phone and on the TV: do they play and sound right?
- Should a lesson play whole every time, or get shorter once the exercise is familiar? Suggested: shorter, with the whole one a tap away.
- Muscles are green on the app's muscle map and red in the films. To be shown as pictures side by side.

## Finished, replaced or parked

- **Follow-along redesign:** the flow, the coach's walkthrough and every exercise's text are done. Its last part, our own pictures, is this path.
- **The body drawn live on the phone** (`design/anatomy/`, `design/muscle-visuals.md`): replaced by the films. Its leg model still supplies muscle lengths, and Blender and the body files live there, so the folder stays. Its trial in the player is out of the code.
- **Parked:** shorter coaching once an exercise is familiar; an optional rest timer; a supported split squat and a gentler dead bug.

How the films are made: `design/figure/README.md`.
