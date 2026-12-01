// Stage 9: the whole body measured against ANSUR II, the way the survey measures a man, and each joint the exercises
// bend swept through its range. check.mjs holds the body to the bands below; the page (#whole-body) shows the table.
//
// Every measure is cut on the whole mesh as it is drawn (person-body-<shape>.mjs, 13,380 vertices, posed by skin.mjs
// with the shape's fit), standing as the sheet draws him at rest: arms hanging, palms to the thighs, feet under the hips.
//   girth   the convex hull of the mesh's cross-section (a tape measure spans hollows), in a plane: level for the trunk,
//           head and the thigh at the crotch (as ANSUR II takes them), square to the bone for the other limb measures
//   breadth, depth   the cross-section's width (side to side) and depth (front to back)
//   length, height   between the skeleton's own landmarks (skeleton.mjs; the skin is fitted to them) or from the floor
// Only the vertices whose strongest influence is the part being measured are cut (the hanging hand never adds to the
// thigh, the arm never to the chest). The right side is measured; the left is its mirror.
import { poseBody, frameOf } from "./skin.mjs";
import { solve, at } from "./engine.mjs";
import { LANDMARK } from "./skeleton.mjs";
import { BODY_MESH } from "./body.mjs";
import { ANSUR } from "./ansur.mjs";

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = (a) => Math.hypot(a[0], a[1], a[2]), unit = (a) => mul(a, 1 / len(a));

// ---------------------------------------------------------------- the mesh's parts
// each vertex's strongest influence, as body.mjs names it (a finger keeps its own name: f11R is the right thumb's first bone)
export function partsOf(mesh) { const I = BODY_MESH.influences; return Array.from({ length: mesh.N }, (_, v) => I[mesh.INF[4 * v]]); }
const TRUNK = new Set(["pelvis", "lumbar", "thorax", "scapulaR", "scapulaL", "clavicleR", "clavicleL"]);
const ARMS = /^(humerus|forearm|hand|f\d\d)/, HANDS = /^(forearm|hand|f\d\d)/;
const keepOf = {
  trunk: (n) => TRUNK.has(n),
  trunkArms: (n) => !HANDS.test(n) && !/^(femur|tibia|foot|head|neck)/.test(n),
  trunkLegs: (n) => !ARMS.test(n) && !/^(tibia|foot|head)/.test(n),
  head: (n) => n === "head", neck: (n) => n === "neck",
  humerusR: (n) => n === "humerusR", forearmR: (n) => n === "forearmR" || n === "forearm2R",
  wristR: (n) => n === "forearmR" || n === "forearm2R" || n === "handR", neckUp: (n) => !ARMS.test(n), handR: (n) => n === "handR" || /^f[2-5]\dR$/.test(n),
  thighR: (n) => n === "femurR" || n === "pelvis", femurR: (n) => n === "femurR", tibiaR: (n) => n === "tibiaR", footR: (n) => n === "footR",
};

// ---------------------------------------------------------------- cross-sections
// the points where the plane (through c, normal n) cuts the triangles whose three corners are all kept
export function slice(P, iv, parts, keep, c, n) {
  const out = [], d = (v) => (P[3 * v] - c[0]) * n[0] + (P[3 * v + 1] - c[1]) * n[1] + (P[3 * v + 2] - c[2]) * n[2];
  for (let t = 0; t < iv.length; t += 3) {
    const a = iv[t], b = iv[t + 1], e = iv[t + 2];
    if (!keep(parts[a]) || !keep(parts[b]) || !keep(parts[e])) continue;
    const da = d(a), db = d(b), de = d(e);
    for (const [p, q, dp, dq] of [[a, b, da, db], [b, e, db, de], [e, a, de, da]]) {
      if ((dp < 0) === (dq < 0)) continue;
      const s = dp / (dp - dq); out.push([P[3 * p] + s * (P[3 * q] - P[3 * p]), P[3 * p + 1] + s * (P[3 * q + 1] - P[3 * p + 1]), P[3 * p + 2] + s * (P[3 * q + 2] - P[3 * p + 2])]);
    }
  }
  return out;
}
function hull(pts) {                                       // 2D convex hull (monotone chain)
  const p = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]); if (p.length < 3) return p;
  const x = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), lo = [], hi = [];
  for (const q of p) { while (lo.length >= 2 && x(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (const q of p.slice().reverse()) { while (hi.length >= 2 && x(hi[hi.length - 2], hi[hi.length - 1], q) <= 0) hi.pop(); hi.push(q); }
  return lo.slice(0, -1).concat(hi.slice(0, -1));
}
// a cross-section's girth (hull perimeter), its spans along `across` (in the plane) and square to it, and its widest
// diameter. `side` > 0 keeps only the points on the person's right (z > 0), for a thigh cut level with the other
const ring = (pts, n, across, side = 0) => {
  if (side) pts = pts.filter((p) => p[2] * side > 0);
  if (pts.length < 3) return { girth: 0, wide: 0, deep: 0, diameter: 0, n: 0 };
  const u = unit(sub(across, mul(n, dot(across, n)))), w = cross(n, u), H = hull(pts.map((p) => [dot(p, u), dot(p, w)]));
  let girth = 0, diameter = 0;
  for (let i = 0; i < H.length; i++) { const a = H[i], b = H[(i + 1) % H.length]; girth += Math.hypot(a[0] - b[0], a[1] - b[1]); for (const c of H) diameter = Math.max(diameter, Math.hypot(a[0] - c[0], a[1] - c[1])); }
  const span = (k) => Math.max(...H.map((h) => h[k])) - Math.min(...H.map((h) => h[k]));
  return { girth, wide: span(0), deep: span(1), diameter, n: pts.length };
};
const UP = [0, 1, 0], SIDEWAYS = [0, 0, 1], FORWARD = [1, 0, 0];

// ---------------------------------------------------------------- the measures
// Each: ANSUR II's column (ansur.mjs), what it is in plain words, the part of the body (the table's rows), and its band
// for a trained man of our stature. Bands come from the survey's own spread (sd) about its mean, by kind:
//   frame   the skeleton and the parts that are mostly bone (lengths, heights, head, hands, feet, wrist, ankle): within
//           one deviation of the mean, a man of average proportions (the skeleton is built to the means, skeleton.mjs)
//   muscle  the girths and depths muscle fills (neck, shoulders, chest, thigh, calf): from the mean to one deviation
//           over it; trained, he carries more muscle than the average soldier, not a bodybuilder's
//   flexed  ANSUR II measures the upper arm and forearm with the fist clenched and the muscle tensed; his hang relaxed,
//           which reads smaller, so within one deviation either side
//   waist   from one deviation under the mean to the mean: the survey's men of this height weigh 83.9 kg on average (a
//           body mass index of 27.7, ansur.mjs), and most of the waist's spread is fat (its deviation, 10.6 cm round, is
//           the largest of any girth); a trained man carries less of it
//   hips    from one deviation under the mean to half a deviation over: the pelvis is bone, the fat over it less, the
//           glutes more
//   chest   the chest's width and round, which the survey takes differently from a cut: its men's chest round is 1.95
//           times their width plus depth (105.4 / (28.8 + 25.2)), a boxy section only a tape pressed between the arms
//           gives; a level cut's hull reads 1.6 times on any smooth trunk (MakeHuman's own plain young man: 1.67). So the
//           width may run to two deviations over the mean and the round to one deviation under it; the depth, which the
//           owner reads from the side, keeps the muscle band
export const KINDS = {
  frame: { band: (a) => [a.mean - a.sd, a.mean + a.sd], why: "within one deviation of the mean: a man of average proportions" },
  muscle: { band: (a) => [a.mean, a.mean + a.sd], why: "the mean to one deviation over it: trained, not a bodybuilder" },
  flexed: { band: (a) => [a.mean - a.sd, a.mean + a.sd], why: "within one deviation: ANSUR II tenses the arm, his hangs relaxed" },
  waist: { band: (a) => [a.mean - a.sd, a.mean], why: "one deviation under the mean to the mean: the survey's men are heavy (BMI 27.7); a trained man carries less fat" },
  hips: { band: (a) => [a.mean - a.sd, a.mean + 0.5 * a.sd], why: "one deviation under the mean to half over: the pelvis is bone, less fat over it, more glute" },
  chestWide: { band: (a) => [a.mean - a.sd, a.mean + 2 * a.sd], why: "to two deviations over: the survey's calipers sit between the arms, the cut takes the trunk's whole width" },
  chestRound: { band: (a) => [a.mean - a.sd, a.mean + a.sd], why: "within one deviation: the survey's tape reads a boxier section than a cut's hull (1.95 against 1.6 times width plus depth)" },
};
export const MEASURES = [
  { key: "stature", part: "Height", label: "Height", kind: "frame", how: "floor to the top of the head" },
  { key: "cervicaleheight", part: "Height", label: "Height to the base of the neck (C7)", kind: "frame", how: "floor to the skeleton's C7 landmark" },
  { key: "acromialheight", part: "Height", label: "Height to the shoulder's tip", kind: "frame", how: "floor to the skeleton's acromion" },
  { key: "waistheightomphalion", part: "Height", label: "Height to the navel", kind: "frame", how: "floor to the skeleton's navel landmark" },
  { key: "crotchheight", part: "Height", label: "Crotch height (leg length)", kind: "frame", how: "floor to the trunk's lowest skin between the legs" },
  { key: "kneeheightmidpatella", part: "Height", label: "Height to the kneecap's middle", kind: "frame", how: "floor to the middle of the kneecap (engine.mjs patella)" },
  { key: "headcircumference", part: "Head", label: "Head, round", kind: "frame", how: "largest level girth 5 to 9 cm under the top of the head" },
  { key: "headbreadth", part: "Head", label: "Head, width", kind: "frame", how: "widest level span 4 to 9 cm under the top" },
  { key: "headlength", part: "Head", label: "Head, front to back", kind: "frame", how: "deepest level span 5 to 10 cm under the top" },
  { key: "neckcircumference", part: "Neck", label: "Neck, round", kind: "muscle", how: "smallest girth square to the neck, a quarter to three-quarters up it (the chin left out)" },
  { key: "biacromialbreadth", part: "Shoulders", label: "Shoulders, bone to bone", kind: "frame", how: "between the skeleton's two acromions" },
  { key: "bideltoidbreadth", part: "Shoulders", label: "Shoulders, width across", kind: "muscle", how: "widest level span across the arms, from the shoulder's tip to 12 cm under it" },
  { key: "shouldercircumference", part: "Shoulders", label: "Shoulders, round", kind: "muscle", how: "level girth round trunk and arms where the shoulders are widest" },
  { key: "chestbreadth", part: "Chest", label: "Chest, width", kind: "chestWide", how: "level span of the trunk alone at the nipples (ANSUR II's chest height, as a share of his navel to C7)" },
  { key: "chestdepth", part: "Chest", label: "Chest, front to back", kind: "muscle", how: "the same cross-section's depth" },
  { key: "chestcircumference", part: "Chest", label: "Chest, round", kind: "chestRound", how: "the same cross-section's girth" },
  { key: "waistbreadth", part: "Waist", label: "Waist, width", kind: "waist", how: "level span of the trunk at the navel" },
  { key: "waistdepth", part: "Waist", label: "Waist, front to back", kind: "waist", how: "the same cross-section's depth" },
  { key: "waistcircumference", part: "Waist", label: "Waist, round", kind: "waist", how: "the same cross-section's girth" },
  { key: "hipbreadth", part: "Hips", label: "Hips, width", kind: "hips", how: "widest level span of trunk and thighs between the crotch and the navel" },
  { key: "buttockdepth", part: "Hips", label: "Buttocks, front to back", kind: "hips", how: "depth where the buttocks stand out furthest behind, within 12 cm over the crotch" },
  { key: "buttockcircumference", part: "Hips", label: "Hips, round", kind: "hips", how: "level girth there" },
  { key: "bicepscircumferenceflexed", part: "Upper arm", label: "Upper arm, round", kind: "flexed", how: "largest girth square to the upper arm, 35 to 65% down it (relaxed)" },
  { key: "acromionradialelength", part: "Upper arm", label: "Upper arm, long", kind: "frame", how: "shoulder's tip (acromion) to the elbow" },
  { key: "forearmcircumferenceflexed", part: "Forearm", label: "Forearm, round", kind: "flexed", how: "largest girth square to the forearm, 10 to 45% down it (relaxed)" },
  { key: "radialestylionlength", part: "Forearm", label: "Forearm, long", kind: "frame", how: "elbow to wrist (the joint centres)" },
  { key: "wristcircumference", part: "Wrist", label: "Wrist, round", kind: "frame", how: "smallest girth square to the forearm in its last 15%" },
  { key: "handlength", part: "Hand", label: "Hand, long", kind: "frame", how: "wrist to the middle fingertip, along the hand" },
  { key: "handbreadth", part: "Hand", label: "Hand, width", kind: "frame", how: "across the knuckles, square to the hand, thumb left out" },
  { key: "handcircumference", part: "Hand", label: "Hand, round", kind: "frame", how: "girth there" },
  { key: "thighcircumference", part: "Thigh", label: "Thigh, round", kind: "muscle", how: "level girth of the right thigh 2 cm under the crotch" },
  { key: "lowerthighcircumference", part: "Knee", label: "Just above the knee, round", kind: "muscle", how: "girth square to the thigh 7 cm above the knee's centre (the top of the kneecap)" },
  { key: "calfcircumference", part: "Calf", label: "Calf, round", kind: "muscle", how: "largest girth square to the shin, 15 to 50% down it" },
  { key: "anklecircumference", part: "Ankle", label: "Ankle, round", kind: "frame", how: "smallest girth square to the shin above the ankle bones" },
  { key: "footlength", part: "Foot", label: "Foot, long", kind: "frame", how: "heel to the longest toe" },
  { key: "footbreadthhorizontal", part: "Foot", label: "Foot, width", kind: "frame", how: "widest span across the foot" },
];
export const bandOf = (m) => KINDS[m.kind].band(ANSUR[m.key]);

// the body standing as the sheet draws him at rest (sheet.mjs REST_ARM: arms hanging a little forward and out, elbows
// soft, palms to the thighs), with the shape's broader frame
export const REST_ARM = { shoulder: [5, 6, 0], elbow: 10, pron: 85 };
export const standPose = (shape) => ({ pelvis: { x: 0, y: 0 }, frame: frameOf(shape), R: REST_ARM, L: REST_ARM });

// every measure of a posed whole mesh. mesh: person.mjs unpackMesh's ({ N, REST, INF, WT, iv }); P: its posed
// positions in frame F; parts: partsOf(mesh)
export function measureBody(P, mesh, parts, F) {
  const iv = mesh.iv, N = mesh.N, m = {}, cut = (keep, c, n) => slice(P, iv, parts, keepOf[keep], c, n);
  let floor = 1e9, top = -1e9; for (let v = 0; v < N; v++) { floor = Math.min(floor, P[3 * v + 1]); top = Math.max(top, P[3 * v + 1]); }
  const H = (y) => y - floor, level = (y) => [0, y, 0], lm = (name) => at(F, LANDMARK[name], "R");
  const scan = (a, b, step, f) => { const out = []; for (let y = a; y <= b + 1e-9; y += step) out.push([y, f(y)]); return out; };
  const best = (rows, k, most = true) => rows.reduce((q, r) => ((most ? r[1][k] > q[1][k] : r[1][k] < q[1][k] && r[1][k] > 0) ? r : q));
  m.stature = H(top);
  m.cervicaleheight = H(lm("c7")[1]); m.acromialheight = H(lm("acromion")[1]); m.waistheightomphalion = H(lm("navel")[1]);
  // the crotch: the lowest skin of the trunk itself on the midline (the thighs touch each other below it)
  let crotch = 1e9; for (let v = 0; v < N; v++) if (parts[v] === "pelvis" && Math.abs(P[3 * v + 2]) < 2) crotch = Math.min(crotch, P[3 * v + 1]);
  m.crotchheight = H(crotch);
  m.kneeheightmidpatella = H(F.P.patellaR[1]);
  // head
  const head = scan(top - 11, top - 4, 0.5, (y) => ring(cut("head", level(y), UP), UP, SIDEWAYS));
  m.headcircumference = best(head.filter(([y]) => y >= top - 9 && y <= top - 5), "girth")[1].girth;
  m.headbreadth = best(head.filter(([y]) => y >= top - 9), "wide")[1].wide;
  m.headlength = best(head.filter(([y]) => y >= top - 10 && y <= top - 5), "deep")[1].deep;
  // neck: square to the neck, from the neck joint to the head's
  const n0 = F.P.neck, n1 = F.P.head, na = unit(sub(n1, n0));
  const neck = []; for (let f = 0.25; f <= 0.75; f += 0.05) neck.push([f, ring(cut("neckUp", add(n0, mul(sub(n1, n0), f)), na), na, SIDEWAYS)]);
  m.neckcircumference = best(neck, "girth", false)[1].girth;
  // shoulders
  const acro = lm("acromion")[1], sh = scan(acro - 12, acro, 0.5, (y) => ring(cut("trunkArms", level(y), UP), UP, SIDEWAYS)), shB = best(sh, "wide");
  m.bideltoidbreadth = shB[1].wide; m.shouldercircumference = shB[1].girth;
  // chest at ANSUR II's chest height, placed on his own trunk: the same share of the way from his navel to his C7 as in
  // the survey (his skeleton is taller than the sample, skeleton.mjs, so the survey's height from the floor would miss)
  const navel = lm("navel")[1], c7 = lm("c7")[1], A = (k) => ANSUR[k].mean;
  m.chestAt = navel + ((A("chestheight") - A("waistheightomphalion")) / (A("cervicaleheight") - A("waistheightomphalion"))) * (c7 - navel);
  const chest = ring(cut("trunk", level(m.chestAt), UP), UP, SIDEWAYS); m.chestAt = H(m.chestAt);
  m.chestbreadth = chest.wide; m.chestdepth = chest.deep; m.chestcircumference = chest.girth;
  // waist at the navel
  const waist = ring(cut("trunk", level(navel), UP), UP, SIDEWAYS);
  m.waistbreadth = waist.wide; m.waistdepth = waist.deep; m.waistcircumference = waist.girth;
  // hips: from the crotch to 3 cm under the navel; the buttocks where they stand out furthest behind, within 12 cm of
  // the crotch (ANSUR II's buttock height is 4 cm over its crotch height; higher up, the sacrum would count)
  const hips = scan(crotch + 1, navel - 3, 0.5, (y) => { const p = cut("trunkLegs", level(y), UP); return { ...ring(p, UP, SIDEWAYS), back: p.length ? Math.min(...p.map((q) => q[0])) : 0 }; });
  m.hipbreadth = best(hips, "wide")[1].wide;
  const seat = hips.filter(([y]) => y <= crotch + 12).reduce((q, r) => (r[1].back < q[1].back ? r : q));
  m.buttockdepth = seat[1].deep; m.buttockcircumference = seat[1].girth; m.buttockAt = H(seat[0]);
  // a limb's rings square to its bone, from joint a to joint b, at fractions f0..f1
  const along = (keep, a, b, f0, f1, k, most) => { const ax = unit(sub(b, a)), rows = []; for (let f = f0; f <= f1 + 1e-9; f += 0.025) rows.push([f, ring(cut(keep, add(a, mul(sub(b, a), f)), ax), ax, SIDEWAYS)]); return best(rows, k, most); };
  const shR = F.P.humerusR, el = F.P.forearmR, wr = F.P.handR, hip = F.P.femurR, kn = F.P.tibiaR, an = F.P.footR;
  m.bicepscircumferenceflexed = along("humerusR", shR, el, 0.35, 0.65, "girth", true)[1].girth;
  m.forearmcircumferenceflexed = along("forearmR", el, wr, 0.1, 0.45, "girth", true)[1].girth;
  m.wristcircumference = along("wristR", el, wr, 0.85, 1.0, "girth", false)[1].girth;
  m.acromionradialelength = len(sub(el, lm("acromion"))); m.biacromialbreadth = 2 * Math.abs(lm("acromion")[2]); m.radialestylionlength = len(sub(wr, el));
  // the hand: along the forearm's line (wrist straight in the anatomical position)
  const ha = unit(sub(wr, el)); let reachH = 0; for (let v = 0; v < N; v++) if (keepOf.handR(parts[v]) || /^f1\dR$/.test(parts[v])) reachH = Math.max(reachH, dot(sub([P[3 * v], P[3 * v + 1], P[3 * v + 2]], wr), ha));
  m.handlength = reachH;
  const knuck = ring(cut("handR", add(wr, mul(ha, 0.52 * reachH)), ha), ha, SIDEWAYS);
  m.handbreadth = knuck.diameter; m.handcircumference = knuck.girth;
  // the thigh, level, 2 cm under the crotch (the gluteal furrow), the right thigh alone
  m.thighcircumference = ring(cut("thighR", level(crotch - 2), UP), UP, SIDEWAYS, 1).girth;
  const fa = unit(sub(kn, hip)); m.lowerthighcircumference = ring(cut("femurR", sub(kn, mul(fa, 7)), fa), fa, SIDEWAYS).girth;
  m.calfcircumference = along("tibiaR", kn, an, 0.15, 0.5, "girth", true)[1].girth;
  m.anklecircumference = along("tibiaR", kn, an, 0.6, 0.9, "girth", false)[1].girth;
  let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
  for (let v = 0; v < N; v++) if (parts[v] === "footR") { x0 = Math.min(x0, P[3 * v]); x1 = Math.max(x1, P[3 * v]); z0 = Math.min(z0, P[3 * v + 2]); z1 = Math.max(z1, P[3 * v + 2]); }
  m.footlength = x1 - x0; m.footbreadthhorizontal = z1 - z0;
  return m;
}

// the audit of one body: each measure, ANSUR II's mean and deviation, the band, in or out, and how many deviations off
export function audit(m) {
  return MEASURES.map((d) => {
    const a = ANSUR[d.key], [lo, hi] = bandOf(d), v = m[d.key];
    return { ...d, him: v, mean: a.mean, sd: a.sd, lo, hi, ok: v >= lo && v <= hi, off: v < lo ? (v - lo) / a.sd : v > hi ? (v - hi) / a.sd : 0, z: (v - a.mean) / a.sd };
  });
}

// ---------------------------------------------------------------- the joints, swept
// Each joint the library's exercises bend, from rest to the end of its range, in steps. For each step: the girth of the
// ring on either side of the joint (square to that bone, `near` cm from the joint centre), the share of the body's
// volume within `r` cm of the joint centre that is still there (counted on a 1.5 cm grid by winding number, so skin
// folded into itself counts once: a loss is skin collapsing or passing through skin), and, for the spine and hip, the
// trunk's depth at the chest. Ranges: Soucie et al. 2011 (the CDC's normal range study, men 20-44) for the elbow (144.6),
// hip flexion (130.4) and knee (137.7); the rest from the AAOS norms as Physiopedia gives them (secondary): wrist
// flexion 80 and extension 70, hip abduction 45, ankle dorsiflexion 20 and plantarflexion 50, the low back's flexion
// 60 and extension 25, the trunk's turn 45, the neck's flexion 45 and extension 45 (here split between neck and head).
// Each ring: the segment whose axis it is square to (`col` 1: the segment's own long axis, 0: its forward axis, for the
// foot), the joint centre it is measured from, how far along that axis (cm, + toward the segment's top), and the parts cut.
const arm = (o) => ({ R: o }), ringOf = (seg, from, d, keep, col = 1) => ({ seg, from, d, keep, col });
export const SWEEPS = [
  { id: "elbow", label: "Elbow, bending", to: 140, pose: (a) => arm({ elbow: a }), at: "forearmR", r: 8, rings: [ringOf("humerusR", "forearmR", 6, "humerusR"), ringOf("forearmR", "forearmR", -6, "forearmR")], used: "curls, presses, rows, triceps extensions" },
  { id: "wristF", label: "Wrist, bending forward", to: 70, pose: (a) => arm({ wrist: a }), at: "handR", r: 6, rings: [ringOf("forearmR", "handR", 4, "wristR"), ringOf("handR", "handR", -4, "handR")], used: "holding the weight, the hand on the bench" },
  { id: "wristB", label: "Wrist, bending back", to: -60, pose: (a) => arm({ wrist: a }), at: "handR", r: 6, rings: [ringOf("forearmR", "handR", 4, "wristR"), ringOf("handR", "handR", -4, "handR")], used: "push-ups, the plank, hands on the floor" },
  { id: "spineF", label: "Spine, rounding forward", to: 60, pose: (a) => ({ spine: { lumbar: a * 0.6, thorax: a * 0.4 } }), at: "lumbar", r: 12, rings: [ringOf("pelvis", "lumbar", -4, "trunk"), ringOf("thorax", "thorax", 4, "trunk")], depth: true, used: "cat-cow, the curl-up, the dead bug" },
  { id: "spineB", label: "Spine, arching back", to: -25, pose: (a) => ({ spine: { lumbar: a * 0.7, thorax: a * 0.3 } }), at: "lumbar", r: 12, rings: [ringOf("pelvis", "lumbar", -4, "trunk"), ringOf("thorax", "thorax", 4, "trunk")], depth: true, used: "cat-cow, the couch stretch" },
  { id: "spineT", label: "Spine, turning", to: 45, pose: (a) => ({ spine: { twist: a } }), at: "thorax", r: 12, rings: [ringOf("lumbar", "thorax", -6, "trunk"), ringOf("thorax", "thorax", 8, "trunk")], depth: true, used: "the lunge with a twist, thread the needle" },
  { id: "hipF", label: "Hip, bending (knee bent)", to: 120, pose: (a) => ({ R: { hip: [a, 0, 0], knee: Math.min(90, a * 1.2) } }), at: "femurR", r: 12, rings: [ringOf("pelvis", "femurR", 6, "trunk"), ringOf("femurR", "femurR", -12, "femurR")], depth: true, used: "squats, lunges, the bridge, lying stretches" },
  { id: "hipA", label: "Hip, out to the side", to: 45, pose: (a) => ({ R: { hip: [0, a, 0] } }), at: "femurR", r: 12, rings: [ringOf("pelvis", "femurR", 6, "trunk"), ringOf("femurR", "femurR", -12, "femurR")], used: "the side plank, the Copenhagen plank, sumo stance" },
  { id: "knee", label: "Knee, bending", to: 135, pose: (a) => ({ R: { knee: a } }), at: "tibiaR", r: 9, rings: [ringOf("femurR", "tibiaR", 7, "femurR"), ringOf("tibiaR", "tibiaR", -7, "tibiaR")], used: "squats, lunges, kneeling, the leg curl" },
  { id: "ankleU", label: "Ankle, toes up", to: 20, pose: (a) => ({ R: { ankle: a } }), at: "footR", r: 7, rings: [ringOf("tibiaR", "footR", 6, "tibiaR"), ringOf("footR", "footR", 6, "footR", 0)], used: "the squat's bottom, tibialis raises" },
  { id: "ankleD", label: "Ankle, toes pointed", to: -45, pose: (a) => ({ R: { ankle: a } }), at: "footR", r: 7, rings: [ringOf("tibiaR", "footR", 6, "tibiaR"), ringOf("footR", "footR", 6, "footR", 0)], used: "calf raises, lying, kneeling" },
  { id: "neckF", label: "Neck, chin down", to: 45, pose: (a) => ({ spine: { neck: a * 0.6, head: a * 0.4 } }), at: "neck", r: 9, rings: [ringOf("thorax", "neck", -5, "trunk"), ringOf("neck", "neck", 6, "neck")], used: "the curl-up, cat-cow, the hinge" },
  { id: "neckB", label: "Neck, chin up", to: -45, pose: (a) => ({ spine: { neck: a * 0.6, head: a * 0.4 } }), at: "neck", r: 9, rings: [ringOf("thorax", "neck", -5, "trunk"), ringOf("neck", "neck", 6, "neck")], used: "cat-cow, lying on the front (the Y-T-W)" },
];
export const SWEEP_STEPS = 5;                                  // rest plus five steps to the end of the range
// the volume inside the mesh within r of c, on a grid (cm^3)
export function volumeNear(P, iv, c, r, step = 1.5) {
  const tris = iv; let inside = 0, total = 0;
  for (let x = -r; x <= r; x += step) for (let y = -r; y <= r; y += step) for (let z = -r; z <= r; z += step) {
    if (x * x + y * y + z * z > r * r) continue; total++;
    const p = [c[0] + x, c[1] + y, c[2] + z]; let w = 0;
    for (let t = 0; t < tris.length; t += 3) {
      const A = tris[t] * 3, B = tris[t + 1] * 3, C = tris[t + 2] * 3;
      const ax = P[A] - p[0], ay = P[A + 1] - p[1], az = P[A + 2] - p[2], bx = P[B] - p[0], by = P[B + 1] - p[1], bz = P[B + 2] - p[2], cx = P[C] - p[0], cy = P[C + 1] - p[1], cz = P[C + 2] - p[2];
      const la = Math.hypot(ax, ay, az), lb = Math.hypot(bx, by, bz), lc = Math.hypot(cx, cy, cz);
      const det = ax * (by * cz - bz * cy) - ay * (bx * cz - bz * cx) + az * (bx * cy - by * cx);
      w += 2 * Math.atan2(det, la * lb * lc + (ax * bx + ay * by + az * bz) * lc + (bx * cx + by * cy + bz * cz) * la + (cx * ax + cy * ay + cz * az) * lb);
    }
    if (w / (4 * Math.PI) >= 0.5) inside++;
  }
  return inside * step ** 3;
}
// one sweep: rows of { angle, a, b (the rings' girths), vol, depth }. influences: the shape's (skin.mjs shapeInfluences)
export function sweep(s, mesh, parts, influences, shape, { steps = SWEEP_STEPS, volume = true, grid = 1.5, post = null } = {}) {
  const rows = [], fr = frameOf(shape);
  for (let i = 0; i <= steps; i++) {
    const angle = (s.to * i) / steps, pose = { pelvis: { x: 0, y: 0 }, frame: fr, R: REST_ARM, L: REST_ARM, ...s.pose(angle) }, F = solve(pose);
    const P = poseBody(F, pose, null, influences, { mesh, dq: post && post.dq }); if (post) post(F, P);
    const ringAt = (q) => { const R = F.R[q.seg], axis = unit([R[0][q.col], R[1][q.col], R[2][q.col]]), p = add(F.P[q.from], mul(axis, q.d)); return ring(slice(P, mesh.iv, parts, keepOf[q.keep], p, axis), axis, SIDEWAYS).girth; };
    const row = { angle, a: ringAt(s.rings[0]), b: ringAt(s.rings[1]) };
    if (volume) row.vol = volumeNear(P, mesh.iv, F.P[s.at], s.r, grid);
    // the chest's depth, across the thorax's own width (so a turn does not read as depth)
    if (s.depth) { const R = F.R.thorax, n = unit([R[0][1], R[1][1], R[2][1]]), fwd = [R[0][0], R[1][0], R[2][0]], c = at(F, ["thorax", -4.15, 43.5, 0], "R"); row.depth = ring(slice(P, mesh.iv, parts, keepOf.trunk, c, n), n, unit([R[0][2], R[1][2], R[2][2]])).deep; row.depthFwd = fwd; }
    rows.push(row);
  }
  const v0 = rows[0].vol, a0 = rows[0].a, b0 = rows[0].b, d0 = rows[0].depth;
  for (const r of rows) { r.volShare = v0 ? r.vol / v0 : 1; r.aShare = r.a / a0; r.bShare = r.b / b0; if (d0) r.depthShare = r.depth / d0; }
  return rows;
}
// a sweep's faults: volume lost or gained near the joint, a ring shrinking or swelling, the chest deepening or thinning
export const SWEEP_LIMITS = { vol: [0.85, 1.15], ring: [0.85, 1.15], depth: [0.9, 1.1] };
export function sweepFaults(rows) {
  const L = SWEEP_LIMITS, out = [];
  for (const r of rows) {
    if (r.volShare < L.vol[0]) out.push({ angle: r.angle, what: "collapses", by: r.volShare }); else if (r.volShare > L.vol[1]) out.push({ angle: r.angle, what: "bunches", by: r.volShare });
    for (const k of ["a", "b"]) { const s = r[k + "Share"]; if (s < L.ring[0]) out.push({ angle: r.angle, what: `ring ${k} thins`, by: s }); else if (s > L.ring[1]) out.push({ angle: r.angle, what: `ring ${k} swells`, by: s }); }
    if (r.depthShare && (r.depthShare < L.depth[0] || r.depthShare > L.depth[1])) out.push({ angle: r.angle, what: "chest depth changes", by: r.depthShare });
  }
  return out;
}

// ---------------------------------------------------------------- one shape, whole: the table and the sweeps
// (check.mjs holds each shape to them; the page draws the table). `grid` is the volume grid's step: check.mjs uses 2.5 cm,
// coarser than the 1.5 the numbers in design/muscle-visuals.md were first taken at, so its known faults are its own.
// moves (stage 10): the share of the skin's following its muscles (moves.mjs), 0 or absent for the bones alone
export async function auditShape(shape, { sweeps = true, volume = true, grid = 2.5, only = null, moves = 0, raises = false } = {}) {
  const { unpackMesh } = await import("./person.mjs"), { shapeInfluences } = await import("./skin.mjs");
  const { PERSON_BODY } = await import(`./person-body${shape === "builtChest50" ? "" : "-" + shape}.mjs`);
  const mesh = unpackMesh(PERSON_BODY.body), parts = partsOf(mesh), inf = shapeInfluences(shape), post = moves ? await movesPost(shape, mesh, inf, moves) : null;
  const pose = standPose(shape), F = solve(pose), P0 = poseBody(F, pose, null, inf, { mesh, dq: post && post.dq }); if (post) post(F, P0);
  const m = measureBody(P0, mesh, parts, F);
  const out = { shape, m, rows: audit(m), sweeps: [], moves };
  if (sweeps) for (const s of SWEEPS) if (!only || only.includes(s.id)) { const rows = sweep(s, mesh, parts, inf, shape, { volume, grid, post }); out.sweeps.push({ id: s.id, label: s.label, used: s.used, rows, faults: sweepFaults(rows) }); }
  if (raises) out.raises = Object.keys(RAISES).map((plane) => ({ plane, rows: raiseSweep(plane, mesh, parts, inf, shape, post) }));
  return out;
}
// the skin following its muscles, as personFrame applies it (moves.mjs), for a mesh posed by the bones
export async function movesPost(shape, mesh, inf, share) {
  const { unpackMoves, applyMoves, keepJoints, JOINT_DQ } = await import("./moves.mjs"), { ringOf } = await import("./person.mjs"), { MOVES_DATA } = await import(`./moves-${shape}.mjs`);
  const D = unpackMoves(MOVES_DATA), rp = { pelvis: { x: 0, y: 0 }, frame: frameOf(shape) }, Prest = poseBody(solve(rp), rp, null, inf, { mesh, blend: "linear" }), ring = ringOf(mesh);
  return Object.assign((F, P) => { applyMoves(D, F, P, mesh, share, ring, Prest); keepJoints(D, F, P, mesh, share); }, { dq: JOINT_DQ });
}

// ---------------------------------------------------------------- stage 10: the arm's raise
// The right arm raised to the side and to the front, every 30 degrees from rest to overhead, with the shoulder's rhythm
// (engine.mjs) as the sheet draws it. Measured at each step:
//   chest: the chest's depth on the raised side: the trunk cut 9 cm to the right of the mid-line (the thorax's own axes),
//     its front-to-back span between 37 and 50 cm up the thorax (the pectoral's height). On a person the pectoral is
//     pulled long and thin as the arm rises (so this falls); skin carried by blended bones keeps its bulge
//   arm: the upper arm's girth 9 cm below the shoulder joint, square to the arm (its own skin only): it should hold
//   pit: how far the armpit's deepest skin is from the shoulder joint, along the trunk's side
export const RAISES = { side: (a) => ({ shoulder: [0, a, 0], pron: 90 }), front: (a) => ({ shoulder: [a, 0, 0], pron: 0 }) };
export const RAISE_ANGLES = [0, 30, 60, 90, 120, 150, 180];
export function raiseSweep(plane, mesh, parts, influences, shape, post = null) {
  const rows = [], fr = frameOf(shape), TR = (n) => TRUNK.has(n);
  for (const angle of RAISE_ANGLES) {
    const pose = { pelvis: { x: 0, y: 0 }, frame: fr, rhythm: true, R: { ...REST_ARM, elbow: 0, ...RAISES[plane](angle) }, L: REST_ARM }, F = solve(pose);
    const P = poseBody(F, pose, null, influences, { mesh, dq: post && post.dq }); if (post) post(F, P);
    const T = F.R.thorax, ax = (c) => unit([T[0][c], T[1][c], T[2][c]]), side = ax(2), fwd = ax(0), up = ax(1);
    const o = at(F, ["thorax", 0, 0, 9], "R"), pts = slice(P, mesh.iv, parts, TR, o, side);
    const base = at(F, ["thorax", 0, 0, 0], "R"), band = pts.filter((p) => { const h = dot(sub(p, base), up); return h >= 37 && h <= 50; });
    const xs = band.map((p) => dot(sub(p, base), fwd)), chest = xs.length ? Math.max(...xs) - Math.min(...xs) : 0, front = xs.length ? Math.max(...xs) : 0;
    const H = F.R.humerusR, ha = unit([H[0][1], H[1][1], H[2][1]]), c = add(F.P.humerusR, mul(ha, -9));
    const arm = ring(slice(P, mesh.iv, parts, (n) => n === "humerusR", c, ha), ha, fwd).girth;
    rows.push({ angle, chest, front, arm });
  }
  for (const r of rows) { r.chestShare = r.chest / rows[0].chest; r.armShare = r.arm / rows[0].arm; }
  return rows;
}
