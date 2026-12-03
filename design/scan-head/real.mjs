// Stage 4: the working muscles as real surfaces (BodyParts3D, posed by surface.mjs), on their own bones (BodyParts3D
// too), with the rest of the person receding: the skeleton's other bones quiet, the body (MakeHuman, skin.mjs) a veil or
// an outline. Scenes for gl.mjs's renderer, built on stage 3's figure (figure.mjs) for its camera, framing, props,
// floor and the dumbbell's path. No DOM here except the canvases the page hands in.
import { prepareFigure, drawFigure } from "./figure.mjs";
import { SURFACES, REAL_BONES, poseSurface, poseBone, normals, binding, bindingSteps, fibreCount } from "./surface.mjs";
import { solve, camera, study } from "./engine.mjs";
import { muscleMesh, drawnLength } from "./mesh.mjs";
import { MUSCLES } from "./muscles.mjs";
import { BODY_PART } from "./skin.mjs";
import { LOOKS } from "./gl.mjs";

const GREEN = "#3ddc97", BONE = LOOKS.figure.bone;
// fibre lines in the second round: strong enough on the main muscles' solid green to show which way the fibres run;
// none on a helping muscle: lines along it cross its stripes into a grid, and the stripes say "helping" (looked at both)
const MAIN_FIBRES = 0.5, HELP_FIBRES = 0;
export const COMPOSITIONS = {
  see: { label: "A · See-through body", note: "only the working muscles and their bones, inside a faint body", veil: { color: "#c9d0da", alpha: 0.3, ink: "#aab3bf" }, restOfSkeleton: false },
  bones: { label: "B · On the skeleton", note: "the working muscles on the whole skeleton, the rest of it quiet; the body only an outline", veil: { color: "#c9d0da", alpha: 0, ink: "#6b7482" }, restOfSkeleton: true },
  close: { label: "C · Close-up beside the whole person", note: "the working muscles up close, the whole rep small beside them", veil: { color: "#c9d0da", alpha: 0, ink: "#6b7482" } },
};

// The working muscles of an exercise on the sides its figure works: [{ key, side, role, surfaces }] (a muscle may be
// several surfaces: the rhomboids are major and minor)
export function workingOf(ex) {
  const info = study({ ...ex, sides: ex.figure.sides });
  return info.muscles.map((m) => ({ ...m, surfaces: SURFACES.filter((s) => s.key === m.key) })).filter((m) => m.surfaces.length);
}
// The bones in question: the segments the working surfaces ride at their ends or touch (footprints), per side
export function bonesInQuestion(work) {
  const segs = new Set();
  for (const m of work) for (const s of m.surfaces) {
    const b = binding(s);
    // (the ulna frame's bone is drawn on the forearm: BodyParts3D's ulna)
    const drawn = (seg) => (seg === "ulna" ? "forearm" : seg);
    for (const [o, i] of b.ends) { segs.add(drawn(o) + m.side); segs.add(drawn(i) + m.side); }
    for (const seg of Object.keys(s.foot)) segs.add(drawn(seg) + m.side);
  }
  // the spine's three segments are one fit and one picture: any of them in question brings the others
  for (const side of ["R", "L"]) if (["thorax", "lumbar", "neck"].some((g) => segs.has(g + side))) for (const g of ["thorax", "lumbar", "neck"]) segs.add(g + side);
  return segs;
}
// BodyParts3D's pelvis holds both hip bones and the sacrum, and its spine is whole: drawn once, unmirrored. Everything
// else is the right side's bone, mirrored for the left.
const AXIAL = new Set(["pelvis", "thorax", "lumbar", "neck"]);
function realBonesFor(segs) {
  const out = [];
  for (const b of REAL_BONES) {
    if (AXIAL.has(b.seg)) {
      if (segs.has(b.seg + "R") || segs.has(b.seg + "L")) out.push({ bone: b, side: "R" });
    } else for (const side of ["R", "L"]) if (segs.has(b.seg + side) || (b.seg === "patella" && segs.has("tibia" + side))) out.push({ bone: b, side });
  }
  return out;
}
// The skeleton's own pieces a measured bone replaces (they are not drawn): the bones in question, but for the left
// ribs and the breastbone (BodyParts3D's right ribs only are used, and its breastbone has no rib cartilage)
function replaced(segs) {
  return (pc, side) => {
    if (AXIAL.has(pc.seg)) {
      if (!(segs.has(pc.seg + "R") || segs.has(pc.seg + "L"))) return true;
      if (pc.part === "sternum" || /^rib\d+L$/.test(pc.part) || pc.part === "disc" || /^C[1-6]$/.test(pc.part)) return true;
      return false;
    }
    return !segs.has(pc.seg + side);
  };
}

// ---------------------------------------------------------------- one frame's buffers
// drawn: the second round's fibre lines and tendons (each vertex's place along and across its strands); the first round
// has neither, and is kept as it was
function buffers(F, work, bones, props, drawn = false) {
  const items = [];
  let nv = 0, ni = 0;
  const posed = [];
  for (const m of work) for (const s of m.surfaces) {
    const uv = drawn ? new Float32Array(s.pos.length / 3 * 4) : null, P = poseSurface(F, s, m.side, undefined, uv), N = normals(P, s.idx, m.side);
    posed.push({ P, N, uv, idx: s.idx, entry: { role: m.role === "help" ? "help" : "active", fill: m.role === "help" ? null : GREEN, stripes: m.role === "help", key: m.key, group: m.group, name: s.name, side: m.side,
      fibres: drawn ? fibreCount(s) : 0, ...(drawn ? { fibreAlpha: m.role === "help" ? HELP_FIBRES : MAIN_FIBRES } : {}) } });
  }
  for (const { bone, side } of bones) {
    const P = poseBone(F, bone, side), N = normals(P, bone.idx, side);
    posed.push({ P, N, idx: bone.idx, entry: { role: "bone", fill: BONE, stripes: false, key: "bone", name: bone.name, side } });
  }
  for (const p of posed) { nv += p.P.length / 3; ni += p.idx.length; }
  const pv = props ? props.nv : 0, pi = props ? props.ni : 0;
  const vb = new Float32Array((nv + pv) * 10), ib = new Uint32Array(ni + pi);
  let vo = 0, io = 0;
  for (const p of posed) {
    const n = p.P.length / 3;
    for (let v = 0; v < n; v++) {
      const o = (vo + v) * 10; vb[o] = p.P[3 * v]; vb[o + 1] = p.P[3 * v + 1]; vb[o + 2] = p.P[3 * v + 2]; vb[o + 3] = p.N[3 * v]; vb[o + 4] = p.N[3 * v + 1]; vb[o + 5] = p.N[3 * v + 2];
      if (p.uv) { vb[o + 6] = p.uv[4 * v]; vb[o + 7] = p.uv[4 * v + 1]; vb[o + 8] = p.uv[4 * v + 2]; vb[o + 9] = p.uv[4 * v + 3]; } else vb[o + 6] = 0.5;
    }
    for (let t = 0; t < p.idx.length; t++) ib[io + t] = p.idx[t] + vo;
    items.push({ c: 1, fibres: 0, ...p.entry, first: io * 4, count: p.idx.length, v0: vo, nv: n });
    vo += n; io += p.idx.length;
  }
  if (props) {
    vb.set(props.vb, vo * 10);
    for (let t = 0; t < props.ib.length; t++) ib[io + t] = props.ib[t] + vo;
    for (const it of props.list) items.push({ ...it, first: (io + it.first / 4) * 4, v0: vo + it.v0 });
  }
  return { vb, ib, list: items, posed };
}
// the props (dumbbell, bench) out of a stage 3 frame's buffers, renumbered from zero
function propsOf(mm) {
  const list = mm.list.filter((m) => m.role === "prop"); if (!list.length) return null;
  const v0 = Math.min(...list.map((m) => m.v0)), v1 = Math.max(...list.map((m) => m.v0 + m.nv));
  const i0 = Math.min(...list.map((m) => m.first / 4)), i1 = Math.max(...list.map((m) => m.first / 4 + m.count));
  const vb = mm.vb.slice(v0 * 10, v1 * 10), ib = new Uint32Array(i1 - i0);
  for (let t = 0; t < ib.length; t++) ib[t] = mm.ib[i0 + t] - v0;
  return { vb, ib, nv: v1 - v0, ni: i1 - i0, list: list.map((m) => ({ ...m, first: (m.first / 4 - i0) * 4, v0: m.v0 - v0 })) };
}

// ---------------------------------------------------------------- scenes
// The whole person (compositions A and B, and C's small figure): stage 3's frame and camera, its body as a veil
// A long preparation in steps: each *Steps generator yields wherever its caller may let a frame through (the player, so
// the page keeps answering while the model is prepared, player.mjs); run() takes every step at once, for everyone else
export function run(steps) { for (;;) { const r = steps.next(); if (r.done) return r.value; } }
export const prepareReal = (ex, opts) => run(prepareRealSteps(ex, opts));
export function* prepareRealSteps(ex, { W, H, k = 2, comp = "see", shape = "today", props = null }) {
  const base = prepareFigure(ex, { W, H, look: "form", k, shape, props }), work = workingOf(ex); yield;
  for (const m of work) for (const s of m.surfaces) yield* bindingSteps(s);       // each surface bound to its bones (kept)
  const segs = bonesInQuestion(work), bones = realBonesFor(segs);
  const frames = new Map();
  const frame = (u) => {
    const key = Math.round(u * 1000); let f = frames.get(key); if (f) return f;
    const f0 = base.frame(u), mm = buffers(f0.F, work, bones, propsOf(f0.muscles));
    f = { F: f0.F, model: f0.model, muscles: mm, body: f0.body }; frames.set(key, f); return f;
  };
  return { ...base, frame, figureFrame: base.frame, comp, work, segs, bones, body: "ghost", veil: COMPOSITIONS[comp].veil, quietBones: true,
    drawPiece: COMPOSITIONS[comp].restOfSkeleton === false ? () => false : replaced(segs), register: "real", lookName: "figure" };
}
// The close-up: the working muscles and their bones over the whole rep, with the exercise's close-up camera; nothing
// else but the body's outline (the equipment and the other bones are in the small figure beside it)
export function prepareClose(ex, { W, H, k = 2, pad = 10 }) {
  const work = workingOf(ex), segs = bonesInQuestion(work), bones = realBonesFor(segs), cam = ex.closeUp.cam, C0 = camera(cam);
  const box = [1e9, 1e9, -1e9, -1e9];
  for (let i = 0; i <= 6; i++) {
    const F = solve(ex.pose(i / 6)), mm = buffers(F, work, [], null);
    for (const p of mm.posed) for (let v = 0; v < p.P.length; v += 12) { const q = C0.to([p.P[v], p.P[v + 1], p.P[v + 2]]); box[0] = Math.min(box[0], q[0]); box[1] = Math.min(box[1], q[1]); box[2] = Math.max(box[2], q[0]); box[3] = Math.max(box[3], q[1]); }
  }
  const bw = box[2] - box[0], bh = box[3] - box[1], scale = Math.min((W - 2 * pad) / bw, (H - 2 * pad - 18) / bh);
  const fit = { scale, ox: W / 2 - (box[0] + box[2]) / 2 * scale, oy: (H - 18) / 2 - (box[1] + box[3]) / 2 * scale };
  const Cam = camera(cam, fit.scale, fit.ox, fit.oy), V = Cam.V;
  const view3 = new Float32Array([V[0][0], V[1][0], V[2][0], V[0][1], V[1][1], V[2][1], V[0][2], V[1][2], V[2][2]]);
  const base = prepareFigure(ex, { W, H, look: "form", k });          // for the body (the veil's outline) and the props
  const frames = new Map();
  const frame = (u) => {
    const key = Math.round(u * 1000); let f = frames.get(key); if (f) return f;
    const f0 = base.frame(u), mm = buffers(f0.F, work, bones, null);
    f = { F: f0.F, model: f0.model, muscles: mm, body: f0.body }; frames.set(key, f); return f;
  };
  return { ex, W, H, k, fit, C: Cam, view3, frame, patches: {}, drawSegs: new Set(), focusSegs: null, idCycle: true, clear: true, body: "ghost",
    veil: COMPOSITIONS.close.veil, quietBones: true, drawPiece: replaced(segs), register: "real", lookName: "figure", work, segs, bones };
}
// Draw one moment of a composition into `out`. C: the close-up on the left, the whole person small on the right
export function drawReal(R, out, sc, u, phase, extra) {
  if (sc.comp === "move") { const at = moveAt(sc, extra.w, u); drawFigure(R, out, at, u, phase); if (sc.framing) drawLabels(out, at, u); return; }
  if (sc.comp !== "close") return drawFigure(R, out, sc, u, phase);
  const { close, small, cv1, cv2 } = extra, ctx = out.getContext("2d");
  R.render(prepBg(cv1, close), close, u, "figure", "real");
  drawFigure(R, cv2, small, u, phase);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = LOOKS.figure.bg; ctx.fillRect(0, 0, out.width, out.height);
  ctx.drawImage(cv1, 0, 0); ctx.drawImage(cv2, cv1.width, 0);
  ctx.fillStyle = "#2a313c"; ctx.fillRect(cv1.width, 0, Math.max(1, Math.round(out.width / sc.W)), out.height);
}
function prepBg(cv, sc) { const c = cv.getContext("2d"); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = LOOKS.figure.bg; c.fillRect(0, 0, cv.width, cv.height); return cv; }
// The split for composition C at a panel size: [close-up width, figure width]
export const closeSplit = (W) => { const a = Math.round(W * 0.62); return [a, W - a]; };

// ---------------------------------------------------------------- the comparison: today's path-built shape and the real surface
// One muscle at the start of the lift (u = 0), on the right side, with the bones its ends ride on; both versions framed
// alike so they can be laid side by side. kind: "path" (mesh.mjs on the skeleton's bones) or "real" (BodyParts3D on its own)
export function prepareCompare(ex, key, kind, { W, H, k = 2, pad = 12 }) {
  const surfs = SURFACES.filter((s) => s.key === key), work = [{ key, side: "R", role: "active", surfaces: surfs }];
  const segs = bonesInQuestion(work), bones = realBonesFor(segs), F = solve(ex.pose(0)), F1 = solve(ex.pose(1));
  const L0 = Math.max(drawnLength(F, key, "R"), drawnLength(F1, key, "R")), path = muscleMesh(F, key, "R", L0);
  const real = buffers(F, work, bones, null);
  const cam = ex.closeUp.cam, C0 = camera(cam), box = [1e9, 1e9, -1e9, -1e9];
  const grow = (x, y, z) => { const q = C0.to([x, y, z]); box[0] = Math.min(box[0], q[0]); box[1] = Math.min(box[1], q[1]); box[2] = Math.max(box[2], q[0]); box[3] = Math.max(box[3], q[1]); };
  for (const p of real.posed.filter((p) => p.entry.role !== "bone")) for (let v = 0; v < p.P.length; v += 3) grow(p.P[v], p.P[v + 1], p.P[v + 2]);
  for (let v = 0; v < path.pos.length; v += 3) grow(path.pos[v], path.pos[v + 1], path.pos[v + 2]);
  const m = 0.25 * Math.max(box[2] - box[0], box[3] - box[1]); box[0] -= m; box[1] -= m; box[2] += m; box[3] += m;
  const scale = Math.min((W - 2 * pad) / (box[2] - box[0]), (H - 2 * pad) / (box[3] - box[1]));
  const fit = { scale, ox: W / 2 - (box[0] + box[2]) / 2 * scale, oy: H / 2 - (box[1] + box[3]) / 2 * scale };
  const Cam = camera(cam, fit.scale, fit.ox, fit.oy), V = Cam.V;
  const view3 = new Float32Array([V[0][0], V[1][0], V[2][0], V[0][1], V[1][1], V[2][1], V[0][2], V[1][2], V[2][2]]);
  let mm;
  if (kind === "real") mm = real;
  else {
    const n = path.pos.length / 3, vb = new Float32Array(n * 10);
    for (let v = 0; v < n; v++) vb.set([path.pos[3 * v], path.pos[3 * v + 1], path.pos[3 * v + 2], path.nrm[3 * v], path.nrm[3 * v + 1], path.nrm[3 * v + 2], path.uv[4 * v], path.uv[4 * v + 1], path.uv[4 * v + 2], path.uv[4 * v + 3]], v * 10);
    mm = { vb, ib: new Uint32Array(path.idx), list: [{ c: 1, fibres: 0, role: "active", fill: GREEN, stripes: false, key, side: "R", first: 0, count: path.idx.length, v0: 0, nv: n }] };
  }
  const models = new Map(), modelOf = (seg, side) => { const n = seg + side; let M = models.get(n); if (!M) models.set(n, M = modelMat(F, seg, side)); return M; };
  const ends = new Set([...segs].map((s) => s.slice(0, -1)));
  const fr = { F, model: modelOf, muscles: mm, body: null };
  return { ex, W, H, k, fit, C: Cam, view3, frame: () => fr, patches: {}, idCycle: true, clear: true, body: null,
    // path: the skeleton's own bones the muscle rides on, in full; real: BodyParts3D's bones, and none of the skeleton's
    drawSegs: kind === "path" ? new Set([...segs].filter((s) => s.endsWith("R"))) : new Set(), drawPiece: kind === "path" ? (pc) => ends.has(pc.seg) : () => false,
    quietBones: false, register: "real", lookName: "figure" };
}
import { modelOfF as modelMat } from "./gl.mjs";

// ---------------------------------------------------------------- second round: one camera that moves in and out
// The whole person does one rep (or two), then the camera moves in to the working muscles and their bones for the next,
// and back out, in one loop. VERSIONS: how long each framing lasts and how the camera gets between them.
export const VERSIONS = {
  glide: { label: "Glide", note: "one rep whole, one rep close; the camera glides in and out over the pause at the bottom", reps: ["whole", "close"], glide: 1.4 },
  cut: { label: "Cut", note: "one rep whole, one rep close; a cut at the bottom", reps: ["whole", "close"], glide: 0 },
  long: { label: "Glide, two reps whole", note: "two reps whole, one close; the same glide", reps: ["whole", "whole", "close"], glide: 1.4 },
};
export const GROUNDS = {
  // gl: the look's colours this picture changes. Its tendons are a pale tint of the muscles' green, so a tendon reads as
  // the muscle's own end rather than as more bone (stage 3's look draws them in the bones' grey); paper's bones are ivory
  dark: { look: "figure", bg: LOOKS.figure.bg, veil: { color: "#c9d0da", alpha: 0.3, ink: "#aab3bf" }, closeVeil: 0.1,
    gl: { tendon: "#cfeadf", tendonShade: "#86ad9e" } },
  paper: { look: "paper", bg: LOOKS.paper.bg, veil: { color: "#7d7466", alpha: 0.16, ink: "#9c917f" }, closeVeil: 0.07,
    gl: { tendon: "#cfe8dc", tendonShade: "#94b9a8" },
    colors: { floor: "#e7dfd0", floorLine: "#cbbfa9", arrow: "#3b342a" } },
};
// the close framing's camera, where it differs from the stage 2 close-up's. The row: from behind and to the right, from
// above (stage 2's is further round and higher, which hides the arm behind the shoulder blade); the lat shows as a sheet
// from the pelvis to the armpit, and the upper arm and forearm swing beside it
const MOVE_CAM = { sarow: { yaw: 60, pitch: 28 } };
const ease = (x) => { const v = Math.max(0, Math.min(1, x)); return v * v * (3 - 2 * v); };
// How far in the camera is at time t (s): 0 the whole person, 1 the close framing. The moves are centred on the middle
// of the pause at the bottom (the end of one rep and the start of the next, where nothing moves)
export function closeness(ex, version, t) {
  const V = VERSIONS[version], { lower, bottom, lift, top } = ex.tempo, T = lower + bottom + lift + top, R = V.reps.length, loop = R * T;
  const x = ((t % loop) + loop) % loop, h = V.glide / 2, i = V.reps.indexOf("close");
  const ramp = (d) => (h === 0 ? (d >= 0 ? 1 : 0) : ease((d + h) / (2 * h)));
  // rep k runs from k*T (the lift starts) to (k+1)*T; its bottom pause is the last `bottom` seconds before that
  const cIn = i * T - bottom / 2, cOut = (i + 1) * T - bottom / 2;
  let w = 0;
  for (const shift of [-loop, 0, loop]) w = Math.max(w, ramp(x + shift - cIn) - ramp(x + shift - cOut));
  return w;
}
export const loopLength = (ex, version) => { const { lower, bottom, lift, top } = ex.tempo; return VERSIONS[version].reps.length * (lower + bottom + lift + top); };
// the close framing's fit: the working muscles and the weight in the hands over the whole rep, with the close camera
function* closeFitSteps(ex, work, cam, W, H, pad, held) {
  const C0 = camera(cam), box = [1e9, 1e9, -1e9, -1e9], grow = (x, y, z) => { const q = C0.to([x, y, z]); box[0] = Math.min(box[0], q[0]); box[1] = Math.min(box[1], q[1]); box[2] = Math.max(box[2], q[0]); box[3] = Math.max(box[3], q[1]); };
  for (let i = 0; i <= 6; i++) {
    const F = solve(ex.pose(i / 6)), mm = buffers(F, work, [], null);
    for (const p of mm.posed) for (let v = 0; v < p.P.length; v += 12) grow(p.P[v], p.P[v + 1], p.P[v + 2]);
    const hm = held(i / 6);
    for (const m of hm.list) if (m.role === "prop" && !m.backdrop) for (let v = m.v0; v < m.v0 + m.nv; v++) grow(hm.vb[10 * v], hm.vb[10 * v + 1], hm.vb[10 * v + 2]);
    yield;
  }
  const bw = box[2] - box[0], bh = box[3] - box[1], scale = Math.min((W - 2 * pad) / bw, (H - 2 * pad - 18) / bh);
  return { scale, ox: W / 2 - (box[0] + box[2]) / 2 * scale, oy: (H - 18) / 2 - (box[1] + box[3]) / 2 * scale };
}
// A camera between two framings: yaw and pitch turn evenly, the scale changes evenly in ratio, and a point midway
// between the two framings' centres slides evenly across the screen. At w = 0 and 1 it is exactly each framing.
export function between(a, b, w) {
  const cam = { yaw: a.cam.yaw + (b.cam.yaw - a.cam.yaw) * w, pitch: (a.cam.pitch || 0) + ((b.cam.pitch || 0) - (a.cam.pitch || 0)) * w };
  if (a.cam.roll || b.cam.roll) cam.roll = (a.cam.roll || 0) + ((b.cam.roll || 0) - (a.cam.roll || 0)) * w;
  const scale = Math.exp(Math.log(a.fit.scale) + (Math.log(b.fit.scale) - Math.log(a.fit.scale)) * w);
  const A = a.anchor.map((v, i) => v + (b.anchor[i] - v) * w), S = [0, 1].map((i) => a.screen[i] + (b.screen[i] - a.screen[i]) * w);
  const q = camera(cam).to(A), fit = { scale, ox: S[0] - q[0] * scale, oy: S[1] - q[1] * scale };   // camera(cam).to gives [x, -y]
  const C = camera(cam, fit.scale, fit.ox, fit.oy), V = C.V;
  return { cam, fit, C, view3: new Float32Array([V[0][0], V[1][0], V[2][0], V[0][1], V[1][1], V[2][1], V[0][2], V[1][2], V[2][2]]) };
}
// The moving picture: composition A's drawing (only the working muscles and their bones, in a faint body), in the
// second round's register, on a ground (dark or paper)
export const prepareMove = (ex, opts) => run(prepareMoveSteps(ex, opts));
export function* prepareMoveSteps(ex, { W, H, k = 2, version = "glide", ground = "dark", pad = 12, framing = null, names = null, shape = "today", props = null }) {
  const base = yield* prepareRealSteps(ex, { W, H, k, comp: "see", shape, props }), G = GROUNDS[ground];
  const frames = new Map(), work = base.work, bones = base.bones;
  const frame = (u) => {
    const key = Math.round(u * 1000); let f = frames.get(key); if (f) return f;
    const f0 = base.figureFrame(u), mm = buffers(f0.F, work, bones, propsOf(f0.muscles), true);
    f = { F: f0.F, model: f0.model, muscles: mm, body: f0.body }; frames.set(key, f); return f;
  };
  // the two framings, each with a point to hold on screen: the middle of what it frames, at the middle of the rep
  const Fm = solve(ex.pose(0.5)), mid = (pts) => { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const p of pts) for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], p[i]); hi[i] = Math.max(hi[i], p[i]); } return lo.map((v, i) => (v + hi[i]) / 2); };
  const musclePts = [], mmMid = buffers(Fm, work, [], null);
  for (const p of mmMid.posed) for (let v = 0; v < p.P.length; v += 30) musclePts.push([p.P[v], p.P[v + 1], p.P[v + 2]]);
  const anchor = mid(musclePts); yield;
  const whole = { cam: base.cam || ex.figure.cam, fit: base.fit, anchor }, closeCam = ex.moveCam || MOVE_CAM[ex.id] || ex.closeUp.cam, close = { cam: closeCam, fit: yield* closeFitSteps(ex, work, closeCam, W, H, pad, (u) => base.figureFrame(u).muscles), anchor };
  for (const f of [whole, close]) { const q = camera(f.cam, f.fit.scale, f.fit.ox, f.fit.oy).to(f.anchor); f.screen = [q[0], q[1]]; }
  const sc = { ...base, frame, comp: "move", version, ground, whole, close, register: "anatomy", lookName: G.look, lookOverride: G.gl, bgColor: G.bg, colors: G.colors, veil: G.veil, G };
  if (framing) Object.assign(sc, yield* closeRepSteps(ex, sc, framing, anchor, names, { W, H, pad }));
  return sc;
}
// the scene as the camera stands at closeness w (0 whole, 1 close): its camera, and what is shown at that distance
export function moveAt(sc, w, u = 0.5) {
  const cam = between(sc.whole, sc.closeAt ? sc.closeAt(u) : sc.close, w), G = sc.G;
  return { ...sc, ...cam, w, hideProps: w > 0.9, benchFade: Math.min(1, w / 0.9), pathAlpha: Math.max(0, 1 - 2 * w),
    weightFade: sc.framing ? w : 0, veil: { ...G.veil, alpha: G.veil.alpha + (G.closeVeil - G.veil.alpha) * w, edge: Math.max(0, 1 - 2 * w) } };
}

// ---------------------------------------------------------------- third round: the close rep, framed on the main muscles
// The whole rep teaches the movement; the close rep's job is the muscle. So close in, the main muscles (right side) fill
// the panel and may leave it at the ends of the rep, the camera turns to the view that separates them, the main muscles
// are named, and the weight goes quiet. Two framings:
export const FRAMINGS = {
  fixed: { label: "Tight, still", note: "the camera stops close on the main muscles; at the ends of the rep some of them leave the frame" },
  follow: { label: "Tight, following", note: "the camera follows the main muscles through the rep and zooms with them, so all of them stay in frame" },
};
// the close rep's camera, per exercise: the view that separates the main muscles (chosen by looking; design/muscle-visuals.md)
export const CLOSE_CAM = { gobletsquat: { yaw: -140, pitch: 15 }, sarow: { yaw: 60, pitch: 28 } };
const CAPTION_PX = 18;
// the main muscles' extent on screen at moment u, with camera C (box [x0, y0, x1, y1]), both sides
export function mainBox(sc, u, C) {
  const box = [1e9, 1e9, -1e9, -1e9];
  for (const p of sc.frame(u).muscles.posed) if (p.entry.role === "active")
    for (let v = 0; v < p.P.length; v += 6) { const q = C.to([p.P[v], p.P[v + 1], p.P[v + 2]]); box[0] = Math.min(box[0], q[0]); box[1] = Math.min(box[1], q[1]); box[2] = Math.max(box[2], q[0]); box[3] = Math.max(box[3], q[1]); }
  return box;
}
// What is in front at every 2 px cell of the panel with camera C at moment u: each surface's triangles rasterised, the
// weight's too (not the bench), keeping the nearest; for a muscle, whether that point is its pale tendon (as the shader
// decides it). Used to place the labels, and by the check
// over: body parts (skin.mjs BODY_PART, e.g. "forearmR") whose skin is drawn over the muscles, so a muscle behind them is
// not seen (owner -2): the still loop's labels pass the arms, which may hang in front of the thighs (batch 1)
export function coverMap(sc, C, u, W, H, over = null) {
  const CELL = 2, gw = Math.ceil(W / CELL), gh = Math.ceil(H / CELL), fr = sc.frame(u), { vb, ib, list } = fr.muscles, n = vb.length / 10;
  const front = new Float32Array(gw * gh).fill(-Infinity), owner = new Int16Array(gw * gh).fill(-1), tendon = new Uint8Array(gw * gh);
  const fill = (vb, X, Y, Z, a, b, c, li, m) => {
    const d = (Y[b] - Y[c]) * (X[a] - X[c]) + (X[c] - X[b]) * (Y[a] - Y[c]);
    if (!d) return;
    const x0 = Math.max(0, Math.floor(Math.min(X[a], X[b], X[c]))), x1 = Math.min(gw - 1, Math.ceil(Math.max(X[a], X[b], X[c])));
    const y0 = Math.max(0, Math.floor(Math.min(Y[a], Y[b], Y[c]))), y1 = Math.min(gh - 1, Math.ceil(Math.max(Y[a], Y[b], Y[c])));
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const px = x + 0.5, py = y + 0.5, l1 = ((Y[b] - Y[c]) * (px - X[c]) + (X[c] - X[b]) * (py - Y[c])) / d, l2 = ((Y[c] - Y[a]) * (px - X[c]) + (X[a] - X[c]) * (py - Y[c])) / d, l3 = 1 - l1 - l2;
      if (l1 < 0 || l2 < 0 || l3 < 0) continue;
      const z = l1 * Z[a] + l2 * Z[b] + l3 * Z[c], k = y * gw + x;
      if (z <= front[k]) continue;
      front[k] = z; owner[k] = li;
      if (!m) { tendon[k] = 0; continue; }
      const at = (o) => l1 * vb[10 * a + o] + l2 * vb[10 * b + o] + l3 * vb[10 * c + o], along = at(6);
      tendon[k] = m.role !== "bone" && m.role !== "prop" && (along < at(8) || along > 1 - at(9)) ? 1 : 0;
    }
  };
  const project = (vb) => { const k = vb.length / 10, X = new Float32Array(k), Y = new Float32Array(k), Z = new Float32Array(k); for (let i = 0; i < k; i++) { const q = C.to([vb[10 * i], vb[10 * i + 1], vb[10 * i + 2]]); X[i] = q[0] / CELL; Y[i] = q[1] / CELL; Z[i] = q[2]; } return [X, Y, Z]; };
  const [X, Y, Z] = project(vb);
  list.forEach((m, li) => { if (!m.backdrop) for (let t = m.first / 4, e = t + m.count; t < e; t += 3) fill(vb, X, Y, Z, ib[t], ib[t + 1], ib[t + 2], li, m); });
  if (over && fr.body) { const B = fr.body, [BX, BY, BZ] = project(B.vb); for (let t = 0; t < B.ib.length; t += 3) if (over.has(BODY_PART[B.ib[t]])) fill(B.vb, BX, BY, BZ, B.ib[t], B.ib[t + 1], B.ib[t + 2], -2, null); }
  return { C, CELL, gw, gh, front, owner, tendon, ps: fr.muscles.posed };
}
const pointOn = (m, pi, v) => { const P = m.ps[pi].P; return m.C.to([P[3 * v], P[3 * v + 1], P[3 * v + 2]]); };
const inPanel = (q, W, H) => q[0] >= 12 && q[0] <= W - 12 && q[1] >= 12 && q[1] <= H - CAPTION_PX - 12;
const cellOf = (m, q) => Math.floor(q[1] / m.CELL) * m.gw + Math.floor(q[0] / m.CELL);
// the share of a disc of radius r px round screen point q whose front surface is one of the group's own (solid, not tendon)
export function greenAround(m, own, q, r) {
  const cx = q[0] / m.CELL, cy = q[1] / m.CELL, R = r / m.CELL; let all = 0, green = 0;
  for (let y = Math.floor(cy - R); y <= Math.ceil(cy + R); y++) for (let x = Math.floor(cx - R); x <= Math.ceil(cx + R); x++) {
    if ((x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 > R * R) continue;
    all++; if (x >= 0 && y >= 0 && x < m.gw && y < m.gh) { const k = y * m.gw + x; if (own.has(m.owner[k]) && !m.tendon[k]) green++; }
  }
  return all ? green / all : 0;
}
// the group's solid green split into connected patches: each cell's patch and each patch's area in cells
function patchesOf(m, own) {
  const id = new Int32Array(m.gw * m.gh).fill(-1), area = [], stack = [];
  const solid = (k) => own.has(m.owner[k]) && !m.tendon[k];
  for (let k0 = 0; k0 < id.length; k0++) if (id[k0] < 0 && solid(k0)) {
    const p = area.length; let n = 0; id[k0] = p; stack.push(k0);
    while (stack.length) { const k = stack.pop(), x = k % m.gw; n++;
      for (const j of [x > 0 ? k - 1 : -1, x < m.gw - 1 ? k + 1 : -1, k - m.gw, k + m.gw]) if (j >= 0 && j < id.length && id[j] < 0 && solid(j)) { id[j] = p; stack.push(j); } }
    area.push(n);
  }
  return { id, area };
}
// a label's dot needs this much of its group's solid green round it (radius LABEL_R px, LABEL_FILL of the disc) at every
// moment it is in the panel, on a patch of at least LABEL_PATCH cells (2 px each way) at mid-rep: a dot you can see is on
// the muscle at 402x226
export const LABEL_R = 6, LABEL_FILL = 0.8, LABEL_PATCH = 150;
function* closeRepSteps(ex, sc, framing, anchor, names, { W, H, pad }) {
  const cam = ex.moveCam || CLOSE_CAM[ex.id] || ex.closeUp.cam, C0 = camera(cam), aw = W - 2 * pad, ah = H - 2 * pad - CAPTION_PX;
  const fitOf = (b) => Math.min(aw / (b[2] - b[0]), ah / (b[3] - b[1]));
  const S = 12, boxes = []; for (let i = 0; i <= S; i++) { boxes.push(mainBox(sc, i / S, C0)); yield; }
  const place = (b, scale) => ({ scale, ox: W / 2 - (b[0] + b[2]) / 2 * scale, oy: (H - CAPTION_PX) / 2 - (b[1] + b[3]) / 2 * scale });
  const withScreen = (fit) => { const f = { cam, fit, anchor }, q = camera(cam, fit.scale, fit.ox, fit.oy).to(anchor); f.screen = [q[0], q[1]]; return f; };
  // how much of the panel above the caption the main muscles' box covers, clipped to the panel, at this scale and centre
  const share = (b, f) => { const x0 = f.ox + b[0] * f.scale, x1 = f.ox + b[2] * f.scale, y0 = f.oy + b[1] * f.scale, y1 = f.oy + b[3] * f.scale;
    const seen = Math.max(0, Math.min(x1, W) - Math.max(x0, 0)) * Math.max(0, Math.min(y1, H - CAPTION_PX) - Math.max(y0, 0));
    return (seen / (W * (H - CAPTION_PX))) * (seen / ((x1 - x0) * (y1 - y0))); };
  let closeAt;
  if (framing === "fixed") {
    // one frame for the whole rep, centred on the rep's average extent, at the zoom that does best at the rep's worst
    // moment on (share of the panel the main muscles cover) x (share of them still in it): close, but at the ends of the
    // rep only some of them reach past the edge
    const b = [0, 1, 2, 3].map((i) => boxes.reduce((a, x) => a + x[i], 0) / boxes.length), s0 = fitOf(b);
    let best = null;
    for (let k = 1; k <= 2.5; k += 0.02) { const f = place(b, s0 * k), worst = Math.min(...boxes.map((x) => share(x, f))); if (!best || worst > best.worst + 1e-4) best = { f, worst, k }; }
    const f = withScreen(best.f);
    closeAt = () => f;
  } else {
    // each moment's extent fitted to the panel: the camera follows the main muscles and zooms with them
    const memo = new Map();
    closeAt = (u) => { const key = Math.round(u * 1000); let f = memo.get(key); if (!f) { const b = mainBox(sc, u, C0); memo.set(key, f = withScreen(place(b, fitOf(b)))); } return f; };
  }
  // the labels: the main muscle groups (the muscle map's names), each led to a point in the largest patch of that group's
  // solid green on the near side that shows (not its pale tendon, nothing nearer over it), where enough of the group's green surrounds the
  // dot at every moment of the rep the dot is in the panel. A group with no patch big enough to read gets no label
  const groups = [...new Set(sc.work.filter((m) => m.role !== "help" && m.side === "R").map((m) => m.group))].filter((g) => ex.muscles.main.includes(g)).slice(0, 2);
  const posed = sc.frame(0.5).muscles.posed, labels = [], dropped = [];
  const N = 8, maps = []; for (let i = 0; i <= N; i++) { const u = i / N, f = closeAt(u).fit; maps.push(coverMap(sc, camera(cam, f.scale, f.ox, f.oy), u, W, H)); yield; }
  const MID = N / 2;
  for (const g of groups) {
    const own = new Set(posed.map((p, i) => (p.entry.group === g && p.entry.role === "active" ? i : -1)).filter((i) => i >= 0));
    const patches = patchesOf(maps[MID], own), pts = [];
    posed.forEach((p, pi) => { if (own.has(pi)) for (let v = 0; v < p.P.length / 3; v += 2) pts.push({ pi, v }); });
    for (const pt of pts) {
      let ok = true, inside = 0, near = 0, patch = 0;
      for (let i = 0; i <= N && ok; i++) {
        const m = maps[i], q = pointOn(m, pt.pi, pt.v);
        if (!inPanel(q, W, H)) { if (i === MID) ok = false; continue; }
        if (greenAround(m, own, q, LABEL_R) < LABEL_FILL) ok = false; else { inside++; near += greenAround(m, own, q, 2 * LABEL_R); }
        if (i === MID) patch = patches.area[patches.id[cellOf(m, q)]] || 0;
      }
      if (ok && patch >= LABEL_PATCH) Object.assign(pt, { inside, near, patch, ok: true });
    }
    // the near side's surfaces first (the side nearer the camera at mid-rep), so a leader never crosses the near limb to
    // reach the far one; the far side only if no patch on the near side is big enough
    const depth = (side) => { let z = 0, n = 0; posed.forEach((p, pi) => { if (own.has(pi) && p.entry.side === side) for (let v = 0; v < p.P.length; v += 30) { z += C0.to([p.P[v], p.P[v + 1], p.P[v + 2]])[2]; n++; } }); return n ? z / n : -Infinity; };
    const nearSide = depth("R") >= depth("L") ? "R" : "L";
    const ok = pts.filter((p) => p.ok), near = ok.filter((p) => posed[p.pi].entry.side === nearSide), good = near.length ? near : ok;
    yield;
    if (!good.length) { dropped.push(g); continue; }
    // the largest patch first; in it, the point in the panel at the most moments, then the one deepest in the green
    const biggest = Math.max(...good.map((p) => p.patch)), pick = good.filter((p) => p.patch === biggest).reduce((a, p) => (p.inside > a.inside || (p.inside === a.inside && p.near > a.near) ? p : a));
    const q = C0.to(posed[pick.pi].P.slice(3 * pick.v, 3 * pick.v + 3));
    labels.push({ group: g, text: names ? names[g] : null, pi: pick.pi, v: pick.v, sx: q[0], moments: pick.inside, patch: biggest * maps[MID].CELL ** 2, side: posed[pick.pi].entry.side, nearSide });
  }
  // each label sits at a side of the panel, level with where its point is at the middle of the rep, and stays there: the
  // side from which its leader crosses the least of anything else drawn (another muscle, a bone, the other limb), the
  // nearer side when that is even; a label that would overlap one already placed on that side goes to the other side
  labels.sort((a, b) => a.sx - b.sx);
  const mid = closeAt(0.5), Cm = camera(cam, mid.fit.scale, mid.fit.ox, mid.fit.oy), m = maps[MID];
  const placed = [];
  for (const l of labels) {
    const P = posed[l.pi].P, q = Cm.to([P[3 * l.v], P[3 * l.v + 1], P[3 * l.v + 2]]), own = new Set([l.pi]);
    l.y = Math.max(8, Math.min(H - CAPTION_PX - 8 - LABEL_H, q[1] - LABEL_H / 2));
    const w = labelWidth(names ? names[l.group] || l.group : l.group), crossed = (corner) => leaderCrossing(m, own, corner === "left" ? [8 + w, l.y + LABEL_H / 2] : [W - 8 - w, l.y + LABEL_H / 2], q);
    const nearer = q[0] < W / 2 ? "left" : "right", other = nearer === "left" ? "right" : "left";
    const [cn, co] = [crossed(nearer), crossed(other)];
    let corner = co < cn - 2 ? other : nearer;
    const clash = (c) => placed.some((o) => o.corner === c && Math.abs(o.y - l.y) < LABEL_H + 4);
    if (clash(corner)) corner = corner === nearer ? other : nearer;
    l.corner = corner; l.crossed = corner === nearer ? cn : co; placed.push(l);
  }
  return { framing, closeAt, labels, dropped, closeCam: cam };
}
// how many 2 px cells a leader from `from` to `to` (screen px) passes over that are something drawn other than the
// label's own surface (its own group's other surfaces count: the leader should not cross the other limb either)
export function leaderCrossing(m, own, from, to) {
  const n = Math.ceil(Math.hypot(to[0] - from[0], to[1] - from[1]) / m.CELL); let c = 0;
  for (let i = 0; i < n - 3; i++) { const x = from[0] + (to[0] - from[0]) * i / n, y = from[1] + (to[1] - from[1]) * i / n, k = cellOf(m, [x, y]); if (m.owner[k] >= 0 && !own.has(m.owner[k])) c++; }
  return c;
}
// where the labels sit at closeness w and moment u: [{ text, box: [x0, y0, x1, y1], to: [x, y], alpha }] in panel px.
// Shown only with the camera in (from w 0.8); a label's width is estimated, the same in the check and the drawing
const LABEL_FONT = 12, LABEL_PAD = 6, LABEL_H = LABEL_FONT + 2 * LABEL_PAD - 2, labelWidth = (t) => Math.ceil(t.length * LABEL_FONT * 0.62) + 2 * LABEL_PAD;
export function labelsAt(at, u) {
  const alpha = Math.max(0, Math.min(1, (at.w - 0.8) / 0.2));
  if (!at.labels || alpha <= 0) return [];
  const posed = at.frame(u).muscles.posed, edge = 8;
  return at.labels.filter((l) => l.text).map((l) => {
    const P = posed[l.pi].P, to = at.C.to([P[3 * l.v], P[3 * l.v + 1], P[3 * l.v + 2]]), w = labelWidth(l.text);
    const x0 = l.corner === "left" ? edge : at.W - edge - w, box = [x0, l.y, x0 + w, l.y + LABEL_H];
    // a muscle that has left the frame (the still framing, at the ends of the rep) loses its label, fading over 12 px
    const inside = Math.min(to[0], at.W - to[0], to[1], at.H - CAPTION_PX - to[1]), fade = Math.max(0, Math.min(1, inside / 12));
    return { text: l.text, box, to: [to[0], to[1]], alpha: alpha * fade };
  }).filter((l) => l.alpha > 0);
}
export function drawLabels(out, at, u) {
  const L = labelsAt(at, u); if (!L.length) return;
  const ctx = out.getContext("2d"), k = at.k, ink = at.G.look === "paper" ? "#3b342a" : "#eef1f5", bg = at.bgColor;
  ctx.save(); ctx.setTransform(k, 0, 0, k, 0, 0);
  for (const l of L) {
    const [x0, y0, x1, y1] = l.box, ax = l.to[0] < x0 ? x0 : l.to[0] > x1 ? x1 : (x0 + x1) / 2, ay = l.to[0] < x0 || l.to[0] > x1 ? (y0 + y1) / 2 : l.to[1] < y0 ? y0 : y1;
    ctx.globalAlpha = l.alpha;
    ctx.strokeStyle = ink; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(l.to[0], l.to[1]); ctx.stroke();
    ctx.fillStyle = bg; ctx.beginPath(); ctx.arc(l.to[0], l.to[1], 3.5, 0, 2 * Math.PI); ctx.fill();
    ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(l.to[0], l.to[1], 2.2, 0, 2 * Math.PI); ctx.fill();
    ctx.fillStyle = bg; ctx.globalAlpha = l.alpha * 0.9; ctx.beginPath(); ctx.roundRect(x0, y0, x1 - x0, y1 - y0, 4); ctx.fill();
    ctx.globalAlpha = l.alpha; ctx.strokeStyle = ink; ctx.lineWidth = 0.75; ctx.stroke();
    ctx.fillStyle = ink; ctx.font = `600 ${LABEL_FONT}px -apple-system, system-ui, sans-serif`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(l.text, (x0 + x1) / 2, (y0 + y1) / 2 + 0.5);
  }
  ctx.restore();
}
