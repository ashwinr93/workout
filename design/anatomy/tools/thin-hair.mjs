// Route B stage 3a: the picked man's hair pulled in towards his scalp (the owner's pick F, 2026-12-04; shown first as the
// &hair=thin preview, options/scan-previews.html). His skull is broad and our hair sat about 1.7 cm off it at the sides
// (options/scan-proportions.html), so the head read as a helmet. Each hair point moves towards the nearest point of his
// skin (the whole mesh, both in MakeHuman's rest pose): its gap above GAP is cut to KEEP of itself, so the hair stays one
// layer over the scalp, never through it; its texture coordinates, triangles and bone weights are the head's hair's own.
// The tree's head file is rewritten with the thinned hair in place of its own (options/build-scan.sh runs this once on a
// fresh build; a head already thinned is refused, so the hair is never pulled in twice).
//   node design/anatomy/tools/thin-hair.mjs <tree, e.g. a build's design/anatomy>   (rewrites <tree>/person-head-fittedLean.mjs; ~1 s)
import path from "node:path";
import { readFileSync, writeFileSync } from "node:fs";
const dir = path.resolve(process.argv[2] || "design/anatomy");
const KEEP = 0.4, GAP = 0.2;                               // the gap kept, and the gap left as it is (cm) [m]
const file = path.join(dir, "person-head-fittedLean.mjs"), MARK = "// The hair pulled in towards the skin by tools/thin-hair.mjs";
const text = readFileSync(file, "utf8"); if (text.includes(MARK)) throw new Error(file + ": its hair is already thinned");
const { unpackMesh } = await import(dir + "/person.mjs");
const { PERSON_HEAD } = await import(file);
const { PERSON_BODY } = await import(dir + "/person-body-fittedLean.mjs");
const B = unpackMesh(PERSON_BODY.body), D = PERSON_HEAD.pieces.hair, H = unpackMesh(D);
const P = (M, v) => [M.REST[3 * v], M.REST[3 * v + 1], M.REST[3 * v + 2]];
let ymin = Infinity; for (let v = 0; v < H.N; v++) ymin = Math.min(ymin, H.REST[3 * v + 1]);
const tris = []; for (let t = 0; t < B.iv.length; t += 3) if (B.REST[3 * B.iv[t] + 1] > ymin - 6) tris.push([P(B, B.iv[t]), P(B, B.iv[t + 1]), P(B, B.iv[t + 2])]);
// the point of triangle abc nearest p (Ericson, Real-Time Collision Detection, 5.1.5)
function closest(p, a, b, c) {
  const s = (x, y) => [x[0] - y[0], x[1] - y[1], x[2] - y[2]], d = (x, y) => x[0] * y[0] + x[1] * y[1] + x[2] * y[2], ad = (x, y, k) => [x[0] + y[0] * k, x[1] + y[1] * k, x[2] + y[2] * k];
  const ab = s(b, a), ac = s(c, a), ap = s(p, a), d1 = d(ab, ap), d2 = d(ac, ap); if (d1 <= 0 && d2 <= 0) return a;
  const bp = s(p, b), d3 = d(ab, bp), d4 = d(ac, bp); if (d3 >= 0 && d4 <= d3) return b;
  const vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) return ad(a, ab, d1 / (d1 - d3));
  const cp = s(p, c), d5 = d(ab, cp), d6 = d(ac, cp); if (d6 >= 0 && d5 <= d6) return c;
  const vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) return ad(a, ac, d2 / (d2 - d6));
  const va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) return ad(b, s(c, b), (d4 - d3) / (d4 - d3 + (d5 - d6)));
  const den = 1 / (va + vb + vc); return ad(ad(a, ab, vb * den), ac, vc * den);
}
const out = new Float64Array(H.N * 3), before = [], after = [];
for (let v = 0; v < H.N; v++) {
  const p = P(H, v); let q = p, best = Infinity;
  for (const [a, b, c] of tris) { const r = closest(p, a, b, c), e = (p[0] - r[0]) ** 2 + (p[1] - r[1]) ** 2 + (p[2] - r[2]) ** 2; if (e < best) { best = e; q = r; } }
  const g = Math.sqrt(best), g2 = g > GAP ? GAP + KEEP * (g - GAP) : g, k = g > 0 ? g2 / g : 1;
  for (let i = 0; i < 3; i++) out[3 * v + i] = q[i] + k * (p[i] - q[i]);
  before.push(g); after.push(g2);
}
// packed as person.py packs a piece: 16-bit positions over the piece's own bounds
const lo = [0, 1, 2].map((i) => Math.min(...Array.from({ length: H.N }, (_, v) => out[3 * v + i])));
const hi = [0, 1, 2].map((i) => Math.max(...Array.from({ length: H.N }, (_, v) => out[3 * v + i])));
const step = lo.map((l, i) => (hi[i] - l) / 65535 || 1e-6), q16 = new Uint16Array(H.N * 3);
for (let j = 0; j < H.N * 3; j++) q16[j] = Math.round((out[j] - lo[j % 3]) / step[j % 3]);
const b64 = Buffer.from(q16.buffer).toString("base64");
const piece = { ...D, lo: lo.map((x) => +x.toFixed(4)), step: step.map((x) => +x.toPrecision(6)), pos: b64 };
const pct = (a, k) => a.slice().sort((x, y) => x - y)[Math.floor(k * (a.length - 1))].toFixed(2);
const comments = text.slice(0, text.indexOf("export const PERSON_HEAD = "));
if (!comments.startsWith("//")) throw new Error(file + ": PERSON_HEAD not found");
writeFileSync(file, `${comments}${MARK}: its gap over ${GAP} cm cut to ${KEEP} of itself.
export const PERSON_HEAD = ${JSON.stringify({ ...PERSON_HEAD, pieces: { ...PERSON_HEAD.pieces, hair: piece } })};
`);
console.log(`thin hair: ${H.N} points, gap to the skin p50/p90/max ${pct(before, 0.5)}/${pct(before, 0.9)}/${pct(before, 1)} -> ${pct(after, 0.5)}/${pct(after, 0.9)}/${pct(after, 1)} cm; rewrote ${file}`);
