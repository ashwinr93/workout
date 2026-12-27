# What's being worked on, in order

One place to look. Kept up to date by the session that runs the project; last updated 2026-12-27. Detail lives in the files named here, not in this one.

**The aim:** each exercise taught by our own film: a lesson of about a minute that follows the coach's voice, then a calm silent loop to train beside. YouTube demos stay until an exercise has its own.

## The path

| | Step | Why here | State |
|---|---|---|---|
| 1 | **One version of the app.** Bring the live app and the working copy back together | They drifted apart (each has work the other lacks), and everything later is built on the app | Joined and tested on the branch `merge-all` (self-test and all three browsers pass). Local `main` moves on to it once the old uncommitted edits in the main folder are settled |
| 2 | **Two finished lessons:** the Romanian deadlift, then the glute bridge with a dumbbell | The deadlift's format is approved. The bridge is in the beginner dumbbell plan, its positions are already filmed, and the plain glute bridge (in five plans) can reuse them | Deadlift: a few flaws to fix. Bridge: to build |
| 3 | **Lessons in the app, on staging** | Before making many, prove one works on a phone and on the TV: the film's voice against the coach's, one sound at a time, real text over the picture, download size, the credit for the anatomy data | The player plays them (branch `lessons-in-app`, on this Mac only; `docs/decisions.md`, Our own lessons); not yet tried on a phone or the TV. Staging is replaced only when a lesson can be tried there: it still carries the older body trials (kept on the branch `easier-harder`) |
| 4 | **The couch stretch and the one-arm row as lessons** | They test what the first two don't: a timed hold, getting in and out, one side at a time, a bench | Older films exist |
| 5 | **The woman's body** in the same lessons | Same mesh, so it should carry over; not tried on the new poses | Not started |
| 6 | **The remaining exercises, plan by plan:** the two dumbbell plans first, then the home plans, the warm-up and cool-down, the gym | The plans in use come first | Not started |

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
- The deadlift: the coach says "around mid-shin", the figure's weights stop just below the knee. Suggested: "just below your knees".

## Finished, replaced or parked

- **Follow-along redesign:** the flow, the coach's walkthrough and every exercise's text are done. Its last part, our own pictures, is this path.
- **The body drawn live on the phone** (`design/anatomy/`, `design/muscle-visuals.md`): replaced by the films. Its leg model still supplies muscle lengths, and Blender and the body files live there, so the folder stays. Its trial in the player is out of the code.
- **Parked:** shorter coaching once an exercise is familiar; an optional rest timer; a supported split squat and a gentler dead bug.

How the films are made: `design/figure/README.md`.
