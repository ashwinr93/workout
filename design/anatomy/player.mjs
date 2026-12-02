// The model in the app's player (2026-12-02, "Yes, player first"): Now's row and squat, drawn into the player's video
// area as one more demo behind ‹ ›. A proof on staging and this Mac only: app.js imports this file when the model's
// demo is chosen, never before, and never on the live site (app.js, Model).
//
//   const ctl = await mount(box, "sarow" | "gobletsquat", { names: MUSCLES });  ctl.restart(); ctl.stop(); ctl.stats()
//
// What it draws is Now as agreed (design/anatomy/index.html, #now): the row's loop (the set-up held still, two counted
// reps, the close rep; prepareTeachPerson with Now's look) and the squat as B with step 7's option 3 (the whole man
// three-quarter from the front beside the hip and thigh from his right side, the near side's muscles only). Only the
// size changes: the picture is laid out for the box it is given, as the page lays it out for its 450x281 panel, and is
// laid out again when the box changes (the phone turned). The squat's halves keep the panel's shares (150 of 450).
import { EXERCISES } from "./exercises.mjs";
import { createRenderer } from "./gl.mjs";
import { SHOT, drawTeach, teachAt } from "./teach.mjs";
import { GROUNDS } from "./real.mjs";
import { prepareTeachPerson, loadPerson, personOf } from "./sheet.mjs";

export const GROUND = GROUNDS.paper.bg;
const SPLIT = 150 / 450;                                   // the squat's whole man: his share of the panel's width
const SQUAT = [{ cam: { yaw: -45, pitch: 6 }, body: "solid", share: SPLIT }, { cam: { yaw: 0, pitch: 5, fit: {}, path: false, sides: ["R"] }, body: null, share: 1 - SPLIT }];
const viewEx = (ex, cam) => (cam && cam.sides ? { ...ex, figure: { ...ex.figure, sides: cam.sides } } : ex);
let GL;

export async function mount(box, exId, { names = null } = {}) {
  GL ||= createRenderer();
  const ex = EXERCISES.find((e) => e.id === exId), option = exId === "gobletsquat" ? "nowSquat" : "now";
  const L = await loadPerson({ ...personOf(option), base: new URL("./", import.meta.url).href }), k = Math.max(1, Math.min(2, devicePixelRatio || 1));
  let parts = [], t0 = performance.now(), raf = 0, stopped = false, first = null, laidW = 0, laidH = 0;
  const gaps = [], stats = { first: null, frames: () => onTime(gaps) };
  // lay the picture out for the box: one canvas for the row, two side by side for the squat
  const layout = () => {
    const W = Math.round(box.clientWidth), H = Math.round(box.clientHeight); if (!W || !H || (W === laidW && H === laidH)) return; laidW = W; laidH = H;
    box.innerHTML = "";
    const plan = exId === "gobletsquat" ? SQUAT.map((q, i) => ({ ...q, w: i ? W - Math.round(W * SPLIT) : Math.round(W * SPLIT) })) : [{ cam: null, body: null, w: W }];
    parts = plan.map((q) => {
      const cv = document.createElement("canvas"); cv.width = q.w * k; cv.height = H * k;
      cv.style.cssText = `width:${q.w}px;height:${H}px;display:block`; box.append(cv);
      const sc = prepareTeachPerson(L, option, viewEx(ex, q.cam), { W: q.w, H, k, option: "raised", names, ...(q.cam ? { rep: q.cam } : {}) });
      return { cv, sc, body: q.body, shown: "" };
    });
  };
  // the moment: the row plays its whole loop; the squat, as Now's, its reps only (bare: no labels, as the page draws it)
  const T = (() => { const { lift, top, lower, bottom } = ex.tempo; return lift + top + lower + bottom; })();
  const momentAt = (y) => (exId === "gobletsquat" ? SHOT.setup + SHOT.turn + (y % T) : y);
  const frame = (now) => {
    if (stopped) return;
    raf = requestAnimationFrame(frame);
    if (stats.last) { gaps.push([now, now - stats.last]); while (gaps[0][0] < now - 5000) gaps.shift(); }
    stats.last = now;
    layout();
    const x = momentAt((now - t0) / 1000);
    for (const p of parts) {
      const m = teachAt(p.sc, x), key = exId === "gobletsquat" ? m.u + "|" + m.phase : m.key;
      if (key !== p.shown) { drawTeach(GL, p.cv, p.sc, x, exId === "gobletsquat" ? { bare: true, body: p.body } : {}); p.shown = key; }
    }
    if (stats.first === null) stats.first = performance.now();
  };
  box.style.background = GROUND;
  raf = requestAnimationFrame(frame);
  return {
    stats: () => ({ first: stats.first, frames: onTime(gaps), size: [laidW, laidH], parts: parts.map((p) => p.cv.width / k) }),
    restart() { t0 = performance.now(); for (const p of parts) p.shown = ""; },
    stop() { stopped = true; cancelAnimationFrame(raf); box.innerHTML = ""; },
  };
}

// the page's own count (index.html timeLoop): over the last 5 s, the frames on time against the room the display had
function onTime(gaps) {
  if (gaps.length < 30) return null;
  const g = gaps.map((x) => x[1]), med = g.slice().sort((a, b) => a - b)[g.length >> 1];
  const slots = g.map((x) => Math.max(1, Math.round(x / med)));
  return { onTime: slots.filter((n) => n === 1).length, room: slots.reduce((a, b) => a + b, 0), worst: Math.round(Math.max(...g)), every: Math.round(med) };
}
