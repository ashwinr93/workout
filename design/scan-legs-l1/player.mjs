// The model in the app's player (2026-12-02, "Yes, player first"): an exercise of exercises.mjs drawn into the player's
// video area as one more demo behind ‹ ›. A proof on staging and this Mac only: app.js imports this file when the model's
// demo is chosen, never before, and never on the live site (app.js, Model). A stretch's "hold" loop (the couch stretch)
// is laid out as a still loop is (teach.mjs holdAt).
//
//   const ctl = await mount(box, "sarow" | "gobletsquat" | "boxsquat" | …, { names: MUSCLES });  ctl.restart(); ctl.stop(); ctl.stats()
//
// How an exercise is taught and drawn is its own data (exercises.mjs `view`), so a new exercise needs no code here: a
// "shot" loop (the row: the set-up held still, two counted reps, the close rep, on one canvas) or a "still" loop (the
// squats: the whole man on a canvas the panel's size, his set-up camera filling it, then one move to framing B with his
// share on the left, view.split of the width, and the close view of the working muscles over the rest; teach.mjs STILL).
// Only the size changes: the picture is laid out for the box it is given, as the page lays it out for its 450x281 panel,
// and is laid out again when the box changes (the phone turned).
//
// Every file it loads carries the app's release stamp (CLAUDE.md, Releases), so a phone never mixes versions: app.js
// maps each module here (player-files.json) to its stamped URL before importing this file, and the textures take the
// same stamp from this file's own URL. stats().unstamped lists any file of this folder that came without one.
//
// Loading (round 11, second pass): the set-up, the first thing the loop shows and held still for seconds, is drawn as
// soon as its own scene is ready; everything else (the squat's close view, then every pose of the loop, drawn once out
// of sight so the first pass runs as smoothly as the rest) is prepared behind it, and the loop moves past the set-up
// only when all of it is done. The work runs in slices of SLICE ms between the page's own, paced by messages to itself,
// not by the display's frames, so it takes no longer at 30 frames a second (Low Power Mode) than at 60. If anything
// throws, or no picture has shown after WAIT, the panel says so and onFail tells the app, which goes back to the video.
import { EXERCISES } from "./exercises.mjs";
import { createRenderer } from "./gl.mjs";
import { drawTeach, teachAt, teachLength, setupLength, bodyAt } from "./teach.mjs";
import { GROUNDS } from "./real.mjs";
import { prepareTeachPersonSteps, loadPerson, personOf } from "./sheet.mjs";

export const GROUND = GROUNDS.paper.bg;
// a still loop's parts (exercises.mjs view): the whole man on a canvas the panel's size (his set-up camera fills it; B's is
// fitted to his share on the left), and the close view over the rest, shown as the camera reaches B (teach.mjs STILL)
const partsOf = (V) => (V.loop === "still" || V.loop === "hold"
  ? [{ cam: V.whole, setup: V.setup, body: "solid", whole: true }, { cam: { ...V.close, fit: V.close.fit || {}, path: false, sides: ["R"] }, body: null, over: true }]
  : [{ cam: null, body: null }]);
const SLICE = 12;                                          // ms of preparing or posing in one go, then the page's turn [m]
const WAIT = 20000;                                        // ms with no picture before the player gives up [m]
const viewEx = (ex, cam) => (cam && cam.sides ? { ...ex, figure: { ...ex.figure, sides: cam.sides } } : ex);
let GL;

export async function mount(box, exId, { names = null, onFail = null } = {}) {
  const mark = (what) => performance.mark("model " + what); mark("mount");
  const t0 = performance.now();
  GL ||= createRenderer(); mark("renderer");
  // how the exercise is taught and drawn is its own data (exercises.mjs view)
  const ex0 = EXERCISES.find((e) => e.id === exId); if (!ex0) throw new Error("no model for " + exId);
  const V = ex0.view, still = V.loop === "still" || V.loop === "hold", ex = still ? { ...ex0, loop: V.loop } : ex0, option = V.look, PARTS = partsOf(V);
  const me = new URL(import.meta.url), query = me.search;
  const L = await loadPerson({ ...personOf(option), base: new URL("./", me).href, query }); mark("person loaded");
  const k = Math.max(1, Math.min(2, devicePixelRatio || 1));
  const loop = teachLength(ex), hold = setupLength(ex) - 0.05;
  const look = (p) => (p.body ? { body: p.body } : {});
  let parts = [], raf = 0, stopped = false, failed = false, laidW = 0, laidH = 0, steps = null, ready = false, todo0 = 0, played = 0, shownAt = null;
  const gaps = [], first = [], stats = { first: null, picture: null, posed: null, moments: 0, last: 0 };
  first.t0 = null; first.done = false;
  // lay the picture out for the box: one canvas for the row; for the squat the whole man's canvas and the close view's
  // over its right two thirds
  const layout = () => {
    const W = Math.round(box.clientWidth), H = Math.round(box.clientHeight); if (!W || !H || (W === laidW && H === laidH)) return; laidW = W; laidH = H;
    hide(); box.innerHTML = ""; ready = false;
    const w0 = Math.round(W * (V.split || 1));
    const plan = PARTS.map((q) => (q.over ? { ...q, w: W - w0, x: w0 } : q.whole ? { ...q, w: W, cam: { ...q.cam, w: w0 } } : { ...q, w: W }));
    parts = plan.map((q) => {
      const cv = document.createElement("canvas"); cv.width = q.w * k; cv.height = H * k;
      cv.style.cssText = `width:${q.w}px;height:${H}px;display:block;visibility:hidden` + (q.over ? `;position:absolute;left:${q.x}px;top:0;opacity:0` : ""); box.append(cv);
      return { cv, q, sc: null, body: q.body, over: !!q.over, shown: "" };
    });
    steps = prepare(H); kick();
  };
  // The preparation, a slice at a time between the page's own work (a message to itself, not the display's frames, so
  // it takes as long at 30 frames a second as at 60): the first part's scene, its first moment drawn and shown, so the
  // set-up holds on screen while the rest is prepared (the squat's close view) and every other moment is posed once out
  // of sight; the loop moves past the set-up only when all are
  function* prepare(H) {
    mark("prepare start");
    const sceneOf = (p) => prepareTeachPersonSteps(L, option, viewEx(ex, p.q.cam), { W: p.q.w, H, k, option: "raised", names, ...(p.q.cam ? { rep: p.q.cam } : {}), ...(p.q.setup ? { setup: p.q.setup } : {}) });
    const [p0, ...rest] = parts;
    p0.sc = yield* sceneOf(p0); mark("first prepared");
    drawTeach(GL, p0.cv, p0.sc, 0, look(p0)); p0.shown = teachAt(p0.sc, 0).key; show(); mark("first picture"); yield;
    for (const p of rest) p.sc = yield* sceneOf(p);
    mark("prepare end");
    const todo = moments(); todo0 = todo.length; mark("moments listed"); yield;
    for (const [p, x] of todo) { drawTeach(GL, scratchOf(p), p.sc, x, look(p)); yield; }
    ready = true; mark("posed"); stats.posed = performance.now() - t0; stats.moments = todo0;
  }
  const scratchOf = (p) => { const c = (p.scratch ||= document.createElement("canvas")); if (c.width !== p.cv.width || c.height !== p.cv.height) { c.width = p.cv.width; c.height = p.cv.height; } return c; };
  let queued = false;
  const ch = new MessageChannel(), kick = () => { if (!queued && !stopped) { queued = true; ch.port2.postMessage(0); } };
  ch.port1.onmessage = () => {
    queued = false; if (stopped || !steps) return;
    const end = performance.now() + SLICE; let r;
    try { do r = steps.next(); while (!r.done && performance.now() < end); } catch (e) { return fail(e); }
    if (r.done) steps = null; else kick();
  };
  // one moment for each pose the loop will draw (the rep's moment and how the body is drawn: solid, the window, or one
  // over the other), in each part, found by walking the loop at 120 steps a second: drawing each once poses it and keeps
  // it (prepareTeachPerson's memo, and teach.mjs cutFrame's)
  const moments = () => {
    const out = [];
    for (const p of parts) {
      const seen = new Set();
      for (let y = 0; y < loop; y += 1 / 120) { const m = teachAt(p.sc, y), [a, b, f] = p.body ? [p.body, p.body, 0] : bodyAt(p.sc, m), key = Math.round(m.u * 1000) + (f >= 1 ? b : f > 0 ? a + b : a); if (!seen.has(key)) { seen.add(key); out.push([p, y]); } }
    }
    return out;
  };
  const hide = () => { if (shownAt !== null) played += (performance.now() - shownAt) / 1000; shownAt = null; };
  const show = () => {
    for (const p of parts) if (!p.over) p.cv.style.visibility = "";
    shownAt = performance.now(); if (stats.picture === null) stats.picture = shownAt - t0;
  };
  // something went wrong or took too long: say so where the picture would be, and tell the app (which goes back to the video)
  const fail = (why) => {
    if (failed || stopped) return; failed = true; mark("failed");
    console.error("model:", why, (why && why.stack) || ""); stopped = true; cancelAnimationFrame(raf); clearTimeout(watch);
    box.innerHTML = `<p style="margin:auto;padding:16px;text-align:center;font:500 15px -apple-system,system-ui,sans-serif;color:#3b342a">The model didn't load. The video demo is behind ‹.</p>`;
    onFail?.(String(why && why.message || why));
  };
  const watch = setTimeout(() => { if (stats.picture === null) fail("no picture after " + WAIT / 1000 + " s"); }, WAIT);
  const frame = (now) => {
    if (stopped) return;
    raf = requestAnimationFrame(frame);
    if (stats.last) { const g = [now, now - stats.last]; gaps.push(g); while (gaps[0][0] < now - 5000) gaps.shift(); if (first.t0 !== null && !first.done) { if (now - first.t0 <= loop * 1000) first.push(g); else first.done = true; } }
    stats.last = now;
    try {
      layout();
      if (shownAt === null) return;
      // until every moment is posed the loop holds on its set-up's last moment (the set-up holds still anyway)
      let x = played + (performance.now() - shownAt) / 1000;
      if (!ready && x > hold) { played = hold; shownAt = performance.now(); x = hold; }
      if (ready && first.t0 === null) first.t0 = now;
      for (const p of parts) {
        if (!p.sc) continue;
        const m = teachAt(p.sc, x);
        if (p.over) { const a = Math.max(0, Math.min(1, m.reveal)); p.cv.style.opacity = a; p.cv.style.visibility = a > 0 ? "" : "hidden"; if (!a) continue; }
        if (m.key !== p.shown) { drawTeach(GL, p.cv, p.sc, x, look(p)); p.shown = m.key; }
      }
      if (stats.first === null) stats.first = performance.now();
    } catch (e) { fail(e); }
  };
  box.style.background = GROUND;
  raf = requestAnimationFrame(frame);
  return {
    // picture: ms from mount to the first picture (the set-up); posed: ms until every moment is posed and the loop can
    // move past the set-up, and how many moments; first: when the first frame drew; frames: the last 5 s; firstPass: the
    // loop's first time through, from when it could move; unstamped: this folder's files that came without the release stamp
    stats: () => ({ first: stats.first, picture: stats.picture, posed: stats.posed, moments: stats.moments, frames: onTime(gaps), firstPass: first.done ? onTime(first, 0) : null, size: [laidW, laidH], parts: parts.map((p) => p.cv.width / k),
      failed, unstamped: performance.getEntriesByType("resource").map((e) => e.name).filter((u) => u.includes("/design/anatomy/") && !/[?&]v=/.test(u)) }),
    restart() { played = 0; if (shownAt !== null) shownAt = performance.now(); for (const p of parts) p.shown = ""; },
    stop() { stopped = true; cancelAnimationFrame(raf); clearTimeout(watch); ch.port1.onmessage = null; box.innerHTML = ""; },
  };
}

// the page's own count (index.html timeLoop): over the frames given, the frames on time against the room the display had
function onTime(gaps, least = 30) {
  if (gaps.length < least || !gaps.length) return null;
  const g = gaps.map((x) => x[1]), med = g.slice().sort((a, b) => a - b)[g.length >> 1];
  const slots = g.map((x) => Math.max(1, Math.round(x / med)));
  return { onTime: slots.filter((n) => n === 1).length, room: slots.reduce((a, b) => a + b, 0), worst: Math.round(Math.max(...g)), every: Math.round(med) };
}
