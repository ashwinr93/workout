// Stage 3, first look: the whole person doing the exercise, with its equipment and the floor, at the size of the
// player's demo-video area. One camera for the whole rep, framed so head, feet and equipment stay in view throughout.
//
// Three looks share that camera:
//   skeleton  the bone meshes with only the working muscles (muscles.mjs, as in the close-up), in the app's colours
//   muscles   every muscle path in the three model files (allmuscles.mjs) as a tube in the muscle map's body grey, the
//             working ones coloured; each tube's volume is the model's own maximum force over a specific tension, times
//             its optimal fibre length
//   shell     the skeleton look inside the body's outline: ANSUR II girths and breadths (skeleton.mjs FLESH), as the
//             earlier SVG options drew it
// The renderer is gl.mjs's; the floor, the outline and the dumbbell's path are drawn on a 2D canvas around it.
import { ALL_MUSCLES } from "./allmuscles.mjs";
import { solve, camera, study, at, angles, fibreWorld, obstacleFrame, pushOut, skinParts, add, sub, mul, len, unit, cross, dot } from "./engine.mjs";
import { JOINT, DRAWN_OVER, FLESH, HAND, SIDES, LANDMARK } from "./skeleton.mjs";
import { BONES3D, muscleMesh, drawnLength } from "./mesh.mjs";
import { MUSCLES } from "./muscles.mjs";
import { modelOfF, LOOKS } from "./gl.mjs";
import { poseBody, bodyNormals, gripInfluences, shapeInfluences, shortsField, BODY_INDEX, BODY_SIZE } from "./skin.mjs";

export const SOURCES = {
  tension: "Arnold EM, Ward SR, Lieber RL, Delp SL (2010), A model of the lower limb for analysis of human movement, Ann Biomed Eng 38(2):269-279, https://pmc.ncbi.nlm.nih.gov/articles/PMC2903973/ : \"Maximum isometric force was calculated from measured PCSA and a specific tension of 61 N/cm2 for all muscles\"; the value is \"identical to the value used by Delp in an earlier model\". Used here backwards, for all three models: cross-section = force / 61, volume = cross-section x optimal fibre length. Arm26's and the TSM's own tensions were not looked up.",
};
export const SPECIFIC_TENSION = 61;          // N/cm^2 (SOURCES.tension)

// The app's groups for the model muscles: the same split as muscles.mjs, plus the model's other adductors (Gray's
// adductor group: longus, brevis, magnus). Nothing in the three models is a forearm muscle.
const GROUP_OF = {
  rect_fem: "quads", vas_med: "quads", vas_int: "quads", vas_lat: "quads",
  glut_max1: "glutes", glut_max2: "glutes", glut_max3: "glutes", glut_med1: "glutes", glut_med2: "glutes", glut_med3: "glutes",
  add_mag1: "adductors", add_mag2: "adductors", add_mag3: "adductors", add_long: "adductors", add_brev: "adductors",
  bifemlh: "hams", semiten: "hams", semimem: "hams",
  LatissimusDorsi_S: "lats", LatissimusDorsi_M: "lats", LatissimusDorsi_I: "lats",
  Rhomboideus_S: "upperback", Rhomboideus_I: "upperback", TrapeziusScapula_S: "upperback", TrapeziusScapula_M: "upperback",
  BIClong: "biceps", BICshort: "biceps", DeltoideusScapula_P: "reardelts",
};
const MODEL = { D: "Gait 2392", H: "Arm26", T: "the thoracoscapular model" };
const THORAX_Y = JOINT.thorax[1];
export const FIGURE_MUSCLES = ALL_MUSCLES.map(([model, name, [force, fibre, tendon], pts]) => {
  const onThorax = (p) => p[0] === "thorax" || (p[0] === "torso" && p[2] >= THORAX_Y);
  return {
    model, name, force, fibre, tendon, group: GROUP_OF[name] || null, patella: name,
    volume: force / SPECIFIC_TENSION * fibre,                                    // cm^3
    pts: pts.map((p) => (p[0] === "torso" ? [p[2] >= THORAX_Y ? "thorax" : "lumbar", ...p.slice(1)] : p)),     // Gait 2392's one trunk body: on the lumbar or the thorax by height
    overRibs: pts.some(onThorax),                                                // drawn over the ribs (drawing only), as the close-up's sheets are
  };
});
// What the three models leave out, so the muscle figure leaves it out too (allmuscles.mjs lists what they have)
export const MISSING = [
  "nothing below the elbow but Arm26's brachialis: no forearm or hand muscles",
  "no neck, beyond the upper trapezius and the levator scapulae",
  "no rectus abdominis or transversus at the front of the trunk: Gait 2392 has one external and one internal oblique, and one line of erector spinae for the whole back of the spine",
  "no muscles of the head and face, and none inside the foot",
  "Gait 2392 and Arm26 draw each muscle as one or a few lines where the body has a sheet, and their wrapping surfaces are not read, so some lines cut across a joint; only muscles that run over the ribcage are pushed out over it",
];

// ---------------------------------------------------------------- a muscle as a tube of its own volume
const N = 20, RING = 8, THIN = 0.3;
const resample = (pts, n) => {
  const segs = []; let total = 0;
  for (let i = 1; i < pts.length; i++) { const l = len(sub(pts[i], pts[i - 1])); segs.push(l); total += l; }
  const out = [pts[0]]; let i = 0, done = 0;
  for (let k = 1; k < n - 1; k++) {
    const want = total * k / (n - 1);
    while (i < segs.length - 1 && done + segs[i] < want) { done += segs[i]; i++; }
    const t = segs[i] ? Math.min(1, Math.max(0, (want - done) / segs[i])) : 0;
    out.push(add(pts[i], mul(sub(pts[i + 1], pts[i]), t)));
  }
  out.push(pts[pts.length - 1]);
  return { pts: out, L: total };
};
// The models give no belly length, so each volume is spread along the whole path, origin to insertion, as a spindle
// (radius R sin(pi t)^0.8, never under THIN): R is set each frame so the tube holds the volume at today's length.
const PROFILE = (() => { let s = 0; const n = 400; for (let i = 0; i < n; i++) s += Math.sin(Math.PI * (i + 0.5) / n) ** 1.6; return s / n; })();
function modelPath(F, m, side, hipFlex) {
  const pts = [];
  for (const p of m.pts) {
    const cond = p.length > 4 && p[4] && p[4].hip;
    if (!cond) pts.push(p); else if (hipFlex >= cond[0] && hipFlex <= cond[1]) pts.push(p.slice(0, 4));
  }
  const r = resample(fibreWorld(F, pts, m, side), N);
  if (m.overRibs) { const o = obstacleFrame(F, DRAWN_OVER.ribs, side); for (let k = 1; k < N - 1; k++) r.pts[k] = pushOut(o, r.pts[k]); }
  return r;
}
function tube(path, radius, out) {
  const P = path, base = out.pos.length / 3;
  let tan = unit(sub(P[1], P[0])), u0 = unit(cross(tan, Math.abs(tan[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0]));
  for (let k = 0; k < P.length; k++) {
    const t2 = unit(sub(P[Math.min(P.length - 1, k + 1)], P[Math.max(0, k - 1)]));
    u0 = unit(sub(u0, mul(t2, dot(u0, t2)))); const w0 = cross(t2, u0), r = radius(k / (P.length - 1));
    for (let j = 0; j <= RING; j++) {
      const a = 2 * Math.PI * j / RING, d = add(mul(u0, Math.cos(a)), mul(w0, Math.sin(a)));
      out.pos.push(...add(P[k], mul(d, r))); out.nrm.push(...d); out.uv.push(0.5, j / RING, 0, 0);
    }
  }
  for (let k = 0; k < P.length - 1; k++) for (let j = 0; j < RING; j++) { const a = base + k * (RING + 1) + j, b = a + 1, c = a + RING + 1, d = c + 1; out.idx.push(a, b, c, b, d, c); }
}
export function tubeRadius(m, L) {
  const R = Math.sqrt(m.volume / (Math.PI * L * PROFILE));
  return (t) => Math.max(THIN, R * Math.sin(Math.PI * t) ** 0.8);
}

// ---------------------------------------------------------------- the equipment: each prop's spheres, as a solid
// A prop is a hull of spheres (exercises.mjs). Its convex hull, from points on each sphere, flat-shaded.
const SPHERE = (() => { const d = []; const n = 30, g = Math.PI * (3 - Math.sqrt(5)); for (let i = 0; i < n; i++) { const y = 1 - 2 * (i + 0.5) / n, r = Math.sqrt(1 - y * y); d.push([Math.cos(g * i) * r, y, Math.sin(g * i) * r]); } return d; })();
function convexHull(P) {                    // incremental 3D hull; triangles wound outward
  const n = P.length, eps = 1e-7;
  let a = 0, b = 0; for (let i = 1; i < n; i++) { if (P[i][0] < P[a][0]) a = i; if (P[i][0] > P[b][0]) b = i; }
  let c = -1, best = 0; for (let i = 0; i < n; i++) { const v = len(cross(sub(P[b], P[a]), sub(P[i], P[a]))); if (v > best) { best = v; c = i; } }
  let d = -1; best = 0; const n0 = cross(sub(P[b], P[a]), sub(P[c], P[a]));
  for (let i = 0; i < n; i++) { const v = Math.abs(dot(n0, sub(P[i], P[a]))); if (v > best) { best = v; d = i; } }
  const inside = mul(add(add(P[a], P[b]), add(P[c], P[d])), 0.25);
  const face = (i, j, k) => { let f = [i, j, k], nn = cross(sub(P[j], P[i]), sub(P[k], P[i])); if (dot(nn, sub(P[i], inside)) < 0) { f = [i, k, j]; nn = mul(nn, -1); } return { v: f, n: unit(nn) }; };
  let faces = [face(a, b, c), face(a, b, d), face(a, c, d), face(b, c, d)];
  for (let p = 0; p < n; p++) {
    if (p === a || p === b || p === c || p === d) continue;
    const vis = faces.filter((f) => dot(f.n, sub(P[p], P[f.v[0]])) > eps);
    if (!vis.length) continue;
    const edges = new Map();
    for (const f of vis) for (let e = 0; e < 3; e++) { const i = f.v[e], j = f.v[(e + 1) % 3]; const back = j + "," + i; if (edges.has(back)) edges.delete(back); else edges.set(i + "," + j, [i, j]); }
    faces = faces.filter((f) => !vis.includes(f));
    for (const [i, j] of edges.values()) faces.push({ v: [i, j, p], n: unit(cross(sub(P[j], P[i]), sub(P[p], P[i]))) });
  }
  return faces;
}
// smooth (step 3's kit, kit.mjs): each point's normal is its own sphere's, so rounded edges shade round and flat faces flat
function propSolid(pr) {
  const seg = typeof pr.pts[0][0] === "string" ? pr.pts[0][0] : null, pts = [], dirs = [];
  for (const q of pr.pts) { const c = seg ? q.slice(1, 4) : q.slice(0, 3), r = q[q.length - 1]; for (const d of SPHERE) { pts.push(add(c, mul(d, r))); dirs.push(d); } }
  const faces = convexHull(pts), pos = [], nrm = [];
  for (const f of faces) for (const v of f.v) { pos.push(...pts[v]); nrm.push(...(pr.smooth ? dirs[v] : f.n)); }
  return { seg, side: pr.side || "R", backdrop: !!pr.backdrop, colour: pr.colour || null, mat: pr.mat || null, pos, nrm, centre: mul(pr.pts.reduce((s, q) => add(s, seg ? q.slice(1, 4) : q.slice(0, 3)), [0, 0, 0]), 1 / pr.pts.length) };
}
const xf = (M, p, w = 1) => [0, 1, 2].map((r) => M[r] * p[0] + M[4 + r] * p[1] + M[8 + r] * p[2] + w * M[12 + r]);

// ---------------------------------------------------------------- colours
export const FIGURE_LOOKS = {
  ghost: { label: "See-through body", note: "the skeleton and the working muscles inside the body", body: "ghost", round: 2 },
  painted: { label: "Body with muscles", note: "the body, with only the working muscles on it", body: "solid", round: 2 },
  form: { label: "Body", note: "the body alone: the form, nothing else", body: "solid", round: 2 },
  skeleton: { label: "Skeleton", note: "bones, with only the working muscles" },
  muscles: { label: "Muscle figure", note: "every muscle in the three model files" },
  shell: { label: "Body outline", note: "the skeleton inside the body's measured outline" },
};
const COLOURS = { body: "#4b5260", main: "#3ddc97", bell: "#e2a85a", bench: "#56606d", floor: "#1a2028", floorLine: "#3a434f",
  skin: "#232a33", skinFar: "#1a1f27", skinLine: "#4f5967", arrow: "#eef1f5",
  // the body's surface (stage 3, second round): the muscle map's body grey; see-through, a pale veil with a pale outline
  surface: "#4b5260", formSurface: "#6b7482", veil: { color: "#c9d0da", alpha: 0.35, ink: "#c9d0da" } };
const C = COLOURS;

// ---------------------------------------------------------------- the body's surface (skin.mjs) and the muscles on it
// A body vertex takes a working muscle's colour when that muscle's surface (muscles.mjs, as the close-up draws it)
// comes within PAINT cm of it: under the skin, that is, the way the muscle map colours a region. Main muscles win
// over helping ones.
export const PAINT = 3.5;
export function paintMuscles(P, meshes) {
  const out = new Float32Array(BODY_SIZE.vertices * 2), cell = PAINT, grid = new Map();
  const keyOf = (x, y, z) => Math.floor(x / cell) + "," + Math.floor(y / cell) + "," + Math.floor(z / cell);
  meshes.forEach(({ pos, role }, mi) => { for (let v = 0; v < pos.length; v += 3) { const k = keyOf(pos[v], pos[v + 1], pos[v + 2]); let a = grid.get(k); if (!a) grid.set(k, a = []); a.push(pos[v], pos[v + 1], pos[v + 2], role === "help" ? 1 : 0); } });
  for (let v = 0; v < BODY_SIZE.vertices; v++) {
    const x = P[3 * v], y = P[3 * v + 1], z = P[3 * v + 2], cx = Math.floor(x / cell), cy = Math.floor(y / cell), cz = Math.floor(z / cell);
    let dMain = 1e9, dHelp = 1e9;
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (let k = -1; k <= 1; k++) {
      const a = grid.get((cx + i) + "," + (cy + j) + "," + (cz + k)); if (!a) continue;
      for (let q = 0; q < a.length; q += 4) { const d = Math.hypot(a[q] - x, a[q + 1] - y, a[q + 2] - z); if (a[q + 3]) dHelp = Math.min(dHelp, d); else dMain = Math.min(dMain, d); }
    }
    const amount = (d) => Math.max(0, Math.min(1, (PAINT + 0.75 - d) / 1.5));
    out[2 * v] = amount(dMain); out[2 * v + 1] = amount(dHelp) * (1 - out[2 * v]);
  }
  return out;
}
// The body's influences for one exercise: a hand that holds a dumbbell's handle (exercises.mjs "fist") closes round it
const grips = new Map();
export function influencesFor(ex, shape = "today") {
  let g = grips.get(ex.id + "/" + shape); if (g) return g;
  const handles = {};
  for (const side of SIDES) {
    if (!ex.hands || ex.hands[side] !== "fist") continue;
    const pr = (ex.props || []).find((p) => p.pts.length === 2 && p.pts[0][0] === "hand" && (p.side || "R") === side);
    if (pr) handles[side] = { c: mul(add(pr.pts[0].slice(1, 4), pr.pts[1].slice(1, 4)), 0.5), dir: sub(pr.pts[1].slice(1, 4), pr.pts[0].slice(1, 4)), r: pr.pts[0][4] };
  }
  grips.set(ex.id + "/" + shape, g = gripInfluences(handles, shapeInfluences(shape))); return g;
}
// (shape: stage 6's body shape, whose shorts region goes in the third paint slot)
export function bodyBuffer(P, paint, shape = "today") {
  const n = BODY_SIZE.vertices, Nn = bodyNormals(P), vb = new Float32Array(n * 10), shorts = shortsField(shape);
  for (let v = 0; v < n; v++) { const o = v * 10; vb[o] = P[3 * v]; vb[o + 1] = P[3 * v + 1]; vb[o + 2] = P[3 * v + 2]; vb[o + 3] = Nn[3 * v]; vb[o + 4] = Nn[3 * v + 1]; vb[o + 5] = Nn[3 * v + 2]; if (paint) { vb[o + 6] = paint[2 * v]; vb[o + 7] = paint[2 * v + 1]; } vb[o + 8] = shorts[v]; }
  return { vb, ib: BODY_INDEX };
}

// ---------------------------------------------------------------- the scene
// The frame every look shares: everything that has to stay in view (every bone, the equipment, the body's outline,
// the floor under the body and the dumbbell's path), at every moment of the rep, with one camera.
const fits = new Map();
function figureFit(ex, W, H, pad, shape = "today") {
  const key = ex.id + W + "x" + H + "p" + pad + shape + JSON.stringify(ex.figure.cam); let f = fits.get(key); if (f) return f;
  const C0 = camera(ex.figure.cam), box = [1e9, 1e9, -1e9, -1e9];
  const grow = (q, r = 0) => { box[0] = Math.min(box[0], q[0] - r); box[1] = Math.min(box[1], q[1] - r); box[2] = Math.max(box[2], q[0] + r); box[3] = Math.max(box[3], q[1] + r); };
  // (a prop marked fit: false, a backdrop larger than the exercise, such as the couch stretch's sofa, may be cropped)
  const props = (ex.props || []).filter((p) => p.fit !== false).map(propSolid);
  for (let i = 0; i <= 10; i++) {
    const F = solve(ex.pose(i / 10));
    for (const pc of BONES3D) for (const side of pc.pair ? SIDES : ["R"]) { const M = modelOfF(F, pc.seg, side); for (let v = 0; v < pc.pos.length; v += 9) grow(C0.to(xf(M, [pc.pos[v], pc.pos[v + 1], pc.pos[v + 2]]))); }
    for (const p of props) { const M = p.seg ? modelOfF(F, p.seg, p.side) : null; for (let v = 0; v < p.pos.length; v += 9) grow(C0.to(M ? xf(M, p.pos.slice(v, v + 3)) : p.pos.slice(v, v + 3))); }
    for (const part of FLESH) for (const side of part.pair ? SIDES : ["R"]) for (const q of part.pts) grow(C0.to(at(F, q, side)), q[4]);
    for (const side of SIDES) for (const q of HAND[(ex.hands && ex.hands[side]) || "open"]) grow(C0.to(at(F, ["hand", ...q], side)), q[3] + 0.45);
    const P = poseBody(F, ex.pose(i / 10), undefined, influencesFor(ex, shape)); for (let v = 0; v < P.length; v += 3) grow(C0.to([P[v], P[v + 1], P[v + 2]]));
  }
  for (const q of floorQuad(ex)) grow(C0.to(q));
  for (const q of barPath(ex)) grow(C0.to(q), 3);
  const bw = box[2] - box[0], bh = box[3] - box[1], scale = Math.min((W - 2 * pad) / bw, (H - 2 * pad) / bh);
  f = { scale, ox: W / 2 - (box[0] + box[2]) / 2 * scale, oy: H / 2 - (box[1] + box[3]) / 2 * scale, box, room: [pad, pad, W - pad, H - pad] };
  fits.set(key, f); return f;
}
// The floor: the ground under the body and the equipment, a little beyond them
function floorQuad(ex) {
  let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
  for (const u of [0, 1]) {
    const F = solve(ex.pose(u));
    for (const side of SIDES) for (const n of ["heel", "toe"]) { const p = at(F, LANDMARK[n], side); x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[2]); z1 = Math.max(z1, p[2]); }
    for (const pr of ex.props || []) if (pr.backdrop && pr.fit !== false) for (const q of pr.pts) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); z0 = Math.min(z0, q[2]); z1 = Math.max(z1, q[2]); }
  }
  const m = 14; return [[x0 - m, 0, z0 - m], [x1 + m, 0, z0 - m], [x1 + m, 0, z1 + m], [x0 - m, 0, z1 + m]];
}
// The dumbbell's path through the lift, start to end (the middle of its handle), set off to one side by the exercise's
// `figure.arrow` so it never lies over the body
function barPath(ex) {
  const pr = (ex.props || []).find((p) => !p.backdrop); if (!pr) return [];
  const seg = pr.pts[0][0], c = mul(add(pr.pts[0].slice(1, 4), pr.pts[1].slice(1, 4)), 0.5);
  const out = []; for (let i = 0; i <= 12; i++) out.push(add(at(solve(ex.pose(i / 12)), [seg, ...c], pr.side || "R"), ex.figure.arrow));
  return out;
}

// One scene for one look: the renderer's interface (gl.mjs render) plus what drawFigure adds around it
export function prepareFigure(ex, opts) {
  const fig = ex.figure, W = opts.W, H = opts.H, look = opts.look, pad = opts.pad ?? 8, shape = opts.shape || "today";
  const fit = figureFit(ex, W, H, pad, shape), Cam = camera(fig.cam, fit.scale, fit.ox, fit.oy), V = Cam.V;
  const view3 = new Float32Array([V[0][0], V[1][0], V[2][0], V[0][1], V[1][1], V[2][1], V[0][2], V[1][2], V[2][2]]);
  const groups = { main: new Set(ex.muscles.main), help: new Set(ex.muscles.help) };
  const roleOf = (group, side) => (!group || !fig.sides.includes(side) ? null : groups.main.has(group) ? "main" : groups.help.has(group) ? "help" : null);
  // opts.props: drawn instead of the exercise's own (kit.mjs); the fit and the hands keep the exercise's
  const props = (opts.props || ex.props || []).map((p) => ({ ...propSolid(p), fit: p.fit }));
  // the working muscles of the close-up (muscles.mjs), on the sides the figure works
  const info = study({ ...ex, sides: fig.sides }), working = info.muscles.filter((m) => !MUSCLES[m.key].hidden);
  const L0 = working.map((m) => Math.max(drawnLength(info.F0, m.key, m.side), drawnLength(info.F1, m.key, m.side)));
  const frames = new Map();
  const frame = (u) => {
    const key = Math.round(u * 1000); let f = frames.get(key); if (f) return f;
    const F = solve(ex.pose(u)), models = new Map();
    const model = (seg, side) => { const n = seg + side; let M = models.get(n); if (!M) models.set(n, M = modelOfF(F, seg, side)); return M; };
    const g = { pos: [], nrm: [], uv: [], idx: [] }, list = [], meshes = [];
    const piece = (entry, build) => { const v0 = g.pos.length / 3, i0 = g.idx.length; build(); list.push({ c: 1, fibres: 0, ...entry, first: i0 * 4, count: g.idx.length - i0, v0, nv: g.pos.length / 3 - v0 }); };
    if (look === "muscles") {
      for (const side of SIDES) {
        const hip = angles(F, side).hip.flex;
        for (const m of FIGURE_MUSCLES) {
          const role = roleOf(m.group, side), path = modelPath(F, m, side, hip);
          piece({ role: role === "help" ? "help" : "active", fill: role === "help" ? null : role ? C.main : C.body, stripes: role === "help", key: m.name, side }, () => tube(path.pts, tubeRadius(m, path.L), g));
        }
      }
    } else if (look !== "form") {
      working.forEach((m, i) => {
        const mesh = muscleMesh(F, m.key, m.side, L0[i]), v0 = g.pos.length / 3; meshes.push({ pos: mesh.pos, role: m.role });
        piece({ role: m.role === "help" ? "help" : "active", fill: m.role === "help" ? null : C.main, stripes: m.role === "help", key: m.key, side: m.side }, () => {
          g.pos.push(...mesh.pos); g.nrm.push(...mesh.nrm); g.uv.push(...mesh.uv); for (const t of mesh.idx) g.idx.push(t + v0);
        });
      });
    }
    for (const p of props) {
      const M = p.seg ? model(p.seg, p.side) : null;
      piece({ role: "prop", fill: p.colour || (p.backdrop ? C.bench : C.bell), mat: p.mat, stripes: false, key: "prop", backdrop: p.backdrop, fit: p.fit }, () => {
        const v0 = g.pos.length / 3;
        for (let v = 0; v < p.pos.length; v += 3) { const q = p.pos.slice(v, v + 3); g.pos.push(...(M ? xf(M, q) : q)); g.nrm.push(...(M ? xf(M, p.nrm.slice(v, v + 3), 0) : p.nrm.slice(v, v + 3))); g.uv.push(0.5, 0, 0, 0); }
        for (let t = 0; t < p.pos.length / 3; t++) g.idx.push(v0 + t);
      });
    }
    const n = g.pos.length / 3, vb = new Float32Array(n * 10);
    for (let v = 0; v < n; v++) vb.set([g.pos[3 * v], g.pos[3 * v + 1], g.pos[3 * v + 2], g.nrm[3 * v], g.nrm[3 * v + 1], g.nrm[3 * v + 2], g.uv[4 * v], g.uv[4 * v + 1], g.uv[4 * v + 2], g.uv[4 * v + 3]], v * 10);
    let body = null;
    if (FIGURE_LOOKS[look].body) { const P = poseBody(F, ex.pose(u), undefined, influencesFor(ex, shape)); body = bodyBuffer(P, look === "painted" ? paintMuscles(P, meshes) : null, shape); }
    f = { F, model, muscles: { vb, ib: new Uint32Array(g.idx), list }, body }; frames.set(key, f); return f;
  };
  return { ex, look, shape, W, H, k: opts.k || 2, fit, C: Cam, view3, frame, patches: {}, drawSegs: null, focusSegs: null, idCycle: true, clear: true,
    body: FIGURE_LOOKS[look].body || null, skin: look === "form" ? C.formSurface : C.surface, veil: C.veil,
    floor: floorQuad(ex), path: barPath(ex), lookName: "figure" };
}

// Draw one moment: the floor, the outline (shell), the WebGL picture, then the dumbbell's path with its arrow
export function drawFigure(R, out, sc, u, phase) {
  const ctx = out.getContext("2d"), sx = out.width / sc.W, sy = out.height / sc.H, C = sc.colors ? { ...COLOURS, ...sc.colors } : COLOURS;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = sc.bgColor || LOOKS.figure.bg; ctx.fillRect(0, 0, out.width, out.height);
  ctx.setTransform(sx, 0, 0, sy, 0, 0); ctx.lineJoin = "round"; ctx.lineCap = "round";
  const to = (p) => sc.C.to(p);
  // the floor: the band of the floor plane under the body and the equipment, across the whole panel (the camera never
  // rolls, so lines of equal depth on the floor are level on screen), its front edge drawn as a line
  const fy = sc.floor.map((p) => to(p)[1]), y0 = Math.min(...fy), y1 = Math.max(...fy);
  if (sc.groundPaint) sc.groundPaint(ctx, sc, y0, y1);                              // another ground (sheet.mjs GROUND_LOOKS)
  else {
    ctx.fillStyle = C.floor; ctx.fillRect(0, y0, sc.W, sc.H - y0);
    ctx.beginPath(); ctx.moveTo(0, y1); ctx.lineTo(sc.W, y1); ctx.strokeStyle = C.floorLine; ctx.lineWidth = 1.2; ctx.stroke();
  }
  const fr = sc.frame(u);
  if (sc.underlay) { ctx.save(); sc.underlay(ctx, fr, u, sc); ctx.restore(); }      // stage 7: the contact shadow on the floor, under the picture
  if (sc.look === "shell") {
    const parts = skinParts(fr.F, sc.C, sc.ex), groups = {};
    const near = sc.C.to(fr.F.P.femurR)[2] >= sc.C.to(fr.F.P.femurL)[2] ? "R" : "L";
    for (const p of parts) (groups[p.group] ||= []).push(p);
    const items = Object.entries(groups).map(([name, ps]) => {
      const far = /[RL]$/.test(name) && !name.endsWith(near);
      return { far, z: ps.reduce((a, p) => a + p.z, 0) / ps.length + (name === "trunk" || name === "head" ? 0 : far ? -6 : 6), path: new Path2D(ps.map((p) => p.d).join("")) };
    }).sort((a, b) => a.z - b.z);
    for (const it of items) { ctx.strokeStyle = C.skinLine; ctx.lineWidth = 1.6; ctx.stroke(it.path); ctx.fillStyle = it.far ? C.skinFar : C.skin; ctx.fill(it.path); }
  }
  R.render(out, sc, u, sc.lookName || "figure", sc.register || "schematic");
  // the dumbbell's path, start to end, with ticks at both ends and the arrow pointing the way it is moving now (stage 4's
  // moving camera fades it out as it moves in to the muscles)
  const pathAlpha = sc.pathAlpha ?? 1;
  if (pathAlpha <= 0) return;
  ctx.setTransform(sx, 0, 0, sy, 0, 0);
  const q = sc.path.map(to), dir = phase === "lower" ? -1 : 1;
  const tip = dir > 0 ? q[q.length - 1] : q[0], back = dir > 0 ? q[q.length - 3] : q[2], t = unit([tip[0] - back[0], tip[1] - back[1], 0]), s = 7;
  const line = () => { ctx.beginPath(); q.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.stroke(); };
  const ticks = () => { for (const [a, b] of [[q[0], q[1]], [q[q.length - 1], q[q.length - 2]]]) {
    const t = unit([b[0] - a[0], b[1] - a[1], 0]); ctx.beginPath(); ctx.moveTo(a[0] - t[1] * 5, a[1] + t[0] * 5); ctx.lineTo(a[0] + t[1] * 5, a[1] - t[0] * 5); ctx.stroke();
  } };
  const head = () => { ctx.beginPath(); ctx.moveTo(tip[0] + t[0] * 2, tip[1] + t[1] * 2); ctx.lineTo(tip[0] - t[0] * s - t[1] * s * 0.6, tip[1] - t[1] * s + t[0] * s * 0.6); ctx.lineTo(tip[0] - t[0] * s + t[1] * s * 0.6, tip[1] - t[1] * s - t[0] * s * 0.6); ctx.closePath(); };
  // with sc.pathHalo (a colour), a light band under the line, its ticks and its arrow first, so the path reads where it
  // crosses something dark (the bench's legs); the contact marks are drawn the same way
  if (sc.pathHalo) {
    ctx.strokeStyle = sc.pathHalo; ctx.globalAlpha = 0.9 * pathAlpha; ctx.lineWidth = 5; line(); ticks(); head(); ctx.stroke();
  }
  ctx.strokeStyle = C.arrow; ctx.globalAlpha = 0.85 * pathAlpha; ctx.lineWidth = 2;
  line(); ticks();
  ctx.fillStyle = C.arrow; head(); ctx.fill();
  // say what the line is: beside the end of the lift, else its middle, else its start, on the first side where the words
  // fit in the panel and clear the line itself
  if (sc.pathLabel === false) { ctx.globalAlpha = 1; return; }
  const label = "dumbbell's path";
  ctx.font = "600 11px -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"; ctx.textBaseline = "middle"; ctx.textAlign = "left";
  const w = ctx.measureText(label).width, spots = [];
  for (const a of [q[q.length - 1], q[Math.floor(q.length / 2)], q[0]]) spots.push([a[0] + 10, a[1]], [a[0] - 10 - w, a[1]]);
  const clear = ([x, y]) => x >= 4 && x + w <= sc.W - 4 && y >= 10 && y <= sc.H - 10 && q.every((p) => p[0] < x - 4 || p[0] > x + w + 4 || Math.abs(p[1] - y) > 10);
  const at = spots.find(clear) || spots[0];
  ctx.fillText(label, at[0], at[1]);
  ctx.globalAlpha = 1;
}

// What is on screen at moment u, for check.mjs: every bone, prop and outline circle's box, in panel px
export function figureBox(sc, u) {
  const F = solve(sc.ex.pose(u)), box = [1e9, 1e9, -1e9, -1e9], grow = (q, r = 0) => { box[0] = Math.min(box[0], q[0] - r); box[1] = Math.min(box[1], q[1] - r); box[2] = Math.max(box[2], q[0] + r); box[3] = Math.max(box[3], q[1] + r); };
  for (const pc of BONES3D) for (const side of pc.pair ? SIDES : ["R"]) { const M = modelOfF(F, pc.seg, side); for (let v = 0; v < pc.pos.length; v += 3) grow(sc.C.to(xf(M, [pc.pos[v], pc.pos[v + 1], pc.pos[v + 2]]))); }
  const fr = sc.frame(u); const P = poseBody(F, sc.ex.pose(u), undefined, influencesFor(sc.ex, sc.shape)); for (let v = 0; v < P.length; v += 3) grow(sc.C.to([P[v], P[v + 1], P[v + 2]]));
  for (const m of fr.muscles.list) if (m.role === "prop" && m.fit !== false) for (let v = m.v0; v < m.v0 + m.nv; v++) grow(sc.C.to([fr.muscles.vb[v * 10], fr.muscles.vb[v * 10 + 1], fr.muscles.vb[v * 10 + 2]]));
  for (const part of FLESH) for (const side of part.pair ? SIDES : ["R"]) for (const q of part.pts) grow(sc.C.to(at(F, q, side)), q[4] * sc.fit.scale);
  return box;
}
export { MODEL as MODEL_NAMES };
