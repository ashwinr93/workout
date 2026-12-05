// Step 5 of the whole-body plan: the finish. What he wears, made from his own mesh (MakeHuman's whole mesh, CC0), with
// nothing drawn by hand and nothing downloaded:
//   a garment is a region of the skin (a field over its vertices, positive inside, cut along its zero contour through the
//   triangles), moved out along the skin's rest normals by an offset, smoothed so it bridges the skin's folds as cloth
//   does (never nearer the skin than its offset), with a rim turned in at each open edge so a hem or a collar shows its
//   thickness; it takes the skin's own influences, so it is posed with the skin (poseBody), in the rest pose's relief
//   shorts  the shorts' region as painted since stage 6 (skin.mjs shortsField: from the waist to half way down the
//           thigh), close (a hem 1.25 cm off the thigh) or loose (2.35 cm, as gym shorts stand), less on the inside
//   shoes   the foot below a collar, a trainer's upper 0.7 cm off the skin with the toes bridged, and a sole: the bottom
//           2.8 cm, standing 0.5 cm proud of the upper and painted as the sole (gl.mjs: the shorts' slot as the sole's
//           field, its colour the second colour)
//   socks   a band of the leg above the collar, 0.12 cm off the skin
// Every number marked [m] is a choice about the clothes, not a measure of him. The shoe's figures are a typical trainer's
// (a sole 2 to 3 cm deep at the heel; an upper of a few millimetres of mesh and foam) [m].
import { bodyNormals } from "./skin.mjs";

export const FINISH = {
  shorts: {
    fitted: { base: 0.45, band: 0.25, bandH: 3.5, flare: 0.8, inner: 0.4, smooth: 10, rim: 0.3 },     // [m] the hem 1.25 cm off the thigh
    loose: { base: 0.55, band: 0.25, bandH: 3.5, flare: 1.8, inner: 0.35, smooth: 18, rim: 0.3 },     // [m] the hem 2.35 cm off, less inside
  },
  // tread: with spec.tread the sole's underside, its bottom 0.5 cm, keeps the upper's colour, so the pale shows only on the
  // sole's side wall (step 4's close, 2026-12-02: the foot on the bench showed its whole pale underside and read as a white shoe)
  shoes: { collar: [6.5, 9.0], upper: 0.7, sole: 2.8, proud: 0.5, smooth: 24, rim: 0.4, tread: 0.5 },      // [m] collar at the heel and at the instep
  socks: { above: 4.5, below: 1.0, off: 0.12, smooth: 2, rim: 0.08 },                          // [m]
  // the colours [m]: a pale trainer, and a dark one with a pale sole; white socks; the shorts keep stage 6's colour.
  // Step 3 (2026-12-01): the pale trainer on a charcoal sole (its line the shoe's edge), and a mid-grey sock
  colours: { pale: ["#c4c7cc", "#f4f3ef"], dark: ["#2a2c31", "#e9e6df"], paleDarkSole: ["#c9ccd1", "#3a3c41"], sock: "#ecebe7", socks: { grey: "#8e9298" } },
};

const unit = (x, y, z) => { const l = Math.hypot(x, y, z) || 1; return [x / l, y / l, z / l]; };
// two vertices' influences mixed (a's share 1 - t): the four strongest, their weights summing to 255
function mixInf(INF, WT, a, b, t) {
  const w = new Map();
  for (let k = 0; k < 4; k++) { const g = INF[4 * a + k]; w.set(g, (w.get(g) || 0) + WT[4 * a + k] * (1 - t)); }
  for (let k = 0; k < 4; k++) { const g = INF[4 * b + k]; w.set(g, (w.get(g) || 0) + WT[4 * b + k] * t); }
  const top = [...w.entries()].filter(([, x]) => x > 0).sort((p, q) => q[1] - p[1]).slice(0, 4), s = top.reduce((x, [, y]) => x + y, 0) || 1;
  const inf = [0, 0, 0, 0], wt = [0, 0, 0, 0]; let left = 255;
  top.forEach(([g, x], i) => { inf[i] = g; wt[i] = i === top.length - 1 ? left : Math.round((x / s) * 255); left -= wt[i]; });
  return [inf, wt];
}

// The garment: M the skin ({ N, REST, INF, WT, iv }), Nn its rest normals (unit), f its field (positive inside), off the
// offset (cm) per skin vertex, extra(p, n, v): a further move of the offset point (or null), paint(p) the second colour's
// field at a rest point (or null), smooth: iterations, rim: how far in the rim turns (cm from the skin)
function garment(M, Nn, f, off, { smooth = 0, rim = 0.2, extra = null, paint = null }) {
  const id = new Map(), base = [], P = [], NR = [], O = [], INF = [], WT = [], SRC = [];
  const add = (key, mk) => { let i = id.get(key); if (i === undefined) { i = base.length; id.set(key, i); base.push(key); mk(i); } return i; };
  const vert = (v) => add("v" + v, () => {
    P.push(M.REST[3 * v], M.REST[3 * v + 1], M.REST[3 * v + 2]); NR.push(Nn[3 * v], Nn[3 * v + 1], Nn[3 * v + 2]); O.push(off(v));
    INF.push(...M.INF.slice(4 * v, 4 * v + 4)); WT.push(...M.WT.slice(4 * v, 4 * v + 4)); SRC.push(v, v, 0);
  });
  const cut = (a, b) => { const [p, q] = a < b ? [a, b] : [b, a]; return add("e" + p + "," + q, () => {
    const t = f[p] / (f[p] - f[q]), L = (k, A) => A[3 * p + k] * (1 - t) + A[3 * q + k] * t;
    P.push(L(0, M.REST), L(1, M.REST), L(2, M.REST)); NR.push(...unit(L(0, Nn), L(1, Nn), L(2, Nn))); O.push(off(p) * (1 - t) + off(q) * t);
    const [i, w] = mixInf(M.INF, M.WT, p, q, t); INF.push(...i); WT.push(...w); SRC.push(p, q, t);
  }); };
  const tris = [];
  for (let t = 0; t < M.iv.length; t += 3) {
    const c = [M.iv[t], M.iv[t + 1], M.iv[t + 2]], inside = c.map((v) => f[v] >= 0), n = inside.filter(Boolean).length;
    if (!n) continue;
    if (n === 3) { tris.push(vert(c[0]), vert(c[1]), vert(c[2])); continue; }
    const poly = [];                                     // Sutherland-Hodgman against f = 0, the winding kept
    for (let k = 0; k < 3; k++) {
      const a = c[k], b = c[(k + 1) % 3];
      if (inside[k]) poly.push(vert(a));
      if (inside[k] !== inside[(k + 1) % 3]) poly.push(cut(a, b));
    }
    for (let k = 1; k + 1 < poly.length; k++) tris.push(poly[0], poly[k], poly[k + 1]);
  }
  const n = base.length, G = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) G[3 * i + k] = P[3 * i + k] + NR[3 * i + k] * O[i];
  if (extra) for (let i = 0; i < n; i++) { const q = extra([G[3 * i], G[3 * i + 1], G[3 * i + 2]], [NR[3 * i], NR[3 * i + 1], NR[3 * i + 2]], P.slice(3 * i, 3 * i + 3)); G.set(q, 3 * i); }
  // the neighbours, and the open edges (used by one triangle)
  const nb = Array.from({ length: n }, () => new Set()), edges = new Map();
  for (let t = 0; t < tris.length; t += 3) for (let k = 0; k < 3; k++) {
    const a = tris[t + k], b = tris[t + (k + 1) % 3]; nb[a].add(b); nb[b].add(a);
    const key = a < b ? a + "," + b : b + "," + a, e = edges.get(key); if (e) e.n++; else edges.set(key, { a, b, n: 1 });
  }
  // smoothed as cloth (Taubin's two steps, so it does not shrink), never nearer the skin than its offset
  const floor = (i) => { const d = (G[3 * i] - P[3 * i]) * NR[3 * i] + (G[3 * i + 1] - P[3 * i + 1]) * NR[3 * i + 1] + (G[3 * i + 2] - P[3 * i + 2]) * NR[3 * i + 2];
    if (d < O[i]) for (let k = 0; k < 3; k++) G[3 * i + k] += NR[3 * i + k] * (O[i] - d); };
  const tmp = new Float32Array(n * 3);
  for (let it = 0; it < 2 * smooth; it++) {
    const lam = it % 2 ? -0.53 : 0.5;
    for (let i = 0; i < n; i++) {
      let x = 0, y = 0, z = 0; for (const j of nb[i]) { x += G[3 * j]; y += G[3 * j + 1]; z += G[3 * j + 2]; }
      const m = nb[i].size || 1; tmp[3 * i] = G[3 * i] + lam * (x / m - G[3 * i]); tmp[3 * i + 1] = G[3 * i + 1] + lam * (y / m - G[3 * i + 1]); tmp[3 * i + 2] = G[3 * i + 2] + lam * (z / m - G[3 * i + 2]);
    }
    G.set(tmp); for (let i = 0; i < n; i++) floor(i);
  }
  // the rim: each open edge turned in toward the skin, its own vertices (so the hem's edge is a crease, not a curve)
  const open = [...edges.values()].filter((e) => e.n === 1), rimId = new Map(), R = [], RI = [], RW = [], RS = [];
  const rimOf = (i, inner) => { const key = i + (inner ? "i" : "o"); let r = rimId.get(key); if (r !== undefined) return r; r = n + R.length / 3; rimId.set(key, r);
    if (inner) R.push(P[3 * i] + NR[3 * i] * rim, P[3 * i + 1] + NR[3 * i + 1] * rim, P[3 * i + 2] + NR[3 * i + 2] * rim); else R.push(G[3 * i], G[3 * i + 1], G[3 * i + 2]);
    RI.push(...INF.slice(4 * i, 4 * i + 4)); RW.push(...WT.slice(4 * i, 4 * i + 4)); RS.push(SRC[3 * i], SRC[3 * i + 1], SRC[3 * i + 2]); return r; };
  for (const { a, b } of open) { const ao = rimOf(a, false), bo = rimOf(b, false), ai = rimOf(a, true), bi = rimOf(b, true); tris.push(ao, bo, bi, ao, bi, ai); }
  const N = n + R.length / 3, REST = new Float32Array(N * 3); REST.set(G); REST.set(R, n * 3);
  const field = new Float32Array(N).fill(-5);
  if (paint) for (let i = 0; i < N; i++) field[i] = paint([REST[3 * i], REST[3 * i + 1], REST[3 * i + 2]]);
  const iv = Uint32Array.from(tris), corner = Uint32Array.from({ length: N }, (_, i) => i);
  const src = Float32Array.from([...SRC, ...RS]);
  return { N, REST, INF: Uint8Array.from([...INF, ...RI]), WT: Uint8Array.from([...WT, ...RW]), iv, ib: iv, corner, uv: new Float32Array(N * 2), field, src, open: open.length };
}
// a field over the skin's vertices (stride values each) carried onto the garment's: out[i] = the source's, mixed
export function onGarment(G, A, stride, out = new Float32Array(G.N * stride)) {
  for (let i = 0; i < G.N; i++) { const a = G.src[3 * i], b = G.src[3 * i + 1], t = G.src[3 * i + 2];
    for (let k = 0; k < stride; k++) out[stride * i + k] = A[stride * a + k] * (1 - t) + A[stride * b + k] * t; }
  return out;
}

// The pieces for one look (spec: { shorts: "fitted" | "loose", shoes: "pale" | "dark" | "paleDarkSole", tread: true, socks: true | "grey" }), made once per skin
// mesh (the rest pose with its relief) and shorts field: [{ name, mesh, colour, second }]
export function finishPieces(MR, shorts, spec) {
  const memo = (MR.finish ||= new Map()), key = JSON.stringify(spec); let out = memo.get(key); if (out) return out;
  const Nn = bodyNormals(MR.REST, new Float32Array(MR.REST.length), MR.iv);
  for (let v = 0; v < MR.N; v++) { const u = unit(Nn[3 * v], Nn[3 * v + 1], Nn[3 * v + 2]); Nn.set(u, 3 * v); }
  out = [];
  const Y = (v) => MR.REST[3 * v + 1], X = (v) => MR.REST[3 * v], Z = (v) => MR.REST[3 * v + 2];
  if (spec.shorts) {
    const S = FINISH.shorts[spec.shorts];
    let top = -Infinity, crotch = Infinity; const hemY = { R: Infinity, L: Infinity };
    for (let v = 0; v < MR.N; v++) if (shorts[v] >= 0) { top = Math.max(top, Y(v)); if (Math.abs(Z(v)) < 2) crotch = Math.min(crotch, Y(v)); const s = Z(v) >= 0 ? "R" : "L"; hemY[s] = Math.min(hemY[s], Y(v)); }
    const off = (v) => {
      const s = Z(v) >= 0 ? "R" : "L", down = Math.max(0, Math.min(1, (crotch - Y(v)) / (crotch - hemY[s])));
      // the leg's cloth stands out less on the inside of the thigh, where the two legs' would meet
      const inside = Math.max(0, -(Nn[3 * v + 2] * (s === "R" ? 1 : -1))), flare = S.flare * (1 - (1 - S.inner) * inside);
      return S.base + (top - Y(v) < S.bandH ? S.band : 0) + flare * down * down * (3 - 2 * down);
    };
    // the field a little outside the painted region, so the painted shorts on the skin never show past the cloth's hem
    const f = Float32Array.from(shorts, (x) => x + 0.6);
    out.push({ name: "shorts", mesh: garment(MR, Nn, f, off, { smooth: S.smooth, rim: S.rim }), colour: null });
  }
  if (spec.shoes) {
    const S = FINISH.shoes, C = FINISH.colours[spec.shoes];
    // each foot's own floor and length (its heel and toe along x, forward)
    const foot = { R: { y: Infinity, x0: Infinity, x1: -Infinity }, L: { y: Infinity, x0: Infinity, x1: -Infinity } };
    for (let v = 0; v < MR.N; v++) { const s = Z(v) >= 0 ? "R" : "L", F = foot[s]; F.y = Math.min(F.y, Y(v)); }
    for (let v = 0; v < MR.N; v++) { const s = Z(v) >= 0 ? "R" : "L", F = foot[s]; if (Y(v) - F.y < 3) { F.x0 = Math.min(F.x0, X(v)); F.x1 = Math.max(F.x1, X(v)); } }
    const sideOf = (p) => (p[2] >= 0 ? "R" : "L");
    const collar = (x, s) => { const F = foot[s], u = Math.max(0, Math.min(1, (x - F.x0) / (0.45 * (F.x1 - F.x0)))); return S.collar[0] + (S.collar[1] - S.collar[0]) * u; };
    const h = (v) => Y(v) - foot[Z(v) >= 0 ? "R" : "L"].y;
    const f = Float32Array.from({ length: MR.N }, (_, v) => (h(v) > 14 ? -5 : collar(X(v), Z(v) >= 0 ? "R" : "L") - h(v)));
    // the sole: below its top, pushed out across (its wall stands proud of the upper) and never below the floor
    const extra = (p, n, skin) => {
      const F = foot[sideOf(skin)], hh = skin[1] - F.y; if (hh > S.sole + 0.6) return p;
      const w = Math.max(0, Math.min(1, (S.sole + 0.6 - hh) / 0.6)), d = unit(n[0], 0, n[2]);
      return [p[0] + d[0] * S.proud * w, Math.max(p[1], F.y), p[2] + d[2] * S.proud * w];
    };
    const sole = (p) => { const hh = p[1] - foot[sideOf(p)].y; return spec.tread ? Math.min(S.sole - hh, hh - S.tread) : S.sole - hh; };
    out.push({ name: "shoes", mesh: garment(MR, Nn, f, () => S.upper, { smooth: S.smooth, rim: S.rim, extra, paint: sole }), colour: C[0], second: C[1] });
    if (spec.socks) {
      const K = FINISH.socks, g = Float32Array.from({ length: MR.N }, (_, v) => { if (h(v) > 20) return -5; const c = collar(X(v), Z(v) >= 0 ? "R" : "L"); return Math.min(h(v) - (c - K.below), c + K.above - h(v)); });
      out.push({ name: "socks", mesh: garment(MR, Nn, g, () => K.off, { smooth: K.smooth, rim: K.rim }), colour: FINISH.colours.socks[spec.socks] || FINISH.colours.sock });
    }
  }
  memo.set(key, out); return out;
}
