// node design/anatomy/check.mjs
// Checks the model against what it claims: main muscles shorten while lifting, the body balances, what should
// touch touches, the joints stay inside published ranges, and every frame draws. Exits 1 if anything fails.
import { solve, at, angles, centreOfMass, muscleLength, study, fit, draw, STYLES, sub, len } from "./engine.mjs";
import { EXERCISES, SOURCES as MOVES, MATA_HIP, DUMBBELL, kneeOver, RDL, FLOOR_PRESS } from "./exercises.mjs";
import { MUSCLES, GROUPS } from "./muscles.mjs";
import { BODY, LANDMARK, JOINT, FLOOR, SPINOUS, RIBCAGE, SIDES, SOURCES as BONES_SRC } from "./skeleton.mjs";
import { HJC, ASIS_MID, PATELLAR_LIGAMENT, SHOULDER, ELBOW } from "./gait2392.mjs";
import { TSM_REGISTRATION, TSM_LANDMARKS, TSM_GH } from "./tsm.mjs";
import { attachments, nearestBone, BONES3D, drawnLength, spindleVolume, muscleFrame } from "./mesh.mjs";
import { closeupScenes, regionBox, modelOfF } from "./gl.mjs";
import { prepareFigure, figureBox, FIGURE_LOOKS, FIGURE_MUSCLES } from "./figure.mjs";
import { SURFACES, FITS, poseSurface, volumeOf, surfaceLength, pathLength, binding, carrier, glides } from "./surface.mjs";
import { COMPOSITIONS, prepareReal, prepareClose, closeSplit, workingOf, VERSIONS, GROUNDS, prepareMove, moveAt, closeness, loopLength, FRAMINGS, mainBox, labelsAt, coverMap, greenAround, LABEL_R, LABEL_FILL, leaderCrossing } from "./real.mjs";
import { TEACH, REP_CAMS, MODEL_BODY, SETUP_CAM, SHOT, STILL, SQUAT_SETUP, captionOf, setupLength, enterOf, stillLabels, prepareTeach, teachAt, teachLength, contactMarks, chipBoxes, workingText, partCover, insetBox, windowOutline, windowShown, shownShare, cutAtOf } from "./teach.mjs";
import { BENCH } from "./exercises.mjs";
import { BODIES, bodyMeasures, ANSUR_MEN } from "./bodies.mjs";
import { readFileSync } from "fs";
import { runInNewContext } from "vm";
import { poseBody, fitInfluences, shapeInfluences, windingNumber, frameOf, BODY_INDEX, BODY_SIZE, FIT_DEPTH, SHAPE_NAMES } from "./skin.mjs";

let failed = 0;
const n1 = (v) => (v >= 0 ? " " : "") + v.toFixed(1);
const ok = (pass, what, detail = "") => { if (!pass) failed++; console.log(`  ${pass ? "ok  " : "FAIL"}  ${what}${detail ? "  " + detail : ""}`); };
const note = (s) => console.log("        " + s);
// a line of an exercise's text that the picture cannot honestly show (the owner's rule: report it, build the rest, never
// draw around it, never edit library.js from here): printed and listed at the end, not counted as a failure
const unstood = [];
const stands = (pass, what, detail = "") => { if (!pass) unstood.push(what); console.log(`  ${pass ? "ok  " : "TEXT"}  ${what}${detail ? "  " + detail : ""}`); };
const STEPS = 20;

// --- the convex hull of [x, z] points, and how far inside it a point is (negative = outside)
function inside(pts, p) {
  const s = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]), turn = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = [], up = [];
  for (const q of s) { while (lo.length > 1 && turn(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (const q of s.reverse()) { while (up.length > 1 && turn(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  const h = lo.slice(0, -1).concat(up.slice(0, -1)); let d = Infinity;
  for (let i = 0; i < h.length; i++) { const a = h[i], b = h[(i + 1) % h.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]); d = Math.min(d, turn(a, b, p) / l); }
  return d;
}

console.log("\nThe skeleton");
{
  const stand = solve({ pelvis: { x: 0, y: -FLOOR, lean: 0 } });
  const top = at(stand, LANDMARK.vertex)[1], heel = at(stand, LANDMARK.heel)[1];
  ok(Math.abs(heel) < 0.01, "standing, the heel is on the floor", `${heel.toFixed(2)} cm`);
  ok(Math.abs(top - 177.7) < 0.5, "standing height is de Leva's lengths stacked", `${top.toFixed(1)} cm (his sample stood ${BODY.stature}; the published lengths are kept, not stretched)`);
  ok(Math.abs(len(sub(JOINT.tibia, JOINT.femur)) - BODY.thigh) < 0.05 && Math.abs(JOINT.tibia[1] - JOINT.foot[1] - BODY.shank) < 0.05, "thigh and shank are de Leva's", `${len(sub(JOINT.tibia, JOINT.femur)).toFixed(2)} and ${(JOINT.tibia[1] - JOINT.foot[1]).toFixed(2)} cm`);
  const a = angles(stand);
  ok(Math.abs(a.knee) < 0.01 && Math.abs(a.hip.flex) < 0.01 && Math.abs(a.ankle) < 0.01 && Math.abs(a.shoulder.flex) < 0.01, "the anatomical position reads zero at every joint");
  const com = centreOfMass(stand), heelX = at(stand, LANDMARK.heel)[0], toeX = at(stand, LANDMARK.toe)[0];
  ok(com[0] > heelX && com[0] < toeX, "standing, the centre of mass is over the feet", `${(com[0] - heelX).toFixed(1)} cm ahead of the heel, ${(com[1] / top * 100).toFixed(1)}% of height (de Leva: 56-57%)`);
  const quad = solve({ pelvis: { x: 0, y: -FLOOR, lean: 0 }, R: { knee: 90 } });
  const lig = len(sub(quad.P.patellaR, quad.tuberosity.R));
  ok(Math.abs(lig - PATELLAR_LIGAMENT) < 0.3, "the patellar ligament keeps its length as the knee bends", `${lig.toFixed(2)} cm at 90 degrees, ${PATELLAR_LIGAMENT} fitted`);
  // Bell's regression against the pelvis used here, for information: the pelvis is Delp's, not Bell's
  const w = BODY.asisWidth, asisZ = LANDMARK.asis[3];
  note(`hip joint centre from the ASIS, cm (back, down, in): this model (Delp) ${ASIS_MID[0].toFixed(1)}, ${ASIS_MID[1].toFixed(1)}, ${(asisZ - HJC[2]).toFixed(1)}`);
  note(`  Bell et al. as quoted (22% / 30% / 14% of ASIS width ${w}): ${(0.22 * w).toFixed(1)}, ${(0.30 * w).toFixed(1)}, ${(0.14 * w).toFixed(1)}; or 19.3% back: ${(0.193 * w).toFixed(1)}`);
  note(`  not a pass/fail: Bell 1990 could not be read directly (${BONES_SRC.bell.split(".")[0].slice(0, 44)}...), and Delp's pelvis is one digitised specimen`);
}

console.log("\nThe muscles on the bones");
{
  // Every origin and insertion lies on the surface of its bone, within 1 cm (a tendon's thickness), measured to the
  // OpenSim bone meshes (bones.mjs) of the segment the point rides on. The quadriceps' kneecap ends are not checked:
  // Gait 2392 has no patella mesh.
  const LIMIT = 1.0;
  // A measured point that misses is reported, never moved: moving it would change a measured muscle length.
  const MEASURED_MISS = { "bifem insertion": "Delp's own insertion, 1.14 cm from the tibia and fibula meshes of the same file",
    "psoas origin": "Delp's own origin, one point for an origin spread over the lumbar vertebrae, on Gait 2392's pelvis (it has no lumbar joint), carried onto this lumbar spine (batch 1)" };
  const MISS_LIMIT = { "psoas origin": 2.0 };
  const ends = Object.keys(MUSCLES).flatMap(attachments);
  let worst = { d: 0 }, n = 0, miss = 0;
  for (const a of ends) {
    const r = nearestBone(a.ref[0], a.ref.slice(1)), id = `${a.key} ${a.end}`, src = MUSCLES[a.key].src;
    if (r.d > LIMIT && MEASURED_MISS[id] && src !== "m") { console.log(`  kept  ${MUSCLES[a.key].name} ${a.end}: ${r.d.toFixed(2)} cm from the ${r.part} (${MEASURED_MISS[id]}; not moved)`); ok(r.d < (MISS_LIMIT[id] || LIMIT + 0.2), `  ...and it has not drifted further`, `${r.d.toFixed(2)} cm`); continue; }
    if (r.d > LIMIT) miss++, ok(false, `${MUSCLES[a.key].name} ${a.end}${a.fibre >= 0 ? " (fibre " + (a.fibre + 1) + ")" : " (drawn)"} on the ${a.ref[0]}`, `${r.d.toFixed(2)} cm from the ${r.part}`);
    n++; if (r.d > worst.d) worst = { ...r, id };
  }
  ok(!miss, `the other ${n} attachment points lie within ${LIMIT} cm of their bone's surface`, `farthest ${worst.d.toFixed(2)} cm (${worst.id}, on the ${worst.part})`);
  // the drawing: a spindle keeps its volume as it shortens; a sheet has a pale tendon area for every fibre
  let drift = 0, which = "";
  for (const ex of EXERCISES) for (const u of [0, 1]) {
    const F0 = solve(ex.pose(0)), F = solve(ex.pose(u));
    for (const [key, m] of Object.entries(MUSCLES)) if (m.kind === "spindle") for (const side of ex.sides) {
      const L0 = Math.max(drawnLength(F0, key, side), drawnLength(solve(ex.pose(1)), key, side)), v0 = spindleVolume(m, L0, L0), v = spindleVolume(m, drawnLength(F, key, side), L0);
      if (Math.abs(v / v0 - 1) > drift) { drift = Math.abs(v / v0 - 1); which = `${m.name}, ${ex.name}`; }
    }
  }
  ok(drift < 0.005, "every spindle muscle keeps its volume through the rep (its belly thickens as it shortens)", `within ${(drift * 100).toFixed(2)}% (${which})`);
  const sheets = Object.values(MUSCLES).filter((m) => m.kind === "sheet");
  ok(Object.values(MUSCLES).every((m) => m.kind === "sheet" || m.kind === "spindle"), "every muscle is drawn as a spindle or a sheet", `${sheets.length} sheets`);
  ok(sheets.every((m) => m.tendonFibres?.length === (m.draw || m.fibres).length && m.tendonFibres.every(([a, b]) => a >= 0 && b >= 0 && a + b < 0.9)), "every sheet's fibre has its tendon fractions, and some belly left");
  // the drawn back sheets lie on the ribs, not through them: no strand point has rib mesh more than 2 mm farther out along
  // the ray from the ribcage's centre (2 degree cone), at the row's start and end and standing
  {
    const ribs = []; for (const b of BONES3D) if (b.seg === "thorax" && /rib/.test(b.part)) for (let k = 0; k < b.pos.length; k += 3) ribs.push([b.pos[k], b.pos[k + 1], b.pos[k + 2]]);
    const row = EXERCISES.find((e) => e.id !== "gobletsquat"), cos2 = Math.cos(2 * Math.PI / 180);
    let worst = 0, where = "";
    for (const [label, F] of [["standing", solve({ pelvis: { x: 0, y: -FLOOR, lean: 0 } })], [row.name + " start", solve(row.pose(0))], [row.name + " end", solve(row.pose(1))]])
      for (const key of ["lat", "rhomboids", "midtrap"]) for (const s of muscleFrame(F, key, "R")) for (const p of s.slice(1, -1)) {
        const d = sub(p, F.P.thorax), R = F.R.thorax, g = [0, 1, 2].map((j) => JOINT.thorax[j] + R[0][j] * d[0] + R[1][j] * d[1] + R[2][j] * d[2]);
        const c = RIBCAGE.c, gr = sub(g, c), r = len(gr);
        for (const v of ribs) { const w = sub(v, c), l = len(w); if (l - r > worst && (w[0] * gr[0] + w[1] * gr[1] + w[2] * gr[2]) / (l * r) > cos2) { worst = l - r; where = `${MUSCLES[key].name}, ${label}`; } }
      }
    ok(worst <= 0.2, "the lat, rhomboids and middle trapezius are drawn over the ribs, not through them", worst > 0 ? `deepest ${worst.toFixed(2)} cm (${where})` : "");
  }
  // Shoulder flexion moment arms of the [T] back-of-shoulder paths against Ackland 2008 (cadavers, scapula fixed, as
  // here: the scapula does not move with the arm in this pose). Arm = dL/d(flexion), mm: + extends (an extensor
  // lengthens as the arm rises). Tolerance: Ackland's curves are read from his Fig. 3 to +/-2 mm, and published moment
  // arms for the same muscle differ by up to 2x between studies, so a value passes if it lies within
  // [Ackland / 2 - 2, 2 x Ackland + 2] mm. The lat is checked from 30 degrees: Ackland measured it from 10 degrees only.
  // Only like with like: Ackland's superior lat is the fibres from the thoracic spines, the tsm's _S (T6-T7). His middle
  // and inferior parts arise from the lumbar spine and the iliac crest; this model has no such fibres (the tsm's trunk is
  // the thorax alone), so they are not compared. The tsm's _M (T10, thoracic too) and _I (the ribs) are printed only.
  const ACK = { reardelt: { f: [0], at: [31, 33, 30, 23, 16], from: 0 }, "lat, superior": { f: [0], at: [13, 20, 20, 8, 0], from: 30 } };
  // Published data that misses is kept, not tuned, as with MEASURED_MISS: each entry is how far outside the allowed range
  // the tsm's path lies (mm), and the check fails if it drifts more than 1 mm further.
  const ACK_KEPT = {
    "reardelt 90": [8.3, "the tsm as published: its path's first stretch, between two points on the shoulder blade, grazes its deltsca ellipsoid, so by OpenSim's rule (only the first stretch a line crosses is wrapped) the stretch to the humerus never wraps"],
    "reardelt 120": [19.7, "the same: past 60 degrees the stretch to the humerus runs straight through deltsca, and the arm turns flexor"],
    "lat, superior 120": [1.7, "the tsm as published: 3.7 mm where Ackland's Table 1 gives 0.1, 1.7 mm beyond the allowed range"],
  };
  const pose = (fl) => solve({ pelvis: { x: 0, y: -FLOOR, lean: 0 }, R: { shoulder: [fl, 0, 0] } }), ANG = [0, 30, 60, 90, 120];
  const band = (v) => [v / 2 - 2, 2 * v + 2];
  const armsOf = (key, f) => { const m = MUSCLES[key], all = m.fibres; m.fibres = f; const r = ANG.map((fl) => (muscleLength(pose(fl + 1), key) - muscleLength(pose(fl - 1), key)) / 2 * 1800 / Math.PI); m.fibres = all; return r; };
  const row = (v) => v.map((x) => x.toFixed(0).padStart(4)).join("");
  note("shoulder extension moment arms (mm, + extends) at flexion 0, 30, 60, 90, 120 degrees, model vs Ackland 2008 [allowed]");
  for (const [what, a] of Object.entries(ACK)) {
    const key = what.split(",")[0], arm = armsOf(key, a.f.map((i) => MUSCLES[key].fibres[i])), bad = [];
    ANG.forEach((fl, i) => {
      if (fl < a.from) return;
      const [lo, hi] = band(a.at[i]), out = Math.max(lo - arm[i], arm[i] - hi, 0), kept = ACK_KEPT[`${what} ${fl}`];
      if (kept) { console.log(`  kept  ${what} at ${fl} degrees: ${arm[i].toFixed(1)} mm, ${out.toFixed(1)} outside ${lo.toFixed(0)}..${hi.toFixed(0)} (${kept[1]}; not tuned)`); ok(out <= kept[0] + 1, "  ...and it has not drifted further", `${out.toFixed(1)} mm out, kept at ${kept[0]}`); }
      else if (out > 0) bad.push(fl);
    });
    ok(!bad.length, `${what}: shoulder extension moment arm within the allowed range of Ackland's${a.from ? ` from ${a.from} degrees` : ""}${Object.keys(ACK_KEPT).some((k) => k.startsWith(what + " ")) ? " (apart from the kept angles)" : ""}`, bad.length ? `out at ${bad.join(", ")} degrees` : "");
    note(`  model ${row(arm)}   Ackland ${a.at.map((v) => String(v).padStart(4)).join("")}   [${a.at.map((v) => band(v).map((x) => x.toFixed(0)).join("..")).join(" ")}]`);
  }
  note("not compared: Ackland's middle (lumbar) and inferior (iliac) lat; this model has no lumbar or iliac lat fibres. Printed only:");
  note(`  lat _M (T10, thoracic)  ${row(armsOf("lat", [MUSCLES.lat.fibres[1]]))}`);
  note(`  lat _I (lowest ribs)    ${row(armsOf("lat", [MUSCLES.lat.fibres[2]]))}`);
  // Batch 1, the floor press: the chest and the deltoid's front and middle fibres against Ackland 2008's Table 1 (J Anat
  // 213:383-390): each region's largest and smallest flexion and abduction moment arm and the angle where it falls (mm,
  // + flexes or abducts: the muscle shortens as the arm rises). Like with like: his superior pectoralis is the clavicular
  // head (the tsm's _S), his middle the sternal fibres (_M), his inferior the lower costal fibres (_I, from the sixth
  // rib's cartilage). Same allowed range as above (half to twice his value, 2 mm either way; for a negative value the
  // range mirrored). Misses are the tsm's paths as published (two or three points, the thorax and deltsca wraps as the
  // tsm sets them), kept, not tuned: the check fails if one drifts more than 1 mm further.
  const ACK_TABLE = [
    ["flexion", "frontdelt", 0, "anterior deltoid", [[2.5, 11.6], [120, 40.0]]], ["flexion", "middelt", 0, "middle deltoid", [[2.5, 0.0], [120, 12.2]]],
    ["flexion", "pecClav", 0, "superior pectoralis", [[2.5, 9.6], [71, 53.7]]], ["flexion", "pecStern", 0, "middle pectoralis", [[2.5, 4.4], [45, 15.9]]],
    ["flexion", "pecStern", 1, "inferior pectoralis", [[2.5, 1.9], [98, -9.3]]],
    ["abduction", "frontdelt", 0, "anterior deltoid", [[2.5, 2.0], [120, 30.2]]], ["abduction", "middelt", 0, "middle deltoid", [[2.5, 8.3], [86, 29.1]]],
    ["abduction", "pecClav", 0, "superior pectoralis", [[2.5, -3.0], [120, 11.2]]], ["abduction", "pecStern", 0, "middle pectoralis", [[41, -32.9], [120, -17.7]]],
    ["abduction", "pecStern", 1, "inferior pectoralis", [[64, -33.6], [120, -16.2]]],
  ];
  const TSM_AS_IS = "the tsm as published; not tuned";
  const ACK_TABLE_KEPT = {
    "anterior deltoid flexion 2.5": [0.7, `${TSM_AS_IS}: 25.9 mm where Ackland gives 11.6`],
    "anterior deltoid flexion 120": [6.5, `${TSM_AS_IS}: its path tips over the humeral head past 90 degrees, 11.5 mm where Ackland gives 40`],
    "middle deltoid flexion 2.5": [1.2, `${TSM_AS_IS}: 3.2 mm where Ackland gives 0`],
    "middle deltoid abduction 2.5": [9.0, `${TSM_AS_IS}: 27.6 mm where Ackland gives 8.3; the deltsca wrap holds the fibres out over the greater tubercle (19.2 mm without it)`],
    "superior pectoralis flexion 71": [14.9, `${TSM_AS_IS}: a two-point path from the clavicle straight to the humerus peaks at 13.4 mm near 30 degrees, where Ackland's curve peaks at 53.7`],
    "superior pectoralis abduction 2.5": [25.6, `${TSM_AS_IS}: the straight line from the middle of the clavicle to the humerus passes 3 cm above the joint's centre, an adductor of 33.6 mm where Ackland gives 3.0`],
    "middle pectoralis flexion 45": [8.1, `${TSM_AS_IS}: -2.2 mm where Ackland gives 15.9`],
    "middle pectoralis abduction 120": [12.3, `${TSM_AS_IS}: 5.5 mm (an abductor) where Ackland gives -17.7`],
    "inferior pectoralis flexion 2.5": [0.2, `${TSM_AS_IS}: 6.0 mm where Ackland gives 1.9`],
    "inferior pectoralis abduction 120": [4.2, `${TSM_AS_IS}: -1.9 mm where Ackland gives -16.2`],
  };
  {
    const at = (plane, a) => solve({ pelvis: { x: 0, y: -FLOOR, lean: 0 }, R: { shoulder: plane === "flexion" ? [a, 0, 0] : [0, a, 0] } });
    const armAt = (key, f, plane, a) => { const m = MUSCLES[key], all = m.fibres; m.fibres = [all[f]]; const r = -(muscleLength(at(plane, a + 1), key) - muscleLength(at(plane, a - 1), key)) / 2 * 1800 / Math.PI; m.fibres = all; return r; };
    const range = (v) => (v >= 0 ? [v / 2 - 2, 2 * v + 2] : [2 * v - 2, v / 2 + 2]);
    note("shoulder flexion and abduction moment arms (mm, + flexes or abducts), model vs Ackland 2008 Table 1 [allowed]");
    for (const [plane, key, f, what, pts] of ACK_TABLE) {
      const bad = [], line = [];
      for (const [a, v] of pts) {
        const arm = armAt(key, f, plane, a), [lo, hi] = range(v), out = Math.max(lo - arm, arm - hi, 0), kept = ACK_TABLE_KEPT[`${what} ${plane} ${a}`];
        line.push(`${a} deg: ${arm.toFixed(1)} vs ${v} [${lo.toFixed(1)}..${hi.toFixed(1)}]`);
        if (kept) { console.log(`  kept  ${what}, ${plane} at ${a} degrees: ${out.toFixed(1)} mm outside (${kept[1]})`); ok(out <= kept[0] + 1, "  ...and it has not drifted further", `${out.toFixed(1)} mm outside, kept at ${kept[0]}`); }
        else if (out > 0) bad.push(a);
      }
      ok(!bad.length, `${what} (${MUSCLES[key].name}): shoulder ${plane} moment arm within the allowed range of Ackland's Table 1${pts.some(([a]) => ACK_TABLE_KEPT[`${what} ${plane} ${a}`]) ? " (apart from the kept angles)" : ""}`, bad.length ? `out at ${bad.join(", ")} degrees` : "");
      note(`  ${line.join("; ")}`);
    }
    // The triceps at the elbow: no published moment arms could be read in full (Murray 1995 and 2002, An 1981 and
    // Holzbaur 2005 are paywalled; Murray 2002's abstract gives no values). So only what every source agrees on is
    // asserted, that all three heads extend the elbow at every angle; the model's values are printed for information.
    const elbowAt = (e) => solve({ pelvis: { x: 0, y: -FLOOR, lean: 0 }, R: { shoulder: [5, 6, 0], elbow: e, pron: 85 } }), EA = [5, 30, 60, 90, 120];
    note("elbow extension moment arms of the triceps (mm, + extends; arm hanging, palm in) at elbow flexion 5, 30, 60, 90, 120 degrees; printed only");
    for (const key of ["tricepsLong", "tricepsLat", "tricepsMed"]) {
      const arm = EA.map((e) => (muscleLength(elbowAt(e + 1), key) - muscleLength(elbowAt(e - 1), key)) / 2 * 1800 / Math.PI);
      ok(arm.every((v) => v > 0), `${MUSCLES[key].name} extends the elbow at every angle from 5 to 120 degrees`, arm.map((v) => v.toFixed(1)).join(" "));
      note(`  ${MUSCLES[key].name.padEnd(36)}${row(arm)}`);
    }
  }
  // Where the thoracoscapular model's bones landed: by the meshes it shares with this skeleton's (tools/from-opensim.py)
  for (const [seg, how] of Object.entries(TSM_REGISTRATION)) note(`tsm ${seg}: ${how}`);
  // and its own landmarks against this skeleton's, for information: different sources, so no pass/fail
  const mid = (a, b) => a.map((v, i) => (i ? (v + b[i]) / 2 : v));
  const OURS = { c7: [SPINOUS.C7, "C7's spinous tip"], t8: [SPINOUS.T8, "T8's spinous tip"], ij: [LANDMARK.suprasternale, "suprasternale"], px: [LANDMARK.xiphion, "xiphion"],
    ac: [LANDMARK.acromion, "the acromion [dL]"], ts: [["scapula", -9.85, 53.88, 6.54], "the root of the spine, as placed before"], ai: [["scapula", -11.97, 43.09, 8.84], "the inferior angle (the mesh's lowest point)"] };
  const d3 = (p, q) => len(sub(p.slice(1, 4), q.slice(1, 4)));
  for (const [k, p] of Object.entries(TSM_LANDMARKS)) {
    const r = nearestBone(p[0], p.slice(1)), o = OURS[k];
    note(`  tsm ${k.padEnd(3)} ${r.d.toFixed(2)} cm off the ${r.part}${o ? `; ${d3(p, o[0]).toFixed(2)} cm from ${o[1]}` : ""}`);
  }
  note(`  tsm epicondyles' midpoint ${d3(mid(TSM_LANDMARKS.EpL, TSM_LANDMARKS.EpM), ["humerus", ...ELBOW]).toFixed(2)} cm from the elbow centre (Arm26); glenohumeral centre ${d3(TSM_GH, ["scapula", ...SHOULDER]).toFixed(2)} cm from Arm26's`);
  note(`bones: ${BONES3D.length} pieces, ${BONES3D.reduce((t, b) => t + b.idx.length / 3, 0)} triangles, from Gait 2392 and Arm26 (bones.mjs)`);
}

{
  // The close-up's framing (gl.mjs closeupScenes): what each panel frames stays inside it, clear of the caption strip,
  // at every moment of the rep; the camera never moves; the pair holds the bone the muscle starts on in one place
  console.log("\nThe close-up's framing");
  const PANELS = { landscape: [450, 280], portrait: [402, 226] };       // index.html's SIZES[...].panel
  for (const ex of EXERCISES) for (const [size, [W, H]] of Object.entries(PANELS)) {
    const S = closeupScenes(ex, W, H, 1);
    for (const [name, sc, at] of [["A", S.A, null], ["B", S.B, null], ["the pair", S.pair, [0, 1]]]) {
      let worst = 0; const [x0, y0, x1, y1] = sc.fit.room;
      for (const u of at || Array.from({ length: STEPS + 1 }, (_, i) => i / STEPS)) {
        const b = regionBox(sc, u); worst = Math.max(worst, x0 - b[0], y0 - b[1], b[2] - x1, b[3] - y1);
      }
      ok(worst <= 2, `${ex.name}, ${size}, ${name}: the framed region stays inside the panel and clear of the caption`, worst > 0 ? `at most ${worst.toFixed(1)} px into the margin` : "");
    }
    const bone = (u) => { const M = S.pair.frame(u).model(S.originSeg, "R"); return S.pair.C.to([M[12], M[13], M[14]]); }, a = bone(0), b = bone(1);
    ok(Math.hypot(a[0] - b[0], a[1] - b[1]) < 0.5, `${ex.name}, ${size}: the pair holds the ${S.originSeg} in one place`, `moves ${Math.hypot(a[0] - b[0], a[1] - b[1]).toFixed(2)} px`);
  }
}
{
  // Stage 3, the whole person (figure.mjs): head to feet, the equipment and the dumbbell's path stay inside the panel
  // at every moment of the rep, with one camera, in every look; every muscle has a volume; every frame's numbers are real
  console.log("\nThe whole person (stage 3)");
  const bad = FIGURE_MUSCLES.filter((m) => !(m.volume > 0) || m.pts.length < 2);
  ok(!bad.length, `all ${FIGURE_MUSCLES.length} model muscles have a path and a volume`, bad.map((m) => m.name).join(", "));
  const PANELS = { landscape: [450, 280], portrait: [402, 226] };
  for (const ex of EXERCISES) for (const [size, [W, H]] of Object.entries(PANELS)) for (const look of Object.keys(FIGURE_LOOKS)) {
    const sc = prepareFigure(ex, { W, H, look, k: 1 }); let worst = -1e9, nan = 0;
    for (let i = 0; i <= STEPS; i++) {
      const u = i / STEPS, b = figureBox(sc, u);
      for (const p of sc.path) { const q = sc.C.to(p); b[0] = Math.min(b[0], q[0]); b[1] = Math.min(b[1], q[1]); b[2] = Math.max(b[2], q[0]); b[3] = Math.max(b[3], q[1]); }
      worst = Math.max(worst, -b[0], -b[1], b[2] - W, b[3] - H);
      const fr = sc.frame(u);
      if (fr.muscles.vb.some((v) => !Number.isFinite(v)) || (fr.body && fr.body.vb.some((v) => !Number.isFinite(v)))) nan++;
    }
    ok(worst <= 0 && !nan, `${ex.name}, ${size}, ${look}: head to feet, the equipment and the path stay in the panel; every frame's numbers are real`, `${worst <= 0 ? (-worst).toFixed(1) + " px to spare" : worst.toFixed(1) + " px out"}${nan ? `, ${nan} frames with broken numbers` : ""}`);
  }
}

{
  // Stage 4, real muscle surfaces (surface.mjs, real.mjs): BodyParts3D's measured surfaces, fitted onto this skeleton and
  // moved by each muscle's model path. Bounds are set from what the trial measured (design/muscle-visuals.md, stage 4),
  // each with its reason; they catch a fit or a pose that breaks a muscle, not a perfect one.
  console.log("\nReal muscle surfaces (stage 4)");
  // the bones' fits: BodyParts3D's bones onto this skeleton's (scaled along the long bones only), measured 0.32-0.93 cm
  for (const [g, f] of Object.entries(FITS)) ok(f.rms <= 1.0, `BodyParts3D's ${g} fits this skeleton's`, `rms ${f.rms.toFixed(2)} cm, scale ${f.scale.toFixed(3)} along, ${(f.girth ?? f.scale).toFixed(3)} across (limit 1.0 cm)`);
  // a thin strip that is known to lose volume (it folds as the shoulder blade comes in; the volume factor is capped)
  const VOLUME_KEPT = { "right rhomboid minor": [0.75, "a 3 mm strip, 2.6 cm3: it folds as the shoulder blade draws in, and the volume factor is capped at 1.6"],
    // batch 1: the Romanian deadlift's bottom, the grips at mid-shin, flexes the hip 126 degrees, the deepest of the week
    // with the knee nearly straight: there the adductor magnus is stretched 30% past standing and its surface thins more
    // than it lengthens (7.4% at the bottom; 0.5% when the bottom was at hip 87)
    ...Object.fromEntries(["right", "left"].map((s) => [`Romanian Deadlift, ${s} adductor magnus`, [0.08, "the deadlift's bottom: the hip flexed 126 degrees with the knee nearly straight, the adductor magnus 30% past standing"]])) };
  // round 11 (2026-12-02): the squat's bottom at option 2 (the knee 131 degrees, thighs just past level), by the owner's
  // rule; near the bottom the hamstring's surface shortens ahead of its path, the skin model's known fault at a deep knee
  const GAP_KEPT = Object.fromEntries(["right", "left"].map((s) => [`Goblet Squat, ${s} semitendinosus`, [0.055, "option 2's deeper bottom: near it the surface shortens ahead of its path, the knee's known fault"]]));
  const RATIO_KEPT = { "right rhomboid minor": [1.8, "the same fold: it shortens ahead of its path early in the pull, then ends 3 points short of it"] };
  // batch 1, the floor press: the middle deltoid's surface is a shell outside its path, round the humeral head; as the
  // arm rises forward the path bends further round the head, and the shell outside the bend lengthens while the path
  // (on the bone) shortens 6%. The largest gap between their changes, in points, kept, not tuned
  const BEND_KEPT = { "acromial part of right deltoid": [8.5, "a shell outside its path's bend round the humeral head: the bend deepens as the arm rises forward, the shell lengthening 2% while the path shortens 6%"] };
  // (batch 1: the couch stretch's back knee is bent 118 degrees, the deepest of the week, near the end of Delp's kneecap
  // table (120): the vastus medialis's kneecap end glides furthest there)
  const DRIFT_KEPT = { "Couch Stretch, right vastus medialis": [2.7, 4, "the back knee bent 118 degrees, the deepest of the week, near the end of Delp's kneecap table: its kneecap end glides furthest"] };
  for (const ex of EXERCISES) {
    const work = workingOf(ex), frames = [];
    for (let i = 0; i <= STEPS; i++) frames.push(solve(ex.pose(i / STEPS)));
    for (const m of work) for (const surf of m.surfaces) {
      const what = `${ex.name}, ${m.side === "L" ? "left" : "right"} ${surf.name.replace(/\bright /g, "")}`, b = binding(surf);
      const ends = new Set(b.ends.flat()), V0 = volumeOf(surf.pos, surf.idx);
      let nan = 0, vol = 0, drift = [], glide = [], L = [], M = [];
      for (const F of frames) {
        const P = poseSurface(F, surf, m.side);
        if (P.some((x) => !Number.isFinite(x))) nan++;
        vol = Math.max(vol, Math.abs(volumeOf(P, surf.idx) / V0 - 1));
        L.push(surfaceLength(P, surf)); M.push(pathLength(F, surf, m.side));
        // the attachments: where it lies on the bones its path ends on, against riding that bone rigidly
        for (const [seg, idx] of Object.entries(surf.foot)) {
          if (!ends.has(seg)) continue;
          const c = carrier(F, seg, m.side);
          for (const v of idx) {
            const x = [surf.pos[3 * v], surf.pos[3 * v + 1], surf.pos[3 * v + 2]], q = [0, 1, 2].map((r) => c.L[0][r] * x[0] + c.L[1][r] * x[1] + c.L[2][r] * x[2] + c.t[r]);
            // a stretch declared gliding over the bone (muscles.mjs glides: a bursa, or a head that arises higher up) is
            // not an attachment: it slides, and its drift is reported apart
            (glides(MUSCLES[surf.key], seg, b.s[v]) > 0.5 ? glide : drift).push(Math.hypot(P[3 * v] - q[0], P[3 * v + 1] - q[1], P[3 * v + 2] - q[2]));
          }
        }
      }
      ok(!nan, `${what}: every frame's numbers are real`, nan ? `${nan} frames broken` : "");
      const kept = VOLUME_KEPT[what] || VOLUME_KEPT[surf.name];
      if (kept) { console.log(`  kept  ${what}: volume within ${(vol * 100).toFixed(0)}% (${kept[1]})`); ok(vol <= kept[0], "  ...and it has not got worse", `limit ${kept[0] * 100}%`); }
      else ok(vol <= 0.05, `${what}: keeps its volume`, `within ${(vol * 100).toFixed(1)}% of ${V0.toFixed(0)} cm3 (limit 5%)`);
      // the surface's length follows its path's: an attachment along a bone rides the bone and doesn't shorten, so a
      // muscle attached along much of its length (vastus intermedius on the femur, rhomboid major on the shoulder
      // blade's border) shortens less than its path; it must stay within 4 points of the path's change, or move the
      // same way by 40-160% of it
      const ls = L.map((x) => x / L[0] - 1), ms = M.map((x) => x / M[0] - 1);
      let worst = 0, ratio = 1;
      for (let i = 0; i <= STEPS; i++) {
        // within 4 points of the path always passes (a ratio of two small changes says little); beyond, the ratio counts
        const gap = Math.abs(ls[i] - ms[i]);
        if (gap <= 0.04) continue;
        if (Math.abs(ms[i]) > 0.05) { const r = ls[i] / ms[i]; if (Math.abs(r - 1) > Math.abs(ratio - 1)) ratio = r; }
        else worst = Math.max(worst, gap);
      }
      const rk = RATIO_KEPT[surf.name], gk = GAP_KEPT[what], bk = BEND_KEPT[surf.name];
      if (bk) { const gapMax = Math.max(...ls.map((x, i) => Math.abs(x - ms[i]))); console.log(`  kept  ${what}: up to ${(gapMax * 100).toFixed(1)} points from its path (${bk[1]})`); ok(gapMax <= bk[0] / 100 + 0.01, "  ...and it has not got worse", `limit ${bk[0] + 1} points`); }
      else if (gk && ratio >= 0.4 && ratio <= 1.6) { console.log(`  kept  ${what}: ${(worst * 100).toFixed(1)} points from its path where the path barely moves (${gk[1]})`); ok(worst <= gk[0], "  ...and it has not got worse", `limit ${gk[0] * 100} points`); }
      else
      if (rk) { console.log(`  kept  ${what}: length ratio ${ratio.toFixed(2)} to its path's (${rk[1]})`); ok(ratio >= 0.4 && ratio <= rk[0], "  ...and it has not got worse", `limit 0.4-${rk[0]}`); }
      else ok(ratio >= 0.4 && ratio <= 1.6 && worst <= 0.04, `${what}: its length follows its path's`, `surface ${(ls[STEPS] * 100).toFixed(1)}%, path ${(ms[STEPS] * 100).toFixed(1)}% start to end; ${ratio !== 1 ? `worst ratio ${ratio.toFixed(2)} (limit 0.4-1.6)` : "within 4 points throughout"}${worst ? `, ${(worst * 100).toFixed(1)} points apart where the path barely moves (limit 4)` : ""}`);
      if (drift.length) {
        drift.sort((a, b) => a - b);
        const p95 = drift[Math.floor(drift.length * 0.95)], max = drift[drift.length - 1];
        const dk = DRIFT_KEPT[what];
        if (dk && p95 > 2.5) { console.log(`  kept  ${what}: attachments drift p95 ${p95.toFixed(2)} cm (${dk[2]})`); ok(p95 <= dk[0] && max <= dk[1], "  ...and it has not got worse", `p95 limit ${dk[0]}, max ${dk[1]}`); }
        else ok(p95 <= 2.5 && max <= 4, `${what}: its attachments stay on their bones`, `drift p95 ${p95.toFixed(2)} cm, max ${max.toFixed(2)} cm (limits 2.5 and 4; the vasti glide most, near the knee)${glide.length ? `; its gliding stretch (${glide.length / frames.length} vertices) slides up to ${Math.max(...glide).toFixed(2)} cm over the bone` : ""}`);
      }
    }
  }
  // the pictures stay inside their panels: A and B (the whole person, stage 3's camera, which its own check covers, plus
  // the real surfaces), C's close-up (the working muscles) and C's small figure
  const PANELS = { landscape: [450, 280], portrait: [402, 226] };
  const out = (C, pts, W, H, b = [1e9, 1e9, -1e9, -1e9]) => { for (let v = 0; v < pts.length; v += 3) { const q = C.to([pts[v], pts[v + 1], pts[v + 2]]); b[0] = Math.min(b[0], q[0]); b[1] = Math.min(b[1], q[1]); b[2] = Math.max(b[2], q[0]); b[3] = Math.max(b[3], q[1]); } return Math.max(-b[0], -b[1], b[2] - W, b[3] - H); };
  for (const ex of EXERCISES) for (const [size, [W, H]] of Object.entries(PANELS)) {
    const [a, w2] = closeSplit(W);
    const scenes = [...Object.keys(COMPOSITIONS).filter((c) => c !== "close").map((c) => [COMPOSITIONS[c].label, prepareReal(ex, { W, H, k: 1, comp: c }), W, false]),
      ["C · the close-up", prepareClose(ex, { W: a, H, k: 1 }), a, true], ["C · the small figure", prepareReal(ex, { W: w2, H, k: 1, comp: "bones" }), w2, false]];
    for (const [label, sc, w, musclesOnly] of scenes) {
      let worst = -1e9;
      for (let i = 0; i <= STEPS; i++) {
        const u = i / STEPS, fr = sc.frame(u);
        if (!musclesOnly) { const b = figureBox(sc, u); worst = Math.max(worst, -b[0], -b[1], b[2] - w, b[3] - H); }
        for (const p of fr.muscles.posed) if (!musclesOnly || p.entry.role !== "bone") worst = Math.max(worst, out(sc.C, p.P, w, H));
      }
      ok(worst <= 0, `${ex.name}, ${size}, ${label}: ${musclesOnly ? "the working muscles stay" : "the whole person, the equipment and the real surfaces stay"} in the panel through the rep`, worst <= 0 ? `${(-worst).toFixed(1)} px to spare` : `${worst.toFixed(1)} px out`);
    }
  }
  // the second round's moving camera, at both ends of the move: whole (w 0), the whole person, the equipment and the
  // surfaces in the panel; close (w 1), the working muscles and the weight in the hands in the panel and clear of the
  // caption strip (18 px); half-way, every number real. The camera at each end is exactly that framing's
  const CAPTION = 18;
  for (const ex of EXERCISES) for (const [size, [W, H]] of Object.entries(PANELS)) for (const ground of Object.keys(GROUNDS)) {
    const sc = prepareMove(ex, { W, H, k: 1, version: "glide", ground });
    const same = (a, b) => Math.abs(a.fit.scale - b.fit.scale) < 1e-6 * b.fit.scale && Math.abs(a.fit.ox - b.fit.ox) < 1e-6 && Math.abs(a.fit.oy - b.fit.oy) < 1e-6 && a.cam.yaw === b.cam.yaw && (a.cam.pitch || 0) === (b.cam.pitch || 0);
    const at0 = moveAt(sc, 0), at1 = moveAt(sc, 1), half = moveAt(sc, 0.5);
    ok(same(at0, sc.whole) && same(at1, sc.close), `${ex.name}, ${size}, ${ground} ground, the moving camera: at each end it is exactly that framing`);
    let whole = -1e9, close = -1e9, nan = 0;
    for (let i = 0; i <= STEPS; i++) {
      const u = i / STEPS, fr = sc.frame(u), b = figureBox(at0, u);
      whole = Math.max(whole, -b[0], -b[1], b[2] - W, b[3] - H);
      for (const p of fr.muscles.posed) { whole = Math.max(whole, out(at0.C, p.P, W, H)); if (p.entry.role !== "bone") close = Math.max(close, out(at1.C, p.P, W, H - CAPTION)); }
      for (const m of fr.muscles.list) if (m.role === "prop" && !m.backdrop) close = Math.max(close, out(at1.C, fr.muscles.vb.filter((_, j) => j >= 10 * m.v0 && j < 10 * (m.v0 + m.nv) && j % 10 < 3), W, H - CAPTION));
      for (const p of fr.muscles.posed) for (let v = 0; v < p.P.length; v += 30) if (!half.C.to([p.P[v], p.P[v + 1], p.P[v + 2]]).every(Number.isFinite)) nan++;
    }
    ok(whole <= 0, `${ex.name}, ${size}, ${ground} ground, camera out: the whole person, the equipment and the surfaces stay in the panel`, whole <= 0 ? `${(-whole).toFixed(1)} px to spare` : `${whole.toFixed(1)} px out`);
    ok(close <= 0, `${ex.name}, ${size}, ${ground} ground, camera in: the working muscles and the weight stay in the panel, clear of the caption`, close <= 0 ? `${(-close).toFixed(1)} px to spare` : `${close.toFixed(1)} px out`);
    ok(nan === 0, `${ex.name}, ${size}, ${ground} ground, half-way through the move: every number is real`);
  }
  // the third round's close rep, framed on the main muscles: with the camera in, the main muscles (near side) take most of
  // the panel above the caption strip through the whole rep, at both sizes; the still framing may let them leave the
  // panel at the ends of the rep, the following one keeps them all in. The labels: the muscle map's own names (MUSCLES in
  // library.js), main muscles only, two at most, inside the panel and clear of the caption, never overlapping, and shown
  // only with the camera in
  const MAP = (() => { const box = {}; runInNewContext(readFileSync(new URL("../../library.js", import.meta.url), "utf8") + "\n;this.MUSCLES = MUSCLES;", box); return box.MUSCLES; })();
  // how much of the panel the main muscles take: their box (both sides), clipped to the panel above the caption, as its
  // reach (the larger of its width and height shares) and its area share
  const SPAN = 0.7, AREA = 0.3;
  // round 11: option 2's bottom (thighs just past level) gathers the squat's main muscles into less of the portrait panel's width there
  // these framings are the design page's round two, drawn only for the exercises it offers (index.html EX_KEYS: the row
  // and the squat); the exercises after them are drawn only in the player's still loop, whose labels have their own
  // check (batch 1: each dot on solid green, the arms counted as cover)
  const ROUND_TWO = new Set(["sarow", "gobletsquat"]), DOT_KEPT = {}, LEADER_KEPT = {};
  const SPAN_KEPT = { "Goblet Squat, portrait, Tight, still": [0.65, "option 2's deeper bottom: thighs level, the main muscles gathered at the bottom"] };
  const reach = (b, W, AH) => { const w = Math.max(0, Math.min(b[2], W) - Math.max(b[0], 0)) / W, h = Math.max(0, Math.min(b[3], AH) - Math.max(b[1], 0)) / AH; return { span: Math.max(w, h), area: w * h }; };
  for (const ex of EXERCISES.filter((e) => ROUND_TWO.has(e.id))) for (const [size, [W, H]] of Object.entries(PANELS)) {
    const AH = H - CAPTION, old = prepareMove(ex, { W, H, k: 1, version: "glide" });
    let was = 0; for (let i = 0; i <= STEPS; i++) { const u = i / STEPS; was += reach(mainBox(old, u, moveAt(old, 1, u).C), W, AH).area / (STEPS + 1); }
    for (const framing of Object.keys(FRAMINGS)) {
      const sc = prepareMove(ex, { W, H, k: 1, version: "glide", framing, names: MAP });
      let span = 1, area = 0, outside = -1e9, badBox = 0, overlap = 0, shown = 0, early = 0;
      for (let i = 0; i <= STEPS; i++) {
        const u = i / STEPS, at = moveAt(sc, 1, u), b = mainBox(sc, u, at.C), r = reach(b, W, AH);
        span = Math.min(span, r.span); area += r.area / (STEPS + 1);
        outside = Math.max(outside, -b[0], -b[1], b[2] - W, b[3] - AH);
        const L = labelsAt(at, u); shown = Math.max(shown, L.length);
        for (const l of L) if (l.box[0] < 0 || l.box[1] < 0 || l.box[2] > W || l.box[3] > AH || l.to[0] < 0 || l.to[0] > W || l.to[1] < 0 || l.to[1] > AH) badBox++;
        for (let a = 0; a < L.length; a++) for (let c = a + 1; c < L.length; c++) { const p = L[a].box, q = L[c].box; if (p[0] < q[2] && q[0] < p[2] && p[1] < q[3] && q[1] < p[3]) overlap++; }
        for (const w of [0, 0.5, 0.8]) early += labelsAt(moveAt(sc, w, u), u).length;
      }
      const sk = SPAN_KEPT[`${ex.name}, ${size}, ${FRAMINGS[framing].label}`];
      if (sk && span < SPAN) { console.log(`  kept  ${ex.name}, ${size}, ${FRAMINGS[framing].label}, camera in: the main muscles reach across ${(100 * span).toFixed(0)}% of the panel at the least (${sk[1]})`); ok(span >= sk[0] && area >= AREA, "  ...and it has not got worse", `limit ${sk[0] * 100}%`); }
      else ok(span >= SPAN && area >= AREA, `${ex.name}, ${size}, ${FRAMINGS[framing].label}, camera in: the main muscles take most of the panel through the rep`, `they reach across at least ${(100 * span).toFixed(0)}% of it at every moment and cover ${(100 * area).toFixed(0)}% of it on average (round two's close rep: ${(100 * was).toFixed(0)}%)`);
      if (framing === "follow") ok(outside <= 1, `${ex.name}, ${size}, ${FRAMINGS[framing].label}: the main muscles stay in the panel, clear of the caption`, outside <= 1 ? `${(-outside).toFixed(1)} px to spare` : `${outside.toFixed(1)} px out`);
      const names = sc.labels.map((l) => l.text), right = sc.labels.every((l) => ex.muscles.main.includes(l.group) && l.text === MAP[l.group]);
      ok(right && sc.labels.length >= 1 && sc.labels.length <= 2 && shown >= 1, `${ex.name}, ${size}, ${FRAMINGS[framing].label}: the labels name main muscles only, with the muscle map's names`, names.join(", ") + (sc.dropped.length ? `; no patch big enough to read for ${sc.dropped.join(", ")}` : ""));
      // each dot on its muscle's solid green, not its pale tendon, a bone or anything nearer: at every moment its label
      // shows in full, at least LABEL_FILL of a disc of LABEL_R px round the dot is that group's solid green
      let thin = 1, where = "";
      for (const l of sc.labels) {
        const own = new Set(sc.frame(0.5).muscles.posed.map((p, i) => (p.entry.group === l.group && p.entry.role === "active" ? i : -1)).filter((i) => i >= 0));
        for (let i = 0; i <= STEPS; i++) {
          const u = i / STEPS, at = moveAt(sc, 1, u), L = labelsAt(at, u).find((x) => x.text === l.text);
          if (!L || L.alpha < 0.999) continue;
          const f = greenAround(coverMap(sc, at.C, u, W, H), own, L.to, LABEL_R);
          if (f < thin || !where) { thin = Math.min(thin, f); where = `${l.text} at ${Math.round(100 * u)}% of the rep`; }
        }
      }
const dk = DOT_KEPT[`${ex.name}, ${size}, ${FRAMINGS[framing].label}`];
      if (dk && thin < LABEL_FILL) { console.log(`  kept  ${ex.name}, ${size}, ${FRAMINGS[framing].label}: a dot's disc is ${(100 * thin).toFixed(0)}% its muscle's green at the least (${dk[1]})`); ok(thin >= dk[0], "  ...and it has not got worse", `limit ${dk[0] * 100}%`); }
      else ok(thin >= LABEL_FILL, `${ex.name}, ${size}, ${FRAMINGS[framing].label}: each dot sits in its muscle's solid green whenever its label shows`, `at least ${(100 * thin).toFixed(0)}% of a ${LABEL_R} px disc round the dot (limit ${100 * LABEL_FILL}%; least at ${where})`);
      ok(!badBox && !overlap && !early, `${ex.name}, ${size}, ${FRAMINGS[framing].label}: the labels and what they point at stay in the panel, clear of the caption, apart, and only with the camera in`, `${badBox} out, ${overlap} overlapping, ${early} shown early`);
      // a leader runs to its dot without crossing anything else drawn (another muscle, a bone, the other limb) at mid-rep
      const atM = moveAt(sc, 1, 0.5), mM = coverMap(sc, atM.C, 0.5, W, H), cross = labelsAt(atM, 0.5).map((L) => {
        const l = sc.labels.find((x) => x.text === L.text), from = L.to[0] < L.box[0] ? [L.box[0], (L.box[1] + L.box[3]) / 2] : [L.box[2], (L.box[1] + L.box[3]) / 2];
        return [L.text, leaderCrossing(mM, new Set([l.pi]), from, L.to) * mM.CELL]; });
const lk = LEADER_KEPT[`${ex.name}, ${size}, ${FRAMINGS[framing].label}`];
      if (lk && !cross.every(([, c]) => c <= 24)) { console.log(`  kept  ${ex.name}, ${size}, ${FRAMINGS[framing].label}: a leader crosses ${cross.map(([t, c]) => `${t} ${c} px`).join(", ")} at mid-rep (${lk[1]})`); ok(cross.every(([, c]) => c <= lk[0]), "  ...and it has not got worse", `limit ${lk[0]} px`); }
      else ok(cross.every(([, c]) => c <= 24), `${ex.name}, ${size}, ${FRAMINGS[framing].label}: each label's leader crosses at most 24 px of anything else at mid-rep`, cross.map(([t, c]) => `${t} ${c} px`).join(", "));
    }
  }
  // when the camera moves: only over the pause at the bottom (each move centred on it; the cut inside it, where nothing
  // moves), in and back once a loop, and the loop joins up
  // (batch 1: a stretch has no rep and no pause at the bottom: its hold loop, teach.mjs holdAt, is checked in its own block)
  for (const ex of EXERCISES.filter((e) => !(e.view && e.view.loop === "hold"))) for (const [version, V] of Object.entries(VERSIONS)) {
    const T = ex.tempo, rep = T.lower + T.bottom + T.lift + T.top, L = loopLength(ex, version), i = V.reps.indexOf("close");
    const ws = []; for (let t = 0; t < L; t += 0.01) ws.push(closeness(ex, version, t));
    const inRange = ws.every((w) => w >= 0 && w <= 1), mid = closeness(ex, version, i * rep + rep / 2), wholeMid = closeness(ex, version, ((i + 1) % V.reps.length) * rep + rep / 2);
    const moving = []; for (let t = 0; t < L; t += 0.01) { const a = closeness(ex, version, t), b = closeness(ex, version, t + 0.01); if (a !== b) moving.push(t + 0.005); }
    // distance (s) from each moving instant to the middle of the nearest bottom pause
    const fromPause = moving.map((t) => { const x = ((t % rep) + rep) % rep, c = rep - T.bottom / 2; return Math.min(Math.abs(x - c), Math.abs(x + rep - c)); });
    const far = Math.max(0, ...fromPause), limit = V.glide ? V.glide / 2 + 0.01 : 0.02;
    let turns = 0; for (let k = 1; k < ws.length; k++) if ((ws[k] > 0.5) !== (ws[k - 1] > 0.5)) turns++;
    ok(inRange && mid === 1 && wholeMid === 0 && far <= limit && turns === 2 && Math.abs(closeness(ex, version, 0) - closeness(ex, version, L)) < 1e-9,
      `${ex.name}, ${V.label}: the camera moves in and back once a loop, only around the pause at the bottom`, `furthest from the pause's middle ${far.toFixed(2)} s (limit ${limit.toFixed(2)})${V.glide ? "" : `; the pause is ${T.bottom} s`}`);
  }
}

{
  // Stage 5: the row taught in three shots (teach.mjs). First the facts the row's own text states (library.js: its kit
  // note, set-up, move, rep, why, watch, key and feel lines), each read from the pose, not from the constants that built it;
  // then the loop that shows them.
  console.log("\nStage 5: the row's text, read from its pose");
  const ex = EXERCISES.find((e) => e.id === "sarow"), LIB = (() => { const box = {}; runInNewContext(readFileSync(new URL("../../library.js", import.meta.url), "utf8") + "\n;this.EX = EX;", box); return box.EX; })().sarow;
  const line = (x) => (Array.isArray(x) ? x[0] : x), says = (x) => `"${line(x)}"`;
  note(`library.js: kit ${LIB.kit.join(", ")} (${LIB.kitNote}); set-up ${LIB.setup.map(says).join("; ")}; move ${LIB.move.map(says).join("; ")}; rep "${LIB.rep}"; watch ${LIB.watch.map(says).join("; ")}; key "${LIB.key}"; feel ${LIB.feel.map(says).join("; ")}`);
  const work = ex.figure.sides[0], other = work === "R" ? "L" : "R", Fs = []; for (let i = 0; i <= STEPS; i++) Fs.push(solve(ex.pose(i / STEPS)));
  const L = (F, n, s) => at(F, LANDMARK[n], s), axis = (F, seg, side, v) => { const o = at(F, [seg, 0, 0, 0], side), q = at(F, [seg, ...v], side); return [0, 1, 2].map((i) => q[i] - o[i]); };
  const deg = (a, b) => (Math.acos(Math.max(-1, Math.min(1, (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / (Math.hypot(...a) * Math.hypot(...b))))) * 180) / Math.PI;
  const turn = (A, B) => { let tr = 0; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) tr += A[i][j] * B[i][j]; return (Math.acos(Math.max(-1, Math.min(1, (tr - 1) / 2))) * 180) / Math.PI; };
  const arm = (s) => (s === "R" ? "right" : "left");
  // the bench: its top as drawn (the backdrop prop's points), and its top face level
  const top = ex.props.filter((p) => p.backdrop).sort((a, b) => b.pts.length - a.pts.length)[0], ys = top.pts.map((q) => q[1]), yTop = Math.max(...ys) + top.pts[0][3];
  const xs = top.pts.map((q) => q[0]), zs = top.pts.map((q) => q[2]), onTop = (p) => p[0] >= Math.min(...xs) && p[0] <= Math.max(...xs) && p[2] >= Math.min(...zs) && p[2] <= Math.max(...zs) && Math.abs(p[1] - yTop) <= 1.5;
  const topYs = top.pts.filter((q) => q[1] === Math.max(...ys)).map((q) => q[1]);
  ok(LIB.kit.includes("bench") && /flat/.test(LIB.kitNote) && topYs.length >= 4 && Math.max(...topYs) - Math.min(...topYs) < 0.01, `kit: bench, "${LIB.kitNote}": the bench's top is level`, `${topYs.length} corners at ${yTop.toFixed(1)} cm`);
  // set-up 1: "Hand and knee of one side on the bench, the hand under your shoulder, the knee under your hip"
  const handOn = Fs.every((F) => onTop(L(F, "palm", other))), kneeOn = Fs.every((F) => onTop(L(F, "kneeFront", other)));
  ok(handOn && kneeOn, `${says(LIB.setup[0])}: the ${arm(other)} palm and the ${arm(other)} knee, one side, rest on the bench's top, inside its edges, through the rep`);
  const flat = (p) => [p[0], p[2]], segDist = (p, a, b) => { const d = [b[0] - a[0], b[1] - a[1]], t = Math.max(0, Math.min(1, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / (d[0] ** 2 + d[1] ** 2))); return Math.hypot(p[0] - a[0] - t * d[0], p[1] - a[1] - t * d[1]); };
  const under = Math.max(...Fs.map((F) => segDist(flat(F.P["humerus" + other]), flat(F.P["hand" + other]), flat(L(F, "knuckle", other)))));
  const kneeHip = Math.max(...Fs.map((F) => Math.hypot(...[0, 2].map((i) => F.P["tibia" + other][i] - F.P["femur" + other][i]))));
  ok(under <= 3 && kneeHip <= 4, `"the hand under your shoulder, the knee under your hip": the point under the shoulder joint lies on the hand (wrist to knuckles), the knee joint under the hip joint`, `hand within ${under.toFixed(1)} cm (limit 3), knee within ${kneeHip.toFixed(1)} cm across the floor (limit 4)`);
  const shin = Math.max(...Fs.map((F) => L(F, "shinFront", other)[1] - yTop));
  note(`not stated: the shin lies along the bench, rising ${shin.toFixed(1)} cm off it toward the foot, which hangs past the bench's end`);
  // set-up 2: "Stand your other foot flat on the floor": the working side's heel, balls and toe on the floor
  const footY = Math.max(...Fs.flatMap((F) => ["heel", "ballIn", "ballOut", "toe"].map((n) => Math.abs(L(F, n, work)[1]))));
  ok(footY <= 1, `${says(LIB.setup[1])}: the ${arm(work)} heel, the balls of the foot and the toe are on the floor through the rep`, `${footY.toFixed(2)} cm off it at most (limit 1)`);
  note(`not shown: ${says(LIB.setup[2])} (nothing in the picture can show a brace)`);
  // set-up 4 and why: "Back flat, eyes on the floor a little ahead"; "Keep your back flat": the spine does not bend and the
  // trunk is close to level; the face points down and a little forward, so a line from the head along it meets the floor
  // ahead of the head
  const bend = Math.max(...Fs.map((F) => turn(F.R.pelvis, F.R.thorax))), level = Math.max(...Fs.map((F) => Math.abs(90 - deg(axis(F, "thorax", "R", [0, 1, 0]), [0, 1, 0]))));
  ok(bend <= 3 && level <= 15, `${says(LIB.setup[3])}: the spine stays straight and the trunk close to level through the rep`, `ribcage to pelvis ${bend.toFixed(1)} degrees (limit 3), trunk ${level.toFixed(1)} degrees from level (limit 15)`);
  const gaze = Fs.map((F) => { const f = axis(F, "head", "R", [1, 0, 0]), h = F.P.head; return f[1] < 0 ? h[0] + f[0] * (-h[1] / f[1]) - L(F, "vertex", "R")[0] : -Infinity; });
  ok(Math.min(...gaze) > 0 && Math.max(...gaze) <= 60, `"eyes on the floor a little ahead": the face points down at the floor a little ahead of the head`, `${Math.min(...gaze).toFixed(0)} to ${Math.max(...gaze).toFixed(0)} cm past the top of the head (limit 60)`);
  // move 1: "Start with the dumbbell hanging below your shoulder, arm long"
  const F0 = Fs[0], F1 = Fs[STEPS], fore0 = sub(F0.P["hand" + work], F0.P["forearm" + work]), g0 = L(F0, "grip", work), sh0 = F0.P["humerus" + work], below = Math.hypot(g0[0] - sh0[0], g0[2] - sh0[2]);
  ok(angles(F0, work).elbow <= 15 && deg(fore0, [0, -1, 0]) <= 10 && below <= 8, `${says(LIB.move[0])}: at the start the ${arm(work)} arm hangs nearly straight and the weight is under the shoulder`, `elbow ${angles(F0, work).elbow.toFixed(0)} degrees bent, forearm ${deg(fore0, [0, -1, 0]).toFixed(0)} degrees from vertical, the grip ${below.toFixed(1)} cm from under the shoulder joint (limit 8)`);
  // move 2: "Breathe out and pull your elbow up, arm close to your side": the elbow rises, and the upper arm stays near the
  // side of the body (its angle out of the body's front-to-back plane)
  const e0 = F0.P["forearm" + work], e1 = F1.P["forearm" + work], de = sub(e1, e0);
  const out = Math.max(...Fs.map((F) => { const v = sub(F.P["forearm" + work], F.P["humerus" + work]); return (Math.asin(Math.abs(v[2]) / len(v)) * 180) / Math.PI; }));
  ok(de[1] > 20 && out <= 20, `${says(LIB.move[1])}: the elbow rises, the upper arm close to the side`, `the elbow rises ${de[1].toFixed(0)} cm (and goes ${(-de[0]).toFixed(0)} cm back); the upper arm at most ${out.toFixed(0)} degrees out from the body's side (limit 20)`);
  // key: "Pull toward your hip, not your chest": the weight's path points nearer the hip joint than the chest
  const g1 = L(F1, "grip", work), dir = sub(g1, g0), hip = F0.P["femur" + work], chest = [0, 1, 2].map((i) => (F0.P.humerusR[i] + F0.P.humerusL[i]) / 2);
  const toHip = deg(dir, sub(hip, g0)), toChest = deg(dir, sub(chest, g0));
  ok(toHip < toChest, `"${LIB.key}": the weight rises toward the hip, not the chest`, `its path points ${toHip.toFixed(0)} degrees off the hip and ${toChest.toFixed(0)} degrees off the chest`);
  // move 3 and watch 1: "Lift until going higher would twist your body"; "Twisting your chest open as you lift": the
  // ribcage neither turns nor rolls through the rep, so the shoulders stay square to the floor
  const twist = Math.max(...Fs.map((F) => turn(F0.R.thorax, F.R.thorax))), roll = Math.max(...Fs.map((F) => Math.abs(90 - deg(axis(F, "thorax", "R", [0, 0, 1]), [0, 1, 0]))));
  ok(twist <= 2 && roll <= 2, `${says(LIB.move[2])}, and ${says(LIB.watch[0])} ("${LIB.watch[0][1]}"): the ribcage keeps its place, square to the floor, to the top`, `turns ${twist.toFixed(1)} degrees, its side-to-side axis ${roll.toFixed(1)} degrees off level (limits 2)`);
  note(`not stated: the shoulder joints themselves are ${Math.abs(F1.P.humerusR[1] - F1.P.humerusL[1]).toFixed(1)} cm apart in height at the top (the working shoulder blade draws back and up), ${Math.abs(F0.P.humerusR[1] - F0.P.humerusL[1]).toFixed(1)} at the start`);
  // watch 2: "Swinging the weight up with your body": the trunk stays still
  const still = Math.max(...Fs.flatMap((F) => ["femurR", "femurL", "humerus" + other].map((n) => len(sub(F.P[n], F0.P[n])))));
  ok(still <= 0.5, `${says(LIB.watch[1])}: the body does not move with the weight (hips and the supporting shoulder stay put)`, `${still.toFixed(2)} cm at most (limit 0.5)`);
  // move 4: "Breathe in and lower it slowly, with control, until your arm hangs long again" (the slowness is the loop's: below)
  const back = Math.max(...[0, 1, 2].map((i) => Math.abs(solve(ex.pose(0)).P["hand" + work][i] - F0.P["hand" + work][i])));
  ok(back < 0.01, `${says(LIB.move[3])}: the lowering ends where the rep began, the arm hanging long`, `the hand within ${back.toFixed(3)} cm of its start`);
  // rep: "Do all your reps on one arm, then switch": only one arm moves, and the picture names it
  const moved = (s) => Math.abs(angles(F1, s).elbow - angles(F0, s).elbow), mover = moved("R") > moved("L") ? "R" : "L";
  ok(mover === work && moved(other) < 1 && /^Right arm/.test(workingText({ sideName: mover === "R" ? "Right" : "Left" })), `"${LIB.rep}": one arm works, and the picture says which`, `"${workingText({ sideName: mover === "R" ? "Right" : "Left" })}"; the ${arm(mover)} elbow bends ${moved(mover).toFixed(0)} degrees, the other ${moved(other).toFixed(1)}`);
  // feel: "Feel it across your upper back and down the side of your back": the close-up names both
  const MAPN = (() => { const box = {}; runInNewContext(readFileSync(new URL("../../library.js", import.meta.url), "utf8") + "\n;this.MUSCLES = MUSCLES;", box); return box.MUSCLES; })();
  const named = prepareTeach(ex, { W: 402, H: 226, k: 1, option: Object.keys(TEACH)[0], names: MAPN }).labels.map((l) => l.text);
  ok(["Upper back", "Lats"].every((g) => named.includes(g)), `${says(LIB.feel[0])}: the close-up names the upper back and the lats (the muscle map's names)`, named.join(", "));
  // what the picture needs and the text does not state: shown as the pose has it, not asserted
  const palm = axis(F0, "hand", work, [1, 0, 0]), handle = axis(F0, "hand", work, [0, 0, 1]);
  note(`not stated in the text, shown as the pose has it: the palm faces ${palm[2] < -0.7 ? "in, toward the bench" : palm[2] > 0.7 ? "out, away from the bench" : palm[1] < -0.7 ? "down" : "back or forward"} (its normal ${palm.map((v) => v.toFixed(2)).join(", ")}); the handle runs ${Math.abs(handle[0]) > 0.9 ? "front to back, along the bench" : "across the bench"}`);
  const heel = L(F0, "heel", work), toe = L(F0, "toe", work), knee = L(F0, "kneeFront", other);
  note(`not stated: the floor foot is ${(Math.min(heel[2], toe[2]) - Math.max(...zs)).toFixed(0)} cm out from the bench's edge, ${Math.abs(heel[2] - hip[2]).toFixed(0)} cm outside the hip, heel to toe ${heel[0].toFixed(0)} to ${toe[0].toFixed(0)} cm along the bench (the supporting knee is at ${knee[0].toFixed(0)}, the hip at ${hip[0].toFixed(0)})`);
  note(`not stated: at the top the elbow is ${(F1.P["forearm" + work][1] - F1.P["humerus" + work][1]).toFixed(0)} cm ${F1.P["forearm" + work][1] >= F1.P["humerus" + work][1] ? "above" : "below"} the shoulder joint`);

  // a still loop's move (teach.mjs STILL), from its set-up's framing to B's and back, measured on screen with Now's posed
  // skin (round 11b; used by every still-loop exercise)
  const stillMove = (label, sc, exS, W, H, w0, Pt, M, skinAt) => {
    const s1 = setupLength(exS), s2 = s1 + STILL.turn;
    // the move: one camera move from the set-up's framing to B's, the close view showing as it lands, and back at the end
    const mA = teachAt(sc, s1 - 0.01), mT = teachAt(sc, s1 + 0.9 * STILL.turn), mB = teachAt(sc, s2 + 0.01), mE = teachAt(sc, teachLength(exS) - 0.01), same = (a, b, near = false) => Math.abs(a.fit.scale - b.fit.scale) <= (near ? 1e-3 * b.fit.scale : 1e-9) && Math.abs(a.fit.ox - b.fit.ox) < (near ? 0.5 : 1e-6);
    const shots = new Set(); for (let t = 0; t < teachLength(exS); t += 0.05) shots.add(teachAt(sc, t).shot);
    // the close view's ground is opaque: it shows only once the whole man is inside his third, on the way in and out
    const edgeAt = (t) => { const Ct = teachAt(sc, t).at.C; let e = 0; for (let v = 0; v < M.N; v += 7) e = Math.max(e, Ct.to([Pt[3 * v], Pt[3 * v + 1], Pt[3 * v + 2]])[0]); return e; };
    let veiled = 0, inAt = null; for (const t0 of [s1, teachLength(exS) - STILL.out]) for (let t = t0; t <= t0 + STILL.turn + 1e-9; t += 0.02) { const m = teachAt(sc, t), e = edgeAt(t); if (m.reveal > 0 && e > w0 + 1) veiled++; if (t0 === s1 && inAt === null && e <= w0 + 1) inAt = (t - s1) / STILL.turn; }
    ok(veiled === 0, `${label}'s move, ${W}x${H}: the close view shows only once the whole man is inside his third (it would veil him)`, `he is inside from ${inAt === null ? "never" : (inAt * 100).toFixed(0) + "%"} of the move; the close view from ${(enterOf(exS) * 100).toFixed(0)}% of the camera's way; ${veiled} moments veiled`);
    let leftMost = 0; for (const u of [0, 0.5, 1]) { const Cu = teachAt(sc, s2 + 0.5).at.C, P = skinAt(Math.round(u * STEPS)); for (let v = 0; v < M.N; v += 7) leftMost = Math.max(leftMost, Cu.to([P[3 * v], P[3 * v + 1], P[3 * v + 2]])[0]); }
    ok(same(mA.at, sc.setupF) && same(mB.at, sc.repAt(1)) && mT.reveal > 0 && mT.reveal < 1 && mA.reveal === 0 && mB.reveal === 1 && same(mE.at, sc.setupF, true) && [...shots].join(" ") === "setup turn rep close out" && leftMost <= w0 + 1,
      `${label}'s loop, ${W}x${H}: the set-up's framing, then one move (${STILL.turn} s) to B's with the close view showing as it lands, the reps in B, and the same move back`, `${[...shots].join(" → ")}; in B the whole man within the left ${w0} px (his right edge at ${leftMost.toFixed(0)}); the close view ${mA.reveal}, ${mT.reveal.toFixed(2)}, ${mB.reveal} across the move; the set-up's framing ${same(mA.at, sc.setupF) ? "held" : "not held"}, B's ${same(mB.at, sc.repAt(1)) ? "reached" : "not reached"}, ${same(mE.at, sc.setupF, true) ? "back" : "not back"} at the end`);
  };

  // Round 11 (2026-12-02, the owner's rule: "if the text in the app already takes into account the best practices for an
  // exercise and ... my own health conditions, then ... make the video match the text"): the squat's text, line by line,
  // read from the pose as the row's is (the pose as the player draws it, with Now's frame; the dumbbell against the chest
  // read on Now's own skin, the person mesh). Limits marked [m] are mine: the text gives no number.
  {
    console.log("\nThe squat's text, read from its pose");
    const ex = EXERCISES.find((e) => e.id === "gobletsquat"), LIBQ = (() => { const box = {}; runInNewContext(readFileSync(new URL("../../library.js", import.meta.url), "utf8") + "\n;this.EX = EX; this.MUSCLES = MUSCLES;", box); return box; })(), T = LIBQ.EX.gobletsquat;
    const line = (x) => (Array.isArray(x) ? x[0] : x), says = (x) => `"${line(x)}"`;
    const fr = frameOf("fittedLean"), poseAt = (u) => ({ ...ex.pose(u), frame: fr }), Fs = []; for (let i = 0; i <= STEPS; i++) Fs.push(solve(poseAt(i / STEPS)));
    const bot = Fs[0], top = Fs[STEPS], L = (F, n, s) => at(F, LANDMARK[n], s);
    // the person mesh: Now's skin, posed
    const { unpackMesh } = await import("./person.mjs"), { BODY_MESH } = await import("./body.mjs"), { PERSON_BODY } = await import("./person-body-fittedLean.mjs");
    const M = unpackMesh(PERSON_BODY.body), inf = shapeInfluences("fittedLean"), segOf = (v) => BODY_MESH.influences[M.INF[4 * v]], skin = new Map();
    const skinAt = (i) => skin.get(i) || skin.set(i, poseBody(Fs[i], poseAt(i / STEPS), undefined, inf, { mesh: M })).get(i);
    const local = (F, w) => { const o = at(F, ["thorax", 0, 0, 0]), d = w.map((x, i) => x - o[i]); return [0, 1, 2].map((j) => d[0] * F.R.thorax[0][j] + d[1] * F.R.thorax[1][j] + d[2] * F.R.thorax[2][j]); };
    // set-up 1: "Feet a little wider than your hips, toes turned slightly out"
    const mid = (F, s) => { const h = L(F, "heel", s), t = L(F, "toe", s); return (h[2] + t[2]) / 2; }, across = Math.abs(mid(top, "R") - mid(top, "L")), wide = across / ANSUR_MEN.hip;
    const out = ["R", "L"].map((s) => { const d = sub(L(top, "toe", s), L(top, "heel", s)); return (Math.atan2(Math.abs(d[2]), d[0]) * 180) / Math.PI; });
    ok(wide >= 1.0 && wide <= 1.25 && Math.min(...out) >= 5 && Math.max(...out) <= 20, `${says(T.setup[0])}: the feet's centres are a little wider apart than the hips, each foot turned out a little (heel to second toe)`,
      `${across.toFixed(1)} cm against hips ${ANSUR_MEN.hip} across (ANSUR II's men; ${wide.toFixed(2)}x, limit 1.0-1.25 [m]); turned out ${out.map((v) => v.toFixed(0)).join(" and ")} degrees (limit 5-20 [m])`);
    // set-up 2: "Hold one dumbbell upright against your chest, just under your chin": the dumbbell's handle near vertical;
    // its lower head touching the chest's skin, not sunk in it; its top just under the chin (on the skin's midline)
    const B = ex.bell, R = DUMBBELL.across / 2, h = DUMBBELL.handle / 2, HEADL = 7.2, rows = [];
    for (const i of [0, STEPS / 4, STEPS / 2, (3 * STEPS) / 4, STEPS]) {
      const F = Fs[i], P = skinAt(i), A = B.axis, w = [0, 1, 2].map((k) => F.R.thorax[k][0] * A[0] + F.R.thorax[k][1] * A[1] + F.R.thorax[k][2] * A[2]);
      const tilt = (Math.atan2(Math.hypot(w[0], w[2]), w[1]) * 180) / Math.PI;
      let gap = Infinity, chin = Infinity;
      for (let v = 0; v < M.N; v++) {
        const sg = segOf(v).replace(/[LR]$/, ""), q = local(F, [P[3 * v], P[3 * v + 1], P[3 * v + 2]]);
        if (Math.abs(q[2]) > 1.5) continue;
        const d = [q[0] - B.c[0], q[1] - B.c[1]], s = d[0] * A[0] + d[1] * A[1];
        const behind = -(d[0] * A[1] - d[1] * A[0]);      // how far behind the handle's line, toward the chest (A turned a quarter forward is [A[1], -A[0]])
        if (["thorax", "lumbar", "neck"].includes(sg) && s < -h && s > -h - HEADL && behind > 0) gap = Math.min(gap, behind - R);
        if (sg === "head" && q[0] > B.c[0] - R - 4) chin = Math.min(chin, P[3 * v + 1]);
      }
      const topY = at(F, ["thorax", B.c[0] + A[0] * (h + HEADL), B.c[1] + A[1] * (h + HEADL), 0])[1];
      rows.push({ u: i / STEPS, tilt, gap, under: chin - topY });
    }
    const tilt = Math.max(...rows.map((r) => r.tilt)), gap = rows.map((r) => r.gap), under = rows.map((r) => r.under);
    ok(tilt <= 10 && Math.max(...gap) <= 1 && Math.min(...gap) >= -1 && Math.min(...under) >= 0 && Math.max(...under) <= 6, `${says(T.setup[1])}: the handle within 10 degrees of upright, the lower head on the chest's skin, its top just under the chin, through the rep`,
      `upright within ${tilt.toFixed(1)} degrees; the lower head ${gap.map((g) => g.toFixed(1)).join(", ")} cm off the skin (limit +-1 [m]); its top ${under.map((g) => g.toFixed(1)).join(", ")} cm under the chin (limit 0-6 [m]), at 0, 25, 50, 75 and 100% of the way up`);
    // set-up 3: "Tuck your elbows in and brace your core": the elbows point down, under the hands, in front of the trunk
    // and inside the shoulders
    const elb = Fs.map((F) => ["R", "L"].map((s) => ({ below: F.P["hand" + s][1] - F.P["forearm" + s][1], inside: Math.abs(F.P["humerus" + s][2]) - Math.abs(F.P["forearm" + s][2]) })));
    const below = Math.min(...elb.flat().map((e) => e.below)), inside = Math.min(...elb.flat().map((e) => e.inside));
    ok(below >= 15 && inside >= 2, `${says(T.setup[2])}: the elbows point down, well under the hands, and in from the shoulders`, `${below.toFixed(0)} cm under the wrists at least (limit 15 [m]), ${inside.toFixed(1)} cm inside the shoulder joints (limit 2 [m])`);
    note(`not shown: "brace your core" (nothing in the picture can show a brace); "breathe in" and "breathe out" (the move's lines)`);
    // set-up 2 and 3, the hold: "Hold one dumbbell upright against your chest" with the elbows tucked: each forearm in front
    // of the chest, never through it. Each forearm skin vertex's signed distance to the nearest trunk skin vertex, along
    // that vertex's normal (inside = below -0.5 cm, the skin's own unevenness), both arms, at 0, 50 and 100% of the rep
    {
      const nrm = (P) => { const N = new Float32Array(P.length), iv = M.iv; for (let i = 0; i < iv.length; i += 3) { const a = 3 * iv[i], b = 3 * iv[i + 1], c = 3 * iv[i + 2];
        const e1 = [P[b] - P[a], P[b + 1] - P[a + 1], P[b + 2] - P[a + 2]], e2 = [P[c] - P[a], P[c + 1] - P[a + 1], P[c + 2] - P[a + 2]], n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]];
        for (const k of [a, b, c]) for (let j = 0; j < 3; j++) N[k + j] += n[j]; } return N; };
      const trunk = [], fore = { R: [], L: [] }; for (let v = 0; v < M.N; v++) { const sg = segOf(v); if (/^(thorax|lumbar|pelvis)$/.test(sg)) trunk.push(v); else if (/^forearm[RL]$/.test(sg)) fore[sg.slice(-1)].push(v); }
      let n = 0, deep = Infinity, all = 0;
      for (const i of [0, STEPS / 2, STEPS]) { const P = skinAt(i), N = nrm(P);
        for (const v of [...fore.R, ...fore.L]) { let best = Infinity, bt = -1; all++;
          for (const t of trunk) { const d = (P[3 * v] - P[3 * t]) ** 2 + (P[3 * v + 1] - P[3 * t + 1]) ** 2 + (P[3 * v + 2] - P[3 * t + 2]) ** 2; if (d < best) { best = d; bt = t; } }
          const nn = Math.hypot(N[3 * bt], N[3 * bt + 1], N[3 * bt + 2]), sd = ((P[3 * v] - P[3 * bt]) * N[3 * bt] + (P[3 * v + 1] - P[3 * bt + 1]) * N[3 * bt + 1] + (P[3 * v + 2] - P[3 * bt + 2]) * N[3 * bt + 2]) / nn;
          if (sd < -0.5) n++; deep = Math.min(deep, sd); } }
      ok(n === 0, `${says(T.setup[1])} with ${says(T.setup[2])}: the forearms stay in front of the chest, never through its skin`, `${n} of ${all} forearm skin points more than 0.5 cm inside the trunk's skin (limit 0), the nearest ${deep.toFixed(2)} cm off it, both arms at 0, 50 and 100% of the rep`);
    }
    // set-up 2, the goblet hold (exercises.mjs HOLD): both palms cupped under the top head, the fingers wrapped round its
    // sides. At the top of the rep, each hand: every finger's nearest joint within 1.3 cm of the head after the wrap; the
    // palm's skin under the head's underside by 0 to 1.6 cm (the heel of the hand under the rim, not sunk into the head);
    // the hand's skin not inside the handle or the head
    {
      const F = Fs[STEPS], P = skinAt(STEPS), A = B.axis, HL = DUMBBELL.head;
      const heads = ex.props.filter((q) => q.pts.length === 12 && q.pts[0][0] !== "hand").map((q) => { const m = (k) => [1, 2, 3].map((j) => q.pts.slice(6 * k, 6 * k + 6).reduce((a, r) => a + r[j], 0) / 6), c0 = m(0), c1 = m(1), rr = q.pts[0][4];
        const ax = c1.map((x, i) => x - c0[i]), l = len(ax), u = ax.map((x) => x / l), corner = Math.hypot(q.pts[0][1] - c0[0], q.pts[0][2] - c0[1], q.pts[0][3] - c0[2]);
        return { seg: q.pts[0][0], base: c0.map((x, i) => x - u[i] * rr), axis: u, r: corner + rr, len: l + 2 * rr, y: c0[1] }; });
      const topHead = heads.sort((a, b) => b.y - a.y)[0], { influencesFor } = await import("./figure.mjs"), { heldCylinder, relaxedInfluences, HAND } = await import("./person.mjs");
      const fi = influencesFor(ex, "fittedLean"), wrap = { R: heldCylinder(F, at, "R", topHead), L: heldCylinder(F, at, "L", topHead) }, wrapped = relaxedInfluences(fi, [], { angles: HAND, wrap }), S = fi.shape;
      const ap = (X, q) => [0, 1, 2].map((r) => X.L[3 * r] * q[0] + X.L[3 * r + 1] * q[1] + X.L[3 * r + 2] * q[2] + X.t[r]);
      const cup = ["R", "L"].map((sd) => { let touch = 0; for (let f = 2; f <= 5; f++) { let m = Infinity; for (let k = 1; k <= 3; k++) { const I = wrapped.find((x) => x.name === `f${f}${k}${sd}`); m = Math.min(m, wrap[sd](ap(I.A, S.bones[`finger${f}-${k}.${sd}`][1]))); } touch = Math.max(touch, m); }
        let handle = Infinity, head = Infinity, under = Infinity;
        for (let v = 0; v < M.N; v++) { if (segOf(v) !== "hand" + sd) continue; const q = local(F, [P[3 * v], P[3 * v + 1], P[3 * v + 2]]), d = [q[0] - B.c[0], q[1] - B.c[1], q[2]], t = d[0] * A[0] + d[1] * A[1], rho = Math.hypot(d[0] - A[0] * t, d[1] - A[1] * t, d[2]);
          if (t > -h && t < h) handle = Math.min(handle, rho - 1.6);      // the handle's radius (exercises.mjs dumbbell)
           if (t > h && t < h + HL) head = Math.min(head, rho - R); if (rho < R && t < h + 1) under = Math.min(under, h - t); }
        return { touch, handle, head, under }; });
      const worst = (k, f) => f(...cup.map((c) => c[k]));
      ok(worst("touch", Math.max) <= 1.3 && worst("under", Math.min) >= 0 && worst("under", Math.max) <= 1.6 && worst("handle", Math.min) >= 0 && worst("head", Math.min) >= 0, `${says(T.setup[1])}: both palms cupped under the dumbbell's top head, the fingers wrapped round its sides`,
        `right, left: every finger within ${cup.map((c) => c.touch.toFixed(2)).join(", ")} cm of the head (limit 1.3); the palm's skin ${cup.map((c) => c.under.toFixed(2)).join(", ")} cm under its underside (limit 0-1.6); the hand's skin ${cup.map((c) => c.handle.toFixed(2)).join(", ")} cm off the handle and ${cup.map((c) => c.head.toFixed(2)).join(", ")} off the head (limit 0), at the top of the rep`);
    }
    // move 1: "Breathe in and send your hips back and down": the hip joints move back and down all the way to the bottom
    const hip = (F) => [(F.P.femurR[0] + F.P.femurL[0]) / 2, (F.P.femurR[1] + F.P.femurL[1]) / 2];
    let steady = true; for (let i = 1; i <= STEPS; i++) { const a = hip(Fs[i - 1]), b = hip(Fs[i]); if (b[0] < a[0] - 1e-6 || b[1] < a[1] - 1e-6) steady = false; }
    const backBy = hip(top)[0] - hip(bot)[0], downBy = hip(top)[1] - hip(bot)[1];
    ok(steady && backBy >= 10 && downBy > 0, `${says(T.move[0])}: going down, the hips move back and down at every step`, `${backBy.toFixed(1)} cm back and ${downBy.toFixed(1)} cm down in all (back at least 10 [m])`);
    // move 2: "Lower until your thighs pass level with the floor": at the bottom the hip joint is below the knee joint
    const past = ["R", "L"].map((s) => { const f = sub(bot.P["tibia" + s], bot.P["femur" + s]); return (Math.asin(f[1] / len(f)) * 180) / Math.PI; });
    ok(Math.min(...past) > 0 && Math.max(...past) <= 5, `${says(T.move[1])}: at the bottom each thigh points a little down from the hip to the knee`, `${past.map((v) => v.toFixed(1)).join(" and ")} degrees past level (limit 0-5 [m])`);
    // move 3: "Breathe out and push both feet into the floor to stand tall": the feet flat throughout; at the top the
    // knees and hips straight and the trunk upright
    const flat = Math.max(...Fs.flatMap((F) => ["R", "L"].flatMap((s) => ["heel", "ballIn", "ballOut", "toe"].map((n) => Math.abs(L(F, n, s)[1])))));
    const a1 = angles(top, "R");
    ok(flat <= 1 && a1.knee <= 10 && a1.hip.flex <= 10 && a1.trunk <= 5, `${says(T.move[2])}: both feet flat on the floor all the way up; at the top the knees and hips straight, the trunk upright`,
      `feet ${flat.toFixed(2)} cm off the floor at most (limit 1); at the top knee ${a1.knee.toFixed(1)}, hip ${a1.hip.flex.toFixed(1)}, trunk ${a1.trunk.toFixed(1)} degrees (limits 10, 10, 5 [m])`);
    // key: "Chest tall; elbows inside your knees": the trunk near upright and more upright than the shins at every step; at
    // the bottom, seen from the front, each elbow's centre (the elbow joint) at least 0.5 cm inside its knee's inside (on
    // the skin). The skin may touch: at the bottom of a goblet squat the elbows rest against the inside of the knees and
    // push them out [m], so it is the elbow, not its skin, that sits inside the knee
    const lean = Fs.map((F) => ({ trunk: angles(F, "R").trunk, shin: deg(sub(F.P.tibiaR, F.P.footR), [0, 1, 0]) }));
    const P0 = skinAt(0), edge = (side, segs, c, r, outer) => { let z = outer ? -Infinity : Infinity; for (let v = 0; v < M.N; v++) { if (!segs.test(segOf(v))) continue; const q = [P0[3 * v], P0[3 * v + 1], P0[3 * v + 2]]; if (Math.hypot(q[0] - c[0], q[1] - c[1], ...(r.z ? [q[2] - c[2]] : [])) > r.d) continue; z = outer ? Math.max(z, side * q[2]) : Math.min(z, side * q[2]); } return z; };
    const knees = ["R", "L"].map((s, i) => edge(i ? -1 : 1, new RegExp(`^(femur|tibia)${s}$`), bot.P["tibia" + s], { d: 5 }, false));
    const elbows = ["R", "L"].map((s, i) => edge(i ? -1 : 1, new RegExp(`^(humerus|forearm)${s}$`), bot.P["forearm" + s], { d: 7, z: true }, true));
    const room = Math.min(knees[0] - elbows[0], knees[1] - elbows[1]), high = bot.P.forearmR[1] - bot.P.tibiaR[1];
    const centre = Math.min(knees[0] - bot.P.forearmR[2], knees[1] + bot.P.forearmL[2]);
    ok(lean.every((l) => l.trunk <= 20 && l.trunk < l.shin) && centre >= 0.5, `"${T.key}": the trunk stays near upright and more upright than the shins; at the bottom, from the front, the elbows are inside the knees`,
      `trunk ${Math.max(...lean.map((l) => l.trunk)).toFixed(1)} degrees from upright at most (limit 20 [m]), the shins ${lean[0].shin.toFixed(0)} at the bottom; the elbows' centres ${centre.toFixed(2)} cm inside the knees' insides (limit 0.5), their skin ${(-room).toFixed(2)} cm over them`);
    note(`at the bottom the elbows are ${high.toFixed(0)} cm above the knees: at thighs just past level with the chest tall they cannot touch them, so "inside your knees" is shown as seen from the front`);
    // watch 1: "Knees caving in" ("push them out in line with your toes"): at the bottom the knee joint is over the line
    // from the heel to the second toe, and never more than 2 cm inside it while the knee is bent past 60 degrees
    const overs = Fs.map((F) => ({ bent: angles(F, "R").knee, R: kneeOver(F, "R"), L: kneeOver(F, "L") })), deep = overs.filter((o) => o.bent >= 60);
    ok(Math.abs(overs[0].R) <= 0.5 && Math.abs(overs[0].L) <= 0.5 && deep.every((o) => o.R >= -2 && o.L >= -2), `${says(T.watch[0])} ("${T.watch[0][1]}"): the knees stay over the line of the foot`,
      `at the bottom ${overs[0].R.toFixed(2)} cm off it (limit 0.5 [m]); while bent past 60 degrees at least ${Math.min(...deep.map((o) => Math.min(o.R, o.L))).toFixed(1)} cm (limit -2 [m]); standing, ${overs[STEPS].R.toFixed(1)} (the knee over the ankle, the legs closing toward the hips)`);
    // watch 2: "Heels lifting or your lower back rounding at the bottom" ("stop just above that depth"): the heels down
    // (above), the lower back not bending, and the hip short of where Mata and others saw the pelvis start to tuck
    const bend = Math.max(...Fs.map((F) => turn(F.R.pelvis, F.R.thorax))), hipMax = Math.max(...Fs.map((F) => angles(F, "R").hip.flex));
    ok(flat <= 1 && bend <= 3 && hipMax <= MATA_HIP, `${says(T.watch[1])} ("${T.watch[1][1]}"): the heels stay down, the lower back straight, the hip short of the tuck`,
      `ribcage to pelvis ${bend.toFixed(1)} degrees (limit 3), hip ${hipMax.toFixed(1)} at most (mata: the pelvis starts to tuck at about ${MATA_HIP})`);
    // feel: "The front of your thighs and your glutes": the close view names the quads and the glutes (the muscle map's names)
    const cl = prepareTeach({ ...ex, loop: "still", figure: { ...ex.figure, sides: ["R"] } }, { W: 300, H: 280, k: 1, option: Object.keys(TEACH)[0], names: LIBQ.MUSCLES, rep: { yaw: 0, pitch: 5, fit: {}, path: false } });
    const named = stillLabels(cl).map((l) => l.text);
    ok(["Quads", "Glutes"].every((g) => named.includes(g)), `${says(T.feel[0])}: the close view names the quads and the glutes (the muscle map's names)`, named.join(", "));
    note(`not shown: ${says(T.feel[1])} (the upper back holds still and is not drawn)`);
    // the loop says each line in turn: the set-up's lines while it is held, the move's in the reps
    const said = new Set(); for (let t = 0; t < teachLength(cl.ex); t += 0.05) said.add(captionOf(cl.ex, teachAt(cl, t), T));
    const all = [...T.setup, ...T.move].map(line);
    ok(all.every((x) => said.has(x)), "the loop says every set-up and move line in turn, under the picture", `${all.filter((x) => said.has(x)).length} of ${all.length}`);
    const reps = new Set(); for (let t = 0; t < teachLength(cl.ex); t += 0.05) { const m = teachAt(cl, t); if (m.shot === "rep") reps.add(m.rep); }
    ok(reps.size === STILL.reps, "the loop counts its reps", [...reps].map((r) => `Rep ${r}`).join(", "));
    // the set-up shot (round 11, second pass): the whole panel is the whole man's, seen near the front, large enough that
    // the stance and the hold each read at the player's two sizes; then one move to framing B, the close view showing as
    // it lands. Measured on screen from the set-up camera with Now's posed skin standing (the set-up's moment)
    {
      const { prepareTeachPerson } = await import("./sheet.mjs"), exS = { ...ex, loop: "still" }, Ft = Fs[STEPS], Pt = skinAt(STEPS);
      const s1 = STILL.setup, s2 = s1 + STILL.turn;
      for (const [W, H] of [[450, 280], [393, 221]]) {
        const w0 = Math.round(W * 150 / 450), sc = prepareTeachPerson(null, "nowSquat", exS, { W, H, k: 1, option: "raised", names: LIBQ.MUSCLES, rep: { yaw: -45, pitch: 6, w: w0 }, setup: SQUAT_SETUP });
        const C = teachAt(sc, 1).at.C, q = (p) => C.to(p), box = [1e9, 1e9, -1e9, -1e9];
        let chin = -1e9;
        for (let v = 0; v < M.N; v++) { const z = q([Pt[3 * v], Pt[3 * v + 1], Pt[3 * v + 2]]); box[0] = Math.min(box[0], z[0]); box[1] = Math.min(box[1], z[1]); box[2] = Math.max(box[2], z[0]); box[3] = Math.max(box[3], z[1]); if (segOf(v) === "head") chin = Math.max(chin, z[1]); }
        const tall = (box[3] - box[1]) / H, inside = box[0] >= 0 && box[1] >= 0 && box[2] <= W && box[3] <= H;
        ok(tall >= 0.85 && inside, `the squat's set-up, ${W}x${H}: the whole panel is the whole man's, standing (his set-up camera, ${SQUAT_SETUP.yaw} degrees round, ${SQUAT_SETUP.pitch} above)`, `${(tall * 100).toFixed(0)}% of the panel's height (limit 85% [m]), all of him in it`);
        // the stance: the feet wider apart on screen than the hip joints, each pointing out from the midline
        const fc = (s) => { const h = q(L(Ft, "heel", s)), t = q(L(Ft, "toe", s)); return { h, t, c: [(h[0] + t[0]) / 2, (h[1] + t[1]) / 2], len: Math.hypot(t[0] - h[0], t[1] - h[1]) }; };
        const fR = fc("R"), fL = fc("L"), hipW = Math.abs(q(Ft.P.femurR)[0] - q(Ft.P.femurL)[0]), feetW = Math.abs(fR.c[0] - fL.c[0]), midX = (fR.c[0] + fL.c[0]) / 2;
        const outPx = [fR, fL].map((f) => Math.abs(f.t[0] - midX) - Math.abs(f.h[0] - midX));
        ok(feetW >= 1.1 * hipW && Math.min(...outPx) >= 2, `the squat's set-up, ${W}x${H}: ${says(T.setup[0])} reads on screen: the feet wider apart than the hips, each toe further out than its heel`,
          `feet ${feetW.toFixed(0)} px apart against hips ${hipW.toFixed(0)} (limit 1.1x [m]); toes out of the heels' line by ${outPx.map((x) => x.toFixed(1)).join(" and ")} px (limit 2 [m]); feet ${fR.len.toFixed(0)} and ${fL.len.toFixed(0)} px heel to toe on screen`);
        // the hold: the dumbbell upright on screen and big enough to see, its top under the chin; the elbows under the hands and in from the shoulders
        const A = ex.bell.axis, hh = DUMBBELL.handle / 2 + 7.2, e0 = q(at(Ft, ["thorax", ex.bell.c[0] - A[0] * hh, ex.bell.c[1] - A[1] * hh, 0])), e1 = q(at(Ft, ["thorax", ex.bell.c[0] + A[0] * hh, ex.bell.c[1] + A[1] * hh, 0]));
        const bellPx = Math.hypot(e1[0] - e0[0], e1[1] - e0[1]), lean = (Math.atan2(Math.abs(e1[0] - e0[0]), Math.abs(e1[1] - e0[1])) * 180) / Math.PI, topY = Math.min(e0[1], e1[1]);
        const arms = ["R", "L"].map((s) => { const e = q(Ft.P["forearm" + s]), hd = q(Ft.P["hand" + s]); return { down: e[1] - hd[1], x: e[0] }; });
        const sh = [q(Ft.P.humerusR)[0], q(Ft.P.humerusL)[0]], shIn = arms.every((a) => a.x > Math.min(...sh) - 1 && a.x < Math.max(...sh) + 1);
        ok(bellPx >= 15 && lean <= 15 && topY >= chin - 2 && Math.min(...arms.map((a) => a.down)) >= 10 && shIn, `the squat's set-up, ${W}x${H}: ${says(T.setup[1])} and ${says(T.setup[2])} read on screen`,
          `the dumbbell ${bellPx.toFixed(0)} px long (limit 15 [m]), ${lean.toFixed(0)} degrees from upright on screen (limit 15 [m]), its top ${(topY - chin).toFixed(1)} px below the chin; the elbows ${arms.map((a) => a.down.toFixed(0)).join(" and ")} px under the hands (limit 10 [m]), within the shoulders' width`);
        stillMove("the squat", sc, exS, W, H, w0, Pt, M, skinAt);
      }
    }
    note(`balance through the rep (centre of mass with the dumbbell, from the heel along the foot): ${Fs.filter((_, i) => i % 5 === 0).map((F, j) => { const c = centreOfMass(F, ex.load(F)), hh = L(F, "heel", "R")[0], tt = L(F, "toe", "R")[0]; return `${j * 25}% up ${Math.round(((c[0] - hh) / (tt - hh)) * 100)}%`; }).join(", ")}`);
  }

  // Batch 1 (2026-12-02, the owner: "Yes, start them"): the box squat's text, line by line, read from its pose as the
  // squat's is (the pose as the player draws it, with Now's frame; the touch and the dumbbells read on Now's own skin).
  // Limits marked [m] are mine: the text gives no number.
  {
    console.log("\nThe box squat's text, read from its pose");
    const ex = EXERCISES.find((e) => e.id === "boxsquat"), LIBQ = (() => { const box = {}; runInNewContext(readFileSync(new URL("../../library.js", import.meta.url), "utf8") + "\n;this.EX = EX; this.MUSCLES = MUSCLES;", box); return box; })(), T = LIBQ.EX.boxsquat;
    const line = (x) => (Array.isArray(x) ? x[0] : x), says = (x) => `"${line(x)}"`, D = 180 / Math.PI;
    const fr = frameOf("fittedLean"), poseAt = (u) => ({ ...ex.pose(u), frame: fr }), Fs = []; for (let i = 0; i <= STEPS; i++) Fs.push(solve(poseAt(i / STEPS)));
    const bot = Fs[0], top = Fs[STEPS], L = (F, n, s) => at(F, LANDMARK[n], s), B = ex.bench;
    const { unpackMesh } = await import("./person.mjs"), { BODY_MESH } = await import("./body.mjs"), { PERSON_BODY } = await import("./person-body-fittedLean.mjs");
    const M = unpackMesh(PERSON_BODY.body), inf = shapeInfluences("fittedLean"), segOf = (v) => BODY_MESH.influences[M.INF[4 * v]], skin = new Map();
    const skinAt = (i) => skin.get(i) || skin.set(i, poseBody(Fs[i], poseAt(i / STEPS), undefined, inf, { mesh: M })).get(i);
    // set-up 1: "Stand close enough to a bench or chair to sit without looking back": the bench's end just behind the heels
    const heel = Math.min(L(top, "heel", "R")[0], L(top, "heel", "L")[0]), behind = heel - B.x[1];
    ok(behind > 0 && behind <= 15, `${says(T.setup[0])}: the bench's end is just behind his heels, where he sits without stepping or looking`, `${behind.toFixed(1)} cm behind the heels (limit 0-15 [m]); the touch is ${(B.x[1] - bot.P.femurR[0]).toFixed(0)} cm in from its end`);
    // set-up 2: "Use a seat that leaves your thighs about level when you sit": sat on it normally (the shin upright, the hip
    // joint as high over the seat as at the touch), the thigh within a few degrees of level; at the touch his weight is over
    // his feet and the shins lean, so the knees are lower and the thighs slope more (reported, not the line's moment)
    const thigh = len(sub(bot.P.femurR, bot.P.tibiaR)), shin = len(sub(bot.P.tibiaR, bot.P.footR)), kneeSat = top.P.footR[1] + shin;
    const sat = Math.asin((bot.P.femurR[1] - kneeSat) / thigh) * D, touch = Math.asin((bot.P.femurR[1] - bot.P.tibiaR[1]) / thigh) * D;
    ok(Math.abs(sat) <= 8, `${says(T.setup[1])}: sat on the ${B.top} cm seat normally (shins upright), each thigh within a few degrees of level`,
      `the hip ${sat.toFixed(1)} degrees above the knee, sat normally (limit 8 [m]; the seat's give and the buttocks' under full weight, not modelled, would bring it nearer level); at the light touch ${touch.toFixed(1)} (the shins leaning ${angles(bot, "R").ankle.toFixed(0)} degrees, the weight over the feet)`);
    // set-up 3: "Feet about shoulder-width apart, toes turned slightly out": the ankles as far apart as the shoulder joints;
    // each foot's heel-to-second-toe line turned out a little, no more than 10 degrees (Myer 2014)
    const ankles = Math.abs(top.P.footR[2] - top.P.footL[2]), shoulders = Math.abs(top.P.humerusR[2] - top.P.humerusL[2]);
    const out = ["R", "L"].map((s) => { const d = sub(L(top, "toe", s), L(top, "heel", s)); return Math.atan2(Math.abs(d[2]), d[0]) * D; });
    ok(ankles / shoulders >= 0.9 && ankles / shoulders <= 1.15 && Math.min(...out) >= 3 && Math.max(...out) <= 10, `${says(T.setup[2])}: the ankles as far apart as the shoulder joints, each foot turned out a little`,
      `ankles ${ankles.toFixed(1)} cm apart against shoulders ${shoulders.toFixed(1)} (${(ankles / shoulders).toFixed(2)}x, limit 0.9-1.15 [m]); turned out ${out.map((v) => v.toFixed(1)).join(" and ")} degrees (limit 3 [m] to 10, Myer)`);
    // set-up 4: "Arms by your sides, with a dumbbell in each hand": each arm hangs near plumb from its shoulder, the elbow
    // nearly straight, through the rep; no part of either dumbbell inside his body (Now's reduced skin)
    const arms = Fs.flatMap((F) => ["R", "L"].map((s) => { const sh = F.P["humerus" + s], w = F.P["hand" + s]; return { tilt: Math.atan2(Math.hypot(w[0] - sh[0], w[2] - sh[2]), sh[1] - w[1]) * D, elbow: angles(F, s).elbow }; }));
    const bells = ex.props.filter((p) => p.part === "dumbbell");
    let inBody = 0; for (const i of [0, 2, 4, 6, 10, 14, 20]) { const P = poseBody(Fs[i], poseAt(i / STEPS), undefined, inf); for (const b of bells) for (const q of b.pts) if (windingNumber(P, at(Fs[i], [q[0], q[1], q[2], q[3]], b.side)) >= 0.5) inBody++; }
    ok(Math.max(...arms.map((a) => a.tilt)) <= 20 && Math.max(...arms.map((a) => a.elbow)) <= 15 && inBody === 0, `${says(T.setup[3])}: each arm hangs by his side, near plumb and nearly straight, a dumbbell in each hand clear of his legs`,
      `the arm ${Math.max(...arms.map((a) => a.tilt)).toFixed(1)} degrees from plumb at most (limit 20 [m]: the hands go out just enough for the dumbbells to pass the thighs at the bottom), the elbow ${Math.max(...arms.map((a) => a.elbow)).toFixed(0)} at most (limit 15 [m]); ${inBody} points of the dumbbells inside his body, at 7 moments`);
    // move 1: "Breathe in, push your hips back and bend your knees": going down, the hips move back and down at every step
    // and the knees bend further
    const hip = (F) => [(F.P.femurR[0] + F.P.femurL[0]) / 2, (F.P.femurR[1] + F.P.femurL[1]) / 2];
    let steady = true; for (let i = 1; i <= STEPS; i++) { const a = hip(Fs[i - 1]), b = hip(Fs[i]); if (b[0] < a[0] - 1e-6 || b[1] < a[1] - 1e-6 || angles(Fs[i], "R").knee > angles(Fs[i - 1], "R").knee + 1e-6) steady = false; }
    ok(steady && hip(top)[0] - hip(bot)[0] >= 10, `${says(T.move[0])}: going down, the hips move back and down and the knees bend, at every step`, `${(hip(top)[0] - hip(bot)[0]).toFixed(1)} cm back (at least 10 [m]) and ${(hip(top)[1] - hip(bot)[1]).toFixed(1)} cm down`);
    // move 2: "Lean your chest forward a little, back straight": the trunk leans forward as the hips go back, no further than
    // the shins (the chest stays up), the lower back not bending, the hip short of where the pelvis starts to tuck
    const lean = Fs.map((F) => ({ trunk: angles(F, "R").trunk, shin: deg(sub(F.P.tibiaR, F.P.footR), [0, 1, 0]) }));
    const bend = Math.max(...Fs.map((F) => turn(F.R.pelvis, F.R.thorax))), hipMax = Math.max(...Fs.map((F) => angles(F, "R").hip.flex));
    ok(lean[0].trunk >= 10 && lean.every((l) => l.trunk <= l.shin + 2) && bend <= 3 && hipMax <= MATA_HIP, `${says(T.move[1])}: the chest leans forward a little, no more than the shins, the back straight`,
      `trunk ${lean[0].trunk.toFixed(1)} degrees from upright at the bottom (at least 10 [m]), the shins ${lean[0].shin.toFixed(1)}; ribcage to pelvis ${bend.toFixed(1)} (limit 3); hip ${hipMax.toFixed(1)} at most (Mata: the tuck at about ${MATA_HIP})`);
    // move 3: "Breathe out and push through your heels to stand, hips and shoulders together": the feet flat all the way; the
    // hips and the shoulders rise at one pace (each's share of its own rise, step by step); straight at the top
    const flat = Math.max(...Fs.flatMap((F) => ["R", "L"].flatMap((s) => ["heel", "ballIn", "ballOut", "toe"].map((n) => Math.abs(L(F, n, s)[1])))));
    const r0 = [bot.P.femurR[1], bot.P.humerusR[1]], r1 = [top.P.femurR[1], top.P.humerusR[1]], pace = Math.max(...Fs.map((F) => Math.abs((F.P.femurR[1] - r0[0]) / (r1[0] - r0[0]) - (F.P.humerusR[1] - r0[1]) / (r1[1] - r0[1]))));
    const a1 = angles(top, "R");
    ok(flat <= 1 && pace <= 0.1 && a1.knee <= 10 && a1.hip.flex <= 10 && a1.trunk <= 5, `${says(T.move[2])}: the feet flat, the hips and shoulders rising at one pace, straight at the top`,
      `feet ${flat.toFixed(2)} cm off the floor at most (limit 1); the hips' and shoulders' shares of their rise differ by ${pace.toFixed(3)} at most (limit 0.1 [m]); at the top knee ${a1.knee.toFixed(1)}, hip ${a1.hip.flex.toFixed(1)}, trunk ${a1.trunk.toFixed(1)} (limits 10, 10, 5 [m])`);
    note(`not shown: "breathe in", "breathe out"; "through your heels" (the feet are flat; where the pressure is can't be drawn)`);
    // key: "Touch the bench lightly, then stand": at the bottom the skin under the thighs meets the pad (within 1 cm into it,
    // a touch, not a sit), and his centre of mass stays over his feet (the weight on the feet, not the bench)
    const P0 = skinAt(0); let lo = Infinity; for (let v = 0; v < M.N; v++) { const x = P0[3 * v], z = P0[3 * v + 2]; if (x >= B.x[0] && x <= B.x[1] && z >= B.z[0] && z <= B.z[1]) lo = Math.min(lo, P0[3 * v + 1]); }
    const gap = lo - B.top, c = centreOfMass(bot, ex.load(bot)), hh = L(bot, "heel", "R")[0], tt = L(bot, "toe", "R")[0], com = (c[0] - hh) / (tt - hh);
    ok(gap >= -1 && gap <= 0.5 && com > 0.05, `"${T.key}": at the bottom the backs of his thighs meet the bench's pad, and his weight stays over his feet`,
      `the skin ${gap.toFixed(2)} cm from the pad's top (limit -1 to +0.5 [m]); the centre of mass with both dumbbells ${(com * 100).toFixed(0)}% of the way from heel to toe (limit over the foot, past 5% [m])`);
    // watch 1: "Knees caving in" ("keep them in line with your toes"): the knee over the heel-to-second-toe line while bent
    const overs = Fs.map((F) => ({ bent: angles(F, "R").knee, R: kneeOver(F, "R"), L: kneeOver(F, "L") })), deep = overs.filter((o) => o.bent >= 60);
    ok(Math.abs(overs[0].R) <= 0.5 && Math.abs(overs[0].L) <= 0.5 && deep.every((o) => o.R >= -2 && o.L >= -2), `${says(T.watch[0])} ("${T.watch[0][1]}"): the knees stay over the line of the foot`,
      `at the bottom ${overs[0].R.toFixed(2)} and ${overs[0].L.toFixed(2)} cm off it (limit 0.5 [m]); while bent past 60 degrees ${Math.min(...deep.map((o) => Math.min(o.R, o.L))).toFixed(1)} at the least (limit -2 [m])`);
    // watch 2: "Your chest dropping toward your knees" ("keep your chest up and your back straight"): the shoulders stay well
    // above and behind the knees, the trunk never past the shins (above), the back straight (above)
    const clear = Math.min(...Fs.map((F) => F.P.humerusR[1] - F.P.tibiaR[1]));
    ok(clear >= 30 && lean.every((l) => l.trunk <= l.shin + 2) && bend <= 3, `${says(T.watch[1])} ("${T.watch[1][1]}"): the chest stays up, the shoulders well above the knees`, `the shoulder joint ${clear.toFixed(0)} cm above the knee at the least (limit 30 [m])`);
    // feel: "the front of your thighs and your buttocks": the close view names the quads and the glutes
    const V = ex.view, cl = prepareTeach({ ...ex, loop: "still", figure: { ...ex.figure, sides: ["R"] } }, { W: 300, H: 280, k: 1, option: Object.keys(TEACH)[0], names: LIBQ.MUSCLES, rep: { ...V.close, fit: V.close.fit || {}, path: false } });
    const named = stillLabels(cl).map((l) => l.text);
    ok(["Quads", "Glutes"].every((g) => named.includes(g)), `${says(T.feel[0])}: the close view names the quads and the glutes (the muscle map's names)`, named.join(", "));
    // each name's dot on its muscle's solid green, not on the arm hanging in front of the thigh (the arms' skin as cover)
    const ARMSET = new Set(["humerusR", "forearmR", "handR", "humerusL", "forearmL", "handL"]), dots = stillLabels(cl).map((l) => {
      const posed = cl.frame(0.5).muscles.posed, own = new Set(posed.map((p, i) => (p.entry.group === l.group && p.entry.role === "active" && p.entry.side === "R" ? i : -1)).filter((i) => i >= 0));
      return [l.text, Math.min(...[0, 0.5, 1].map((u) => { const m = coverMap(cl, l.C, u, cl.W, cl.H, ARMSET), P = m.ps[l.pi].P; return greenAround(m, own, l.C.to([P[3 * l.v], P[3 * l.v + 1], P[3 * l.v + 2]]), LABEL_R); }))]; });
    ok(dots.every(([, f]) => f >= LABEL_FILL), "the box squat's close rep: each name's dot sits on its muscle's solid green, never on the arm in front of it", dots.map(([t, f]) => `${t} ${(f * 100).toFixed(0)}%`).join(", ") + ` of a ${LABEL_R} px disc at the least (limit ${LABEL_FILL * 100}%), standing, mid-rep and at the touch`);
    const said = new Set(); for (let t = 0; t < teachLength(cl.ex); t += 0.05) said.add(captionOf(cl.ex, teachAt(cl, t), T));
    const all = [...T.setup, ...T.move].map(line);
    ok(all.every((x) => said.has(x)), "the box squat's loop says every set-up and move line in turn, under the picture", `${all.filter((x) => said.has(x)).length} of ${all.length}${all.filter((x) => !said.has(x)).map((x) => `; missing "${x}"`).join("")}`);
    const reps = new Set(); for (let t = 0; t < teachLength(cl.ex); t += 0.05) { const m = teachAt(cl, t); if (m.shot === "rep") reps.add(m.rep); }
    ok(reps.size === STILL.reps, "the box squat's loop counts its reps", [...reps].map((r) => `Rep ${r}`).join(", "));
    // the set-up on screen, at the player's two sizes, from its set-up camera with Now's posed skin standing: the man large,
    // the bench's end behind his heels, the feet as wide as the shoulders and turned out, a dumbbell beside each thigh
    {
      const { prepareTeachPerson } = await import("./sheet.mjs"), exS = { ...ex, loop: "still" }, Ft = top, Pt = skinAt(STEPS);
      for (const [W, H] of [[450, 280], [393, 221]]) {
        const w0 = Math.round(W * V.split), sc = prepareTeachPerson(null, V.look, exS, { W, H, k: 1, option: "raised", names: LIBQ.MUSCLES, rep: { ...V.whole, w: w0 }, setup: V.setup });
        const C = teachAt(sc, 1).at.C, q = (p) => C.to(p), box = [1e9, 1e9, -1e9, -1e9];
        for (let v = 0; v < M.N; v++) { const z = q([Pt[3 * v], Pt[3 * v + 1], Pt[3 * v + 2]]); box[0] = Math.min(box[0], z[0]); box[1] = Math.min(box[1], z[1]); box[2] = Math.max(box[2], z[0]); box[3] = Math.max(box[3], z[1]); }
        const tall = (box[3] - box[1]) / H, inPanel = box[0] >= 0 && box[1] >= 0 && box[2] <= W && box[3] <= H;
        // the bench's near end: its top corners on screen, inside the panel, and seen behind the heels (further up the screen)
        const end = [B.z[0], B.z[1]].map((z) => q([B.x[1], B.top, z])), endW = Math.hypot(end[1][0] - end[0][0], end[1][1] - end[0][1]);
        const heels = ["R", "L"].map((s) => q(L(Ft, "heel", s))), endIn = end.every((e) => e[0] >= 0 && e[0] <= W && e[1] >= 0 && e[1] <= H);
        const back = Math.min(...heels.map((h) => h[1])) - Math.max(...end.map((e) => e[1]));
        ok(tall >= 0.75 && inPanel && endIn && endW >= 20 && back > 0, `the box squat's set-up, ${W}x${H}: he stands large in the panel with the bench's end in view just behind his heels (${says(T.setup[0])}, ${says(T.setup[1])})`,
          `${(tall * 100).toFixed(0)}% of the panel's height (limit 75% [m]), all of him in it; the bench's end ${endW.toFixed(0)} px across (limit 20 [m]), ${back.toFixed(0)} px up the screen from the heels`);
        const fc = (s) => { const h = q(L(Ft, "heel", s)), t = q(L(Ft, "toe", s)); return { h, t, c: [(h[0] + t[0]) / 2, (h[1] + t[1]) / 2] }; }, fR = fc("R"), fL = fc("L"), midX = (fR.c[0] + fL.c[0]) / 2;
        const shW = Math.abs(q(Ft.P.humerusR)[0] - q(Ft.P.humerusL)[0]), anW = Math.abs(q(Ft.P.footR)[0] - q(Ft.P.footL)[0]), d2 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), spread = d2(fR.t, fL.t) - d2(fR.h, fL.h);
        // seen from his front and right, each foot points a different way on screen: the toes further apart than the heels
        ok(anW / shW >= 0.8 && anW / shW <= 1.25 && spread >= 2, `the box squat's set-up, ${W}x${H}: ${says(T.setup[2])} reads on screen: the ankles about as far apart as the shoulders, the toes further apart than the heels`,
          `ankles ${anW.toFixed(0)} px apart against shoulders ${shW.toFixed(0)} (${(anW / shW).toFixed(2)}x, limit 0.8-1.25 [m]); toes ${d2(fR.t, fL.t).toFixed(0)} px apart against heels ${d2(fR.h, fL.h).toFixed(0)} (at least 2 more [m])`);
        const bl = ["R", "L"].map((s) => { const bb = bells.filter((b) => b.side === s).flatMap((b) => b.pts.map((p) => q(at(Ft, [p[0], p[1], p[2], p[3]], s)))), xs = bb.map((p) => p[0]); return { span: Math.max(...xs) - Math.min(...xs), x: (Math.max(...xs) + Math.min(...xs)) / 2, y: bb.reduce((a, p) => a + p[1], 0) / bb.length }; });
        const hipX = ["R", "L"].map((s) => q(Ft.P["femur" + s])[0]), hipY = q(Ft.P.femurR)[1], kneeY = q(Ft.P.tibiaR)[1], beside = bl.every((b, i) => Math.abs(b.x - midX) > Math.abs(hipX[i] - midX) && b.y > hipY && b.y < kneeY);
        ok(bl.every((b) => b.span >= 12) && beside, `the box squat's set-up, ${W}x${H}: ${says(T.setup[3])} reads on screen: a dumbbell beside each thigh, outside the hips, between hip and knee height`,
          `the dumbbells ${bl.map((b) => b.span.toFixed(0)).join(" and ")} px long on screen (limit 12 [m]), ${bl.map((b, i) => (Math.abs(b.x - midX) - Math.abs(hipX[i] - midX)).toFixed(0)).join(" and ")} px outside the hip joints`);
        stillMove("the box squat", sc, exS, W, H, w0, Pt, M, skinAt);
      }
    }
    note(`balance through the rep (centre of mass with both dumbbells, from the heel along the foot): ${Fs.filter((_, i) => i % 5 === 0).map((F, j) => { const c = centreOfMass(F, ex.load(F)), h = L(F, "heel", "R")[0], t = L(F, "toe", "R")[0]; return `${j * 25}% up ${Math.round(((c[0] - h) / (t - h)) * 100)}%`; }).join(", ")}`);
    note(`not stated: the seat ${B.top} cm (the row's bench; the text names no height, sources.md: unanswered); the knee ${angles(bot, "R").knee.toFixed(0)}, ankle ${angles(bot, "R").ankle.toFixed(1)} at the touch`);
  }

  // Batch 1: the Romanian deadlift's text, line by line, read from its pose as the box squat's is (the dumbbells against
  // the legs read on Now's own skin). Limits marked [m] are mine: the text gives no number.
  {
    console.log("\nThe Romanian deadlift's text, read from its pose");
    const ex = EXERCISES.find((e) => e.id === "rdl"), LIBQ = (() => { const box = {}; runInNewContext(readFileSync(new URL("../../library.js", import.meta.url), "utf8") + "\n;this.EX = EX; this.MUSCLES = MUSCLES;", box); return box; })(), T = LIBQ.EX.rdl;
    const line = (x) => (Array.isArray(x) ? x[0] : x), says = (x) => `"${line(x)}"`, D = 180 / Math.PI;
    const fr = frameOf("fittedLean"), poseAt = (u) => ({ ...ex.pose(u), frame: fr }), Fs = []; for (let i = 0; i <= STEPS; i++) Fs.push(solve(poseAt(i / STEPS)));
    const bot = Fs[0], top = Fs[STEPS], L = (F, n, s) => at(F, LANDMARK[n], s);
    const { unpackMesh } = await import("./person.mjs"), { BODY_MESH } = await import("./body.mjs"), { PERSON_BODY } = await import("./person-body-fittedLean.mjs");
    const M = unpackMesh(PERSON_BODY.body), inf = shapeInfluences("fittedLean"), segOf = (v) => BODY_MESH.influences[M.INF[4 * v]], skin = new Map();
    const skinAt = (i) => skin.get(i) || skin.set(i, poseBody(Fs[i], poseAt(i / STEPS), undefined, inf, { mesh: M })).get(i);
    const bells = ex.props.filter((p) => p.part === "dumbbell"), LEGS = /^(femur|tibia|foot|patella)/;
    // each dumbbell against its own leg's skin (its spheres' surfaces to the nearest vertex of that thigh, knee or shin),
    // at every step of the rep: the nearest part of it, and its handle (the heads hold the handle off the leg by their
    // rims, 3.5 cm); and any of its points inside the body
    const legOf = (sd) => new RegExp(`^(femur|tibia|patella)${sd}`);
    const gapAt = (i) => { const F = Fs[i], P = skinAt(i), out = { near: -Infinity, handle: -Infinity };
      for (const sd of ["R", "L"]) { const parts = bells.filter((b) => b.side === sd), re = legOf(sd), g = parts.map(() => Infinity);
        parts.forEach((b, j) => { for (const q of b.pts) { const c = at(F, [q[0], q[1], q[2], q[3]], sd); for (let v = 0; v < M.N; v++) if (re.test(segOf(v))) g[j] = Math.min(g[j], Math.hypot(P[3 * v] - c[0], P[3 * v + 1] - c[1], P[3 * v + 2] - c[2]) - q[4]); } });
        out.near = Math.max(out.near, Math.min(...g)); out.handle = Math.max(out.handle, g[0]); }
      return out; };
    const insideAt = (i) => { const P = poseBody(Fs[i], poseAt(i / STEPS), undefined, inf); let n = 0; for (const b of bells) for (const q of b.pts) if (windingNumber(P, at(Fs[i], [q[0], q[1], q[2], q[3]], b.side)) >= 0.5) n++; return n; };
    const MOM = Fs.map((_, i) => i), G = MOM.map(gapAt), gaps = G.map((g) => g.near), handles = G.map((g) => g.handle), inside = MOM.reduce((n, i) => n + insideAt(i), 0);
    // set-up 1: "Feet hip-width apart, a dumbbell in each hand against the front of your thighs"
    const ankles = Math.abs(top.P.footR[2] - top.P.footL[2]), hips = Math.abs(top.P.femurR[2] - top.P.femurL[2]);
    const gTop = ["R", "L"].map((s) => L(top, "grip", s)), thighY = [top.P.tibiaR[1], top.P.femurR[1]], frontOf = gTop.map((g, k) => g[0] - top.P["femur" + "RL"[k]][0]);
    ok(ankles / hips >= 0.9 && ankles / hips <= 1.15 && gTop.every((g) => g[1] > thighY[0] && g[1] < thighY[1]) && frontOf.every((d) => d > 0) && gaps[gaps.length - 1] >= -1 && gaps[gaps.length - 1] <= 2.5 && inside === 0,
      `${says(T.setup[0])}: the ankles under the hips, each dumbbell in front of its thigh, touching or nearly`,
      `ankles ${ankles.toFixed(1)} cm apart against the hip joints ${hips.toFixed(1)} (${(ankles / hips).toFixed(2)}x, limit 0.9-1.15 [m]); the grips at ${gTop.map((g) => g[1].toFixed(0)).join(" and ")} cm, between the knee (${thighY[0].toFixed(0)}) and the hip (${thighY[1].toFixed(0)}), ${frontOf.map((d) => d.toFixed(0)).join(" and ")} cm in front of the hip joints; ${gaps[gaps.length - 1].toFixed(1)} cm from the skin (limit -1, pressing it, to 2.5 [m]); ${inside} points inside his body (the reduced body, the muscle under the skin), at ${MOM.length} moments`);
    // set-up 2: "Brace your stomach and draw your shoulders back and down": in the pose, the shoulder blades drawn back and
    // down; the brace can't be drawn, and the blades are under the skin at the player's sizes
    const scap = ex.pose(1).R.sc;
    ok(scap[0] > 0 && scap[1] < 0, `${says(T.setup[1])}: the shoulder blades drawn back and down (in the pose; under the skin, not seen at the player's sizes)`, `drawn back ${scap[0]} degrees, down ${-scap[1]} [m]`);
    note(`not shown: "brace your stomach" (a contraction, not a position)`);
    // move 1: "Push your hips back as if to tap a wall behind you, your back long": going down, the hips move back at every
    // step; the lower back, ribcage, neck and head stay in line with the pelvis
    const hip = (F) => [(F.P.femurR[0] + F.P.femurL[0]) / 2, (F.P.femurR[1] + F.P.femurL[1]) / 2];
    let back = true; for (let i = 1; i <= STEPS; i++) if (hip(Fs[i])[0] < hip(Fs[i - 1])[0] - 1e-6) back = false;
    const bend = Math.max(...Fs.map((F) => turn(F.R.pelvis, F.R.thorax)));
    ok(back && hip(top)[0] - hip(bot)[0] >= 8 && bend <= 3, `${says(T.move[0])}: going down, the hips move back at every step, the back straight`, `${(hip(top)[0] - hip(bot)[0]).toFixed(1)} cm back (at least 8 [m]), ${(hip(top)[1] - hip(bot)[1]).toFixed(1)} down; ribcage to pelvis ${bend.toFixed(1)} degrees at most (limit 3)`);
    // move 2: "Slide the weights down your legs, close to them": the grips go down at every step, the dumbbells near the legs
    let down = true; for (let i = 1; i <= STEPS; i++) if (L(Fs[i], "grip", "R")[1] < L(Fs[i - 1], "grip", "R")[1] - 1e-6) down = false;
    ok(down && Math.min(...gaps) >= -1 && Math.max(...gaps) <= 2 && Math.max(...handles) <= 4.5 && inside === 0, `${says(T.move[1])}: the weights go down at every step, each against its leg at every moment of the rep`,
      `at each of ${MOM.length} moments, each dumbbell's nearest part ${Math.min(...gaps).toFixed(1)} to ${Math.max(...gaps).toFixed(1)} cm from its own leg's skin (limit -1, pressing it, to 2 [m]: at the bottom the heads straddle the knee, narrower than the thigh), its handle at most ${Math.max(...handles).toFixed(1)} (limit 4.5 [m]: the heads' rims hold it 3.5 off); ${inside} points inside his body`);
    note(`the dumbbells' handles from the legs' skin through the rep (bottom to top): ${handles.filter((_, i) => i % 4 === 0).map((g) => g.toFixed(1)).join(", ")} cm; the hands turned in ${-RDL.turn} degrees so each dumbbell lies along its thigh [m]`);
    // move 3: "Lower until your hamstrings stop you, around mid-shin": lowered until the grips are around mid-shin, in the
    // shin's middle third from the ankle joint to the knee joint [m]; the hamstrings longest there, and as long as at the end
    // of a straight-leg raise (ex.slr) inside ordinary young men's measured spread (SOURCES.slr, mean + 1 SD); and no
    // deeper than trained lifters' measured bottoms (Lyons 2024, its trunk-to-thigh angle, mean - 1 SD) and the hip's range
    const hl = Fs.map((F) => ex.hams(F)), kneeY = bot.P.tibiaR[1], ankleY = bot.P.footR[1], midShin = (kneeY + ankleY) / 2;
    const up = ["R", "L"].map((s) => (L(bot, "grip", s)[1] - bot.P["foot" + s][1]) / (bot.P["tibia" + s][1] - bot.P["foot" + s][1])), gBot = L(bot, "grip", "R")[1], a0 = angles(bot, "R");
    ok(up.every((f) => f >= 1 / 3 && f <= 2 / 3), `${says(T.move[2])}: at the bottom the grips are around mid-shin`,
      `the grips ${up.map((f) => Math.round(f * 100) + "%").join(" and ")} of the way up the shin from the ankle joint (limit its middle third, 33-67% [m]): ${gBot.toFixed(0)} cm up against mid-shin ${midShin.toFixed(0)} and the knee joint ${kneeY.toFixed(0)}; there the hip is flexed ${a0.hip.flex.toFixed(0)}, the knee ${a0.knee.toFixed(0)}, the trunk ${a0.trunk.toFixed(0)} from upright`);
    const [slrM, slrSD] = RDL.slrMen;
    ok(Math.abs(hl[0] - ex.stop) <= 0.05 && hl.every((h) => h <= hl[0] + 1e-6) && ex.slr <= slrM + slrSD, `${says(T.move[2])}: he stops where an ordinary young man's hamstrings would`,
      `the hamstrings longest at the bottom (${hl[0].toFixed(2)} cm, ${hl[STEPS].toFixed(2)} standing), as long as at the end of a ${ex.slr.toFixed(1)} degree straight-leg raise, against young men's measured ${slrM} (${slrSD}) (SOURCES.slr; limit the mean + 1 SD). Past a hip of about 120 the model's hamstrings barely lengthen (their straight paths pass near the hip joint), so this is the least it asks`);
    // the measured lifts, posed as the rep is (the back long, the centre of mass RDL.com along the foot): Lee 2018's hip
    // and knee (its hip angle: thigh to pelvis, as here); Lyons 2024's bottom (its hip: the acromion, greater trochanter
    // and lateral epicondyle, here the shoulder, hip and knee joint centres [m], 180 straight; its knee 137.3, a bend of 42.7)
    const inc = (a, b, c) => { const u = [a[0] - b[0], a[1] - b[1]], v = [c[0] - b[0], c[1] - b[1]]; return Math.acos((u[0] * v[0] + u[1] * v[1]) / Math.hypot(...u) / Math.hypot(...v)) * D; };
    const handsAt = (p) => { const F = solve({ ...p, frame: fr }), g = L(F, "grip", "R")[1], k = F.P.tibiaR[1], m = (k + F.P.footR[1]) / 2, a = angles(F, "R"); return { g, k, m, a, hams: ex.hams(F) - ex.stop, F }; };
    const lee = handsAt(ex.posedAt(33.9, (F) => angles(F, "R").hip.flex, 80)), lyons = handsAt(ex.posedAt(42.7, (F) => 180 - inc(L(F, "acromion", "R"), F.P.femurR, F.P.tibiaR), 180 - 64.6));
    const where = (h) => `the hands ${h.g.toFixed(0)} cm up, ${Math.abs(h.g - h.k).toFixed(0)} cm ${h.g >= h.k ? "above" : "below"} the knee joint, ${(h.g - h.m).toFixed(0)} above mid-shin, the hip ${h.a.hip.flex.toFixed(0)}, the hamstrings ${Math.abs(h.hams).toFixed(1)} cm ${h.hams > 0 ? "past" : "short of"} his stop`;
    note(`the measured lifts posed as his rep is: at Lee 2018's hip 80 and knee 33.9 (SOURCES.lee), ${where(lee)}; at Lyons 2024's bottom (SOURCES.lyons; hip to thigh 64.6, knee 42.7), ${where(lyons)}`);
    const tt = inc(L(bot, "acromion", "R"), bot.P.femurR, bot.P.tibiaR);
    ok(tt >= 64.6 - 8.9 && a0.hip.flex <= 130.4, `${says(T.move[2])}: no deeper than trained lifters go`, `trunk to thigh ${tt.toFixed(1)} degrees at the bottom (Lyons 2024's landmarks as joint centres [m]), against its lifters' measured ${64.6} (8.9) (SOURCES.lyons; limit the mean - 1 SD, 55.7); the hip ${a0.hip.flex.toFixed(1)}, inside its range (soucie, 130.4)`);
    // move 4: "Let your eyes follow the floor as you go down": the head in line with the spine, so the face turns down with
    // the trunk
    const headTurn = Math.max(...Fs.map((F) => turn(F.R.thorax, F.R.head))), faceDown = (F) => Math.asin(-F.R.head[1][0]) * D;
    ok(headTurn <= 3, `${says(T.move[3])}: the head in line with the spine, the eyes going to the floor`, `head to ribcage ${headTurn.toFixed(1)} degrees at most (limit 3 [m]); the trunk ${angles(bot, "R").trunk.toFixed(0)} from upright at the bottom, so the face too`);
    // move 5: "Breathe out as you squeeze your glutes and drive your hips forward to stand tall": standing, straight
    const a1 = angles(top, "R");
    ok(a1.knee <= 6 && a1.hip.flex <= 6 && a1.trunk <= 2, `${says(T.move[4])}: the hips forward, standing tall at the top`, `knee ${a1.knee.toFixed(1)}, hip ${a1.hip.flex.toFixed(1)}, trunk ${a1.trunk.toFixed(1)} (limits 6, 6, 2 [m])`);
    note(`not shown: "breathe out", "squeeze your glutes" (the close view names them working)`);
    // key: "Hinge at the hips with soft knees": the hips do the moving, the knees bend a little and stay bent
    const ks = Fs.map((F) => angles(F, "R").knee), hs = Fs.map((F) => angles(F, "R").hip.flex), kr = Math.max(...ks) - Math.min(...ks), hr = Math.max(...hs) - Math.min(...hs);
    const KNEE_MAX = 33.9 + 12.6;                                     // Lee 2018's measured knee, mean + 1 SD (SOURCES.lee)
    ok(hr >= 2.5 * kr && Math.min(...ks) >= 3 && Math.max(...ks) <= KNEE_MAX, `"${T.key}": the hips move far more than the knees, which stay a little bent`, `hip ${hr.toFixed(0)} degrees of movement against the knee's ${kr.toFixed(0)} (at least 2.5x [m]); the knee ${Math.min(...ks).toFixed(0)}-${Math.max(...ks).toFixed(0)} (limits 3 [m] to ${KNEE_MAX.toFixed(1)}: Lee 2018 told its men about 15, they bent 33.9 (12.6))`);
    // watch 1: "Rounding your back to reach lower" ("a flat back matters more than depth"): the back straight at every step
    ok(bend <= 3, `${says(T.watch[0])} ("${T.watch[0][1]}"): the back stays flat all the way down`, `ribcage to pelvis ${bend.toFixed(1)} degrees at most (limit 3)`);
    // watch 2: "Bending your knees into a squat" ("keep your shins upright and push your hips back"): the shins near vertical
    const shin = Math.max(...Fs.map((F) => deg(sub(F.P.tibiaR, F.P.footR), [0, 1, 0])));
    ok(shin <= 5 && Math.max(...ks) <= KNEE_MAX, `${says(T.watch[1])} ("${T.watch[1][1]}"): the shins stay upright`, `the shin ${shin.toFixed(1)} degrees from vertical at most (limit 5 [m])`);
    // balance: the centre of mass with both dumbbells over the feet all the way
    const coms = Fs.map((F) => { const c = centreOfMass(F, ex.load(F)), h = L(F, "heel", "R")[0], t = L(F, "toe", "R")[0]; return (c[0] - h) / (t - h); });
    ok(coms.every((c) => c > 0.1 && c < 0.9), "the Romanian deadlift: his weight stays over his feet", `the centre of mass ${Math.round(Math.min(...coms) * 100)}-${Math.round(Math.max(...coms) * 100)}% of the way from heel to toe (limit 10-90% [m])`);
    // feel: "A stretch down the back of your thighs as you lower", "Your glutes squeezing as you stand": the hamstrings longer
    // at the bottom (above) and the close view names the hamstrings and the glutes
    const V = ex.view, cl = prepareTeach({ ...ex, loop: "still", figure: { ...ex.figure, sides: ["R"] } }, { W: 300, H: 280, k: 1, option: Object.keys(TEACH)[0], names: LIBQ.MUSCLES, rep: { ...V.close, fit: V.close.fit || {}, path: false } });
    const named = stillLabels(cl).map((l) => l.text);
    ok(named.includes("Hamstrings") && hl[0] > hl[STEPS], `${says(T.feel[0])}: the hamstrings lengthen going down and the close view names them`, `${named.join(", ")}; the hamstrings ${(hl[0] - hl[STEPS]).toFixed(1)} cm longer at the bottom`);
    ok(named.includes("Glutes"), `${says(T.feel[1])}: the close view names the glutes`, named.join(", "));
    const ARMSET = new Set(["humerusR", "forearmR", "handR", "humerusL", "forearmL", "handL"]), dots = stillLabels(cl).map((l) => {
      const posed = cl.frame(0.5).muscles.posed, own = new Set(posed.map((p, i) => (p.entry.group === l.group && p.entry.role === "active" && p.entry.side === "R" ? i : -1)).filter((i) => i >= 0));
      return [l.text, Math.min(...[0, 0.5, 1].map((u) => { const m = coverMap(cl, l.C, u, cl.W, cl.H, ARMSET), P = m.ps[l.pi].P; return greenAround(m, own, l.C.to([P[3 * l.v], P[3 * l.v + 1], P[3 * l.v + 2]]), LABEL_R); }))]; });
    ok(dots.every(([, f]) => f >= LABEL_FILL), "the Romanian deadlift's close rep: each name's dot sits on its muscle's solid green", dots.map(([t, f]) => `${t} ${(f * 100).toFixed(0)}%`).join(", ") + ` of a ${LABEL_R} px disc at the least (limit ${LABEL_FILL * 100}%), standing, mid-rep and at the bottom`);
    const said = new Set(); for (let t = 0; t < teachLength(cl.ex); t += 0.05) said.add(captionOf(cl.ex, teachAt(cl, t), T));
    const all = [...T.setup, ...T.move].map(line);
    ok(all.every((x) => said.has(x)), "the Romanian deadlift's loop says every set-up and move line in turn, under the picture", `${all.filter((x) => said.has(x)).length} of ${all.length}${all.filter((x) => !said.has(x)).map((x) => `; missing "${x}"`).join("")}`);
    const reps = new Set(); for (let t = 0; t < teachLength(cl.ex); t += 0.05) { const m = teachAt(cl, t); if (m.shot === "rep") reps.add(m.rep); }
    ok(reps.size === STILL.reps, "the Romanian deadlift's loop counts its reps", [...reps].map((r) => `Rep ${r}`).join(", "));
    // on screen, at the player's two sizes, with Now's posed skin: the set-up from its camera (the man large, the feet under
    // the hips, a dumbbell over each thigh); the bottom in B (the hinge: the trunk well forward, the shins upright, the
    // dumbbells against the legs)
    {
      const { prepareTeachPerson } = await import("./sheet.mjs"), exS = { ...ex, loop: "still" }, Ft = top, Pt = skinAt(STEPS), P0 = skinAt(0);
      for (const [W, H] of [[450, 280], [393, 221]]) {
        const w0 = Math.round(W * V.split), sc = prepareTeachPerson(null, V.look, exS, { W, H, k: 1, option: "raised", names: LIBQ.MUSCLES, rep: { ...V.whole, w: w0 }, setup: V.setup });
        const C = teachAt(sc, 1).at.C, q = (p) => C.to(p), box = [1e9, 1e9, -1e9, -1e9];
        for (let v = 0; v < M.N; v++) { const z = q([Pt[3 * v], Pt[3 * v + 1], Pt[3 * v + 2]]); box[0] = Math.min(box[0], z[0]); box[1] = Math.min(box[1], z[1]); box[2] = Math.max(box[2], z[0]); box[3] = Math.max(box[3], z[1]); }
        const tall = (box[3] - box[1]) / H, inPanel = box[0] >= 0 && box[1] >= 0 && box[2] <= W && box[3] <= H;
        const anW = Math.abs(q(Ft.P.footR)[0] - q(Ft.P.footL)[0]), hpW = Math.abs(q(Ft.P.femurR)[0] - q(Ft.P.femurL)[0]);
        const bl = ["R", "L"].map((s) => { const bb = bells.filter((b) => b.side === s).flatMap((b) => b.pts.map((p) => q(at(Ft, [p[0], p[1], p[2], p[3]], s)))), xs = bb.map((p) => p[0]); return { span: Math.max(...xs) - Math.min(...xs), y: bb.reduce((a, p) => a + p[1], 0) / bb.length }; });
        const hipY = q(Ft.P.femurR)[1], kneeY2 = q(Ft.P.tibiaR)[1];
        ok(tall >= 0.75 && inPanel && anW / hpW >= 0.8 && anW / hpW <= 1.25 && bl.every((b) => b.span >= 12 && b.y > hipY && b.y < kneeY2), `the Romanian deadlift's set-up, ${W}x${H}: ${says(T.setup[0])} reads on screen: he stands large, the feet under the hips, a dumbbell over each thigh`,
          `${(tall * 100).toFixed(0)}% of the panel's height (limit 75% [m]), all of him in it; ankles ${anW.toFixed(0)} px apart against hip joints ${hpW.toFixed(0)} (${(anW / hpW).toFixed(2)}x, limit 0.8-1.25 [m]); the dumbbells ${bl.map((b) => b.span.toFixed(0)).join(" and ")} px long (limit 12 [m]), between hip and knee height`);
        // the bottom in B's framing: the trunk well forward and the shin near upright on screen; the near dumbbell drawn
        // against the near leg
        const CB = teachAt(sc, setupLength(exS) + STILL.turn + 0.5).at.C, qb = (p) => CB.to(p), ang = (a, b) => { const A = qb(a), B2 = qb(b); return Math.atan2(Math.abs(A[0] - B2[0]), Math.abs(A[1] - B2[1])) * D; };
        const trunkS = ang(bot.P.humerusR, bot.P.femurR), shinS = ang(bot.P.tibiaR, bot.P.footR);
        let near = Infinity; const legPx = []; for (let v = 0; v < M.N; v += 3) if (/^(femur|tibia)R/.test(segOf(v))) legPx.push(qb([P0[3 * v], P0[3 * v + 1], P0[3 * v + 2]]));
        for (const b of bells.filter((b) => b.side === "R")) for (const p of b.pts) { const c = qb(at(bot, [p[0], p[1], p[2], p[3]], "R")); for (const l of legPx) near = Math.min(near, Math.hypot(c[0] - l[0], c[1] - l[1])); }
        ok(trunkS >= 40 && shinS <= 8 && near <= 6, `the Romanian deadlift's bottom in B, ${W}x${H}: the hinge reads on screen: the trunk well forward, the shin upright, the weight against the leg`,
          `the trunk ${trunkS.toFixed(0)} degrees from upright on screen (at least 40 [m]), the shin ${shinS.toFixed(1)} (limit 8 [m]); the near dumbbell's nearest point ${near.toFixed(1)} px from the near leg's skin (limit 6 [m])`);
        stillMove("the Romanian deadlift", sc, exS, W, H, w0, Pt, M, skinAt);
        // the close view (orchestrator, staging 12f2f48: "the main muscle is nearly hidden"): on Now's shape, with the
        // window as the player opens it, the share of the close panel each main muscle fills, standing, mid-rep and at
        // the bottom. 2.5% [m]: from his right side the hamstrings filled 1.3%
        const { OPTIONS: OPT } = await import("./sheet.mjs"), { TRUNK: TR } = await import("./teach.mjs"), wc = W - w0;
        const cs = prepareTeach({ ...ex, loop: "still", figure: { ...ex.figure, sides: ["R"] } }, { W: wc, H, k: 1, option: Object.keys(TEACH)[0], shape: OPT[V.look].shape, rep: { ...V.close, fit: V.close.fit || {}, path: false } });
        cs.cutParts = new Set([...TR, ...OPT[V.look].cutParts]);
        const Cc = teachAt(cs, setupLength(exS) + STILL.turn + 0.5).at.C, SHARE = 0.025;
        const fills = [1, 0.5, 0].map((u) => windowShown(cs, Cc, u, wc, H, { mask: true, groups: true }).by), least = Object.fromEntries(ex.muscles.main.map((g) => [g, Math.min(...fills.map((b) => (b[g] || 0) / (wc * H)))]));
        ok(Object.values(least).every((f) => f >= SHARE), `the Romanian deadlift's close view, ${W}x${H}: each main muscle shows through the window`,
          ex.muscles.main.map((g) => `${g} ${fills.map((b) => (((b[g] || 0) / (wc * H)) * 100).toFixed(1)).join("/")}%`).join(", ") + ` of the ${wc}x${H} close panel standing/mid-rep/bottom (limit ${SHARE * 100}% [m]); the window ${cutAtOf(ex)} cm deep (view.cut)`);
      }
    }
    note(`balance through the rep (from the heel along the foot): ${coms.filter((_, i) => i % 5 === 0).map((c, j) => `${j * 25}% up ${Math.round(c * 100)}%`).join(", ")}`);
    note(`not stated, my own [m]: the toes turned out ${RDL.toeOut} degrees (sources.md: unanswered); the centre of mass ${RDL.com * 100}% along the foot at the bottom; the hands under the shoulders across (the two dumbbells pass each other), turned in ${-RDL.turn} degrees; the pace (the squats')`);
  }

  // Batch 1: the floor press's text, line by line, read from its pose as the deadlift's is (u 0 the bottom, 1 the top;
  // exercises.mjs FLOOR_PRESS), with the player's frame and the shoulder blade's rhythm on. The floor under him read on
  // Now's own posed skin, before and after it is pressed flat (skin.mjs restOn). Limits marked [m] are mine.
  {
    console.log("\nThe floor press's text, read from its pose");
    const ex = EXERCISES.find((e) => e.id === "floorpress"), LIBQ = (() => { const box = {}; runInNewContext(readFileSync(new URL("../../library.js", import.meta.url), "utf8") + "\n;this.EX = EX; this.MUSCLES = MUSCLES;", box); return box; })(), T = LIBQ.EX.floorpress;
    const line = (x) => (Array.isArray(x) ? x[0] : x), says = (x) => `"${line(x)}"`, D = 180 / Math.PI;
    const fr = frameOf("fittedLean"), poseAt = (u) => ({ ...ex.pose(u), frame: fr, rhythm: true }), Fs = []; for (let i = 0; i <= STEPS; i++) Fs.push(solve(poseAt(i / STEPS)));
    const bot = Fs[0], top = Fs[STEPS], L = (F, n, s) => at(F, LANDMARK[n], s), MOM = Fs.map((_, i) => i);
    const { unpackMesh } = await import("./person.mjs"), { BODY_MESH } = await import("./body.mjs"), { PERSON_BODY } = await import("./person-body-fittedLean.mjs");
    const M = unpackMesh(PERSON_BODY.body), inf = shapeInfluences("fittedLean"), segOf = (v) => BODY_MESH.influences[M.INF[4 * v]], skin = new Map(), raw = new Map();
    const skinAt = (i) => skin.get(i) || skin.set(i, poseBody(Fs[i], poseAt(i / STEPS), undefined, inf, { mesh: M })).get(i);
    const rawAt = (i) => raw.get(i) || raw.set(i, poseBody(Fs[i], poseAt(i / STEPS), undefined, inf, { mesh: M, unrested: true })).get(i);
    const lowest = (P, re) => { let y = Infinity; for (let v = 0; v < M.N; v++) if (re.test(segOf(v))) y = Math.min(y, P[3 * v + 1]); return y; };
    const { modelOfF: mOf } = await import("./gl.mjs"), boneLow = (F) => { const low = {}; for (const b of BONES3D) for (const side of b.pair ? ["R", "L"] : ["R"]) { const Mm = mOf(F, b.seg, side); for (let v = 0; v < b.pos.length; v += 3) { const y = Mm[1] * b.pos[v] + Mm[5] * b.pos[v + 1] + Mm[9] * b.pos[v + 2] + Mm[13]; const k = b.seg.replace(/[RL]$/, ""); low[k] = Math.min(low[k] ?? Infinity, y); } } return low; };
    // set-up 1: "Lie on your back, knees bent and feet flat, a dumbbell beside each hip": on his back (the trunk level, the
    // flesh of the buttocks, upper back and head on the floor, every bone above it), the knees bent, both feet flat
    const P0 = skinAt(STEPS), lyingOn = ["pelvis|femur", "thorax|scapula", "head|neck"].map((re) => lowest(rawAt(STEPS), new RegExp(`^(${re})`)));
    const lowBones = MOM.map((i) => boneLow(Fs[i])), boneMin = Object.fromEntries(Object.keys(lowBones[0]).map((k) => [k, Math.min(...lowBones.map((b) => b[k]))]));
    const knees = MOM.map((i) => angles(Fs[i], "R").knee), feet = MOM.flatMap((i) => SIDES.flatMap((s) => ["heel", "ballIn"].map((n) => L(Fs[i], n, s)[1])));
    ok(lyingOn.every((y) => y <= 0.05) && Object.values(boneMin).every((y) => y > 0) && Math.min(...knees) >= 90 && Math.max(...knees) <= 137.7 && Math.max(...feet.map(Math.abs)) <= 1,
      `${says(T.setup[0])}: he lies on his back, the knees bent and both feet flat on the floor`,
      `face up, the lowest skin of the buttocks, upper back and back of the head ${lyingOn.map((y) => y.toFixed(2)).join(", ")} cm from the floor before it is pressed flat (at most 0.05 [m]: resting on it); the lowest bone of each part above it at every moment (${Object.entries(boneMin).filter(([k]) => /pelvis|thorax|head|scapula|humerus/.test(k)).map(([k, y]) => `${k} ${y.toFixed(1)}`).join(", ")} cm); knees ${Math.min(...knees).toFixed(0)}-${Math.max(...knees).toFixed(0)} (prehab: at least 90; soucie 137.7); heels and balls of the feet within ${Math.max(...feet.map(Math.abs)).toFixed(2)} cm of the floor (limit 1 [m])`);
    stands(false, `${says(T.setup[0])}: "a dumbbell beside each hip"`, "the still loop holds the set-up at the top (the dumbbells over the shoulders); a set-up that starts with the weights beside the hips needs a set-up motion");
    // set-up 2: "Lift the dumbbells to your chest, then press them up over your shoulders": at the top each grip straight
    // over its shoulder joint, the elbow a little bent
    const over = SIDES.map((s) => { const g = L(top, "grip", s), sh = top.P["humerus" + s]; return Math.hypot(g[0] - sh[0], g[2] - sh[2]); }), eTop = angles(top, "R").elbow;
    ok(Math.max(...over) <= 3 && eTop >= 5 && eTop <= 20, `${says(T.setup[1])}: at the top the weights are over the shoulders, the elbows not locked`, `each grip ${over.map((d) => d.toFixed(1)).join(" and ")} cm across from straight over its shoulder joint (limit 3 [m]); the elbow bent ${eTop.toFixed(1)} (limit 5-20 [m])`);
    stands(false, `${says(T.setup[1])}: "Lift the dumbbells to your chest"`, "not drawn: the loop starts at the top (the set-up motion above)");
    // move 1: "Breathe in and lower the dumbbells until your upper arms rest on the floor": the grips go down at every step
    // to the bottom, where the skin under each elbow rests on the floor, pressing it no more than a touch
    let down = true; for (let i = 1; i <= STEPS; i++) if (L(Fs[i], "grip", "R")[1] < L(Fs[i - 1], "grip", "R")[1] - 1e-6) down = false;
    const press = SIDES.map((s) => -lowest(rawAt(0), new RegExp(`^humerus${s}`))), ebot = angles(bot, "R").elbow;
    ok(down && press.every((p) => p >= -0.1 && p <= 0.5), `${says(T.move[0])}: the weights go down at every step until the upper arms rest on the floor`,
      `the skin under each upper arm ${press.map((p) => (p >= 0 ? `pressed ${p.toFixed(2)} cm into` : `${(-p).toFixed(2)} cm above`)).join(" and ")} the floor at the bottom (limit touching, 0.1 off, to 0.5 in [m]); the elbow bent ${ebot.toFixed(0)} there`);
    note(`not shown: "breathe in", "breathe out"`);
    // move 2: "Elbows tucked in, not flared out to the sides" ("flared wide, they stress the shoulder"): each upper arm, seen
    // from above, 45 degrees out from the body (SOURCES.bowman, against 90 flared) wherever it is not near upright
    const flare = MOM.flatMap((i) => SIDES.map((s) => { const F = Fs[i], d = sub(F.P["forearm" + s], F.P["humerus" + s]), h = Math.hypot(d[0], d[2]); return h >= 5 ? Math.atan2(Math.abs(d[2]), d[0]) * D : null; })).filter((a) => a !== null);
    ok(Math.min(...flare) >= 40 && Math.max(...flare) <= 50, `${says(T.move[1])}: the elbows stay tucked, 45 degrees out from the body`, `each upper arm ${Math.min(...flare).toFixed(1)}-${Math.max(...flare).toFixed(1)} degrees out from the body seen from above (bowman's 45, limit 5 either way [m]), at ${flare.length} arm-moments where it is more than 5 cm from upright`);
    // move 3: "Breathe out and press back up over your shoulders": up at every step, ending over the shoulders (set-up 2)
    ok(down && Math.max(...over) <= 3, `${says(T.move[2])}: the weights go up the way they came, ending over the shoulders`, `the same path reversed; at the top ${over.map((d) => d.toFixed(1)).join(" and ")} cm across from over the shoulder joints (limit 3 [m])`);
    // key: "Palms in; the floor limits the range": the dumbbells' handles along the body (palms facing each other) at every
    // moment; the bottom is where the upper arm meets the floor (move 1)
    const bells = ex.props.filter((p) => p.part === "dumbbell" && p.at), along = MOM.flatMap((i) => bells.map((b) => { const a = at(Fs[i], [b.pts[0][0], b.pts[0][1], b.pts[0][2], b.pts[0][3]], b.side), c = at(Fs[i], [b.pts[1][0], b.pts[1][1], b.pts[1][2], b.pts[1][3]], b.side), d = sub(c, a); return Math.atan2(Math.abs(d[2]), Math.abs(d[0])) * D; }));
    ok(Math.max(...along) <= 20, `"${T.key}": the palms face each other, the handles along the body, and the floor stops the upper arm`, `each handle at most ${Math.max(...along).toFixed(1)} degrees from the body's length seen from above (limit 20 [m]); the bottom set by the floor (above)`);
    // his shoulders (the right one has dislocated: never loaded at the end of its range): inside the handover's ranges at
    // every moment
    const sh = MOM.map((i) => angles(Fs[i], "R").shoulder), ext = Math.max(...sh.map((a) => Math.max(0, -a.flex))), rotO = Math.max(...sh.map((a) => a.rot)), abd = Math.max(...sh.map((a) => a.abd));
    ok(ext <= 27.7 - 11.0 && rotO <= 71.5 / 2 && abd <= 50, "the floor press: his right shoulder stays well inside its range at every moment", `extension ${ext.toFixed(1)} (limit 16.7, gunal: the mean - 1 SD), external rotation ${rotO.toFixed(1)} (limit 35.75, half gunal's passive), abduction ${abd.toFixed(1)} (limit 50, bowman)`);
    // watch 1: "Bouncing your arms off the floor" ("touch down lightly, then press with control"): a pause at the bottom,
    // lowered slower than pressed, the skin under the elbow pressed no more than a touch (move 1)
    const tp = ex.tempo;
    ok(tp.bottom >= 0.3 && tp.lower >= tp.lift && Math.max(...press) <= 0.5, `${says(T.watch[0])} ("${T.watch[0][1]}"): a light touch and a pause at the bottom`, `${tp.bottom} s at the bottom (at least 0.3 [m]), lowered in ${tp.lower} s against pressed in ${tp.lift}; the elbow's skin pressed ${Math.max(...press).toFixed(2)} cm at the most`);
    // watch 2: "Your lower back arching off the floor" ("keep it flat, or go lighter"): the low back (from the top of the
    // lumbar spine, the ribcage's frame, to its foot, the lumbar frame) in 2 cm steps along the body, the lowest skin across
    // its width (6 cm either side of the spine, the muscles beside it [m]; the spine's own furrow lies higher on any back)
    // within a centimetre of the floor at every moment
    const arch = MOM.map((i) => { const P = skinAt(i), F = Fs[i], bins = new Map(); for (let v = 0; v < M.N; v++) { const x = P[3 * v]; if (x < F.P.thorax[0] || x > F.P.lumbar[0] || Math.abs(P[3 * v + 2]) > 6 || P[3 * v + 1] > F.P.lumbar[1]) continue; const k = Math.floor((x - F.P.thorax[0]) / 2); bins.set(k, Math.min(bins.get(k) ?? Infinity, P[3 * v + 1])); } return Math.max(...bins.values()); });
    ok(Math.max(...arch) <= 1, `${says(T.watch[1])} ("${T.watch[1][1]}"): the low back stays flat on the floor`, `along the low back, the lowest skin across its width at most ${Math.max(...arch).toFixed(2)} cm off the floor at any moment (limit 1 [m]); the pelvis tipped back ${ex.pose(0).spine.lumbar} (tilt)`);
    // the dumbbells, along the body at the bottom, stay out of him (the reduced body, the muscle under the skin)
    const inside = MOM.reduce((n, i) => { const P = poseBody(Fs[i], poseAt(i / STEPS), undefined, inf); for (const b of ex.props.filter((p) => p.part === "dumbbell")) for (const q of b.pts) if (windingNumber(P, at(Fs[i], [q[0], q[1], q[2], q[3]], b.side)) >= 0.5) n++; return n; }, 0);
    ok(inside === 0, "the floor press: the dumbbells stay out of his body at every moment", `${inside} of their points inside him, at ${MOM.length} moments`);
    // feel: "Feel it in your chest, the fronts of your shoulders and the backs of your arms": the chest and triceps lengthen
    // going down and the close view names them; the front of the shoulder (a helper) is not drawn
    const lens = Object.fromEntries(["pecClav", "pecStern", "tricepsLong", "tricepsLat", "tricepsMed", "frontdelt"].map((k) => [k, [muscleLength(bot, k), muscleLength(top, k)]]));
    const V = ex.view, { OPTIONS: OPT } = await import("./sheet.mjs"), { TRUNK: TR } = await import("./teach.mjs"), cutParts = new Set([...TR, ...(OPT[V.look].cutParts || []), ...V.cut.parts]);
    const cl = prepareTeach({ ...ex, loop: "still", figure: { ...ex.figure, sides: ["R"] } }, { W: 300, H: 280, k: 1, option: Object.keys(TEACH)[0], shape: OPT[V.look].shape, names: LIBQ.MUSCLES, rep: { ...V.close, fit: V.close.fit || {}, path: false } });
    cl.cutParts = cutParts;
    const labels = stillLabels(cl), named = labels.map((l) => l.text);
    ok(named.includes("Chest") && named.includes("Triceps") && ["pecClav", "pecStern", "tricepsLat", "tricepsMed"].every((k) => lens[k][0] > lens[k][1]), `${says(T.feel[0])}: the chest and the triceps lengthen going down and the close view names them`,
      `${named.join(", ")}; longer at the bottom by ${Object.entries(lens).map(([k, [b, t]]) => `${k} ${(b - t).toFixed(1)}`).join(", ")} cm`);
    stands(false, `${says(T.feel[0])}: "the fronts of your shoulders"`, `the front deltoid (a helper, library.js) works (${(lens.frontdelt[0] - lens.frontdelt[1]).toFixed(1)} cm longer at the bottom) but, as every exercise's helpers, is not drawn in the close view`);
    // the names' dots on the muscles' green, the arm's skin over the triceps opened as the player opens it (view.cut.parts)
    const ARMSET = new Set(["humerusR", "forearmR", "handR", "humerusL", "forearmL", "handL"].filter((p) => !cutParts.has(p))), dots = labels.map((l) => {
      const posed = cl.frame(0.5).muscles.posed, own = new Set(posed.map((p, i) => (p.entry.group === l.group && p.entry.role === "active" && p.entry.side === "R" ? i : -1)).filter((i) => i >= 0));
      return [l.text, Math.min(...[0, 0.5, 1].map((u) => { const m = coverMap(cl, l.C, u, cl.W, cl.H, ARMSET), P = m.ps[l.pi].P; return greenAround(m, own, l.C.to([P[3 * l.v], P[3 * l.v + 1], P[3 * l.v + 2]]), LABEL_R); }))]; });
    ok(dots.every(([, f]) => f >= LABEL_FILL), "the floor press's close rep: each name's dot sits on its muscle's solid green", dots.map(([t, f]) => `${t} ${(f * 100).toFixed(0)}%`).join(", ") + ` of a ${LABEL_R} px disc at the least (limit ${LABEL_FILL * 100}%), at the top, mid-rep and at the bottom; the upper arm's skin opened (view.cut.parts ${V.cut.parts.join(", ")})`);
    const said = new Set(); for (let t = 0; t < teachLength(cl.ex); t += 0.05) said.add(captionOf(cl.ex, teachAt(cl, t), T));
    const all = [...T.setup, ...T.move].map(line);
    ok(all.every((x) => said.has(x)), "the floor press's loop says every set-up and move line in turn, under the picture", `${all.filter((x) => said.has(x)).length} of ${all.length}${all.filter((x) => !said.has(x)).map((x) => `; missing "${x}"`).join("")}`);
    const reps = new Set(); for (let t = 0; t < teachLength(cl.ex); t += 0.05) { const m = teachAt(cl, t); if (m.shot === "rep") reps.add(m.rep); }
    ok(reps.size === STILL.reps, "the floor press's loop counts its reps", [...reps].map((r) => `Rep ${r}`).join(", "));
    // on screen, at the player's two sizes, with Now's posed skin: the set-up from its camera (all of him, large; both
    // dumbbells drawn over the shoulders); the move to B; each main muscle's share of the close panel
    {
      const { prepareTeachPerson } = await import("./sheet.mjs"), exS = { ...ex, loop: "still" };
      for (const [W, H] of [[450, 280], [393, 221]]) {
        const w0 = Math.round(W * V.split), sc = prepareTeachPerson(null, V.look, exS, { W, H, k: 1, option: "raised", names: LIBQ.MUSCLES, rep: { ...V.whole, w: w0 }, setup: V.setup });
        const C = teachAt(sc, 1).at.C, q = (p) => C.to(p), box = [1e9, 1e9, -1e9, -1e9];
        for (let v = 0; v < M.N; v++) { const z = q([P0[3 * v], P0[3 * v + 1], P0[3 * v + 2]]); box[0] = Math.min(box[0], z[0]); box[1] = Math.min(box[1], z[1]); box[2] = Math.max(box[2], z[0]); box[3] = Math.max(box[3], z[1]); }
        const fill = Math.max((box[2] - box[0]) / W, (box[3] - box[1]) / H), inPanel = box[0] >= 0 && box[1] >= 0 && box[2] <= W && box[3] <= H;
        const bl = SIDES.map((s) => { const bb = ex.props.filter((b) => b.part === "dumbbell" && b.side === s).flatMap((b) => b.pts.map((p) => q(at(top, [p[0], p[1], p[2], p[3]], s)))), xs = bb.map((p) => p[0]), ys = bb.map((p) => p[1]); return Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)); });
        ok(fill >= 0.75 && inPanel && bl.every((b) => b >= 12), `the floor press's set-up, ${W}x${H}: he lies large in the panel, both dumbbells drawn over his shoulders`,
          `${(fill * 100).toFixed(0)}% of the panel across or down (limit 75% [m]), all of him in it; the dumbbells ${bl.map((b) => b.toFixed(0)).join(" and ")} px long (limit 12 [m])`);
        stillMove("the floor press", sc, exS, W, H, w0, P0, M, skinAt);
        const wc = W - w0, cs = prepareTeach({ ...ex, loop: "still", figure: { ...ex.figure, sides: ["R"] } }, { W: wc, H, k: 1, option: Object.keys(TEACH)[0], shape: OPT[V.look].shape, rep: { ...V.close, fit: V.close.fit || {}, path: false } });
        cs.cutParts = cutParts;
        // (each main muscle at least 0.5% of the panel [m]: the owner turned down the tight view that filled it, 2026-12-03,
        // "the chest is too zoomed in"; what the pulled-back view must show is asserted below)
        const Cc = teachAt(cs, setupLength(exS) + STILL.turn + 0.5).at.C, SHARE = 0.005;
        const fills = [1, 0.5, 0].map((u) => windowShown(cs, Cc, u, wc, H, { mask: true, groups: true }).by), least = Object.fromEntries(ex.muscles.main.map((g) => [g, Math.min(...fills.map((b) => (b[g] || 0) / (wc * H)))]));
        ok(Object.values(least).every((f) => f >= SHARE), `the floor press's close view, ${W}x${H}: each main muscle shows through its window`,
          ex.muscles.main.map((g) => `${g} ${fills.map((b) => (((b[g] || 0) / (wc * H)) * 100).toFixed(1)).join("/")}%`).join(", ") + ` of the ${wc}x${H} close panel top/mid-rep/bottom (limit ${SHARE * 100}% [m]); windows on the trunk and the upper arm (view.cut.parts)`);
      }
    }
    // the close view the owner asked for (2026-12-03: "the chest is too zoomed in"): at his two sizes, at every moment of
    // the rep, his chin, both shoulder tips, the pressing hand and its dumbbell in the picture; the chest seen from above
    // (at least as large as straight from above); the chest and the triceps never over each other on screen; each name's
    // line short and crossing no other named muscle
    {
      const { camera } = await import("./engine.mjs"), { stillLabelsAt } = await import("./teach.mjs"), LIM = { overlap: 0.03, line: 0.4 };
      for (const [W, H] of [[450, 280], [565, 520]]) {
        const wc = W - Math.round(W * V.split), cs = prepareTeach({ ...ex, loop: "still", figure: { ...ex.figure, sides: ["R"] } }, { W: wc, H, k: 1, option: Object.keys(TEACH)[0], shape: OPT[V.look].shape, names: LIBQ.MUSCLES, rep: { ...V.close, fit: V.close.fit || {}, path: false } });
        cs.cutParts = cutParts;
        const f = cs.repF, C = camera(f.cam, f.fit.scale, f.fit.ox, f.fit.oy), Cup = camera({ yaw: f.cam.yaw, pitch: 90 }, f.fit.scale), out = new Set();
        let overlap = 0, seen = Infinity, up = 0;
        // a group's outline on screen (its active right-side muscles), as cells of 1 px: with C on the panel; with another
        // camera, moved so its outline starts at the grid's corner (its area, not its place, is compared)
        const silhouette = (Cx, mm, group, fixed) => {
          const tris = [], P = (a) => Cx.to([mm.vb[10 * a], mm.vb[10 * a + 1], mm.vb[10 * a + 2]]);
          for (const m of mm.list) if (m.role === "active" && m.group === group && (!m.side || m.side === "R")) for (let t = m.first / 4, e = t + m.count; t < e; t += 3) tris.push([P(mm.ib[t]), P(mm.ib[t + 1]), P(mm.ib[t + 2])]);
          let dx = 0, dy = 0, gw = wc, gh = H;
          if (!fixed) { const xs = tris.flat().map((q) => q[0]), ys = tris.flat().map((q) => q[1]); dx = -Math.floor(Math.min(...xs)); dy = -Math.floor(Math.min(...ys)); gw = Math.ceil(Math.max(...xs)) + dx + 1; gh = Math.ceil(Math.max(...ys)) + dy + 1; }
          const M = new Uint8Array(gw * gh); let n = 0;
          for (const [A0, B0, Q0] of tris) {
            const A = [A0[0] + dx, A0[1] + dy], B = [B0[0] + dx, B0[1] + dy], Q = [Q0[0] + dx, Q0[1] + dy], d = (B[1] - Q[1]) * (A[0] - Q[0]) + (Q[0] - B[0]) * (A[1] - Q[1]); if (!d) continue;
            for (let y = Math.max(0, Math.floor(Math.min(A[1], B[1], Q[1]))); y <= Math.min(gh - 1, Math.ceil(Math.max(A[1], B[1], Q[1]))); y++) for (let x = Math.max(0, Math.floor(Math.min(A[0], B[0], Q[0]))); x <= Math.min(gw - 1, Math.ceil(Math.max(A[0], B[0], Q[0]))); x++) {
              const px = x + 0.5, py = y + 0.5, l1 = ((B[1] - Q[1]) * (px - Q[0]) + (Q[0] - B[0]) * (py - Q[1])) / d, l2 = ((Q[1] - A[1]) * (px - Q[0]) + (A[0] - Q[0]) * (py - Q[1])) / d;
              if (l1 >= 0 && l2 >= 0 && l1 + l2 <= 1 && !M[y * gw + x]) { M[y * gw + x] = 1; n++; } } }
          return { M, n }; };
        for (let i = 0; i <= 12; i++) {
          const u = i / 12, F = solve(ex.pose(u)), pts = [["the top of his head", at(F, LANDMARK.vertex, "R")], ["his chin", at(F, LANDMARK.chin, "R")], ["his right shoulder tip", at(F, LANDMARK.acromion, "R")], ["his left shoulder tip", at(F, LANDMARK.acromion, "L")], ["his right hand", at(F, LANDMARK.grip, "R")],
            ...ex.props.filter((b) => b.part === "dumbbell" && b.side === "R").flatMap((b) => b.pts.map((p) => ["the right dumbbell", at(F, [p[0], p[1], p[2], p[3]], "R")]))];
          for (const [what, p] of pts) { const q = C.to(p); if (q[0] < 0 || q[1] < 0 || q[0] > wc || q[1] > H) out.add(what); }
          const mm = cs.frame(u).muscles, ch = silhouette(C, mm, "chest", true), tr = silhouette(C, mm, "triceps", true);
          let both = 0; for (let k = 0; k < ch.M.length; k++) both += ch.M[k] & tr.M[k];
          overlap = Math.max(overlap, both / Math.min(ch.n, tr.n)); seen = Math.min(seen, silhouette(C, mm, "chest").n / silhouette(Cup, mm, "chest").n);
        }
        ok(!out.size, `the floor press's close view, ${W}x${H}: his head, both shoulders and the pressing hand with its dumbbell are in the picture at every moment`, out.size ? `out: ${[...out].join(", ")}` : `all in, at 13 moments of the rep (yaw ${V.close.yaw}, pitch ${V.close.pitch}, fitted to ${V.close.fit.pts.join(", ")} and the dumbbells)`);
        ok(seen >= 1 && overlap <= LIM.overlap, `the floor press's close view, ${W}x${H}: the chest reads as a chest, from above, and the triceps are never over it on screen`,
          `the chest's outline ${(seen * 100).toFixed(0)}% of its size seen straight from above at the least (limit 100% [m]); the chest's and the triceps' outlines overlap by ${(overlap * 100).toFixed(1)}% of the smaller at the most (limit ${LIM.overlap * 100}% [m]), over 13 moments`);
        const labels = stillLabels(cs), lines = [];
        for (const u of [0, 0.5, 1]) { const m = coverMap(cs, C, u, wc, H), posed = cs.frame(u).muscles.posed;
          for (const l of stillLabelsAt(cs, { u })) {
            const g = labels.find((x) => x.text === l.text).group, others = new Set(posed.map((p, i) => (p.entry.role === "active" && p.entry.group !== g && ex.muscles.main.includes(p.entry.group) ? i : -1)).filter((i) => i >= 0));
            const [x0, y0, x1, y1] = l.box, ax = l.to[0] < x0 ? x0 : l.to[0] > x1 ? x1 : (x0 + x1) / 2, ay = l.to[0] < x0 || l.to[0] > x1 ? (y0 + y1) / 2 : l.to[1] < y0 ? y0 : y1, len = Math.hypot(l.to[0] - ax, l.to[1] - ay), n = Math.ceil(len / m.CELL);
            let cross = 0; for (let i = 0; i < n - 2; i++) { const k = Math.floor((ay + (l.to[1] - ay) * i / n) / m.CELL) * m.gw + Math.floor((ax + (l.to[0] - ax) * i / n) / m.CELL); if (others.has(m.owner[k])) cross++; }
            lines.push({ text: l.text, u, len, cross }); } }
        const named = new Set(lines.map((l) => l.text));
        ok(named.has("Chest") && named.has("Triceps") && lines.every((l) => l.len <= LIM.line * wc && l.cross === 0), `the floor press's close view, ${W}x${H}: each name's line is short and crosses no other named muscle`,
          lines.map((l) => `${l.text} ${l.len.toFixed(0)} px${l.cross ? ` crossing ${l.cross} cells` : ""}`).join(", ") + ` at the bottom, half-way and the top (limit ${LIM.line * 100}% of the ${wc} px panel [m], no cell of the other muscle)`);
      }
    }
    note(`not stated, my own [m]: the knees ${FLOOR_PRESS.knee}; the elbow ${FLOOR_PRESS.topBend} at the top; the pause at the bottom ${ex.tempo.bottom} s; the cameras; the close view from his head's side and his right, from above (yaw ${V.close.yaw}, pitch ${V.close.pitch}; the owner's ask, 2026-12-03, index.html #options-floorpress option A)`);
  }

  // Batch 1: the couch stretch's text, line by line, read from its pose (a hold: u 0 is the set-up, 0.5 the tuck, 1 the
  // hold; exercises.mjs COUCH). The knee, the foot and the hands read on Now's own posed skin. Limits marked [m] are mine.
  {
    console.log("\nThe couch stretch's text, read from its pose");
    const ex = EXERCISES.find((e) => e.id === "couch"), LIBQ = (() => { const box = {}; runInNewContext(readFileSync(new URL("../../library.js", import.meta.url), "utf8") + "\n;this.EX = EX; this.MUSCLES = MUSCLES;", box); return box; })(), T = LIBQ.EX.couch;
    const line = (x) => (Array.isArray(x) ? x[0] : x), says = (x) => `"${line(x)}"`, D = 180 / Math.PI;
    const fr = frameOf("fittedLean"), poseAt = (u) => ({ ...ex.pose(u), frame: fr }), Fs = []; for (let i = 0; i <= STEPS; i++) Fs.push(solve(poseAt(i / STEPS)));
    const set = Fs[0], mid = Fs[STEPS / 2], hold = Fs[STEPS], L = (F, n, s) => at(F, LANDMARK[n], s), S = ex.couch, PD = ex.cushion, C = (await import("./exercises.mjs")).COUCH;
    const { unpackMesh } = await import("./person.mjs"), { BODY_MESH } = await import("./body.mjs"), { PERSON_BODY } = await import("./person-body-fittedLean.mjs");
    const M = unpackMesh(PERSON_BODY.body), inf = shapeInfluences("fittedLean"), segOf = (v) => BODY_MESH.influences[M.INF[4 * v]], skin = new Map();
    const skinAt = (i) => skin.get(i) || skin.set(i, poseBody(Fs[i], poseAt(i / STEPS), undefined, inf, { mesh: M })).get(i);
    // the lowest skin of the given segments over a box's top (x, z inside it), against that top
    const restOn = (i, re, x, z, y) => { const P = skinAt(i); let lo = Infinity; for (let v = 0; v < M.N; v++) { if (!re.test(segOf(v))) continue; const px = P[3 * v], pz = P[3 * v + 2]; if (px >= x[0] && px <= x[1] && pz >= z[0] && pz <= z[1]) lo = Math.min(lo, P[3 * v + 1]); } return lo - y; };
    const MOM = [0, STEPS / 2, STEPS];
    // set-up 1: "Rest the top of one foot on the couch or wall behind you": the back foot's top (midfoot and ball) on the
    // seat, the foot behind the hips, through the whole move; on the skin, the foot's lowest point over the seat on it
    const footY = Fs.flatMap((F) => ["instep", "ballTop"].map((n) => L(F, n, "R")[1] - S.seat - C.skin.foot)), seatX = [S.edge - S.depth, S.edge];
    const footX = L(set, "instep", "R")[0], behind = set.P.femurR[0] - footX, fSkin = MOM.map((i) => restOn(i, /^footR/, seatX, S.z, S.seat));
    ok(Math.max(...footY.map(Math.abs)) <= 0.05 && footX >= seatX[0] && footX <= seatX[1] && behind >= 20 && fSkin.every((g) => g >= -1.5 && g <= 0.5),
      `${says(T.setup[0])}: the top of the back foot rests on the couch's seat behind him, set-up to hold`,
      `the midfoot's and the ball's landmarks ${Math.max(...footY.map(Math.abs)).toFixed(2)} cm off ${C.skin.foot} cm above the ${S.seat} cm seat at most (limit 0.05: the shoe's top on the seat, COUCH.skin); the foot ${behind.toFixed(0)} cm behind the hip joint (at least 20 [m]), ${(S.edge - footX).toFixed(0)} cm in from the seat's edge; the foot's skin ${fSkin.map((g) => g.toFixed(1)).join(", ")} cm from the seat at the set-up, the tuck and the hold (limit -1.5, pressing it, to +0.5 [m])`);
    // set-up 2: "Lower that knee onto a cushion": the skin over the back knee on the cushion's top, the knee joint over the cushion
    const kSkin = MOM.map((i) => restOn(i, /^(tibia|femur|patella)R/, [PD.lo[0], PD.hi[0]], [PD.lo[2], PD.hi[2]], C.cushion)), kf = L(set, "kneeFront", "R");
    const onPad = kf[0] >= PD.lo[0] && kf[0] <= PD.hi[0] && kf[2] >= PD.lo[2] && kf[2] <= PD.hi[2];
    ok(onPad && kSkin.every((g) => g >= -1.5 && g <= 0.5) && Math.max(...Fs.map((F) => Math.abs(L(F, "kneeFront", "R")[1] - C.cushion - C.skin.knee))) <= 0.05,
      `${says(T.setup[1])}: the back knee rests on the cushion, set-up to hold`, `the skin under the knee ${kSkin.map((g) => g.toFixed(1)).join(", ")} cm from the cushion's top (limit -1.5, pressing it, to +0.5 [m]); the cushion ${C.cushion} cm thick [m], the knee ${(kf[0] - PD.lo[0]).toFixed(0)} cm from its back edge`);
    // set-up 3: "Step the other foot forward so its knee is over the ankle": the front knee joint plumb over the ankle, the
    // shin upright, the foot flat, through the move
    const over = Fs.map((F) => F.P.tibiaL[0] - F.P.footL[0]), shinL = Math.max(...Fs.map((F) => Math.abs(Math.atan2(F.P.tibiaL[0] - F.P.footL[0], F.P.tibiaL[1] - F.P.footL[1]) * D))), sideL = Math.max(...Fs.map((F) => deg(sub(F.P.tibiaL, F.P.footL), [0, 1, 0]))), flatL = Math.max(...Fs.flatMap((F) => ["heel", "ballIn", "ballOut"].map((n) => Math.abs(L(F, n, "L")[1]))));
    ok(Math.max(...over.map(Math.abs)) <= 2 && shinL <= 5 && flatL <= 1 && set.P.footL[0] - set.P.femurR[0] >= 30, `${says(T.setup[2])}: the front knee plumb over its ankle, the shin upright, the foot flat and well forward`,
      `knee over ankle within ${Math.max(...over.map(Math.abs)).toFixed(2)} cm (limit 2 [m]); the shin ${shinL.toFixed(1)} degrees from vertical seen from the side (limit 5 [m]; ${sideL.toFixed(1)} in all, the knee a little out over the turned-out foot); the foot ${flatL.toFixed(2)} cm off the floor at most (limit 1); the ankle ${(set.P.footL[0] - set.P.femurR[0]).toFixed(0)} cm in front of the back hip (at least 30 [m])`);
    // set-up 4: "Rest your hands on your front thigh, a chair or the floor": each hand's skin meets the front thigh's skin
    // (the nearest of their vertices)
    const palmGap = (i, s) => { const P = skinAt(i), th = [], re = new RegExp("^hand" + s); for (let v = 0; v < M.N; v++) if (/^femurL/.test(segOf(v))) th.push(v); let g = Infinity; for (let v = 0; v < M.N; v++) if (re.test(segOf(v))) for (const w of th) g = Math.min(g, Math.hypot(P[3 * v] - P[3 * w], P[3 * v + 1] - P[3 * w + 1], P[3 * v + 2] - P[3 * w + 2])); return g; };
    const palms = MOM.flatMap((i) => ["R", "L"].map((s) => palmGap(i, s)));
    ok(Math.max(...palms) <= 1, `${says(T.setup[3])}: both hands rest on the front thigh, set-up to hold (the first of the line's three choices)`, `each hand's skin ${Math.min(...palms).toFixed(2)}-${Math.max(...palms).toFixed(2)} cm from the thigh's skin (limit 1 [m]: nearest vertices, about a centimetre apart on this mesh)`);
    // move 1: "Tuck your tailbone slightly under": from the set-up to the tuck the pelvis tips back a little and the lower
    // back bends forward with it, the ribcage held; the back never arched at any moment
    const a = Fs.map((F) => angles(F, "R")), lum = a.map((x) => x.trunk - x.lean), tipped = a[0].lean - a[STEPS / 2].lean;
    ok(tipped >= 5 && tipped <= 15 && Math.min(...lum) >= -0.5 && Math.abs(a[0].trunk - a[STEPS / 2].trunk) <= 1, `${says(T.move[0])}: the pelvis tips back a little, the lower back rounding with it, never arched`,
      `the pelvis ${tipped.toFixed(1)} degrees further back at the tuck (limits 5-15 [m]: "slightly"); ribcage against pelvis ${Math.min(...lum).toFixed(1)} to ${Math.max(...lum).toFixed(1)} degrees forward (never arched: limit -0.5); the ribcage ${a[0].trunk.toFixed(1)} then ${a[STEPS / 2].trunk.toFixed(1)} from upright`);
    // move 2: "Rise only as far as you can keep it tucked": from the tuck to the hold the trunk rises, the tuck kept all
    // the way, the back hip opening
    let rising = true; for (let i = STEPS / 2 + 1; i <= STEPS; i++) if (a[i].trunk > a[i - 1].trunk + 1e-6) rising = false;
    const kept = Math.min(...lum.slice(STEPS / 2));
    ok(rising && a[STEPS / 2].trunk - a[STEPS].trunk >= 8 && kept >= C.tuck - 0.5 && -a[STEPS].hip.flex > -a[STEPS / 2].hip.flex, `${says(T.move[1])}: the trunk rises with the tuck kept, the back hip opening`,
      `the ribcage from ${a[STEPS / 2].trunk.toFixed(1)} to ${a[STEPS].trunk.toFixed(1)} degrees from upright (at least 8 [m]), still ${a[STEPS].trunk.toFixed(0)} forward; the lower back ${kept.toFixed(1)} degrees rounded at the least (the tuck ${C.tuck}); the back hip from ${(-a[STEPS / 2].hip.flex).toFixed(1)} to ${(-a[STEPS].hip.flex).toFixed(1)} degrees extended`);
    note(`not shown: "breathe slowly, and let the stretch ease a little on each breath out" (breathing; the hold is held still, ${ex.view.hold.hold} s)`);
    // feel: "Feel it at the front of the hip and thigh of your back leg": the rectus femoris, iliacus and psoas of the back
    // leg longer at the hold than at the set-up and than standing; the close view names the quads and the hip flexors
    const stand = solve({ pelvis: { x: 0, y: 0 } }), keys = ["rectfem", "iliacus", "psoas"], lens = keys.map((k) => [k, muscleLength(set, k, "R"), muscleLength(hold, k, "R"), muscleLength(stand, k, "R")]);
    const V = ex.view, cl = prepareTeach({ ...ex, loop: "hold", figure: { ...ex.figure, sides: ["R"] } }, { W: 300, H: 280, k: 1, option: Object.keys(TEACH)[0], names: LIBQ.MUSCLES, rep: { ...V.close, fit: V.close.fit || {}, path: false } });
    const named = stillLabels(cl).map((l) => l.text);
    ok(lens.every(([, s0, s1, st]) => s1 > s0 && s1 > st) && ["Quads", "Hip flexors"].every((g) => named.includes(g)), `${says(T.feel[0])}: the back leg's rectus femoris, iliacus and psoas lengthen, and the close view names the quads and the hip flexors`,
      `${lens.map(([k, s0, s1, st]) => `${k} ${s0.toFixed(1)} → ${s1.toFixed(1)} cm (standing ${st.toFixed(1)})`).join("; ")}; named: ${named.join(", ")}`);
    const dots = stillLabels(cl).map((l) => {
      const posed = cl.frame(1).muscles.posed, own = new Set(posed.map((p, i) => (p.entry.group === l.group && p.entry.role !== "bone" && p.entry.side === "R" ? i : -1)).filter((i) => i >= 0));
      const m = coverMap(cl, l.C, 1, cl.W, cl.H), P = m.ps[l.pi].P; return [l.text, greenAround(m, own, l.C.to([P[3 * l.v], P[3 * l.v + 1], P[3 * l.v + 2]]), LABEL_R)]; });
    ok(dots.every(([, f]) => f >= LABEL_FILL), "the couch stretch's close view: each name's dot sits on its muscle's solid colour at the hold", dots.map(([t, f]) => `${t} ${(f * 100).toFixed(0)}%`).join(", ") + ` of a ${LABEL_R} px disc (limit ${LABEL_FILL * 100}%)`);
    // watch: "Arching your lower back to sit upright" ("stay lower, with your hands on your thigh or a chair"): never arched
    // (above), still leaning forward at the hold, the hands still on the thigh (above)
    ok(Math.min(...lum) >= -0.5 && a[STEPS].trunk >= 15, `${says(T.watch[0])} ("${T.watch[0][1]}"): the lower back never arches; at the hold he stays leaning forward, his hands on his thigh`,
      `ribcage against pelvis ${Math.min(...lum).toFixed(1)} degrees at the least; the ribcage ${a[STEPS].trunk.toFixed(0)} degrees forward at the hold (at least 15 [m]); the palms within ${Math.max(...palms).toFixed(1)} cm of the thigh`);
    note(`not shown: "${T.key}" (a contraction, not a position: the Focus line under the picture says it)`);
    // stop: "If your kneecap hurts, add more padding…": the cushion is there under the knee (above), drawn
    ok(ex.props.some((p) => p.part === "cushion") && C.cushion >= 5, `"${T.stop}": the cushion under the back knee is drawn`, `${C.cushion} cm thick [m]`);
    // the loop: the set-up's lines in turn, the tuck, the rise, the hold, the side change, in the coach's own words
    const said = new Set(); for (let t = 0; t < teachLength(cl.ex); t += 0.05) said.add(captionOf(cl.ex, teachAt(cl, t), T));
    const all = [...T.setup, ...T.move].map(line);
    ok(all.every((x) => said.has(x)) && said.has("Switch sides.") && said.has("Second side."), "the couch stretch's loop says every set-up and move line in turn, then the side change, under the picture",
      `${all.filter((x) => said.has(x)).length} of ${all.length}${all.filter((x) => !said.has(x)).map((x) => `; missing "${x}"`).join("")}; ${["Switch sides.", "Second side."].filter((x) => said.has(x)).join(" ")}`);
    const ph = []; let mir = new Set(); for (let t = 0; t < teachLength(cl.ex); t += 0.05) { const m = teachAt(cl, t); if (ph[ph.length - 1] !== m.shot) ph.push(m.shot); mir.add(m.mirror); }
    const us = []; for (let t = 0; t < teachLength(cl.ex); t += 0.05) { const m = teachAt(cl, t); if (m.shot === "hold") us.push(m.u); }
    ok(ph.join(" ") === "setup turn tuck rise hold out swap second" && mir.size === 2 && us.every((u) => u === 1), "the couch stretch's loop: no rep; getting into position, the tuck, the rise, the hold held still, then the side change (the picture mirrored: the other leg back)",
      `${ph.join(" → ")}; held at the hold for ${(us.length * 0.05).toFixed(1)} s`);
    // on screen, at the player's two sizes, with Now's posed skin: the set-up from its camera (all of him, the foot on the
    // seat, the knee on the cushion, the front shin upright); in B the tuck and rise read (the trunk rising on screen)
    {
      const { prepareTeachPerson } = await import("./sheet.mjs"), exS = { ...ex, loop: "hold" }, P0 = skinAt(0);
      for (const [W, H] of [[450, 280], [393, 221]]) {
        const w0 = Math.round(W * V.split), sc = prepareTeachPerson(null, V.look, exS, { W, H, k: 1, option: "raised", names: LIBQ.MUSCLES, rep: { ...V.whole, w: w0 }, setup: V.setup });
        const Cs = teachAt(sc, 1).at.C, q = (p) => Cs.to(p), box = [1e9, 1e9, -1e9, -1e9];
        for (let v = 0; v < M.N; v++) { const z = q([P0[3 * v], P0[3 * v + 1], P0[3 * v + 2]]); box[0] = Math.min(box[0], z[0]); box[1] = Math.min(box[1], z[1]); box[2] = Math.max(box[2], z[0]); box[3] = Math.max(box[3], z[1]); }
        const tall = (box[3] - box[1]) / H, inPanel = box[0] >= 0 && box[1] >= 0 && box[2] <= W && box[3] <= H;
        const inside = (p) => p[0] >= 0 && p[0] <= W && p[1] >= 0 && p[1] <= H, foot = q(L(set, "instep", "R")), knee = q(L(set, "kneeFront", "R"));
        const padC = [[PD.lo[0], C.cushion, PD.lo[2]], [PD.hi[0], C.cushion, PD.lo[2]], [PD.hi[0], C.cushion, PD.hi[2]], [PD.lo[0], C.cushion, PD.hi[2]]].map(q);
        const padW = Math.max(...padC.map((p) => p[0])) - Math.min(...padC.map((p) => p[0])), shinS = (Math.atan2(Math.abs(q(set.P.tibiaL)[0] - q(set.P.footL)[0]), Math.abs(q(set.P.tibiaL)[1] - q(set.P.footL)[1])) * D);
        ok(tall >= 0.6 && inPanel && inside(foot) && inside(knee) && padC.every(inside) && padW >= 25 && shinS <= 10,
          `the couch stretch's set-up, ${W}x${H}: all of him large in the panel, the foot on the seat, the knee on the cushion and the front shin upright in view (${T.setup.slice(0, 3).map(says).join(", ")})`,
          `${(tall * 100).toFixed(0)}% of the panel's height (limit 60% [m]: he kneels), all of him in it; the foot's top at ${foot.map((v) => v.toFixed(0)).join(",")} px, the knee at ${knee.map((v) => v.toFixed(0)).join(",")}; the cushion ${padW.toFixed(0)} px across (limit 25 [m]), in the panel; the front shin ${shinS.toFixed(1)} degrees from upright on screen (limit 10 [m])`);
        // in B: the trunk rising on screen from the tuck to the hold, the whole man within his share on the left
        const ang = (Cx, F) => { const A = Cx.to(F.P.humerusR), B2 = Cx.to(F.P.femurR); return Math.atan2(Math.abs(A[0] - B2[0]), Math.abs(A[1] - B2[1])) * D; };
        const hx = (() => { for (let t = 0; t < teachLength(exS); t += 0.05) if (teachAt(sc, t).shot === "hold") return t + 0.5; })(), CB = teachAt(sc, hx).at.C, tuckS = ang(CB, mid), holdS = ang(CB, hold);
        let right = 0; for (const i of MOM) { const P = skinAt(i); for (let v = 0; v < M.N; v += 7) right = Math.max(right, CB.to([P[3 * v], P[3 * v + 1], P[3 * v + 2]])[0]); }
        ok(tuckS - holdS >= 6 && right <= w0 + 1, `the couch stretch in B, ${W}x${H}: the rise reads on screen (${says(T.move[1])}), the whole man in his share on the left`,
          `the trunk ${tuckS.toFixed(0)} degrees from upright on screen at the tuck, ${holdS.toFixed(0)} at the hold (at least 6 less [m]); his right edge at ${right.toFixed(0)} px of ${w0}`);
        // the close view shows only once the whole man is inside his third, on the way in and out (it would veil him)
        let veiled = 0; for (let t = 0; t < teachLength(exS); t += 0.02) { const m = teachAt(sc, t); if (m.reveal <= 0) continue; const Ct = m.at.C, P = skinAt(Math.round(m.u * STEPS)); for (let v = 0; v < M.N; v += 7) if (Ct.to([P[3 * v], P[3 * v + 1], P[3 * v + 2]])[0] > w0 + 1) { veiled++; break; } }
        ok(veiled === 0, `the couch stretch's move, ${W}x${H}: the close view shows only once the whole man is inside his third`, `${veiled} moments veiled`);
      }
    }
    note(`the back leg: knee ${angles(set, "R").knee.toFixed(0)} degrees (the deepest bend of the week, on the cushion), ankle pointed ${(-angles(set, "R").ankle).toFixed(0)}, hip ${(-a[STEPS].hip.flex).toFixed(0)} extended at the hold; the front hip ${angles(hold, "L").hip.flex.toFixed(0)}, knee ${angles(hold, "L").knee.toFixed(0)}`);
    note(`not stated, my own [m]: the seat ${C.seat} cm, the cushion ${C.cushion} cm, the back knee ${C.knee}, the trunk ${C.lean[0]} then ${C.lean[1]} degrees forward, the tuck ${C.tuck}, the hands ${C.hands.join(" and ")} cm up the thigh from the knee`);
  }

  console.log("\nStage 5: the loop that teaches it");
  const PANELS = { landscape: [450, 280], portrait: [402, 226] };
  const T = ex.tempo, rep = T.lower + T.bottom + T.lift + T.top, Ltot = teachLength(ex);
  for (const [size, [W, H]] of Object.entries(PANELS)) for (const option of Object.keys(TEACH)) {
    const sc = prepareTeach(ex, { W, H, k: 1, option, names: null }), name = `${TEACH[option].label}, ${size}`;
    const ms = []; for (let t = 0; t < Ltot; t += 0.005) ms.push(teachAt(sc, t));
    // the shots in order, once each: set-up, (turn), rep, in, close, out
    const order = ms.map((m) => m.shot).filter((s, i, a) => i === 0 || s !== a[i - 1]);
    ok(order.join(" ") === "setup turn rep in close out", `${name}: the loop runs set-up, rep, close-up, and back out, once each`, order.join(" → "));
    // the set-up holds still with the weight hanging, for a couple of seconds
    const held = ms.filter((m) => m.shot === "setup"), still = held.every((m) => m.u === 0 && m.w === 0);
    ok(still && held.length * 0.005 >= 2, `${name}: the set-up holds still, the weight hanging, for at least 2 s`, `${(held.length * 0.005).toFixed(1)} s`);
    // one rep reads as one rep: the count goes up once per rep, only as the weight leaves the bottom; each rep rises once
    // and comes back; the lowering slower than the lift (the text states no pause at the top, so none is asserted)
    const reps = ms.filter((m) => m.shot === "rep"), counts = [...new Set(reps.map((m) => m.rep))];
    let onePeak = true, pause = Infinity, lower = 0, lift = 0;
    for (const n of counts) {
      const r = reps.filter((m) => m.rep === n), us = r.map((m) => m.u), atTop = r.filter((m) => m.u >= 0.9999).length * 0.005;
      // it leaves the bottom once and reaches the top once
      // (sampled every 5 ms: a sample may fall just after the rep's start, so "at the bottom" is within 0.001 of it)
      let leaves = 0, tops = 0; for (let i = 1; i < us.length; i++) { if (us[i - 1] < 0.001 && us[i] >= 0.001) leaves++; if (us[i - 1] < 0.9999 && us[i] >= 0.9999) tops++; }
      if (leaves !== 1 || tops !== 1 || us[0] >= 0.001 || us[us.length - 1] >= 0.001) { onePeak = false; note(`rep ${n}: leaves ${leaves}, tops ${tops}, starts ${us[0]}, ends ${us[us.length - 1]}`); }
      pause = Math.min(pause, atTop);
      lower += r.filter((m) => m.part === "lower").length; lift += r.filter((m) => m.part === "lift").length;
    }
    ok(counts.join(",") === Array.from({ length: SHOT.reps }, (_, i) => i + 1).join(",") && onePeak, `${name}: each rep is counted once, and in it the weight rises once from the bottom and comes back`, `reps ${counts.join(", ")}`);
    ok(lower > lift, `${name}: ${says(LIB.move[3])}: the weight lowers slower than it rises`, `lowering ${(lower * 0.005).toFixed(1)} s against ${(lift * 0.005).toFixed(1)} s up; at the top ${pause.toFixed(2)} s, the turn from up to down (no pause: the text states none)`);
    // the path, both ends, in the panel through the rep
    let pathOut = -1e9; for (const m of reps) for (const q of m.at.path.map((p) => m.at.C.to(p))) pathOut = Math.max(pathOut, -q[0], -q[1], q[0] - W, q[1] - H);
    ok(pathOut <= -2 && reps.every((m) => m.at.pathAlpha > 0 || m.into < 0.1), `${name}: the dumbbell's path, both ends, is in the panel through the rep`, `${(-pathOut).toFixed(0)} px to spare`);
    // every contact marked in the panel during the set-up, clear of the working-arm line and the closer look at the hand
    const m0 = teachAt(sc, 1.5), chips = chipBoxes(sc, m0), marks = contactMarks(m0.at, sc.contacts0), inset = insetBox(sc);
    const inside = (b) => b[0] >= 0 && b[1] >= 0 && b[2] <= W && b[3] <= H, apart = (a, b) => a[2] <= b[0] || b[2] <= a[0] || a[3] <= b[1] || b[3] <= a[1];
    ok(marks.length === 3 && marks.every((k) => inside(k.box) && apart(k.box, chips.side) && apart(k.box, inset)) && inside(inset) && apart(inset, chips.side), `${name}: the set-up marks the supporting hand, the knee and the floor foot, in the panel, clear of the working-arm line and the closer look at the hand`, marks.map((k) => k.what).join(", "));
    // what the set-up shows, from the depth of everything drawn (the solid body, the weight and the bench, per 2 px cell),
    // with the closer look at the hand counted as covering what is under it: most of the supporting arm, from shoulder to
    // hand, and each contact, not hidden by anything nearer (the knee: a disc round where its joint centre falls on screen)
    const C0 = m0.at.C, inInset = (k, cv) => { const x = (k % cv.gw + 0.5) * cv.CELL, y = (Math.floor(k / cv.gw) + 0.5) * cv.CELL; return x >= inset[0] && x <= inset[2] && y >= inset[1] && y <= inset[3]; };
    const shows = (parts) => { const set = new Set(parts), alone = partCover(sc, C0, 0, W, H, set), all = partCover(sc, C0, 0, W, H); let a = 0, n = 0; for (let k = 0; k < alone.owner.length; k++) if (alone.owner[k]) { a++; if (set.has(all.owner[k]) && !inInset(k, all)) n++; } return a ? n / a : 0; };
    const sArm = shows(["humerus" + other, "forearm" + other, "hand" + other]), sHand = shows(["hand" + other]), sFoot = shows(["foot" + work]);
    const kq = C0.to(solve(ex.pose(0)).P["tibia" + other]), all0 = partCover(sc, C0, 0, W, H);
    let kn = 0, ka = 0; for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) { if (dx * dx + dy * dy > 9) continue; const x = Math.floor(kq[0] / 2) + dx, y = Math.floor(kq[1] / 2) + dy, k = y * all0.gw + x; ka++; if (["femur" + other, "tibia" + other].includes(all0.owner[k]) && !inInset(k, all0)) kn++; }
    ok(sArm >= 0.5 && sHand >= 0.5 && sFoot >= 0.5 && kn / ka >= 0.5, `${name}: at the set-up most of the supporting arm (shoulder to hand) shows, and the hand, the knee and the floor foot each show`, `arm ${(sArm * 100).toFixed(0)}%, hand ${(sHand * 100).toFixed(0)}%, knee ${(100 * kn / ka).toFixed(0)}%, foot ${(sFoot * 100).toFixed(0)}% (limits 50%)`);
    // close in, the working-arm line moves out of the muscle labels' way
    let hit = 0; for (const m of ms.filter((q) => q.w > 0)) { const c = chipBoxes(sc, m); if (c.sideAlpha > 0.01) for (const l of labelsAt(m.at, m.u)) if (!apart(c.side, l.box)) hit++; }
    ok(hit === 0, `${name}: with the camera in, the working-arm line stays clear of the muscle labels`, `${hit} moments overlapping`);
    // the window's edge (the owner's "smooth edges"): traced as the shader cuts it, through the rep's first lift and
    // lowering, and measured as its length against its length smoothed over 6 px. That counts the window's real corners
    // as well as zigzag, and ignores what covers the edge, so it can't prove the edge looks smooth (the stills do that);
    // what it can say is that the edge is one piece and, at every moment, zigzags less than round two's cut did at its best.
    // Round five's body (today's) keeps that check. On the model's body the skin opens only where a working muscle is
    // behind it (gl.mjs, CUT_MASK), so the edge drawn is that contour where there is muscle and the muscle's own outline
    // elsewhere: there the contour may zigzag no more than round two's cut did at its best on the same body, and the
    // opening as drawn (1 px cells, touching at a side or a corner) has no scraps: pieces under 15 px add up to 2 px at
    // most (a pixel of tendon where the two openings meet at the top of the pull, at 450 x 280). Its pieces are counted,
    // not limited: the lats and the upper back may show as two openings with skin between.
    if (TEACH[option].repBody === "cut") {
      const at = [4.5, 5.0, 5.6, 6.5, 7.2];
      const edge = (s, label, model) => {
        const now = at.map((t) => windowOutline(s, t)), was = at.map((t) => windowOutline(s, t, { rough: true }));
        const r = (o) => o.length / o.smoothed, worst = Math.max(...now.map(r)), wasBest = Math.min(...was.map(r));
        const said = `the contour at most ${((worst - 1) * 100).toFixed(1)}% longer than smoothed over 6 px (round two's cut ${((wasBest - 1) * 100).toFixed(1)}-${((Math.max(...was.map(r)) - 1) * 100).toFixed(1)}%)`;
        if (!model) return ok(worst <= wasBest - 0.02 && now.every((o) => o.pieces === 1 && o.scraps === 0), `${label}: the window's edge is one piece and zigzags less than round two's`,
          `${said}, limit 2 points under round two's best; ${now.map((o) => o.pieces).join("/")} pieces, at ${at.join(", ")} s`);
        const drawn = at.map((t) => { const m = teachAt(s, t), g = windowShown(s, m.at.C, m.u, W, H, { grid: true }).win, seen = new Uint8Array(g.length), sizes = [];
          for (let k0 = 0; k0 < g.length; k0++) { if (!g[k0] || seen[k0]) continue; let n = 0; const st = [k0]; seen[k0] = 1;
            while (st.length) { const k = st.pop(); n++; const x = k % W; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const j = k + dy * W + dx; if ((dx || dy) && x + dx >= 0 && x + dx < W && j >= 0 && j < g.length && g[j] && !seen[j]) { seen[j] = 1; st.push(j); } } }
            sizes.push(n); }
          return sizes.sort((a, b) => b - a); });
        ok(worst <= wasBest && drawn.every((z) => z.length && z.filter((n) => n < 15).reduce((a, b) => a + b, 0) <= 2), `${label}: the opening as drawn has no scraps, and its edge where the skin is cut zigzags no more than round two's cut on this body`,
          `${said}; pieces ${drawn.map((z) => z.join("+")).join(" / ")} px, at ${at.join(", ")} s`);
      };
      edge(prepareTeach(ex, { W, H, k: 1, option, names: null, shape: "today", look: null, rep: REP_CAMS.raised, setup: SETUP_CAM }), `${TEACH[option].label} on round five's body, ${size}`, false);
      edge(sc, name, !!sc.bodyLook);
    }
  }
  // The rep's camera (the owner's pick in the fourth round: "Fixed, raised"), measured against the fixed side view of
  // rounds two and three (REP_CAMS.fixed): how much of the window shows (px where the cut skin is the nearest thing
  // drawn; the arm or the weight in front counts as covering it) at the bottom, mid-lift and the top, how far the
  // dumbbell rises on screen and how much of the supporting arm shows. The loop's view shows at least twice the fixed
  // view's window at the top of the pull and no less at the other two moments, with the rise at least 90% of the fixed
  // view's and the supporting arm at least half shown at each. These say how much muscle and path the camera leaves in
  // view, not how the motion looks.
  const MOMENTS = { bottom: 0, "mid-lift": 0.5, top: 1 }, ARM = ["humerus" + other, "forearm" + other, "hand" + other];
  const measure = (sc, W, H) => Object.fromEntries(Object.entries(MOMENTS).map(([when, u]) => {
    const a = moveAt({ ...sc, whole: sc.repAt(u) }, 0, u), ys = a.path.map((p) => a.C.to(p)[1]);
    return [when, { win: windowShown(sc, a.C, u, W, H), rise: Math.max(...ys) - Math.min(...ys), arm: shownShare(sc, a.C, u, W, H, ARM).share }];
  }));
  const said = (o) => `window ${Object.entries(o).map(([w, v]) => `${w} ${v.win} px`).join(", ")}; the dumbbell rises ${Object.values(o).map((v) => v.rise.toFixed(0)).join("/")} px; supporting arm ${Object.values(o).map((v) => (v.arm * 100).toFixed(0) + "%").join("/")}`;
  for (const [size, [W, H]] of Object.entries(PANELS)) for (const option of Object.keys(TEACH)) {
    const name = `${TEACH[option].label}, ${size}`, sc = prepareTeach(ex, { W, H, k: 1, option, names: null });
    const P = measure(sc, W, H), F0 = measure(prepareTeach(ex, { W, H, k: 1, option, names: null, rep: REP_CAMS.fixed }), W, H), whens = Object.keys(MOMENTS);
    note(`${name}: ${said(P)}`); note(`the fixed side view, ${size}: ${said(F0)}`);
    ok(P.top.win >= 2 * F0.top.win && whens.every((w) => P[w].win >= F0[w].win && P[w].rise >= 0.9 * F0[w].rise && P[w].arm >= 0.5),
      `${name}: at the top of the pull at least twice as much of the window shows as in the fixed side view, and no less at the bottom or mid-lift, the dumbbell's rise on screen at least 90% of that view's and the supporting arm at least half shown`,
      `top ${(P.top.win / F0.top.win).toFixed(2)}x, bottom ${(P.bottom.win / F0.bottom.win).toFixed(2)}x, mid-lift ${(P["mid-lift"].win / F0["mid-lift"].win).toFixed(2)}x; rise ${whens.map((w) => ((100 * P[w].rise) / F0[w].rise).toFixed(0) + "%").join("/")}; arm ${whens.map((w) => (P[w].arm * 100).toFixed(0) + "%").join("/")}`);
    // the turn from the set-up's view into the rep's: one move (yaw, pitch, scale and the held point's place on screen
    // each go one way only, no turning back), and nothing leaves the panel during it: the body, the bones, the bench and
    // the weight, and the contact marks while they fade
    const turn = []; for (let t = SHOT.setup; t <= SHOT.setup + SHOT.turn; t += 0.005) { const m = teachAt(sc, t); if (m.shot === "turn") turn.push(m); }
    const oneWay = (vs) => { const d = vs.slice(1).map((v, i) => v - vs[i]).filter((x) => Math.abs(x) > 1e-9); return d.every((x) => x > 0) || d.every((x) => x < 0); };
    const cams = turn.map((m) => m.at), ways = [cams.map((c) => c.cam.yaw), cams.map((c) => c.cam.pitch), cams.map((c) => c.fit.scale), cams.map((c) => c.C.to(sc.repF.anchor)[0]), cams.map((c) => c.C.to(sc.repF.anchor)[1])].map(oneWay);
    let spare = 1e9; for (const m of turn) {
      const b = figureBox(m.at, m.u); spare = Math.min(spare, b[0], b[1], W - b[2], H - b[3]);
      if (m.marks > 0) for (const k of contactMarks(m.at, sc.contacts0)) spare = Math.min(spare, k.box[0], k.box[1], W - k.box[2], H - k.box[3]);
    }
    const a0 = cams[0], a1 = cams[cams.length - 1];
    ok(ways.every(Boolean) && spare >= 0, `${name}: the turn from the set-up into the rep is one move and nothing leaves the panel during it`,
      `${SHOT.turn.toFixed(1)} s, eased; yaw ${a0.cam.yaw.toFixed(0)}° to ${a1.cam.yaw.toFixed(0)}°, pitch ${a0.cam.pitch.toFixed(0)}° to ${a1.cam.pitch.toFixed(0)}°, scale ${(a1.fit.scale / a0.fit.scale).toFixed(2)}x; ${spare.toFixed(0)} px to spare at the tightest`);
  }
  // the rising camera (fourth round; kept in the code, not on the page): its pitch follows the weight, and the picture
  // (the renderer's camera) and the path (the 2D camera) are the same camera at every moment, so the path stays on the weight
  {
    const R = REP_CAMS.rising, sc = prepareTeach(ex, { W: 402, H: 226, k: 1, names: null, rep: R }), g = at(solve(ex.pose(0)), LANDMARK.grip, work);
    let worst = 0, p0 = 1e9, p1 = -1e9;
    for (let t = 4.2; t < 11.8; t += 0.05) {
      const m = teachAt(sc, t); if (m.shot !== "rep") continue;
      const A = m.at, V = A.view3, q = [V[0] * g[0] + V[3] * g[1] + V[6] * g[2], V[1] * g[0] + V[4] * g[1] + V[7] * g[2]], c = A.C.to(g);
      worst = Math.max(worst, Math.hypot(A.fit.ox + A.fit.scale * q[0] - c[0], A.fit.oy - A.fit.scale * q[1] - c[1]));
      p0 = Math.min(p0, A.cam.pitch); p1 = Math.max(p1, A.cam.pitch);
    }
    ok(worst < 0.5 && Math.abs(p0 - R.pitch) < 0.01 && Math.abs(p1 - R.top) < 0.01, `the rising camera (kept, not on the page): it tilts from ${R.pitch}° to ${R.top}° with the weight, and the path is drawn from the same camera as the body`, `${p0.toFixed(1)}° to ${p1.toFixed(1)}°; picture and path ${worst.toFixed(2)} px apart at most`);
  }
}

{
  // Stage 3's body (skin.mjs): MakeHuman's mesh, skinned to our skeleton, stays on it through the rep. These bounds are
  // regression guards set a little above what the fit measured when it was made (design/muscle-visuals.md, stage 3):
  // they catch a fit or a pose that pulls the skin off the bones, not a perfect body. The edge bounds were 7.5x and 0.05x
  // until stage 6 reduced the mesh on another shape; its shorter edges at the armpit and groin measure up to 7.8x and 0.05x.
  // Stage 6 runs the same checks on each body it offers (skin.mjs's shapes); "today" is stage 3's.
  // the woman (2026-12-02, a first look) is measured, not held to the man's limits: her skin is on his skeleton, and these
  // checks fail on her at the shoulder blades in the row, the collarbone's joint (3.4 cm out), bone points through the
  // skin (17.6-17.8%) and one squashed edge (Toned's squat); tools/fit.mjs and the page's #woman-fit report her fit
  for (const shape of SHAPE_NAMES.filter((s) => !s.startsWith("woman"))) {
  const tag = shape === "today" ? "" : ` (stage 6's ${shape} body)`;
  console.log(`\nThe body on the skeleton (stage 3)${tag}`);
  const N = BODY_SIZE.vertices, I = BODY_INDEX, inf = shapeInfluences(shape);
  const bonePoints = (F) => { const pts = []; for (const b of BONES3D) for (const side of b.pair ? ["R", "L"] : ["R"]) { const M = modelOfF(F, b.seg, side); for (let v = 0; v < b.pos.length; v += 75) pts.push({ seg: b.seg, part: b.part, side, p: [0, 1, 2].map((r) => M[r] * b.pos[v] + M[4 + r] * b.pos[v + 1] + M[8 + r] * b.pos[v + 2] + M[12 + r]) }); } return pts; };
  const gap = (P, p) => { let d = 1e9; for (let q = 0; q < P.length; q += 3) d = Math.min(d, Math.hypot(P[q] - p[0], P[q + 1] - p[1], P[q + 2] - p[2])); return d; };
  const outside = (P, pts) => pts.filter((q) => windingNumber(P, q.p) < 0.5);
  // the fit's two numbers (how far back the body sits, how deep its chest is) are the best of their neighbours
  const F0 = solve({ pelvis: { x: 0, y: 0 } }), pts0 = bonePoints(F0);
  if (FIT_DEPTH[shape]) {
    const [DX, SX, TX] = FIT_DEPTH[shape], count = (dx, sx, tx) => outside(poseBody(F0, {}, undefined, fitInfluences(dx, sx, shape, tx).influences), pts0).length;
    // (stage 9: a shape with a third number keeps the chest depth ANSUR II's band sets, so its chest is moved, not deepened)
    const c0 = count(DX, SX, TX), near = (TX === undefined ? [[-0.5, 0, 0], [0.5, 0, 0], [0, -0.05, 0], [0, 0.05, 0]] : [[-0.5, 0, 0], [0.5, 0, 0], [0, 0, -1], [0, 0, 1]]).map(([a, b, c]) => count(DX + a, SX + b, TX === undefined ? undefined : TX + c));
    ok(near.every((c) => c >= c0), `standing, the fit${tag} (body ${-DX} cm back, chest ${SX}x deeper${TX ? `, ${TX} cm forward` : ""}) leaves the fewest bone points outside the skin of its neighbours`, `${c0} of ${pts0.length}; neighbours ${near.join(", ")}`);
  } else note(`standing${tag}: ${outside(poseBody(F0, {}, undefined, inf), pts0).length} of ${pts0.length} bone points outside the skin`);
  const P0 = poseBody(F0, {}, undefined, inf), rest = []; for (let t = 0; t < I.length; t += 3) for (const [a, b] of [[I[t], I[t + 1]], [I[t + 1], I[t + 2]], [I[t + 2], I[t]]]) rest.push([a, b, Math.hypot(P0[3 * a] - P0[3 * b], P0[3 * a + 1] - P0[3 * b + 1], P0[3 * a + 2] - P0[3 * b + 2])]);
  // (stage 7, second round: a shape with a broader frame is posed with its longer collarbones, as it is drawn)
  const fr = frameOf(shape);
  for (const ex0 of EXERCISES) {
    const ex = fr ? { ...ex0, pose: (u) => ({ ...ex0.pose(u), frame: fr }) } : ex0;
    const sc = prepareFigure(ex, { W: 450, H: 280, look: "form", k: 1, shape }), name = ex.name + tag;
    let stretch = 0, squash = 9, frac = 0, deep = { d: 0 }, hand = 0, sc0 = 0, scapOut = 0; const jointsOut = new Set();
    for (let i = 0; i <= STEPS; i++) {
      const u = i / STEPS, F = solve(ex.pose(u)), vb = sc.frame(u).body.vb, P = new Float32Array(N * 3);
      for (let v = 0; v < N; v++) for (let k = 0; k < 3; k++) P[3 * v + k] = vb[v * 10 + k];
      for (const [a, b, l] of rest) { const r = Math.hypot(P[3 * a] - P[3 * b], P[3 * a + 1] - P[3 * b + 1], P[3 * a + 2] - P[3 * b + 2]) / l; stretch = Math.max(stretch, r); squash = Math.min(squash, r); }
      for (const seg of Object.keys(JOINT)) for (const side of ["R", "L"]) {
        const p = at(F, [seg, ...JOINT[seg]], side);
        if (windingNumber(P, p) >= 0.5) continue;
        if (seg === "clavicle") sc0 = Math.max(sc0, gap(P, p)); else { jointsOut.add(seg + side); if (seg === "scapula") scapOut = Math.max(scapOut, gap(P, p)); }
      }
      const pts = bonePoints(F), out = outside(P, pts); frac = Math.max(frac, out.length / pts.length);
      for (const q of out) { const d = gap(P, q.p); if (q.seg === "hand") hand = Math.max(hand, d); else if (d > deep.d) deep = { d, where: `${q.part} ${q.side}`, u }; }
    }
    // (batch 1: stage 3's body, not the one the player draws, is thin over the shoulder blades when the hands reach down to
    // the front thigh in the couch stretch; the drawn bodies keep them inside)
    const jk = shape === "today" && ex.id === "couch" && [...jointsOut].every((j) => /^scapula/.test(j)) ? [2.0, "stage 3's body, thin over the shoulder blades with the hands down on the front thigh; the shapes the player draws keep them inside"] : null;
    if (jk && jointsOut.size) { console.log(`  kept  ${name}: the shoulder blades' joint centres up to ${scapOut.toFixed(1)} cm outside the skin (${jk[1]})`); ok(scapOut <= jk[0], "  ...and it has not got worse", `limit ${jk[0]} cm`); }
    else ok(!jointsOut.size, `${name}: every joint centre stays inside the skin at every moment`, jointsOut.size ? [...jointsOut].join(", ") : "");
    ok(sc0 < 3, `${name}: the collarbone's joint with the breastbone (the one joint centre just outside this mesh) stays within 3 cm of the skin`, `${sc0.toFixed(1)} cm at most`);
    ok(frac <= 0.17, `${name}: at most 17% of the sampled bone points show through the skin at any moment`, `${(frac * 100).toFixed(1)}% at worst`);
    ok(deep.d <= 4.5, `${name}: no bone but the hand shows more than 4.5 cm through the skin`, `${deep.d.toFixed(1)} cm, ${deep.where}, at ${deep.u}`);
    ok(hand <= 7.5, `${name}: the hand bones (open, inside a closed fist) show at most 7.5 cm`, `${hand.toFixed(1)} cm`);
    const qk = /^Goblet Squat/.test(name) && squash < 0.04 ? [0.025, "option 2's deeper bottom: the skin behind the knee folds at 131 degrees, the knee's known fault (stage 9)"]
      : /^Romanian Deadlift/.test(name) && squash < 0.04 ? [0.025, "one edge at the top of the cleft between the buttocks, on the midline under the shorts, folds as the hips flex with the back held straight (batch 1; 0.026 mid-rep, the bottom at hip 126)"] : null;
    if (qk) { console.log(`  kept  ${name}: a skin edge squashes to ${squash.toFixed(3)}x its standing length (${qk[1]})`); ok(stretch <= 8 && squash >= qk[0], "  ...and it has not got worse", `${stretch.toFixed(1)}x; limit ${qk[0]}x`); }
    else ok(stretch <= 8 && squash >= 0.04, `${name}: no skin edge stretches past 8x or squashes below 0.04x its standing length`, `${stretch.toFixed(1)}x, ${squash.toFixed(2)}x`);
  }
  }
}

// Stage 7, second round: the shoulder's rhythm (engine.mjs pose.rhythm). Ludewig et al. 2009 (pooled, the arm raised to
// 120 degrees on the trunk): the shoulder blade turns up 39 degrees, so the arm on the blade is raised about 85; the lower
// angle of the blade moves out from the spine; and the left side mirrors the right
{
  console.log("\nThe shoulder's rhythm (stage 7, second round)");
  const T = (A) => A[0].map((_, j) => A.map((r) => r[j])), MM = (A, B) => A.map((r) => B[0].map((_, j) => r.reduce((t, v, k) => t + v * B[k][j], 0)));
  const elev = (F, a, b) => { const R = MM(T(F.R[a]), F.R[b]), d = [R[0][1], R[1][1], R[2][1]].map((x) => -x); return Math.acos(Math.max(-1, Math.min(1, -d[1]))) * 180 / Math.PI; };
  const pose = (rhythm) => ({ pelvis: { x: 0, y: 90 }, R: { shoulder: [120, 0, 0] }, L: { shoulder: [120, 0, 0] }, rhythm });
  const F = solve(pose(true)), F0 = solve(pose(false)), lower = ["scapula", -10.4, 42.6, 9.2];
  const gh = elev(F, "scapulaR", "humerusR"), ghL = elev(F, "scapulaL", "humerusL"), out0 = at(F0, lower)[2] - F0.P.thorax[2], out1 = at(F, lower)[2] - F.P.thorax[2];
  ok(Math.abs(gh - 85) <= 8, "raised to 120 degrees, the arm on the shoulder blade is raised within 8 degrees of Ludewig's 85", `${gh.toFixed(0)} (without the rhythm ${elev(F0, "scapulaR", "humerusR").toFixed(0)})`);
  ok(out1 > out0 + 2, "the shoulder blade's lower angle moves out from the spine as it turns up", `${out0.toFixed(1)} -> ${out1.toFixed(1)} cm from the midline`);
  ok(Math.abs(gh - ghL) < 0.5, "the left shoulder mirrors the right", `${gh.toFixed(1)} and ${ghL.toFixed(1)}`);
}

for (const ex of EXERCISES) {
  console.log(`\n${ex.name}`);
  const frames = []; for (let i = 0; i <= STEPS; i++) frames.push(solve(ex.pose(i / STEPS)));

  // 1. main muscles shorten while lifting
  const info = study(ex), seen = new Set();
  console.log("  muscle lengths, start of the lift -> end (cm), right side");
  for (const m of info.muscles) {
    if (m.side !== "R") continue;
    console.log(`        ${m.role.padEnd(8)}${MUSCLES[m.key].name.padEnd(28)}${m.L0.toFixed(1).padStart(6)} -> ${m.L1.toFixed(1).padStart(5)}  ${n1(m.change * 100).padStart(6)}%  [${MUSCLES[m.key].src}]`);
  }
  // a stretch (batch 1, the couch stretch: ex.stretched): its main muscles lengthen from the set-up to the hold, all the
  // way, rather than shorten
  if (ex.stretched) for (const g of ex.muscles.main) {
    const ms = info.muscles.filter((m) => m.group === g && m.side === "R" && ex.stretched.includes(m.key));
    ok(ms.length && ms.every((m) => m.change >= 0.03), `${g}: its stretched muscles lengthen by 3% or more from the set-up to the hold`, ms.map((m) => `${MUSCLES[m.key].name} ${n1(m.change * 100)}%`).join(", "));
    for (const m of ms) { const L = frames.map((F) => muscleLength(F, m.key, "R")), fall = Math.max(...L.map((v, i) => (i ? (L[i - 1] - v) / L[0] : 0))); ok(fall < 0.001, `${MUSCLES[m.key].name} lengthens all the way, never shortening on the way`, `${(fall * 100).toFixed(2)}% at most a step`); }
    seen.add(g);
  }
  for (const g of ex.stretched ? [] : ex.muscles.main) {
    const ms = info.muscles.filter((m) => m.group === g && m.side === "R");
    ok(ms.some((m) => m.change <= -0.05), `${g}: a muscle of the group shortens by 5% or more during the lift`, ms.filter((m) => m.change <= -0.05).map((m) => MUSCLES[m.key].name).join(", "));
    for (const m of ms) if (!(m.key === "rectfem")) ok(m.change < 0.01, `${MUSCLES[m.key].name} does not lengthen during the lift`, `${n1(m.change * 100)}%`);
    // and it shortens all the way: no frame where it is longer than the frame before
    for (const m of ms.filter((q) => q.change <= -0.05)) {
      const L = frames.map((F) => muscleLength(F, m.key, "R"));
      const rise = Math.max(...L.map((v, i) => (i ? (v - L[i - 1]) / L[0] : 0))), over = Math.max(...L) / L[0] - 1;
      const mk = ex.id === "rdl" && m.key === "glutmed" && (rise >= 0.005 || over >= 0.01) ? [0.012, 0.045, "batch 1: the deadlift's bottom flexes the hip 126 degrees; Delp's gluteus medius (its three parts together) is longest near 86, its front part flexing the hip, so from the bottom it lengthens until then"]
        : ex.id === "gobletsquat" && m.key === "glutmed" && (rise >= 0.005 || over >= 0.01) ? [0.01, 0.015, "round 11: the knees out over the feet at the bottom, so the thighs come in as he rises, which lengthens it a little before the hip's straightening shortens it"] : null;
      if (mk) { console.log(`  kept  ${MUSCLES[m.key].name}: lengthens ${(over * 100).toFixed(1)}% early in the lift before it shortens (${mk[2]})`); ok(rise < mk[0] && over < mk[1], "  ...and it has not got worse", `limits ${mk[0] * 100}% a step, ${mk[1] * 100}% in all`); }
      else ok(rise < 0.005 && over < 0.01, `${MUSCLES[m.key].name} shortens through the lift, never lengthening on the way`, over > 0.001 ? `(holds within ${(over * 100).toFixed(1)}% of its starting length before it shortens)` : "");
    }
    seen.add(g);
  }
  if (ex.id === "gobletsquat") {
    const by = Object.fromEntries(info.muscles.filter((m) => m.side === "R").map((m) => [m.key, m]));
    const vasti = (by.vaslat.change + by.vasmed.change + by.vasint.change) / 3;
    ok(Math.abs(by.rectfem.change) < 0.05 && Math.abs(by.rectfem.change) < Math.abs(vasti) / 3, "rectus femoris barely changes length: it shortens at the knee and lengthens at the hip",
      `${n1(by.rectfem.change * 100)}% against the vasti's ${n1(vasti * 100)}% (escamilla: squats work the vasti more)`);
  }
  ok(info.muscles.every((m) => Number.isFinite(m.L0) && Number.isFinite(m.L1) && m.L0 > 1), "every muscle has a length on every side drawn");

  // 2. balance: the centre of mass over what the body stands on, through the whole rep
  let worst = Infinity, where = 0;
  frames.forEach((F, i) => { const c = centreOfMass(F, ex.load(F)), d = inside(ex.support(F), [c[0], c[2]]); if (d < worst) { worst = d; where = i / STEPS; } });
  ok(worst > 0 && Number.isFinite(worst), "the centre of mass (with the dumbbell) stays over the support", `at least ${worst.toFixed(1)} cm inside its edge (closest at ${Math.round(where * 100)}% of the lift)`);
  if (ex.id === "gobletsquat") for (const [label, F] of [["bottom", frames[0]], ["top", frames[STEPS]]]) {
    const c = centreOfMass(F, ex.load(F)), heel = at(F, LANDMARK.heel)[0], toe = at(F, LANDMARK.toe)[0];
    note(`${label}: centre of mass ${(c[0] - heel).toFixed(1)} cm ahead of the heel on a ${(toe - heel).toFixed(1)} cm foot (${Math.round((c[0] - heel) / (toe - heel) * 100)}%)`);
  }

  // 3. contacts
  const gaps = {};
  for (const F of frames) for (const [name, gap] of ex.contacts(F)) gaps[name] = Math.max(gaps[name] || 0, Math.abs(gap));
  for (const [name, gap] of Object.entries(gaps)) ok(gap <= 3, name, `within ${gap.toFixed(2)} cm through the rep (limit 3)`);
  for (const side of ex.feetFlat) { const t = Math.max(...frames.map((F) => angles(F, side).footTilt)); ok(t < 0.5, `${side} foot flat on the floor`, `${t.toFixed(2)} degrees`); }
  // the planted limbs reached their targets (a target out of reach would leave the limb short)
  const short = new Set();
  for (const F of frames) for (const side of ["R", "L"]) { const k = F.knee[side], e = F.elbow[side]; if (!(k > 0.5 && k < 149 && e > 0.5 && e < 149)) short.add(side); }
  ok(!short.size, "every planted limb reaches its target with the joint neither locked out nor folded shut", [...short].join(", "));

  // 4. joint angles inside the published ranges
  const Fr = frames[(ex.rangesAt || 0) * STEPS];
  for (const [what, v, lo, hi, src] of ex.ranges(Fr)) ok(v >= lo && v <= hi, what, `${v.toFixed(1)} in ${lo}-${hi}  (${src})`);
  for (const F of frames) { const a = angles(F, "R"); if (a.knee > 137.7 || a.hip.flex > 130.4 || a.elbow > 144.6) { ok(false, "no joint past its passive range (soucie)"); break; } }
  const a0 = angles(frames[0], "R"), a1 = angles(frames[STEPS], "R");
  note(`start of the lift: hip ${a0.hip.flex.toFixed(0)}, knee ${a0.knee.toFixed(0)}, ankle ${a0.ankle.toFixed(0)}, trunk lean ${a0.trunk.toFixed(0)}, shoulder ${a0.shoulder.flex.toFixed(0)}, elbow ${a0.elbow.toFixed(0)}`);
  note(`end of the lift:   hip ${a1.hip.flex.toFixed(0)}, knee ${a1.knee.toFixed(0)}, ankle ${a1.ankle.toFixed(0)}, trunk lean ${a1.trunk.toFixed(0)}, shoulder ${a1.shoulder.flex.toFixed(0)}, elbow ${a1.elbow.toFixed(0)}`);

  // 5. every frame draws in every style, with no broken numbers
  let bad = 0, bytes = 0;
  for (const style of Object.keys(STYLES)) for (const [W, H] of [[450, 280], [402, 226]]) {
    const view = { cam: ex.cam, ...fit(ex, ex.cam, W, H), style, W, H };
    for (let i = 0; i <= STEPS; i++) { const { svg } = draw(ex, info, i / STEPS, view); bytes = Math.max(bytes, svg.length); if (/NaN|undefined|Infinity/.test(svg) || svg.length < 500) bad++; }
  }
  ok(!bad, "every frame draws in every style", `largest frame ${(bytes / 1024).toFixed(0)} KB of SVG`);
}

{
  // Stage 6: the body. The model's body (teach.mjs, MODEL_BODY: the one stage 5's loop draws) keeps what the loop was
  // checked for on round five's (today's body, the raised view turned 10°): the window into the trunk shows at the
  // bottom, mid-lift and the top of the pull, at least 80% of round five's muscle in view (both counted the same way: the
  // window's pixels with a working muscle behind them, as the model's body is drawn, gl.mjs CUT_MASK), the supporting arm
  // at least half shown at each, nothing leaves the panel through the turn and the rep, and at the set-up the supporting
  // arm, its hand and the floor foot show. The other bodies on the page are shown standing only. The body measures are
  // printed, not asserted: they are a taste call (design/muscle-visuals.md, stage 6).
  console.log("\nStage 6: the body");
  const ex = EXERCISES.find((e) => e.id === "sarow"), work = ex.figure.sides[0], other = work === "R" ? "L" : "R";
  const MOM = { bottom: 0, "mid-lift": 0.5, top: 1 }, ARM = ["humerus" + other, "forearm" + other, "hand" + other];
  const look = (sc, W, H) => Object.fromEntries(Object.entries(MOM).map(([w, u]) => { const a = moveAt({ ...sc, whole: sc.repAt(u) }, 0, u);
    return [w, { win: windowShown(sc, a.C, u, W, H), muscle: windowShown(sc, a.C, u, W, H, { mask: true }), arm: shownShare(sc, a.C, u, W, H, ARM).share }]; }));
  const B = Object.values(BODIES).find((b) => b.shape === MODEL_BODY.shape);
  for (const [size, [W, H]] of Object.entries({ portrait: [402, 226], landscape: [450, 280] })) {
    const base = look(prepareTeach(ex, { W, H, k: 1, names: null, shape: "today", look: null, rep: REP_CAMS.raised }), W, H);
    const sc = prepareTeach(ex, { W, H, k: 1, names: null }), P = look(sc, W, H), name = `${B.label} (the model's body), ${size}`, ws = Object.keys(MOM);
    note(`round five's body, ${size}: window ${ws.map((w) => w + " " + base[w].win + " px").join(", ")}; of it with a working muscle behind ${ws.map((w) => base[w].muscle + " px").join(", ")}`);
    ok(ws.every((w) => P[w].muscle >= 0.8 * base[w].muscle && P[w].arm >= 0.5), `${name}: the window into the trunk shows (its muscle at least 80% of round five's) and the supporting arm is at least half shown, at the bottom, mid-lift and the top`,
      `window ${ws.map((w) => P[w].win + " px (" + ((100 * P[w].muscle) / base[w].muscle).toFixed(0) + "%)").join(", ")}; arm ${ws.map((w) => (P[w].arm * 100).toFixed(0) + "%").join("/")}`);
    const m0 = teachAt(sc, 1.5), C0 = m0.at.C, set = (parts) => shownShare(sc, C0, 0, W, H, parts).share;
    const arm = set(ARM), hand = set(["hand" + other]), foot = set(["foot" + work]);
    // the turn into the rep's view (turned 7° further for this body) and the rep itself: nothing leaves the panel
    let spare = 1e9; for (let t = SHOT.setup; t <= SHOT.setup + SHOT.turn + 2 * (ex.tempo.lower + ex.tempo.bottom + ex.tempo.lift + ex.tempo.top); t += 0.02) { const m = teachAt(sc, t); if (m.shot !== "turn" && m.shot !== "rep") continue; const b = figureBox(m.at, m.u); spare = Math.min(spare, b[0], b[1], W - b[2], H - b[3]); }
    ok(spare >= 0, `${name}: through the turn and the rep, the body, the bench and the weight stay in the panel`, `${spare.toFixed(0)} px to spare at the tightest`);
    ok(arm >= 0.5 && hand >= 0.5 && foot >= 0.5, `${name}: at the set-up the supporting arm, its hand and the floor foot each show`, `arm ${(arm * 100).toFixed(0)}%, hand ${(hand * 100).toFixed(0)}%, foot ${(foot * 100).toFixed(0)}% (limits 50%)`);
  }
  const vs = (m, k) => `${m[k]} (${m[k] >= ANSUR_MEN[k] ? "+" : "−"}${Math.abs(m[k] - ANSUR_MEN[k]).toFixed(1)})`;
  note(`against ANSUR II's men 171.5-176.5 cm (means): shoulders ${ANSUR_MEN.shoulder}, chest ${ANSUR_MEN.chest}, chest depth ${ANSUR_MEN.chestDepth}, waist at the navel ${ANSUR_MEN.waistNavel}, hips ${ANSUR_MEN.hip}, upper arm ${ANSUR_MEN.arm} (flexed), thigh ${ANSUR_MEN.thigh}`);
  for (const [key, B] of Object.entries(BODIES)) { const m = bodyMeasures(key); note(`${B.label}: widths shoulders ${vs(m, "shoulder")} cm, chest ${vs(m, "chest")}, waist at the navel ${vs(m, "waistNavel")}, narrowest ${m.waist}, hips ${vs(m, "hip")}; chest depth ${vs(m, "chestDepth")}; girths upper arm ${vs(m, "arm")}, thigh ${vs(m, "thigh")}; shoulders/waist ${m.shoulderToWaist}, waist/hips ${m.waistToHip}, shoulders/hips ${m.shoulderToHip}`); }
}

console.log("\nSources");
for (const [k, v] of Object.entries({ ...BONES_SRC, ...MOVES })) console.log(`  ${k}: ${v}`);

// Stage 9: the whole body against ANSUR II's men of our stature (audit.mjs: how each measure is cut, its band and why;
// ansur.mjs: the means and spreads). Each fitted shape keeps every measure in its band, except those listed as known
// below with their number then ([cm, how far outside the band in the survey's deviations]); a known one fails if it moves
// more than a tenth of a deviation further out. Each joint the exercises bend is swept through its range (audit.mjs
// SWEEPS): the volume near the joint, a ring either side and the chest's depth stay within audit.mjs's SWEEP_LIMITS,
// except the known faults below (the share of the standing value then), each of which fails if it gets 0.03 worse.
// Known at stage 9 (design/muscle-visuals.md, Stage 9): the skeleton's heights (taller than the survey's sample, the
// shoulders high, the upper arm short), the hand's round (no target moves it) and small misses of a tenth to a third of a
// deviation where the search traded one measure against another; the elbow
// and knee lose volume at full bend (a linear-blend skin; the movement round's corrective shapes are the fix).
{
  const { auditShape, SWEEP_LIMITS } = await import("./audit.mjs");
  const KNOWN = {
    fitted: {
      out: { stature: [177.7, 1.45], acromialheight: [148.4, 1.85], waistheightomphalion: [107.6, 0.26], kneeheightmidpatella: [53.1, 1.98], headlength: [20.8, 0.49], shouldercircumference: [125.5, 0.44], chestbreadth: [32.4, 0.13], hipbreadth: [35.7, 0.14], bicepscircumferenceflexed: [39.2, 0.05], acromionradialelength: [31.4, -0.66], handcircumference: [19.6, -0.80], footlength: [25.8, -0.19] },
      sweeps: { "elbow 140 collapses": 0.75, "hipF 96 bunches": 1.15, "knee 54 collapses": 0.84, "knee 81 collapses": 0.77, "knee 108 collapses": 0.62, "knee 135 collapses": 0.47 },
      arm: { bottom: 0.16, "mid-lift": 0.31, top: 0.38 },
    },
    fittedLean: {
      out: { stature: [177.7, 1.45], acromialheight: [148.4, 1.85], waistheightomphalion: [107.6, 0.26], kneeheightmidpatella: [53.1, 1.98], headlength: [20.8, 0.48], neckcircumference: [38.9, -0.31], shouldercircumference: [123.1, 0.02], chestcircumference: [96.8, -0.05], hipbreadth: [36.1, 0.33], acromionradialelength: [31.4, -0.66], handcircumference: [19.6, -0.80], thighcircumference: [61.8, -0.06], lowerthighcircumference: [40.0, -0.23], footlength: [25.8, -0.19] },
      sweeps: { "elbow 140 collapses": 0.76, "hipF 96 bunches": 1.16, "knee 81 collapses": 0.76, "knee 108 collapses": 0.63, "knee 135 collapses": 0.47 },
      arm: { bottom: 0.29, "mid-lift": 0.40, top: 0.44 },
    },
  };
  for (const [shape, K] of Object.entries(KNOWN)) {
    console.log(`\nStage 9: the ${shape} body against ANSUR II`);
    const r = await auditShape(shape), inBand = r.rows.filter((x) => x.ok), out = r.rows.filter((x) => !x.ok);
    const fresh = out.filter((x) => !K.out[x.key]), worse = out.filter((x) => K.out[x.key] && Math.abs(x.off) > Math.abs(K.out[x.key][1]) + 0.1);
    ok(!fresh.length, `${shape}: ${inBand.length} of ${r.rows.length} measures in their band; every other one is a known fault`, fresh.map((x) => `${x.key} ${x.him.toFixed(1)} (band ${x.lo.toFixed(1)}-${x.hi.toFixed(1)})`).join(", "));
    ok(!worse.length, `${shape}: no known fault has moved further out of its band`, worse.map((x) => `${x.key} ${x.him.toFixed(1)}, ${x.off.toFixed(2)} sd out (was ${K.out[x.key][1]})`).join(", "));
    note(`known: ${out.map((x) => `${x.label.toLowerCase()} ${x.him.toFixed(1)} (band ${x.lo.toFixed(1)}-${x.hi.toFixed(1)})`).join("; ")}`);
    const faults = r.sweeps.flatMap((s) => s.faults.map((f) => ({ key: `${s.id} ${f.angle.toFixed(0)} ${f.what}`, by: f.by })));
    const newF = faults.filter((f) => K.sweeps[f.key] === undefined), worseF = faults.filter((f) => K.sweeps[f.key] !== undefined && Math.abs(f.by - 1) > Math.abs(K.sweeps[f.key] - 1) + 0.03);
    ok(!newF.length && !worseF.length, `${shape}: through each joint's range (${r.sweeps.map((s) => s.id).join(", ")}), the volume near it, a ring either side and the chest's depth stay within ${SWEEP_LIMITS.vol.join("-")}, ${SWEEP_LIMITS.ring.join("-")} and ${SWEEP_LIMITS.depth.join("-")} of standing, but the known faults`,
      [...newF, ...worseF].map((f) => `${f.key} ${f.by.toFixed(2)}`).join(", "));
    note(`known: ${faults.map((f) => `${f.key} ${f.by.toFixed(2)}`).join("; ")}`);
    // the row's opening still shows its working muscles on this body (as stage 6 checks the model's body), seen from its
    // own rep camera (teach.mjs, SHAPE_REP: turned back toward square on, since the fuller working arm covers the window
    // from the model's view); the supporting arm then shows less than stage 6's half: a known cost, held at its share then
    const ex = EXERCISES.find((e) => e.id === "sarow"), MOM = { bottom: 0, "mid-lift": 0.5, top: 1 }, other = ex.figure.sides[0] === "R" ? "L" : "R";
    const ARM = ["humerus" + other, "forearm" + other, "hand" + other];
    for (const [size, [W, H]] of Object.entries({ portrait: [402, 226], landscape: [450, 280] })) {
      const look = (sc) => Object.fromEntries(Object.entries(MOM).map(([w, u]) => { const a = moveAt({ ...sc, whole: sc.repAt(u) }, 0, u); return [w, { muscle: windowShown(sc, a.C, u, W, H, { mask: true }), arm: shownShare(sc, a.C, u, W, H, ARM).share }]; }));
      const base = look(prepareTeach(ex, { W, H, k: 1, names: null, shape: "today", look: null, rep: REP_CAMS.raised })), sc = prepareTeach(ex, { W, H, k: 1, names: null, shape }), P = look(sc), ws = Object.keys(MOM);
      ok(ws.every((w) => P[w].muscle >= 0.8 * base[w].muscle), `${shape}, ${size}: the row's opening shows its working muscles (at least 80% of round five's) at the bottom, mid-lift and the top, seen turned ${-sc.O.rep.yaw}°`, ws.map((w) => `${((100 * P[w].muscle) / base[w].muscle).toFixed(0)}%`).join("/"));
      ok(ws.every((w) => P[w].arm >= K.arm[w] - 0.03), `${shape}, ${size}: the supporting arm shows no less than it did at stage 9 (a known cost of the turn; stage 6 asks half of the model's body)`, `arm ${ws.map((w) => (P[w].arm * 100).toFixed(0) + "%").join("/")} (known ${ws.map((w) => (K.arm[w] * 100).toFixed(0) + "%").join("/")})`);
      let spare = 1e9; for (let t = SHOT.setup; t <= SHOT.setup + SHOT.turn + 2 * (ex.tempo.lower + ex.tempo.bottom + ex.tempo.lift + ex.tempo.top); t += 0.02) { const m = teachAt(sc, t); if (m.shot !== "turn" && m.shot !== "rep") continue; const b = figureBox(m.at, m.u); spare = Math.min(spare, b[0], b[1], W - b[2], H - b[3]); }
      ok(spare >= 0, `${shape}, ${size}: through the turn and the rep, the body, the bench and the weight stay in the panel`, `${spare.toFixed(0)} px to spare at the tightest`);
      // the set-up (the model's set-up camera, as stage 6 checks it): the supporting arm, its hand and the floor foot show
      const C0 = teachAt(sc, 1.5).at.C, set = (parts) => shownShare(sc, C0, 0, W, H, parts).share;
      const arm = set(ARM), hand = set(["hand" + other]), foot = set(["foot" + ex.figure.sides[0]]);
      ok(arm >= 0.5 && hand >= 0.5 && foot >= 0.5, `${shape}, ${size}: at the set-up the supporting arm, its hand and the floor foot each show`, `arm ${(arm * 100).toFixed(0)}%, hand ${(hand * 100).toFixed(0)}%, foot ${(foot * 100).toFixed(0)}% (limits 50%)`);
    }
  }
}

// Stage 10: how he changes shape as he moves, on B (moves.mjs: the knee and elbow blended as dual quaternions, the skin
// following the BodyParts3D muscles under it, the hinges keeping their volume; the free hands from Neff and Seidel's
// measured relaxed hand). Standing nothing moves: every stage 9 measure taken standing is the same to 0.01 cm (the
// flexed arm's two are taken bent, so they may change, and stay in band). Through the arm's raise (audit.mjs
// raiseSweep: to the side and forward, every 30 degrees) the chest's depth on the raised side falls, as a pectoral
// pulled long and thin does, and the arm's girth below the shoulder stays within 0.9-1.1 of the arm hanging. The joints'
// sweeps hold the same limits as stage 9, but the known faults below (their share then), each failing if 0.03 worse.
{
  const { auditShape, SWEEP_LIMITS } = await import("./audit.mjs");
  const shape = "fittedLean", KNOWN10 = { "elbow 112 collapses": 0.85, "elbow 140 collapses": 0.77, "hipF 96 bunches": 1.16, "knee 81 collapses": 0.8, "knee 108 collapses": 0.71, "knee 135 collapses": 0.66 };
  console.log(`\nStage 10: the ${shape} body as he moves`);
  const r0 = await auditShape(shape, { sweeps: false, raises: true }), r = await auditShape(shape, { moves: 1, raises: true });
  const flexed = (k) => /flexed/.test(k), moved = r.rows.filter((x, i) => !flexed(x.key) && Math.abs(x.him - r0.rows[i].him) > 0.01);
  ok(!moved.length, `${shape}: standing, every measure but the flexed arm's is where it was without the moves (to 0.01 cm)`, moved.map((x, i) => `${x.key} ${x.him.toFixed(2)}`).join(", "));
  const fx = r.rows.filter((x) => flexed(x.key));
  ok(fx.every((x) => x.ok), `${shape}: the flexed arm's measures stay in their band`, fx.map((x) => `${x.key} ${x.him.toFixed(1)} (band ${x.lo.toFixed(1)}-${x.hi.toFixed(1)})`).join(", "));
  for (const p of r.raises) {
    const rows = p.rows, bones = r0.raises.find((q) => q.plane === p.plane).rows, end = rows[rows.length - 1];
    const rises = rows.filter((x, i) => i && x.chest > rows[i - 1].chest + 0.1);
    ok(end.chest <= 0.97 * rows[0].chest && !rises.length, `${shape}, the arm raised ${p.plane === "side" ? "to the side" : "forward"}: the chest's depth on its side falls (by 3% or more overhead, never rising more than 1 mm a step)`,
      `${rows.map((x) => `${x.angle}° ${x.chest.toFixed(1)}`).join(", ")} cm (the bones alone: ${bones.map((x) => x.chest.toFixed(1)).join(", ")})`);
    ok(rows.every((x) => x.armShare >= 0.9 && x.armShare <= 1.1), `${shape}, the arm raised ${p.plane === "side" ? "to the side" : "forward"}: the arm's girth below the shoulder stays within 0.9-1.1 of hanging`, rows.map((x) => x.armShare.toFixed(2)).join(", "));
  }
  const faults = r.sweeps.flatMap((s) => s.faults.map((f) => ({ key: `${s.id} ${f.angle.toFixed(0)} ${f.what}`, by: f.by })));
  const newF = faults.filter((f) => KNOWN10[f.key] === undefined), worseF = faults.filter((f) => KNOWN10[f.key] !== undefined && Math.abs(f.by - 1) > Math.abs(KNOWN10[f.key] - 1) + 0.03);
  ok(!newF.length && !worseF.length, `${shape}, moving: through each joint's range the volume near it, a ring either side and the chest's depth stay within ${SWEEP_LIMITS.vol.join("-")}, ${SWEEP_LIMITS.ring.join("-")} and ${SWEEP_LIMITS.depth.join("-")} of standing, but the known faults`, [...newF, ...worseF].map((f) => `${f.key} ${f.by.toFixed(2)}`).join(", "));
  note(`known: ${faults.map((f) => `${f.key} ${f.by.toFixed(2)}`).join("; ")} (stage 9, the bones alone: knee 135 0.47, elbow 140 0.76)`);
}

if (unstood.length) console.log(`\n${unstood.length} line(s) of the text do not stand (reported, not drawn around):\n${unstood.map((u) => "  " + u).join("\n")}`);
console.log(failed ? `\n${failed} check(s) FAILED` : "\nAll checks pass");
process.exit(failed ? 1 : 0);
