// Stage 8: the skin shaped by the muscles under it, from data (design/anatomy/relief-<shape>.mjs).
//
//   python3 -I design/anatomy/tools/from-bodyparts3d.py design/anatomy/sources/bodyparts3d design/anatomy/bones.mjs --skin <skin.json>
//   node design/anatomy/tools/relief.mjs <skin.json> builtWide > design/anatomy/relief-builtWide.mjs
//
// The first writes the muscles that lie under the skin (BodyParts3D, carried into our skeleton by the same fits as
// bp3d.mjs). This one, for the whole mesh of one shape (person-body-<shape>.mjs) standing in the neutral pose:
//   1. carries each muscle vertex with the bone nearest it (BodyParts3D's bones, bp3d.mjs) from our default skeleton to
//      this shape's (its collarbones longer: skin.mjs frameOf), the arm's muscles out with the arm
//   2. from every skin vertex, looks straight in (against its normal) for the first muscle surface, up to DEEP cm in, or
//      the muscle poking through it (a hit up to 2 cm outside counts, as a depth below zero): the depth d
//   3. keeps only the muscles' shape, not how deep they lie: relief = (d smoothed over WIDE cm) - (d smoothed over FINE
//      cm), each a Gaussian over the nearby skin facing the same way (so the arm and the trunk beside it do not mix).
//      Where a muscle comes nearer the skin than the muscle round it (a belly, the deltoid's cap), the relief is
//      positive; along a groove between two muscles, negative. Its mean over a region is near zero, so the body's
//      measures barely change
//   4. fades it out where the skin has no muscle under it (the head, hands, feet, the joints' backs), limits it to
//      +/- MOST cm, and writes it per vertex in 0.02 cm steps (int8), for the skin to be pushed out along its normal by
//      a chosen share of it (person.mjs reliefMesh)
import { readFileSync } from "fs";
import { solve } from "../engine.mjs";
import { poseBody, bodyNormals, shapeInfluences, frameOf } from "../skin.mjs";
import { REAL_BONES, carrier } from "../surface.mjs";
import { unpackMesh } from "../person.mjs";

const [skinPath, shape = "builtWide"] = process.argv.slice(2);
const DEEP = 6, OUT = 2, FINE = 1.0, WIDE = 3.5, MOST = 1.6, STEP = 0.02;
const { PERSON_BODY } = await import(`../person-body${shape === "builtChest50" ? "" : "-" + shape}.mjs`);
const M = unpackMesh(PERSON_BODY.body), inf = shapeInfluences(shape);
const pose = { pelvis: { x: 0, y: 0 }, frame: frameOf(shape) }, F = solve(pose), F0 = solve({ pelvis: { x: 0, y: 0 } });
const P = poseBody(F, pose, undefined, inf, { mesh: M, blend: "linear" }), N = bodyNormals(P, new Float32Array(P.length), M.iv);
for (let v = 0; v < M.N; v++) { const l = Math.hypot(N[3 * v], N[3 * v + 1], N[3 * v + 2]) || 1; for (let k = 0; k < 3; k++) N[3 * v + k] /= l; }

// ---- 1. the muscles, both sides, carried to this shape's skeleton by their nearest bones
const grid = (h) => ({ h, c: new Map(), k(p) { return Math.floor(p[0] / h) + "," + Math.floor(p[1] / h) + "," + Math.floor(p[2] / h); } });
const boneGrid = grid(2), boneSegs = [];
for (const b of REAL_BONES) for (const side of ["R", "L"]) {
  const s = side === "L" ? -1 : 1;
  for (let i = 0; i < b.pos.length; i += 9) { const p = [b.pos[i], b.pos[i + 1], s * b.pos[i + 2]], k = boneGrid.k(p); (boneGrid.c.get(k) || boneGrid.c.set(k, []).get(k)).push([p, b.seg, side]); }
}
const nearestSeg = (p) => {
  const g = p.map((x) => Math.floor(x / 2)); let best = null, bd = 1e9;
  for (let r = 0; r < 8 && !best; r++) for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) for (let c = -r; c <= r; c++) {
    if (Math.max(Math.abs(a), Math.abs(b), Math.abs(c)) !== r) continue;
    for (const [q, seg, side] of boneGrid.c.get((g[0] + a) + "," + (g[1] + b) + "," + (g[2] + c)) || []) { const d = Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]); if (d < bd) { bd = d; best = [seg, side]; } }
  }
  return best;
};
const shift = new Map();
const moved = (p) => {
  const ns = nearestSeg(p); if (!ns) return p;
  const key = ns.join(""); let m = shift.get(key);
  if (!m) { const c = carrier(F, ns[0], ns[1]), c0 = carrier(F0, ns[0], ns[1]); m = { c, c0 }; shift.set(key, m); }
  // where the bone takes this point with the frame, less where it takes it without: the arm's muscles go out with the arm
  const ap = (c) => [0, 1, 2].map((r) => c.L[0][r] * pn[0] + c.L[1][r] * pn[1] + c.L[2][r] * pn[2] + c.t[r]);
  const pn = ns[1] === "L" ? [p[0], p[1], -p[2]] : p;
  const a = ap(m.c), b = ap(m.c0); return [p[0] + a[0] - b[0], p[1] + a[1] - b[1], p[2] + a[2] - b[2]];
};
const skin = JSON.parse(readFileSync(skinPath, "utf8")), tris = [];
for (const m of skin) for (const side of [1, -1]) {
  const Q = m.P.map((p) => moved([p[0], p[1], side * p[2]]));
  for (const t of m.T) tris.push([Q[t[0]], Q[t[1]], Q[t[2]]]);
}
const triGrid = grid(2);
tris.forEach((t, i) => {
  const lo = [0, 1, 2].map((k) => Math.floor(Math.min(t[0][k], t[1][k], t[2][k]) / 2)), hi = [0, 1, 2].map((k) => Math.floor(Math.max(t[0][k], t[1][k], t[2][k]) / 2));
  for (let a = lo[0]; a <= hi[0]; a++) for (let b = lo[1]; b <= hi[1]; b++) for (let c = lo[2]; c <= hi[2]; c++) { const k = a + "," + b + "," + c; (triGrid.c.get(k) || triGrid.c.set(k, []).get(k)).push(i); }
});

// the skin's own triangles, so a look inward that leaves this part of the body (the hand's, into the thigh beside it)
// stops where it leaves
const skinGrid = grid(2), skinTris = [];
for (let t = 0; t < M.iv.length; t += 3) {
  const T = [0, 1, 2].map((k) => [P[3 * M.iv[t + k]], P[3 * M.iv[t + k] + 1], P[3 * M.iv[t + k] + 2]]), i = skinTris.push(T) - 1;
  const lo = [0, 1, 2].map((k) => Math.floor(Math.min(T[0][k], T[1][k], T[2][k]) / 2)), hi = [0, 1, 2].map((k) => Math.floor(Math.max(T[0][k], T[1][k], T[2][k]) / 2));
  for (let a = lo[0]; a <= hi[0]; a++) for (let b = lo[1]; b <= hi[1]; b++) for (let c = lo[2]; c <= hi[2]; c++) { const k = a + "," + b + "," + c; (skinGrid.c.get(k) || skinGrid.c.set(k, []).get(k)).push(i); }
}
// ---- 2. the depth to the first muscle, straight in (Moller and Trumbore 1997)
function hit(o, d, t) {
  const e1 = [t[1][0] - t[0][0], t[1][1] - t[0][1], t[1][2] - t[0][2]], e2 = [t[2][0] - t[0][0], t[2][1] - t[0][1], t[2][2] - t[0][2]];
  const p = [d[1] * e2[2] - d[2] * e2[1], d[2] * e2[0] - d[0] * e2[2], d[0] * e2[1] - d[1] * e2[0]], det = e1[0] * p[0] + e1[1] * p[1] + e1[2] * p[2];
  if (Math.abs(det) < 1e-9) return Infinity;
  const s = [o[0] - t[0][0], o[1] - t[0][1], o[2] - t[0][2]], u = (s[0] * p[0] + s[1] * p[1] + s[2] * p[2]) / det; if (u < 0 || u > 1) return Infinity;
  const q = [s[1] * e1[2] - s[2] * e1[1], s[2] * e1[0] - s[0] * e1[2], s[0] * e1[1] - s[1] * e1[0]], w = (d[0] * q[0] + d[1] * q[1] + d[2] * q[2]) / det; if (w < 0 || u + w > 1) return Infinity;
  const r = (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]) / det; return r >= 0 ? r : Infinity;
}
// only the trunk and limbs: the head, hands and feet have no muscle shape to show here (the forearm's tendons run on
// into the hand, outside its skin)
const OWN = new Set(["neck", "thorax", "lumbar", "pelvis", "clavicle", "scapula", "humerus", "forearm", "forearm2", "femur", "tibia"]);
const depth = new Float32Array(M.N).fill(NaN);
for (let v = 0; v < M.N; v++) {
  if (!OWN.has(PERSON_BODY.influences[M.INF[4 * v]].replace(/[LR]$/, ""))) continue;
  const n = [N[3 * v], N[3 * v + 1], N[3 * v + 2]], d = n.map((x) => -x), o = [P[3 * v] + n[0] * OUT, P[3 * v + 1] + n[1] * OUT, P[3 * v + 2] + n[2] * OUT];
  const seen = new Set(), seenSkin = new Set(); let best = Infinity, exit = Infinity;
  for (let s = 0; s <= DEEP + OUT && best === Infinity; s += 1) {
    const q = [o[0] + d[0] * s, o[1] + d[1] * s, o[2] + d[2] * s], g = q.map((x) => Math.floor(x / 2));
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (let c = -1; c <= 1; c++) {
      const k = (g[0] + a) + "," + (g[1] + b) + "," + (g[2] + c);
      for (const i of triGrid.c.get(k) || []) { if (seen.has(i)) continue; seen.add(i); const r = hit(o, d, tris[i]); if (r < best) best = r; }
      for (const i of skinGrid.c.get(k) || []) { if (seenSkin.has(i)) continue; seenSkin.add(i); const r = hit(o, d, skinTris[i]); if (r > OUT + 0.3 && r < exit) exit = r; }
    }
  }
  if (best <= DEEP + OUT && best < exit) depth[v] = Math.max(best - OUT, -1);
}

if (process.env.DIAG) {
  const parts = {}; const names = PERSON_BODY.influences;
  for (let v = 0; v < M.N; v++) { const n = names[M.INF[4 * v]].replace(/[LR]$/, "").replace(/^f\d\d$/, "finger"); const o = (parts[n] ||= { n: 0, hit: 0, d: [] }); o.n++; if (!Number.isNaN(depth[v])) { o.hit++; o.d.push(depth[v]); } }
  for (const [n, o] of Object.entries(parts)) { o.d.sort((a, b) => a - b); const q = (f) => o.d.length ? o.d[Math.floor(f * (o.d.length - 1))].toFixed(1) : "-"; console.error(n.padEnd(10), o.n, "hit", o.hit, "depth 10/50/90", q(0.1), q(0.5), q(0.9)); }
}
// ---- 3. the band: wide smoothing less fine smoothing, over skin facing the same way
const vg = grid(2);
for (let v = 0; v < M.N; v++) { const k = vg.k([P[3 * v], P[3 * v + 1], P[3 * v + 2]]); (vg.c.get(k) || vg.c.set(k, []).get(k)).push(v); }
function smooth(sigma) {
  const out = new Float32Array(M.N), have = new Float32Array(M.N), R = Math.ceil(3 * sigma / 2);
  for (let v = 0; v < M.N; v++) {
    const p = [P[3 * v], P[3 * v + 1], P[3 * v + 2]], g = p.map((x) => Math.floor(x / 2)); let s = 0, w = 0, wall = 0;
    for (let a = -R; a <= R; a++) for (let b = -R; b <= R; b++) for (let c = -R; c <= R; c++) for (const u of vg.c.get((g[0] + a) + "," + (g[1] + b) + "," + (g[2] + c)) || []) {
      const facing = N[3 * v] * N[3 * u] + N[3 * v + 1] * N[3 * u + 1] + N[3 * v + 2] * N[3 * u + 2]; if (facing <= 0.2) continue;
      const d2 = (P[3 * u] - p[0]) ** 2 + (P[3 * u + 1] - p[1]) ** 2 + (P[3 * u + 2] - p[2]) ** 2; if (d2 > 9 * sigma * sigma) continue;
      const k = Math.exp(-d2 / (2 * sigma * sigma)) * facing; wall += k;
      if (!Number.isNaN(depth[u])) { s += k * depth[u]; w += k; }
    }
    out[v] = w ? s / w : NaN; have[v] = wall ? w / wall : 0;
  }
  return { out, have };
}
const fine = smooth(FINE), wide = smooth(WIDE), relief = new Float32Array(M.N);
const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
for (let v = 0; v < M.N; v++) {
  if (Number.isNaN(fine.out[v]) || Number.isNaN(wide.out[v])) continue;
  relief[v] = Math.max(-MOST, Math.min(MOST, (wide.out[v] - fine.out[v]) * ss(0.55, 0.95, wide.have[v])));
}
// the trunk only cuts in: its share of the push outward goes as the skin's weight on the trunk's bones grows, so the
// chest cannot get deeper or wider (measured: it got 1-2 mm deeper when the pectorals pushed out), and the change is as
// smooth as the skinning weights
const TRUNK = new Set(["thorax", "lumbar", "pelvis"]);
for (let v = 0; v < M.N; v++) {
  if (relief[v] <= 0) continue;
  let w = 0; for (let j = 0; j < 4; j++) if (TRUNK.has(PERSON_BODY.influences[M.INF[4 * v + j]])) w += M.WT[4 * v + j] / 255;
  relief[v] *= 1 - ss(0.2, 0.8, w);
}

// ---- 4. written per vertex
const q = Int8Array.from(relief, (r) => Math.round(r / STEP));
let hits = 0; for (const d of depth) if (!Number.isNaN(d)) hits++;
const sorted = [...relief].filter((r) => r !== 0).sort((a, b) => a - b), pct = (f) => sorted[Math.floor(f * (sorted.length - 1))].toFixed(2);
console.error(`${shape}: ${tris.length} muscle triangles; ${hits} of ${M.N} skin vertices over a muscle; relief 5%/50%/95%: ${pct(0.05)} / ${pct(0.5)} / ${pct(0.95)} cm`);
console.log(`// GENERATED by tools/relief.mjs from BodyParts3D's muscles (tools/from-bodyparts3d.py --skin) under ${shape}'s whole mesh. Do not edit: re-run the tools.
// BodyParts3D, Copyright(C) 2010-2011 The Database Center for Life Science licensed under CC Attribution-Share Alike 2.1 Japan
// (https://creativecommons.org/licenses/by-sa/2.1/jp/); this field is derived from it and shared under the same licence.
// RELIEF.data: one int8 per vertex of person-body${shape === "builtChest50" ? "" : "-" + shape}.mjs, in ${STEP} cm steps: how far the skin would move out along its
// normal to follow the muscles' shape under it (muscle depth smoothed over ${WIDE} cm less over ${FINE} cm), base64.
export const RELIEF = ${JSON.stringify({ shape, step: STEP, fine: FINE, wide: WIDE, most: MOST, data: Buffer.from(q.buffer).toString("base64") })};`);
