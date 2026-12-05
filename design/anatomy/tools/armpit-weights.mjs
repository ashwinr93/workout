// The scan man's upper arm (design/muscle-visuals.md, step 3; options/scan-arm.html). With his arm brought forward (the
// goblet squat's hold), the skin behind his shoulder and at the back of his armpit went with the upper arm, as
// MakeHuman's weights have it, and on his broad back that skin is a large mass: it rolled down and forward with the arm
// into one slab with his side, with a crease under it (its edges stretched up to 8.2x; the default body's 3.4x). Weighted
// to the shoulder blade instead (by AMOUNT: 1 all of its upper-arm weight, 0.5 half), with its rest place moved so that,
// standing, it lies exactly where it did, the mass went; but with the arm pulled back (the row's top) that skin then
// stayed with the blade while the arm's flesh moved up and back past it: it sank up to 5.8 cm (all) / 2.3 cm (half) under
// where the arm's surface is, a dark notch with the back of the shoulder standing off as a lump (2026-12-05, the owner).
// So it is written as a second weighting of those vertices (skin.mjs unpackAlt), taken by how far the arm is brought
// forward of its shoulder blade: none of it at FROM degrees of flexion or less, all of it at TO or more.
// Which skin (MakeHuman's rest pose, about each upper arm's own axis, shoulder joint to elbow, length L):
//   behind the shoulder joint by BACK cm (0 to full), further than R cm from the arm's axis (beyond the arm's own
//   flesh), between T of L along it (from above the joint to the armpit): smooth steps between each pair. Further down
//   the arm (T to 0.8) the skin that lies along the back of his hanging arm stayed behind when the arm came forward and
//   hung under it as a pouch; less far (0.3) left most of the mass rolling with the arm (tried, 2026-12-05). The skin
//   that sank at the row's top is the same skin (T 0.2-0.42, 6-9 cm behind the arm's axis) as the mass's, so no field
//   tells them apart: the arm's direction does.
// Adds "alt" to the fittedLean shape in <tree>/body.mjs and to <tree>/person-body-fittedLean.mjs; every weight and rest
// place already there is untouched. A second run refuses.
//   node design/anatomy/tools/armpit-weights.mjs <tree, e.g. a build's design/anatomy> <amount 0-1> <from> <to> [<off a>,<off b> | -] [{"R":[..],"BACK":[..],"T":[..]}]
// (off: none of it again from b degrees on, fading from a)
// FROM above the floor press's bottom (19 degrees: its upper arms on the floor) leaves the floor press as it was, its
// FLOOR_FIT still right (tools/floor-fit.mjs re-solves it if not)
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
const [arg, amt, from, to, off, field] = process.argv.slice(2), AMOUNT = +amt, dir = arg && resolve(arg);
const RULE = { from: +from, to: +to, ...(off && off !== "-" ? { off: off.split(",").map(Number) } : {}) };
if (!arg || !(AMOUNT > 0 && AMOUNT <= 1) || !(RULE.to > RULE.from) || (RULE.off && !(RULE.off[0] >= RULE.to && RULE.off[1] > RULE.off[0]))) throw new Error("usage: armpit-weights.mjs <tree> <amount 0-1> <from> <to> [<off from>,<off to> | -]");
const { R, BACK, T } = { R: [5, 7.5], BACK: [1, 4], T: [-0.5, -0.3, 0.35, 0.55], ...JSON.parse(field || "{}") };   // a third argument (JSON) tries other edges
globalThis.window = globalThis;
const S = await import("file://" + dir + "/skin.mjs");
const { solve } = await import("file://" + dir + "/engine.mjs");
const { unpackMesh } = await import("file://" + dir + "/person.mjs");
const { PERSON_BODY } = await import("file://" + dir + "/person-body-fittedLean.mjs");
const { BODY_MESH } = await import("file://" + dir + "/body.mjs");
const shape = "fittedLean", D = BODY_MESH.shapes[shape];
if (D.alt) throw new Error(dir + "/body.mjs: " + shape + " already has a second weighting (a second run)");
if (!readFileSync(dir + "/skin.mjs", "utf8").includes("export function unpackAlt")) throw new Error(dir + "/skin.mjs reads no second weighting");
const names = BODY_MESH.influences, ix = (n) => names.indexOf(n), bones = S.shapeBones(shape);
const ss = (e0, e1, x) => { const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
const bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const b64 = (u) => Buffer.from(u.buffer, u.byteOffset, u.byteLength).toString("base64");
const fr = S.frameOf(shape), rp = { pelvis: { x: 0, y: 0 }, frame: fr }, F0 = solve(rp), inf = S.shapeInfluences(shape);
const pose = (P, I4, W4) => S.poseBody(F0, rp, undefined, inf, { mesh: { N: P.length / 3, REST: P, INF: I4, WT: W4 }, blend: "linear" });
// new weights, then each changed vertex's rest place solved so that its standing place is unchanged (the pose is affine
// in the rest place for fixed weights: one step with its Jacobian)
function reweight(REST, INF, WT, N) {
  const I0 = INF.slice(), W0 = WT.slice(), changed = [], sideOf = new Map();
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
      changed.push(v); sideOf.set(v, side === "L" ? 1 : 0);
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
  return { changed, sideOf, REST: out, most };
}
const quant = (P, Dd) => { const q = new Uint16Array(P.length); for (let i = 0; i < P.length; i++) { const x = Math.round((P[i] - Dd.lo[i % 3]) / Dd.step[i % 3]); if (x < 0 || x > 65535) throw new Error("rest place out of range"); q[i] = x; } return q; };
// the second weighting of the changed vertices, and the check: their standing places by it (quantized) against the first's
function altOf(REST0, I0, W0, Dd, res, I1, W1) {
  const n = res.changed.length, idx = new Uint16Array(n), side = new Uint8Array(n), P = new Float32Array(n * 3), inf = new Uint8Array(n * 4), wt = new Uint8Array(n * 4);
  const Pa = new Float32Array(n * 3), ia = new Uint8Array(n * 4), wa = new Uint8Array(n * 4);
  res.changed.forEach((v, i) => {
    if (v > 65535) throw new Error("vertex index past 16 bits"); idx[i] = v; side[i] = res.sideOf.get(v);
    for (let k = 0; k < 3; k++) { P[3 * i + k] = res.REST[3 * v + k]; Pa[3 * i + k] = REST0[3 * v + k]; }
    for (let k = 0; k < 4; k++) { inf[4 * i + k] = I1[4 * v + k]; wt[4 * i + k] = W1[4 * v + k]; ia[4 * i + k] = I0[4 * v + k]; wa[4 * i + k] = W0[4 * v + k]; }
  });
  const q = quant(P, Dd), R1 = new Float32Array(q.length); for (let i = 0; i < q.length; i++) R1[i] = Dd.lo[i % 3] + q[i] * Dd.step[i % 3];
  const a = pose(Pa, ia, wa), b = pose(R1, inf, wt); let worst = 0; for (let i = 0; i < n; i++) worst = Math.max(worst, Math.hypot(a[3 * i] - b[3 * i], a[3 * i + 1] - b[3 * i + 1], a[3 * i + 2] - b[3 * i + 2]));
  return { alt: { idx: b64(idx), side: b64(side), inf: b64(inf), wt: b64(wt), pos: b64(q), rule: RULE }, worst, n };
}
const Rr = S.shapeRest(shape), Bi = bytes(BODY_MESH.inf), Bw = bytes(BODY_MESH.wt), Bi0 = Bi.slice(), Bw0 = Bw.slice();
const rr = reweight(Rr, Bi, Bw, BODY_MESH.vertices), ar = altOf(Rr, Bi0, Bw0, D, rr, Bi, Bw);
const M = unpackMesh(PERSON_BODY.body), Mi0 = M.INF.slice(), Mw0 = M.WT.slice();
const rw = reweight(M.REST, M.INF, M.WT, M.N), aw = altOf(M.REST, Mi0, Mw0, PERSON_BODY.body, rw, M.INF, M.WT);
let s = readFileSync(dir + "/body.mjs", "utf8"), at = `"pos":"${D.pos}"`;
if (s.split(at).length !== 2) throw new Error("body.mjs: " + shape + "'s pos not found once");
s = s.replace(at, `${at},"alt":${JSON.stringify(ar.alt)}`);
writeFileSync(dir + "/body.mjs", s);
s = readFileSync(dir + "/person-body-fittedLean.mjs", "utf8"); at = `"pos":"${PERSON_BODY.body.pos}"`;
if (s.split(at).length !== 2) throw new Error("person-body-fittedLean.mjs: pos not found once");
s = s.replace(at, `${at},"alt":${JSON.stringify(aw.alt)}`);
writeFileSync(dir + "/person-body-fittedLean.mjs", s);
console.log(JSON.stringify({ amount: AMOUNT, rule: RULE, reduced: { changed: ar.n, restMovedMax: +rr.most.toFixed(2), standingWorst: +ar.worst.toFixed(4) }, whole: { changed: aw.n, restMovedMax: +rw.most.toFixed(2), standingWorst: +aw.worst.toFixed(4) } }));
