// Forward kinematics, limbs that reach a contact, muscle paths and lengths, and the SVG drawing.
// No DOM: Node (check.mjs) and the browser (index.html) run the same code.
//
// World: X forward, Y up from the floor (y = 0), Z to the person's right; cm.
// A pose is plain numbers (see exercises.mjs); solve(pose) returns a frame F with each segment's world
// rotation F.R[name] and the world position of its joint F.P[name]. Sided segments are named "femurR", "femurL".
import { JOINT, PARENT, AXIAL, SIDES, RIBCAGE, BONES, FLESH, HAND, MASS, OBSTACLE, BODY } from "./skeleton.mjs";
import { KNEE_SLIDE, PATELLA, TUBEROSITY } from "./gait2392.mjs";
import { MUSCLES, GROUPS } from "./muscles.mjs";
import { TSM_ELEVATION } from "./tsm.mjs";

// ---------------------------------------------------------------- vectors and rotations
const RAD = Math.PI / 180;
export const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
export const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const len = (a) => Math.hypot(a[0], a[1], a[2]);
export const unit = (a) => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
const cs = (d) => [Math.cos(d * RAD), Math.sin(d * RAD)];
const rx = (d) => { const [c, s] = cs(d); return [[1, 0, 0], [0, c, -s], [0, s, c]]; };
const ry = (d) => { const [c, s] = cs(d); return [[c, 0, s], [0, 1, 0], [-s, 0, c]]; };
const rz = (d) => { const [c, s] = cs(d); return [[c, -s, 0], [s, c, 0], [0, 0, 1]]; };
const I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
const mm = (...ms) => ms.reduce((A, B) => A.map((r) => [0, 1, 2].map((j) => r[0] * B[0][j] + r[1] * B[1][j] + r[2] * B[2][j])));
const mv = (A, v) => A.map((r) => r[0] * v[0] + r[1] * v[1] + r[2] * v[2]);
const mt = (A) => [0, 1, 2].map((i) => [A[0][i], A[1][i], A[2][i]]);
const cols = (x, y, z) => [[x[0], y[0], z[0]], [x[1], y[1], z[1]], [x[2], y[2], z[2]]];
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const smooth = (a, b, t) => { const u = clamp((t - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };

const sgn = (side) => (side === "L" ? -1 : 1);
const flip = (p, side) => (side === "L" ? [p[0], p[1], -p[2]] : p);
const segName = (name, side) => (AXIAL.has(name) || name === "world" ? name : name + side);
const jointOf = (name, side) => (JOINT[name] ? flip(JOINT[name], side) : [0, 0, 0]);
// rows [key, ...values], key ascending -> the values at k, interpolated
const table = (rows, k) => {
  if (k <= rows[0][0]) return rows[0].slice(1);
  for (let i = 1; i < rows.length; i++) if (k <= rows[i][0]) {
    const a = rows[i - 1], b = rows[i], t = b[0] === a[0] ? 0 : (k - a[0]) / (b[0] - a[0]);
    return a.slice(1).map((v, j) => v + (b[j + 1] - v) * t);
  }
  return rows[rows.length - 1].slice(1);
};
const bisect = (f, lo, hi, n = 40) => {      // f(lo) and f(hi) on opposite sides, else the nearer end
  let flo = f(lo); const fhi = f(hi);
  if (flo * fhi > 0) return Math.abs(flo) < Math.abs(fhi) ? lo : hi;
  for (let i = 0; i < n; i++) { const mid = (lo + hi) / 2, fm = f(mid); if (fm * flo <= 0) hi = mid; else { lo = mid; flo = fm; } }
  return (lo + hi) / 2;
};

// A point given as [segment, x, y, z] in neutral coordinates -> where it is in the world in frame F
export const at = (F, ref, side = "R") => {
  const n = segName(ref[0], side);
  return add(F.P[n], mv(F.R[n], sub(flip([ref[1], ref[2], ref[3]], side), jointOf(ref[0], side))));
};

// ---------------------------------------------------------------- kinematics
// Two bones reaching from H to A, bending toward `pole`. shape(k) gives, in the first bone's own XY plane,
// where the second bone starts and where it ends when the joint between them is flexed k degrees.
function reach(H, A, pole, shape, bend) {
  const d = len(sub(A, H));
  const k = bisect((q) => Math.hypot(...shape(q).end) - d, 0, 150);
  const { mid, end } = shape(k);
  const u = unit([end[0], end[1], 0]);
  let v = sub([mid[0], mid[1], 0], mul(u, mid[0] * u[0] + mid[1] * u[1]));
  v = len(v) > 1e-4 ? unit(v) : [-u[1] * bend, u[0] * bend, 0];
  const n = unit(sub(A, H));
  let m = sub(pole, mul(n, dot(pole, n)));
  m = len(m) > 1e-6 ? unit(m) : unit(cross(n, [0, 0, 1]));
  return { R: mm(cols(n, m, cross(n, m)), mt(cols(u, v, cross(u, v)))), k };
}
const rot2 = (d, p) => { const [c, s] = cs(d); return [p[0] * c - p[1] * s, p[0] * s + p[1] * c]; };
const THIGH = sub(JOINT.tibia, JOINT.femur), SHANK = sub(JOINT.foot, JOINT.tibia);
const legShape = (k) => {                     // the knee slides as it bends (Yamaguchi & Zajac, via Delp)
  const [dx, dy] = table(KNEE_SLIDE, k), mid = [THIGH[0] + dx, THIGH[1] + dy], e = rot2(-k, [SHANK[0], SHANK[1]]);
  return { mid, end: [mid[0] + e[0], mid[1] + e[1]] };
};
const armShape = (k) => { const e = rot2(k, [0, -BODY.forearm]); return { mid: [0, -BODY.upperArm], end: [e[0], e[1] - BODY.upperArm] }; };
const rootNear = (f, x0, step, reach) => {    // the root of f closest to x0, looking `reach` either way
  const f0 = f(x0);
  for (let d = step; d <= reach; d += step) for (const x of [x0 + d, x0 - d]) {
    const prev = x > x0 ? x - step : x + step;
    if (f(x) * f(prev) <= 0) return bisect(f, Math.min(x, prev), Math.max(x, prev), 30);
  }
  return Math.abs(f0) < 1e-9 ? x0 : NaN;
};
const SCAP_GLIDE = [-8.4, 48.6, 8.3];         // the middle of the shoulder blade's inner border: it stays on the ribcage
// Scapulohumeral rhythm, Ludewig PM et al. (2009), J Bone Joint Surg Am 91(2):378-389, Results, pooled over flexion,
// scapular-plane and coronal abduction from rest to 120 degrees of the arm's elevation from the trunk: the shoulder blade
// rotates upward 39 degrees (11 to 50) and tilts back 21 (-13 to 8); the collarbone retracts 16 (23 to 39) and rises 6
// (11 to 17); the arm itself rises 85 on the shoulder blade (overall rhythm 2.1-2.4 to 1). Per degree of elevation; past
// 120 degrees, where the paper stops, the same rates [m]
export const RHYTHM = { up: 39 / 120, tilt: 21 / 120, retract: 16 / 120, elevate: 6 / 120 };
const rhythmOf = (e) => ({ up: RHYTHM.up * e, tilt: RHYTHM.tilt * e, retract: RHYTHM.retract * e, elevate: RHYTHM.elevate * e });
// the right shoulder blade's axes at rest, from skeleton.mjs's plate: upward rotation turns about the plate's normal
// (lateral end up), posterior tilt about its spine (the lower angle forward onto the ribs); signs checked in rhythm.mjs
const SCAP_AXES = (() => {
  const sup = [-5.8, 57.3, 8.2], inf = [-10.4, 42.6, 9.2], lat = [-1.6, 52.6, 16.2], root = [-7.4, 53.5, 7.6], acr = [-0.5, 55.5, 20.2];
  let normal = unit(cross(sub(lat, inf), sub(sup, inf)));
  if (normal[0] < 0) normal = mul(normal, -1);                     // pointing forward, out of the blade's front
  const sp = sub(acr, root), spine = unit(sub(sp, mul(normal, dot(sp, normal))));
  return { normal, spine };
})();
const axisAngle = (n, d) => {                   // rotation by d degrees about the unit axis n (right-handed)
  const [c, s] = cs(d), t = 1 - c, [x, y, z] = n;
  return [[c + x * x * t, x * y * t - z * s, x * z * t + y * s], [y * x * t + z * s, c + y * y * t, y * z * t - x * s], [z * x * t - y * s, z * y * t + x * s, c + z * z * t]];
};
// the upper arm's elevation from the trunk, degrees: the angle between its long axis and the trunk's downward axis
const humeroThoracic = (F, side) => {
  const d = mv(mt(F.R.thorax), mv(F.R["humerus" + side], [0, -1, 0]));
  return Math.acos(clamp(-d[1], -1, 1)) / RAD;
};
const ribLevel = (q) => q.reduce((a, v, i) => a + ((v - RIBCAGE.c[i]) / RIBCAGE.r[i]) ** 2, 0);
const target = (F, t) => (typeof t[0] === "string" ? at(F, t, "R") : t);     // a reach target: world, or fixed to a segment
const heading = (F, d) => (typeof d[0] === "string" ? mv(F.R[d[0]], d.slice(1)) : d);   // a direction: world, or turning with a segment

export function solve(pose) {
  const F = { R: { world: I3 }, P: { world: [0, 0, 0] }, knee: {}, elbow: {}, patella: {}, scapYaw: {}, elv: {}, paths: new Map() };
  const set = (name, parent, side, R) => {
    const n = segName(name, side), p = segName(parent, side);
    F.P[n] = add(F.P[p], mv(F.R[p], sub(jointOf(name, side), jointOf(parent, side)))); F.R[n] = R;
  };
  const p = pose.pelvis, sp = pose.spine || {};
  F.R.pelvis = mm(ry(p.turn || 0), rz(-(p.lean || 0)), rx(p.list || 0));
  F.P.pelvis = [p.x, p.y, p.z || 0];
  set("lumbar", "pelvis", "R", mm(F.R.pelvis, rz(-(sp.lumbar || 0))));
  set("thorax", "lumbar", "R", mm(F.R.lumbar, ry(sp.twist || 0), rz(-(sp.thorax || 0))));
  set("neck", "thorax", "R", mm(F.R.thorax, rz(-(sp.neck || 0))));
  set("head", "neck", "R", mm(F.R.neck, rz(-(sp.head || 0))));

  for (const side of SIDES) {
    const s = sgn(side), a = pose[side] || {}, to = (pose.reach || {});
    // --- shoulder girdle: the collarbone swings about the breastbone; the shoulder blade hangs from its outer
    // end and turns just enough to stay flat on the ribcage (the idea of Seth et al. 2016's scapulothoracic joint).
    // With pose.rhythm, the girdle also follows the upper arm's elevation (RHYTHM): the arm is placed once to learn
    // its elevation from the trunk, then the girdle is turned by that much and the arm placed again from it
    const hum = "humerus" + side, armTo = to["arm" + side];
    const place = (e) => {
      const r = pose.rhythm ? rhythmOf(e) : null, sc0 = a.sc || [0, 0];
      const sc = r ? [sc0[0] + r.retract, sc0[1] + r.elevate] : sc0, Rcl = mm(ry(-s * sc[0]), rx(-s * sc[1]));
      set("clavicle", "thorax", side, mm(F.R.thorax, Rcl));
      const U = r ? mm(axisAngle(flip(SCAP_AXES.normal, side), -s * r.up), axisAngle(flip(SCAP_AXES.spine, side), s * r.tilt)) : I3;
      const jc = jointOf("clavicle", side), js = jointOf("scapula", side), glide = flip(SCAP_GLIDE, side);
      const fr = [0, 0, s * (pose.frame || 0)], ac = add(add(jc, mv(Rcl, sub(js, jc))), mv(Rcl, fr)), level0 = ribLevel(glide);
      let yaw = rootNear((q) => ribLevel(add(ac, mv(mm(ry(-s * q), U), sub(glide, js)))) - level0, sc[0], 3, 60);
      if (!Number.isFinite(yaw)) yaw = sc[0];
      F.scapYaw[side] = yaw;
      set("scapula", "clavicle", side, mm(F.R.thorax, ry(-s * yaw), U));
      if (pose.frame) F.P["scapula" + side] = add(F.P["scapula" + side], mv(F.R["clavicle" + side], fr));   // a broader frame: the collarbone longer (skin.mjs frameOf)
      // --- arm: angles are the upper arm relative to the thorax, as the literature reports them
      set("humerus", "scapula", side, I3);
      let elbow = a.elbow || 0;
      if (armTo) {
        // (from "shoulder": the wrist target is an offset from the shoulder joint where it now lies, so the girdle's
        // rhythm and a broader frame carry the reach with them: the floor press's grips over the shoulders)
        const wrist = armTo.from === "shoulder" ? add(F.P[hum], armTo.wrist) : target(F, armTo.wrist);
        const q = reach(F.P[hum], wrist, heading(F, armTo.pole), armShape, -1);
        F.R[hum] = q.R; elbow = q.k;
      } else {
        const [fl, ab, ro] = a.shoulder || [0, 0, 0];
        F.R[hum] = mm(F.R.thorax, rz(fl), rx(-s * ab), ry(-s * ro));
      }
      return elbow;
    };
    let elbow = place(0);
    if (pose.rhythm) { F.elv[side + "ht"] = humeroThoracic(F, side); elbow = place(F.elv[side + "ht"]); }
    F.elbow[side] = elbow;
    set("forearm", "humerus", side, mm(F.R[hum], rz(elbow), ry(s * (a.pron || 0))));
    // the ulna does not turn as the palm turns (the radius rolls round it): the forearm's frame before its turn, which a
    // muscle point on the ulna rides ("ulna": the triceps at the olecranon). The drawn forearm, its bones and skin keep
    // riding "forearm" (batch 1, the floor press: palms in, the forearm turned 90 degrees, had swung the olecranon to the
    // side, and the triceps barely changed length as the elbow bent)
    set("ulna", "humerus", side, mm(F.R[hum], rz(elbow)));
    // a hand flat on a surface: palm down, fingers along `flat` degrees of yaw; `tilt` pitches it about its own width
    // (a body whose palm skin is not parallel to the hand's axis levels it so)
    const flat = armTo && armTo.flat;
    set("hand", "forearm", side, flat !== undefined && flat !== false ? mm(ry(-s * flat), rz(90), ry(180), rz(armTo.tilt || 0)) : mm(F.R["forearm" + side], rz(a.wrist || 0)));
    // --- leg
    set("femur", "pelvis", side, I3);
    const fem = "femur" + side, legTo = to["leg" + side];
    let knee = a.knee || 0;
    if (legTo) {
      const r = reach(F.P[fem], target(F, legTo.ankle), heading(F, legTo.pole), legShape, 1);
      F.R[fem] = r.R; knee = r.k;
    } else {
      const [fl, ab, ro] = a.hip || [0, 0, 0];
      F.R[fem] = mm(F.R.pelvis, rz(fl), rx(-s * ab), ry(-s * ro));
    }
    F.knee[side] = knee;
    const [dx, dy] = table(KNEE_SLIDE, knee), tib = "tibia" + side;
    F.R[tib] = mm(F.R[fem], rz(-knee));
    F.P[tib] = add(F.P[fem], mv(F.R[fem], add(sub(jointOf("tibia", side), jointOf("femur", side)), [dx, dy, 0])));
    const foot = legTo && legTo.foot;
    set("foot", "tibia", side, foot ? mm(ry(-s * (foot.yaw || 0)), rz(foot.pitch || 0)) : mm(F.R[tib], rz(a.ankle || 0)));
    // --- patella: where each quadriceps head ends, from Delp's table for this knee angle
    const pat = {}; let mean = [0, 0, 0];
    for (const name in PATELLA) { pat[name] = add(F.P[tib], mv(F.R[tib], flip(table(PATELLA[name], knee), side))); mean = add(mean, mul(pat[name], 1 / Object.keys(PATELLA).length)); }
    F.patella[side] = pat; F.P["patella" + side] = mean; F.R["patella" + side] = F.R[tib];
    F.tuberosity = F.tuberosity || {}; F.tuberosity[side] = add(F.P[tib], mv(F.R[tib], flip(TUBEROSITY, side)));
  }
  return F;
}

// Joint angles as a clinician would read them off frame F, degrees
export function angles(F, side = "R") {
  const conj = (R) => (side === "L" ? R.map((r, i) => r.map((v, j) => v * (i === 2 ? -1 : 1) * (j === 2 ? -1 : 1))) : R);
  const euler = (R) => ({ flex: Math.atan2(-R[0][1], R[1][1]) / RAD, abd: -Math.asin(clamp(R[2][1], -1, 1)) / RAD, rot: -Math.atan2(-R[2][0], R[2][2]) / RAD });
  const rel = (a, b) => conj(mm(mt(F.R[a]), F.R[b]));
  const col = (R, j) => [R[0][j], R[1][j], R[2][j]];
  const tilt = (R) => Math.acos(clamp(R[1][1], -1, 1)) / RAD * (R[0][1] >= 0 ? 1 : -1);      // forward lean of a segment's long axis
  return {
    hip: euler(rel("pelvis", "femur" + side)), knee: F.knee[side],
    ankle: 90 - Math.acos(clamp(dot(col(F.R["tibia" + side], 1), col(F.R["foot" + side], 0)), -1, 1)) / RAD,
    footTilt: Math.acos(clamp(F.R["foot" + side][1][1], -1, 1)) / RAD,
    shoulder: euler(rel("thorax", "humerus" + side)), elbow: F.elbow[side], scapYaw: F.scapYaw[side],
    lean: tilt(F.R.pelvis), trunk: tilt(F.R.thorax),
  };
}

// Whole-body centre of mass (de Leva), with anything held: extra = [{ kg, at: [x, y, z] }]
export function centreOfMass(F, extra = []) {
  let total = 0, c = [0, 0, 0];
  for (const m of MASS) for (const side of m.pair ? SIDES : ["R"]) { c = add(c, mul(at(F, [m.seg, ...m.at], side), m.pct)); total += m.pct; }
  for (const e of extra) { const pct = 100 * e.kg / BODY.mass; c = add(c, mul(e.at, pct)); total += pct; }
  return mul(c, 1 / total);
}

// ---------------------------------------------------------------- muscle paths
const pathLength = (pts) => pts.reduce((a, p, i) => (i ? a + len(sub(p, pts[i - 1])) : 0), 0);
const resample = (pts, n) => {
  const total = pathLength(pts), out = [pts[0]]; let i = 1, done = 0;
  for (let k = 1; k < n - 1; k++) {
    const want = total * k / (n - 1);
    while (i < pts.length - 1 && done + len(sub(pts[i], pts[i - 1])) < want) { done += len(sub(pts[i], pts[i - 1])); i++; }
    const seg = len(sub(pts[i], pts[i - 1])) || 1;
    out.push(mix(pts[i - 1], pts[i], clamp((want - done) / seg, 0, 1)));
  }
  out.push(pts[pts.length - 1]);
  return out;
};
// Wrapping, as OpenSim does it (opensim-core GeometryPath::applyWrapObjects): each wrapping surface acts on the first
// segment of the path, between two consecutive points, whose straight line passes through it, provided neither end lies
// inside; that segment is pulled taut over the surface and every other segment stays straight. The surfaces are the
// thoracoscapular model's ellipsoids (tsm.mjs), each with its own axes. The taut path is found by relaxation: points
// along the segment are moved to the midpoint of their neighbours and pushed back out of the surface, first a few
// points, then twice as many, and so on, until nothing moves (a coarse-to-fine scheme, so it settles in a few sweeps).
function obstacleFrame(F, ob, side) {          // the surface's centre and axes in the world, frame F
  const n = segName(ob.seg, side), fl = (v) => flip(v, ob.pair === false ? "R" : side);
  const c = add(F.P[n], mv(F.R[n], sub(fl(ob.c), jointOf(ob.seg, side))));
  return { c, ax: ob.axes.map((a) => mv(F.R[n], fl(a))), r: ob.r, e: ob.power || 2 };
}
const level = (o, p) => { const d = sub(p, o.c); return Math.pow(o.ax.reduce((t, a, i) => t + Math.abs(dot(a, d) / o.r[i]) ** o.e, 0), 1 / o.e); };
function pushOut(o, p) {                       // a point inside goes out to the surface along the line from the centre
  const s = level(o, p); if (s >= 1 || s < 1e-9) return p;
  return add(o.c, mul(sub(p, o.c), 1 / s));
}
function crosses(o, a, b) {                    // does the straight segment a-b pass through the surface's inside?
  if (level(o, a) <= 1 || level(o, b) <= 1) return false;     // an end inside: OpenSim does not wrap this segment
  if (o.e === 2) {                             // an ellipsoid: solve |A(a + t(b - a) - c)|^2 = 1 in its own scaled axes
    const u = o.ax.map((x, i) => dot(x, sub(a, o.c)) / o.r[i]), w = o.ax.map((x, i) => dot(x, sub(b, a)) / o.r[i]);
    const A = dot(w, w), B = 2 * dot(u, w), C = dot(u, u) - 1, D = B * B - 4 * A * C;
    if (D <= 0) return false;
    const t1 = (-B - Math.sqrt(D)) / (2 * A), t2 = (-B + Math.sqrt(D)) / (2 * A);
    return t2 > 0 && t1 < 1;
  }
  for (let k = 1; k < 64; k++) if (level(o, mix(a, b, k / 64)) < 1) return true;
  return false;
}
function taut(o, a, b) {                       // the shortest path from a to b round the outside of the surface
  let line = [a, mix(a, b, 0.5), b];
  for (let n = 2; n <= 128; n *= 2) {
    if (n > 2) { const fine = [line[0]]; for (let i = 1; i < line.length; i++) fine.push(mix(line[i - 1], line[i], 0.5), line[i]); line = fine; }
    for (let it = 0; it < 400; it++) {
      let moved = 0;
      for (let i = 1; i < line.length - 1; i++) { const q = pushOut(o, mix(line[i - 1], line[i + 1], 0.5)); moved = Math.max(moved, len(sub(q, line[i]))); line[i] = q; }
      if (moved < 1e-5) break;
    }
  }
  return line;
}
// The shoulder's elevation angle as the thoracoscapular model defines it (its GlenoHumeral shoulder_elv), radians: what
// the lat's moving points follow
function elevation(F, side) {
  if (F.elv[side] !== undefined) return F.elv[side];
  const { scapulaY, axis, ay, az } = TSM_ELEVATION, A = Math.hypot(ay, az);
  const vy = dot(mv(F.R["scapula" + side], flip(scapulaY, side)), mv(F.R["humerus" + side], flip(axis, side)));
  return (F.elv[side] = Math.atan2(az, ay) + Math.acos(clamp(vy / A, -1, 1)));
}
const isMoving = (p) => p.length > 4 && typeof p[4] === "object" && !!p[4].elv;
// a point on the path only between two hip flexions (Gait 2392's iliacus and psoas, over the brim of the pelvis while the
// hip is short of 45 degrees of flexion: allmuscles.mjs { hip: [lo, hi] })
const hipOnly = (p) => p.length > 4 && typeof p[4] === "object" && !!p[4].hip;
// One fibre in the world: the path points that are active at this knee angle (a moving point where the shoulder's
// elevation puts it), pulled taut over any wrapping surface
function fibre(F, pts, m, side) {
  const k = F.knee[side];
  let world = [];
  for (const p of pts) {
    if (p[1] === "patella") world.push(F.patella[side][m.patella]);
    else if (hipOnly(p)) { const h = angles(F, side).hip.flex; if (h >= p[4].hip[0] && h <= p[4].hip[1]) world.push(at(F, p, side)); }
    else if (isMoving(p)) { const e = elevation(F, side); world.push(at(F, [p[0], p[1] + p[4].elv[0] * e, p[2] + p[4].elv[1] * e, p[3] + p[4].elv[2] * e], side)); }
    else if (p.length > 4 && !(k >= p[4] && k <= p[5])) continue;
    else world.push(at(F, p, side));
  }
  for (const w of m.wrap || []) {
    const o = obstacleFrame(F, OBSTACLE[w], side);
    for (let i = 0; i < world.length - 1; i++) if (crosses(o, world[i], world[i + 1])) {
      world = [...world.slice(0, i), ...taut(o, world[i], world[i + 1]), ...world.slice(i + 2)];
      break;
    }
  }
  return world;
}
// Strand i of n, filled in between the muscle's drawn fibres (`draw`, else its own fibres), point by point; a moving
// point's movement is filled in too
const strand = (m, i, n) => {
  const D = m.draw || m.fibres, K = D.length; if (K === 1 || n === 1) return D[n === 1 ? Math.floor(K / 2) : 0];
  const u = i / (n - 1) * (K - 1), j = Math.min(K - 2, Math.floor(u)), t = u - j;
  return D[j].map((p, idx) => {
    const q = D[j + 1][idx], pos = [p[0], ...mix(p.slice(1, 4), q.slice(1, 4), t)];
    if (!isMoving(p) && !isMoving(q)) return [...pos, ...p.slice(4)];      // (a hip-only point keeps its condition)
    const ev = (r) => (isMoving(r) ? r[4].elv : [0, 0, 0]);
    return [...pos, { elv: mix(ev(p), ev(q), t) }];
  });
};
// A muscle's length: the mean of its own fibres (origin to insertion, over its wraps), cm
export function muscleLength(F, key, side = "R") {
  const m = MUSCLES[key];
  return m.fibres.reduce((a, f) => a + pathLength(fibre(F, f, m, side)), 0) / m.fibres.length;
}

// ---------------------------------------------------------------- what an exercise works
// Lengths at the start (stretched) and end of the lift, for every muscle of the exercise's groups.
// A main group's muscle that changes length by 5% or more is "active" and gets full colour.
export function study(ex) {
  const F0 = solve(ex.pose(0)), F1 = solve(ex.pose(1)), out = { muscles: [], F0, F1 };
  const add1 = (group, role) => { for (const key of GROUPS[group] || []) for (const side of ex.sides) {
    const L0 = muscleLength(F0, key, side), L1 = muscleLength(F1, key, side), change = (L1 - L0) / L0;
    out.muscles.push({ key, side, group, L0, L1, change, role: role === "main" ? (Math.abs(change) >= 0.05 ? "active" : "passive") : "help" });
  } };
  ex.muscles.main.forEach((g) => add1(g, "main")); ex.muscles.help.forEach((g) => add1(g, "help"));
  return out;
}

// ---------------------------------------------------------------- drawing
export const STYLES = {
  // (a) an anatomy plate: red-brown fibres over pale bones on paper
  plate: { bg: "#f4eee3", ghost: "#ebe2d2", ghostLine: "#cdbfa8", bone: "#fcf9f2", boneLine: "#a3957d", boneFar: "#eee7d9", boneFarLine: "#c3b7a1",
    relaxed: "#dc9a88", contracted: "#a3301f", fibre: "#6e1c12", muscleLine: "#6e1c12", tendon: "#f6eedd", tendonLine: "#b3a58c",
    passive: "#e6b9aa", help: "#efd3c8", helpFibre: "#c99484", prop: "#8f8a80", propLine: "#5d5850", floor: "#cdbfa8", text: "#3b342a", leader: "#7d7262" },
  // (b) the app: green on dark, helping muscles striped like the muscle map
  app: { bg: "#0d1015", ghost: "#1b2029", ghostLine: "#333b47", bone: "#59616e", boneLine: "#0d1015", boneFar: "#3a414c", boneFarLine: "#0d1015",
    relaxed: "#1c8a5f", contracted: "#3ddc97", fibre: "#0a5035", muscleLine: "#0d1015", tendon: "#aeb7c4", tendonLine: "#0d1015",
    passive: "#27755a", help: "url(#help-stripes)", helpFibre: "none", prop: "#727c8b", propLine: "#0d1015", floor: "#2a313c", text: "#eef1f5", leader: "#98a2b0" },
  // form only: the solid figure, no anatomy
  form: { bg: "#0d1015", body: "#566070", bodyFar: "#444c59", bodyLine: "#0d1015", prop: "#8b95a5", propLine: "#0d1015", floor: "#2a313c", text: "#eef1f5" },
};
const hex = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const blend = (a, b, t) => "#" + hex(a).map((v, i) => Math.round(v + (hex(b)[i] - v) * t).toString(16).padStart(2, "0")).join("");
const f1 = (v) => (Math.round(v * 10) / 10).toString();

// The outline of a set of circles [x, y, r]: their convex hull
function hullPath(circles) {
  const pts = [];
  for (const [x, y, r] of circles) { const n = r < 4 ? 12 : r < 14 ? 18 : 26; for (let i = 0; i < n; i++) { const a = 2 * Math.PI * i / n; pts.push([x + r * Math.cos(a), y + r * Math.sin(a)]); } }
  pts.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const turn = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lower = [], upper = [];
  for (const p of pts) { while (lower.length > 1 && turn(lower[lower.length - 2], lower[lower.length - 1], p) <= 0) lower.pop(); lower.push(p); }
  for (const p of pts.reverse()) { while (upper.length > 1 && turn(upper[upper.length - 2], upper[upper.length - 1], p) <= 0) upper.pop(); upper.push(p); }
  const h = lower.slice(0, -1).concat(upper.slice(0, -1));
  return "M" + h.map((p) => f1(p[0]) + " " + f1(p[1])).join("L") + "Z";
}
// A smooth curve through points (Catmull-Rom)
function curve(p, closed) {
  const n = p.length, g = (i) => (closed ? p[(i + n) % n] : p[clamp(i, 0, n - 1)]);
  let d = "M" + f1(p[0][0]) + " " + f1(p[0][1]);
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = g(i - 1), b = g(i), c = g(i + 1), e = g(i + 2);
    d += "C" + [b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6, c[0], c[1]].map(f1).join(" ");
  }
  return d + (closed ? "Z" : "");
}
const poly = (pts) => {                        // a closed polygon, always wound the same way so overlapping pieces add up
  let area = 0; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; area += a[0] * b[1] - b[0] * a[1]; }
  const q = area < 0 ? pts.slice().reverse() : pts;
  return "M" + q.map((p) => f1(p[0]) + " " + f1(p[1])).join("L") + "Z";
};

// A camera: yaw turns the view round the vertical (0 = from the person's right, negative = from the front-right),
// pitch tilts it down from above, roll turns the picture round its centre (180: the floor press seen from his head's
// side, turned so his head is at the top). Orthographic, so sizes stay true.
export function camera(cam, scale = 1, ox = 0, oy = 0) {
  const V = mm(rz(cam.roll || 0), rx(cam.pitch || 0), ry(cam.yaw || 0));
  return { V, scale, ox, oy, roll: cam.roll || 0, to: (p) => { const q = mv(V, p); return [ox + q[0] * scale, oy - q[1] * scale, q[2]]; } };
}

const sidesOf = (item) => (item.pair ? SIDES : [item.side || "R"]);
const circlesOf = (F, C, pts, side, grow = 0) => pts.map((p) => { const w = C.to(at(F, typeof p[0] === "string" ? p : ["world", ...p], side)); return [w[0], w[1], (p[p.length - 1] + grow) * C.scale, w[2]]; });
const meanZ = (cs) => cs.reduce((a, c) => a + c[3], 0) / cs.length;

// Everything solid of one primitive (a bone or a prop), projected: { d, z, stroke? }
function shape(F, C, b, side) {
  if (b.t === "ball") { const c = circlesOf(F, C, [[b.seg, ...b.c, b.r]], side); return { d: hullPath(c), z: meanZ(c) }; }
  if (b.t === "cap") { const c = circlesOf(F, C, [[b.seg, ...b.a, b.ra], [b.seg, ...b.b, b.rb]], side); return { d: hullPath(c), z: meanZ(c) }; }
  if (b.t === "hull") { const c = circlesOf(F, C, b.pts.map((p) => (typeof p[0] === "string" ? p : [b.seg, ...p])), side); return { d: hullPath(c), z: meanZ(c) }; }
  const pts = b.pts.map((p) => C.to(at(F, [b.seg, ...p], side)));
  const z = pts.reduce((a, p) => a + p[2], 0) / pts.length;
  return b.t === "plate" ? { d: curve(pts, true), z } : { d: curve(pts, false), z, stroke: b.w * C.scale };
}

// The skin: one path per part
function flesh(F, C, ex) {
  const parts = [];
  for (const part of FLESH) for (const side of sidesOf(part)) {
    const c = circlesOf(F, C, part.pts, side);
    parts.push({ group: part.group === "arm" || part.group === "leg" ? part.group + side : part.group, d: hullPath(c), z: meanZ(c) });
  }
  for (const side of SIDES) {
    const c = circlesOf(F, C, HAND[(ex.hands && ex.hands[side]) || "open"].map((p) => ["hand", ...p]), side, 0.45);
    parts.push({ group: "arm" + side, d: hullPath(c), z: meanZ(c) });
  }
  return parts;
}

// One muscle, drawn: a sheet between its strands, thicker in the belly and as it shortens, pale at the tendons
function muscleShape(F, C, key, side, L0) {
  const m = MUSCLES[key], n = m.strands || 1, N = 26, [ta, tb] = m.tendon;
  const lines = []; let L = 0;
  for (let i = 0; i < n; i++) {
    const id = key + side + i; let path = F.paths.get(id);          // the same frame is drawn in several styles: work each path out once
    if (!path) F.paths.set(id, path = fibre(F, strand(m, i, n), m, side));
    L += pathLength(path) / n;
    lines.push(resample(m.drawFrom ? [at(F, m.drawFrom, side), ...path] : path, N).map((p) => C.to(p)));
  }
  const thicken = clamp(Math.sqrt(L0 / L), 0.8, 1.45), thin = Math.max(0.22, m.belly * 0.24);
  const width = (t) => {
    const tau = clamp((t - ta) / (1 - ta - tb), 0, 1), bell = smooth(ta * 0.4, ta + 0.1, t) * (1 - smooth(1 - tb - 0.1, 1 - tb * 0.4, t));
    return (thin + (m.belly * thicken * (0.5 + 0.5 * Math.sin(Math.PI * tau) ** 0.7) - thin) * bell) * C.scale;
  };
  const ia = Math.round(ta * (N - 1)), ib = Math.round((1 - tb) * (N - 1));
  const zones = { tendon: [], belly: [] }, fibres = [];
  const edges = lines.map((ln) => {            // each strand as a ribbon: its two edges
    const left = [], right = [];
    for (let i = 0; i < N; i++) {
      const a = ln[Math.max(0, i - 1)], b = ln[Math.min(N - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      const nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l, w = width(i / (N - 1));
      left.push([ln[i][0] + nx * w, ln[i][1] + ny * w]); right.push([ln[i][0] - nx * w, ln[i][1] - ny * w]);
    }
    return { left, right };
  });
  const cut = (from, to, zone) => {
    if (to <= from) return;
    for (const e of edges) zones[zone].push(poly(e.left.slice(from, to + 1).concat(e.right.slice(from, to + 1).reverse())));
    for (let i = 0; i < n - 1; i++) zones[zone].push(poly(lines[i].slice(from, to + 1).map((p) => [p[0], p[1]]).concat(lines[i + 1].slice(from, to + 1).reverse().map((p) => [p[0], p[1]]))));
  };
  cut(0, ia, "tendon"); cut(ia, ib, "belly"); cut(ib, N - 1, "tendon");
  const stripe = (pts) => "M" + pts.slice(ia, ib + 1).map((p) => f1(p[0]) + " " + f1(p[1])).join("L");
  if (n > 1) lines.forEach((ln) => fibres.push(stripe(ln)));
  else for (const f of [-0.55, 0, 0.55]) fibres.push(stripe(lines[0].map((p, i) => mix(mix(edges[0].right[i], edges[0].left[i], 0.5), f > 0 ? edges[0].left[i] : edges[0].right[i], Math.abs(f)))));
  const mid = lines[Math.floor(n / 2)][Math.round((ia + ib) / 2)];
  let z = 0; for (const ln of lines) for (let i = ia; i <= ib; i++) z += ln[i][2]; z /= n * (ib - ia + 1);
  return { tendon: zones.tendon.join(""), belly: zones.belly.join(""), fibres: fibres.join(""), z, anchor: [mid[0], mid[1]], L };
}

// The frame that holds the whole rep, so the camera never moves: { scale, ox, oy } for a W x H box.
// focus: "body" (default) or a list of muscle keys to close in on.
export function fit(ex, cam, W, H, { pad = 10, focus = "body", zoom = 1, alignX = 0.5, alignY = 0.5 } = {}) {
  const C = camera(cam); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  const grow = (x, y, r) => { x0 = Math.min(x0, x - r); x1 = Math.max(x1, x + r); y0 = Math.min(y0, y - r); y1 = Math.max(y1, y + r); };
  for (const u of [0, 0.25, 0.5, 0.75, 1]) {
    const F = solve(ex.pose(u));
    if (focus === "body") {
      for (const part of FLESH) for (const side of sidesOf(part)) for (const c of circlesOf(F, C, part.pts, side)) grow(c[0], c[1], c[2]);
      for (const pr of ex.props || []) if (!pr.backdrop) for (const c of circlesOf(F, C, pr.pts, pr.side || "R")) grow(c[0], c[1], c[2]);
      const floor = C.to([0, 0, 0]); y1 = Math.max(y1, floor[1]);
    } else for (const key of focus) for (const side of ex.sides) {
      const m = MUSCLES[key], n = m.strands || 1;
      for (let i = 0; i < n; i++) for (const p of fibre(F, strand(m, i, n), m, side)) { const q = C.to(p); grow(q[0], q[1], m.belly); }
    }
  }
  const bw = (x1 - x0) / zoom, bh = (y1 - y0) / zoom, scale = Math.min((W - 2 * pad) / bw, (H - 2 * pad) / bh);
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  return { scale, ox: pad + (W - 2 * pad - bw * scale) * alignX + bw * scale / 2 - cx * scale, oy: pad + (H - 2 * pad - bh * scale) * alignY + bh * scale / 2 - cy * scale };
}

// The picture at lift fraction u (0 = start of the lift, 1 = end): SVG markup to put inside an <svg>.
// view: { cam, scale, ox, oy, style: "plate" | "app" | "form", W, H, floor?: bool }
// Returns { svg, anchors: { group: [x, y] } } so a page can point labels at the muscles.
const solved = new WeakMap();                 // exercise -> its frames so far, by u
function frameOf(ex, u) {
  let frames = solved.get(ex); if (!frames) solved.set(ex, frames = new Map());
  let F = frames.get(u); if (!F) frames.set(u, F = solve(ex.pose(u)));
  return F;
}
export function draw(ex, info, u, view) {
  const F = frameOf(ex, u), C = camera(view.cam, view.scale, view.ox, view.oy), S = STYLES[view.style], sw = Math.max(1, view.scale * 0.42);
  const out = [], items = [], anchors = {};
  const nearSide = C.to(F.P.femurR)[2] >= C.to(F.P.femurL)[2] ? "R" : "L";
  if (view.floor !== false && Math.abs(view.cam.pitch || 0) <= 8)      // the floor: a line under the feet, when seen from the side
    out.push(`<path d="M0 ${f1(C.to([0, 0, 0])[1])}H${view.W}" stroke="${S.floor}" stroke-width="1.5"/>`);
  const props = (backdrop) => { for (const pr of ex.props || []) if (!!pr.backdrop === backdrop) {
    const c = circlesOf(F, C, pr.pts, pr.side || "R"), d = hullPath(c);
    const s = `<path d="${d}" fill="${S.prop}" stroke="${S.propLine}" stroke-width="${f1(sw)}" stroke-linejoin="round"/>`;
    if (backdrop) out.push(s); else items.push({ z: meanZ(c) + (pr.lift || 0), s });
  } };
  props(true);
  const skin = flesh(F, C, ex);

  if (view.style === "form") {                 // the solid figure: each limb outlined, nearest last
    const groups = {};
    for (const p of skin) (groups[p.group] ||= []).push(p);
    for (const [name, parts] of Object.entries(groups)) {
      const d = parts.map((p) => p.d).join(""), z = parts.reduce((a, p) => a + p.z, 0) / parts.length;
      const far = /[RL]$/.test(name) && !name.endsWith(nearSide), fill = far ? S.bodyFar : S.body;
      items.push({ z: z + (name === "trunk" || name === "head" ? 0 : far ? -6 : 6), s: `<path d="${d}" fill="${S.bodyLine}" stroke="${S.bodyLine}" stroke-width="${f1(sw * 2.4)}" stroke-linejoin="round"/><path d="${d}" fill="${fill}"/>` });
    }
    props(false);
    items.sort((a, b) => a.z - b.z);
    return { svg: out.join("") + items.map((i) => i.s).join(""), anchors };
  }

  // the body's outline, faint, behind the anatomy
  const all = skin.map((p) => p.d).join("");
  out.push(`<path d="${all}" fill="${S.ghostLine}" stroke="${S.ghostLine}" stroke-width="${f1(sw * 2.2)}" stroke-linejoin="round"/><path d="${all}" fill="${S.ghost}"/>`);
  props(false);
  // bones
  for (const b of BONES) for (const side of sidesOf(b)) {
    const far = b.pair && side !== nearSide, sh = shape(F, C, b, side);
    const fill = far ? S.boneFar : S.bone, line = far ? S.boneFarLine : S.boneLine;
    items.push({ z: sh.z, s: sh.stroke
      ? `<path d="${sh.d}" fill="none" stroke="${line}" stroke-width="${f1(sh.stroke + sw * 1.4)}" stroke-linecap="round"/><path d="${sh.d}" fill="none" stroke="${fill}" stroke-width="${f1(sh.stroke)}" stroke-linecap="round"/>`
      : `<path d="${sh.d}" fill="${fill}" stroke="${line}" stroke-width="${f1(sw * 0.7)}" stroke-linejoin="round"/>` });
  }
  // the patellar ligament: tendon only, from the kneecap to the tibial tuberosity
  for (const side of SIDES) {
    const a = C.to(F.P["patella" + side]), b = C.to(F.tuberosity[side]);
    items.push({ z: (a[2] + b[2]) / 2 + 0.6, s: `<path d="M${f1(a[0])} ${f1(a[1])}L${f1(b[0])} ${f1(b[1])}" stroke="${S.tendonLine}" stroke-width="${f1(1.5 * view.scale + sw)}" stroke-linecap="round"/><path d="M${f1(a[0])} ${f1(a[1])}L${f1(b[0])} ${f1(b[1])}" stroke="${S.tendon}" stroke-width="${f1(1.5 * view.scale)}" stroke-linecap="round"/>` });
  }
  // muscles
  const sum = {};
  for (const mu of info.muscles) {
    const m = MUSCLES[mu.key]; if (m.hidden) continue;
    const g = muscleShape(F, C, mu.key, mu.side, Math.max(mu.L0, mu.L1));
    const span = Math.abs(mu.L1 - mu.L0) || 1, c = clamp((Math.max(mu.L0, mu.L1) - g.L) / span, 0, 1);
    const fill = mu.role === "active" ? blend(S.relaxed, S.contracted, c) : mu.role === "passive" ? S.passive : S.help;
    const fibre = mu.role === "help" ? S.helpFibre : S.fibre, dim = mu.side !== nearSide && ex.sides.length > 1 ? ' opacity="0.72"' : "";
    const body = g.tendon + g.belly;
    items.push({ z: g.z + 1.6, s: `<g${dim}><path d="${body}" fill="${S.muscleLine}" stroke="${S.muscleLine}" stroke-width="${f1(sw * 1.3)}" stroke-linejoin="round"/>`
      + (mu.role === "help" && S.help.startsWith("url") ? `<path d="${g.belly}" fill="#4b5260"/>` : "")
      + `<path d="${g.belly}" fill="${fill}"/><path d="${g.tendon}" fill="${S.tendon}"/>`
      + (fibre === "none" ? "" : `<path d="${g.fibres}" fill="none" stroke="${fibre}" stroke-width="${f1(Math.max(0.5, view.scale * 0.13))}" stroke-opacity="${mu.role === "active" ? 0.3 + 0.35 * c : 0.4}"/>`) + "</g>" });
    if (mu.side === nearSide || ex.sides.length === 1) { const a = (sum[mu.group] ||= [0, 0, 0]); a[0] += g.anchor[0]; a[1] += g.anchor[1]; a[2]++; }
  }
  for (const [group, a] of Object.entries(sum)) anchors[group] = [a[0] / a[2], a[1] / a[2]];
  items.sort((a, b) => a.z - b.z);
  return { svg: out.join("") + items.map((i) => i.s).join(""), anchors };
}

// Where a rep is at time t (seconds): the lift fraction u and which phase it's in
// How the weight speeds up and slows down through a lift or a lowering, as the share of the way gone at a share of the
// time: "smooth" eases in and out (the cubic smoothstep, a choice [m]); "minjerk" is the minimum-jerk profile, Flash T &
// Hogan N (1985), J Neurosci 5(7):1688-1703: the path a hand takes between two points that changes its acceleration
// least, which fitted their measured reaching movements (a model of arm movements in general, not measured on a row)
export const EASES = { smooth: (v) => v * v * (3 - 2 * v), minjerk: (v) => v * v * v * (10 - 15 * v + 6 * v * v) };
export function repAt(ex, t, ease = EASES.smooth) {
  const { lower, bottom, lift, top } = ex.tempo, total = lower + bottom + lift + top, x = ((t % total) + total) % total;
  if (x < lift) return { u: ease(x / lift), phase: "lift" };
  if (x < lift + top) return { u: 1, phase: "lift" };
  if (x < lift + top + lower) return { u: 1 - ease((x - lift - top) / lower), phase: "lower" };
  return { u: 0, phase: "lower" };
}

// For mesh.mjs: one fibre's path in the world, and strand i of n filled in between a muscle's fibres
export { fibre as fibreWorld, strand as strandOf, obstacleFrame, pushOut };
// For figure.mjs: the skin's outline (ANSUR II girths and breadths, FLESH), one SVG path per part, in camera C
export { flesh as skinParts };
