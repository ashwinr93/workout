// The bone meshes (bones.mjs) unpacked, and the 3D shapes of the muscles: no DOM, so check.mjs and the page share it.
//
// Bones: each piece is in neutral global cm on one segment, as the muscle points are, so a frame F from engine.solve
// places it with that segment's rotation and joint, exactly as `at` places a muscle point.
// Muscles come in two kinds, set per muscle in muscles.mjs (`kind`):
//   spindle: one belly round its path, thin tendon to thick belly to thin tendon. The tendons keep their length and the
//            belly takes up the change, its radius growing as it shortens so its volume holds (radius ~ 1/sqrt(length)).
//   sheet:   a surface between its fibres (filled in strand by strand), with a pale tendon area set per fibre. It shows
//            contraction by its outline changing; it doesn't bulge.
// Lengths always come from engine.muscleLength; nothing here changes them.
import { PIECES, DATA, Q } from "./bones.mjs";
import { MUSCLES } from "./muscles.mjs";
import { at, fibreWorld, strandOf, obstacleFrame, pushOut, sub, add, mul, len, unit, cross, dot, mix } from "./engine.mjs";
import { DRAWN_OVER } from "./skeleton.mjs";

// ---------------------------------------------------------------- unpacking
const bytes = (() => {
  const s = typeof atob === "function" ? atob(DATA) : Buffer.from(DATA, "base64").toString("binary");
  const b = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i);
  return b;
})();
export const BONES3D = [];
{
  const dv = new DataView(bytes.buffer); let o = 0;
  for (const [part, seg, pair, corner, nv, nt] of PIECES) {
    const pos = new Float32Array(nv * 3), idx = new Uint16Array(nt * 3);
    for (let i = 0; i < nv * 3; i++, o += 2) pos[i] = corner[i % 3] + dv.getUint16(o, true) * Q;
    for (let i = 0; i < nt * 3; i++, o += 2) idx[i] = dv.getUint16(o, true);
    BONES3D.push({ part, seg, pair: !!pair, pos, idx });
  }
}

// ---------------------------------------------------------------- distance from a point to a piece's surface
function triDist(p, a, b, c) {             // closest point on triangle abc to p (Ericson, Real-Time Collision Detection 5.1.5)
  const ab = sub(b, a), ac = sub(c, a), ap = sub(p, a), d1 = dot(ab, ap), d2 = dot(ac, ap);
  if (d1 <= 0 && d2 <= 0) return a;
  const bp = sub(p, b), d3 = dot(ab, bp), d4 = dot(ac, bp);
  if (d3 >= 0 && d4 <= d3) return b;
  const vc = d1 * d4 - d3 * d2;
  if (vc <= 0 && d1 >= 0 && d3 <= 0) return add(a, mul(ab, d1 / (d1 - d3)));
  const cp = sub(p, c), d5 = dot(ab, cp), d6 = dot(ac, cp);
  if (d6 >= 0 && d5 <= d6) return c;
  const vb = d5 * d2 - d1 * d6;
  if (vb <= 0 && d2 >= 0 && d6 <= 0) return add(a, mul(ac, d2 / (d2 - d6)));
  const va = d3 * d6 - d5 * d4;
  if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) return add(b, mul(sub(c, b), (d4 - d3) / ((d4 - d3) + (d5 - d6))));
  const den = 1 / (va + vb + vc); return add(a, add(mul(ab, vb * den), mul(ac, vc * den)));
}
// The nearest point on any piece of a segment (neutral, right side): { d, q, part }. parts: only those pieces;
// keep(centre): only the triangles whose centre passes.
// the ulna frame (engine.mjs: the forearm before its pronation) carries the BodyParts3D ulna, drawn on the forearm
export const onSeg = (bSeg, bPart, seg) => bSeg === seg || (seg === "ulna" && bPart === "ulna");
export function nearestBone(seg, p, parts, keep) {
  let best = { d: Infinity };
  for (const b of BONES3D) {
    if (!onSeg(b.seg, b.part, seg) || (parts && !parts.includes(b.part))) continue;
    const P = b.pos, I = b.idx, v = (k) => [P[3 * k], P[3 * k + 1], P[3 * k + 2]];
    for (let t = 0; t < I.length; t += 3) {
      const A = v(I[t]), B = v(I[t + 1]), C = v(I[t + 2]);
      if (keep && !keep(mul(add(add(A, B), C), 1 / 3))) continue;
      const q = triDist(p, A, B, C), d = len(sub(p, q));
      if (d < best.d) best = { d, q, part: b.part, piece: b };
    }
  }
  return best;
}

// ---------------------------------------------------------------- attachment points
// Every muscle's origins and insertions as written in muscles.mjs: the ends of each fibre (and where the drawn belly
// starts, for a muscle that has one). The kneecap end of the quadriceps has no bone mesh (Gait 2392 has no patella).
export function attachments(key) {
  const m = MUSCLES[key], out = [];
  m.fibres.forEach((f, i) => {
    const ends = [[f[0], "origin"], [f[f.length - 1], "insertion"]];
    for (const [p, end] of ends) if (p[1] !== "patella") out.push({ key, fibre: i, end, ref: p.slice(0, 4) });
  });
  // a muscle drawn wider than its measured fibres (`draw`): the drawn edges' ends too
  (m.draw || []).forEach((f, i) => { if (!m.fibres.includes(f)) out.push({ key, fibre: -1, end: "origin", ref: f[0].slice(0, 4), drawn: true }, { key, fibre: -1, end: "insertion", ref: f[f.length - 1].slice(0, 4), drawn: true }); });
  if (m.drawFrom) out.push({ key, fibre: -1, end: "origin", ref: m.drawFrom.slice(0, 4), drawn: true });
  return out;
}

// ---------------------------------------------------------------- muscle shapes, in the world for frame F
// A frame of a rep: the polyline of each strand (filled in between the muscle's fibres), each resampled to N points.
const N = 28;
const pathLen = (pts) => pts.reduce((a, p, i) => (i ? a + len(sub(p, pts[i - 1])) : 0), 0);
function resample(pts, n) {
  const total = pathLen(pts), out = [pts[0]]; let i = 1, done = 0;
  for (let k = 1; k < n - 1; k++) {
    const want = total * k / (n - 1);
    while (i < pts.length - 1 && done + len(sub(pts[i], pts[i - 1])) < want) { done += len(sub(pts[i], pts[i - 1])); i++; }
    const seg = len(sub(pts[i], pts[i - 1])) || 1;
    out.push(mix(pts[i - 1], pts[i], Math.max(0, Math.min(1, (want - done) / seg))));
  }
  out.push(pts[pts.length - 1]);
  return out;
}
const smoothstep = (a, b, t) => { const u = Math.max(0, Math.min(1, (t - a) / (b - a))); return u * u * (3 - 2 * u); };

// Spindle profile: radius at fraction t of the length L, for a muscle L0 long when stretched. The tendons keep the
// length they have at L0 (m.tendon, fractions of L0) and the belly takes the change. Every cross-section of the belly
// grows by the same factor sqrt(Lb0 / Lb) as it shortens, so radius^2 x length, and with it the volume, holds exactly.
const tendonCm = (m, L0) => [m.tendon[0] * L0, m.tendon[1] * L0];
const thinR = (m) => Math.max(0.22, m.belly * 0.2);
export function spindleRadius(m, L, L0, t) {
  const [ta, tb] = tendonCm(m, L0), Lb0 = Math.max(1, L0 - ta - tb), Lb = Math.max(1, L - ta - tb), R = m.belly * Math.sqrt(Lb0 / Lb), thin = thinR(m);
  const s = t * L; if (s <= ta || s >= L - tb) return thin;
  const u = (s - ta) / Lb;                                  // 0..1 along the belly
  return (thin + (m.belly - thin) * Math.sin(Math.PI * u) ** 0.8) * R / m.belly;
}

// The muscle in the world: strands (each N points), its length now, and per-point tendon flags for drawing.
export function muscleFrame(F, key, side) {
  const m = MUSCLES[key], n = m.kind === "sheet" ? (m.strands || (m.draw || m.fibres).length) : 1, strands = [];
  for (let i = 0; i < n; i++) {
    const id = key + side + "s" + i; let line = F.paths.get(id);
    if (!line) F.paths.set(id, line = fibreWorld(F, strandOf(m, i, n), m, side));
    const pts = m.drawFrom && m.kind !== "sheet" ? [at(F, m.drawFrom, side), ...line] : line;
    const s = resample(pts, N);
    // drawn over the ribs (`drawOver`): every point but the two ends lifted out onto the surface; drawing only
    for (const w of m.drawOver || []) { const o = obstacleFrame(F, DRAWN_OVER[w], side); for (let k = 1; k < N - 1; k++) s[k] = pushOut(o, s[k]); }
    strands.push(s);
  }
  return strands;
}

// Tendon fractions across a sheet: each fibre carries its own [origin, insertion] fraction; strands in between interpolate
export function sheetTendon(m, i, n) {
  const D = m.draw || m.fibres, K = D.length, T = m.tendonFibres || D.map(() => m.tendon);
  if (n === 1 || K === 1) return T[0];
  const u = i / (n - 1) * (K - 1), j = Math.min(K - 2, Math.floor(u)), t = u - j;
  return [T[j][0] + (T[j + 1][0] - T[j][0]) * t, T[j][1] + (T[j + 1][1] - T[j][1]) * t];
}

// Triangles for one muscle in frame F: { pos, nrm, uv, idx, L, strands, sheet }, uv = [t along, v across (a sheet) or
// round (a spindle), the tendon fraction at the origin end, at the insertion end]: the drawing pales t < uv[2] and
// t > 1 - uv[3]. L0: the drawn length when stretched (the spindle's rest shape). Normals may point either way: the
// renderer turns each toward the viewer.
export function muscleMesh(F, key, side, L0) {
  const m = MUSCLES[key], strands = muscleFrame(F, key, side);
  const pos = [], nrm = [], uv = [], idx = [];
  if (m.kind === "sheet") {
    const n = strands.length;
    for (let i = 0; i < n; i++) {
      const [ta, tb] = sheetTendon(m, i, n);
      for (let k = 0; k < N; k++) {
        const p = strands[i][k], a = strands[i][Math.max(0, k - 1)], b = strands[i][Math.min(N - 1, k + 1)];
        const c = strands[Math.max(0, i - 1)][k], d = strands[Math.min(n - 1, i + 1)][k];
        const nn = cross(sub(b, a), sub(d, c));          // zero where the strands meet in one tendon: the renderer copes
        pos.push(...p); nrm.push(...unit(nn));
        uv.push(k / (N - 1), i / Math.max(1, n - 1), ta, tb);
      }
    }
    for (let i = 0; i < n - 1; i++) for (let k = 0; k < N - 1; k++) { const a = i * N + k, b = a + 1, c = a + N, d = c + 1; idx.push(a, c, b, b, c, d); }
    const L = strands.reduce((a, s) => a + pathLen(s), 0) / n;
    return { pos, nrm, uv, idx, L, strands, sheet: true };
  }
  // spindle: a tube round the single path, its tendons a fixed length
  const path = strands[0], L = pathLen(path), RING = 12;
  const [ta, tb] = tendonCm(m, L0), flat = m.flat || 1;
  // a frame along the path that turns as little as possible (parallel transport)
  let tan = unit(sub(path[1], path[0])), ref = Math.abs(tan[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0], u0 = unit(cross(tan, ref));
  const cum = [0]; for (let k = 1; k < N; k++) cum.push(cum[k - 1] + len(sub(path[k], path[k - 1])));
  for (let k = 0; k < N; k++) {
    const t2 = unit(sub(path[Math.min(N - 1, k + 1)], path[Math.max(0, k - 1)]));
    u0 = unit(sub(u0, mul(t2, dot(u0, t2)))); const w0 = cross(t2, u0);
    const t = cum[k] / L, r = spindleRadius(m, L, L0, t);
    for (let j = 0; j <= RING; j++) {
      const a = 2 * Math.PI * j / RING, d = add(mul(u0, Math.cos(a) * r), mul(w0, Math.sin(a) * r * flat));
      const nn = unit(add(mul(u0, Math.cos(a) * flat), mul(w0, Math.sin(a))));
      pos.push(...add(path[k], d)); nrm.push(...nn); uv.push(t, j / RING, ta / L, tb / L);
    }
  }
  for (let k = 0; k < N - 1; k++) for (let j = 0; j < RING; j++) { const a = k * (RING + 1) + j, b = a + 1, c = a + RING + 1, d = c + 1; idx.push(a, b, c, b, d, c); }
  return { pos, nrm, uv, idx, L, strands, sheet: false };
}

// The volume a spindle encloses, by its profile (cm^3): the check that volume holds through the rep
export function spindleVolume(m, L, L0) {
  let v = 0; const steps = 400;
  for (let i = 0; i < steps; i++) { const r = spindleRadius(m, L, L0, (i + 0.5) / steps); v += Math.PI * r * r * (m.flat || 1) * L / steps; }
  return v;
}

// The drawn length (cm) of a muscle in frame F: its middle strand, from where the belly is drawn from. The spindle's
// shape uses it; muscle lengths for the checks come from engine.muscleLength.
export function drawnLength(F, key, side) {
  const st = muscleFrame(F, key, side); return st.reduce((a, s) => a + pathLen(s), 0) / st.length;
}

// Where to paint attachment patches: each drawn strand's two ends, in neutral coordinates on the segment they ride
// on (the left side uses the same numbers: its bones are the right ones mirrored). { seg: [[x, y, z, 0 origin | 1 insertion]] }
export function patchPoints(keys) {
  const out = {};
  for (const key of keys) {
    const m = MUSCLES[key], n = m.kind === "sheet" ? (m.strands || (m.draw || m.fibres).length) : 1;
    for (let i = 0; i < n; i++) {
      const f = n === 1 ? m.fibres[Math.floor(m.fibres.length / 2)] : strandOf(m, i, n);
      const a = m.drawFrom && m.kind !== "sheet" ? m.drawFrom : f[0], b = f[f.length - 1];
      for (const [p, end] of [[a, 0], [b, 1]]) if (p[1] !== "patella") (out[p[0]] ||= []).push([p[1], p[2], p[3], end]);
    }
    if (m.kind !== "sheet" && m.fibres.length === 1 && m.drawFrom) { const p = m.fibres[0][0]; (out[p[0]] ||= []).push([p[1], p[2], p[3], 0]); }
  }
  return out;
}
