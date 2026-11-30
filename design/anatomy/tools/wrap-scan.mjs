// Stage 6's third body: the scanned man's own skin (BodyParts3D FMA7163), worn by MakeHuman's mesh.
//
//     node design/anatomy/tools/wrap-scan.mjs design/anatomy/sources/bodyparts3d/thinned/skin7163.json > <scratch>/bodyscan.mjs
//     cp <scratch>/bodyscan.mjs design/anatomy/bodyscan.mjs   (not straight into it: skin.mjs imports the file this reads through)
// (written elsewhere first: the tool loads skin.mjs, which loads bodyscan.mjs; with no wrap yet, it holds
// `export const SCAN_SHAPE = null;`)
//
// Reads the skin as tools/thin-skin.py thinned it (our axes and cm). Writes, for each vertex of body.mjs, a rest position
// such that the athletic shape's fit (skin.mjs) carries it, standing, onto the scanned man's skin: so the scanned body
// keeps MakeHuman's vertices, triangles, weights, arms, hands, fingers, feet and head (the grip on the handle works as it
// does) and takes the scan's surface on the trunk, hips and legs.
//   1. stands the scan in the athletic man's place: his height (vertex to floor), feet on the floor, and the middle of
//      his trunk (between hip and shoulder height) over the athletic man's
//   2. wraps: each vertex moves to the nearest scan vertex that faces the same way (normals within 60 degrees) and lies
//      within REACH cm, the moves are then averaged over each vertex's neighbours (SMOOTH passes, so one wrong match
//      can't pull a spike), and again from there, once per entry of SMOOTH; the arms, head and feet stay MakeHuman's
//      (PINNED) and the moves fade in from them over FADE edges, so the shoulders, neck and ankles join smoothly
//   3. turns each wrapped position back into a rest position through that vertex's own blend of the fit (the fit is
//      affine per influence, so the blend is one affine map per vertex, found by posing the rest pose and its three
//      unit shifts)
// BodyParts3D, Copyright(C) 2010-2011 The Database Center for Life Science licensed under CC Attribution-Share Alike 2.1
// Japan: the generated file is a derivative and carries the same licence.
import fs from "fs";
const here = new URL("../", import.meta.url).pathname;
const { poseBody, shapeInfluences, BODY_PART, BODY_INDEX, BODY_SIZE } = await import(here + "skin.mjs");
const { solve } = await import(here + "engine.mjs");
const { JOINT } = await import(here + "skeleton.mjs");
// The arms and the head stay MakeHuman's too: the scanned man stands with his arms further from his sides and his head
// in other proportions, so a nearest-point wrap pulls arm vertices onto the trunk and the face's features apart; BodyParts3D's
// bone fits (tools/from-bodyparts3d.py), which would carry them, cover the right side's trunk and limb bones only
const REACH = 6, SMOOTH = [4, 2, 1], PINNED = /^(hand|foot|humerus|forearm|head)/;

const scan = JSON.parse(fs.readFileSync(process.argv[2], "utf8")), S = new Float32Array(scan.pos), ns = S.length / 3, SI = scan.idx;
const F0 = solve({ pelvis: { x: 0, y: 0 } }), INF = shapeInfluences("athletic"), N = BODY_SIZE.vertices;
const M = poseBody(F0, {}, undefined, INF);
// 1. the scan in the athletic man's place
const yr = (X) => { let lo = 1e9, hi = -1e9; for (let v = 1; v < X.length; v += 3) { lo = Math.min(lo, X[v]); hi = Math.max(hi, X[v]); } return [lo, hi]; };
const [ma, mb] = yr(M), [sa, sb] = yr(S), k = (mb - ma) / (sb - sa);
for (let v = 0; v < ns; v++) for (let c = 0; c < 3; c++) S[3 * v + c] *= k;
const s0 = yr(S)[0]; for (let v = 0; v < ns; v++) S[3 * v + 1] += ma - s0;
const band = (X, n) => { const c = [0, 0, 0]; let m = 0; for (let v = 0; v < n; v++) { const y = X[3 * v + 1]; if (y > JOINT.femur[1] && y < JOINT.humerus[1]) { c[0] += X[3 * v]; c[2] += X[3 * v + 2]; m++; } } return [c[0] / m, 0, c[2] / m]; };
const cm = band(M, N), cs = band(S, ns); for (let v = 0; v < ns; v++) { S[3 * v] += cm[0] - cs[0]; S[3 * v + 2] += cm[2] - cs[2]; }
// normals
function normals(P, I, n) {
  const out = new Float32Array(n * 3);
  for (let t = 0; t < I.length; t += 3) {
    const i = I[t] * 3, j = I[t + 1] * 3, q = I[t + 2] * 3, u = [P[j] - P[i], P[j + 1] - P[i + 1], P[j + 2] - P[i + 2]], w = [P[q] - P[i], P[q + 1] - P[i + 1], P[q + 2] - P[i + 2]];
    const c = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
    for (const x of [i, j, q]) { out[x] += c[0]; out[x + 1] += c[1]; out[x + 2] += c[2]; }
  }
  for (let v = 0; v < n; v++) { const l = Math.hypot(out[3 * v], out[3 * v + 1], out[3 * v + 2]) || 1; out[3 * v] /= l; out[3 * v + 1] /= l; out[3 * v + 2] /= l; }
  return out;
}
const SN = normals(S, SI, ns);
const C = 2, G = new Map(), cell = (x) => Math.floor(x / C);
for (let v = 0; v < ns; v++) { const key = cell(S[3 * v]) + "," + cell(S[3 * v + 1]) + "," + cell(S[3 * v + 2]); (G.get(key) || G.set(key, []).get(key)).push(v); }
function nearest(p, n) {
  let best = -1, bd = REACH; const r = Math.ceil(REACH / C), cx = cell(p[0]), cy = cell(p[1]), cz = cell(p[2]);
  for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) for (let q = -r; q <= r; q++) {
    const L = G.get((cx + i) + "," + (cy + j) + "," + (cz + q)); if (!L) continue;
    for (const v of L) {
      if (SN[3 * v] * n[0] + SN[3 * v + 1] * n[1] + SN[3 * v + 2] * n[2] < 0.5) continue;
      const d = Math.hypot(S[3 * v] - p[0], S[3 * v + 1] - p[1], S[3 * v + 2] - p[2]); if (d < bd) { bd = d; best = v; }
    }
  }
  return best;
}
// neighbours on the body mesh, and how far each vertex is (in edges) from a hand or foot, for the fade
const nb = Array.from({ length: N }, () => new Set());
for (let t = 0; t < BODY_INDEX.length; t += 3) for (let e = 0; e < 3; e++) { const a = BODY_INDEX[t + e], b = BODY_INDEX[t + (e + 1) % 3]; nb[a].add(b); nb[b].add(a); }
const hops = new Int32Array(N).fill(1e6), queue = [];
for (let v = 0; v < N; v++) if (PINNED.test(BODY_PART[v])) { hops[v] = 0; queue.push(v); }
for (let h = 0; h < queue.length; h++) for (const u of nb[queue[h]]) if (hops[u] > hops[queue[h]] + 1) { hops[u] = hops[queue[h]] + 1; queue.push(u); }
const FADE = 4, fade = (v) => Math.min(1, hops[v] / FADE);
// 2. wrap
const W = Float32Array.from(M);
let missed = 0;
for (const passes of SMOOTH) {
  const Nw = normals(W, BODY_INDEX, N), D = new Float32Array(N * 3), has = new Uint8Array(N);
  missed = 0;
  for (let v = 0; v < N; v++) {
    if (fade(v) === 0) { has[v] = 1; continue; }
    const s = nearest([W[3 * v], W[3 * v + 1], W[3 * v + 2]], [Nw[3 * v], Nw[3 * v + 1], Nw[3 * v + 2]]);
    if (s < 0) { missed++; continue; }
    for (let c = 0; c < 3; c++) D[3 * v + c] = S[3 * s + c] - W[3 * v + c]; has[v] = 1;
  }
  for (let p = 0; p < passes + 2; p++) {              // fill the misses from their neighbours, then average
    const E = Float32Array.from(D);
    for (let v = 0; v < N; v++) {
      if (fade(v) === 0) continue;
      let c = 0; const a = [0, 0, 0];
      for (const u of nb[v]) if (has[u]) { a[0] += D[3 * u]; a[1] += D[3 * u + 1]; a[2] += D[3 * u + 2]; c++; }
      if (!c) continue;
      const self = has[v] ? 1 : 0, m = p < passes || !has[v] ? 1 : 0;
      if (!m) continue;
      for (let q = 0; q < 3; q++) E[3 * v + q] = (D[3 * v + q] * self + a[q]) / (c + self);
      has[v] = 1;
    }
    D.set(E);
  }
  for (let v = 0; v < N; v++) { const f = fade(v); for (let c = 0; c < 3; c++) W[3 * v + c] += f * D[3 * v + c]; }
}
// 2b. the edge guard: where the scan's surface folds (the groin, between the thighs) two neighbouring vertices can land
// on almost the same point, and an edge with no length stretches without limit as the hip bends. Each edge the wrap
// shrinks below GUARD of its length on the athletic body eases both its ends' moves back (by 0.7 a round) until none is
const GUARD = 0.5, Wd = Float32Array.from(W), g = new Float32Array(N).fill(1), edges = [];
for (let v = 0; v < N; v++) for (const u of nb[v]) if (u > v) edges.push([v, u, Math.hypot(M[3 * v] - M[3 * u], M[3 * v + 1] - M[3 * u + 1], M[3 * v + 2] - M[3 * u + 2])]);
let guarded = new Set(), rounds = 0;
for (; rounds < 40; rounds++) {
  let short = 0;
  for (const [a, b, l] of edges) if (Math.hypot(W[3 * a] - W[3 * b], W[3 * a + 1] - W[3 * b + 1], W[3 * a + 2] - W[3 * b + 2]) < GUARD * l) { g[a] *= 0.7; g[b] *= 0.7; guarded.add(a).add(b); short++; }
  if (!short) break;
  for (let v = 0; v < N; v++) for (let c = 0; c < 3; c++) W[3 * v + c] = M[3 * v + c] + g[v] * (Wd[3 * v + c] - M[3 * v + c]);
}
console.error(`edge guard: ${guarded.size} vertices eased back over ${rounds} rounds`);
// 3. back to rest positions: each vertex's blend of the fit is affine, x -> L x + t; L's columns are how far it moves
// for a unit shift of the rest pose along each axis
const REST0 = INF.shape.REST, posed = (shift) => {
  const R = Float32Array.from(REST0); if (shift >= 0) for (let v = 0; v < N; v++) R[3 * v + shift] += 1;
  return poseBody(F0, {}, undefined, Object.assign(INF.slice(), { shape: { ...INF.shape, REST: R } }));
};
const T = posed(-1), X = [posed(0), posed(1), posed(2)], REST = new Float32Array(N * 3);
let worst = 0;
for (let v = 0; v < N; v++) {
  const L = [0, 1, 2].map((c) => [0, 1, 2].map((r) => X[c][3 * v + r] - T[3 * v + r]));     // L[c] = column c
  const t = [0, 1, 2].map((r) => T[3 * v + r] - (L[0][r] * REST0[3 * v] + L[1][r] * REST0[3 * v + 1] + L[2][r] * REST0[3 * v + 2]));
  const b = [0, 1, 2].map((r) => W[3 * v + r] - t[r]);
  const det = (a, b2, c) => a[0] * (b2[1] * c[2] - b2[2] * c[1]) - b2[0] * (a[1] * c[2] - a[2] * c[1]) + c[0] * (a[1] * b2[2] - a[2] * b2[1]);
  const d = det(L[0], L[1], L[2]);
  for (let c = 0; c < 3; c++) { const cols = L.map((col, i) => (i === c ? b : col)); REST[3 * v + c] = det(cols[0], cols[1], cols[2]) / d; }
}
// check: posing the new rest gives the wrapped surface back
const back = poseBody(F0, {}, undefined, Object.assign(INF.slice(), { shape: { ...INF.shape, REST } }));
for (let i = 0; i < back.length; i++) worst = Math.max(worst, Math.abs(back[i] - W[i]));
const moved = []; for (let v = 0; v < N; v++) moved.push(Math.hypot(W[3 * v] - M[3 * v], W[3 * v + 1] - M[3 * v + 1], W[3 * v + 2] - M[3 * v + 2]));
moved.sort((a, b) => a - b);
console.error(`scan scaled ${k.toFixed(3)}; ${missed} vertices found no scan vertex within ${REACH} cm in the last round; moved median ${moved[N >> 1].toFixed(2)} cm, 95% ${moved[Math.floor(N * 0.95)].toFixed(2)}, max ${moved[N - 1].toFixed(2)}; posed back within ${worst.toExponential(1)} cm`);
// write: quantised as body.mjs's positions are
const lo = [0, 1, 2].map((c) => { let m = 1e9; for (let v = 0; v < N; v++) m = Math.min(m, REST[3 * v + c]); return m; });
const hi = [0, 1, 2].map((c) => { let m = -1e9; for (let v = 0; v < N; v++) m = Math.max(m, REST[3 * v + c]); return m; });
const step = lo.map((l, c) => (hi[c] - l) / 65535), q = new Uint16Array(N * 3);
for (let v = 0; v < N; v++) for (let c = 0; c < 3; c++) q[3 * v + c] = Math.round((REST[3 * v + c] - lo[c]) / step[c]);
const r2 = (x) => Math.round(x * 100) / 100;
console.log("// Generated by tools/wrap-scan.mjs from BodyParts3D's skin (FMA7163), thinned by tools/thin-skin.py. Do not edit: re-run it.");
console.log("// BodyParts3D, Copyright(C) 2010-2011 The Database Center for Life Science licensed under CC Attribution-Share Alike 2.1 Japan;");
console.log("// this file is a derivative, shared under the same licence (https://creativecommons.org/licenses/by-sa/2.1/jp/).");
console.log("// Rest positions for body.mjs's vertices that the athletic shape's fit carries onto the scanned man's skin, standing.");
console.log("export const SCAN_SHAPE = " + JSON.stringify({ fitOf: "athletic", lo: lo.map(r2), step: step.map((s) => Math.round(s * 1e8) / 1e8), pos: Buffer.from(q.buffer).toString("base64") }) + ";");
