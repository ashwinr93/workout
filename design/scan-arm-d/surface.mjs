// Real muscle surfaces (BodyParts3D, via bp3d.mjs), posed through a rep by the muscles' own model paths. No DOM, so
// check.mjs and the page share it.
//
// Each surface is bound once, in the neutral pose (where world and neutral coordinates are the same), to its muscle's
// drawn strands from mesh.muscleFrame: a spindle's one path, a sheet's several strands between its fibres.
//   Every vertex is stored as where along the strands it lies (s, 0 at the origin end, 1 at the insertion), which two
//   neighbouring strands it lies between (a sheet; a spindle has one), and its offset from each of them in a frame that
//   travels along that strand. Posed, each strand is the model's for that frame, its travelling frame tied to the bone
//   at each end; the offset along a strand stretches with it (lambda = L / L0) and the offset across it by 1 / sqrt
//   (lambda), so a slice keeps its share of the volume as the muscle shortens and thickens. A sheet's vertex blends its
//   two strands' say by where it lies between them.
// Two things keep a muscle on its bones:
//   - near each end (the first and last 10% of the path) a vertex blends into riding the bone that end is on (the
//     kneecap for the quadriceps);
//   - a vertex within 1.5 cm of a bone its path ends on (BodyParts3D's bone, in the neutral pose) rides that bone,
//     fully within 3 mm: a muscle attached along a whole bone (the vasti on the femur) keeps its whole attachment.
// Riding a bone doesn't shorten, so the rest has to make up the volume: every frame, the offsets across the strands are
// scaled by one factor for the whole surface so that it encloses its standing volume (POSE_OPTS.volume).
// Muscle lengths are the model's (engine.muscleLength); nothing here changes them.
import { MUSCLES as BPM, BONES as BPB, DATA, Q, FITS } from "./bp3d.mjs";
import { MUSCLES } from "./muscles.mjs";
import { muscleFrame, sheetTendon, onSeg } from "./mesh.mjs";
import { solve, at, sub, add, mul, len, unit, cross, dot } from "./engine.mjs";
import { strandOf, obstacleFrame } from "./engine.mjs";
import { OBSTACLE } from "./skeleton.mjs";

export { FITS };
export const CREDIT = "BodyParts3D, Copyright(C) 2010-2011 The Database Center for Life Science licensed under CC Attribution-Share Alike 2.1 Japan";

// ---------------------------------------------------------------- unpacking
// DATA: uint16 words, low bytes first then high bytes; per piece, its vertices as zigzag-coded changes from the previous
// vertex (0.01 cm steps from the corner), then its triangle corners as zigzag-coded distances below the highest vertex
// used so far, plus one (the generator's header says the same)
const words = (() => {
  const s = typeof atob === "function" ? atob(DATA) : Buffer.from(DATA, "base64").toString("binary"), n = s.length >> 1;
  const w = new Uint16Array(n); for (let i = 0; i < n; i++) w[i] = s.charCodeAt(i) | (s.charCodeAt(n + i) << 8);
  return w;
})();
const unzz = (z) => (z >>> 1) ^ -(z & 1);
let off = 0;
function unpack(corner, nv, nt) {
  const pos = new Float32Array(nv * 3), idx = new Uint16Array(nt * 3), prev = [0, 0, 0];
  for (let i = 0; i < nv * 3; i++) { const k = i % 3; prev[k] += unzz(words[off++]); pos[i] = corner[k] + prev[k] * Q; }
  let hw = 0;
  for (let i = 0; i < nt * 3; i++) { const v = hw - unzz(words[off++]); idx[i] = v; if (v + 1 > hw) hw = v + 1; }
  return { pos, idx };
}
// SURFACES: { id, name, key, pos, idx, foot: { segment: Uint32Array of vertex indices } } (neutral, right side)
// (a muscle whose path ends on the ulna frame, the triceps, has its forearm footprint on the ulna: its olecranon)
const onUlna = (key) => MUSCLES[key].fibres.some((f) => f.some((p) => p[0] === "ulna"));
export const SURFACES = BPM.map(([id, name, key, corner, nv, nt, foot]) => ({ id, name, key, ...unpack(corner, nv, nt), foot: Object.fromEntries(Object.entries(foot).map(([s, v]) => [s === "forearm" && onUlna(key) ? "ulna" : s, Uint32Array.from(v)])) }));
// REAL_BONES: { id, name, seg, pos, idx } (neutral, right side; seg "patella" rides the kneecap)
export const REAL_BONES = BPB.map(([id, name, seg, corner, nv, nt]) => ({ id, name, seg, ...unpack(corner, nv, nt) }));
export const surfacesOf = (key) => SURFACES.filter((s) => s.key === key);

// ---------------------------------------------------------------- how a segment carries a neutral point in frame F
const F0 = solve({ pelvis: { x: 0, y: 0 } });
const P0 = F0.P.patellaR;                      // the kneecap in the neutral pose (right side)
// A segment's linear part and shift in frame F, side's mirror included: world = L * p + t for neutral right-side p
export function carrier(F, seg, side) {
  if (seg === "patella") {
    const c = carrier(F, "tibia", side), L = c.L, o = F.P["patella" + side];
    return { L, t: sub(o, mvL(L, P0)) };
  }
  const o = at(F, [seg, 0, 0, 0], side), x = at(F, [seg, 1, 0, 0], side), y = at(F, [seg, 0, 1, 0], side), z = at(F, [seg, 0, 0, 1], side);
  return { L: [sub(x, o), sub(y, o), sub(z, o)], t: o };   // L as three columns
}
const mvL = (L, p) => [L[0][0] * p[0] + L[1][0] * p[1] + L[2][0] * p[2], L[0][1] * p[0] + L[1][1] * p[1] + L[2][1] * p[2], L[0][2] * p[0] + L[1][2] * p[1] + L[2][2] * p[2]];
const carry = (c, p) => add(mvL(c.L, p), c.t);

// the segment each end of a strand rides on
const endSeg = (pt) => (pt[1] === "patella" ? "patella" : pt[0]);
function strandEnds(m, i, n) {
  const f = m.kind === "sheet" ? strandOf(m, i, n) : m.fibres[Math.floor(m.fibres.length / 2)];
  const a = m.drawFrom && m.kind !== "sheet" ? m.drawFrom : f[0];
  return [endSeg(a), endSeg(f[f.length - 1])];
}

// ---------------------------------------------------------------- geometry helpers
const cumLen = (pts) => { const c = [0]; for (let k = 1; k < pts.length; k++) c.push(c[k - 1] + len(sub(pts[k], pts[k - 1]))); return c; };
const smoothstep = (a, b, t) => { const u = Math.max(0, Math.min(1, (t - a) / (b - a))); return u * u * (3 - 2 * u); };
const perp = (v, t) => unit(sub(v, mul(t, dot(v, t))));
// a frame along a polyline: tangents, and normals carried along with as little turning as possible
function transport(pts, u0, backwards = false) {
  const n = pts.length, T = pts.map((_, k) => unit(sub(pts[Math.min(n - 1, k + 1)], pts[Math.max(0, k - 1)]))), U = new Array(n);
  const order = backwards ? [...Array(n).keys()].reverse() : [...Array(n).keys()];
  let u = perp(u0, T[order[0]]);
  for (const k of order) { u = perp(u, T[k]); U[k] = u; }
  return { T, U };
}
// closest point on segment ab to p: [parameter 0..1, squared distance]
function segClosest(p, a, b) {
  const ab = sub(b, a), l2 = dot(ab, ab) || 1e-12, t = Math.max(0, Math.min(1, dot(sub(p, a), ab) / l2)), q = add(a, mul(ab, t)), d = sub(p, q);
  return [t, dot(d, d)];
}
// closest point on triangle abc to p, as barycentric weights of b and c (Ericson 5.1.5)
function triClosest(p, a, b, c) {
  const ab = sub(b, a), ac = sub(c, a), ap = sub(p, a), d1 = dot(ab, ap), d2 = dot(ac, ap);
  if (d1 <= 0 && d2 <= 0) return [0, 0];
  const bp = sub(p, b), d3 = dot(ab, bp), d4 = dot(ac, bp);
  if (d3 >= 0 && d4 <= d3) return [1, 0];
  const vc = d1 * d4 - d3 * d2;
  if (vc <= 0 && d1 >= 0 && d3 <= 0) return [d1 / (d1 - d3), 0];
  const cp = sub(p, c), d5 = dot(ab, cp), d6 = dot(ac, cp);
  if (d6 >= 0 && d5 <= d6) return [0, 1];
  const vb = d5 * d2 - d1 * d6;
  if (vb <= 0 && d2 >= 0 && d6 <= 0) return [0, d2 / (d2 - d6)];
  const va = d3 * d6 - d5 * d4;
  if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { const w = (d4 - d3) / ((d4 - d3) + (d5 - d6)); return [1 - w, w]; }
  const den = 1 / (va + vb + vc); return [vb * den, vc * den];
}

// ---------------------------------------------------------------- distances to the measured bones, per segment
// a grid of each segment's BodyParts3D bone triangles (neutral, right side), for distances up to 2 cm
const BONEGRID = new Map(), CELL = 1;
function boneGrid(seg) {
  let g = BONEGRID.get(seg); if (g) return g;
  g = { tris: [], cells: new Map() };
  for (const b of REAL_BONES) {
    if (!onSeg(b.seg, b.name.replace(/^right /, ""), seg)) continue;
    const P = b.pos, I = b.idx;
    for (let t = 0; t < I.length; t += 3) {
      const A = [P[3 * I[t]], P[3 * I[t] + 1], P[3 * I[t] + 2]], B = [P[3 * I[t + 1]], P[3 * I[t + 1] + 1], P[3 * I[t + 1] + 2]], C = [P[3 * I[t + 2]], P[3 * I[t + 2] + 1], P[3 * I[t + 2] + 2]];
      const n = g.tris.push([A, B, C]) - 1;
      const lo = [0, 1, 2].map((k) => Math.floor(Math.min(A[k], B[k], C[k]) / CELL)), hi = [0, 1, 2].map((k) => Math.floor(Math.max(A[k], B[k], C[k]) / CELL));
      for (let x = lo[0]; x <= hi[0]; x++) for (let y = lo[1]; y <= hi[1]; y++) for (let z = lo[2]; z <= hi[2]; z++) { const k = x + "," + y + "," + z; let c = g.cells.get(k); if (!c) g.cells.set(k, c = []); c.push(n); }
    }
  }
  BONEGRID.set(seg, g); return g;
}
function boneDist(seg, p, reach = 2) {
  const g = boneGrid(seg), c = p.map((v) => Math.floor(v / CELL)); let best = Infinity;
  for (let x = -reach; x <= reach; x++) for (let y = -reach; y <= reach; y++) for (let z = -reach; z <= reach; z++) {
    const cell = g.cells.get((c[0] + x) + "," + (c[1] + y) + "," + (c[2] + z)); if (!cell) continue;
    for (const n of cell) { const [A, B, C] = g.tris[n], [wb, wc] = triClosest(p, A, B, C), q = add(A, add(mul(sub(B, A), wb), mul(sub(C, A), wc))); best = Math.min(best, len(sub(p, q))); }
  }
  return best;
}
// a stretch of a muscle that slides over a bone instead of riding it (`glides` in muscles.mjs: the bone, and from where
// to where along the path, 0 to 1): 1 inside it, falling to 0 over 5% of the path either side
export const glides = (m, seg, s) => { const r = m.glides?.[seg]; return r ? smoothstep(r[0] - 0.05, r[0], s) * (1 - smoothstep(r[1], r[1] + 0.05, s)) : 0; };
const GLUE = [0.3, 1.5];                // cm: rides the bone fully within 3 mm of it, not at all from 1.5 cm

// ---------------------------------------------------------------- binding (once per surface)
// A track: one strand of the muscle (a spindle has one, a sheet several), with a frame that travels along it.
// A strand's path has corners where it wraps a bone (up to 90 degrees within one point at the bottom of a squat), and a
// surface laid round a sharp corner folds over itself on the inside wherever it lies further from the path than the
// corner's radius. So the paths are rounded before anything is laid on them, the same way standing and posed: each
// point moves halfway to its neighbours' mean, POSE_OPTS.round times over, the ends staying put
function rounded(pts) {
  let p = pts.map((q) => q.slice());
  for (let it = 0; it < POSE_OPTS.round; it++) p = p.map((q, k) => (k === 0 || k === p.length - 1 ? q : q.map((x, j) => x + 0.5 * ((p[k - 1][j] + p[k + 1][j]) / 2 - x))));
  return p;
}
function track(raw, face) {
  const pts = rounded(raw), cum = cumLen(pts), t0 = unit(sub(pts[1], pts[0])), ref = Math.abs(t0[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  const { T, U } = transport(pts, cross(t0, ref));
  return { pts, cum, L: cum[cum.length - 1], T, U: face ? facing(pts, T, face) : U };
}
// A muscle that lies over a wrapping surface as a shell (the deltoid over the humeral head, `faces` in muscles.mjs) keeps
// its shell facing out from that surface's centre: carried by its end bones instead, it would turn round its path as the
// humerus turns under it
const facing = (pts, T, c) => pts.map((p, k) => perp(sub(p, c), T[k]));
const faceOf = (F, m, side) => (m.faces ? obstacleFrame(F, OBSTACLE[m.faces], side).c : null);
// where a point lies against a track: [arc fraction s, offsets along, across U, across W]
// s is a fraction of the strand's points (its index over N - 1): a strand keeps its points' places on the body as it
// moves, so the same s is the same place in every frame, however unevenly the points are spaced
const arcOf = (tr, s) => { const x = s * (tr.cum.length - 1), k = Math.min(tr.cum.length - 2, Math.floor(x)); return tr.cum[k] + (x - k) * (tr.cum[k + 1] - tr.cum[k]); };
function offsetOn(tr, p, s) {
  const fr = frameAt(tr.pts, tr.cum, tr.T, tr.U, arcOf(tr, s)), d = sub(p, fr.C);
  return [dot(d, fr.T), dot(d, fr.U), dot(d, cross(fr.T, fr.U))];
}
const SPINDLE = 0, SHEET = 1, FIBRE_CM = 1.1;     // cm between fibre lines, as drawn on the surface
function* bindSteps(surf) {                               // in steps of a few hundred vertices (bindingSteps)
  const m = MUSCLES[surf.key], strands = muscleFrame(F0, surf.key, "R"), nv = surf.pos.length / 3, n = strands.length, N = strands[0].length;
  const face = faceOf(F0, m, "R"), tracks = strands.map((st) => track(st, face));
  // per vertex: its two strands (i and i + 1; a spindle's one strand twice), the blend t between them, where along
  // them it lies (s), and its offset from each in that strand's own frame
  const b = { surf, m, kind: m.kind === "sheet" ? SHEET : SPINDLE, nv, n, tracks, i: new Uint8Array(nv), t: new Float32Array(nv), s: new Float32Array(nv), a: new Float32Array(nv), o: new Float32Array(nv * 6),
    ends: strands.map((_, i) => strandEnds(m, i, n)) };
  for (let v = 0; v < nv; v++) {
    const p = [surf.pos[3 * v], surf.pos[3 * v + 1], surf.pos[3 * v + 2]];
    let a = 0, s;
    if (n === 1) {
      let best = [0, 0, Infinity]; const path = strands[0];
      for (let k = 0; k < N - 1; k++) { const [t, d] = segClosest(p, path[k], path[k + 1]); if (d < best[2]) best = [k, t, d]; }
      s = (best[0] + best[1]) / (N - 1);
    } else {
      // the nearest point of the strand grid (strands resampled evenly, so a grid row is an arc fraction)
      let best = { d: Infinity };
      for (let i = 0; i < n - 1; i++) for (let k = 0; k < N - 1; k++) {
        const g00 = strands[i][k], g01 = strands[i][k + 1], g10 = strands[i + 1][k], g11 = strands[i + 1][k + 1];
        for (const [A, B, C, map] of [[g00, g10, g01, (x, y) => [i + x, k + y]], [g11, g01, g10, (x, y) => [i + 1 - x, k + 1 - y]]]) {
          const [wb, wc] = triClosest(p, A, B, C), q = add(A, add(mul(sub(B, A), wb), mul(sub(C, A), wc))), d = len(sub(p, q));
          if (d < best.d) { const [fi, fk] = map(wb, wc); best = { d, a: fi / (n - 1), s: fk / (N - 1) }; }
        }
      }
      a = best.a; s = best.s;
    }
    const fi = Math.min(n - 1, a * (n - 1)), i = Math.min(Math.max(0, n - 2), Math.floor(fi));
    b.i[v] = i; b.t[v] = n === 1 ? 0 : fi - i; b.s[v] = s; b.a[v] = a;
    b.o.set(offsetOn(tracks[i], p, s), 6 * v); b.o.set(offsetOn(tracks[Math.min(n - 1, i + 1)], p, s), 6 * v + 3);
    if (v % 200 === 199) yield;
  }
  // the bones it rides: where its path ends (the bone each strand starts and ends on)
  const segs = [...new Set(b.ends.flat())];
  b.glue = segs.map((seg) => ({ seg, w: new Float32Array(nv) }));
  for (let v = 0; v < nv; v++) {
    const p = [surf.pos[3 * v], surf.pos[3 * v + 1], surf.pos[3 * v + 2]];
    for (const g of b.glue) g.w[v] = (1 - smoothstep(GLUE[0], GLUE[1], boneDist(g.seg, p))) * (1 - glides(m, g.seg, b.s[v]));
    if (v % 400 === 399) yield;
  }
  b.glue = b.glue.filter((g) => g.w.some((x) => x > 0));
  // for drawing: where round the path a spindle's vertex lies (0..1, for its fibre lines), how many fibre lines its width
  // takes (one every FIBRE_CM), and its tendons: a spindle's in cm (stage 1's fractions of its standing length; a tendon
  // keeps its length), a sheet's as fractions per strand (stage 1's tendonFibres, interpolated across)
  b.round = new Float32Array(nv);
  let r = 0;
  for (let v = 0; v < nv; v++) { const o = b.o.subarray(6 * v, 6 * v + 3); b.round[v] = Math.atan2(o[2], o[1]) / (2 * Math.PI) + 0.5; r += Math.hypot(o[1], o[2]); }
  const width = b.kind === SHEET ? len(sub(strands[0][N >> 1], strands[n - 1][N >> 1])) : 2 * Math.PI * r / nv * 0.85;
  b.fibres = Math.max(6, Math.round(width / FIBRE_CM));
  if (b.kind === SHEET) {
    b.tend = new Float32Array(nv * 2);
    for (let v = 0; v < nv; v++) { const [a0, a1] = sheetTendon(m, b.i[v], n), [c0, c1] = sheetTendon(m, Math.min(n - 1, b.i[v] + 1), n), t = b.t[v]; b.tend[2 * v] = a0 + (c0 - a0) * t; b.tend[2 * v + 1] = a1 + (c1 - a1) * t; }
  } else b.tcm = [m.tendon[0] * tracks[0].L, m.tendon[1] * tracks[0].L];
  return b;
}
// a frame at arc length `arc` along a path
function frameAt(path, cum, T, U, arc) {
  const L = cum[cum.length - 1], x = Math.max(0, Math.min(L, arc)); let k = 0;
  while (k < path.length - 2 && cum[k + 1] < x) k++;
  const t = cum[k + 1] > cum[k] ? (x - cum[k]) / (cum[k + 1] - cum[k]) : 0;
  const C = add(path[k], mul(sub(path[k + 1], path[k]), t));
  const Tt = unit(add(mul(T[k], 1 - t), mul(T[k + 1], t))), Ut = perp(add(mul(U[k], 1 - t), mul(U[k + 1], t)), Tt);
  const extra = arc < 0 ? arc : arc > L ? arc - L : 0;              // beyond the ends, the path carries straight on
  return { C: add(C, mul(Tt, extra)), T: Tt, U: Ut };
}
const BOUND = new Map();
export const fibreCount = (surf) => binding(surf).fibres;
export const resetBindings = () => BOUND.clear();      // after changing POSE_OPTS.round, for testing
export function binding(surf) { const steps = bindingSteps(surf); for (;;) { const r = steps.next(); if (r.done) return r.value; } }
// the same, for a caller that lets a frame through between its steps (real.mjs prepareRealSteps)
export function* bindingSteps(surf) { let b = BOUND.get(surf); if (!b) BOUND.set(surf, b = yield* bindSteps(surf)); return b; }

// ---------------------------------------------------------------- posing
export const POSE_OPTS = { glue: true, ends: true, volume: true, round: 6 };     // for testing: each can be switched off
const END = 0.1;                      // the last 10% of the path at each end blends into riding its bone
const sideSign = (side) => (side === "L" ? -1 : 1);
// a strand posed: its path now, and a travelling frame tied to the bone at each end (blended along it)
function trackNow(tr, raw, cO, cI, face) {
  const pts = rounded(raw), cum = cumLen(pts), L = cum[cum.length - 1];
  const fa = transport(pts, mvL(cO.L, tr.U[0])), fb = transport(pts, mvL(cI.L, tr.U[tr.U.length - 1]), true);
  const U = face ? facing(pts, fa.T, face) : fa.U.map((u, k) => perp(add(mul(u, 1 - cum[k] / L), mul(fb.U[k], cum[k] / L)), fa.T[k]));
  return { pts, cum, L, T: fa.T, U, lam: L / tr.L };
}
// The surface in frame F: Float32Array of positions (world), same vertex order and triangles as surf. Each vertex is
// its two strands' say, blended; then the ends and the attachments ride their bones; then (POSE_OPTS.volume) the offsets
// across the strands are scaled together, by one factor for the whole surface, so its volume is its standing volume.
// uv (optional, Float32Array of 4 a vertex), for drawing: [how far along its strands it lies (0..1), across them (a sheet,
// 0..1) or round its path (a spindle), the tendon's share at the origin end, at the insertion end], as stage 1's meshes
export function poseSurface(F, surf, side, out, uv) {
  const b = binding(surf), nv = b.nv, P = out || new Float32Array(nv * 3), sg = sideSign(side), strands = muscleFrame(F, surf.key, side);
  const cache = new Map(), carrierOf = (seg) => { let c = cache.get(seg); if (!c) cache.set(seg, c = carrier(F, seg, side)); return c; };
  const face = faceOf(F, b.m, side), now = b.tracks.map((tr, i) => trackNow(tr, strands[i], carrierOf(b.ends[i][0]), carrierOf(b.ends[i][1]), face));
  const pos = surf.pos, across = new Float32Array(nv * 3);
  for (let v = 0; v < nv; v++) {
    const s = b.s[v], i = b.i[v], t = b.t[v], p = [pos[3 * v], pos[3 * v + 1], pos[3 * v + 2]];
    let x = [0, 0, 0], ac = [0, 0, 0], along = 0, Lnow = 0;
    for (const [j, w, o] of [[i, 1 - t, 0], [Math.min(b.n - 1, i + 1), t, 3]]) {
      if (w <= 0) continue;
      const tr = now[j], rad = 1 / Math.sqrt(tr.lam), off = b.o.subarray(6 * v + o, 6 * v + o + 3), arc = arcOf(tr, s) + off[0] * tr.lam;
      const fr = frameAt(tr.pts, tr.cum, tr.T, tr.U, arc), W = mul(cross(fr.T, fr.U), sg);
      const a = add(mul(fr.U, off[1] * rad), mul(W, off[2] * rad));
      x = add(x, mul(add(fr.C, a), w)); ac = add(ac, mul(a, w)); along += w * arc / tr.L; Lnow += w * tr.L;
    }
    if (uv) {
      uv[4 * v] = Math.max(0, Math.min(1, along));
      if (b.kind === SHEET) { uv[4 * v + 1] = b.a[v]; uv[4 * v + 2] = b.tend[2 * v]; uv[4 * v + 3] = b.tend[2 * v + 1]; }
      else { uv[4 * v + 1] = b.round[v]; uv[4 * v + 2] = b.tcm[0] / Lnow; uv[4 * v + 3] = b.tcm[1] / Lnow; }
    }
    // how much of the strands' say is left after the bones take theirs: the share of `ac` the volume factor scales
    let keep = 1;
    const [oSeg, iSeg] = b.ends[Math.round(b.a[v] * (b.n - 1))], wO = POSE_OPTS.ends ? 1 - smoothstep(0, END, s) : 0, wI = POSE_OPTS.ends ? smoothstep(1 - END, 1, s) : 0;
    if (wO > 0) { x = add(mul(x, 1 - wO), mul(carry(carrierOf(oSeg), p), wO)); keep *= 1 - wO; }
    if (wI > 0) { x = add(mul(x, 1 - wI), mul(carry(carrierOf(iSeg), p), wI)); keep *= 1 - wI; }
    if (POSE_OPTS.glue) { const g = glue(b, v, p, x, carrierOf); x = g.x; keep *= 1 - g.w; }
    P[3 * v] = x[0]; P[3 * v + 1] = x[1]; P[3 * v + 2] = x[2];
    across[3 * v] = ac[0] * keep; across[3 * v + 1] = ac[1] * keep; across[3 * v + 2] = ac[2] * keep;
  }
  if (POSE_OPTS.volume) {
    // the factor c that restores the standing volume, found by the secant method (volume grows smoothly with c);
    // kept between 0.7 and 1.6, so a muscle never balloons to hide a fault (the check reports what is left)
    const V0 = b.V0 ??= volumeOf(pos, surf.idx), Q = new Float32Array(P.length);
    const f = (c) => { for (let i = 0; i < P.length; i++) Q[i] = P[i] + (c - 1) * across[i]; return volumeOf(Q, surf.idx) - V0; };
    let c0 = 1, f0 = f(1), c1 = f0 > 0 ? 0.9 : 1.1, f1 = f(c1);
    for (let k = 0; k < 4 && Math.abs(f1) > 0.005 * V0 && f1 !== f0; k++) {
      const c2 = Math.max(0.7, Math.min(1.6, c1 - f1 * (c1 - c0) / (f1 - f0)));
      c0 = c1; f0 = f1; c1 = c2; f1 = f(c1);
      if (c1 === 0.7 || c1 === 1.6) break;
    }
    for (let i = 0; i < P.length; i++) P[i] += (c1 - 1) * across[i];
    b.lastFactor = c1;
  }
  return P;
}
// a vertex near the bones its path ends on rides them (weights from the neutral pose): { x, w }
function glue(b, v, p, x, carrierOf) {
  let wMax = 0, wSum = 0, r = [0, 0, 0];
  for (const g of b.glue) { const w = g.w[v]; if (w <= 0) continue; wMax = Math.max(wMax, w); wSum += w; r = add(r, mul(carry(carrierOf(g.seg), p), w)); }
  return wMax > 0 ? { x: add(mul(x, 1 - wMax), mul(r, wMax / wSum)), w: wMax } : { x, w: 0 };
}
// A bone in frame F (rides its segment rigidly)
export function poseBone(F, bone, side, out) {
  const c = carrier(F, bone.seg, side), nv = bone.pos.length / 3, P = out || new Float32Array(nv * 3), p = bone.pos;
  for (let v = 0; v < nv; v++) { const x = carry(c, [p[3 * v], p[3 * v + 1], p[3 * v + 2]]); P[3 * v] = x[0]; P[3 * v + 1] = x[1]; P[3 * v + 2] = x[2]; }
  return P;
}

// ---------------------------------------------------------------- measures, for the checks and the page
// smooth vertex normals (area weighted), turned outward for the side's winding
export function normals(P, idx, side, out) {
  const nrm = out || new Float32Array(P.length); nrm.fill(0); const sg = sideSign(side);
  for (let t = 0; t < idx.length; t += 3) {
    const a = idx[t] * 3, b = idx[t + 1] * 3, c = idx[t + 2] * 3;
    const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2];
    const nx = (uy * vz - uz * vy) * sg, ny = (uz * vx - ux * vz) * sg, nz = (ux * vy - uy * vx) * sg;
    for (const i of [a, b, c]) { nrm[i] += nx; nrm[i + 1] += ny; nrm[i + 2] += nz; }
  }
  for (let i = 0; i < nrm.length; i += 3) { const l = Math.hypot(nrm[i], nrm[i + 1], nrm[i + 2]) || 1; nrm[i] /= l; nrm[i + 1] /= l; nrm[i + 2] /= l; }
  return nrm;
}
// the volume a closed surface encloses (cm^3)
export function volumeOf(P, idx) {
  let v = 0;
  for (let t = 0; t < idx.length; t += 3) {
    const a = idx[t] * 3, b = idx[t + 1] * 3, c = idx[t + 2] * 3;
    v += P[a] * (P[b + 1] * P[c + 2] - P[b + 2] * P[c + 1]) - P[a + 1] * (P[b] * P[c + 2] - P[b + 2] * P[c]) + P[a + 2] * (P[b] * P[c + 1] - P[b + 1] * P[c]);
  }
  return Math.abs(v) / 6;
}
// the surface's own length: a line through the middles of 6 slices across its strands (s from 0.1 to 0.9), measured
// in frame F. A sheet is cut into 3 bands across, each measured on its own, and the lengths averaged. (Finer slices
// make a sheet's line zig-zag from slice to slice, and the zig-zag doesn't shorten with the muscle.)
export const LENGTH_SPAN = [0.1, 0.9];
export function surfaceLength(P, surf) {
  const b = binding(surf), BINS = 6, [lo, hi] = LENGTH_SPAN;
  const bands = b.kind === SHEET ? 3 : 1, sum = Array.from({ length: bands }, () => Array.from({ length: BINS }, () => [0, 0, 0, 0]));
  for (let v = 0; v < b.nv; v++) {
    const s = b.s[v]; if (s < lo || s >= hi) continue;
    const k = Math.floor((s - lo) / (hi - lo) * BINS), j = b.kind === SHEET ? Math.min(bands - 1, Math.floor(b.a[v] * bands)) : 0, c = sum[j][k];
    c[0] += P[3 * v]; c[1] += P[3 * v + 1]; c[2] += P[3 * v + 2]; c[3]++;
  }
  let total = 0, used = 0;
  for (const band of sum) {
    if (band.some((c) => !c[3])) continue;
    total += cumLen(band.map((c) => [c[0] / c[3], c[1] / c[3], c[2] / c[3]])).pop(); used++;
  }
  return used ? total / used : NaN;
}
// the model's length over the same stretch of its strands (s from 0.1 to 0.9, averaged over strands), to compare with
export function pathLength(F, surf, side) {
  const b = binding(surf), [lo, hi] = LENGTH_SPAN;
  const st = muscleFrame(F, surf.key, side).map(track);
  return st.reduce((a, tr) => a + arcOf(tr, hi) - arcOf(tr, lo), 0) / st.length;
}
