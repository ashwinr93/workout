// The scan man's bent upper arm (design/muscle-visuals.md, step 3; options/scan-arm.html): with his arm brought forward
// (the goblet squat's bottom), the skin behind his shoulder and at the back of his armpit went with the upper arm, as
// MakeHuman's weights have it, and on his broad back that skin is a large mass: it rolled down and forward with the arm
// into one slab with his side, with a crease under it (its edges stretched up to 8.2x; the default body's 3.4x). Here
// that skin is weighted to the shoulder blade instead, by AMOUNT (1: all of its upper-arm weight; 0.5: half), and its
// rest place moved so that, standing, it lies exactly where it did: only the moving arm differs. Moving weight alone,
// without the rest place, left it out where MakeHuman's A pose holds it (the arms raised), so his armpits flared like a
// lat spread whenever his arms were down.
// Which skin (MakeHuman's rest pose, about each upper arm's own axis, shoulder joint to elbow, length L):
//   behind the shoulder joint by BACK cm (0 to full), further than R cm from the arm's axis (beyond the arm's own
//   flesh), between T of L along it (from above the joint to the armpit): smooth steps between each pair. Further down
//   the arm (T to 0.8) the skin that lies along the back of his hanging arm stayed behind when the arm came forward and
//   hung under it as a pouch; less far (0.3) left most of the mass rolling with the arm (tried, 2026-12-05).
// Rewrites <tree>/body.mjs (the fittedLean shape gets its own "inf"/"wt" and its "pos" moved; skin.mjs reads them) and
// <tree>/person-body-fittedLean.mjs (its inf, wt, pos); every other shape is untouched. A second run refuses.
//   node design/anatomy/tools/armpit-weights.mjs <tree, e.g. a build's design/anatomy> <amount 0-1> [{"R":[..],"BACK":[..],"T":[..]}]
// Then re-solve the tree's floor press (node design/anatomy/tools/floor-fit.mjs <tree>, into its skin.mjs FLOOR_FIT): the
// skin that rested his upper arms on the floor (the back of the shoulder) moves with the shoulder blade afterwards
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
const [arg, amt, field] = process.argv.slice(2), AMOUNT = +amt, dir = arg && resolve(arg);
if (!arg || !(AMOUNT > 0 && AMOUNT <= 1)) throw new Error("usage: armpit-weights.mjs <tree> <amount 0-1>");
const { R, BACK, T } = { R: [5, 7.5], BACK: [1, 4], T: [-0.5, -0.3, 0.35, 0.55], ...JSON.parse(field || "{}") };   // a third argument (JSON) tries other edges
globalThis.window = globalThis;
const S = await import("file://" + dir + "/skin.mjs");
const { solve } = await import("file://" + dir + "/engine.mjs");
const { unpackMesh } = await import("file://" + dir + "/person.mjs");
const { PERSON_BODY } = await import("file://" + dir + "/person-body-fittedLean.mjs");
const { BODY_MESH } = await import("file://" + dir + "/body.mjs");
const shape = "fittedLean", D = BODY_MESH.shapes[shape];
if (D.inf || D.wt) throw new Error(dir + "/body.mjs: " + shape + " already has its own weights (a second run)");
if (!readFileSync(dir + "/skin.mjs", "utf8").includes("D.inf ? bytes(D.inf) : INF")) throw new Error(dir + "/skin.mjs reads no shape's own weights");
const names = BODY_MESH.influences, ix = (n) => names.indexOf(n), bones = S.shapeBones(shape);
const ss = (e0, e1, x) => { const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
const bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const b64 = (u) => Buffer.from(u.buffer, u.byteOffset, u.byteLength).toString("base64");
const fr = S.frameOf(shape), rp = { pelvis: { x: 0, y: 0 }, frame: fr }, F0 = solve(rp), inf = S.shapeInfluences(shape);
const pose = (P, I4, W4) => S.poseBody(F0, rp, undefined, inf, { mesh: { N: P.length / 3, REST: P, INF: I4, WT: W4 }, blend: "linear" });
// new weights, then each changed vertex's rest place solved so that its standing place is unchanged (the pose is affine
// in the rest place for fixed weights: one step with its Jacobian)
function reweight(REST, INF, WT, N) {
  const I0 = INF.slice(), W0 = WT.slice(), changed = [];
  for (const side of ["R", "L"]) {
    const J = bones["upperarm01." + side][0], E = bones["lowerarm01." + side][0];
    const ax = [E[0] - J[0], E[1] - J[1], E[2] - J[2]], L = Math.hypot(...ax), u = ax.map((x) => x / L);
    const H = ix("humerus" + side), SC = ix("scapula" + side);
    for (let v = 0; v < N; v++) {
      let h = 0; for (let k = 0; k < 4; k++) if (INF[4 * v + k] === H) h += WT[4 * v + k] / 255;
      if (!h) continue;
      const p = [REST[3 * v] - J[0], REST[3 * v + 1] - J[1], REST[3 * v + 2] - J[2]], d = p[0] * u[0] + p[1] * u[1] + p[2] * u[2];
      const r = Math.hypot(p[0] - d * u[0], p[1] - d * u[1], p[2] - d * u[2]), t = d / L;
      const f = AMOUNT * ss(R[0], R[1], r) * ss(BACK[0], BACK[1], -p[0]) * ss(T[0], T[1], t) * (1 - ss(T[2], T[3], t));
      if (f < 0.01) continue;
      const m = new Map(); for (let k = 0; k < 4; k++) if (WT[4 * v + k]) m.set(INF[4 * v + k], (m.get(INF[4 * v + k]) || 0) + WT[4 * v + k] / 255);
      m.set(H, h * (1 - f)); m.set(SC, (m.get(SC) || 0) + h * f);
      const top = [...m].filter((x) => x[1] > 0).sort((x, y) => y[1] - x[1]).slice(0, 4), sum = top.reduce((q, x) => q + x[1], 0);
      const q = top.map((x) => Math.round(x[1] / sum * 255)); q[0] += 255 - q.reduce((x, y) => x + y, 0);
      for (let k = 0; k < 4; k++) { INF[4 * v + k] = top[k] ? top[k][0] : 0; WT[4 * v + k] = top[k] ? q[k] : 0; }
      changed.push(v);
    }
  }
  const n = changed.length, P = new Float32Array(n * 15), I4 = new Uint8Array(n * 20), W4 = new Uint8Array(n * 20);
  changed.forEach((v, i) => {
    for (let j = 0; j < 5; j++) {
      for (let k = 0; k < 3; k++) P[15 * i + 3 * j + k] = REST[3 * v + k] + (j >= 1 && j <= 3 && k === j - 1 ? 1 : 0);
      const [Is, Ws] = j === 4 ? [I0, W0] : [INF, WT];
      for (let k = 0; k < 4; k++) { I4[20 * i + 4 * j + k] = Is[4 * v + k]; W4[20 * i + 4 * j + k] = Ws[4 * v + k]; }
    }
  });
  const Q = pose(P, I4, W4), out = new Float32Array(REST);
  let most = 0;
  changed.forEach((v, i) => {
    const at = (j) => [0, 1, 2].map((k) => Q[15 * i + 3 * j + k]), q0 = at(0), want = at(4), Jc = [1, 2, 3].map((j) => at(j).map((x, k) => x - q0[k]));
    const A = [0, 1, 2].map((r) => [Jc[0][r], Jc[1][r], Jc[2][r]]), b = want.map((x, k) => x - q0[k]);
    const det = (M) => M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0]) + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]);
    const d0 = det(A), x = [0, 1, 2].map((c) => det(A.map((row, r) => row.map((e, cc) => (cc === c ? b[r] : e)))) / d0);   // Cramer
    for (let k = 0; k < 3; k++) out[3 * v + k] = REST[3 * v + k] + x[k];
    most = Math.max(most, Math.hypot(...x));
  });
  return { changed, REST: out, most };
}
const quant = (P, Dd) => { const q = new Uint16Array(P.length); for (let i = 0; i < P.length; i++) { const x = Math.round((P[i] - Dd.lo[i % 3]) / Dd.step[i % 3]); if (x < 0 || x > 65535) throw new Error("rest place out of range"); q[i] = x; } return q; };
// the check: standing places before and after (both meshes), after quantizing
function standing(REST0, I0, W0, Dd, res, I1, W1) {
  const q = quant(res.REST, Dd), R1 = new Float32Array(q.length); for (let i = 0; i < q.length; i++) R1[i] = Dd.lo[i % 3] + q[i] * Dd.step[i % 3];
  const a = pose(REST0, I0, W0), b = pose(R1, I1, W1); let worst = 0; for (let v = 0; v < a.length / 3; v++) worst = Math.max(worst, Math.hypot(a[3 * v] - b[3 * v], a[3 * v + 1] - b[3 * v + 1], a[3 * v + 2] - b[3 * v + 2]));
  return { q, worst };
}
const Rr = S.shapeRest(shape), Bi = bytes(BODY_MESH.inf), Bw = bytes(BODY_MESH.wt), Bi0 = Bi.slice(), Bw0 = Bw.slice();
const rr = reweight(Rr, Bi, Bw, BODY_MESH.vertices), sr = standing(Rr, Bi0, Bw0, D, rr, Bi, Bw);
const M = unpackMesh(PERSON_BODY.body), Mi0 = M.INF.slice(), Mw0 = M.WT.slice();
const rw = reweight(M.REST, M.INF, M.WT, M.N), sw = standing(M.REST, Mi0, Mw0, PERSON_BODY.body, rw, M.INF, M.WT);
let s = readFileSync(dir + "/body.mjs", "utf8"), at = `"pos":"${D.pos}"`;
if (s.split(at).length !== 2) throw new Error("body.mjs: " + shape + "'s pos not found once");
s = s.replace(at, `"inf":"${b64(Bi)}","wt":"${b64(Bw)}","pos":"${b64(sr.q)}"`);
writeFileSync(dir + "/body.mjs", s);
s = readFileSync(dir + "/person-body-fittedLean.mjs", "utf8");
for (const [k, old, nu] of [["inf", PERSON_BODY.body.inf, b64(M.INF)], ["wt", PERSON_BODY.body.wt, b64(M.WT)], ["pos", PERSON_BODY.body.pos, b64(sw.q)]]) {
  at = `"${k}":"${old}"`; if (s.split(at).length !== 2) throw new Error("person-body-fittedLean.mjs: " + k + " not found once"); s = s.replace(at, `"${k}":"${nu}"`);
}
writeFileSync(dir + "/person-body-fittedLean.mjs", s);
console.log(JSON.stringify({ amount: AMOUNT, reduced: { changed: rr.changed.length, restMovedMax: +rr.most.toFixed(2), standingWorst: +sr.worst.toFixed(4) }, whole: { changed: rw.changed.length, restMovedMax: +rw.most.toFixed(2), standingWorst: +sw.worst.toFixed(4) } }));
