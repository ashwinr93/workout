// The woman, a first look (2026-12-02): how the muscles sit under a shape's skin, region by region, at both ends of each
// rep of the two exercises Now draws, measured on the drawing's own data, the man's Now (fittedLean) as the baseline.
//
//   node design/anatomy/tools/fit.mjs <skin.json> fittedLean womanToned womanAthletic womanStrong > design/anatomy/fit-woman.json
//
// What the skin is: the shape's whole mesh (person-body-<shape>.mjs), its relief and its moves at Now's shares (0.5,
// 0.5), posed by person.mjs personFrame on our skeleton, which is a man's: ANSUR II's mean man (skin.mjs fits every
// shape to it, so she has his stature and his joints' places; only her surface is hers).
// What the muscles are: BodyParts3D's, which is a man's body, carried into that skeleton by the fits every stage uses:
//   the drawn muscles (surface.mjs SURFACES: the row's and the squat's working muscles, both sides) posed as the drawing
//     poses them (poseSurface: each strand between its two attachments)
//   the other muscles that lie under the skin (<skin.json>, tools/from-bodyparts3d.py --skin, as tools/relief.mjs reads
//     it), for the chest, the waist and the front of the shoulder: each vertex carried rigidly with the trunk's bone
//     nearest it in the neutral pose (the trunk barely bends in these two exercises), the deltoid with the humerus; the
//     limbs' other muscles would tear at the joints they cross carried so, and the drawn ones stand in for them
// From every skin vertex of a region, straight in along its normal, the first muscle surface up to DEEP cm in, or a muscle
// poking up to OUT cm out through the skin: its depth d (cm; below 0 the muscle is outside the skin). Per region: the
// share of the skin a muscle pokes through, the furthest it pokes, the share it pokes more than gl.mjs's CUT_LEAD (1.5 cm,
// where the drawing shows it through the skin outside the window; counted apart for the drawn muscles, the only ones the
// drawing shows), the median depth and the share with no muscle within
// DEEP cm (a gap). A muscle inside another part of the body (the arm against the chest) is not this skin's. The regions, on each shape's own landmarks (MakeHuman's bones, rest pose):
//   chest      the front of the thorax from 10 cm below the bust's point (the forward-most point of the chest) to the
//              collarbones' height, within 15 cm of the middle
//   shoulders  the collarbones', shoulder blades' and upper arms' skin within 12 cm of the shoulder joint's centre
//   waist      the trunk between MakeHuman's spine04 joint (a little below the navel) and 9 cm under the bust's point
//   hips       the pelvis's and thighs' skin from MakeHuman's spine04 joint down to 12 cm below the hip joints
import { readFileSync } from "fs";
import "../women.mjs";
import { solve } from "../engine.mjs";
import { EXERCISES } from "../exercises.mjs";
import { bodyNormals, shapeInfluences, frameOf, shapeBones } from "../skin.mjs";
import { REAL_BONES, carrier, SURFACES, poseSurface } from "../surface.mjs";
import { unpackMesh, personFrame } from "../person.mjs";
import { unpackMoves } from "../moves.mjs";

const [skinPath, ...shapes] = process.argv.slice(2);
const DEEP = 8, OUT = 3, LEAD = 1.5;
const POSES = [["sarow", 0], ["sarow", 1], ["gobletsquat", 0], ["gobletsquat", 1]];
const file = (shape) => (shape === "builtChest50" ? "" : "-" + shape);
const skinMuscles = JSON.parse(readFileSync(skinPath, "utf8"));
const DRAWN = new Set(SURFACES.map((s) => s.name));
// the skin.json muscles not drawn, on the trunk (the chest's and the waist's): the drawn ones stand in for the rest
const TRUNK_MUSCLES = skinMuscles.filter((m) => !DRAWN.has(m.name) && /pectoralis|serratus|rectus abdominis|external oblique|deltoid|trapezius|teres major|infraspinatus/.test(m.name));

// ---- the bones nearest each neutral point (as tools/relief.mjs finds them)
const grid = (h) => ({ h, c: new Map(), k(p) { return Math.floor(p[0] / h) + "," + Math.floor(p[1] / h) + "," + Math.floor(p[2] / h); } });
const boneGrid = grid(2);
for (const b of REAL_BONES) for (const side of ["R", "L"]) {
  const s = side === "L" ? -1 : 1;
  for (let i = 0; i < b.pos.length; i += 9) { const p = [b.pos[i], b.pos[i + 1], s * b.pos[i + 2]], k = boneGrid.k(p); (boneGrid.c.get(k) || boneGrid.c.set(k, []).get(k)).push([p, b.seg, side]); }
}
// the nearest bone among `ok` segments (searched out to 30 cm)
const nearestSeg = (p, ok) => {
  const g = p.map((x) => Math.floor(x / 2)); let best = null, bd = 1e9;
  for (let r = 0; r < 15 && !best; r++) for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) for (let c = -r; c <= r; c++) {
    if (Math.max(Math.abs(a), Math.abs(b), Math.abs(c)) !== r) continue;
    for (const [q, seg, side] of boneGrid.c.get((g[0] + a) + "," + (g[1] + b) + "," + (g[2] + c)) || []) { if (!ok.test(seg)) continue; const d = Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]); if (d < bd) { bd = d; best = [seg, side]; } }
  }
  return best;
};
// the trunk's muscles ride the trunk's bones only (the pectoralis's end on the arm stays with the chest); the deltoid,
// which wraps the head of the humerus, rides the humerus whole
const RIDES = (name) => (/deltoid/.test(name) ? /^humerus$/ : /^(pelvis|lumbar|thorax|clavicle|scapula)$/);
const segOf = new Map();
for (const m of TRUNK_MUSCLES) for (const side of [1, -1]) segOf.set(m.name + side, m.P.map((p) => nearestSeg([p[0], p[1], side * p[2]], RIDES(m.name))));
// a neutral point carried rigidly by its bone from the neutral frame F0 to F: c_F(c_F0^-1(p)), L's columns orthonormal
function carried(F, F0, p, seg, side, memo) {
  const key = seg + side; let m = memo.get(key); if (!m) memo.set(key, m = { c: carrier(F, seg, side), c0: carrier(F0, seg, side) });
  const { c, c0 } = m, d = [p[0] - c0.t[0], p[1] - c0.t[1], p[2] - c0.t[2]];
  const n = (v) => Math.hypot(...v), loc = [0, 1, 2].map((j) => (c0.L[j][0] * d[0] + c0.L[j][1] * d[1] + c0.L[j][2] * d[2]) / n(c0.L[j]) ** 2);
  return [0, 1, 2].map((r) => c.L[0][r] * loc[0] + c.L[1][r] * loc[1] + c.L[2][r] * loc[2] + c.t[r]);
}

// ---- rays (Moller and Trumbore 1997)
function hit(o, d, t) {
  const e1 = [t[1][0] - t[0][0], t[1][1] - t[0][1], t[1][2] - t[0][2]], e2 = [t[2][0] - t[0][0], t[2][1] - t[0][1], t[2][2] - t[0][2]];
  const p = [d[1] * e2[2] - d[2] * e2[1], d[2] * e2[0] - d[0] * e2[2], d[0] * e2[1] - d[1] * e2[0]], det = e1[0] * p[0] + e1[1] * p[1] + e1[2] * p[2];
  if (Math.abs(det) < 1e-9) return Infinity;
  const s = [o[0] - t[0][0], o[1] - t[0][1], o[2] - t[0][2]], u = (s[0] * p[0] + s[1] * p[1] + s[2] * p[2]) / det; if (u < 0 || u > 1) return Infinity;
  const q = [s[1] * e1[2] - s[2] * e1[1], s[2] * e1[0] - s[0] * e1[2], s[0] * e1[1] - s[1] * e1[0]], w = (d[0] * q[0] + d[1] * q[1] + d[2] * q[2]) / det; if (w < 0 || u + w > 1) return Infinity;
  const r = (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]) / det; return r >= 0 ? r : Infinity;
}
const index = (tris) => { const g = grid(2); tris.forEach((t, i) => {
  const lo = [0, 1, 2].map((k) => Math.floor(Math.min(t[0][k], t[1][k], t[2][k]) / 2)), hi = [0, 1, 2].map((k) => Math.floor(Math.max(t[0][k], t[1][k], t[2][k]) / 2));
  for (let a = lo[0]; a <= hi[0]; a++) for (let b = lo[1]; b <= hi[1]; b++) for (let c = lo[2]; c <= hi[2]; c++) { const k = a + "," + b + "," + c; (g.c.get(k) || g.c.set(k, []).get(k)).push(i); }
}); return g; };
// every hit along the ray up to reach, nearest first: [distance, triangle]
function hits(o, d, tris, g, reach) {
  const seen = new Set(), out = [];
  for (let s = 0; s <= reach; s += 1) {
    const q = [o[0] + d[0] * s, o[1] + d[1] * s, o[2] + d[2] * s], c = q.map((x) => Math.floor(x / 2));
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (let e = -1; e <= 1; e++) for (const i of g.c.get((c[0] + a) + "," + (c[1] + b) + "," + (c[2] + e)) || []) {
      if (seen.has(i)) continue; seen.add(i); const r = hit(o, d, tris[i]); if (r <= reach) out.push([r, i]);
    }
  }
  return out.sort((a, b) => a[0] - b[0]);
}
// the first muscle under this vertex's skin: from OUT cm outside, inward; a muscle inside another part of the body (the
// arm lying against the chest, the other thigh) is passed over: only muscles between the last other skin the ray leaves
// before this skin and the first skin it meets after it count (as tools/relief.mjs stops where the look leaves the part)
function under(o, d, tris, g, skin, sg) {
  const sk = hits(o, d, skin, sg, DEEP + OUT).map(([r]) => r), before = sk.filter((r) => r < OUT - 0.3), after = sk.filter((r) => r > OUT + 0.3);
  const lo = before.length ? before[before.length - 1] : -1, hi = after.length ? after[0] : Infinity;
  for (const [r, i] of hits(o, d, tris, g, DEEP + OUT)) if (r > lo && r < hi) return [r, i];
  return [Infinity, -1];
}

// ---- the regions, on the shape's landmarks
function regions(M, shape) {
  const B = shapeBones(shape), R = M.REST, I = M.influenceNames, dom = (v) => I[M.INF[4 * v]];
  let bust = null, back = Infinity;
  for (let v = 0; v < M.N; v++) if (dom(v) === "thorax") { const x = R[3 * v], z = Math.abs(R[3 * v + 2]); if (z > 4 && z < 16 && (!bust || x > bust[0])) bust = [x, R[3 * v + 1]]; if (z < 3) back = Math.min(back, x); }
  const xc = (bust[0] + back) / 2, yClav = B["clavicle.R"][0][1], yNavel = B["spine04"][0][1], yHip = B["upperleg01.R"][0][1];
  const sh = { R: B["upperarm01.R"][0], L: B["upperarm01.L"][0] };
  const out = { chest: [], shoulders: [], waist: [], hips: [] };
  for (let v = 0; v < M.N; v++) {
    const x = R[3 * v], y = R[3 * v + 1], z = R[3 * v + 2], d = dom(v).replace(/[LR]$/, "");
    if (d === "thorax" && x > xc && y > bust[1] - 10 && y < yClav && Math.abs(z) < 15) out.chest.push(v);
    if (/^(clavicle|scapula|humerus)$/.test(d) && Math.min(...["R", "L"].map((s) => Math.hypot(x - sh[s][0], y - sh[s][1], z - sh[s][2]))) < 12) out.shoulders.push(v);
    if (/^(thorax|lumbar|pelvis)$/.test(d) && y > yNavel && y < bust[1] - 9) out.waist.push(v);
    if (/^(pelvis|femur)$/.test(d) && y <= yNavel && y > yHip - 12) out.hips.push(v);
  }
  return out;
}

const report = { deep: DEEP, out: OUT, lead: LEAD, poses: POSES, shapes: {} };
for (const shape of shapes) {
  const { PERSON_BODY } = await import(`../person-body${file(shape)}.mjs`);
  const M = { ...unpackMesh(PERSON_BODY.body), influenceNames: PERSON_BODY.influences };
  const { RELIEF } = await import(`../relief-${shape}.mjs`), { MOVES_DATA } = await import(`../moves-${shape}.mjs`);
  const L = { head: {}, body: M, relief: RELIEF, moves: unpackMoves(MOVES_DATA), images: {}, skinMean: null, tints: {} };
  const inf = shapeInfluences(shape), REG = regions(M, shape), res = (report.shapes[shape] = {});
  for (const [exId, u] of POSES) {
    const ex = EXERCISES.find((e) => e.id === exId), pose = { ...ex.pose(u), frame: frameOf(shape) }, F = solve(pose), F0 = solve({ pelvis: { x: 0, y: 0 }, frame: frameOf(shape) });
    const P = personFrame(L, F, pose, inf, { blend: "linear", whole: true, shape, relief: 0.5, moves: 0.5 }).body.P;
    const Nn = bodyNormals(P, new Float32Array(P.length), M.iv);
    // the muscles in this frame
    const tris = [], owner = [];
    for (const s of SURFACES) for (const side of ["R", "L"]) {
      const Q = poseSurface(F, s, side);
      for (let t = 0; t < s.idx.length; t += 3) { tris.push([0, 1, 2].map((k) => [Q[3 * s.idx[t + k]], Q[3 * s.idx[t + k] + 1], Q[3 * s.idx[t + k] + 2]])); owner.push(s.name.replace("right", side === "R" ? "right" : "left")); }
    }
    const memo = new Map(), nDrawn = tris.length;
    for (const m of TRUNK_MUSCLES) for (const side of [1, -1]) {
      const segs = segOf.get(m.name + side), Q = m.P.map((p, i) => (segs[i] ? carried(F, F0, [p[0], p[1], side * p[2]], segs[i][0], segs[i][1], memo) : [p[0], p[1], side * p[2]]));
      for (const t of m.T) { tris.push([Q[t[0]], Q[t[1]], Q[t[2]]]); owner.push(m.name.replace("right", side === 1 ? "right" : "left")); }
    }
    const skin = []; for (let t = 0; t < M.iv.length; t += 3) skin.push([0, 1, 2].map((k) => [P[3 * M.iv[t + k]], P[3 * M.iv[t + k] + 1], P[3 * M.iv[t + k] + 2]]));
    const g = index(tris), sg = index(skin), key = `${exId === "sarow" ? "row" : "squat"} ${u ? "top" : "bottom"}`, at = (res[key] = {});
    for (const [name, verts] of Object.entries(REG)) {
      const ds = [], pokes = []; let none = 0, worst = null, shown = 0, worstShown = null;
      for (const v of verts) {
        const l = Math.hypot(Nn[3 * v], Nn[3 * v + 1], Nn[3 * v + 2]) || 1, n = [Nn[3 * v] / l, Nn[3 * v + 1] / l, Nn[3 * v + 2] / l];
        const o = [P[3 * v] + n[0] * OUT, P[3 * v + 1] + n[1] * OUT, P[3 * v + 2] + n[2] * OUT], [r, who] = under(o, [-n[0], -n[1], -n[2]], tris, g, skin, sg);
        if (r > DEEP + OUT) { none++; continue; }
        const d = r - OUT; ds.push(d);
        if (d < 0) {
          pokes.push(d); const here = { d: +d.toFixed(2), v, muscle: owner[who], at: [P[3 * v], P[3 * v + 1], P[3 * v + 2]].map((x) => +x.toFixed(1)) };
          if (!worst || d < worst.d) worst = here;
          if (who < nDrawn && d < -LEAD) { shown++; if (!worstShown || d < worstShown.d) worstShown = here; }
        }
      }
      ds.sort((a, b) => a - b); const q = (f) => (ds.length ? +ds[Math.floor(f * (ds.length - 1))].toFixed(2) : null), n = verts.length;
      at[name] = { vertices: n, through: +(pokes.length / n).toFixed(3), showing: +(pokes.filter((d) => d < -LEAD).length / n).toFixed(3), most: pokes.length ? +Math.min(...pokes).toFixed(2) : 0,
        median: q(0.5), deep90: q(0.9), gap: +(none / n).toFixed(3), drawnShowing: +(shown / n).toFixed(3), worst, worstShown };
    }
    console.error(shape, key, Object.entries(at).map(([k, r]) => `${k}: through ${(100 * r.through).toFixed(0)}% (>${LEAD} ${(100 * r.showing).toFixed(0)}%, drawn ${(100 * r.drawnShowing).toFixed(1)}%, most ${r.most}), median ${r.median}, 90% ${r.deep90}, none ${(100 * r.gap).toFixed(0)}%`).join(" | "));
  }
}
console.log(JSON.stringify(report, null, 1));
