// Stage 5: one panel that teaches the exercise in three shots, from the one pose description in exercises.mjs.
// 1. The set-up, held still: the whole person, the kit and the weight hanging, every contact marked and named.
// 2. The rep, whole person, at the text's pace: the dumbbell's path with both ends, one rep counted as one rep.
// 3. The muscle close-up as stage 4's third round has it (the still framing, light ground, the muscle map's names).
// Then back out to the set-up. The working arm is said on the picture throughout.
import { prepareFigure, drawFigure } from "./figure.mjs";
import { prepareMove, moveAt, between, drawLabels } from "./real.mjs";
import { solve, at, repAt, camera } from "./engine.mjs";
import { LANDMARK } from "./skeleton.mjs";
import { BENCH } from "./exercises.mjs";

// The options differ only in the camera of shots 1 and 2 (yaw from behind, + to the right; pitch from above)
export const TEACH = {
  side: { label: "A · Today's view", note: "the set-up and the rep from behind and to the right, a little from above, as stage 3 chose",
    setup: { yaw: 25, pitch: 15 }, rep: { yaw: 25, pitch: 15 } },
  raised: { label: "B · From the side, raised", note: "both shots square to the bench and higher, so its top and the floor beside it show",
    setup: { yaw: 12, pitch: 35 }, rep: { yaw: 12, pitch: 35 } },
  mixed: { label: "C · Set-up from above, rep from the side", note: "the set-up from higher still, then the camera comes down level with the bench for the rep, so the dumbbell's path is drawn square on",
    setup: { yaw: 10, pitch: 50 }, rep: { yaw: 0, pitch: 12 } },
};
// how long each part of the loop lasts (s); the reps run at the exercise's tempo
export const SHOT = { setup: 3.2, turn: 1.0, reps: 2, glideIn: 1.4, closeReps: 1, glideOut: 1.4 };
const ease = (x) => { const v = Math.max(0, Math.min(1, x)); return v * v * (3 - 2 * v); };
const repLength = (ex) => { const { lower, bottom, lift, top } = ex.tempo; return lower + bottom + lift + top; };
export const teachLength = (ex) => SHOT.setup + SHOT.turn + SHOT.reps * repLength(ex) + SHOT.glideIn + SHOT.closeReps * repLength(ex) + SHOT.glideOut;

// What each contact is, where it is on the body, and the plane it rests in (the bench's top or the floor), from the pose
const SIDE_NAME = { R: "Right", L: "Left" };
export function contactsOf(ex, F) {
  const top = BENCH.top, L = (n, s) => at(F, LANDMARK[n], s), out = [];
  const work = ex.figure.sides[0], other = work === "R" ? "L" : "R";
  if (ex.id === "sarow") {
    out.push({ what: `${SIDE_NAME[other]} hand`, kind: "ring", plane: top, c: L("palm", other), r: 6 });
    const k = L("kneeFront", other), s = L("shinFront", other);
    out.push({ what: `${SIDE_NAME[other]} knee`, kind: "ring", plane: top, c: [(k[0] * 2 + s[0]) / 3, top, (k[2] * 2 + s[2]) / 3], r: 7 });
    out.push({ what: `${SIDE_NAME[work]} foot`, kind: "print", plane: 0, pts: ["heelIn", "ballIn", "toe", "ballOut", "heelOut"].map((n) => L(n, work)) });
  }
  return out;
}

// The scene: stage 4's third-round scene (still framing, light ground) for the close-up, and a whole-person framing for
// each of the two cameras, each fitted to the whole rep as stage 3 fits its figure
export function prepareTeach(ex, { W, H, k = 2, option = "side", names = null }) {
  const sc = prepareMove(ex, { W, H, k, version: "glide", ground: "paper", framing: "fixed", names }), O = TEACH[option];
  const framing = (spec) => {
    const cam = { yaw: spec.yaw, pitch: spec.pitch };
    let fit = prepareFigure({ ...ex, figure: { ...ex.figure, cam } }, { W, H, look: "form", k, pad: 10 }).fit, anchor = sc.whole.anchor;
    // a closer look: the camera centred on a landmark (the working hand's grip) at `zoom` times the whole person's scale
    if (spec.zoomOn) { anchor = at(solve(ex.pose(0)), LANDMARK[spec.zoomOn], ex.figure.sides[0]); const scale = fit.scale * spec.zoom, q = camera(cam, scale).to(anchor); fit = { scale, ox: W / 2 - q[0], oy: H / 2 - q[1] }; }
    const f = { cam, fit, anchor }, q = camera(cam, fit.scale, fit.ox, fit.oy).to(f.anchor); f.screen = [q[0], q[1]]; return f;
  };
  const setup = framing(O.setup), rep = framing(O.rep);
  return { ...sc, teach: option, setupF: setup, repF: rep, contacts0: contactsOf(ex, solve(ex.pose(0))), work: sc.work, sideName: SIDE_NAME[ex.figure.sides[0]] };
}
// two framings at g (0 a, 1 b), with the point they hold
const STEPS = 36;
function mix(a, b, g) { const m = between(a, b, g); return { ...m, anchor: a.anchor, screen: [0, 1].map((i) => a.screen[i] + (b.screen[i] - a.screen[i]) * g) }; }

// The moment t (s) of the loop: which shot, the rep's moment u and phase, which rep, the camera, and how strong each mark is
export function teachAt(sc, t) {
  const ex = sc.ex, T = repLength(ex), L = teachLength(ex), x = ((t % L) + L) % L;
  const s1 = SHOT.setup, s2 = s1 + SHOT.turn, s3 = s2 + SHOT.reps * T, s4 = s3 + SHOT.glideIn, s5 = s4 + SHOT.closeReps * T;
  let shot, u = 0, phase = "lift", rep = 0, whole, w = 0, marks = 0, g = 0, part = null, into = 0;
  if (x < s1) { shot = "setup"; whole = sc.setupF; marks = Math.min(1, x / 0.4); }
  else if (x < s2) { shot = "turn"; g = ease((x - s1) / SHOT.turn); whole = mix(sc.setupF, sc.repF, g); marks = 1 - Math.min(1, (x - s1) / 0.5); }
  else if (x < s3) {
    shot = "rep"; whole = sc.repF; const y = x - s2; rep = Math.floor(y / T) + 1; ({ u, phase } = repAt(ex, y));
    const { lift, top, lower } = ex.tempo, r = y % T; part = r < lift ? "lift" : r < lift + top ? "top" : r < lift + top + lower ? "lower" : "bottom";
    into = r / T;
  } else if (x < s4) { shot = "in"; whole = sc.repF; w = ease((x - s3) / SHOT.glideIn); }
  else if (x < s5) { shot = "close"; whole = sc.repF; w = 1; ({ u, phase } = repAt(ex, x - s4)); }
  else { shot = "out"; whole = sc.setupF; w = 1 - ease((x - s5) / SHOT.glideOut); marks = Math.max(0, ((x - s5) / SHOT.glideOut - 0.7) / 0.3); }
  // the rep is drawn at the same 36 positions from bottom to top as every other panel on the page, so each is posed once
  u = Math.round(u * STEPS) / STEPS;
  const atScene = moveAt({ ...sc, whole }, w, u);
  // the rep's path shows through the rep only: not in the set-up, where the weight just hangs
  atScene.pathAlpha = shot === "rep" ? Math.min(1, (x - s2) / 0.4) : shot === "in" ? Math.max(0, 1 - 2 * w) : 0;
  const key = `${shot}|${Math.round(u * 1000)}|${phase}|${(g + w).toFixed(3)}|${marks.toFixed(2)}|${rep}|${part}|${Math.round(into * 60)}`;
  return { shot, u, phase, rep, part, into, w, g, marks, at: atScene, key, x };
}

// What the line under the picture says: the row's own cues (library.js, passed in), in the order the loop shows them:
// the set-up line through the set-up, then each cue as the rep reaches it; the close-up keeps stage 4's muscle line
export function captionOf(ex, m, cues) {
  if (!cues) return "";
  if (m.shot === "setup" || m.shot === "turn" || m.shot === "out") return cues[0];
  if (m.shot === "rep") return m.part === "lift" ? cues[1] : m.part === "top" ? cues[2] : cues[3];
  return ex.say[m.phase];
}

const INK = "#3b342a", BG = "#f6f1e7", FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif";
// a pill of text with its top-left corner at (x, y)
function pill(ctx, text, x, y, { size = 11, weight = 600, alpha = 1, fill = BG, ink = INK } = {}) {
  ctx.font = `${weight} ${size}px ${FONT}`; const w = Math.ceil(ctx.measureText(text).width) + 12, h = size + 9;
  ctx.globalAlpha = alpha * 0.92; ctx.fillStyle = fill; ctx.beginPath(); ctx.roundRect(x, y, w, h, 4); ctx.fill();
  ctx.globalAlpha = alpha; ctx.strokeStyle = ink; ctx.lineWidth = 0.75; ctx.stroke();
  ctx.fillStyle = ink; ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillText(text, x + 6, y + h / 2 + 0.5);
  return [x, y, x + w, y + h];
}
// The contact marks: a ring flat on the bench round the hand and the knee, the foot's print on the floor, each named
// beside it on the first side that is clear; in the dumbbell path's ink
export function contactMarks(at, contacts) {
  const to = (p) => at.C.to(p), out = [];
  for (const c of contacts) {
    let pts;
    if (c.kind === "ring") { pts = []; for (let i = 0; i <= 32; i++) { const a = (i / 32) * 2 * Math.PI; pts.push(to([c.c[0] + c.r * Math.cos(a), c.plane, c.c[2] + c.r * Math.sin(a)])); } }
    else { const m = c.pts.reduce((a, p) => a.map((v, i) => v + p[i] / c.pts.length), [0, 0, 0]); pts = c.pts.map((p) => to([m[0] + (p[0] - m[0]) * 1.25, 0, m[2] + (p[2] - m[2]) * 1.25])); pts.push(pts[0]); }
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    out.push({ what: c.what, pts, box: [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)] });
  }
  return out;
}
const LABEL_SIZE = 11;
export function placeMarkLabels(marks, W, H, taken = [], centre = [W / 2, H / 2]) {
  const h = LABEL_SIZE + 9, wOf = (t) => Math.ceil(t.length * LABEL_SIZE * 0.58) + 12, boxes = [...taken], out = [];
  const hit = (b) => b[0] < 4 || b[1] < 4 || b[2] > W - 4 || b[3] > H - 4 || boxes.some((o) => b[0] < o[2] + 3 && b[2] > o[0] - 3 && b[1] < o[3] + 3 && b[3] > o[1] - 3);
  for (const m of marks) {
    const w = wOf(m.what), [x0, y0, x1, y1] = m.box, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    const spots = [[cx - w / 2, y1 + 4], [cx - w / 2, y0 - 4 - h], [x1 + 6, cy - h / 2], [x0 - 6 - w, cy - h / 2], [x1 + 6, y1 + 2], [x0 - 6 - w, y1 + 2], [x1 + 6, y0 - h - 2], [x0 - 6 - w, y0 - h - 2]];
    // the clear spot furthest out from the middle of the figure, so the words sit off the body
    const away = (b) => Math.hypot((b[0] + b[2]) / 2 - centre[0], (b[1] + b[3]) / 2 - centre[1]);
    const s = spots.map(([x, y]) => [x, y, x + w, y + h]).filter((b) => !hit(b)).sort((p, q) => away(q) - away(p))[0] || [cx - w / 2, y1 + 4, cx - w / 2 + w, y1 + 4 + h];
    boxes.push(s); out.push({ ...m, label: s });
  }
  return out;
}
// the working arm, said at the top left; and through the rep, which rep it is and where in it the weight is
export function workingText(sc) { return `${sc.sideName} arm working · all reps, then switch`; }
// (top left; while the camera is in on the muscles, whose names sit at the panel's sides, it moves to the bottom left)
export function chipBoxes(sc, m) {
  const w = Math.ceil(workingText(sc).length * LABEL_SIZE * 0.58) + 12, h = LABEL_SIZE + 9, y = m.w > 0.5 ? sc.H - 6 - h : 8;
  const out = { side: [8, y, 8 + w, y + h], sideAlpha: m.w > 0 ? Math.abs(2 * m.w - 1) : 1 };
  if (m.shot === "rep") out.rep = [8, out.side[3] + 4, 8 + 150, out.side[3] + 4 + 30];
  return out;
}

// the middle of the figure on screen: halfway between the hips and the shoulders, at the start of the lift
const figureCentre = (at) => { const F = solve(at.ex.pose(0)), p = [0, 1, 2].map((i) => (F.P.femurR[i] + F.P.femurL[i] + F.P.humerusR[i] + F.P.humerusL[i]) / 4), q = at.C.to(p); return [q[0], q[1]]; };
export function drawTeach(R, out, sc, t) {
  const m = teachAt(sc, t), at = m.at;
  drawFigure(R, out, at, m.u, m.phase);
  if (m.w > 0) drawLabels(out, at, m.u);
  const ctx = out.getContext("2d"), k = sc.k;
  ctx.save(); ctx.setTransform(k, 0, 0, k, 0, 0); ctx.lineJoin = "round"; ctx.lineCap = "round";
  const chips = chipBoxes(sc, m);
  if (m.marks > 0) {
    const marks = placeMarkLabels(contactMarks(at, sc.contacts0), sc.W, sc.H, [chips.side], figureCentre(at));
    for (const mk of marks) {
      ctx.beginPath(); mk.pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])));
      ctx.globalAlpha = 0.9 * m.marks; ctx.strokeStyle = BG; ctx.lineWidth = 3.6; ctx.stroke();
      ctx.strokeStyle = INK; ctx.lineWidth = 1.6; ctx.stroke();
      pill(ctx, mk.what, mk.label[0], mk.label[1], { alpha: m.marks });
    }
  }
  pill(ctx, workingText(sc), chips.side[0], chips.side[1], { alpha: chips.sideAlpha });
  if (m.shot === "rep") drawRepChip(ctx, sc, m, chips.rep);
  ctx.restore();
}
// "Rep 1", and one rep's three parts as a strip in proportion to their time (up, hold at the top, down slowly), the part
// the weight is in filled
function drawRepChip(ctx, sc, m, box) {
  const [x0, y0] = box, { lift, top, lower, bottom } = sc.ex.tempo, T = lift + top + lower + bottom;
  ctx.globalAlpha = 1; ctx.font = `700 12px ${FONT}`; ctx.fillStyle = INK; ctx.textAlign = "left"; ctx.textBaseline = "top";
  ctx.fillText(`Rep ${m.rep}`, x0 + 1, y0);
  const sx = x0 + 44, wAll = 104, yb = y0 + 3, hb = 7;
  const parts = [["up", lift], ["hold", top], ["down", lower + bottom]];
  let x = sx;
  ctx.font = `600 9.5px ${FONT}`; ctx.textAlign = "center";
  for (const [name, d] of parts) {
    const w = (d / T) * wAll, from = (x - sx) / wAll * T, fill = Math.max(0, Math.min(1, (m.into * T - from) / d));
    ctx.globalAlpha = 0.9; ctx.strokeStyle = INK; ctx.lineWidth = 0.8; ctx.strokeRect(x + 0.5, yb, w - 1, hb);
    ctx.fillStyle = INK; ctx.globalAlpha = 0.85; ctx.fillRect(x + 0.5, yb, (w - 1) * fill, hb);
    ctx.globalAlpha = 1; ctx.fillText(name, x + w / 2, yb + hb + 2);
    x += w;
  }
}
