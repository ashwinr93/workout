// The scan man's legs, options (staging, design/scan-legs-<option>; options/scan-legs.html): the default man's (A's) leg
// shape put on the scan man (B), as keep-shoulder.mjs puts A's shoulder on him: for each vertex in the region, where A
// stands in the neutral pose is blended with where B stands by r (1 = all A), and B's rest place is re-solved so that,
// standing, it lies there (B's own weights kept; the pose is affine in the rest place for fixed weights). Writes pos in
// <scan tree>'s person-body-fittedLean.mjs (whole mesh) and body.mjs (reduced, the checks'), and r per whole-mesh vertex
// to [r.json] (for fade-normals.py).
// The region, from B's weights: r = smoothstep(L0, L1, the thigh and shin's share), so it fades out where the hip and
// buttock's weights take over (under the shorts) and where the foot's do (in the shoe: his feet, the shoes and their
// contacts stay his); (KY) only below the knee joint + KY[1] cm, fading in from KY[0]
// (the knee and calf, B's own thigh kept); spread ROUNDS times over the mesh (mean with the neighbours); times amount.
// When a rest place leaves the file's quantizing box the box is widened.
//   node keep-legs.mjs <scan tree> <default tree> '{"L":[0.5,0.95],"rounds":4,"amount":1}' [r.json]
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
const [bArg, aArg, optArg, rOut] = process.argv.slice(2);
const OPT = { L: [0.5, 0.95], rounds: 2, amount: 1, ...JSON.parse(optArg || "{}") };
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
const names = B.BM.influences, KNEE = ["R", "L"].map((sd) => B.S.shapeBones(shape)["lowerleg01." + sd][0]);
function region(N, INF, WT, tri, REST) {
  const LEG = new Set(["femurR", "femurL", "tibiaR", "tibiaL"].map((n) => names.indexOf(n)));
  let r = new Float32Array(N);
  for (let v = 0; v < N; v++) {
    let l = 0; for (let k = 0; k < 4; k++) if (LEG.has(INF[4 * v + k])) l += WT[4 * v + k] / 255;
    r[v] = ss(OPT.L[0], OPT.L[1], l);
    // KY: only below the knee joint + KY[1] cm, fading in from KY[0] (rest heights): the knee and the calf, not the thigh
    if (OPT.KY) { const K = KNEE[REST[3 * v + 2] > 0 ? 0 : 1]; r[v] *= 1 - ss(K[1] + OPT.KY[0], K[1] + OPT.KY[1], REST[3 * v + 1]); }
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
    want.push(...w);
    const d = Math.hypot(...[0, 1, 2].map((k) => w[k] - WB[3 * v + k])); far = Math.max(far, d); moved++;
  }
  const res = resolveRest(meshB, Float32Array.from(want), idxs, poseB);
  let ar = null, sel = [];
  if (meshB.ALT && D.alt && meshB.ALT.idx.some((v) => r[v] > 0.002)) {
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
