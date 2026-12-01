// Stage 10: the skin bound to the muscles under it, for moves.mjs (design/anatomy/moves-<shape>.mjs).
//
//   node design/anatomy/tools/moves.mjs <skin.json> fittedLean [relief share] > design/anatomy/moves-fittedLean.mjs
//
// <skin.json> is tools/from-bodyparts3d.py --skin's output (the muscles under the skin, BodyParts3D, in our skeleton's
// neutral pose; right side, the left mirrored), as stage 8's relief uses it. For the whole mesh of one shape standing in
// its rest pose (its frame, its relief at the share Now draws it with):
//   1. each muscle's attachments: its vertices within FOOT cm of one of BodyParts3D's bones (surface.mjs REAL_BONES),
//      grouped by the bone's segment. The segment furthest down the chain (DEPTH) is its distal end, the rest its
//      proximal end. A muscle touching one segment only rides it, as the skin already does, and is left out
//   2. from every skin vertex of the trunk and limbs, straight in (against its normal) to the first muscle surface,
//      as tools/relief.mjs looks (up to DEEP cm in, or the muscle up to OUT cm outside the skin)
//   3. the vertex is bound to that point of the muscle: the nearest proximal and distal attachment points to it, how far
//      along the line between them it lies (t, 0 to 1), the muscle's offset from that line (m), and a weight: 1 where the muscle lies within NEAR cm of the
//      skin, fading to 0 at FAR cm (deeper, the skin's shape is not the muscle's), and 1 where the muscle lies within
//      LINE[0] cm of the line between its attachments, fading to 0 at LINE[1] (a sheet wrapped round the rib cage is
//      not its chord)
// Written in 0.01 cm steps (int16), with the anchors shared.
import { readFileSync } from "fs";
import { solve } from "../engine.mjs";
import { poseBody, bodyNormals, shapeInfluences, frameOf } from "../skin.mjs";
import { REAL_BONES, carrier } from "../surface.mjs";
import { unpackMesh, shortsOf } from "../person.mjs";
import { SEGS, unpackMoves, targets } from "../moves.mjs";

const [skinPath, shape = "fittedLean", share = "0.5"] = process.argv.slice(2);
const FOOT = 0.4, DEEP = 6, OUT = 2, NEAR = 2.5, FAR = 5, LINE = [3, 6], STEP = 0.01;
const ARM = new Set(["clavicle", "scapula", "humerus", "forearm"]), LEG = new Set(["femur", "patella", "tibia"]);
const DEPTH = { pelvis: 0, lumbar: 1, thorax: 2, neck: 3, clavicle: 3, scapula: 4, humerus: 5, forearm: 6, femur: 1, patella: 2, tibia: 2 };
const { PERSON_BODY } = await import(`../person-body${shape === "builtChest50" ? "" : "-" + shape}.mjs`);
const { RELIEF } = await import(`../relief-${shape}.mjs`);
const M = unpackMesh(PERSON_BODY.body), inf = shapeInfluences(shape), SHORTS = shortsOf(M, shape);
// the relief at `share`, as person.mjs reliefMesh applies it
{
  const d = new Int8Array(Buffer.from(RELIEF.data, "base64")), Nn = bodyNormals(M.REST, new Float32Array(M.REST.length), M.iv);
  for (let v = 0; v < M.N; v++) { const l = Math.hypot(Nn[3 * v], Nn[3 * v + 1], Nn[3 * v + 2]) || 1, m = d[v] * RELIEF.step * +share / l; for (let k = 0; k < 3; k++) M.REST[3 * v + k] += Nn[3 * v + k] * m; }
}
const pose = { pelvis: { x: 0, y: 0 }, frame: frameOf(shape) }, F = solve(pose), F0 = solve({ pelvis: { x: 0, y: 0 } });
// the elbow's crease is left to the bones' blend (moves.mjs JOINT_DQ, keepJoints): the skin within ELBOW[0] cm of the
// joint takes none of its muscles' moves, fading in by ELBOW[1] (measured: the moves there lost the elbow volume at full bend)
const ELBOW = [4, 9], nearElbow = (v) => Math.min(...["R", "L"].map((s) => { const c = F.P["forearm" + s], d = Math.hypot(P[3 * v] - c[0], P[3 * v + 1] - c[1], P[3 * v + 2] - c[2]); return Math.max(0, Math.min(1, (d - ELBOW[0]) / (ELBOW[1] - ELBOW[0]))); }));
const P = poseBody(F, pose, undefined, inf, { mesh: M, blend: "linear" }), N = bodyNormals(P, new Float32Array(P.length), M.iv);
for (let v = 0; v < M.N; v++) { const l = Math.hypot(N[3 * v], N[3 * v + 1], N[3 * v + 2]) || 1; for (let k = 0; k < 3; k++) N[3 * v + k] /= l; }

const grid = (h) => ({ h, c: new Map(), k(p) { return Math.floor(p[0] / h) + "," + Math.floor(p[1] / h) + "," + Math.floor(p[2] / h); }, add(p, x) { const k = this.k(p); (this.c.get(k) || this.c.set(k, []).get(k)).push(x); } });
// ---- the bones, in the neutral pose of our default skeleton (as the muscles are)
const boneGrid = grid(2);
for (const b of REAL_BONES) for (const side of ["R", "L"]) { const s = side === "L" ? -1 : 1; for (let i = 0; i < b.pos.length; i += 3) boneGrid.add([b.pos[i], b.pos[i + 1], s * b.pos[i + 2]], [[b.pos[i], b.pos[i + 1], s * b.pos[i + 2]], b.seg, side]); }
function nearestBone(p, reach = 8) {
  const g = p.map((x) => Math.floor(x / 2)); let best = null, bd = 1e9;
  for (let r = 0; r < reach; r++) {
    for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) for (let c = -r; c <= r; c++) {
      if (Math.max(Math.abs(a), Math.abs(b), Math.abs(c)) !== r) continue;
      for (const [q, seg, side] of boneGrid.c.get((g[0] + a) + "," + (g[1] + b) + "," + (g[2] + c)) || []) { const d = Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]); if (d < bd) { bd = d; best = { seg, side, d }; } }
    }
    if (best && bd < (r - 1) * 2) break;
  }
  return best;
}
// a neutral point carried by a segment to the rest pose of this shape (its frame), as tools/relief.mjs carries muscles
const cars = new Map(), carOf = (Fx, seg, side) => { const k = (Fx === F ? "r" : "0") + seg + side; let c = cars.get(k); if (!c) cars.set(k, c = carrier(Fx, seg, side)); return c; };
const ap = (c, p) => [0, 1, 2].map((r) => c.L[0][r] * p[0] + c.L[1][r] * p[1] + c.L[2][r] * p[2] + c.t[r]);
function carried(p, seg, side) { const pn = side === "L" ? [p[0], p[1], -p[2]] : p, a = ap(carOf(F, seg, side), pn), b = ap(carOf(F0, seg, side), pn); return [p[0] + a[0] - b[0], p[1] + a[1] - b[1], p[2] + a[2] - b[2]]; }

// ---- 1. the muscles, both sides: carried to the rest pose by their nearest bone; their attachments
const skin = JSON.parse(readFileSync(skinPath, "utf8")), muscles = [], tris = [];
const anchors = [], anchorKey = new Map();
const anchorOf = (p, seg, side) => { const pn = side === "L" ? [p[0], p[1], -p[2]] : p, k = [seg, side, ...pn.map((x) => Math.round(x / STEP))].join(","); let i = anchorKey.get(k); if (i === undefined) { anchorKey.set(k, i = anchors.length); anchors.push({ seg, side, pn }); } return i; };
const report = [];
for (const m of skin) for (const side of ["R", "L"]) {
  const s = side === "L" ? -1 : 1, P0 = m.P.map((p) => [p[0], p[1], s * p[2]]), near = P0.map((p) => nearestBone(p));
  const Q = P0.map((p, i) => (near[i] ? carried(p, near[i].seg, near[i].side) : p));
  // the limb it belongs to, by the bones most of it lies nearest: an arm's muscle never attaches to the thigh beside it
  const count = {}; for (const n of near) if (n) count[n.seg] = (count[n.seg] || 0) + 1;
  const limb = (g) => (ARM.has(g) ? "arm" : LEG.has(g) ? "leg" : "trunk"), votes = { arm: 0, leg: 0, trunk: 0 };
  for (const [g, c] of Object.entries(count)) votes[limb(g)] += c;
  const own = votes.arm >= votes.leg ? "arm" : "leg";
  const foot = {}; P0.forEach((p, i) => { const n = near[i]; if (n && n.d <= FOOT && limb(n.seg) !== (own === "arm" ? "leg" : "arm")) (foot[n.seg] ||= []).push(i); });
  const segs = Object.keys(foot).filter((g) => DEPTH[g] !== undefined);
  let prox = [], dist = [], rigid = segs.length < 2;
  if (!rigid) {
    const deepest = Math.max(...segs.map((g) => DEPTH[g])), dSegs = segs.filter((g) => DEPTH[g] === deepest), pSegs = segs.filter((g) => DEPTH[g] < deepest);
    if (!pSegs.length) rigid = true;
    else { for (const g of pSegs) for (const i of foot[g]) prox.push([i, g]); for (const g of dSegs) for (const i of foot[g]) dist.push([i, g]); }
  }
  const mi = muscles.push({ name: m.name, side, P0, Q, prox, dist, rigid }) - 1;
  if (side === "R") report.push(`${m.name}: ${rigid ? "rides one bone (" + (segs.join(", ") || "none") + ")" : `${[...new Set(prox.map((x) => x[1]))].join("+")} -> ${[...new Set(dist.map((x) => x[1]))].join("+")}`} (${prox.length}/${dist.length} attachment vertices)`);
  for (const t of m.T) tris.push({ mi, t, p: [Q[t[0]], Q[t[1]], Q[t[2]]] });
}
const triGrid = grid(2);
tris.forEach((T, i) => {
  const lo = [0, 1, 2].map((k) => Math.floor(Math.min(T.p[0][k], T.p[1][k], T.p[2][k]) / 2)), hi = [0, 1, 2].map((k) => Math.floor(Math.max(T.p[0][k], T.p[1][k], T.p[2][k]) / 2));
  for (let a = lo[0]; a <= hi[0]; a++) for (let b = lo[1]; b <= hi[1]; b++) for (let c = lo[2]; c <= hi[2]; c++) { const k = a + "," + b + "," + c; (triGrid.c.get(k) || triGrid.c.set(k, []).get(k)).push(i); }
});
// ---- 2. straight in to the first muscle (Moller and Trumbore 1997), returning the distance and the barycentric weights
function hit(o, d, t) {
  const e1 = [t[1][0] - t[0][0], t[1][1] - t[0][1], t[1][2] - t[0][2]], e2 = [t[2][0] - t[0][0], t[2][1] - t[0][1], t[2][2] - t[0][2]];
  const p = [d[1] * e2[2] - d[2] * e2[1], d[2] * e2[0] - d[0] * e2[2], d[0] * e2[1] - d[1] * e2[0]], det = e1[0] * p[0] + e1[1] * p[1] + e1[2] * p[2];
  if (Math.abs(det) < 1e-9) return null;
  const s = [o[0] - t[0][0], o[1] - t[0][1], o[2] - t[0][2]], u = (s[0] * p[0] + s[1] * p[1] + s[2] * p[2]) / det; if (u < 0 || u > 1) return null;
  const q = [s[1] * e1[2] - s[2] * e1[1], s[2] * e1[0] - s[0] * e1[2], s[0] * e1[1] - s[1] * e1[0]], w = (d[0] * q[0] + d[1] * q[1] + d[2] * q[2]) / det; if (w < 0 || u + w > 1) return null;
  const r = (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]) / det; return r >= 0 ? { r, u, w } : null;
}
const OWN = new Set(["neck", "thorax", "lumbar", "pelvis", "clavicle", "scapula", "humerus", "forearm", "forearm2", "femur", "tibia"]);
const out = [];
for (let v = 0; v < M.N; v++) {
  if (!OWN.has(PERSON_BODY.influences[M.INF[4 * v]].replace(/[LR]$/, ""))) continue;
  const n = [N[3 * v], N[3 * v + 1], N[3 * v + 2]], d = n.map((x) => -x), o = [P[3 * v] + n[0] * OUT, P[3 * v + 1] + n[1] * OUT, P[3 * v + 2] + n[2] * OUT];
  const seen = new Set(); let best = null;
  for (let s = 0; s <= DEEP + OUT && !best; s += 1) {
    const q = [o[0] + d[0] * s, o[1] + d[1] * s, o[2] + d[2] * s], g = q.map((x) => Math.floor(x / 2));
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (let c = -1; c <= 1; c++) for (const i of triGrid.c.get((g[0] + a) + "," + (g[1] + b) + "," + (g[2] + c)) || []) {
      if (seen.has(i)) continue; seen.add(i); const h = hit(o, d, tris[i].p); if (h && (!best || h.r < best.r)) best = { ...h, i };
    }
  }
  if (!best || best.r > DEEP + OUT) continue;
  const T = tris[best.i], mu = muscles[T.mi]; if (mu.rigid) continue;
  const depth = best.r - OUT, wt = 1 - Math.max(0, Math.min(1, (depth - NEAR) / (FAR - NEAR))); if (wt <= 0) continue;
  // ---- 3. the point on the muscle, its nearest attachment at each end (in the neutral pose), t and the offsets
  const bar = [1 - best.u - best.w, best.u, best.w], at0 = [0, 1, 2].map((k) => bar[0] * mu.P0[T.t[0]][k] + bar[1] * mu.P0[T.t[1]][k] + bar[2] * mu.P0[T.t[2]][k]);
  const q = [0, 1, 2].map((k) => bar[0] * T.p[0][k] + bar[1] * T.p[1][k] + bar[2] * T.p[2][k]);
  const nearest = (list) => { let b = null, bd = 1e9; for (const [i, g] of list) { const p = mu.P0[i], dd = Math.hypot(p[0] - at0[0], p[1] - at0[1], p[2] - at0[2]); if (dd < bd) { bd = dd; b = [i, g]; } } return b; };
  const [ia, ga] = nearest(mu.prox), [ib, gb] = nearest(mu.dist);
  const A = anchorOf(mu.P0[ia], ga, mu.side), B = anchorOf(mu.P0[ib], gb, mu.side);
  const ar = carried(mu.P0[ia], ga, mu.side), br = carried(mu.P0[ib], gb, mu.side), u = [br[0] - ar[0], br[1] - ar[1], br[2] - ar[2]], L2 = u[0] ** 2 + u[1] ** 2 + u[2] ** 2;
  const t = Math.max(0, Math.min(1, ((q[0] - ar[0]) * u[0] + (q[1] - ar[1]) * u[1] + (q[2] - ar[2]) * u[2]) / L2));
  const base = [ar[0] + u[0] * t, ar[1] + u[1] * t, ar[2] + u[2] * t];
  // the line between the attachments stands for the muscle only where the muscle lies along it: a sheet wrapped round
  // the rib cage (the lat's lower part, the obliques) is far from its chord, and its skin is left to the bones
  const m = [q[0] - base[0], q[1] - base[1], q[2] - base[2]], ml = Math.hypot(...m), wl = 1 - Math.max(0, Math.min(1, (ml - LINE[0]) / (LINE[1] - LINE[0])));
  // the shorts are cloth: they do not slide or swell with the muscles under them, so the skin they cover is left to the bones
  const wc = Math.max(0, 1 - SHORTS[v]) * nearElbow(v);
  if (wt * wl * wc <= 0) continue;
  out.push({ v, A, B, t, wt: wt * wl * wc, m });
}
// ---- written out
const b64 = (a) => Buffer.from(a.buffer, a.byteOffset, a.byteLength).toString("base64"), q16 = (x) => Math.max(-32767, Math.min(32767, Math.round(x / STEP)));
const D = {
  shape, relief: +share, step: STEP,
  anchorSeg: b64(Uint8Array.from(anchors.map((a) => SEGS.indexOf(a.seg) * 2 + (a.side === "L" ? 1 : 0)))),
  anchorPos: b64(Int16Array.from(anchors.flatMap((a) => a.pn.map(q16)))),
  v: b64(Uint32Array.from(out.map((o) => o.v))), ab: b64(Uint16Array.from(out.flatMap((o) => [o.A, o.B]))),
  tw: b64(Uint8Array.from(out.flatMap((o) => [Math.round(o.t * 255), Math.round(o.wt * 255)]))),
  off: b64(Int16Array.from(out.flatMap((o) => o.m.map(q16)))),
};
// ---- the knee's and the elbow's volume (moves.mjs keepJoints): for each angle, every KEEP.step degrees, the push that
// brings the volume near the joint (the audit's measure: inside the skin within r of the joint, on a GRID cm grid) back
// to what it is straight, with the skin following its muscles; found by halving, KEEP.most at most
const GRID = 2.5, ENDS = { knee: 150, elbow: 150 };
{
  const { SWEEPS, volumeNear } = await import("../audit.mjs"), { ringOf } = await import("../person.mjs");
  const { applyMoves, keepJoint, KEEP, JOINT_DQ, STAND_ARM } = await import("../moves.mjs");
  const Ma = unpackMesh(PERSON_BODY.body), inf = shapeInfluences(shape), Dm = unpackMoves(D), ring = ringOf(Ma), fr = frameOf(shape);
  const rp = { pelvis: { x: 0, y: 0 }, frame: fr }, Prest = poseBody(solve(rp), rp, null, inf, { mesh: Ma, blend: "linear" });
  D.keep = {};
  for (const [j, id] of [["knee", "knee"], ["elbow", "elbow"]]) {
    const S = SWEEPS.find((s) => s.id === id), T = [];
    let V0 = 0;
    for (let ang = 0; ang <= ENDS[j]; ang += KEEP.step) {
      const pose = { pelvis: { x: 0, y: 0 }, frame: fr, R: STAND_ARM, L: STAND_ARM, ...S.pose(ang) }, Fp = solve(pose);
      const P0 = poseBody(Fp, pose, null, inf, { mesh: Ma, dq: JOINT_DQ }); applyMoves(Dm, Fp, P0, Ma, 1, ring, Prest);
      const N = bodyNormals(P0, new Float32Array(P0.length), Ma.iv), c = Fp.P[S.at];
      const vol = (amt) => { const P = Float32Array.from(P0); keepJoint(Fp, P, Ma, shape, j, "R", amt, N); return volumeNear(P, Ma.iv, c, S.r, GRID); };
      if (!ang) { V0 = vol(0); T.push(0); continue; }
      let lo = 0, hi = KEEP.most;
      if (vol(0) >= V0) { T.push(0); continue; }
      if (vol(hi) < V0) { T.push(hi); continue; }
      for (let it = 0; it < 7; it++) { const mid = (lo + hi) / 2; if (vol(mid) < V0) lo = mid; else hi = mid; }
      T.push(+((lo + hi) / 2).toFixed(2));
    }
    D.keep[j] = T; report.push(`${j}: the push every ${KEEP.step} degrees, cm: ${T.join(" ")}`);
  }
}
// the binding's own test: at the rest pose every bound vertex's target is where the skin is
const { out: T0 } = targets(unpackMoves(D), F, P); let worst = 0;
for (let i = 0; i < out.length; i++) { const v = out[i].v; worst = Math.max(worst, Math.hypot(T0[3 * i] - P[3 * v], T0[3 * i + 1] - P[3 * v + 1], T0[3 * i + 2] - P[3 * v + 2])); }
console.error(report.join("\n"));
console.error(`${out.length} of ${M.N} vertices bound, ${anchors.length} anchors; at rest the targets are at most ${worst.toFixed(3)} cm from the skin`);
console.log(`// GENERATED by tools/moves.mjs from BodyParts3D's muscles under the skin (tools/from-bodyparts3d.py --skin) and ${shape}'s whole mesh. Do not edit: re-run the tools.
// BodyParts3D, Copyright(C) 2010-2011 The Database Center for Life Science licensed under CC Attribution-Share Alike 2.1 Japan.
// The skin bound to the muscles under it (moves.mjs unpackMoves): ${out.length} vertices, ${anchors.length} attachment points.
export const MOVES_DATA = ${JSON.stringify(D)};`);
