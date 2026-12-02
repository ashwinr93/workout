// The model in the app's player (2026-12-02, "Yes, player first"): Now's row and squat, drawn into the player's video
// area as one more demo behind ‹ ›. A proof on staging and this Mac only: app.js imports this file when the model's
// demo is chosen, never before, and never on the live site (app.js, Model).
//
//   const ctl = await mount(box, "sarow" | "gobletsquat", { names: MUSCLES });  ctl.restart(); ctl.stop(); ctl.stats()
//
// What it draws is Now as agreed (design/anatomy/index.html, #now): the row's loop (the set-up held still, two counted
// reps, the close rep; prepareTeachPerson with Now's look) and the squat as B with step 7's option 3 (the whole man
// three-quarter from the front beside the hip and thigh from his right side, the near side's muscles only), taught in
// one loop as the row is (round 11: teach.mjs STILL). Only the
// size changes: the picture is laid out for the box it is given, as the page lays it out for its 450x281 panel, and is
// laid out again when the box changes (the phone turned). The squat's halves keep the panel's shares (150 of 450).
//
// Every file it loads carries the app's release stamp (CLAUDE.md, Releases), so a phone never mixes versions: app.js
// maps each module here (player-files.json) to its stamped URL before importing this file, and the textures take the
// same stamp from this file's own URL. stats().unstamped lists any file of this folder that came without one.
//
// Round 10 (2026-12-02): every pose of the loop is drawn once, out of sight, before the loop shows, so its first pass
// runs as smoothly as the rest (the proof's first pass in landscape had dropped 23 of 423 frames while each new moment
// was posed). The posing is spread over frames, a slice at a time, so the rest of the page keeps its frames meanwhile.
import { EXERCISES } from "./exercises.mjs";
import { createRenderer } from "./gl.mjs";
import { drawTeach, teachAt, teachLength, bodyAt } from "./teach.mjs";
import { GROUNDS } from "./real.mjs";
import { prepareTeachPersonSteps, loadPerson, personOf } from "./sheet.mjs";

export const GROUND = GROUNDS.paper.bg;
const SPLIT = 150 / 450;                                   // the squat's whole man: his share of the panel's width
const SQUAT = [{ cam: { yaw: -45, pitch: 6 }, body: "solid", share: SPLIT }, { cam: { yaw: 0, pitch: 5, fit: {}, path: false, sides: ["R"] }, body: null, share: 1 - SPLIT }];
const SLICE = 10;                                          // ms of preparing and posing per frame before the loop shows [m]
const viewEx = (ex, cam) => (cam && cam.sides ? { ...ex, figure: { ...ex.figure, sides: cam.sides } } : ex);
let GL;

export async function mount(box, exId, { names = null } = {}) {
  const mark = (what) => performance.mark("model " + what); mark("mount");
  GL ||= createRenderer(); mark("renderer");
  // the squat plays its own taught loop (teach.mjs STILL): the set-up held still, counted reps, its muscles named
  const squat = exId === "gobletsquat", ex0 = EXERCISES.find((e) => e.id === exId), ex = squat ? { ...ex0, loop: "still" } : ex0, option = squat ? "nowSquat" : "now";
  const me = new URL(import.meta.url), query = me.search;
  const L = await loadPerson({ ...personOf(option), base: new URL("./", me).href, query }); mark("person loaded");
  const k = Math.max(1, Math.min(2, devicePixelRatio || 1));
  // the moment: each plays its whole loop; the squat's whole man is drawn solid throughout
  const loop = teachLength(ex), momentAt = (y) => y;
  const look = (p) => (p.body ? { body: p.body } : {});
  let parts = [], raf = 0, stopped = false, laidW = 0, laidH = 0, steps = null, todo0 = 0, played = 0, shownAt = null;
  const t0 = performance.now(), gaps = [], first = [], stats = { first: null, posed: null, moments: 0, last: 0 };
  first.t0 = null; first.done = false;
  // lay the picture out for the box: one canvas for the row, two side by side for the squat, hidden until posed
  const layout = () => {
    const W = Math.round(box.clientWidth), H = Math.round(box.clientHeight); if (!W || !H || (W === laidW && H === laidH)) return; laidW = W; laidH = H;
    hide(); box.innerHTML = "";
    const plan = squat ? SQUAT.map((q, i) => ({ ...q, w: i ? W - Math.round(W * SPLIT) : Math.round(W * SPLIT) })) : [{ cam: null, body: null, w: W }];
    parts = plan.map((q) => {
      const cv = document.createElement("canvas"); cv.width = q.w * k; cv.height = H * k;
      cv.style.cssText = `width:${q.w}px;height:${H}px;display:block;visibility:hidden`; box.append(cv);
      return { cv, sc: null, q, body: q.body, shown: "" };
    });
    steps = prepare(H);
  };
  // the preparation in small steps, a slice of them each frame, so the page keeps answering while the model is prepared:
  // each part's scene (sheet.mjs prepareTeachPersonSteps), then every moment posed once before the loop shows
  function* prepare(H) {
    mark("prepare start");
    for (const p of parts) p.sc = yield* prepareTeachPersonSteps(L, option, viewEx(ex, p.q.cam), { W: p.q.w, H, k, option: "raised", names, ...(p.q.cam ? { rep: p.q.cam } : {}) });
    mark("prepare end");
    const todo = moments(); todo0 = todo.length; mark("moments listed"); yield;
    for (const [p, x] of todo) { drawTeach(GL, p.cv, p.sc, x, look(p)); yield; }
    mark("posed");
  }
  // one moment for each pose the loop will draw (the rep's moment and how the body is drawn: solid, the window, or one
  // over the other), in each part, found by walking the loop at 120 steps a second: drawing each once poses it and keeps
  // it (prepareTeachPerson's memo, and teach.mjs cutFrame's)
  const moments = () => {
    const out = [];
    for (const p of parts) {
      const seen = new Set();
      for (let y = 0; y < loop; y += 1 / 120) { const m = teachAt(p.sc, momentAt(y)), [a, b, f] = p.body ? [p.body, p.body, 0] : bodyAt(p.sc, m), key = Math.round(m.u * 1000) + (f >= 1 ? b : f > 0 ? a + b : a); if (!seen.has(key)) { seen.add(key); out.push([p, momentAt(y)]); } }
    }
    return out;
  };
  const hide = () => { if (shownAt !== null) played += (performance.now() - shownAt) / 1000; shownAt = null; };
  const show = (now) => {
    for (const p of parts) { p.shown = ""; p.cv.style.visibility = ""; }
    shownAt = now; if (stats.posed === null) { stats.posed = now - t0; stats.moments = todo0; first.t0 = now; }
  };
  const frame = (now) => {
    if (stopped) return;
    raf = requestAnimationFrame(frame);
    if (stats.last) { const g = [now, now - stats.last]; gaps.push(g); while (gaps[0][0] < now - 5000) gaps.shift(); if (first.t0 !== null && !first.done) { if (now - first.t0 <= loop * 1000) first.push(g); else first.done = true; } }
    stats.last = now;
    layout();
    if (steps) {
      const end = performance.now() + SLICE;
      let r; do r = steps.next(); while (!r.done && performance.now() < end);
      if (r.done) { steps = null; show(now); }
      return;
    }
    if (shownAt === null) return;
    const x = momentAt(played + (now - shownAt) / 1000);
    for (const p of parts) {
      const m = teachAt(p.sc, x), key = m.key;
      if (key !== p.shown) { drawTeach(GL, p.cv, p.sc, x, look(p)); p.shown = key; }
    }
    if (stats.first === null) stats.first = performance.now();
  };
  box.style.background = GROUND;
  raf = requestAnimationFrame(frame);
  return {
    // first: when the first frame showed; posed: ms from mount to the loop showing, and how many moments were posed;
    // frames: the last 5 s; firstPass: the loop's first time through, from when it showed; unstamped: this folder's
    // files that came without the release stamp
    stats: () => ({ first: stats.first, posed: stats.posed, moments: stats.moments, frames: onTime(gaps), firstPass: first.done ? onTime(first, 0) : null, size: [laidW, laidH], parts: parts.map((p) => p.cv.width / k),
      unstamped: performance.getEntriesByType("resource").map((e) => e.name).filter((u) => u.includes("/design/anatomy/") && !/[?&]v=/.test(u)) }),
    restart() { played = 0; if (shownAt !== null) shownAt = performance.now(); for (const p of parts) p.shown = ""; },
    stop() { stopped = true; cancelAnimationFrame(raf); box.innerHTML = ""; },
  };
}

// the page's own count (index.html timeLoop): over the frames given, the frames on time against the room the display had
function onTime(gaps, least = 30) {
  if (gaps.length < least || !gaps.length) return null;
  const g = gaps.map((x) => x[1]), med = g.slice().sort((a, b) => a - b)[g.length >> 1];
  const slots = g.map((x) => Math.max(1, Math.round(x / med)));
  return { onTime: slots.filter((n) => n === 1).length, room: slots.reduce((a, b) => a + b, 0), worst: Math.round(Math.max(...g)), every: Math.round(med) };
}
