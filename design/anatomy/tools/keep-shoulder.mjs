// The scan man's bent shoulder, options O4, O6, O7 (staging, design/scan-shoulder-o4|o6|o7; options/scan-shoulder.html): the
// default man's (A's) shoulder and upper arm put on the scan man (B), as keep-hands.py keeps our hands on him: for each
// vertex in the region, where A stands in the neutral pose (posed on B's broader frame, so the arm sits on B's shoulder
// joint) is blended with where B stands by r (1 = all A), and B's rest place is re-solved so that, standing, it lies there
// (B's own weights kept; the pose is affine in the rest place for fixed weights); C's second weighting ("alt") is
// re-solved to the same places. Writes pos/alt in <scan tree>'s person-body-fittedLean.mjs (whole mesh) and body.mjs
// (reduced, the checks'), and r per whole-mesh vertex to [r.json] (for fade-normals.py).
// The region, from B's weights: r = smoothstep(H0, H1, humerus share) * (1 - smoothstep(E0, E1, forearm share)),
// or (D) within D[0] cm of a shoulder joint (rest) fading out by D[1] (not the neck or head), or (U, wider) within U[0]
// cm fading out by U[1] over the top of the shoulder and the upper back beside it (not the chest in front of and below
// the joint, not where the neck's share passes NECK[0]..NECK[1]), spread ROUNDS times over the mesh (mean with the
// neighbours). O4: {"H":[0,0.15],"rounds":6,"D":[8,15]}; O6: the same with "U":[18,26]; O7: O6 with "BK":2,"BKX":[-4,1]
// (behind the joint A's shape taken 2 cm back with the trunk's weight share, since A's skin is fitted further forward over
// the back's muscles than B's; keeps the row's rhomboids and middle trapezius under the skin). Tried and not kept as
// options: UY/UB (the U region gated by height or off the back beside the spine), F/FX (forward over the front of the
// shoulder), FK/FKX (A's chest taken back in front). When a rest place leaves the file's quantizing box the box is widened.
//   node keep-shoulder.mjs <scan tree> <default tree> '{"H":[0.05,0.5],"E":[0.2,0.6],"rounds":2,"amount":1}' [r.json]
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
const [bArg, aArg, optArg, rOut] = process.argv.slice(2);
const OPT = { H: [0.05, 0.5], E: [0.2, 0.6], rounds: 2, amount: 1, ...JSON.parse(optArg || "{}") };
const bDir = resolve(bArg), aDir = resolve(aArg);
globalThis.window = globalThis;
const load = async (dir) => ({
  S: await import("file://" + dir + "/skin.mjs"), E: await import("file://" + dir + "/engine.mjs"), P: await import("file://" + dir + "/person.mjs"),
  PB: (await import("file://" + dir + "/person-body-fittedLean.mjs")).PERSON_BODY, BM: (await import("file://" + dir + "/body.mjs")).BODY_MESH,
});
const B = await load(bDir), A = await load(aDir), shape = "fittedLean";
const bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const b64 = (u) => Buffer.from(u.buffer, u.byteOffset, u.byteLength).toString("base64");
const ss = (e0, e1, x) => { const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
const frame = B.S.frameOf(shape), rp = { pelvis: { x: 0, y: 0 }, frame };
const FB = B.E.solve(rp), FA = A.E.solve(rp), infB = B.S.shapeInfluences(shape);
// A's influences with its shoulder blade's skin taken back by the frame, as B's fit does (skin.mjs fitInfluences)
const infA = A.S.shapeInfluences(shape).map((inf) => /^scapula[LR]$/.test(inf.name) ? { ...inf, A: { L: inf.A.L, t: [inf.A.t[0], inf.A.t[1], inf.A.t[2] - frame] } } : inf);
infA.shape = A.S.shapeInfluences(shape).shape;
const poseB = (mesh) => B.S.poseBody(FB, rp, undefined, infB, { mesh, blend: "linear" });
const poseA = (mesh) => A.S.poseBody(FA, rp, undefined, infA, { mesh, blend: "linear" });
const TRUNK = new Set(["thorax", "neck", "clavicleR", "clavicleL", "scapulaR", "scapulaL"].map((n) => B.BM.influences.indexOf(n))), names = B.BM.influences, GH = ["R", "L"].map((sd) => B.S.shapeBones(shape)["upperarm01." + sd][0]), NECK = new Set(["neck", "head"].map((n) => names.indexOf(n)));
function region(N, INF, WT, tri, REST) {
  const H = new Set(["humerusR", "humerusL"].map((n) => names.indexOf(n))), FA_ = new Set(["forearmR", "forearmL", "forearm2R", "forearm2L"].map((n) => names.indexOf(n)));
  let r = new Float32Array(N);
  for (let v = 0; v < N; v++) {
    let h = 0, f = 0; for (let k = 0; k < 4; k++) { const w = WT[4 * v + k] / 255; if (H.has(INF[4 * v + k])) h += w; if (FA_.has(INF[4 * v + k])) f += w; }
    r[v] = ss(OPT.H[0], OPT.H[1], h) * (1 - ss(OPT.E[0], OPT.E[1], f));
    // D: also everything within D[0] cm of a shoulder joint (rest), fading out by D[1], away from the neck and head
    if (OPT.D) {
      let nh = 0; for (let k = 0; k < 4; k++) if (NECK.has(INF[4 * v + k])) nh += WT[4 * v + k] / 255;
      for (const J of GH) { const d = Math.hypot(REST[3 * v] - J[0], REST[3 * v + 1] - J[1], REST[3 * v + 2] - J[2]); r[v] = Math.max(r[v], (1 - ss(OPT.D[0], OPT.D[1], d)) * (1 - ss(0.05, 0.4, nh)) * (1 - ss(OPT.E[0], OPT.E[1], f))); }
    }
    // U: wider, over the top of the shoulder, the trapezius and the shoulder blade near the arm: within U[0] cm of a
    // shoulder joint (rest), fading out by U[1], but not the chest (in front of the joint and below it; +x is forward,
    // +y up), nor the neck (its share NECK[0]..NECK[1]), nor the forearm
    if (OPT.U) {
      let nh = 0; for (let k = 0; k < 4; k++) if (NECK.has(INF[4 * v + k])) nh += WT[4 * v + k] / 255;
      const [x, y, z] = [REST[3 * v], REST[3 * v + 1], REST[3 * v + 2]], NK = OPT.NECK || [0.3, 0.7];
      for (const J of GH) {
        const d = Math.hypot(x - J[0], y - J[1], z - J[2]), chest = ss(J[0] + 1, J[0] + 5, x) * (1 - ss(J[1] - 6, J[1] - 1, y));
        // UY: only above J.y + UY[0] (fading in by UY[1]): the top of the shoulder, not the back over the rhomboids and middle trapezius
        // UB: also kept off the back within UB[0]..UB[1] cm of the midline below the joint
        const gy = OPT.UY ? ss(J[1] + OPT.UY[0], J[1] + OPT.UY[1], y) : 1;
        const gb = OPT.UB ? 1 - (1 - ss(OPT.UB[0], OPT.UB[1], Math.abs(z))) * (1 - ss(J[1] - 2, J[1] + 2, y)) * (1 - ss(J[0] - 6, J[0] - 2, x)) : 1;
        r[v] = Math.max(r[v], (1 - ss(OPT.U[0], OPT.U[1], d)) * (1 - chest) * (1 - ss(NK[0], NK[1], nh)) * (1 - ss(OPT.E[0], OPT.E[1], f)) * gy * gb);
      }
    }
    // F: forward, over the front of the shoulder and the chest's upper outer edge: within F[0] cm of a shoulder joint,
    // fading out by F[1], in front of the joint (x from J.x + FX[0], all from FX[1]), not the neck, head or forearm
    if (OPT.F) {
      let nh = 0; for (let k = 0; k < 4; k++) if (NECK.has(INF[4 * v + k])) nh += WT[4 * v + k] / 255;
      const [x, y, z] = [REST[3 * v], REST[3 * v + 1], REST[3 * v + 2]], FX = OPT.FX || [-1, 3];
      for (const J of GH) {
        const d = Math.hypot(x - J[0], y - J[1], z - J[2]);
        r[v] = Math.max(r[v], (1 - ss(OPT.F[0], OPT.F[1], d)) * ss(J[0] + FX[0], J[0] + FX[1], x) * (1 - ss(0.05, 0.4, nh)) * (1 - ss(OPT.E[0], OPT.E[1], f)));
      }
    }
  }
  const nb = Array.from({ length: N }, () => new Set());
  for (let t = 0; t < tri.length; t += 3) for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) if (a !== b) nb[tri[t + a]].add(tri[t + b]);
  for (let k = 0; k < OPT.rounds; k++) {
    const s = new Float32Array(N);
    for (let v = 0; v < N; v++) { let m = r[v], c = 1; for (const u of nb[v]) { m += r[u]; c++; } s[v] = m / c; }
    r = s;
  }
  for (let v = 0; v < N; v++) r[v] *= OPT.amount;
  return r;
}
// the rest places that put each vertex with r > 0 at its wanted standing place (one Jacobian step: exact, affine)
function resolveRest(mesh, want, idxs, pose) {
  const n = idxs.length, P = new Float32Array(n * 12), I4 = new Uint8Array(n * 16), W4 = new Uint8Array(n * 16);
  idxs.forEach((v, i) => { for (let j = 0; j < 4; j++) { for (let k = 0; k < 3; k++) P[12 * i + 3 * j + k] = mesh.REST[3 * v + k] + (j >= 1 && k === j - 1 ? 1 : 0); for (let k = 0; k < 4; k++) { I4[16 * i + 4 * j + k] = mesh.INF[4 * v + k]; W4[16 * i + 4 * j + k] = mesh.WT[4 * v + k]; } } });
  const Q = pose({ N: n * 4, REST: P, INF: I4, WT: W4 }), out = new Float32Array(mesh.REST);
  let most = 0;
  idxs.forEach((v, i) => {
    const at = (j) => [0, 1, 2].map((k) => Q[12 * i + 3 * j + k]), q0 = at(0), Jc = [1, 2, 3].map((j) => at(j).map((x, k) => x - q0[k]));
    const M = [0, 1, 2].map((r) => [Jc[0][r], Jc[1][r], Jc[2][r]]), b = [0, 1, 2].map((k) => want[3 * i + k] - q0[k]);
    const det = (X) => X[0][0] * (X[1][1] * X[2][2] - X[1][2] * X[2][1]) - X[0][1] * (X[1][0] * X[2][2] - X[1][2] * X[2][0]) + X[0][2] * (X[1][0] * X[2][1] - X[1][1] * X[2][0]);
    const d0 = det(M), x = [0, 1, 2].map((c) => det(M.map((row, r) => row.map((e, cc) => (cc === c ? b[r] : e)))) / d0);
    for (let k = 0; k < 3; k++) out[3 * v + k] = mesh.REST[3 * v + k] + x[k];
    most = Math.max(most, Math.hypot(...x));
  });
  return { REST: out, most };
}
// the quantizing box widened (never narrowed) to hold every rest place, both weightings: { lo, step } as D's
const boxOf = (D, ...Ps) => { const lo = D.lo.slice(), hi = D.lo.map((l, k) => l + 65535 * D.step[k]); for (const P of Ps) for (let i = 0; i < P.length; i++) { const k = i % 3; if (P[i] < lo[k] - D.step[k] / 2) lo[k] = P[i]; if (P[i] > hi[k] + D.step[k] / 2) hi[k] = P[i]; } const same = lo.every((l, k) => l === D.lo[k]) && hi.every((h, k) => h === D.lo[k] + 65535 * D.step[k]); return same ? { lo: D.lo, step: D.step, same } : { lo: lo.map((x) => Math.floor(x * 1000) / 1000), step: lo.map((l, k) => Math.ceil((hi[k] + 0.001 - Math.floor(l * 1000) / 1000) / 65535 * 1e9) / 1e9), same }; };
const quant = (P, D) => { const q = new Uint16Array(P.length); for (let i = 0; i < P.length; i++) { const x = Math.round((P[i] - D.lo[i % 3]) / D.step[i % 3]); if (x < 0 || x > 65535) throw new Error("rest place out of range"); q[i] = x; } return q; };
function apply(meshB, meshA, tri, D, label) {
  if (meshB.N !== meshA.N) throw new Error(label + ": the two meshes differ");
  const r = region(meshB.N, meshB.INF, meshB.WT, tri, meshB.REST), WB = poseB(meshB), WA = poseA(meshA);
  const idxs = [], want = [];
  let moved = 0, far = 0;
  for (let v = 0; v < meshB.N; v++) if (r[v] > 0.002) {
    idxs.push(v); const w = [0, 1, 2].map((k) => WB[3 * v + k] + r[v] * (WA[3 * v + k] - WB[3 * v + k]));
    // BK: A's trunk skin stands BK cm further forward over its bones than B's (FIT_DEPTH: A's chest 2 cm forward, the body
    // 1 cm back); behind the shoulder joint, A's shape is taken that much back with the trunk's share, so the back's
    // muscles (B's bones) stay under it
    if (OPT.BK) {
      let ts = 0; for (let k = 0; k < 4; k++) if (TRUNK.has(meshB.INF[4 * v + k])) ts += meshB.WT[4 * v + k] / 255;
      const J = GH[meshB.REST[3 * v + 2] > 0 ? 0 : 1], gbk = 1 - ss(J[0] + OPT.BKX[0], J[0] + OPT.BKX[1], meshB.REST[3 * v]);
      w[0] -= r[v] * OPT.BK * ts * gbk;
    }
    // FK: likewise in front: A's chest stands further forward over its bones than B's, so A's shape is taken FK cm back
    // there with the trunk's share (fading in from FKX[0] to FKX[1] cm in front of the joint)
    if (OPT.FK) {
      let ts = 0; for (let k = 0; k < 4; k++) if (TRUNK.has(meshB.INF[4 * v + k])) ts += meshB.WT[4 * v + k] / 255;
      const J = GH[meshB.REST[3 * v + 2] > 0 ? 0 : 1], FKX = OPT.FKX || [0, 4], gf = ss(J[0] + FKX[0], J[0] + FKX[1], meshB.REST[3 * v]);
      w[0] -= r[v] * OPT.FK * ts * gf;
    }
    want.push(...w);
    const d = Math.hypot(...[0, 1, 2].map((k) => w[k] - WB[3 * v + k])); far = Math.max(far, d); moved++;
  }
  const res = resolveRest(meshB, Float32Array.from(want), idxs, poseB);
  let ar = null, sel = [];
  if (meshB.ALT && D.alt) {
    const al = meshB.ALT, at = new Map(idxs.map((v, i) => [v, i])), w2 = [];
    for (let i = 0; i < al.N; i++) { const j = at.get(al.idx[i]); if (j === undefined) continue; sel.push(i); w2.push(want[3 * j], want[3 * j + 1], want[3 * j + 2]); }
    ar = resolveRest({ N: al.N, REST: al.REST, INF: al.INF, WT: al.WT }, Float32Array.from(w2), sel, poseB);
  }
  const box = boxOf(D, res.REST, ...(ar ? [ar.REST] : []));
  if (!box.same) console.log(label, "box widened: lo", JSON.stringify(D.lo), "->", JSON.stringify(box.lo));
  const q = quant(res.REST, box);
  // the second weighting (C): its own rest places re-solved to the same wanted places with its own weights
  let altOut = null;
  if (ar) { altOut = { ...D.alt, pos: b64(quant(ar.REST, box)) }; console.log(label, "alt re-solved", sel.length, "of", meshB.ALT.N, "max rest move", ar.most.toFixed(2)); }
  console.log(label, "region", moved, "vertices; standing place moved up to", far.toFixed(2), "cm; rest moved up to", res.most.toFixed(2));
  return { pos: b64(q), alt: altOut, r, box };
}
// whole mesh
const MB = B.P.unpackMesh(B.PB.body), MA = A.P.unpackMesh(A.PB.body);
for (let i = 0; i < MB.INF.length; i++) if (MB.INF[i] !== MA.INF[i] || MB.WT[i] !== MA.WT[i]) throw new Error("whole mesh: the weights differ at " + i);
const W = apply(MB, MA, MB.iv, B.PB.body, "whole");
// reduced mesh (the checks')
const DB = B.BM.shapes[shape], DA = A.BM.shapes[shape];
const RB = { N: B.BM.vertices, REST: B.S.shapeRest(shape), INF: bytes(B.BM.inf), WT: bytes(B.BM.wt), ALT: B.S.shapeInfluences(shape).shape.ALT };
const RA = { N: A.BM.vertices, REST: A.S.shapeRest(shape), INF: bytes(A.BM.inf), WT: bytes(A.BM.wt) };
const Rr = apply(RB, RA, B.S.BODY_INDEX, DB, "reduced");
let s = readFileSync(bDir + "/person-body-fittedLean.mjs", "utf8");
// the box and rest places, replaced together: from the "lo" just before the old pos to the end of the old pos
const repBox = (s, pos, box, newPos, what) => { const at = `"pos":"${pos}"`, i = s.indexOf(at); if (i < 0 || s.indexOf(at, i + 1) >= 0) throw new Error(what + " not found once"); const j = s.lastIndexOf('"lo":', i); if (!/^"lo":\[[^\]]*\],"step":\[[^\]]*\],$/.test(s.slice(j, i))) throw new Error(what + ": no box before it"); return s.slice(0, j) + `"lo":${JSON.stringify(box.lo)},"step":${JSON.stringify(box.step)},"pos":"${newPos}"` + s.slice(i + at.length); };
const rep = (s, from, to, what) => { if (s.split(from).length !== 2) throw new Error(what + " not found once"); return s.replace(from, to); };
s = W.box.same ? rep(s, `"pos":"${B.PB.body.pos}"`, `"pos":"${W.pos}"`, "whole pos") : repBox(s, B.PB.body.pos, W.box, W.pos, "whole pos");
if (W.alt) s = rep(s, `"alt":${JSON.stringify(B.PB.body.alt)}`, `"alt":${JSON.stringify(W.alt)}`, "whole alt");
writeFileSync(bDir + "/person-body-fittedLean.mjs", s);
s = readFileSync(bDir + "/body.mjs", "utf8");
s = Rr.box.same ? rep(s, `"pos":"${DB.pos}"`, `"pos":"${Rr.pos}"`, "reduced pos") : repBox(s, DB.pos, Rr.box, Rr.pos, "reduced pos");
if (Rr.alt) s = rep(s, `"alt":${JSON.stringify(DB.alt)}`, `"alt":${JSON.stringify(Rr.alt)}`, "reduced alt");
writeFileSync(bDir + "/body.mjs", s);
if (rOut) writeFileSync(rOut, JSON.stringify({ whole: Array.from(W.r, (x) => +x.toFixed(4)) }));
console.log(JSON.stringify({ opt: OPT, frame: +frame.toFixed(3) }));
