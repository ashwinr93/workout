// Stage 7: the body as a person. Round one (commit 11d1698) put two options beside the model body; the owner took
// option 2, "evened". Round two, here: round one's option 2 as the before, against the body carried forward:
//   - the shoulder: the shoulder blade and collarbone take their share of a raised arm (engine.mjs pose.rhythm, from
//     Ludewig 2009), so the arm on the blade no longer goes the whole way
//   - the frame: MakeHuman's shoulder-width target, at the level that gives ANSUR's average shoulders (builtWide), and
//     one level broader (builtWider) beside it; the collarbones lengthen with it (skin.mjs frameOf)
//   - one skin tone: the skin texture with its broad colour evened out (tools/even-skin.py), its fine detail kept
//   - posture and hands: the arms hanging with the palms to the thighs, the fingers drawn together and softly curled at
//     rest, and the goblet's hands closed round the weight's head (person.mjs HAND, heldCylinder)
//   - the hair's edge soft (gl.mjs: a hard cut, then the fringe blended)
// person.mjs says where each piece comes from.
import { prepareFigure, drawFigure, influencesFor, bodyBuffer } from "./figure.mjs";
import { solve, at, camera } from "./engine.mjs";
import { poseBody, frameOf } from "./skin.mjs";
import { LANDMARK, BODY } from "./skeleton.mjs";
import { EXERCISES, BENCH } from "./exercises.mjs";
import { GROUNDS } from "./real.mjs";
import { MODEL_BODY, prepareTeach } from "./teach.mjs";
import { loadPerson, personFrame, contactPoints, contactShadow, relaxedInfluences, heldCylinder, SHADOW, RELAX, HAND } from "./person.mjs";
import { BODIES, bodyMeasures } from "./bodies.mjs";

const ROUND_TWO = { head: true, whole: true, skin: "skinEven", rhythm: true, posture: true, hands: HAND, wrap: true, soft: true };
export const OPTIONS = {
  before: { label: "Before: round one's option 2", note: " (the chest at half, round one's skin tinted to today's tone, the arm raised at the shoulder joint alone, the hands MakeHuman's spread a little curled)",
    head: true, whole: true, shape: "builtChest50", skin: "skin", rhythm: false, posture: false, hands: RELAX, wrap: false, soft: false },
  after: { label: "Round two", note: ": ANSUR's average shoulders, one skin tone, the shoulder blade sharing the raise, arms and hands at rest", ...ROUND_TWO, shape: "builtWide" },
  wider: { label: "Round two, one level broader", note: ": the same with broader shoulders", ...ROUND_TWO, shape: "builtWider", only: ["front", "back"] },
};
// the blending the options use: linear. With the shoulder blade turning under the raised arm, linear's wedge down the
// side of the chest shrinks to a short crease at the armpit; dual quaternions still fold the skin there into a flap
// for the arm straight overhead (the close-ups on the page)
export const PERSON_BLEND = { mode: "linear" };

const squat = EXERCISES.find((e) => e.id === "gobletsquat"), row = EXERCISES.find((e) => e.id === "sarow");
const STAND_Y = -at(solve({ pelvis: { x: 0, y: 0 } }), LANDMARK.heel, "R")[1];
// the arms at rest [m]: hanging a little forward of the trunk and a little out from it, the elbows soft, the forearms
// turned so the palms face the thighs (pron 90 is mid-way: the thumb forward)
const REST_ARM = { shoulder: [5, 6, 0], elbow: 10, pron: 85 };
const arms = (o, extra = {}) => (o.posture ? { R: { ...REST_ARM, ...extra.R }, L: { ...REST_ARM, ...extra.L } } : { ...(extra.R ? { R: extra.R } : {}), ...(extra.L ? { L: extra.L } : {}) });
const stand = (o, extra = {}) => ({ pelvis: { x: 0, y: STAND_Y }, ...extra, ...arms(o, extra) });
// the hip hinge: the trunk 60 degrees forward [m], the hips pushed back over heels a little ahead of them, the knees soft
// (the feet reach the floor wherever the pelvis is), the arms hanging straight down
const HINGE = { lean: 60, back: -16, drop: 7 };
const hinge = (o) => {
  const arm = { shoulder: [HINGE.lean, 0, 0], ...(o.posture ? { pron: 85, elbow: 6 } : {}) };
  return { pelvis: { x: HINGE.back, y: STAND_Y - HINGE.drop, lean: HINGE.lean }, spine: { neck: -10, head: -15 }, R: arm, L: arm,
    reach: { legR: { ankle: [0, BODY.ankleHeight, 9], pole: [1, 0, 0.1] }, legL: { ankle: [0, BODY.ankleHeight, -9], pole: [1, 0, -0.1] } } };
};
// lying on the back, the arms pressed straight up (as at the top of a floor press), legs straight: the pelvis turned
// 90 degrees back, then lowered until the lowest point of the body is on the floor (placed() below). Round one's lay on
// the shoulder blades and buttocks with the low back arched and the calves in the air; round two [m] eases the lumbar
// curve 10 degrees, tips the pelvis 2 further back, opens the hips 8 and points the feet 20, so the upper back, the
// buttocks and the calves all rest on the floor (chosen from side views, not measured)
const SUPINE = { lumbar: 10, lean: -92, hip: -8, ankle: -20 };
const supine = (o) => {
  const arm = { shoulder: [90, 0, 0], pron: 90 }, leg = o.posture ? { hip: [SUPINE.hip, 0, 0], ankle: SUPINE.ankle } : {};
  return { pelvis: { x: 0, y: 12, lean: o.posture ? SUPINE.lean : -90 }, spine: { head: 6, ...(o.posture ? { lumbar: SUPINE.lumbar } : {}) }, R: { ...arm, ...leg }, L: { ...arm, ...leg } };
};
// the arms raised: round one raised it at the shoulder joint with the collarbone up 20 degrees (its own fix); round two
// leaves the girdle to the rhythm
const raised = (o, R, L) => stand(o, o.rhythm ? { R, ...(L ? { L } : {}) } : { R: { sc: [0, 20], ...R }, ...(L ? { L: { sc: [0, 20], ...L } } : {}) });
export const POSES = {
  front: { label: "Standing, from the front", ex: null, pose: (o) => stand(o), cam: { yaw: -72, pitch: 6 } },
  back: { label: "Standing, from behind", ex: null, pose: (o) => stand(o), cam: { yaw: 108, pitch: 6 } },
  overhead: { label: "Right arm straight overhead", ex: null, pose: (o) => raised(o, { shoulder: [170, 0, 0] }), cam: { yaw: -62, pitch: 6 }, close: { lm: "humerus", side: "R", zoom: 3.2 } },
  side: { label: "Right arm out to the side at shoulder height", ex: null, pose: (o) => raised(o, { shoulder: [0, 90, 0], pron: 90 }), cam: { yaw: -40, pitch: 6 }, close: { lm: "humerus", side: "R", zoom: 3.2 } },
  press: { label: "Both arms pressed overhead", ex: null, pose: (o) => raised(o, { shoulder: [15, 165, 0] }, { shoulder: [15, 165, 0] }), cam: { yaw: -30, pitch: 6 }, close: { lm: "humerus", side: "R", zoom: 3.2 } },
  forward: { label: "Both arms forward at shoulder height", ex: null, pose: (o) => raised(o, { shoulder: [90, 0, 0], pron: 90 }, { shoulder: [90, 0, 0], pron: 90 }), cam: { yaw: -62, pitch: 6 } },
  squat: { label: "The bottom of the goblet squat", ex: squat, pose: () => squat.pose(0), cam: squat.figure.cam, close: { lm: "femur", side: "R", zoom: 3.2 } },
  hinge: { label: "A hip hinge", ex: null, pose: hinge, cam: { yaw: -22, pitch: 6 } },
  supine: { label: "On the back, the arms pressed up", ex: null, pose: supine, cam: { yaw: -28, pitch: 16 }, floor: true },
  rowtop: { label: "The top of the row", ex: row, pose: () => row.pose(1), cam: row.figure.cam },
};
// an option's own pose: the shoulder rhythm and the frame added to whatever the pose or exercise asks
const dressed = (o, p) => ({ ...p, rhythm: !!o.rhythm, frame: frameOf(o.shape) });

// The option's influences for a body posed at F: the shape's, the hands that hold nothing relaxed, and (round two) the
// goblet's open hands wrapped round the weight's top head, found once from the first frame (the arms ride on the chest)
const wraps = new Map();
function influencesOf(ex, o, F, key) {
  let inf = influencesFor(ex, o.shape);
  if (!o.hands) return inf;
  const free = ["R", "L"].filter((s) => !ex.hands || !ex.hands[s]);
  let wrap = {};
  if (o.wrap) {
    wrap = wraps.get(key);
    if (!wrap) { wraps.set(key, wrap = heldBy(ex, F)); }
  }
  return relaxedInfluences(inf, free, { angles: o.hands, wrap });
}
// a hand marked "open" against a dumbbell on another segment (the goblet): its top head, from the props, as a capped
// cylinder out to the hexagon's corners (so no finger sinks into one)
function heldBy(ex, F) {
  const out = {}, open = ["R", "L"].filter((s) => ex.hands && ex.hands[s] === "open");
  const heads = (ex.props || []).filter((p) => p.pts.length === 12 && p.pts[0][0] !== "hand");
  if (!open.length || !heads.length) return out;
  const geo = heads.map((p) => {
    const m = (k) => [1, 2, 3].map((j) => p.pts.slice(6 * k, 6 * k + 6).reduce((s, q) => s + q[j], 0) / 6), c0 = m(0), c1 = m(1), rr = p.pts[0][4];
    const ax = c1.map((x, i) => x - c0[i]), l = Math.hypot(...ax), u = ax.map((x) => x / l);
    const corner = Math.hypot(p.pts[0][1] - c0[0], p.pts[0][2] - c0[1], p.pts[0][3] - c0[2]);
    return { seg: p.pts[0][0], base: c0.map((x, i) => x - u[i] * rr), axis: u, r: corner + rr, len: l + 2 * rr, y: c0[1] };
  });
  const top = geo.sort((a, b) => b.y - a.y)[0];
  for (const s of open) out[s] = heldCylinder(F, at, s, top);
  return out;
}

const placed = new Map();
function poseOf(id, option) {
  const key = id + "|" + option; let p = placed.get(key); if (p) return p;
  const o = OPTIONS[option];
  p = dressed(o, POSES[id].pose(o));
  if (POSES[id].floor) {                                 // set the body down on the floor
    const F = solve(p), P = poseBody(F, p, undefined, influencesOf(exOf(id), o, F, key));
    let lo = Infinity; for (let v = 1; v < P.length; v += 3) lo = Math.min(lo, P[v]);
    p = { ...p, pelvis: { ...p.pelvis, y: p.pelvis.y - lo } };
  }
  placed.set(key, p); return p;
}
const exs = new Map();
function exOf(id, option) {
  const key = id + "|" + option; let e = exs.get(key); if (e) return e;
  const P = POSES[id], base = P.ex || squat;
  e = { ...base, id: "sheet-" + id, pose: () => poseOf(id, option), props: P.ex ? P.ex.props : [], hands: P.ex ? P.ex.hands : {}, muscles: { main: [], help: [] },
    figure: { ...base.figure, cam: P.cam, sides: [], arrow: [0, 0, 0] } };
  exs.set(key, e); return e;
}
// where the body can rest: the floor, and the bench's top in the row
const surfacesOf = (ex) => (ex.id.endsWith("rowtop") || ex.id === "sarow" ? [{ y: 0 }, { y: BENCH.top, x: BENCH.x, z: BENCH.z }] : [{ y: 0 }]);

// The person's parts for one frame: the reduced body re-posed (with this blending and the option's hands), or the whole
// mesh; the head's pieces; the shadow's points. paint: the cutaway's field on the reduced mesh, or null
function personParts(L, o, ex, F, pose, blend, paint, key) {
  const inf = influencesOf(ex, o, F, key), shape = o.shape;
  const P = poseBody(F, pose, undefined, inf, { blend });
  const out = { reduced: bodyBuffer(P, paint, shape) };
  if (o.head) {
    const pf = personFrame(L, F, pose, inf, { blend, whole: o.whole, paint, shape });
    const shadowP = pf.body ? pf.body.P : P, surf = surfacesOf(ex), pts = contactPoints(shadowP, surf);
    out.person = { pieces: pf.pieces, body: pf.body || null, floor: pts[0], soft: !!o.soft };
    if (pts[1] && pts[1].length) {                     // the bench: the lowest point in each 4 cm cell, then the 48 lowest
      const cells = new Map();
      for (const q of pts[1]) { const k = Math.round(q[0] / 4) + "," + Math.round(q[2] / 4), c = cells.get(k); if (!c || q[3] < c[3]) cells.set(k, q); }
      const lowest = [...cells.values()].sort((a, b) => a[3] - b[3]).slice(0, 48);
      out.person.benchShade = { pts: new Float32Array(lowest.flat()), reach: SHADOW.reach, alpha: 0.5 };
    }
  }
  return out;
}

// ---------------------------------------------------------------- the pose sheet
// one pose in one option: a figure scene (stage 3's "form" look with stage 6's skin), its body and pieces our own.
// L: loadPerson's result for this option's shape and skin
export function prepareSheet(L, option, id, { W, H, k = 2, blend, close = false }) {
  const o = OPTIONS[option], ex = exOf(id, option), shape = o.shape, G = GROUNDS.paper, key = id + "|" + option;
  blend ||= PERSON_BLEND.mode;
  let sc = prepareFigure(ex, { W, H, look: "form", k, pad: 10, shape });
  if (close) {                                           // a close-up: the camera centred on the joint, zoomed in
    const c = close === true ? POSES[id].close : close, F = solve(poseOf(id, option)), j = F.P[c.lm + c.side] || F.P[c.lm], anchor = [j[0] + (c.dx || 0), j[1] + (c.dy || 0), j[2]], scale = sc.fit.scale * c.zoom;
    const cam = c.cam || POSES[id].cam, q = camera(cam, scale).to(anchor), fit = { scale, ox: W / 2 - q[0], oy: H / 2 - q[1] };
    sc = { ...sc, fit, C: camera(cam, fit.scale, fit.ox, fit.oy) };
  }
  if (POSES[id].floor) {                                 // lying down: the floor runs under the whole body, not only the feet
    const p = poseOf(id, option), P = poseBody(solve(p), p, undefined, influencesFor(ex, shape)), m = 14;
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (let v = 0; v < P.length; v += 3) { x0 = Math.min(x0, P[v]); x1 = Math.max(x1, P[v]); z0 = Math.min(z0, P[v + 2]); z1 = Math.max(z1, P[v + 2]); }
    sc = { ...sc, floor: [[x0 - m, 0, z0 - m], [x1 + m, 0, z0 - m], [x1 + m, 0, z1 + m], [x0 - m, 0, z1 + m]] };
  }
  const base = sc.frame, memo = new Map();
  const frame = (u) => {
    let f = memo.get(u); if (f) return f;
    const f0 = base(u), pose = ex.pose(u), parts = personParts(L, o, ex, f0.F, pose, blend, null, key);
    memo.set(u, f = { ...f0, body: parts.reduced, person: parts.person || null }); return f;
  };
  return { ...sc, frame, body: "solid", skin: MODEL_BODY.look.skin, bodyLook: MODEL_BODY.look, pathAlpha: 0, bgColor: G.bg, colors: G.colors, lookName: G.look, gl: G.gl,
    underlay: o.head ? (ctx, fr, u, s) => fr.person && contactShadow(ctx, s, fr.person.floor) : null };
}
export function drawSheet(R, out, sc) { drawFigure(R, out, sc, 0, "lift"); }

// ---------------------------------------------------------------- the row's loop with an option
// stage 5's loop (teach.mjs, the model body) with this option's person: the exercise posed with the option's shoulder
// and frame, its frames gain the person; the cutaway's frames carry the window's field onto the whole mesh (teach.mjs
// calls sc.personCut)
export function prepareTeachPerson(L, option, ex0, opts) {
  const o = OPTIONS[option], ex = { ...ex0, pose: (u) => dressed(o, ex0.pose(u)) }, sc = prepareTeach(ex, { ...opts, shape: o.shape }), key = ex.id + "|" + option;
  const blend = PERSON_BLEND.mode, base = sc.frame, memo = new Map();
  sc.frame = (u) => {
    const k = Math.round(u * 1000); let f = memo.get(k); if (f) return f;
    const f0 = base(u), parts = personParts(L, o, ex, f0.F, ex.pose(u), blend, null, key);
    memo.set(k, f = { ...f0, body: parts.reduced, person: parts.person || null }); return f;
  };
  sc.personCut = (f0, paint, u) => personParts(L, o, ex, f0.F, ex.pose(u), blend, paint, key).person;
  sc.underlay = (ctx, fr, u, s) => fr.person && contactShadow(ctx, s, fr.person.floor);
  return sc;
}

// the measures of an option's body standing (bodies.mjs bodyMeasures: shoulders across the deltoids, chest, waist, hips)
export function measuresOf(option) {
  const shape = OPTIONS[option].shape;
  BODIES[shape] ||= { ...BODIES.builtChest50, shape };
  return bodyMeasures(shape);
}
export { loadPerson };
