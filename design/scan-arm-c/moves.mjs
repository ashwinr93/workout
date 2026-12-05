// Stage 10: how he changes shape as he moves. Linear blend skinning carries each skin vertex with a mix of its bones, so
// as a joint turns the skin between them is averaged: the chest keeps its resting bulge and is carried up with a raised
// arm, the armpit webs, a deep knee or elbow pinches. Here the skin follows the muscles under it instead, from data:
//   - the muscles: BodyParts3D's surfaces under the skin (the same 58 as stage 8's relief, tools/from-bodyparts3d.py
//     --skin), each from where it touches one bone (its proximal attachment, found by distance to BodyParts3D's own
//     bones) to where it touches the next bone down the chain (its distal attachment)
//   - each patch of skin over a muscle (tools/moves.mjs, moves-<shape>.mjs) is bound to the muscle surface straight in
//     from it: the nearest attachment point at each end, how far along the line between them it lies (t), the muscle's
//     offset from that line and the skin's own depth over the muscle
//   - posed: the line runs between the two attachments where their bones now hold them; the offset turns with the two
//     bones' turns blended by t, then by the least turn that lays it along the line; the muscle's part of the offset
//     scales by the square root of its length then over its length now (a muscle keeps its volume: pulled long it
//     thins, shortened it thickens), held within VOLUME; the skin's depth over the muscle is kept
// The skin goes where its muscle puts it, by `share` (0 none, 1 all), faded where the muscle lies deep, smoothed over
// the mesh and capped at MOST cm. With no muscle under it (the head, hands, feet, the joints' backs) skin stays where
// the bones put it. At the rest pose every vertex is where it was (the binding is made there).
import { carrier } from "./surface.mjs";
import { solve } from "./engine.mjs";
import { frameOf, poseBody, shapeInfluences, bodyNormals } from "./skin.mjs";

// the knee's and the elbow's skin, blended as dual quaternions (skin.mjs poseBody opts.dq): linear blending folds a
// hinge's skin in on itself as it bends far
export const JOINT_DQ = new Set(["femur", "patella", "tibia", "humerus", "forearm"]);
export const MOVES = { volume: [0.8, 1.25], most: 4, smooth: 3, align: 1, slack: 0.3, inward: 2 };
export const SEGS = ["pelvis", "lumbar", "thorax", "neck", "clavicle", "scapula", "humerus", "forearm", "femur", "patella", "tibia"];
const b64 = (s) => (typeof Buffer !== "undefined" ? new Uint8Array(Buffer.from(s, "base64")) : Uint8Array.from(atob(s), (c) => c.charCodeAt(0)));
const i16 = (s) => { const b = b64(s); return new Int16Array(b.buffer, b.byteOffset, b.byteLength / 2); };
const u16 = (s) => { const b = b64(s); return new Uint16Array(b.buffer, b.byteOffset, b.byteLength / 2); };
const u32 = (s) => { const b = b64(s); return new Uint32Array(b.buffer, b.byteOffset, b.byteLength / 4); };

// the data file, unpacked: anchors { seg (index into SEGS * 2 + side), pn (neutral right-side cm) }, and per bound vertex
// its anchors a and b, t, the muscle's offset m (cm, at the rest pose's world), its weight w
export function unpackMoves(D) {
  const an = i16(D.anchorPos), as = b64(D.anchorSeg), na = as.length, A = [];
  for (let k = 0; k < na; k++) A.push({ seg: SEGS[as[k] >> 1], side: as[k] & 1 ? "L" : "R", pn: [an[3 * k] * D.step, an[3 * k + 1] * D.step, an[3 * k + 2] * D.step] });
  const off = i16(D.off), ab = u16(D.ab), tw = b64(D.tw), V = u32(D.v), n = V.length;
  const m = new Float32Array(n * 3), t = new Float32Array(n), w = new Float32Array(n);
  for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) m[3 * i + k] = off[3 * i + k] * D.step; t[i] = tw[2 * i] / 255; w[i] = tw[2 * i + 1] / 255; }
  return { shape: D.shape, relief: D.relief, keep: D.keep || null, anchors: A, v: V, a: ab.filter((_, i) => i % 2 === 0), b: ab.filter((_, i) => i % 2 === 1), t, w, m, n };
}

// ---- small linear algebra (3x3 as three columns, like surface.mjs's carriers)
const mv = (L, p) => [L[0][0] * p[0] + L[1][0] * p[1] + L[2][0] * p[2], L[0][1] * p[0] + L[1][1] * p[1] + L[2][1] * p[2], L[0][2] * p[0] + L[1][2] * p[1] + L[2][2] * p[2]];
const carryP = (c, p) => { const q = mv(c.L, p); return [q[0] + c.t[0], q[1] + c.t[1], q[2] + c.t[2]]; };
function inv3(L) {
  const [a, b, c] = L, d = a[0] * (b[1] * c[2] - b[2] * c[1]) - b[0] * (a[1] * c[2] - a[2] * c[1]) + c[0] * (a[1] * b[2] - a[2] * b[1]);
  const r = (x) => x / d;                     // rows of the inverse = cross products of the columns
  const r0 = [b[1] * c[2] - b[2] * c[1], b[2] * c[0] - b[0] * c[2], b[0] * c[1] - b[1] * c[0]].map(r), r1 = [c[1] * a[2] - c[2] * a[1], c[2] * a[0] - c[0] * a[2], c[0] * a[1] - c[1] * a[0]].map(r), r2 = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]].map(r);
  return [[r0[0], r1[0], r2[0]], [r0[1], r1[1], r2[1]], [r0[2], r1[2], r2[2]]];
}
const mm = (A, B) => B.map((col) => mv(A, col));
function quatOf(L) {                         // a rotation (columns) -> unit quaternion [w, x, y, z]; orthonormalised first
  const x = L[0], y = L[1], z = L[2], m00 = x[0], m10 = x[1], m20 = x[2], m01 = y[0], m11 = y[1], m21 = y[2], m02 = z[0], m12 = z[1], m22 = z[2], tr = m00 + m11 + m22; let q;
  if (tr > 0) { const s = Math.sqrt(tr + 1) * 2; q = [s / 4, (m21 - m12) / s, (m02 - m20) / s, (m10 - m01) / s]; }
  else if (m00 > m11 && m00 > m22) { const s = Math.sqrt(1 + m00 - m11 - m22) * 2; q = [(m21 - m12) / s, s / 4, (m01 + m10) / s, (m02 + m20) / s]; }
  else if (m11 > m22) { const s = Math.sqrt(1 + m11 - m00 - m22) * 2; q = [(m02 - m20) / s, (m01 + m10) / s, s / 4, (m12 + m21) / s]; }
  else { const s = Math.sqrt(1 + m22 - m00 - m11) * 2; q = [(m10 - m01) / s, (m02 + m20) / s, (m12 + m21) / s, s / 4]; }
  const l = Math.hypot(...q); return q.map((v) => v / l);
}
const qrot = (q, p) => {                     // turn p by unit quaternion q
  const [w, x, y, z] = q, cx = y * p[2] - z * p[1] + w * p[0], cy = z * p[0] - x * p[2] + w * p[1], cz = x * p[1] - y * p[0] + w * p[2];
  return [p[0] + 2 * (y * cz - z * cy), p[1] + 2 * (z * cx - x * cz), p[2] + 2 * (x * cy - y * cx)];
};
function nlerp(a, b, t) { const s = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3] < 0 ? -1 : 1, q = a.map((v, i) => v * (1 - t) + s * b[i] * t), l = Math.hypot(...q); return q.map((v) => v / l); }
function arc(u, v) {                         // the least turn taking unit u to unit v
  const c = u[0] * v[0] + u[1] * v[1] + u[2] * v[2], x = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
  if (c < -0.9999) return [0, 1, 0, 0];
  const q = [1 + c, ...x], l = Math.hypot(...q); return q.map((s) => s / l);
}
const qmul = (a, b) => [a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3], a[0] * b[1] + a[1] * b[0] + a[2] * b[3] - a[3] * b[2], a[0] * b[2] - a[1] * b[3] + a[2] * b[0] + a[3] * b[1], a[0] * b[3] + a[1] * b[2] - a[2] * b[1] + a[3] * b[0]];

const F00 = solve({ pelvis: { x: 0, y: 0 } });
// where each anchor is in frame F, and each anchor's bone's turn from the rest pose to F
function anchorsIn(D, F, Fr) {
  const cs = new Map(), c = (F, a) => { const k = a.seg + a.side; let m = cs.get(F); if (!m) cs.set(F, m = new Map()); let x = m.get(k); if (!x) m.set(k, x = carrier(F, a.seg, a.side)); return x; };
  const pos = new Float32Array(D.anchors.length * 3), q = [], turn = new Map();
  D.anchors.forEach((a, k) => {
    const p = a.side === "L" ? [a.pn[0], a.pn[1], -a.pn[2]] : a.pn, x = carryP(c(F, a), a.pn), x0 = carryP(c(F00, a), a.pn);
    pos.set([p[0] + x[0] - x0[0], p[1] + x[1] - x0[1], p[2] + x[2] - x0[2]], 3 * k);
    const key = a.seg + a.side; let r = turn.get(key);
    if (!r) {
      r = quatOf(mm(c(F, a).L, inv3(c(Fr, a).L)));
      // the forearm's turn less its twist about its own length (pronation turns the radius, not the muscles from the
      // upper arm that end on it): the swing alone
      if (a.seg === "forearm") { const y = c(Fr, a).L[1], l = Math.hypot(...y), u = y.map((v) => v / l), d = r[1] * u[0] + r[2] * u[1] + r[3] * u[2], tw = [r[0], d * u[0], d * u[1], d * u[2]], tl = Math.hypot(...tw); if (tl > 1e-6) r = qmul(r, [tw[0] / tl, -tw[1] / tl, -tw[2] / tl, -tw[3] / tl]); }
      turn.set(key, r);
    }
    q.push(r);
  });
  return { pos, q };
}
const restOf = new WeakMap();
function restAnchors(D) { let r = restOf.get(D); if (!r) { const Fr = solve({ pelvis: { x: 0, y: 0 }, frame: frameOf(D.shape) }); r = { Fr, ...anchorsIn(D, Fr, Fr) }; restOf.set(D, r); } return r; }

// the skin's targets in frame F: for each bound vertex, where its muscle puts it (world cm); and the muscle's stretch.
// Prest: the drawn mesh at the rest pose (posed by the bones), whose depth over each muscle point is kept, so the rest
// pose is unchanged whatever relief the mesh was drawn with
export function targets(D, F, Prest) {
  const R = restAnchors(D), N = anchorsIn(D, F, R.Fr), out = new Float32Array(D.n * 3), stretch = new Float32Array(D.n), thick = new Float32Array(D.n), turn = new Float32Array(D.n * 4);
  const [lo, hi] = MOVES.volume;
  for (let i = 0; i < D.n; i++) {
    const a = D.a[i], b = D.b[i], t = D.t[i];
    const ar = [R.pos[3 * a], R.pos[3 * a + 1], R.pos[3 * a + 2]], br = [R.pos[3 * b], R.pos[3 * b + 1], R.pos[3 * b + 2]];
    const ap = [N.pos[3 * a], N.pos[3 * a + 1], N.pos[3 * a + 2]], bp = [N.pos[3 * b], N.pos[3 * b + 1], N.pos[3 * b + 2]];
    const ur = [br[0] - ar[0], br[1] - ar[1], br[2] - ar[2]], up = [bp[0] - ap[0], bp[1] - ap[1], bp[2] - ap[2]], Lr = Math.hypot(...ur) || 1, Lp = Math.hypot(...up) || 1;
    // the least turn onto the line counts most mid-way along it: at each end the offset turns with its own bone
    // the offset turns with the near end's bone and then with the line's swing, as far along it as it lies; over its far
    // half it comes round to the far end's bone. (The two bones' turns blended along the whole line would carry the lat's
    // skin at the waist a fifth of the way round with an arm raised overhead)
    const qa = N.q[a], ua = qrot(qa, ur.map((x) => x / Lr)), qp = qmul(nlerp([1, 0, 0, 0], arc(ua, up.map((x) => x / Lp)), MOVES.align * t), qa);
    const tb = Math.max(0, Math.min(1, 2 * t - 1)), q = nlerp(qp, N.q[b], tb * tb * (3 - 2 * tb)); turn.set(q, 4 * i);
    const s = Math.max(lo, Math.min(hi, Math.sqrt(Lr / Lp))); stretch[i] = Lp / Lr; thick[i] = (s - 1) * Math.hypot(D.m[3 * i], D.m[3 * i + 1], D.m[3 * i + 2]);
    const v = D.v[i], f = [0, 1, 2].map((k) => Prest[3 * v + k] - (ar[k] + ur[k] * t + D.m[3 * i + k]));
    const o = qrot(q, [D.m[3 * i] * s + f[0], D.m[3 * i + 1] * s + f[1], D.m[3 * i + 2] * s + f[2]]);
    for (let k = 0; k < 3; k++) out[3 * i + k] = ap[k] + up[k] * t + o[k];
  }
  return { out, stretch, thick, turn };
}

// the skin moved toward its muscles: P (posed by the bones, world cm, the mesh M's vertices) in place, by `share`
export function applyMoves(D, F, P, M, share, ring, Prest) {
  if (!share) return P;
  const { out, thick, turn } = targets(D, F, Prest), S = standing(D, M, Prest), d = new Float32Array(M.N * 3), w = new Float32Array(M.N), Nn = bodyNormals(P, new Float32Array(P.length), M.iv);
  // skin over a muscle slides along the body; it moves out or in only as far as the muscle under it thickens or thins
  // (its volume kept as it shortens or lengthens), give or take `slack` cm: the line between the attachments, a chord,
  // would otherwise carry skin off the body where a muscle wraps round it
  for (let i = 0; i < D.n; i++) {
    const v = D.v[i], l = Math.hypot(Nn[3 * v], Nn[3 * v + 1], Nn[3 * v + 2]) || 1, n = [Nn[3 * v] / l, Nn[3 * v + 1] / l, Nn[3 * v + 2] / l];
    // less the move it has standing, turned as its muscle has turned since: standing, nothing moves
    const r = qmul([turn[4 * i], turn[4 * i + 1], turn[4 * i + 2], turn[4 * i + 3]], [S.turn[4 * i], -S.turn[4 * i + 1], -S.turn[4 * i + 2], -S.turn[4 * i + 3]]);
    const es = qrot(r, [S.e[3 * i], S.e[3 * i + 1], S.e[3 * i + 2]]), th = thick[i] - S.thick[i];
    const e = [0, 1, 2].map((k) => out[3 * i + k] - P[3 * v + k] - es[k]), dn = e[0] * n[0] + e[1] * n[1] + e[2] * n[2];
    const lo = Math.min(0, th) - MOVES.inward, hi = Math.max(0, th) + MOVES.slack, cut = dn - Math.max(lo, Math.min(hi, dn));
    w[v] = D.w[i]; for (let k = 0; k < 3; k++) d[3 * v + k] = (e[k] - n[k] * cut) * D.w[i];
  }
  // smoothed over the mesh's neighbours (unbound vertices take part with no say), so a seam between two muscles or the
  // edge of the bound skin does not step
  const { start, list } = ring;
  let cur = d, cw = w;
  for (let it = 0; it < MOVES.smooth; it++) {
    const nd = new Float32Array(M.N * 3), nw = new Float32Array(M.N);
    for (let v = 0; v < M.N; v++) {
      let sx = cur[3 * v], sy = cur[3 * v + 1], sz = cur[3 * v + 2], sw = cw[v], n = 1;
      for (let j = start[v]; j < start[v + 1]; j++) { const u = list[j]; sx += cur[3 * u]; sy += cur[3 * u + 1]; sz += cur[3 * u + 2]; sw += cw[u]; n++; }
      nd[3 * v] = sx / n; nd[3 * v + 1] = sy / n; nd[3 * v + 2] = sz / n; nw[v] = sw / n;
    }
    cur = nd; cw = nw;
  }
  for (let v = 0; v < M.N; v++) {
    const l = Math.hypot(cur[3 * v], cur[3 * v + 1], cur[3 * v + 2]), k = share * (l > MOVES.most ? MOVES.most / l : 1);
    P[3 * v] += cur[3 * v] * k; P[3 * v + 1] += cur[3 * v + 1] * k; P[3 * v + 2] += cur[3 * v + 2] * k;
  }
  return P;
}

// the body standing as the sheet draws him at rest (sheet.mjs and audit.mjs REST_ARM), the pose the skin was drawn and
// measured in: the skin's moves are counted from here. Per binding and mesh: each bound vertex's move and muscle turn
export const STAND_ARM = { shoulder: [5, 6, 0], elbow: 10, pron: 85 };
const STANDS = new WeakMap();
function standing(D, M, Prest) {
  let byMesh = STANDS.get(D); if (!byMesh) STANDS.set(D, byMesh = new WeakMap());
  let S = byMesh.get(M); if (S) return S;
  const sp = { pelvis: { x: 0, y: 0 }, frame: frameOf(D.shape), R: STAND_ARM, L: STAND_ARM }, F = solve(sp);
  const P = poseBody(F, sp, undefined, shapeInfluences(D.shape), { mesh: M, blend: "linear" }), T = targets(D, F, Prest), e = new Float32Array(D.n * 3);
  for (let i = 0; i < D.n; i++) for (let k = 0; k < 3; k++) e[3 * i + k] = T.out[3 * i + k] - P[3 * D.v[i] + k];
  byMesh.set(M, S = { e, turn: T.turn, thick: T.thick }); return S;
}

// the mesh M (person.mjs, with its relief) at the rest pose the binding was made in, posed by the bones: once per mesh
const RESTS = new WeakMap();
export function restPosed(M, shape) {
  let P = RESTS.get(M); if (P) return P;
  const rp = { pelvis: { x: 0, y: 0 }, frame: frameOf(shape) };
  RESTS.set(M, P = poseBody(solve(rp), rp, undefined, shapeInfluences(shape), { mesh: M, blend: "linear" })); return P;
}

// ---------------------------------------------------------------- the knee and the elbow keep their volume
// A hinge bent far folds its skin into the crease and the limbs meet: the volume near the joint falls (the audit's
// sweeps: the knee to under half at 135 degrees). As in Rohmer, Hahmann and Cani 2009 ("Exact volume preserving
// skinning with shape control"), the skin near the joint is pushed out along its normals by one amount per angle, most
// at the joint and on the outside of the bend, nothing in the crease, so the volume the bones' skinning loses is put
// back where soft tissue squeezed between the limbs goes: out to the sides. The amount for each angle (D.keep, cm) is
// measured by tools/moves.mjs against the volume the joint has standing, so it is data, not a shape drawn by hand
export const KEEP = {
  knee: { a: "femur", b: "tibia", also: ["patella"], r: 9 },
  elbow: { a: "humerus", b: "forearm", also: [], r: 8 },
  step: 15, most: 1.5,
};
const KEEPS = new WeakMap();
function keepMasks(M, shape) {
  let K = KEEPS.get(M); if (K) return K;
  const inf = shapeInfluences(shape); K = {};
  for (const j of ["knee", "elbow"]) for (const side of ["R", "L"]) {
    const segs = new Set([KEEP[j].a, KEEP[j].b, ...KEEP[j].also]), list = [];
    for (let v = 0; v < M.N; v++) { const i = inf[M.INF[4 * v]]; if (i && i.side === side && segs.has(i.seg)) list.push(v); }
    K[j + side] = Uint32Array.from(list);
  }
  KEEPS.set(M, K); return K;
}
const colY = (F, s) => { const R = F.R[s]; const l = Math.hypot(R[0][1], R[1][1], R[2][1]) || 1; return [R[0][1] / l, R[1][1] / l, R[2][1] / l]; };
export function hingeAngle(F, j, side) { const a = colY(F, KEEP[j].a + side), b = colY(F, KEEP[j].b + side); return (Math.acos(Math.max(-1, Math.min(1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2]))) * 180) / Math.PI; }
// push P out at joint j (knee or elbow), side, by amount (cm at the joint's outside); N: the posed normals (unit)
export function keepJoint(F, P, M, shape, j, side, amount, N) {
  if (!amount) return;
  const list = keepMasks(M, shape)[j + side], c = F.P[KEEP[j].b + side], r = KEEP[j].r;
  const ua = colY(F, KEEP[j].a + side), ub = colY(F, KEEP[j].b + side);
  // the inside of the bend: between the two limbs (each axis pointing away from the joint; the parent's runs to it)
  let ci = [ub[0] - ua[0], ub[1] - ua[1], ub[2] - ua[2]]; const cl = Math.hypot(...ci); ci = cl > 1e-6 ? ci.map((x) => x / cl) : [0, 0, 0];
  for (const v of list) {
    const dx = P[3 * v] - c[0], dy = P[3 * v + 1] - c[1], dz = P[3 * v + 2] - c[2], d2 = (dx * dx + dy * dy + dz * dz) / (r * r);
    if (d2 >= 1) continue;
    const n = [N[3 * v], N[3 * v + 1], N[3 * v + 2]], out = (1 - (n[0] * ci[0] + n[1] * ci[1] + n[2] * ci[2])) / 2, k = amount * (1 - d2) ** 2 * out;
    P[3 * v] += n[0] * k; P[3 * v + 1] += n[1] * k; P[3 * v + 2] += n[2] * k;
  }
}
// every hinge at the amount D.keep measured for its angle, times share
export function keepJoints(D, F, P, M, share) {
  if (!share || !D.keep) return P;
  const N = bodyNormals(P, new Float32Array(P.length), M.iv);
  for (const j of ["knee", "elbow"]) for (const side of ["R", "L"]) {
    const T = D.keep[j]; if (!T) continue;
    // counted from the angle he stands at (the elbow a little bent), so standing nothing moves
    const at = (deg) => { const x = deg / KEEP.step, i = Math.min(T.length - 1, Math.floor(x)), f = Math.min(1, x - i); return i + 1 < T.length ? T[i] + (T[i + 1] - T[i]) * f : T[T.length - 1]; };
    keepJoint(F, P, M, D.shape, j, side, Math.max(0, at(hingeAngle(F, j, side)) - at(j === "elbow" ? STAND_ARM.elbow : 0)) * share, N);
  }
  return P;
}
