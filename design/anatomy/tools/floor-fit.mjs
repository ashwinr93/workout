// The floor press's lying fit (exercises.mjs FLOOR_PRESS.fit, skin.mjs FLOOR_FIT), solved on a body's own posed skin, so it
// is never "found once" by hand again. Five numbers, five targets, each read as check.mjs reads it (its floor press block):
//   y, lean, neck  -> the flesh pressed under the buttocks, the upper back and the head at the top (FLOOR_PRESS.skin, the
//                     buttocks' and the back's the tree's own skin.mjs FLOOR_SKIN, the same share of its flesh on every body:
//                     the lowest skin of pelvis|femur, thorax|scapula, head|neck before it is pressed flat, at -that)
//   slope          -> the skin under each upper arm at the bottom pressed FLOOR_PRESS.skin.elbow
//   ankle          -> the knees bent FLOOR_PRESS.knee
// Newton's method on finite differences, from the tree's own fit. Then it prints what check.mjs will see: the lowest skin
// of each part, every bone above the floor at every moment, the low back's arch (the pressed skin), and each part's flesh
// (its lowest bone over its lowest skin) with the share pressed, beside the 48 (14)% measured under 30% of body weight (SOURCES.flesh).
//   node design/anatomy/tools/floor-fit.mjs [<tree, default design/anatomy>] [--measure] [--skin buttocks=2,back=1.5]
// (--skin: other targets than FLOOR_PRESS.skin, to compare; the printed shares pressed are what FLOOR_SKIN is set by)
// The tree's modules are loaded (a built tree such as a staging checkout's design/scan-body). It writes nothing: put the
// printed fit in that tree's skin.mjs FLOOR_FIT (the scan man's: options/build-scan.sh, with his FLOOR_SKIN).
import { pathToFileURL, fileURLToPath } from "url";
import { resolve } from "path";
const args = process.argv.slice(2), only = args.includes("--measure"), dir = resolve(args.find((a, i) => !a.startsWith("--") && args[i - 1] !== "--skin") || fileURLToPath(new URL("..", import.meta.url)));
const T = pathToFileURL(dir + "/").href, I = (m) => import(T + m);
const { solve, angles } = await I("engine.mjs"), { FLOOR_PRESS, floorPressOf } = await I("exercises.mjs"), { poseBody, shapeInfluences, frameOf } = await I("skin.mjs");
const { unpackMesh } = await I("person.mjs"), { BODY_MESH } = await I("body.mjs"), { PERSON_BODY } = await I("person-body-fittedLean.mjs"), { BONES3D } = await I("mesh.mjs"), { modelOfF } = await I("gl.mjs");
const fr = frameOf("fittedLean"), M = unpackMesh(PERSON_BODY.body), inf = shapeInfluences("fittedLean"), segOf = (v) => BODY_MESH.influences[M.INF[4 * v]];
const sk = args.indexOf("--skin"), S = { ...FLOOR_PRESS.skin, ...(sk >= 0 ? Object.fromEntries(args[sk + 1].split(",").map((kv) => kv.split("=")).map(([k, v]) => [k, +v])) : {}) };
const STEPS = 20, KEYS = ["y", "lean", "neck", "ankle", "slope"];
const lowest = (P, re) => { let y = Infinity; for (let v = 0; v < M.N; v++) if (re.test(segOf(v))) y = Math.min(y, P[3 * v + 1]); return y; };
const RE = { buttocks: /^(pelvis|femur)/, back: /^(thorax|scapula)/, head: /^(head|neck)/, R: /^humerusR/, L: /^humerusL/ };
const posing = (fit) => { const ex = floorPressOf(fit); return (u) => ({ ...ex.pose(u), frame: fr, rhythm: true }); };
const raw = (poseAt, u) => { const F = solve(poseAt(u)); return [F, poseBody(F, poseAt(u), undefined, inf, { mesh: M, unrested: true })]; };
// what the five numbers are fitted to: the lowest skin of each part (check.mjs: before it is pressed flat), and the knee
const measure = (fit) => {
  const poseAt = posing(fit), [Ft, Pt] = raw(poseAt, 1), [, Pb] = raw(poseAt, 0);
  return { buttocks: lowest(Pt, RE.buttocks), back: lowest(Pt, RE.back), head: lowest(Pt, RE.head), R: lowest(Pb, RE.R), L: lowest(Pb, RE.L), knee: angles(Ft, "R").knee };
};
const resid = (m) => [m.buttocks + S.buttocks, m.back + S.back, m.head + S.head, (m.R + m.L) / 2 + S.elbow, m.knee - FLOOR_PRESS.knee];
const f2 = (x) => x.toFixed(2);
let fit = { ...FLOOR_PRESS.fit };
console.log(`tree ${dir}\nits fit ${JSON.stringify(fit)}`);
const show = (m) => `buttocks ${f2(m.buttocks)}, back ${f2(m.back)}, head ${f2(m.head)} (targets -${S.buttocks}, -${S.back}, -${S.head}); upper arms ${f2(m.R)}/${f2(m.L)} (-${S.elbow}); knee ${m.knee.toFixed(2)} (${FLOOR_PRESS.knee})`;
let m = measure(fit); console.log("before: " + show(m));
if (!only) {
  const H = 0.02;
  for (let it = 0; it < 12; it++) {
    const r = resid(m); if (Math.max(...r.map(Math.abs)) < 0.005) break;
    const J = KEYS.map((k) => { const d = { ...fit, [k]: fit[k] + H }; return resid(measure(d)).map((v, i) => (v - r[i]) / H); });   // J[k][i]
    // solve sum_k J[k][i] dx_k = -r_i (Gaussian elimination, partial pivoting)
    const A = r.map((ri, i) => [...KEYS.map((_, k) => J[k][i]), -ri]), n = KEYS.length;
    for (let c = 0; c < n; c++) { let p = c; for (let q = c + 1; q < n; q++) if (Math.abs(A[q][c]) > Math.abs(A[p][c])) p = q; [A[c], A[p]] = [A[p], A[c]]; for (let q = c + 1; q < n; q++) { const k = A[q][c] / A[c][c]; for (let j = c; j <= n; j++) A[q][j] -= k * A[c][j]; } }
    const dx = new Array(n); for (let c = n - 1; c >= 0; c--) { let s = A[c][n]; for (let j = c + 1; j < n; j++) s -= A[c][j] * dx[j]; dx[c] = s / A[c][c]; }
    let step = 1, next, mn; const norm = (rr) => Math.hypot(...rr);
    do { next = Object.fromEntries(KEYS.map((k, i) => [k, fit[k] + step * dx[i]])); mn = measure(next); step /= 2; } while (norm(resid(mn)) > norm(r) && step > 1 / 64);
    fit = next; m = mn; console.log(`  step ${it + 1}: ${show(m)}`);
  }
  fit = Object.fromEntries(KEYS.map((k) => [k, Math.round(fit[k] * 100) / 100])); m = measure(fit);
  console.log(`after (rounded to 0.01): ${show(m)}\nFLOOR_FIT = ${JSON.stringify(fit).replace(/"/g, "").replace(/:/g, ": ").replace(/,/g, ", ").replace("{", "{ ").replace("}", " }")}`);
}
// what check.mjs will also read: every bone above the floor at every moment; the low back's arch on the pressed skin; the
// flesh under each part and the share of it pressed
{
  const poseAt = posing(fit), boneMin = {}, arches = [];
  for (let i = 0; i <= STEPS; i++) {
    const u = i / STEPS, F = solve(poseAt(u)), P = poseBody(F, poseAt(u), undefined, inf, { mesh: M });
    for (const b of BONES3D) for (const side of b.pair ? ["R", "L"] : ["R"]) { const Mm = modelOfF(F, b.seg, side), k = b.seg.replace(/[RL]$/, ""); for (let v = 0; v < b.pos.length; v += 3) boneMin[k] = Math.min(boneMin[k] ?? Infinity, Mm[1] * b.pos[v] + Mm[5] * b.pos[v + 1] + Mm[9] * b.pos[v + 2] + Mm[13]); }
    const bins = new Map(); for (let v = 0; v < M.N; v++) { const x = P[3 * v]; if (x < F.P.thorax[0] || x > F.P.lumbar[0] || Math.abs(P[3 * v + 2]) > 6 || P[3 * v + 1] > F.P.lumbar[1]) continue; const k = Math.floor((x - F.P.thorax[0]) / 2); bins.set(k, Math.min(bins.get(k) ?? Infinity, P[3 * v + 1])); }
    arches.push(Math.max(...bins.values()));
  }
  console.log(`bones' lowest over the rep: ${Object.entries(boneMin).filter(([k]) => /pelvis|thorax|head|scapula|humerus/.test(k)).map(([k, y]) => `${k} ${y.toFixed(2)}`).join(", ")} (check: all above 0)`);
  console.log(`low back's arch, the most at any moment: ${Math.max(...arches).toFixed(2)} cm (check: at most 1)`);
  const flesh = (P, F, re, bone) => { const s = lowest(P, re); return `${(boneMin[bone] - s).toFixed(2)} cm under the lowest skin, ${(-s).toFixed(2)} pressed (${((-s / (boneMin[bone] - s)) * 100).toFixed(0)}%)`; };
  const [Ft, Pt] = raw(poseAt, 1);
  console.log(`flesh at the top: buttocks ${flesh(Pt, Ft, RE.buttocks, "pelvis")}; upper back ${flesh(Pt, Ft, RE.back, "thorax")}; head ${flesh(Pt, Ft, RE.head, "head")} (each part's lowest bone over the rep against its lowest skin; SOURCES.flesh: 48 (14)%)`);
}
