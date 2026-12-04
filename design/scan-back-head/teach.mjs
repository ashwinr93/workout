// Stage 5: one panel that teaches the exercise in three shots, from the one pose description in exercises.mjs.
// 1. The set-up, held still: the whole person, the kit and the weight hanging, every contact marked and named.
// 2. The rep, whole person, at the text's pace: the dumbbell's path with both ends, one rep counted as one rep.
// 3. The muscle close-up as stage 4's third round has it (the still framing, light ground, the muscle map's names).
// Then back out to the set-up. The working arm is said on the picture throughout.
import { prepareFigure, drawFigure, paintMuscles, bodyBuffer } from "./figure.mjs";
import { prepareMoveSteps, run, moveAt, between, drawLabels, mainBox, coverMap, greenAround, LABEL_R, LABEL_FILL, GROUNDS } from "./real.mjs";
import { solve, at, repAt, EASES, camera } from "./engine.mjs";
import { LANDMARK, JOINT } from "./skeleton.mjs";
import { BENCH, SQUAT_VIEW } from "./exercises.mjs";
import { BODY_PART, BODY_INDEX, ROW_VIEW } from "./skin.mjs";

// Second round: the body is drawn solid in the two shots whose subject is the body (the set-up and the rep), so a nearer
// limb covers a farther one and the hands read as hands. The set-up is seen from the front and to the right, where the
// supporting arm shows from shoulder to hand beside the working arm (from the right side the working arm hangs exactly
// over it); REP_CAM is the rep square on, so the dumbbell's path is drawn at full size (the fourth round's options
// below change only the rep's camera). Yaw from behind, + to the right; pitch from above.
export const SETUP_CAM = { yaw: -25, pitch: 15 }, REP_CAM = { yaw: 0, pitch: 12 };
// the closer look at the working hand inside the set-up: from the side, level with the hand, so the handle lies across the
// inset as it lies along the bench, and the fist shows its back and its fingers round the handle
export const HAND_CAM = { yaw: 0, pitch: 0, zoom: 2.5 };
// The owner's pick (third round, "B, smooth edges"): one loop, the round-two option B. Round two's A (the body alone
// until the close rep, repBody "solid") is in muscle-visuals.md's record; the code still draws it if asked.
// The rep's camera. `rep` is the camera at the bottom of the rep; with `top`, its pitch at the top of the lift, the camera
// tilting up with the weight's height and back down as it lowers. The fourth round put three side by side
// (design/muscle-visuals.md, with how each angle was measured); the owner picked the raised view ("Fixed, raised"). The
// other two stay here: the fixed view is the baseline check.mjs measures the raised one against, and the rising one is
// kept so its record can be replayed, though nothing on the page draws it.
export const REP_CAMS = {
  fixed: REP_CAM,                       // square on from 12°: rounds two and three
  rising: { ...REP_CAM, top: 36 },      // 12° at the bottom to 36° at the top, where the window is as big as at the bottom
  raised: { yaw: -10, pitch: 40 },      // the highest view keeping 90% of the dumbbell's rise, turned toward the supporting arm
};
export const TEACH = {
  raised: { label: "Single-arm row, taught in one loop", note: "the set-up solid; the rep seen from 40° above and turned a little toward the supporting arm, the working muscles through the trunk's skin; then the close rep (the owner's picks)",
    setup: SETUP_CAM, rep: REP_CAMS.raised, repBody: "cut", inset: HAND_CAM, body: "model" },
};
// The model's body (stage 6, round three; the owner: "B, ease the chest"): MakeHuman's young man with its muscle slider at
// the top, its region muscle shapes all the way and its chest at half (skin.mjs, "builtChest50"), a warm tan skin shaded
// for its form, outlined at its silhouette, in navy gym shorts (gl.mjs, uSkinLook). Its deeper chest and shoulders hide
// more of the supporting arm, so the rep is seen turned 17° toward it, not 10° (check.mjs, stage 6), and its bigger
// floor-side thigh hid half the knee on the bench, so the set-up is seen turned 30°, not 25° (the knee 66-83% shown, the
// arm, hand and foot as before; check.mjs, stage 5). A TEACH option with body "model" draws it; prepareTeach's `shape`,
// `look`, `rep` and `setup` override it (today's grey body: shape "today", look null).
export const SKIN_TONE = "#c49a7c", SHORTS_COLOUR = "#3e4a5e";
export const MODEL_BODY = { shape: "builtChest50", look: { skin: SKIN_TONE, shorts: SHORTS_COLOUR }, rep: { ...REP_CAMS.raised, yaw: REP_CAMS.raised.yaw - 7 },
  setup: { ...SETUP_CAM, yaw: SETUP_CAM.yaw - 5 } };
// Stage 9: the shapes fitted to ANSUR II (skin.mjs, "fitted" and "fittedLean") have a fuller working arm and more over
// the back, and from the model's view the arm covers the window at the top of the pull (60% of round five's muscle shown
// on "fitted", 67% on "fittedLean"). Their rep is seen turned back toward square on, the least turn that shows at least
// 80% with a margin (check.mjs, stage 9): "fitted" not turned at all, 83-96%; "fittedLean" turned 6°, 84-95%. What it
// costs: the supporting arm shows less (16-38% on "fitted", 29-44% on "fittedLean", against half on the model's body). A
// real choice, put to the owner (design/muscle-visuals.md, Stage 9). The owner picked "fittedLean" (2026-12-01: "Go with
// B"): it is Now's body (sheet.mjs OPTIONS.now), seen from its own rep camera here and MODEL_BODY's set-up camera.
// MODEL_BODY itself stays the body stages 5 and 6 drew.
// (fittedLean's, the body the player draws: skin.mjs ROW_VIEW, each body's own)
export const SHAPE_REP = { fitted: { ...REP_CAMS.raised, yaw: 0 }, fittedLean: { ...REP_CAMS.raised, ...ROW_VIEW } };
// how long each part of the loop lasts (s); the reps run at the exercise's tempo
export const SHOT = { setup: 3.2, turn: 1.0, reps: 2, glideIn: 1.4, closeReps: 1, glideOut: 1.4 };
const ease = (x) => { const v = Math.max(0, Math.min(1, x)); return v * v * (3 - 2 * v); };
const repLength = (ex) => { const { lower, bottom, lift, top } = ex.tempo; return lower + bottom + lift + top; };
export const teachLength = (ex) => (ex.loop === "hold" ? holdLength(ex) : ex.loop === "still" ? stillSetup(ex) + STILL.turn + (STILL.reps + STILL.closeReps) * repLength(ex) + STILL.out
  : SHOT.setup + SHOT.turn + SHOT.reps * repLength(ex) + SHOT.glideIn + SHOT.closeReps * repLength(ex) + SHOT.glideOut);
// how long the loop's set-up holds still before anything moves (s)
export const setupLength = (ex) => (ex.loop === "still" || ex.loop === "hold" ? stillSetup(ex) : SHOT.setup);
// a still loop's set-up: STILL.setup, or the exercise's own (exercises.mjs view.setupTime: 2 s a set-up line)
const stillSetup = (ex) => (ex.view && ex.view.setupTime) || STILL.setup;
// how far into the move the close view starts to show (exercises.mjs view.enter): once the whole man is inside his share
export const enterOf = (ex) => (ex.view && ex.view.enter) || STILL.enter;
// The squat's loop (2026-12-02, the owner's rule: the squat taught in one loop as the row is), drawn in two parts: the
// whole man, on a canvas the size of the whole panel, and the close view of the hip and thigh over its right two thirds
// (framing B, exercises.mjs loop "still"). The set-up gives the whole panel to the whole man (his set-up camera, `setupF`),
// held still, standing with the weight at the chest, the feet marked on the floor and its set-up lines said in turn
// (`line` s each); then in one move (`turn` s) his camera goes to B's (`repF`, fitted to the left third) as the close view
// fades in over the rest once he is inside his third (`reveal`, from `enter` of the move on: its ground is opaque, so
// it never veils him; check.mjs asserts it); two counted reps, each from standing (down, the bottom, up, the top), the close view's
// window opening as the first begins (`fade` s); one more rep with the close view's main muscles named, the window closing
// on its top; then the same move back (`out` s) and round again. The close view's camera never moves.
export const STILL = { setup: 6.0, line: 2.0, turn: 1.0, reps: 2, closeReps: 1, out: 1.0, fade: 0.6, enter: 0.85 };
// the goblet squat's set-up camera (exercises.mjs SQUAT_VIEW)
export const SQUAT_SETUP = SQUAT_VIEW.setup;

// What each contact is, where it is on the body, and the plane it rests in (the bench's top or the floor), from the pose:
// the exercise's own marks (exercises.mjs view.marks)
const SIDE_NAME = { R: "Right", L: "Left" }, LM_NAME = { palm: "hand", kneeFront: "knee", instep: "foot" };
export function contactsOf(ex, F, body = null) {
  const L = (n, s) => at(F, LANDMARK[n], s);
  return ((ex.view && ex.view.marks) || []).map((mk) => {
    if (mk.kind === "print") return { what: `${SIDE_NAME[mk.side]} foot`, kind: "print", plane: 0, pts: body ? soleOutline(body, mk.side) : ["heelIn", "ballIn", "toe", "ballOut", "heelOut"].map((n) => L(n, mk.side)) };
    const lms = [].concat(mk.lm), what = `${SIDE_NAME[mk.side]} ${LM_NAME[lms[0]] || lms[0]}`;
    if (lms.length === 1) return { what, kind: "ring", plane: mk.plane, c: L(lms[0], mk.side), r: mk.r };
    const ps = lms.map((n) => L(n, mk.side)), mean = (i) => ps.reduce((a, p) => a + p[i], 0) / ps.length;
    return { what, kind: "ring", plane: mk.plane, c: [mean(0), mk.plane, mean(2)], r: mk.r };
  });
}

// The foot's print (2026-12-03, the owner: "what are the triangles in the shoe at the start of the animation?"): the
// shoe's sole as an outline on the floor, from the posed skin (vb, stride 10) at the set-up: the foot's skin within
// PRINT.under of its lowest point, seen from above, its farthest point in each of PRINT.bins directions round its middle
// (so the arch's waist stays), smoothed, and moved out by the shoe's upper and the sole's wall (finish.mjs FINISH.shoes)
// and PRINT.gap, so it lies just round the sole; drawn on the floor under the picture, so the shoe hides what it covers
export const PRINT = { under: 1.5, bins: 48, smooth: 2, gap: 1.0 };          // [m] cm, directions, passes of a five-point mean, cm
const SHOE_EDGE = 0.7 + 0.5;                                       // finish.mjs FINISH.shoes: upper 0.7 off the skin, the sole 0.5 proud of it
export function soleOutline(body, side) {
  const vb = body.vb, n = vb.length / 10, foot = "foot" + side; let low = Infinity;
  for (let v = 0; v < n; v++) if (BODY_PART[v] === foot) low = Math.min(low, vb[10 * v + 1]);
  const pts = []; for (let v = 0; v < n; v++) if (BODY_PART[v] === foot && vb[10 * v + 1] - low <= PRINT.under) pts.push([vb[10 * v], vb[10 * v + 2]]);
  const c = pts.reduce((a, p) => [a[0] + p[0] / pts.length, a[1] + p[1] / pts.length], [0, 0]), N = PRINT.bins, far = new Array(N).fill(null);
  for (const p of pts) { const a = Math.atan2(p[1] - c[1], p[0] - c[0]), i = ((Math.round((a / (2 * Math.PI)) * N) % N) + N) % N, r = Math.hypot(p[0] - c[0], p[1] - c[1]); if (!far[i] || r > far[i]) far[i] = r; }
  // an empty direction takes its neighbours' mean; then each radius the mean of five, twice (the toes' bumps go)
  for (let i = 0; i < N; i++) if (far[i] === null) { let a = 1, b = 1; while (far[(i - a + N) % N] === null) a++; while (far[(i + b) % N] === null) b++; far[i] = (far[(i - a + N) % N] * b + far[(i + b) % N] * a) / (a + b); }
  let r = far; for (let pass = 0; pass < PRINT.smooth; pass++) r = r.map((_, i) => [-2, -1, 0, 1, 2].reduce((a, d) => a + r[(i + d + N) % N], 0) / 5);
  const xy = r.map((ri, i) => [c[0] + ri * Math.cos((2 * Math.PI * i) / N), c[1] + ri * Math.sin((2 * Math.PI * i) / N)]);
  // out along each point's own normal (the outline's, not the middle's), by the shoe's edge and the gap
  return xy.map((p, i) => { const a = xy[(i + N - 1) % N], b = xy[(i + 1) % N], t = [b[0] - a[0], b[1] - a[1]], l = Math.hypot(t[0], t[1]) || 1, d = SHOE_EDGE + PRINT.gap;
    return [p[0] + (t[1] / l) * d, 0, p[1] - (t[0] / l) * d]; });
}

// The scene: stage 4's third-round scene (still framing, light ground) for the close-up, and a whole-person framing for
// each of the two cameras, each fitted to the whole rep as stage 3 fits its figure
// (`rep` swaps the rep's camera, for measuring the loop against another view; `setup` the set-up's)
// (stage 6: `shape` picks the body's shape, skin.mjs; `look` its drawing, { skin: colour, shorts: colour or null }; both
// default to the option's body, MODEL_BODY for "model")
export const prepareTeach = (ex, opts) => run(prepareTeachSteps(ex, opts));
export function* prepareTeachSteps(ex, { W, H, k = 2, option = "raised", names = null, rep: repCam, setup: setupCam, shape, look, props = null }) {
  const M = TEACH[option].body === "model" ? MODEL_BODY : { shape: "today", look: null, rep: null, setup: null };
  if (shape === undefined) shape = M.shape; if (look === undefined) look = M.look; if (repCam === undefined) repCam = SHAPE_REP[shape] || M.rep; if (setupCam === undefined) setupCam = M.setup;
  const sc = yield* prepareMoveSteps(ex, { W, H, k, version: "glide", ground: "paper", framing: "fixed", names, shape, props });
  const O = { ...TEACH[option], ...(repCam ? { rep: repCam } : {}), ...(setupCam ? { setup: setupCam } : {}) };
  const framing = function* (spec) {
    const cam = { yaw: spec.yaw, pitch: spec.pitch, ...(spec.roll ? { roll: spec.roll } : {}) };
    // (spec.w: fitted to the panel's left spec.w px, as the squat's whole man is in framing B on a canvas the panel's width)
    let fit = prepareFigure({ ...ex, figure: { ...ex.figure, cam } }, { W: spec.w || W, H, look: "form", k, pad: 10, shape }).fit, anchor = sc.whole.anchor; yield;
    // a closer look: the camera centred on a landmark (the working hand's grip) at `zoom` times the whole person's scale
    // step 6 (2026-12-02): a still camera fitted to what teaches, through the whole rep: the main muscles (both sides) and
    // any landmarks (spec.fit.pts, both sides), their extent over 13 moments, with spec.fit.pad of the panel kept round it
    if (spec.fit) {
      const C0 = camera(cam), b = [1e9, 1e9, -1e9, -1e9], grow = (q) => { b[0] = Math.min(b[0], q[0]); b[1] = Math.min(b[1], q[1]); b[2] = Math.max(b[2], q[0]); b[3] = Math.max(b[3], q[1]); };
      for (let i = 0; i <= 12; i++) {
        const u = i / 12, m = mainBox(sc, u, C0); grow([m[0], m[1]]); grow([m[2], m[3]]);
        const F = spec.fit.pts || spec.fit.kit ? solve(ex.pose(u)) : null;
        // (a name "grip.R": that side only)
        if (spec.fit.pts) for (const n of spec.fit.pts) for (const s of n.includes(".") ? [n.split(".")[1]] : ["R", "L"]) grow(C0.to(at(F, LANDMARK[n.split(".")[0]], s)));
        // spec.fit.kit: the hand-held kit too (the floor press's dumbbells, whole, at every moment)
        if (spec.fit.kit) for (const b of ex.props || []) if (b.part === "dumbbell") for (const p of b.pts) grow(C0.to(at(F, [p[0], p[1], p[2], p[3]], b.side)));
        yield;
      }
      const pad = spec.fit.pad ?? 0.05, scale = Math.min(W * (1 - 2 * pad) / (b[2] - b[0]), H * (1 - 2 * pad) / (b[3] - b[1]));
      fit = { scale, ox: W / 2 - (b[0] + b[2]) / 2 * scale, oy: H / 2 - (b[1] + b[3]) / 2 * scale };
    }
    if (spec.zoomOn) { anchor = at(solve(ex.pose(0)), LANDMARK[spec.zoomOn], ex.figure.sides[0]); const scale = fit.scale * spec.zoom, q = camera(cam, scale).to(anchor); fit = { scale, ox: W / 2 - q[0], oy: H / 2 - q[1] }; }
    const f = { cam, fit, anchor }, q = camera(cam, fit.scale, fit.ox, fit.oy).to(f.anchor); f.screen = [q[0], q[1]]; return f;
  };
  const setup = yield* framing(O.setup), rep = yield* framing(O.rep), top = O.rep.top != null ? yield* framing({ yaw: O.rep.yaw, pitch: O.rep.top }) : null;
  // the rising camera: between the two framings (each fitted to the whole rep at its pitch) by how high the weight is,
  // eased, so it starts and stops tilting gently at the ends of the lift
  const lift = liftOf(ex), memo = new Map();
  const repAtU = (u) => {
    if (!top) return rep;
    const key = Math.round(u * 1000); let f = memo.get(key);
    if (!f) memo.set(key, f = mix(rep, top, ease(lift(u))));
    return f;
  };
  return { ...sc, names, shape, bodyLook: look, skinColour: look ? look.skin : null, teach: option, O, setupF: setup, repF: rep, repTopF: top, repAt: repAtU, contacts0: contactsOf(ex, solve(ex.pose(0)), sc.frame(0).body), work: sc.work, sideName: SIDE_NAME[ex.figure.sides[0]] };
}
// how high the weight is at rep moment u, 0 at the bottom of the rep and 1 at the top (the working hand's grip)
const lifts = new Map();
function liftOf(ex) {
  let f = lifts.get(ex.id); if (f) return f;
  const side = ex.figure.sides[0], y = (u) => at(solve(ex.pose(u)), LANDMARK.grip, side)[1], y0 = y(0), y1 = y(1);
  lifts.set(ex.id, f = (u) => Math.max(0, Math.min(1, (y(u) - y0) / (y1 - y0))));
  return f;
}
// ---------------------------------------------------------------- what shows: the solid body and the kit, per 2 px cell
// Which body part (BODY_PART, e.g. "forearmL"), the weight ("weight") or the bench ("bench") is nearest the camera at each
// 2 px cell of the panel, with camera C at moment u; or, with `only`, the cells the parts in `only` would cover with
// nothing else drawn. The set-up check asks how much of the supporting arm and of each contact shows.
// (`label`: another name per vertex in place of BODY_PART, e.g. skin.mjs seatLabels)
export function partCover(sc, C, u, W, H, only = null, label = BODY_PART) {
  const CELL = 2, gw = Math.ceil(W / CELL), gh = Math.ceil(H / CELL), fr = sc.frame(u);
  const front = new Float32Array(gw * gh).fill(-Infinity), owner = new Array(gw * gh).fill(null);
  const tri = (A, B, Cc, who) => {
    const d = (B[1] - Cc[1]) * (A[0] - Cc[0]) + (Cc[0] - B[0]) * (A[1] - Cc[1]); if (!d) return;
    const x0 = Math.max(0, Math.floor(Math.min(A[0], B[0], Cc[0]))), x1 = Math.min(gw - 1, Math.ceil(Math.max(A[0], B[0], Cc[0])));
    const y0 = Math.max(0, Math.floor(Math.min(A[1], B[1], Cc[1]))), y1 = Math.min(gh - 1, Math.ceil(Math.max(A[1], B[1], Cc[1])));
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const px = x + 0.5, py = y + 0.5, l1 = ((B[1] - Cc[1]) * (px - Cc[0]) + (Cc[0] - B[0]) * (py - Cc[1])) / d, l2 = ((Cc[1] - A[1]) * (px - Cc[0]) + (A[0] - Cc[0]) * (py - Cc[1])) / d, l3 = 1 - l1 - l2;
      if (l1 < 0 || l2 < 0 || l3 < 0) continue;
      const z = l1 * A[2] + l2 * B[2] + l3 * Cc[2], k = y * gw + x; if (z > front[k]) { front[k] = z; owner[k] = who; }
    }
  };
  const proj = (x, y, z) => { const q = C.to([x, y, z]); return [q[0] / CELL, q[1] / CELL, q[2]]; };
  const vb = fr.body.vb, n = vb.length / 10, Q = new Array(n);
  for (let v = 0; v < n; v++) Q[v] = proj(vb[10 * v], vb[10 * v + 1], vb[10 * v + 2]);
  const I = fr.body.ib;
  for (let t = 0; t < I.length; t += 3) { const who = label[I[t]]; if (!only || only.has(who)) tri(Q[I[t]], Q[I[t + 1]], Q[I[t + 2]], who); }
  const mm = fr.muscles;
  for (const m of mm.list) if (m.role === "prop") {
    const who = m.backdrop ? "bench" : "weight"; if (only && !only.has(who)) continue;
    for (let t = m.first / 4, e = t + m.count; t < e; t += 3) { const a = mm.ib[t], b = mm.ib[t + 1], c = mm.ib[t + 2]; tri(proj(mm.vb[10 * a], mm.vb[10 * a + 1], mm.vb[10 * a + 2]), proj(mm.vb[10 * b], mm.vb[10 * b + 1], mm.vb[10 * b + 2]), proj(mm.vb[10 * c], mm.vb[10 * c + 1], mm.vb[10 * c + 2]), who); }
  }
  return { CELL, gw, gh, owner };
}
// the share of what `parts` would cover alone that they still show with everything drawn (0 to 1), and the cells alone
export function shownShare(sc, C, u, W, H, parts) {
  const set = new Set(parts), alone = partCover(sc, C, u, W, H, set), all = partCover(sc, C, u, W, H);
  let a = 0, s = 0; for (let k = 0; k < alone.owner.length; k++) if (alone.owner[k]) { a++; if (set.has(all.owner[k])) s++; }
  return { share: a ? s / a : 0, cells: a, shown: s, all };
}
// what covers a part where it does not show: { "humerusR": cells, "weight": cells, ... }
export function coveredBy(sc, C, u, W, H, parts) {
  const set = new Set(parts), alone = partCover(sc, C, u, W, H, set), all = partCover(sc, C, u, W, H), by = {};
  for (let k = 0; k < alone.owner.length; k++) if (alone.owner[k] && !set.has(all.owner[k])) by[all.owner[k]] = (by[all.owner[k]] || 0) + 1;
  return by;
}

// How much of the cutaway's window shows at rep moment u with camera C, in px: the cells (1 px) where the nearest thing
// drawn is skin the shader cuts (the field, interpolated across each triangle as the shader does, past 0.5, and on
// stage 6's bodies a working muscle behind it), so the working muscles show there. The arm, the weight or the bench in
// front counts as covering it. The skin's 1.5 cm lead in the cutaway is left out (it only matters where two surfaces are
// that close). grid: the cells too, { px, win } (1 = window).
// groups: also the window's cells by the group of the nearest working muscle behind each ({ hams: px, glutes: px }), so a
// check can ask how much of the close view each main muscle fills.
export function windowShown(sc, C, u, W, H, { mask = !!sc.bodyLook, grid = false, groups = false } = {}) {
  const fr = cutFrame(sc)(u), vb = fr.body.vb, I = fr.body.ib, n = vb.length / 10;
  const front = new Float32Array(W * H).fill(-Infinity), win = new Uint8Array(W * H);
  const tri = (A, B, Cc, fa, fb, fc) => {
    const d = (B[1] - Cc[1]) * (A[0] - Cc[0]) + (Cc[0] - B[0]) * (A[1] - Cc[1]); if (!d) return;
    const x0 = Math.max(0, Math.floor(Math.min(A[0], B[0], Cc[0]))), x1 = Math.min(W - 1, Math.ceil(Math.max(A[0], B[0], Cc[0])));
    const y0 = Math.max(0, Math.floor(Math.min(A[1], B[1], Cc[1]))), y1 = Math.min(H - 1, Math.ceil(Math.max(A[1], B[1], Cc[1])));
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const px = x + 0.5, py = y + 0.5, l1 = ((B[1] - Cc[1]) * (px - Cc[0]) + (Cc[0] - B[0]) * (py - Cc[1])) / d, l2 = ((Cc[1] - A[1]) * (px - Cc[0]) + (A[0] - Cc[0]) * (py - Cc[1])) / d, l3 = 1 - l1 - l2;
      if (l1 < 0 || l2 < 0 || l3 < 0) continue;
      const z = l1 * A[2] + l2 * B[2] + l3 * Cc[2], k = y * W + x;
      if (z > front[k]) { front[k] = z; win[k] = fa === null ? 0 : l1 * fa + l2 * fb + l3 * fc > 0.5 ? 1 : 0; }
    }
  };
  const Q = new Array(n); for (let v = 0; v < n; v++) Q[v] = C.to([vb[10 * v], vb[10 * v + 1], vb[10 * v + 2]]);
  for (let t = 0; t < I.length; t += 3) tri(Q[I[t]], Q[I[t + 1]], Q[I[t + 2]], vb[10 * I[t] + 6], vb[10 * I[t + 1] + 6], vb[10 * I[t + 2] + 6]);
  const mm = sc.frame(u).muscles, P = (a) => C.to([mm.vb[10 * a], mm.vb[10 * a + 1], mm.vb[10 * a + 2]]);
  for (const m of mm.list) if (m.role === "prop") for (let t = m.first / 4, e = t + m.count; t < e; t += 3) tri(P(mm.ib[t]), P(mm.ib[t + 1]), P(mm.ib[t + 2]), null);
  // stage 6's bodies (gl.mjs, CUT_MASK): the skin opens only where a working muscle covers the pixel on screen. mask:
  // true on another body counts the muscle its window shows, for a like-for-like comparison
  const gz = groups ? new Float32Array(W * H).fill(-Infinity) : null, gi = groups ? new Int16Array(W * H).fill(-1) : null, names = [];
  if (mask || groups) {
    const cover = new Uint8Array(W * H), fill = (A, B, Cc, g) => {
      const d = (B[1] - Cc[1]) * (A[0] - Cc[0]) + (Cc[0] - B[0]) * (A[1] - Cc[1]); if (!d) return;
      const x0 = Math.max(0, Math.floor(Math.min(A[0], B[0], Cc[0]))), x1 = Math.min(W - 1, Math.ceil(Math.max(A[0], B[0], Cc[0])));
      const y0 = Math.max(0, Math.floor(Math.min(A[1], B[1], Cc[1]))), y1 = Math.min(H - 1, Math.ceil(Math.max(A[1], B[1], Cc[1])));
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
        const px = x + 0.5, py = y + 0.5, l1 = ((B[1] - Cc[1]) * (px - Cc[0]) + (Cc[0] - B[0]) * (py - Cc[1])) / d, l2 = ((Cc[1] - A[1]) * (px - Cc[0]) + (A[0] - Cc[0]) * (py - Cc[1])) / d;
        if (l1 >= 0 && l2 >= 0 && l1 + l2 <= 1) { const k = y * W + x; cover[k] = 1; if (gz) { const z = l1 * A[2] + l2 * B[2] + (1 - l1 - l2) * Cc[2]; if (z > gz[k]) { gz[k] = z; gi[k] = g; } } }
      }
    };
    for (const m of mm.list) if (m.role !== "prop" && m.role !== "help" && m.role !== "bone") {
      let g = names.indexOf(m.group); if (g < 0) g = names.push(m.group) - 1;
      for (let t = m.first / 4, e = t + m.count; t < e; t += 3) fill(P(mm.ib[t]), P(mm.ib[t + 1]), P(mm.ib[t + 2]), g);
    }
    if (mask) for (let k = 0; k < win.length; k++) win[k] &= cover[k];
  }
  let px = 0; for (let k = 0; k < win.length; k++) px += win[k];
  if (groups) { const by = Object.fromEntries(names.map((n) => [n, 0])); for (let k = 0; k < win.length; k++) if (win[k] && gi[k] >= 0) by[names[gi[k]]]++; return { px, by, ...(grid ? { win } : {}) }; }
  return grid ? { px, win } : px;
}

// two framings at g (0 a, 1 b), with the point they hold
const STEPS = 36;
function mix(a, b, g) { const m = between(a, b, g); return { ...m, anchor: a.anchor, screen: [0, 1].map((i) => a.screen[i] + (b.screen[i] - a.screen[i]) * g) }; }

// The moment t (s) of the loop: which shot, the rep's moment u and phase, which rep, the camera, and how strong each mark is
export function teachAt(sc, t) {
  if (sc.ex.loop === "hold") return holdAt(sc, t);
  if (sc.ex.loop === "still") return stillAt(sc, t);
  const ex = sc.ex, T = repLength(ex), L = teachLength(ex), x = ((t % L) + L) % L;
  const s1 = SHOT.setup, s2 = s1 + SHOT.turn, s3 = s2 + SHOT.reps * T, s4 = s3 + SHOT.glideIn, s5 = s4 + SHOT.closeReps * T;
  let shot, u = 0, phase = "lift", rep = 0, whole, w = 0, marks = 0, g = 0, part = null, into = 0;
  // step 4 (2026-12-02): sc.motion = { fps, timing }: the rep's moment taken at fps steps a second, through EASES[timing]
  const M = sc.motion || {}, repOf = (y) => repAt(ex, M.fps ? Math.floor(y * M.fps + 1e-6) / M.fps : y, EASES[M.timing || "smooth"]);
  if (x < s1) { shot = "setup"; whole = sc.setupF; marks = Math.min(1, x / 0.4); }
  else if (x < s2) { shot = "turn"; g = ease((x - s1) / SHOT.turn); whole = mix(sc.setupF, sc.repAt(0), g); marks = 1 - Math.min(1, (x - s1) / 0.5); }
  else if (x < s3) {
    shot = "rep"; const y = x - s2; rep = Math.floor(y / T) + 1; ({ u, phase } = repOf(y));
    const { lift, top, lower } = ex.tempo, r = y % T; part = r < lift ? "lift" : r < lift + top ? "top" : r < lift + top + lower ? "lower" : "bottom";
    into = r / T;
  } else if (x < s4) { shot = "in"; whole = sc.repAt(0); w = ease((x - s3) / SHOT.glideIn); }
  else if (x < s5) { shot = "close"; whole = sc.repAt(0); w = 1; ({ u, phase } = repOf(x - s4)); }
  else { shot = "out"; whole = sc.setupF; w = 1 - ease((x - s5) / SHOT.glideOut); marks = Math.max(0, ((x - s5) / SHOT.glideOut - 0.7) / 0.3); }
  // the rep is drawn at the same 36 positions from bottom to top as every other panel on the page, so each is posed once;
  // step 4's options (sc.motion) instead pose it at moments evenly spaced in time, fps a second
  if (!M.fps) u = Math.round(u * STEPS) / STEPS;
  // the rep's camera follows the weight (the rising option; the others hold still); the path is drawn with it, so it
  // stays on the weight
  if (shot === "rep") whole = sc.repAt(u);
  const atScene = moveAt({ ...sc, whole }, w, u);
  // the rep's path shows through the rep only: not in the set-up, where the weight just hangs; it is not labelled (the
  // dumbbell travels along it, which says what it is)
  atScene.pathAlpha = sc.O.rep.path === false ? 0 : shot === "rep" ? Math.min(1, (x - s2) / 0.4) : shot === "in" ? Math.max(0, 1 - 2 * w) : 0;   // (step 6: a close view may go without it)
  atScene.pathLabel = false; atScene.pathHalo = BG;
  const inset = shot === "setup" ? ease((x - INSET.from) / INSET.fade) : shot === "turn" ? 1 - ease((x - s1) / 0.3) : 0;
  const key = `${inset.toFixed(2)}|${shot}|${Math.round(u * 1000)}|${phase}|${(g + w).toFixed(3)}|${marks.toFixed(2)}|${rep}|${part}|${Math.round(into * 60)}`;
  return { shot, u, phase, rep, part, into, w, g, marks, inset, at: atScene, key, x };
}

// The squat's loop at moment t (STILL): as teachAt, with g the close view's window (0 shut, 1 open) and `line` the set-up
// line said. Each rep starts standing: down, the bottom, up, the top (the row's start at the bottom of its rep, the
// weight hanging; the squat's is the top, standing)
function stillAt(sc, t) {
  const ex = sc.ex, T = repLength(ex), L = teachLength(ex), x = ((t % L) + L) % L;
  const s1 = stillSetup(ex), s2 = s1 + STILL.turn, s3 = s2 + STILL.reps * T, s4 = s3 + STILL.closeReps * T;
  const { lower, bottom, lift, top } = ex.tempo, M = sc.motion || {};
  const repOf = (y) => repAt(ex, (M.fps ? Math.floor(y * M.fps + 1e-6) / M.fps : y) + lift + top, EASES[M.timing || "smooth"]);
  // cam: 0 the set-up's camera, 1 framing B's; the close view shows by it (reveal)
  let shot, u = 1, phase = "lower", rep = 0, part = null, into = 0, marks = 0, g = 0, line = 0, named = 0, cam = 1, path = 0;
  if (x < s1) { shot = "setup"; cam = 0; marks = Math.min(1, x / 0.4); line = Math.floor(x / STILL.line); }
  else if (x < s2) { shot = "turn"; cam = ease((x - s1) / STILL.turn); marks = 1 - Math.min(1, (x - s1) / 0.5); line = Math.floor((s1 - 0.01) / STILL.line); }
  else if (x >= s4) { shot = "out"; cam = 1 - ease((x - s4) / STILL.out); marks = Math.max(0, ((x - s4) / STILL.out - 0.7) / 0.3); path = Math.max(0, 1 - (x - s4) / 0.3); }
  else {
    const y = x < s3 ? x - s2 : x - s3, r = y % T;
    ({ u, phase } = repOf(y)); into = r / T; path = Math.min(1, (x - s2) / 0.4);
    part = r < lower ? "lower" : r < lower + bottom ? "bottom" : r < lower + bottom + lift ? "lift" : "top";
    if (x < s3) { shot = "rep"; rep = Math.floor(y / T) + 1; g = Math.min(1, (x - s2) / STILL.fade); }
    else { shot = "close"; g = Math.min(1, (s4 - x) / STILL.fade); named = Math.min(1, y / 0.4, (s4 - x) / 0.4); }
  }
  if (!M.fps) u = Math.round(u * STEPS) / STEPS;
  const B = sc.repAt(u), whole = isClose(sc) || cam >= 1 ? B : cam <= 0 ? sc.setupF : mix(sc.setupF, B, cam);
  const atScene = moveAt({ ...sc, whole }, 0, u);
  atScene.pathAlpha = sc.O.rep.path === false ? 0 : path;
  atScene.pathLabel = false; atScene.pathHalo = BG;
  const key = `${shot}|${Math.round(u * 1000)}|${phase}|${g.toFixed(3)}|${marks.toFixed(2)}|${rep}|${part}|${Math.round(into * 60)}|${line}|${named.toFixed(2)}|${isClose(sc) ? 1 : cam.toFixed(3)}|${path.toFixed(2)}`;
  return { shot, u, phase, rep, part, into, w: 0, g, marks, inset: 0, line, named, reveal: Math.max(0, Math.min(1, (cam - enterOf(ex)) / (1 - enterOf(ex)))), at: atScene, key, x, still: true };
}

// A stretch's loop (batch 1, the couch stretch; exercises.mjs view.loop "hold"): no reps. The set-up held still with its
// lines said in turn (as the squats': the whole panel his, the contacts marked); the same one move to framing B, the close
// view showing as he lands in his share; then the move's own motions at the pace given (view.hold, s), u 0 to `HOLD_TUCK`
// for the first and on to 1 for the second, the close view's window opening as the first begins; the hold, still, its
// stretched muscles named; the move back; then the other side: the picture fades to the ground and back (`swap` s) and the
// same hold is shown mirrored, the other leg back, in the set-up's framing, for `second` s, fading to the ground at its end,
// where the loop starts again on the set-up (the first picture is the set-up, unveiled). The text has no line for how the sides change, so nothing moves between them: the mirror is the
// same pose on the other side, not a motion made up for it.
export const HOLD_TUCK = 0.5, HOLD_FADE = 0.6;
const holdOf = (ex) => ex.view.hold;
const holdLength = (ex) => { const H = holdOf(ex); return stillSetup(ex) + STILL.turn + H.moves.reduce((a, b) => a + b, 0) + H.hold + STILL.out + H.swap + H.second; };
function holdAt(sc, t) {
  const ex = sc.ex, H = holdOf(ex), L = holdLength(ex), x = ((t % L) + L) % L;
  const s1 = stillSetup(ex), s2 = s1 + STILL.turn, s3 = s2 + H.moves[0], s4 = s3 + H.moves[1], s5 = s4 + H.hold, s6 = s5 + STILL.out, s7 = s6 + H.swap;
  let shot, u = 0, g = 0, marks = 0, line = 0, named = 0, cam = 1, mirror = 0, veil = 0;
  if (x < s1) { shot = "setup"; cam = 0; marks = Math.min(1, x / 0.4); line = Math.floor(x / STILL.line); }
  else if (x < s2) { shot = "turn"; cam = ease((x - s1) / STILL.turn); marks = 1 - Math.min(1, (x - s1) / 0.5); line = Math.floor((s1 - 0.01) / STILL.line); }
  else if (x < s3) { shot = "tuck"; u = HOLD_TUCK * ease((x - s2) / H.moves[0]); g = Math.min(1, (x - s2) / HOLD_FADE); }
  else if (x < s4) { shot = "rise"; u = HOLD_TUCK + (1 - HOLD_TUCK) * ease((x - s3) / H.moves[1]); g = 1; }
  else if (x < s5) { shot = "hold"; u = 1; g = 1; named = Math.min(1, (x - s4) / 0.4, (s5 - x) / 0.4); }
  else if (x < s6) { shot = "out"; u = 1; cam = 1 - ease((x - s5) / STILL.out); g = Math.max(0, 1 - (x - s5) / HOLD_FADE); }
  else if (x < s7) { shot = "swap"; u = 1; cam = 0; const f = (x - s6) / H.swap; veil = 1 - Math.abs(2 * f - 1); mirror = f >= 0.5 ? 1 : 0; }
  else { shot = "second"; u = 1; cam = 0; mirror = 1; veil = Math.max(0, 1 - (L - x) / (H.swap / 2)); }
  u = Math.round(u * STEPS) / STEPS;
  const B = sc.repAt(u), whole = isClose(sc) || cam >= 1 ? B : cam <= 0 ? sc.setupF : mix(sc.setupF, B, cam);
  const atScene = moveAt({ ...sc, whole }, 0, u);
  atScene.pathAlpha = 0; atScene.pathLabel = false; atScene.pathHalo = BG;
  const key = `${shot}|${Math.round(u * 1000)}|${g.toFixed(3)}|${marks.toFixed(2)}|${line}|${named.toFixed(2)}|${isClose(sc) ? 1 : cam.toFixed(3)}|${mirror}|${veil.toFixed(2)}`;
  return { shot, u, phase: "lift", rep: 0, part: null, into: 0, w: 0, g, marks, inset: 0, line, named, mirror, veil, reveal: Math.max(0, Math.min(1, (cam - enterOf(ex)) / (1 - enterOf(ex)))), at: atScene, key, x, still: true, hold: true };
}

// What the line under the picture says: the exercise's own text from library.js, passed in, in whichever shape it has
// (the follow-along's set-up and move lists, or the older cues: the first cue for the set-up, the rest as the move). In
// the order the loop shows it: the first set-up line through the set-up and back out; the turn to the rep, where the
// move starts ("Start with the dumbbell hanging…"); in the rep, the pull on the way up (the first rep) and how far
// (the second), the lowering on the way down; the close rep the same, the pull and the lowering. A line with a reason
// ([text, reason]) shows its text only.
export function captionOf(ex, m, text) {
  if (!text) return "";
  const line = (x) => (Array.isArray(x) ? x[0] : x) || "";
  const setup = text.setup || (text.cues || []).slice(0, 1), move = text.move || (text.cues || []).slice(1);
  if (!setup.length && !move.length) return "";
  if (m.hold) {
    // a stretch: the set-up's lines in turn, then each of the move's motions as it happens, the rest of the move's lines
    // through the hold; the side change in the coach's own words (speech.js SAY.switchSides, SAY.side)
    if (m.shot === "setup" || m.shot === "turn") return line(setup[Math.min(setup.length - 1, m.line)]);
    if (m.shot === "tuck") return line(move[0]);
    if (m.shot === "rise") return line(move[Math.min(1, move.length - 1)]);
    if (m.shot === "hold" || m.shot === "out") return line(move[Math.min(2, move.length - 1)]);
    return m.mirror ? "Second side." : "Switch sides.";
  }
  if (m.still) {
    // the squat: each set-up line in turn through the set-up; in the reps, the way down (the first rep) and how far (the
    // second, and the close rep), and the way up
    if (m.shot === "setup" || m.shot === "turn") return line(setup[Math.min(setup.length - 1, m.line)]);
    if (m.shot === "out") return line(setup[0]);
    if (m.part === "lift" || m.part === "top") return line(move[move.length - 1]);
    // the way down's lines (all but the last): one a rep while there are as many reps as lines or more (the squats); more
    // lines than reps (the RDL) are spread evenly over the loop's ways down, in order
    const downs = move.length - 1, P = STILL.reps + STILL.closeReps, i = m.shot === "rep" ? m.rep - 1 : P - 1;
    if (downs <= P) return line(move[Math.max(0, Math.min(downs - 1, i))]);
    const T = ex.tempo, f = Math.min(1, (m.into * repLength(ex)) / (T.lower + T.bottom));
    return line(move[Math.min(downs - 1, Math.floor(((i + f) / P) * downs))]);
  }
  const up = (n) => line(move[Math.min(move.length - 2, n)] ?? move[0]), down = line(move[move.length - 1]);
  if (m.shot === "setup" || m.shot === "out") return line(setup[0]);
  if (m.shot === "turn") return line(move[0]);
  if (m.shot === "rep") return m.part === "lift" || m.part === "top" ? up(m.rep) : down;
  return m.phase === "lift" ? up(1) : down;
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
// How the body is drawn at this moment: [from, to, f], the picture `from` cross-faded to `to` by f (0 to 1).
// "solid": the body alone, opaque; "cut": opaque, with the working muscles showing through the skin over them; "ghost":
// the close-up's faint body over the muscles and their bones
export function bodyAt(sc, m) {
  const rb = sc.O.repBody, f = (v) => Math.max(0, Math.min(1, v));
  if (m.still) return m.g >= 1 ? [rb, rb, 0] : ["solid", rb, m.g];
  if (m.shot === "setup") return ["solid", "solid", 0];
  if (m.shot === "turn") return ["solid", rb, rb === "solid" ? 0 : m.g];
  if (m.shot === "rep") return [rb, rb, 0];
  if (m.shot === "in") return [rb, "ghost", ease(f(m.w / 0.6))];
  if (m.shot === "close") return ["ghost", "ghost", 0];
  return ["ghost", "solid", 1 - ease(f(m.w / 0.6))];
}
// the body's colour where it is solid: a warm mid grey on the paper ground, lighter than the bench, darker than the floor
export const SKIN = "#a69d8f";
export const TRUNK = new Set(["thorax", "lumbar", "pelvis", "neck", "scapulaL", "scapulaR", "clavicleL", "clavicleR"]);
// The cutaway's window, as a smooth field on the body's vertices: 0.5 where the skin is CUT.at cm from a main working
// muscle's surface, rising toward the muscle and falling away from it along a CUT.ramp cm ramp, so between two vertices
// the field is still a slope, not a step. The shader cuts each pixel where the field, interpolated across the triangle,
// passes 0.5, so the window's edge is a contour through the triangles rather than a path along their edges. Then a few
// passes of averaging over each vertex's neighbours (the arms, legs and head held at 0: windows on the trunk only, since
// an arm with holes stops reading as an arm) round off the contour's corners.
export const CUT = { at: 5, ramp: 8, passes: 3 };
let RING = null;
function rings() {
  if (RING) return RING;
  const n = BODY_PART.length, sets = Array.from({ length: n }, () => new Set());
  for (let t = 0; t < BODY_INDEX.length; t += 3) for (let i = 0; i < 3; i++) { const a = BODY_INDEX[t + i], b = BODY_INDEX[t + (i + 1) % 3]; sets[a].add(b); sets[b].add(a); }
  const start = new Uint32Array(n + 1); sets.forEach((s, v) => (start[v + 1] = start[v] + s.size));
  const list = new Uint32Array(start[n]); sets.forEach((s, v) => { let k = start[v]; for (const w of s) list[k++] = w; });
  return (RING = { start, list });
}
// parts: the body parts the window may open on (default the trunk's); step 5 (2026-12-02): the squat's main muscles are on
// the thigh, so its window may open on the near thigh too (sc.cutParts, sheet.mjs OPTIONS cutThigh). at: how deep under
// the skin a main muscle may lie and still open it, the exercise's own (view.cut.at, cutAtOf) where the camera looks at
// the skin over the muscle's deepest part: the Romanian deadlift's close view from behind, where the glutes and the
// hamstrings lie 6 to 7 cm under Now's skin at the buttock's crown. The on-screen mask (gl.mjs) still keeps the opening
// inside the muscles' own outline.
export const cutAtOf = (ex) => (ex && ex.view && ex.view.cut && ex.view.cut.at) || CUT.at;
export function cutPaint(P, main, parts = TRUNK, at = CUT.at) {
  const n = P.length / 3, cell = at + CUT.ramp / 2, grid = new Map(), far = cell;
  const keyOf = (x, y, z) => Math.floor(x / cell) + "," + Math.floor(y / cell) + "," + Math.floor(z / cell);
  for (const pos of main) for (let v = 0; v < pos.length; v += 3) { const k = keyOf(pos[v], pos[v + 1], pos[v + 2]); let a = grid.get(k); if (!a) grid.set(k, a = []); a.push(pos[v], pos[v + 1], pos[v + 2]); }
  let f = new Float32Array(n);
  const free = new Uint8Array(n);
  for (let v = 0; v < n; v++) {
    if (!parts.has(BODY_PART[v])) continue;
    free[v] = 1;
    const x = P[3 * v], y = P[3 * v + 1], z = P[3 * v + 2], cx = Math.floor(x / cell), cy = Math.floor(y / cell), cz = Math.floor(z / cell);
    let d = far;
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (let k = -1; k <= 1; k++) {
      const a = grid.get((cx + i) + "," + (cy + j) + "," + (cz + k)); if (!a) continue;
      for (let q = 0; q < a.length; q += 3) { const e = Math.hypot(a[q] - x, a[q + 1] - y, a[q + 2] - z); if (e < d) d = e; }
    }
    f[v] = Math.max(0, Math.min(1, 0.5 + (at - d) / CUT.ramp));
  }
  const { start, list } = rings(); let g = new Float32Array(n);
  for (let p = 0; p < CUT.passes; p++) {
    for (let v = 0; v < n; v++) {
      if (!free[v]) { g[v] = 0; continue; }
      let sum = f[v], c = 1; for (let k = start[v]; k < start[v + 1]; k++) { sum += f[list[k]]; c++; }
      g[v] = sum / c;
    }
    [f, g] = [g, f];
  }
  const out = new Float32Array(n * 2); for (let v = 0; v < n; v++) out[2 * v] = f[v];
  return out;
}
// round two's cut, kept for the before-and-after measure: the stage 3 paint (steep, 1.5 cm ramp), arm paint zeroed
function roughPaint(P, f0) {
  const meshes = f0.muscles.posed.filter((p) => p.entry.role !== "bone").map((p) => ({ pos: p.P, role: p.entry.role === "help" ? "help" : "main" }));
  const paint = paintMuscles(P, meshes);
  for (let v = 0; v < P.length / 3; v++) if (!TRUNK.has(BODY_PART[v])) paint[2 * v] = 0;
  return paint;
}
// The window's edge at moment t, as the shader draws it: the 0.5 contour of the field, triangle by triangle, joined into
// lines and projected into the panel (px). Hidden parts are included (nothing here knows what covers what). For the
// check: { pieces, length, smoothed } with smoothed the length after averaging each point with its neighbours within
// `span` px along the line, so length / smoothed is how much the edge zigzags (1 is a smooth curve).
export function windowOutline(sc, t, { rough = false, span = 6 } = {}) {
  const m = teachAt(sc, t), f0 = sc.frame(m.u), vb = f0.body.vb, n = vb.length / 10, P = new Float32Array(n * 3);
  for (let v = 0; v < n; v++) { P[3 * v] = vb[10 * v]; P[3 * v + 1] = vb[10 * v + 1]; P[3 * v + 2] = vb[10 * v + 2]; }
  const main = f0.muscles.posed.filter((p) => p.entry.role !== "bone" && p.entry.role !== "help").map((p) => p.P);
  const paint = rough ? roughPaint(P, f0) : cutPaint(P, main, sc.cutParts, cutAtOf(sc.ex)), F = (v) => paint[2 * v] - 0.5;
  const C = m.at.C, pt = new Map(), next = new Map(), add = (a, b) => { (next.get(a) || next.set(a, []).get(a)).push(b); };
  const cross = (a, b) => {
    const key = a < b ? a + "," + b : b + "," + a; if (pt.has(key)) return key;
    const s = F(a) / (F(a) - F(b)), q = [0, 1, 2].map((i) => P[3 * a + i] + (P[3 * b + i] - P[3 * a + i]) * s);
    pt.set(key, C.to(q)); return key;
  };
  for (let t3 = 0; t3 < BODY_INDEX.length; t3 += 3) {
    const v = [BODY_INDEX[t3], BODY_INDEX[t3 + 1], BODY_INDEX[t3 + 2]], e = [];
    for (let i = 0; i < 3; i++) { const a = v[i], b = v[(i + 1) % 3]; if ((F(a) > 0) !== (F(b) > 0)) e.push(cross(a, b)); }
    if (e.length === 2) { add(e[0], e[1]); add(e[1], e[0]); }
  }
  const seen = new Set(), lines = [];
  for (const k0 of next.keys()) {
    if (seen.has(k0)) continue;
    let k = k0; while (true) { const ends = next.get(k).filter((x) => !seen.has(x)); seen.add(k); if (!lines.length || lines[lines.length - 1].start !== k0) lines.push({ start: k0, pts: [] }); lines[lines.length - 1].pts.push(pt.get(k)); if (!ends.length) break; k = ends[0]; }
  }
  let length = 0, smoothed = 0, pieces = 0, scraps = 0;
  for (const { pts } of lines) {
    const xy = pts.map((p) => [p[0], p[1]]), seg = [0]; for (let i = 1; i < xy.length; i++) seg.push(seg[i - 1] + Math.hypot(xy[i][0] - xy[i - 1][0], xy[i][1] - xy[i - 1][1]));
    const L = seg[seg.length - 1]; if (L < 0.5) continue;
    pieces++; if (L < span) scraps++;
    const sm = xy.map((_, i) => { let x = 0, y = 0, c = 0; for (let j = 0; j < xy.length; j++) if (Math.abs(seg[j] - seg[i]) <= span / 2) { x += xy[j][0]; y += xy[j][1]; c++; } return [x / c, y / c]; });
    let Ls = 0; for (let i = 1; i < sm.length; i++) Ls += Math.hypot(sm[i][0] - sm[i - 1][0], sm[i][1] - sm[i - 1][1]);
    length += L; smoothed += Ls;
  }
  return { pieces, scraps, length, smoothed };
}
function cutFrame(sc) {
  if (sc.cutFrame) return sc.cutFrame;
  const memo = new Map();
  return (sc.cutFrame = (u) => {
    const key = Math.round(u * 1000); let f = memo.get(key); if (f) return f;
    const f0 = sc.frame(u), vb = f0.body.vb, n = vb.length / 10, P = new Float32Array(n * 3);
    for (let v = 0; v < n; v++) { P[3 * v] = vb[10 * v]; P[3 * v + 1] = vb[10 * v + 1]; P[3 * v + 2] = vb[10 * v + 2]; }
    const main = f0.muscles.posed.filter((p) => p.entry.role !== "bone" && p.entry.role !== "help").map((p) => p.P);
    const paint = sc.roughCut ? roughPaint(P, f0) : cutPaint(P, main, sc.cutParts, cutAtOf(sc.ex));
    f = { ...f0, body: bodyBuffer(P, paint, sc.shape) };
    if (sc.personCut) f.person = sc.personCut(f0, paint, u);       // stage 7 (sheet.mjs): the person, its window carried over
    memo.set(key, f); return f;
  });
}
function bodyScene(sc, at, mode) {
  if (mode === "ghost") return at;
  return { ...at, body: mode, skin: sc.skinColour || SKIN, bodyLook: sc.bodyLook || null, ...(mode === "cut" ? { frame: cutFrame(sc) } : {}) };
}

// The contact marks: a ring flat on the bench round the hand and the knee, the foot's print on the floor, in the dumbbell
// path's ink. Not named on the picture: the body now shows a hand and a knee as a hand and a knee, and the line under the
// picture says "One hand and one knee on the bench"
export function contactMarks(at, contacts) {
  const to = (p) => at.C.to(p), out = [];
  for (const c of contacts) {
    let pts;
    if (c.kind === "ring") { pts = []; for (let i = 0; i <= 32; i++) { const a = (i / 32) * 2 * Math.PI; pts.push(to([c.c[0] + c.r * Math.cos(a), c.plane, c.c[2] + c.r * Math.sin(a)])); } }
    else { pts = c.pts.map((p) => to([p[0], 0, p[2]])); pts.push(pts[0]); }
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    out.push({ what: c.what, kind: c.kind, pts, box: [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)] });
  }
  return out;
}
const LABEL_SIZE = 11, LABEL_REACH = 80;          // [m] px: a name at most this far across from its point, so its line stays short
// the working arm, said at the top left; through the rep, beside it, which rep it is and how far through it the weight is
export function workingText(sc) { return `${sc.sideName} arm working`; }
// (while the camera is in on the muscles, whose names sit at the panel's sides, it moves to the bottom left)
export function chipBoxes(sc, m) {
  const w = Math.ceil(workingText(sc).length * LABEL_SIZE * 0.58) + 12, h = LABEL_SIZE + 9, y = m.w > 0.5 ? sc.H - 6 - h : 8;
  const out = { side: [8, y, 8 + w, y + h], sideAlpha: m.w > 0 ? Math.abs(2 * m.w - 1) : 1 };
  if (m.shot === "rep") out.rep = [8, out.side[3] + 4, 8 + REP_W, out.side[3] + 4 + h];
  return out;
}
const REP_W = 112;

// A closer look at the working hand, inside the set-up: a round inset, with a line to the hand, from a camera of its own
// (sc.O.inset: { yaw, pitch, zoom }, zoom times the whole person's scale), centred on the grip. Nothing on it says which
// way the palm faces: the text does not say, so the picture only shows what the pose does
export const INSET = { D: 92, from: 0.9, fade: 0.3 };
export function insetBox(sc) { const D = INSET.D; return [sc.W - 8 - D, sc.H - 8 - D, sc.W - 8, sc.H - 8]; }
function insetScene(sc, at, spec) {
  const D = INSET.D, cam = { yaw: spec.yaw, pitch: spec.pitch }, side = sc.ex.figure.sides[0], g = at0(sc.ex, side);
  const scale = sc.setupF.fit.scale * spec.zoom, q = camera(cam, scale).to(g), fit = { scale, ox: D / 2 - q[0], oy: D / 2 - q[1] };
  const C = camera(cam, fit.scale, fit.ox, fit.oy), V = C.V;
  return { ...bodyScene(sc, at, "solid"), W: D, H: D, cam, fit, C, view3: new Float32Array([V[0][0], V[1][0], V[2][0], V[0][1], V[1][1], V[2][1], V[0][2], V[1][2], V[2][2]]), pathAlpha: 0 };
}
const grips = new Map();
function at0(ex, side) { let g = grips.get(ex.id); if (!g) grips.set(ex.id, g = at(solve(ex.pose(0)), LANDMARK.grip, side)); return g; }
function drawInset(R, out, sc, at, alpha) {
  const spec = sc.O.inset, D = INSET.D, k = sc.k, cv = sc.insetCv || (sc.insetCv = document.createElement("canvas"));
  if (cv.width !== D * k) { cv.width = D * k; cv.height = D * k; }
  drawFigure(R, cv, insetScene(sc, at, spec), 0, "lift");
  const [x0, y0] = insetBox(sc), ctx = out.getContext("2d"), g = at.C.to(at0(sc.ex, sc.ex.figure.sides[0]));
  ctx.save(); ctx.setTransform(k, 0, 0, k, 0, 0); ctx.globalAlpha = alpha;
  // the line from the hand to the inset's rim
  const cx = x0 + D / 2, cy = y0 + D / 2, d = Math.hypot(g[0] - cx, g[1] - cy), ex = cx + (g[0] - cx) * (D / 2) / d, ey = cy + (g[1] - cy) * (D / 2) / d;
  ctx.strokeStyle = BG; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(g[0], g[1]); ctx.lineTo(ex, ey); ctx.stroke();
  ctx.strokeStyle = INK; ctx.lineWidth = 1.1; ctx.stroke();
  ctx.beginPath(); ctx.arc(g[0], g[1], 7, 0, 2 * Math.PI); ctx.strokeStyle = BG; ctx.lineWidth = 3; ctx.stroke(); ctx.strokeStyle = INK; ctx.lineWidth = 1.1; ctx.stroke();
  ctx.beginPath(); ctx.arc(cx, cy, D / 2, 0, 2 * Math.PI); ctx.save(); ctx.clip(); ctx.drawImage(cv, x0, y0, D, D); ctx.restore();
  ctx.lineWidth = 1.5; ctx.strokeStyle = INK; ctx.stroke();
  ctx.restore();
}

// the feet's prints on the floor, drawn with the floor's own underlay (the contact shadow), before the picture: what of him
// stands over them hides them, as the shoe does the sole's outline (the close view has none)
function withPrints(scn, sc, m, bare) {
  if (bare || !(m.marks > 0) || (m.still && isClose(sc)) || !sc.contacts0.some((c) => c.kind === "print")) return scn;
  const under = scn.underlay;
  return { ...scn, underlay: (ctx, fr, u, s) => {
    if (under) { ctx.save(); under(ctx, fr, u, s); ctx.restore(); }
    ctx.lineJoin = "round"; ctx.lineCap = "round";
    for (const mk of contactMarks({ C: s.C }, sc.contacts0)) if (mk.kind === "print") {
      ctx.beginPath(); mk.pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])));
      ctx.globalAlpha = 0.9 * m.marks; ctx.strokeStyle = BG; ctx.lineWidth = 3.6; ctx.stroke(); ctx.strokeStyle = sc.ink || INK; ctx.lineWidth = 1.6; ctx.stroke();
    }
    ctx.globalAlpha = 1;
  } };
}
// { body, bare } (the photographed-look test's matching stills): body "solid" | "cut" | "ghost" draws the whole moment
// that way, from the same camera; bare leaves off the labels, chips, contact marks and inset
export function drawTeach(R, out, sc, t, { body = null, bare = false } = {}) {
  const m = teachAt(sc, t), at = m.at, [from, to, f] = body ? [body, body, 0] : bodyAt(sc, m);
  drawFigure(R, out, withPrints(bodyScene(sc, at, f >= 1 ? to : from), sc, m, bare), m.u, m.phase);
  if (f > 0 && f < 1) {
    const tmp = sc.tmp || (sc.tmp = document.createElement("canvas")); if (tmp.width !== out.width || tmp.height !== out.height) { tmp.width = out.width; tmp.height = out.height; }
    drawFigure(R, tmp, withPrints(bodyScene(sc, at, to), sc, m, bare), m.u, m.phase);
    const c = out.getContext("2d"); c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = f; c.drawImage(tmp, 0, 0); c.restore();
  }
  if (m.mirror) mirrorCanvas(sc, out);
  if (m.veil > 0) { const c = out.getContext("2d"); c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = m.veil; c.fillStyle = GROUNDS.paper.bg; c.fillRect(0, 0, out.width, out.height); c.restore(); }
  if (bare) return;
  if (m.still) return drawStill(out, sc, m);
  if (m.w > 0) drawLabels(out, at, m.u);
  const ctx = out.getContext("2d"), k = sc.k;
  ctx.save(); ctx.setTransform(k, 0, 0, k, 0, 0); ctx.lineJoin = "round"; ctx.lineCap = "round";
  const chips = chipBoxes(sc, m);
  if (m.marks > 0) for (const mk of contactMarks(at, sc.contacts0)) if (mk.kind !== "print") {
    ctx.beginPath(); mk.pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])));
    ctx.globalAlpha = 0.9 * m.marks; ctx.strokeStyle = BG; ctx.lineWidth = 3.6; ctx.stroke();
    ctx.strokeStyle = INK; ctx.lineWidth = 1.6; ctx.stroke();
  }
  pill(ctx, workingText(sc), chips.side[0], chips.side[1], { alpha: chips.sideAlpha });
  if (m.shot === "rep") drawRepChip(ctx, sc, m, chips.rep);
  ctx.restore();
  if (m.inset > 0 && sc.O.inset) drawInset(R, out, sc, at, m.inset);
}
// The squat's marks, by part (a part with a close camera, `fit`, is the close view): on the whole man, his feet marked on the
// floor through the set-up; on the close view, the rep counted, and in the close rep its main muscles named
export const isClose = (sc) => !!(sc.O.rep && sc.O.rep.fit);
// the other side of a stretch: the picture as drawn, mirrored left to right in place
function mirrorCanvas(sc, out) {
  const tmp = sc.flip || (sc.flip = document.createElement("canvas")); if (tmp.width !== out.width || tmp.height !== out.height) { tmp.width = out.width; tmp.height = out.height; }
  const t = tmp.getContext("2d"); t.setTransform(1, 0, 0, 1, 0, 0); t.clearRect(0, 0, tmp.width, tmp.height); t.drawImage(out, 0, 0);
  const c = out.getContext("2d"); c.save(); c.setTransform(-1, 0, 0, 1, out.width, 0); c.drawImage(tmp, 0, 0); c.restore();
}
// a stretch's side, said on the whole man (top left) as the row's working arm is: which leg is back
const SIDE_OTHER = { Right: "Left", Left: "Right" };
export const holdSideText = (sc, m) => `${m.mirror ? SIDE_OTHER[sc.sideName] : sc.sideName} leg back`;
function drawStill(out, sc, m) {
  const ctx = out.getContext("2d"), k = sc.k; ctx.save(); ctx.setTransform(k, 0, 0, k, 0, 0); ctx.lineJoin = "round"; ctx.lineCap = "round";
  if (!isClose(sc) && m.marks > 0) for (const mk of contactMarks(m.at, sc.contacts0)) if (mk.kind !== "print") {
    ctx.beginPath(); mk.pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])));
    ctx.globalAlpha = 0.9 * m.marks; ctx.strokeStyle = BG; ctx.lineWidth = 3.6; ctx.stroke(); ctx.strokeStyle = sc.ink || INK; ctx.lineWidth = 1.6; ctx.stroke();
  }
  if (isClose(sc) && m.shot === "rep") drawRepChip(ctx, sc, m, [8, 8, 8 + REP_W, 8 + LABEL_SIZE + 9]);
  if (m.hold && !isClose(sc)) pill(ctx, holdSideText(sc, m), 8, 8, { alpha: 1 - m.veil });
  ctx.restore();
  if (isClose(sc) && m.named > 0) drawStillLabels(out, sc, m);
}
// The close view's labels: each main muscle group (the muscle map's names) led to a point on its solid green on the near
// side, chosen where the group's green surrounds it best over the rep (at the bottom, half-way and the top, each point in
// the part); the label at the part's edge nearer the point, level with where the point is half-way through the rep
// the arms' skin is drawn over the muscles in the close view, so a label's dot never sits where an arm hangs over it
const ARMS = new Set(["humerusR", "forearmR", "handR", "humerusL", "forearmL", "handL"]);
export function stillLabels(sc) {
  if (sc.stillLabels) return sc.stillLabels;
  const ex = sc.ex, W = sc.W, H = sc.H, f = sc.repF, C = camera(f.cam, f.fit.scale, f.fit.ox, f.fit.oy), us = [0, 0.5, 1];
  // (an arm the window opens on, view.cut.parts: the floor press's upper arm over the triceps, does not cover its muscle)
  const covers = new Set([...ARMS].filter((p) => !(sc.cutParts && sc.cutParts.has(p))));
  const maps = us.map((u) => coverMap(sc, C, u, W, H, covers)), posed = sc.frame(0.5).muscles.posed, out = [];
  // a name's line never crosses another named muscle's green (the floor press, 2026-12-03: "Triceps" across the chest):
  // the cells of other main muscles a level line from the label's edge to point q crosses
  const greenOf = (g) => new Set(posed.map((p, i) => (p.entry.group === g && p.entry.role === "active" ? i : -1)).filter((i) => i >= 0));
  const wOf = (g) => Math.ceil(((sc.names && sc.names[g]) || g).length * LABEL_SIZE * 0.62) + 12;
  const crossed = (m, q, corner, others, w) => { const x0 = corner === "left" ? 8 + w : W - 8 - w, k = Math.ceil(Math.abs(q[0] - x0) / m.CELL); let c = 0;
    for (let i = 0; i < k - 2; i++) { const x = x0 + (q[0] - x0) * i / k, cell = Math.floor(q[1] / m.CELL) * m.gw + Math.floor(x / m.CELL); if (others.has(m.owner[cell])) c++; }
    return c; };
  for (const g of ex.muscles.main) {
    const own = new Set(posed.map((p, i) => (p.entry.group === g && p.entry.role === "active" && p.entry.side === "R" ? i : -1)).filter((i) => i >= 0));
    const others = new Set(ex.muscles.main.filter((o) => o !== g).flatMap((o) => [...greenOf(o)]));
    let best = null;
    for (const pi of own) for (let v = 0; v < posed[pi].P.length / 3; v += 2) {
      let worst = 1, sum = 0, cross = 0;
      for (const m of maps) { const P = m.ps[pi].P, q = C.to([P[3 * v], P[3 * v + 1], P[3 * v + 2]]); const inside = q[0] >= 14 && q[0] <= W - 14 && q[1] >= 14 && q[1] <= H - 14; const a = inside ? greenAround(m, own, q, LABEL_R) : 0; worst = Math.min(worst, a); sum += a; }
      if (worst < LABEL_FILL) continue;
      for (const m of maps) { const P = m.ps[pi].P, q = C.to([P[3 * v], P[3 * v + 1], P[3 * v + 2]]); cross += crossed(m, q, q[0] < W / 2 ? "left" : "right", others, wOf(g)); }
      // a point whose line to the nearer edge crosses no other named muscle first (2026-12-03), then the green round it
      if (!best || (cross === 0) > (best.cross === 0) || ((cross === 0) === (best.cross === 0) && (worst > best.worst + 1e-6 || (Math.abs(worst - best.worst) < 1e-6 && sum > best.sum)))) best = { pi, v, worst, sum, cross };
    }
    if (!best) continue;
    const P = maps[1].ps[best.pi].P, q = C.to([P[3 * best.v], P[3 * best.v + 1], P[3 * best.v + 2]]), text = (sc.names && sc.names[g]) || g;
    out.push({ group: g, text, pi: best.pi, v: best.v, corner: q[0] < W / 2 ? "left" : "right", y: q[1], qx: q[0], C });
  }
  // two on one side keep apart; the rep's count is at the top left
  out.sort((a, b) => a.y - b.y);
  for (const l of out) { const w = Math.ceil(l.text.length * LABEL_SIZE * 0.62) + 12, h = LABEL_SIZE + 9; l.w = w; l.h = h; l.y = Math.max(l.corner === "left" ? 40 : 8, Math.min(H - 8 - h, l.y - h / 2)); }
  for (let i = 1; i < out.length; i++) if (out[i].corner === out[i - 1].corner && out[i].y < out[i - 1].y + out[i - 1].h + 4) out[i].y = out[i - 1].y + out[i - 1].h + 4;
  // at its edge, but never further than LABEL_REACH from its point half-way through the rep (a wide panel's lines stay
  // short: the floor press at his Mac, 2026-12-03)
  for (const l of out) l.x0 = l.corner === "left" ? Math.max(8, l.qx - LABEL_REACH - l.w) : Math.min(W - 8 - l.w, l.qx + LABEL_REACH);
  return (sc.stillLabels = out);
}
// where each label is at moment m: its box and the point it leads to (panel px)
export function stillLabelsAt(sc, m) {
  return stillLabels(sc).map((l) => { const P = sc.frame(m.u).muscles.posed[l.pi].P, to = l.C.to([P[3 * l.v], P[3 * l.v + 1], P[3 * l.v + 2]]), x0 = l.x0;
    return { text: l.text, corner: l.corner, box: [x0, l.y, x0 + l.w, l.y + l.h], to: [to[0], to[1]] }; });
}
function drawStillLabels(out, sc, m) {
  const ctx = out.getContext("2d"), k = sc.k, ink = sc.ink || INK; ctx.save(); ctx.setTransform(k, 0, 0, k, 0, 0);
  for (const l of stillLabelsAt(sc, m)) {
    ctx.font = `600 ${LABEL_SIZE}px ${FONT}`; const w = Math.ceil(ctx.measureText(l.text).width) + 12, x0 = l.corner === "left" ? l.box[0] : l.box[2] - w, y0 = l.box[1], x1 = x0 + w, y1 = l.box[3];
    const ax = l.to[0] < x0 ? x0 : l.to[0] > x1 ? x1 : (x0 + x1) / 2, ay = l.to[0] < x0 || l.to[0] > x1 ? (y0 + y1) / 2 : l.to[1] < y0 ? y0 : y1;
    ctx.globalAlpha = m.named; ctx.strokeStyle = BG; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(l.to[0], l.to[1]); ctx.stroke();
    ctx.strokeStyle = ink; ctx.lineWidth = 1; ctx.stroke();
    ctx.fillStyle = BG; ctx.beginPath(); ctx.arc(l.to[0], l.to[1], 3.5, 0, 2 * Math.PI); ctx.fill();
    ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(l.to[0], l.to[1], 2.2, 0, 2 * Math.PI); ctx.fill();
    pill(ctx, l.text, x0, y0, { alpha: m.named, ink });
  }
  ctx.restore();
}

// "Rep 1", and one rep as a strip in two parts in proportion to their time (up, and down slowly: the text has no pause
// at the top, so the turn there counts with the way up), filling as the weight goes; the line under the picture names
// each part as it comes
function drawRepChip(ctx, sc, m, box) {
  const [x0, y0, , y1] = box, { lift, top, lower, bottom } = sc.ex.tempo, T = lift + top + lower + bottom;
  const ink = sc.ink || INK; ctx.globalAlpha = 1; ctx.font = `700 12px ${FONT}`; ctx.fillStyle = ink; ctx.textAlign = "left"; ctx.textBaseline = "middle";
  ctx.fillText(`Rep ${m.rep}`, x0 + 1, (y0 + y1) / 2 + 0.5);
  const sx = x0 + 44, wAll = REP_W - 46, hb = 7, yb = (y0 + y1) / 2 - hb / 2;
  let x = sx;
  for (const d of m.still ? [lower + bottom, lift + top] : [lift + top, lower + bottom]) {
    const w = (d / T) * wAll, from = (x - sx) / wAll * T, fill = Math.max(0, Math.min(1, (m.into * T - from) / d));
    ctx.globalAlpha = 0.9; ctx.strokeStyle = ink; ctx.lineWidth = 0.8; ctx.strokeRect(x + 0.5, yb, w - 1, hb);
    ctx.fillStyle = ink; ctx.globalAlpha = 0.85; ctx.fillRect(x + 0.5, yb, (w - 1) * fill, hb);
    x += w;
  }
}

// step 6 (2026-12-02): the thigh's length on screen at rep moment u, hip joint to knee joint (the femur's and the tibia's
// centres, JOINT), in the panel's CSS pixels, each side, with the rep's camera as it stands at u
export function thighOnScreen(sc, u) {
  const f = sc.repAt(u), C = camera(f.cam, f.fit.scale, f.fit.ox, f.fit.oy), F = solve(sc.ex.pose(u)), out = {};
  for (const s of ["R", "L"]) { const a = C.to(at(F, ["femur", ...JOINT.femur], s)), b = C.to(at(F, ["tibia", ...JOINT.tibia], s)); out[s] = Math.hypot(a[0] - b[0], a[1] - b[1]); }
  const a = at(F, ["femur", ...JOINT.femur], "R"), b = at(F, ["tibia", ...JOINT.tibia], "R"); out.cm = Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  return out;
}

// step 7's close (2026-12-02): what is in front within r px of the near hip joint on screen at rep moment u (real.mjs
// coverMap's 2 px cells), each muscle by its key and side, its tendon and its belly counted apart: the pale cluster at
// the hip in the squat's close view, named from the drawing's own data
// a point of the world on screen (px of the panel) in the rep's frame at u (the woman's fit: where a measure was taken)
export function screenAt(sc, u, p) { const f = sc.repAt(u), C = camera(f.cam, f.fit.scale, f.fit.ox, f.fit.oy); return C.to(p); }
export function hipCover(sc, u, r = 45) {
  const f = sc.repAt(u), C = camera(f.cam, f.fit.scale, f.fit.ox, f.fit.oy), F = solve(sc.ex.pose(u)), hip = C.to(at(F, ["femur", ...JOINT.femur], "R"));
  const m = coverMap(sc, C, u, sc.W, sc.H), list = sc.frame(u).muscles.list, out = {};
  for (let y = 0; y < m.gh; y++) for (let x = 0; x < m.gw; x++) {
    const k = y * m.gw + x, o = m.owner[k]; if (o < 0 || Math.hypot((x + 0.5) * m.CELL - hip[0], (y + 0.5) * m.CELL - hip[1]) > r) continue;
    const e = list[o]; if (e.role === "bone" || e.role === "prop") continue;
    const n = (out[e.key + (e.side ? " " + e.side : "")] ||= { role: e.role, tendon: 0, belly: 0 }); n[m.tendon[k] ? "tendon" : "belly"] += m.CELL * m.CELL;
  }
  return { hip: [hip[0], hip[1]], r, muscles: out };
}
