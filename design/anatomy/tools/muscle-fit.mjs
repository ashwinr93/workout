// Route B stage 3a, the refit: where the working muscles sit against the skin, per exercise, as the player poses them.
//   node design/anatomy/tools/muscle-fit.mjs <tree, e.g. design/anatomy or a build's design/anatomy> [shape, default fittedLean] [--json <file>]
// For each of the six exercises at the rep's start, middle and end (u 0, 0.5, 1), each working muscle (main and
// helping, on the sides the figure works) is posed (surface.mjs poseSurface) with the body (figure.mjs prepareFigure,
// the shape's own fit and frame, as check.mjs poses it), and every 4th vertex of its surface is tested against the
// skin (skin.mjs windingNumber; the reduced mesh, as check.mjs):
//   out: the share of its points outside the skin, and how far the farthest is from the nearest skin point (cm);
//   under: how deep its outer face lies: the 10th percentile, over its points inside, of the distance to the nearest
//          skin point (cm). A superficial muscle's outer face lies just under the skin (a few mm); a large number means
//          the muscle sits deep inside a broader body, a share out means it shows through a slimmer one.
// Printed per exercise and muscle, the worst moment; a summary line per muscle group at the end.
import path from "node:path";
import { writeFileSync } from "node:fs";
const args = process.argv.slice(2), jsonAt = args.indexOf("--json"), jsonFile = jsonAt >= 0 ? args.splice(jsonAt, 2)[1] : null;
const dir = path.resolve(args[0] || "design/anatomy"), shape = args[1] || "fittedLean";
globalThis.window = globalThis; await import("file://" + dir + "/../../library.js").catch(() => {});
const { solve } = await import(dir + "/engine.mjs");
const { EXERCISES } = await import(dir + "/exercises.mjs");
const { prepareFigure } = await import(dir + "/figure.mjs");
const { poseSurface } = await import(dir + "/surface.mjs");
const { workingOf } = await import(dir + "/real.mjs");
const { windingNumber, frameOf, BODY_SIZE } = await import(dir + "/skin.mjs");
const N = BODY_SIZE.vertices, fr = frameOf(shape), STEP = 4, MOMENTS = [0, 0.5, 1];
const near = (P, p) => { let d = 1e9; for (let q = 0; q < P.length; q += 3) { const a = P[q] - p[0], b = P[q + 1] - p[1], c = P[q + 2] - p[2], e = a * a + b * b + c * c; if (e < d) d = e; } return Math.sqrt(d); };
const pct = (a, q) => { if (!a.length) return NaN; const s = [...a].sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(q * s.length))]; };
const out = { tree: dir, shape, frame: fr, exercises: {} };
console.log(`Working muscles against the skin (${dir}, shape ${shape}, frame ${fr.toFixed(2)} cm): worst of u ${MOMENTS.join(", ")}`);
console.log("  exercise     muscle            side role   out%   out cm  under cm (p10)  [u]");
for (const ex0 of EXERCISES) {
  const ex = fr ? { ...ex0, pose: (u) => ({ ...ex0.pose(u), frame: fr }) } : ex0;
  const sc = prepareFigure(ex, { W: 450, H: 280, look: "form", k: 1, shape }), work = workingOf(ex0), rows = {};
  for (const u of MOMENTS) {
    const F = solve(ex.pose(u)), vb = sc.frame(u).body.vb, P = new Float32Array(N * 3);
    for (let v = 0; v < N; v++) for (let k = 0; k < 3; k++) P[3 * v + k] = vb[v * 10 + k];
    for (const m of work) for (const s of m.surfaces) {
      const S = poseSurface(F, s, m.side), id = `${m.key}|${s.name}|${m.side}`;
      let n = 0, o = 0, oMax = 0; const depth = [];
      for (let v = 0; v < S.length / 3; v += STEP) {
        const p = [S[3 * v], S[3 * v + 1], S[3 * v + 2]], d = near(P, p); n++;
        if (windingNumber(P, p) < 0.5) { o++; oMax = Math.max(oMax, d); } else depth.push(d);
      }
      const r = { key: m.key, name: s.name, side: m.side, role: m.role, u, out: o / n, outCm: oMax, under: pct(depth, 0.1) };
      const w = rows[id];
      if (!w) rows[id] = { ...r, uOut: u, uUnder: u };
      else { if (r.out > w.out) Object.assign(w, { out: r.out, outCm: r.outCm, uOut: u }); if (r.under > w.under) Object.assign(w, { under: r.under, uUnder: u }); }
    }
  }
  out.exercises[ex0.id] = Object.values(rows);
  for (const r of Object.values(rows)) console.log(`  ${ex0.id.padEnd(12)} ${r.key.padEnd(17)} ${r.side}    ${(r.role || "").padEnd(5)} ${(r.out * 100).toFixed(0).padStart(4)}   ${r.outCm.toFixed(1).padStart(5)}   ${r.under.toFixed(2).padStart(6)}  [${r.uOut}/${r.uUnder}]`);
}
if (jsonFile) writeFileSync(jsonFile, JSON.stringify(out, null, 1));
