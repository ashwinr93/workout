---
name: add-demo-video
description: Use when adding a new exercise to Workout Coach's library, or adding, swapping or re-trimming an exercise's YouTube demo video. Covers finding ad-free demos, choosing start/end trims, writing the exercise data and description, credits and tests.
---

# Adding or swapping a demo video

Scripts run from the repo root with `TMPDIR=/private/tmp/claude-501/pwtmp` (Playwright needs it on this Mac).

1. **Find candidates** (YouTube search). Prefer short, clear, side-on demos of exactly one movement (two movements → two exercises, or one demo showing both).
2. **Ad scan:** `node tests/e2e/ad-scan.mjs --talk <ids>`. It reads each video's YouTube watch page, one every 4 seconds; don't speed it up or run two at once (YouTube refuses with HTTP 429 for a while). Use only those it calls "clean": reject "AD" (ad-free demos only; no ad-blocker workarounds), and treat "?" or "CHECK IS BLIND" as not checked, never as clean: run it again later. Seeing no ad in the app's player proves nothing (`docs/decisions.md`, Ad-free demos). The output also says which have someone talking: `voice: true`.
3. **Vet:** `node tests/e2e/vet.mjs --out <dir> <ids>` gives title, channel, length and a frame sheet (about every second). Pick `start`/`end` past logos, title cards, chatter and "subscribe" end cards, and write the description from what the frames show, in the order shown.
4. **Check the trims:** `node tests/e2e/trims.mjs --out <dir> <ids>` shows the real player's frames at the start, +1 s, +2.5 s and just before the end. The first must already show the exercise (no logo, intro or other exercise); the last must show no end cards. `--at 40,42,44` probes exact seconds. Run it with no ids to check every demo before a release.
5. **Thumbnail:** `node tools/thumbs.mjs` flags a black first frame; `--write` picks a brighter still (`thumb` on the video).
6. **Exercise data** in `library.js` (fields listed in CLAUDE.md, "Exercise data"):
   - `videos`: main first, then alternates `{ id, label?, start?, end?, voice? }`. A demo showing a different variant (pigeon vs figure-4, floor vs bench…) gets its own `name`/`key`/description/`stop`; one that only sets up differently gets just its own `setup` (see `docs/decisions.md`, Demo variants).
   - `equip`, `type`, `level`, `easier`/`harder` (symmetric), `muscles` (`{ main, help }`, names from `MUSCLES`), so the AI prompt describes it.
   - `easyOn`/`loads`: check each joint claim against a published biomechanics or physio source. Never guess. A joint is never in both.
   - `key`, the description, `stop`: follow the change-coach-wording skill (sources in `docs/sources.md`), record the new clips, then compare and stamp the demo (`tests/e2e/demo-text.mjs`).
   - `sync` (optional; nearly every demo has it): the seconds that show each line (format above `lineParts` in library.js; why, in `docs/decisions.md`, Picture and coach together). Read the seconds off frames filmed while it plays: a paused jump can show an old frame. A timed exercise needs only its getting-in (`setup`, `at.setup`), the hold itself (`reps`, 8 s or more) and `go`, the second to be at when the hold starts; the movement lines get no moments. Then film it with `node tests/e2e/follow.mjs --out <dir> <key>` and check every row's picture shows its line (a timed one: getting in, then in the hold from "Go." to the end). Marks are part of the demo's stamp, and a re-trim or a changed line needs them checked again.
7. **Credits:** `node tools/credits.mjs` rebuilds the README's demo credits.
8. **Test:** the self-test (CLAUDE.md, Testing) and `real-browsers.mjs --quick`; the walkthrough too if the exercise is in a ready-made plan's workout.
