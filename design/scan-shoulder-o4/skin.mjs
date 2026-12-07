// Stage 3's body surface: MakeHuman's base mesh (body.mjs, reduced by tools/from-makehuman.py; CC0), fitted to our
// skeleton and posed by it.
//
// The fit. body.mjs holds MakeHuman's rest pose (arms out in an A, legs a little apart) in our axes and cm, with each
// vertex's four strongest influences: one of our segments each (the tool gathers MakeHuman's 139 weighted bones into
// them). Each influence i gets an affine map A_i from MakeHuman's rest pose to our neutral pose (the anatomical
// position, skeleton.mjs), in that segment's own neutral coordinates:
//   - the whole mesh first scaled so its height is our stature (vertex to floor) and stood on our floor, with its hip
//     joints over ours: the trunk, neck, head, collarbones and shoulder blades keep that and nothing more
//   - a limb segment then turns about its upper joint and stretches along its length, so that MakeHuman's joints land on
//     ours: the upper arm from MakeHuman's shoulder to our shoulder centre, its elbow to ours, the elbow's hinge kept as
//     the hinge; the forearm to our wrist; the hand to our middle fingertip (scaled evenly, so the fingers stay in
//     proportion; MakeHuman's finger joints are the centres of rings where each finger leaves the palm, so its
//     knuckles can't be matched to ours), its thumb side to the thumb's side of the anatomical position; the thigh about its own top (the
//     thigh's flesh centre, which is not the hip joint centre) to our knee; the foot's sole, heel to toe, onto ours; the
//     shank from our knee to wherever the foot put MakeHuman's ankle, so the ankle stays in one piece
// Posed: world(v) = sum_i w_i M_i(F) A_i v, with M_i the segment's neutral-to-world matrix (gl.mjs modelOfF). The
// forearm's twist (engine.mjs turns the whole forearm by its pronation) is shared out instead: none at the elbow, half
// at mid-forearm, all of it at the wrist, as the radius turns about the ulna.
// What linear blending does badly, at the shoulders and hips most: muscle-visuals.md, stage 3.
import { BODY_MESH } from "./body.mjs";
import { JOINT, LANDMARK, FLOOR, SIDES, RIBCAGE, BODY } from "./skeleton.mjs";
import { modelOfF } from "./gl.mjs";

// ---------------------------------------------------------------- the mesh
const bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const B = BODY_MESH, N = B.vertices;
const unpack = (S) => { const q = new Uint16Array(bytes(S.pos).buffer), out = new Float32Array(N * 3); for (let i = 0; i < N * 3; i++) out[i] = S.lo[i % 3] + q[i] * S.step[i % 3]; return out; };
// Stage 6: the body's shapes, the same vertices and triangles moved by MakeHuman's targets (body.mjs says which): "today"
// is MakeHuman's base mesh as stage 3 had it; "built" a young man with its muscle slider at the top and its per-region
// muscle shapes all the way, and "builtChest75" and "builtChest50" the same with the chest eased (tools/from-makehuman.py). Each shape has its own rest positions and
// bones, so its own fit; poseBody and gripInfluences take the shape from the influences they're given.
export const SHAPE_NAMES = ["today", ...Object.keys(B.shapes || {})];
// shapes kept out of body.mjs so the man's pages and the app's player never load them (the woman's, body-women.mjs):
// a page or tool that draws them imports women.mjs, which adds them here
const MORE = {};
export function addShapes(shapes) { for (const n in shapes) if (!(n in MORE)) { MORE[n] = shapes[n]; SHAPE_NAMES.push(n); } }
const shapeData = (name) => (name === "today" ? B : B.shapes[name] || MORE[name]);
export const BODY_INDEX = Uint32Array.from(new Uint16Array(bytes(B.idx).buffer));
const INF = bytes(B.inf), WT = bytes(B.wt);
// Stage 6's try at the shoulder and hip creases linear blending makes: the weights where the arm meets the trunk and the
// thigh meets the pelvis, averaged with their neighbours' WEIGHT_SMOOTH times (each vertex then keeps its four largest),
// so the bend spreads over a wider band instead of folding at one ring of vertices. (?smoothw=N on the page overrides it.)
export const WEIGHT_SMOOTH = (() => { const m = typeof location !== "undefined" && /[?&]smoothw=(\d+)/.exec(location.search), e = typeof process !== "undefined" && process.env && process.env.SMOOTHW; return m ? +m[1] : e ? +e : 0; })();
if (WEIGHT_SMOOTH) {
  const JOINS = /^(humerus|scapula|clavicle|thorax|femur|pelvis|lumbar)/, nb = Array.from({ length: N }, () => new Set()), I = Uint32Array.from(new Uint16Array(bytes(B.idx).buffer));
  for (let t = 0; t < I.length; t += 3) for (let e = 0; e < 3; e++) { const a = I[t + e], b = I[t + (e + 1) % 3]; nb[a].add(b); nb[b].add(a); }
  let W = Array.from({ length: N }, (_, v) => { const m = new Map(); for (let k = 0; k < 4; k++) if (WT[4 * v + k]) m.set(INF[4 * v + k], (m.get(INF[4 * v + k]) || 0) + WT[4 * v + k] / 255); return m; });
  const mixed = (v) => [...W[v].keys()].some((g) => /^(humerus|femur)/.test(B.influences[g])) && [...W[v].keys()].some((g) => /^(scapula|clavicle|thorax|pelvis|lumbar)/.test(B.influences[g]));
  const band = new Set(); for (let v = 0; v < N; v++) if (mixed(v)) { band.add(v); for (const u of nb[v]) band.add(u); }
  for (let p = 0; p < WEIGHT_SMOOTH; p++) {
    const next = W.slice();
    for (const v of band) {
      if (![...W[v].keys()].every((g) => JOINS.test(B.influences[g]))) continue;
      const m = new Map(); let c = 0;
      for (const u of [v, ...nb[v]]) { for (const [g, w] of W[u]) m.set(g, (m.get(g) || 0) + w); c++; }
      for (const [g, w] of m) m.set(g, w / c); next[v] = m;
    }
    W = next;
  }
  for (const v of band) {
    const top = [...W[v]].sort((a, b) => b[1] - a[1]).slice(0, 4), sum = top.reduce((a, t) => a + t[1], 0);
    const q = top.map((t) => Math.round(t[1] / sum * 255)); q[0] += 255 - q.reduce((a, x) => a + x, 0);
    for (let k = 0; k < 4; k++) { INF[4 * v + k] = top[k] ? top[k][0] : 0; WT[4 * v + k] = top[k] ? q[k] : 0; }
  }
}
export const BODY_SIZE = { vertices: N, triangles: B.triangles };

// ---------------------------------------------------------------- small linear algebra: an affine map is [3x3 row-major, shift]
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = (a) => Math.hypot(a[0], a[1], a[2]), unit = (a) => mul(a, 1 / len(a));
const flip = (p) => [p[0], p[1], -p[2]];
const apply = (A, p) => [0, 1, 2].map((r) => A.L[3 * r] * p[0] + A.L[3 * r + 1] * p[1] + A.L[3 * r + 2] * p[2] + A.t[r]);
const compose = (A, Bm) => {                // A after B
  const L = new Array(9).fill(0);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) for (let k = 0; k < 3; k++) L[3 * r + c] += A.L[3 * r + k] * Bm.L[3 * k + c];
  return { L, t: apply(A, Bm.t) };
};
const linear = (A, v) => [0, 1, 2].map((r) => A.L[3 * r] * v[0] + A.L[3 * r + 1] * v[1] + A.L[3 * r + 2] * v[2]);
// an orthonormal frame from an axis and a second direction (made square to it): columns axis, second, third
const frame = (a, ref) => { const x = unit(a), y = unit(sub(ref, mul(x, dot(ref, x)))); return [x, y, cross(x, y)]; };
// the map taking segment (P0 -> D0, ref0) onto (P1 -> D1, ref1): turn, stretch along the axis by |D1 - P1| / |D0 - P0|,
// and across it by `across` (null: the same as along)
function segMap(P0, D0, ref0, P1, D1, ref1, across = 1) {
  const f0 = frame(sub(D0, P0), ref0), f1 = frame(sub(D1, P1), ref1), k = len(sub(D1, P1)) / len(sub(D0, P0)), s = [k, across ?? k, across ?? k];
  const L = new Array(9).fill(0);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) for (let j = 0; j < 3; j++) L[3 * r + c] += f1[j][r] * s[j] * f0[j][c];
  const A = { L, t: [0, 0, 0] }; A.t = sub(P1, linear(A, P0)); return A;
}
const turnAbout = (pivot, axis, deg) => {   // a turn of deg about the line through pivot along axis (Rodrigues)
  const [x, y, z] = unit(axis), a = deg * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), C = 1 - c;
  const L = [c + x * x * C, x * y * C - z * s, x * z * C + y * s, y * x * C + z * s, c + y * y * C, y * z * C - x * s, z * x * C - y * s, z * y * C + x * s, c + z * z * C];
  const A = { L, t: [0, 0, 0] }; A.t = sub(pivot, linear(A, pivot)); return A;
};

// ---------------------------------------------------------------- the fit
const SHAPE = new Map();
// A shape may carry a second weighting of a few vertices ("alt" beside its "pos"; unpackAlt), taken as each upper arm is
// brought forward: the scan man's arm options (options/scan-arm.html; tools/armpit-weights.mjs). No default shape has one
function shapeOf(name) {
  let S = SHAPE.get(name); if (S) return S;
  const D = shapeData(name), REST = unpack(D);
  let lo = 1e9, hi = -1e9; for (let v = 0; v < N; v++) { lo = Math.min(lo, REST[3 * v + 1]); hi = Math.max(hi, REST[3 * v + 1]); }
  S = { name, REST, bones: D.bones, lo, hi }; if (D.alt) S.ALT = unpackAlt(D.alt, D); SHAPE.set(name, S); return S;
}
const STATURE = LANDMARK.vertex[2] - FLOOR;
// MakeHuman's hip joints are the centres of its thighs' top rings, well in front of a hip's joint centre: with them over
// ours, the sacrum and the spine stand out of the back. So the body is moved back by DEPTH_SHIFT cm, the shift that leaves
// the fewest points of our bones outside it in the neutral pose (check.mjs scans it again and fails if another is better).
// Our chest is deeper, front to back, than MakeHuman's: so the chest, neck and shoulder girdle are also deepened by
// CHEST_DEPTH about the ribcage's centre. Both numbers are the pair that leaves the fewest bone points outside.
// Each shape's pair, found by the same scan on each shape (stage 6, 2026-11-30; stage 3 had -5.5 for its own reduction).
// Stage 9: the fitted shapes (tools/from-makehuman.py) keep their own chest depth, which ANSUR II's band sets: deepening it
// 1.25 times had made the chest 30.4 cm deep, 2 deviations over the survey's mean (audit.mjs). The ribs are fitted into
// that chest instead: a third number moves the chest, neck and shoulder girdle forward by that many cm over the bones
// (MakeHuman's trunk stands further back over its hips than our thorax does over ours), the shift that leaves the fewest
// bone points outside, scanned as the other two are (check.mjs); sx is the depth the band asks for, not scanned.
export const FIT_DEPTH = { today: [-6, 1.15], built: [-5, 1.25], builtChest75: [-5, 1.25], builtChest50: [-5, 1.25], builtWide: [-5, 1.25], builtWider: [-5, 1.25], fitted: [-7, 1, 1], fittedLean: [-6, 1, 0],
  // the woman (2026-12-02, a first look): her own chest depth kept (or deepened at most 1.1 times), body and chest moved by
  // the same scan, on our skeleton, which is a man's: ANSUR II's mean man's stature and joints (muscle-visuals.md, the woman)
  womanToned: [-5, 1.15, 0.5], womanAthletic: [-5.5, 1, 1], womanStrong: [-5.5, 1.05, 2] };
// Stage 7, round two: shapes with MakeHuman's shoulder-width shape (tools/from-makehuman.py). That shape widens the frame:
// MakeHuman's shoulder joints move out. Our skeleton's shoulders are ANSUR II's mean, and the fit below pins MakeHuman's
// joints onto ours, which would undo the widening at the arm and keep it only at the ribs. So these shapes carry a broader
// frame instead: frameOf(shape) cm a side, MakeHuman's own shift of its shoulder joint (upperarm01's head) from the shape
// it widens, at our scale. A pose drawn with one of them sets pose.frame to it (engine.mjs: the collarbone that much
// longer, so the arm's bones, muscles and skin all move out together); the fit takes the same amount off the shoulder
// blade's skin, which MakeHuman's shape has already moved out
const WIDENS = { builtWide: "builtChest50", builtWider: "builtChest50" };
// Stage 9: a shape that mixes in the shoulder-width target with other changes has no shape beside it that differs by that
// target alone; its broader frame is builtWide's per unit of the target (stage 7 measured it linear in the level)
export function frameOf(shape) {
  if (shape === "fittedLean") { const S = shapeOf(shape), k = STATURE / (S.hi - S.lo); return k * S.bones["upperarm01.R"][0][2] - JOINT.humerus[2]; }
  const base = WIDENS[shape];
  if (!base) { const level = shapeData(shape)?.mix?.["measure-shoulder-dist-incr"]; return level ? frameOf("builtWide") * level / B.shapes.builtWide.mix["measure-shoulder-dist-incr"] : 0; }
  const S = shapeOf(shape), B0 = shapeOf(base), scale = STATURE / (S.hi - S.lo);
  return scale * (S.bones["upperarm01.R"][0][2] - B0.bones["upperarm01.R"][0][2]);
}
export const DEPTH_SHIFT = FIT_DEPTH.today[0], CHEST_DEPTH = FIT_DEPTH.today[1];
const ours = (seg, side) => (side === "L" ? flip(JOINT[seg]) : JOINT[seg]);
const oursLm = (name, side) => (side === "L" ? flip(LANDMARK[name].slice(1)) : LANDMARK[name].slice(1));
const dominant = (v) => B.influences[INF[4 * v]];

export function fitInfluences(dx, sx, shape = "today", tx) {
  const S = shapeOf(shape), REST = S.REST, lo = S.lo, bone = (name, end = 0) => S.bones[name][end];
  if (dx === undefined) [dx, sx, tx] = FIT_DEPTH[shape] || FIT_DEPTH.today;
  tx ??= (FIT_DEPTH[shape] || [])[2] || 0;
  const SCALE = STATURE / (S.hi - S.lo), HIPS = mul(add(bone("upperleg01.L"), bone("upperleg01.R")), 0.5);
  const G = { L: [SCALE, 0, 0, 0, SCALE, 0, 0, 0, SCALE], t: [-SCALE * HIPS[0] + dx, FLOOR - SCALE * lo, -SCALE * HIPS[2]] };
  const g = (p) => apply(G, p), c = RIBCAGE.c[0], chest = compose({ L: [sx, 0, 0, 0, 1, 0, 0, 0, 1], t: [c - sx * c + tx, 0, 0] }, G);
  const FIT = {}, REPORT = { stature: STATURE, scale: SCALE, joints: {} };
  for (const n of ["pelvis", "lumbar", "head"]) FIT[n] = G;
  for (const n of ["thorax", "neck"]) FIT[n] = chest;
  for (const side of SIDES) {
    const m = (b, end) => g(bone(b + "." + side, end)), s = side === "R" ? 1 : -1;
    FIT["clavicle" + side] = chest;
    FIT["scapula" + side] = frameOf(shape) ? compose({ L: [1, 0, 0, 0, 1, 0, 0, 0, 1], t: [0, 0, -s * frameOf(shape)] }, chest) : chest;
    // the arm
    const sh = m("upperarm01"), el = m("lowerarm01"), wr = m("wrist"), tip = m("finger3-3", 1), ix = m("finger2-1"), lt = m("finger5-1");
    const hinge = cross(sub(el, sh), sub(wr, el)), hinge1 = [0, 0, 1];            // ours: flexion swings the forearm to +X
    const hum = segMap(sh, el, hinge, ours("humerus", side), ours("forearm", side), hinge1);
    const fa = segMap(el, wr, hinge, ours("forearm", side), ours("hand", side), hinge1);
    const tip1 = [JOINT.hand[0], JOINT.hand[1] - BODY.handToTip, s * JOINT.hand[2]];
    const hand = segMap(wr, tip, sub(ix, lt), ours("hand", side), tip1, [0, 0, s], null);
    // the forearm's twist between its two ends, about our forearm's axis, shared out: half at mid-forearm
    const axis = sub(ours("hand", side), ours("forearm", side)), across = (v) => unit(sub(v, mul(unit(axis), dot(v, unit(axis)))));
    const r0 = sub(sub(ix, lt), mul(unit(sub(wr, el)), dot(sub(ix, lt), unit(sub(wr, el)))));
    const vf = across(linear(fa, r0)), vh = across(linear(hand, r0)), twist = Math.atan2(dot(cross(vf, vh), unit(axis)), dot(vf, vh)) * 180 / Math.PI;
    FIT["humerus" + side] = compose(hum, G); FIT["forearm" + side] = compose(fa, G);
    FIT["forearm2" + side] = compose(compose(turnAbout(ours("forearm", side), axis, twist / 2), fa), G);
    FIT["hand" + side] = compose(hand, G);
    for (const f of B.influences) if (/^f\d\d[LR]$/.test(f) && f.endsWith(side)) FIT[f] = FIT["hand" + side];
    // the leg: the foot's sole first, then the thigh about its own top, then the shank between them
    let heel = null, toe = null;
    for (let v = 0; v < N; v++) if (dominant(v) === "foot" + side) { const p = g(REST.subarray(3 * v, 3 * v + 3)); if (!heel || p[0] < heel[0]) heel = p; if (!toe || p[0] > toe[0]) toe = p; }
    heel = [heel[0], FLOOR, heel[2]]; toe = [toe[0], FLOOR, toe[2]];
    const foot = segMap(heel, toe, [0, 1, 0], [...oursLm("heel", side)], [...oursLm("toe", side)], [0, 1, 0]);
    const hip = m("upperleg01"), knee = m("lowerleg01"), ankle = m("foot");
    const fem = segMap(hip, knee, [1, 0, 0], hip, ours("tibia", side), [1, 0, 0]);
    const tib = segMap(knee, ankle, [1, 0, 0], ours("tibia", side), apply(foot, ankle), [1, 0, 0]);
    FIT["femur" + side] = compose(fem, G); FIT["tibia" + side] = compose(tib, G); FIT["foot" + side] = compose(foot, G);
    if (side === "R") Object.assign(REPORT.joints, {
      shoulder: [sh, ours("humerus", side)], elbow: [el, ours("forearm", side)], wrist: [wr, ours("hand", side)], fingertip: [tip, tip1],
      hip: [hip, ours("femur", side)], knee: [knee, ours("tibia", side)], ankle: [ankle, ours("foot", side)], footAnkle: [apply(foot, ankle), ours("foot", side)],
      heelToe: [len(sub(toe, heel)), len(sub(oursLm("toe", side), oursLm("heel", side)))], twist,
    });
  }
  // each influence: its segment, side, and the map into that segment's own neutral coordinates (the left side's are the
  // right's mirrored, as everywhere in skeleton.mjs)
  const influences = B.influences.map((n) => {
    const side = /[LR]$/.test(n) && n !== "pelvis" ? n.slice(-1) : "R", A = FIT[n];
    if (!A) throw new Error("body.mjs: no fit for influence " + n);
    const local = side === "L" ? { L: A.L.map((v, i) => (i >= 6 ? -v : v)), t: flip(A.t) } : A;
    return { name: n, seg: SEG_OF(n), side, A: local, twist: n.startsWith("forearm2") ? 0.5 : n.startsWith("forearm") ? 0 : null };
  });
  influences.shape = S;
  return { influences, report: REPORT };
}
const SEG_OF = (n) => (/^f\d\d/.test(n) ? "hand" : n.replace(/[LR]$/, "").replace("forearm2", "forearm"));
const FITTED = fitInfluences();
const fittedShapes = new Map([["today", FITTED.influences]]);
// a shape's fitted influences (made once)
export function shapeInfluences(name = "today") {
  let I = fittedShapes.get(name); if (I) return I;
  I = fitInfluences(undefined, undefined, name).influences;
  fittedShapes.set(name, I); return I;
}
// each body vertex's part: the segment and side of its largest influence (a finger counts as its hand), e.g. "forearmL"
export const BODY_PART = Array.from({ length: N }, (_, v) => { const n = B.influences[INF[4 * v]]; return SEG_OF(n) + (/[LR]$/.test(n) ? n.slice(-1) : ""); });
export const INFLUENCES = FITTED.influences, FIT_REPORT = FITTED.report;
// a shape's rest positions on the reduced mesh (stage 7 carries the reduced mesh's fields over to the whole mesh)
export const shapeRest = (name) => shapeOf(name).REST;
export const shapeBones = (name) => shapeOf(name).bones;

// ---------------------------------------------------------------- posing
// The world positions of the body's vertices in frame F (engine.mjs solve) for pose `pose`: Float32Array, 3 per vertex
const m4a = (M, A) => {                    // column-major mat4 times an affine map -> [3x3 row-major, shift]
  const L = new Array(9);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) L[3 * r + c] = M[r] * A.L[c] + M[4 + r] * A.L[3 + c] + M[8 + r] * A.L[6 + c];
  return { L, t: [0, 1, 2].map((r) => M[r] * A.t[0] + M[4 + r] * A.t[1] + M[8 + r] * A.t[2] + M[12 + r]) };
};
// Stage 7: `opts.mesh` poses another mesh in the same rest pose with the same influences ({ N, REST, INF, WT }: the
// whole-resolution body or the head's pieces, person.mjs); `opts.blend` "dq" blends the segments' movements as dual
// quaternions (Kavan et al. 2008, "Geometric skinning with approximate dual quaternion blending") instead of linearly.
// The fit maps (A_i) are not rigid (they scale and stretch), so they are still blended linearly, into the neutral pose;
// only each segment's rigid movement from there (M_i, with the forearm's twist) is blended as a dual quaternion, so a
// joint turned far (the shoulder overhead, the hip in a squat) no longer pulls its skin in toward the bone.
export const BLEND = { mode: "linear" };
const quatOf = (R) => {                    // row-major 3x3 rotation -> unit quaternion [w, x, y, z]
  const [a, b, c, d, e, f, g, h, i] = R, tr = a + e + i; let q;
  if (tr > 0) { const s = Math.sqrt(tr + 1) * 2; q = [s / 4, (h - f) / s, (c - g) / s, (d - b) / s]; }
  else if (a > e && a > i) { const s = Math.sqrt(1 + a - e - i) * 2; q = [(h - f) / s, s / 4, (b + d) / s, (c + g) / s]; }
  else if (e > i) { const s = Math.sqrt(1 + e - a - i) * 2; q = [(c - g) / s, (b + d) / s, s / 4, (f + h) / s]; }
  else { const s = Math.sqrt(1 + i - a - e) * 2; q = [(d - b) / s, (c + g) / s, (f + h) / s, s / 4]; }
  const l = Math.hypot(...q); return q.map((x) => x / l);
};
const MIRROR = { L: [1, 0, 0, 0, 1, 0, 0, 0, -1], t: [0, 0, 0] };
export function poseBody(F, pose, out, influences = INFLUENCES, opts = {}) {
  const mesh = opts.mesh || null, n = mesh ? mesh.N : N, REST = mesh ? mesh.REST : influences.shape.REST, I4 = mesh ? mesh.INF : INF, W4 = mesh ? mesh.WT : WT;
  if (!out) out = new Float32Array(n * 3);
  const twistOf = (inf) => {
    if (inf.twist === null) return null;
    // engine.mjs turns the forearm by its pronation about its own long axis: take back all of it at the elbow, half mid-way
    const pron = ((pose[inf.side] || {}).pron || 0) * (1 - inf.twist), j = JOINT.forearm;       // sign checked against the elbow's hinge
    return turnAbout(j, sub(JOINT.hand, j), pron);
  };
  // Stage 10: `opts.dq`, a set of segment names: a vertex every one of whose influences is in it (the knee's, the
  // elbow's) is blended as a dual quaternion, every other linearly
  const dqSet = opts.dq || null, allDq = (opts.blend || BLEND.mode) === "dq";
  let parts = null, mats = null;
  if (allDq || dqSet) {
    // each influence: its fit A' (into neutral) and its rigid movement M' (a rotation and a shift), with a mirror (the
    // left side's frames) moved from M into A, since a dual quaternion holds no mirror
    parts = influences.map((inf) => {
      const M = modelOfF(F, inf.seg, inf.side), tw = twistOf(inf);
      let R = m4a(M, tw || { L: [1, 0, 0, 0, 1, 0, 0, 0, 1], t: [0, 0, 0] }), A = inf.A;
      const L = R.L, det = L[0] * (L[4] * L[8] - L[5] * L[7]) - L[1] * (L[3] * L[8] - L[5] * L[6]) + L[2] * (L[3] * L[7] - L[4] * L[6]);
      if (det < 0) { R = { L: L.map((v, i) => (i % 3 === 2 ? -v : v)), t: R.t }; A = compose(MIRROR, A); }
      const q = quatOf(R.L), [tx, ty, tz] = R.t;                     // dual part: half the shift (as a pure quaternion) times q
      const d = [-0.5 * (tx * q[1] + ty * q[2] + tz * q[3]), 0.5 * (tx * q[0] + ty * q[3] - tz * q[2]), 0.5 * (-tx * q[3] + ty * q[0] + tz * q[1]), 0.5 * (tx * q[2] - ty * q[1] + tz * q[0])];
      return { A, q, d };
    });
  }
  if (!allDq) mats = influences.map((inf) => { const M = modelOfF(F, inf.seg, inf.side), tw = twistOf(inf); return m4a(M, tw ? compose(tw, inf.A) : inf.A); });
  const useDq = allDq ? null : dqSet ? influences.map((inf) => dqSet.has(inf.seg)) : null;
  for (let v = 0; v < n; v++) {
    let dq = allDq;
    if (useDq) { dq = true; for (let k = 0; k < 4; k++) if (W4[4 * v + k] && !useDq[I4[4 * v + k]]) { dq = false; break; } }
    if (dq) {
      const x = REST[3 * v], y = REST[3 * v + 1], z = REST[3 * v + 2];
      let nx = 0, ny = 0, nz = 0, b0 = 0, b1 = 0, b2 = 0, b3 = 0, e0 = 0, e1 = 0, e2 = 0, e3 = 0, q0 = null;
      for (let k = 0; k < 4; k++) {
        const w = W4[4 * v + k]; if (!w) continue;
        const p = parts[I4[4 * v + k]], f = w / 255, L = p.A.L, q = p.q, d = p.d;
        nx += f * (L[0] * x + L[1] * y + L[2] * z + p.A.t[0]); ny += f * (L[3] * x + L[4] * y + L[5] * z + p.A.t[1]); nz += f * (L[6] * x + L[7] * y + L[8] * z + p.A.t[2]);
        if (!q0) q0 = q;
        const s = q[0] * q0[0] + q[1] * q0[1] + q[2] * q0[2] + q[3] * q0[3] < 0 ? -f : f;   // the shorter way round
        b0 += s * q[0]; b1 += s * q[1]; b2 += s * q[2]; b3 += s * q[3]; e0 += s * d[0]; e1 += s * d[1]; e2 += s * d[2]; e3 += s * d[3];
      }
      const l = Math.hypot(b0, b1, b2, b3) || 1; b0 /= l; b1 /= l; b2 /= l; b3 /= l; e0 /= l; e1 /= l; e2 /= l; e3 /= l;
      // turn n by b, then shift by 2 (b0 e_v - e0 b_v + b_v x e_v)
      const cx = b2 * nz - b3 * ny + b0 * nx, cy = b3 * nx - b1 * nz + b0 * ny, cz = b1 * ny - b2 * nx + b0 * nz;
      const rx = nx + 2 * (b2 * cz - b3 * cy), ry = ny + 2 * (b3 * cx - b1 * cz), rz = nz + 2 * (b1 * cy - b2 * cx);
      out[3 * v] = rx + 2 * (b0 * e1 - e0 * b1 + b2 * e3 - b3 * e2);
      out[3 * v + 1] = ry + 2 * (b0 * e2 - e0 * b2 + b3 * e1 - b1 * e3);
      out[3 * v + 2] = rz + 2 * (b0 * e3 - e0 * b3 + b1 * e2 - b2 * e1);
      continue;
    }
    const x = REST[3 * v], y = REST[3 * v + 1], z = REST[3 * v + 2]; let px = 0, py = 0, pz = 0;
    for (let k = 0; k < 4; k++) {
      const w = W4[4 * v + k]; if (!w) continue;
      const A = mats[I4[4 * v + k]], f = w / 255, L = A.L;
      px += f * (L[0] * x + L[1] * y + L[2] * z + A.t[0]); py += f * (L[3] * x + L[4] * y + L[5] * z + A.t[1]); pz += f * (L[6] * x + L[7] * y + L[8] * z + A.t[2]);
    }
    out[3 * v] = px; out[3 * v + 1] = py; out[3 * v + 2] = pz;
  }
  const alt = mesh ? mesh.ALT : influences.shape.ALT;
  if (alt) {
    const share = { R: altShare(F, "R", alt.rule), L: altShare(F, "L", alt.rule) };
    if (share.R || share.L) {
      const Q = poseBody(F, pose, undefined, influences, { ...opts, mesh: alt, unrested: true });
      for (let i = 0; i < alt.N; i++) {
        const v = alt.idx[i], s = alt.side[i] ? share.L : share.R; if (!s) continue;
        for (let k = 0; k < 3; k++) out[3 * v + k] += s * (Q[3 * i + k] - out[3 * v + k]);
      }
    }
  }
  if (pose && pose.rest && !opts.unrested) restOn(out, pose.rest, (v) => influences[I4[4 * v]].seg);
  return out;
}
// The second weighting (the scan man's arm, options/scan-arm.html; tools/armpit-weights.mjs): the skin behind his shoulder
// and at the back of his armpit weighted to the shoulder blade instead of the upper arm, its rest place solved so that,
// standing, it lies exactly where the first weighting puts it. A vertex is posed by both and placed between them by how
// far its upper arm is brought forward of its shoulder blade (flexion, the arm's long axis in the blade's frame, seen from
// the side): none of the second at rule.from degrees or less (the arm hanging, or pulled back, as at the row's top, where
// the skin goes with the arm), all of it at rule.to or more (the goblet squat's hold, where the first weighting rolls
// that skin forward with the arm into a mass behind it); smoothly between; and with rule.off [a, b], none again from b
// degrees on (the arm reaching further forward, where the first weighting showed no mass). data: { idx, side (0 right,
// 1 left), inf, wt, pos (quantized as the shape's own), rule }, as the tool writes it
export function unpackAlt(A, D) {
  const idx = Uint32Array.from(new Uint16Array(bytes(A.idx).buffer)), n = idx.length, q = new Uint16Array(bytes(A.pos).buffer), REST = new Float32Array(n * 3);
  for (let i = 0; i < n * 3; i++) REST[i] = D.lo[i % 3] + q[i] * D.step[i % 3];
  return { N: n, idx, side: bytes(A.side), REST, INF: bytes(A.inf), WT: bytes(A.wt), rule: A.rule };
}
export function altShare(F, side, rule) {
  const H = modelOfF(F, "humerus", side), S = modelOfF(F, "scapula", side), y = [H[4], H[5], H[6]];
  const a = [0, 1, 2].map((r) => S[4 * r] * y[0] + S[4 * r + 1] * y[1] + S[4 * r + 2] * y[2]), flex = Math.atan2(-a[0], a[1]) * 180 / Math.PI;
  const ss = (e0, e1) => { const t = Math.min(1, Math.max(0, (flex - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
  return ss(rule.from, rule.to) * (rule.off ? 1 - ss(rule.off[0], rule.off[1]) : 1);
}
// Lying on a surface (batch 1, the floor press; the bridge, the dead bug and the lying stretches too): a pose with
// `rest: { y }` lies on the level surface at height y, and the flesh of the parts it lies on (REST_PARTS: the trunk, the
// head and neck, the upper arms and thighs, never the hands or feet, which are placed on it by their own landmarks) is
// pressed flat on it: no skin below it. The exercise places the skeleton so its bones stay above the surface by the
// flesh under them, the skin sinking into it only as far as that flesh gives (check.mjs measures both on the posed
// skin, from poseBody with opts.unrested). segOf(v): vertex v's strongest influence's segment
export const REST_PARTS = /^(pelvis|lumbar|thorax|scapula|clavicle|neck|head|humerus|femur)$/;
export function restOn(P, rest, segOf) {
  const y = rest.y || 0;
  for (let v = 0, n = P.length / 3; v < n; v++) if (P[3 * v + 1] < y && REST_PARTS.test(segOf(v))) P[3 * v + 1] = y;
  return P;
}
// Smooth normals of posed positions (area-weighted, summed at each corner)
export function bodyNormals(P, out = new Float32Array(P.length), I = BODY_INDEX) {
  out.fill(0);
  for (let t = 0; t < I.length; t += 3) {
    const i = I[t] * 3, j = I[t + 1] * 3, k = I[t + 2] * 3;
    const ux = P[j] - P[i], uy = P[j + 1] - P[i + 1], uz = P[j + 2] - P[i + 2], wx = P[k] - P[i], wy = P[k + 1] - P[i + 1], wz = P[k + 2] - P[i + 2];
    const cx = uy * wz - uz * wy, cy = uz * wx - ux * wz, cz = ux * wy - uy * wx;
    for (const v of [i, j, k]) { out[v] += cx; out[v + 1] += cy; out[v + 2] += cz; }
  }
  for (let v = 0; v < out.length; v += 3) { const l = Math.hypot(out[v], out[v + 1], out[v + 2]) || 1; out[v] /= l; out[v + 1] /= l; out[v + 2] /= l; }
  return out;
}
// Whether point p is inside the closed surface P: the generalised winding number (the solid angle the surface
// subtends at p, over 4 pi; Van Oosterom & Strackee 1983 for each triangle's), 1 inside and 0 outside
export function windingNumber(P, p) {
  const I = BODY_INDEX; let total = 0;
  for (let t = 0; t < I.length; t += 3) {
    const a = [P[I[t] * 3] - p[0], P[I[t] * 3 + 1] - p[1], P[I[t] * 3 + 2] - p[2]], b = [P[I[t + 1] * 3] - p[0], P[I[t + 1] * 3 + 1] - p[1], P[I[t + 1] * 3 + 2] - p[2]], c = [P[I[t + 2] * 3] - p[0], P[I[t + 2] * 3 + 1] - p[1], P[I[t + 2] * 3 + 2] - p[2]];
    const la = len(a), lb = len(b), lc = len(c);
    total += 2 * Math.atan2(dot(a, cross(b, c)), la * lb * lc + dot(a, b) * lc + dot(b, c) * la + dot(c, a) * lb);
  }
  return total / (4 * Math.PI);
}

// ---------------------------------------------------------------- a hand closed round a handle
// No joint angles are assumed: each finger (index to little; the thumb stays as it is) is wrapped round the handle one
// bone at a time, from the knuckle out. Each bone turns about its own joint, round the handle's axis, until the next
// joint touches the handle's surface plus the finger's own half-thickness, measured from the mesh. If it never touches,
// the bone turns to where it comes closest. handles: { R | L: { c, dir, r } } in that side's hand coordinates.
export function gripInfluences(handles, influences = INFLUENCES) {
  const out = influences.slice(), at = (A, p) => apply(A, p), S = influences.shape, REST = S.REST, bone = (name, end = 0) => S.bones[name][end];
  out.shape = S;
  for (const side of SIDES) {
    const h = handles[side]; if (!h) continue;
    const hand = influences.find((i) => i.name === "hand" + side).A, axis = unit(h.dir[2] < 0 ? mul(h.dir, -1) : h.dir);
    const toAxis = (p) => { const d = sub(p, h.c); return len(sub(d, mul(axis, dot(d, axis)))); };
    for (let f = 2; f <= 5; f++) {
      const name = (k) => `finger${f}-${k}.${side}`;
      let pts = [1, 2, 3].map((k) => at(hand, bone(name(k)))).concat([at(hand, bone(name(3), 1))]);
      // the finger's half-thickness: how far its first bone's vertices lie from the line of that bone, on average
      const gi = B.influences.indexOf(`f${f}1${side}`); let sum = 0, cnt = 0;
      for (let v = 0; v < N; v++) if (INF[4 * v] === gi) {
        const p = at(hand, REST.subarray(3 * v, 3 * v + 3)), d = sub(p, pts[0]), a = unit(sub(pts[1], pts[0]));
        sum += len(sub(d, mul(a, dot(d, a)))); cnt++;
      }
      const reach = h.r + (cnt ? sum / cnt : 0.8);
      let turn = { L: [1, 0, 0, 0, 1, 0, 0, 0, 1], t: [0, 0, 0] };
      for (let k = 0; k < 3; k++) {
        let best = 0, bestD = Infinity;
        for (let deg = 0; deg <= 150; deg++) {
          const d = toAxis(apply(turnAbout(pts[k], axis, deg), pts[k + 1]));
          if (d < bestD) { bestD = d; best = deg; }
          if (d <= reach) { best = deg; break; }
        }
        const R = turnAbout(pts[k], axis, best); turn = compose(R, turn);
        pts = pts.map((p, i) => (i > k ? apply(R, p) : p));
        const n = out.findIndex((i) => i.name === `f${f}${k + 1}${side}`);
        out[n] = { ...out[n], A: compose(turn, hand), grip: best };
      }
    }
  }
  return out;
}

// The seat (2026-12-03, the owner on the deadlift at his Mac's size: "an ass pointed at the screen"): which vertices are
// the buttocks and which the crotch, so a check can ask what a close view centres on and how much of it they fill. In the
// rest pose (x forward, y up, z to his right), within the shorts: the buttocks behind the hip joints by more than
// SEAT.behind cm and above the gluteal fold (SEAT.fold cm under the hip joints) [m]; the crotch within SEAT.crotch cm of
// the midline and below the hip joints [m]. label[v]: "seat", "crotch" or BODY_PART[v]
export const SEAT = { behind: 2, fold: 13, crotch: 4.5 };
const seatMemo = new Map();
export function seatLabels(shape = "today") {
  let out = seatMemo.get(shape); if (out) return out;
  const S = shapeOf(shape), f = shortsField(shape), hip = (sd) => S.bones["upperleg01." + sd][0];
  const hx = (hip("R")[0] + hip("L")[0]) / 2, hy = (hip("R")[1] + hip("L")[1]) / 2;
  out = BODY_PART.slice();
  for (let v = 0; v < N; v++) {
    if (f[v] <= 0) continue;
    const x = S.REST[3 * v], y = S.REST[3 * v + 1], z = S.REST[3 * v + 2];
    if (Math.abs(z) < SEAT.crotch && y < hy) out[v] = "crotch";
    else if (x < hx - SEAT.behind && y > hy - SEAT.fold) out[v] = "seat";
  }
  seatMemo.set(shape, out); return out;
}

// ---------------------------------------------------------------- stage 6: gym shorts, a region of the skin
// No new geometry: each vertex of the trunk's lower part and the thighs gets how far (cm, in the rest pose) it lies inside
// the shorts' two edges, the waistband level with MakeHuman's spine04 joint (a little below the navel) and the hem half
// way from the hip joint to the knee; the shader colours where that is above 0, so the edges are contours through the
// triangles. Everything else (the arms, hands, feet, above the waist) is outside.
// SHORTS.hemUp (cm; 0 on every body but one): the hem that much higher. Route B's picked man (options/build-scan.sh sets
// 2.5): the owner's pick F (2026-12-04, options/scan-previews.html), so more of his thigh shows. His waistband stays at
// spine04 as on every body (F; the refit's waistband on our pelvis, options/scan-refit.html, was dropped with it).
export const SHORTS = { hem: 0.5, hemUp: 2.5 };
// GOBLET.nearer (cm; 0 on every body but one): the goblet squat's dumbbell held that much nearer the chest than on the
// default body (exercises.mjs BELL), so its lower head rests on this body's own chest skin (check.mjs: within 1 cm of it).
// Route B's picked man (options/build-scan.sh sets it): his chest stands 2.96 cm further back at the dumbbell than the
// default body's, whose fit moves the chest 2 cm forward (FIT_DEPTH.fittedLean). GOBLET.palm (cm; 0 on every body but
// one): the palms that much further up the handle in the goblet hold (exercises.mjs HOLD), so the cupped hand's skin meets
// the top head on this body as on the default (check.mjs, the cup; measured, the scan man passes it 0.6 cm higher)
export const GOBLET = { nearer: 2.9, lower: 0.7, palm: 1.5 };
// FLOOR_FIT (exercises.mjs FLOOR_PRESS.fit): how the floor press lays this body on the floor: the pelvis's height (cm) and
// lean beyond the tilt, the neck, the ankles along the floor (cm) and the upper arm's slope at the bottom (degrees), solved
// on this body's own posed skin by tools/floor-fit.mjs for FLOOR_PRESS.skin (the flesh pressed under the buttocks, upper
// back, head and elbow; the first two this body's own, FLOOR_SKIN) and the knees at FLOOR_PRESS.knee. Route B's picked
// man has his own (options/build-scan.sh sets it): his flesh lies differently under the pelvis and the back, so the
// default's fit pressed his back 2.65 cm, his buttocks 0.34 and his elbows 1.77, his head off the floor
export const FLOOR_FIT = { y: 13.18, lean: 5.48, neck: -14.69, ankle: 56.37, slope: 12.65 };
// FLOOR_SKIN (cm; exercises.mjs FLOOR_PRESS.skin, what tools/floor-fit.mjs solves FLOOR_FIT for): the flesh pressed into
// the floor under the buttocks and under the upper back at the top, a share of the flesh this body has there (its lowest
// bone over its lowest skin): the default body's 2.5 of 5.5 cm and 1 of 2.4, 45% and 44%, under the 48 (14)% measured
// under 30% of body weight (exercises.mjs SOURCES.flesh). Route B's picked man (options/build-scan.sh sets it and says
// why): the buttocks the same share of his own flesh (3.6 cm): 1.73, 48% as solved (the default's cm pressed 65%, outside
// the source's spread); the upper back 0.6 (21% of his 2.9 cm), as his straightened upper back (B) has it: pressed more,
// his trunk sinks below the back of his shoulders and the fit lifts his elbows off the floor
export const FLOOR_SKIN = { buttocks: 1.73, back: 0.6 };
// FLOOR_VIEW.pad: the floor press's close view's margin (exercises.mjs view.close.fit.pad: the share of the panel kept
// round his head, chin, shoulders, grips and dumbbells at every moment). Route B's picked man (options/build-scan.sh sets
// it): 0.035, which frames his chest as large as the default's at 0.06 (the top of the rep: 1.41% of the 450x280 close
// panel against 1.42, 1.28 at 393x221 against 1.29), never closer (the owner, 2026-12-03: "the chest is too zoomed in");
// at 0.06 his lying fit (neck and lean) stretched the frame 4% taller and his triceps, a seventh smaller in its window
// than the default's at one scale, filled 0.49% (check.mjs: at least 0.5)
export const FLOOR_VIEW = { pad: 0.035 };
// RDL_FIT (exercises.mjs RDL.com and RDL.leg): the Romanian deadlift fitted to this body.
//   leg: the front of this body's legs for the dumbbells, as tapered rods round the bones (radius in cm at the top and the
//     bottom of each bone, and the taper's power), fitted so the dumbbells touch this body's own skin from the thigh down
//     to the shin without entering it (check.mjs: -1 to 2 cm at every moment)
//   com: where the centre of mass is held, heel to toe [m: no source gives it]; with the rods it sets how far the hips
//     sit back, so how upright the shins stay ("keep your shins upright": check.mjs at most 5 degrees)
// Route B's picked man has his own (options/build-scan.sh sets them): his shin's front stands 1.8-2.0 cm ahead of the
// bones' axis from 26 to 35 cm up against the default body's 3.0-3.3 (the same standing and at the bottom: his shape, not
// the pose), so the default's rods held his dumbbells 2.7 cm off his shins at the bottom; his slimmer rod pulls the
// dumbbells back, which moves his balance back, and held at the default's 0.4 his shins tipped 5.1 degrees, so his
// centre of mass is held a little further back
export const RDL_FIT = { com: 0.38, leg: { thigh: [9.5, 4.5, 2], shank: [3.5, 0, 1] } };
// BOX_FIT (exercises.mjs BOX.stance and the box squat's arms): the box squat fitted to this body's shoulders.
//   stance: "feet about shoulder-width apart, toes turned slightly out": each ankle z cm from the midline, against the
//     shoulder joints where the player draws them (with this body's frame, frameOf; check.mjs: 0.9-1.15x), and each foot
//     turned toeOut degrees (its heel-to-second-toe line about 6 less; check.mjs: 3-10, Myer). The knee bends toward the
//     foot's turn, so a wider stance needs the foot turned a little more to keep the knee over it ("Knees caving in":
//     check.mjs, within 0.5 cm of the foot's line at the bottom)
//   framed: the arms' reach placed from the shoulder joints where this body's frame puts them (frameOf("fittedLean"), the
//     body the player draws), so each arm hangs at the length it was set for ("the elbow nearly straight"); false places
//     it from the frameless shoulder, and the frame then moves the shoulder out under a hand that stays put, which bends
//     the elbow (the default body's frame is 0.39 cm a side: its elbow 8 degrees at most, kept as it was)
// Route B's picked man has his own (options/build-scan.sh sets them): his frame is 2.21 cm a side, his shoulder joints
// 38.0 cm apart against the default's 34.7, so the default's stance put his ankles 0.89x his shoulders apart, and his
// elbows bent to 16 degrees at the bottom (limit 15), where the hands are furthest out from the shoulders
export const BOX_FIT = { stance: { z: 17.8, toeOut: 15 }, framed: true };
// ROW_VIEW (teach.mjs SHAPE_REP.fittedLean): the Single-Arm Row's rep camera for the body the player draws (degrees: yaw
// from behind, + to the right; pitch from above). The default body's is the raised view turned back 6 toward square on
// (stage 9: the least turn whose window shows at least 80% of round five's working muscles with a margin, 84-95%, the
// supporting arm 29-44% shown; check.mjs). Route B's picked man has his own (options/build-scan.sh sets it): from the
// default's view his fuller back and working arm hid his muscles (74% of round five's at mid-lift; his shape: the
// default's skeleton under his skin shows 66%), and the skeleton fitted inside him (the shoulder girdle 1.41 cm lower)
// hid more of his supporting arm (25% at the bottom, against 29); turned 13 and raised 46, both show with a margin
// (window 82-101%, arm 41-44%, the dumbbell's rise 99% of the default view's; options/row-fit.html)
export const ROW_VIEW = { yaw: -13, pitch: 46 };
// COUCH_FIT.palm (cm; 0 on every body but one): added to exercises.mjs COUCH.palm, each palm's landmark that much
// further above the top of the front thigh in the couch stretch, so the hand's skin rests on this body's own thigh skin
// (check.mjs, within 1 cm). Route B's picked man (options/build-scan.sh sets it): with our own hands kept on his wrists
// (2026-12-05) his right palm, the one nearer the hip, stood 1.5-1.6 cm off his thigh at the default's height
export const COUCH_FIT = { palm: { L: 0, R: -1.4 } };
const shortsMemo = new Map();
export function shortsField(shape = "today") {
  let out = shortsMemo.get(shape); if (out) return out;
  const S = shapeOf(shape), b = (n) => S.bones[n][0], OK = new Set(["pelvis", "lumbar", "femurL", "femurR"]);
  const up = SHORTS.hemUp * (S.hi - S.lo) / STATURE, waist = b("spine04")[1];
  const hem = (side) => b("upperleg01." + side)[1] - SHORTS.hem * (b("upperleg01." + side)[1] - b("lowerleg01." + side)[1]) + up;
  out = new Float32Array(N);
  for (let v = 0; v < N; v++) {
    const y = S.REST[3 * v + 1], z = S.REST[3 * v + 2];
    out[v] = OK.has(BODY_PART[v]) ? Math.min(waist - y, y - hem(z >= 0 ? "R" : "L")) : -5;
  }
  shortsMemo.set(shape, out); return out;
}
