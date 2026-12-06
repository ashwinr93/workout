// The two exercises of the prototype: how the body moves through one rep, what it holds and touches,
// and the published ranges the movement has to stay inside (check.mjs enforces them).
//
// A pose is joint angles in degrees plus "reach" targets: a limb with a reach target is placed so that its
// foot or hand is exactly there, which is how a planted foot stays planted. u runs from 0 (the start of the
// lift: the bottom of the squat, the arm hanging in the row) to 1 (the end of the lift).
//
// Nobody has published joint angles for a goblet squat or a one-arm dumbbell row (searched 2026-11-29), so the
// end positions [m] are set from the coaching description and then held to the ranges measured for the nearest
// studied movement. Each range says which movement it was measured on.
import { solve, at, angles, add, sub, mix, centreOfMass, muscleLength } from "./engine.mjs";
import { BODY, LANDMARK, GH, SIDES } from "./skeleton.mjs";
import { GOBLET, FLOOR_FIT, FLOOR_SKIN, FLOOR_VIEW, RDL_FIT, BOX_FIT, COUCH_FIT, frameOf } from "./skin.mjs";

const RAD = Math.PI / 180;
// &arms= (staging options, 3c, the arms held less stiffly; options/scan-arms.html): "b" the deadlift's arms long, straight
// but for a soft elbow (LOOSE.rdlElbow) from top to bottom, posed with the shoulder where the player puts it (the girdle's
// rhythm and the body's frame); anything else (or none): as before. Node reads process.env.ARMS. (Tried for the couch
// stretch and dropped: its right hand reaches across to the front thigh, and any elbow lower than now's buries that upper
// arm in the chest.)
export const ARMS = (() => { try { const q = globalThis.location && new URLSearchParams(globalThis.location.search).get("arms"); return q || (globalThis.process && globalThis.process.env && globalThis.process.env.ARMS) || "a"; } catch { return "a"; } })();
export const LOOSE = { rdlElbow: 6 };
const lerp = (a, b, t) => a + (b - a) * t;
const landmark = (F, name, side) => at(F, LANDMARK[name], side);

export const SOURCES = {
  zawadka: "Zawadka M et al. (2020), https://pmc.ncbi.nlm.nih.gov/articles/PMC7429430/ : deep bodyweight squat, men, range of motion mean (SD): hip 99.58 (11.03), knee 124.80 (15.50), ankle 30.27 (6.36) degrees.",
  mata: "Mata et al. (2021), https://pmc.ncbi.nlm.nih.gov/articles/PMC8439674/ : flat-footed bodyweight squat, 28 adults; the pelvis starts to tuck under at about 110 degrees of hip flexion and 100 of knee flexion. This is where the tuck begins, not the bottom of the squat.",
  konor: "Konor MM et al. (2012), Reliability of three measures of ankle dorsiflexion range of motion, Int J Sports Phys Ther 7(3):279-287, https://pmc.ncbi.nlm.nih.gov/articles/PMC3362988/ : weight-bearing lunge, 38.8 (5.2) degrees.",
  schoenfeld: "Schoenfeld BJ (2010), Squatting kinematics and kinetics and their application to exercise performance, J Strength Cond Res 24(12):3497-3506 (PubMed 20182386): a narrative review; its hip (95 +/- 27) and ankle (38.5 +/- 5.9) figures are Hemmerich et al. 2006's.",
  straub: "Straub RK, Powers CM (2024), A biomechanical review of the squat exercise, Int J Sports Phys Ther 19(4), https://pmc.ncbi.nlm.nih.gov/articles/PMC10987311/ : a load held in front keeps the trunk more upright (no angles given).",
  escamilla: "Escamilla RF et al. (1998), Biomechanics of the knee during closed kinetic chain and open kinetic chain exercises, Med Sci Sports Exerc 30(4):556-569 (PMID 9565938): squats and leg presses work the vasti more, knee extensions the rectus femoris more.",
  soucie: "Soucie JM et al. (2011), Range of motion measurements: reference values and a database for comparison studies, Haemophilia 17(3):500-507 (the CDC normal joint range of motion study), men aged 20-44, passive: hip flexion 130.4, knee flexion 137.7, elbow flexion 144.6, shoulder flexion 168.8 degrees.",
  aaos: "Shoulder extension 40-60 degrees: American Academy of Orthopaedic Surgeons norms as given by Physiopedia (secondary source; the AAOS text was not read).",
  clavicle: "Clavicle protraction and retraction, 15-30 degrees each: Physiopedia, sternoclavicular joint (secondary source). Ludewig PM et al. (2009), J Bone Joint Surg Am 91(2):378-389, https://pmc.ncbi.nlm.nih.gov/articles/PMC2657311/ : the collarbone rests about 19 degrees retracted, and retracts further as the arm is raised.",
  slr: "The straight-leg raise (the hip flexed with the knee straight, lying down) of ordinary young men, to the most they tolerate: 79.4 (17.8) degrees. Marshall PWM, Siegler JC (2014), Lower hamstring extensibility in men compared to women is explained by differences in stretch tolerance, BMC Musculoskelet Disord 15:223, https://pmc.ncbi.nlm.nih.gov/articles/PMC4105123/ (read through Europe PMC's full text): 45 men (23.4 (4.5) years, a university population, 10 of them in regular resistance training), the leg raised by a dynamometer at 5 degrees a second, the trunk, pelvis and other thigh strapped, the ankle fixed at 90 degrees, the lower back supported; Table 1, leg max. Earlier figures, read through search summaries only: Boyd BS, Villa PS (2012), about 57 with the ankle plantar-flexed; a Japanese study of 946 men, 65 the critical value; Liu 2022 (Front Physiol 13:911240, read in full), 43 young adults of both sexes, about 72 (15) by inclinometer.",
  lee: "Lee S et al. (2018), Comparison of the Romanian deadlift and ..., J Exerc Sci Fit 16(3):87-93, https://pmc.ncbi.nlm.nih.gov/articles/PMC6323186/ : 21 men (22.4 years, at least 3 years of conventional and Romanian deadlifts, training at least twice a week) at 70% of their RDL 1RM, told to keep the knees at about 15 degrees and touch the floor with the bar; measured knee 33.9 (12.6), hip 80.0 (15.9), ankle 90.5 (4.8) (the shin about vertical), Cardan angles; when in the lift is not stated.",
  lyons: "Lyons M, Burnie L, Pearson LT, Barry G (2024), Effects of the conventional deadlift and Romanian deadlift on muscle activation and joint angles at a submaximal intensity, Graduate Journal of Sports Science, Coaching, Management & Rehabilitation 2(1):29-, Northumbria University, https://journals.northumbria.ac.uk/index.php/gjsscmr/article/download/1595/1859/5528 (abstract: https://doi.org/10.19164/gjsscmr.v1i3.1524) : 15 adults (11 men, 4 women, 25 years, 3-5 years of deadlifting), barbell at 50% of RDL 1RM, barefoot, not coached; 2D video, angles between markers on the acromion, greater trochanter, lateral femoral epicondyle and lateral malleolus (180 straight). At the bottom: hip (trunk to thigh) 64.6 (8.9), knee 137.3 (9.4), so the knee bent 42.7.",
  gunal: "Gunal I et al. (1996), Normal range of motion of the joints of the upper extremity in male subjects, with special reference to side, J Bone Joint Surg Am 78(9):1401-1404, as tabled by Donnelly TD et al. (2013), Clinical Assessment of the Shoulder, Open Orthop J 7:310-315, https://pmc.ncbi.nlm.nih.gov/articles/PMC3785041/ (Table 2; the original was not read): shoulder, dominant side, mean (+-): active extension 27.7 (11.0), passive external rotation 71.5 (9.4), passive abduction 165.7 (5.8).",
  tilt: "Posterior tilting of the pelvis, lying on the back: an average range of 8.9 (4.5) degrees (anterior 13.0 (4.9)); Physiopedia, Pelvic Tilt, https://www.physio-pedia.com/Pelvic_Tilt (secondary source; its knee position not stated).",
  flesh: "Loaded soft tissue: under 30% of body weight the buttock's total soft tissue below the ischial tuberosity thinned 48 (14)%, from 5.39 (0.93) to 2.89 (0.61) cm, by MRI (seated). Frontiers in Physics (2023) 11:1209538, https://www.frontiersin.org/articles/10.3389/fphy.2023.1209538 (search summary; the full text was not read).",
  bowman: "Bowman E, How to Return to Pressing Exercises with Shoulder Pain, Physio Network: the elbows at a 45 degree angle to the body 'instead of having the arms right out at the sides at 90 degrees' (docs/sources.md floorpress).",
  prehab: "The Prehab Guys, Floor Press - Dumbbell: 'knees bent to at least 90 degrees'; 'flatten your low back into the ground'; 'lower your arms all the way down until they touch the ground'; the weights at the top 'positioned over your shoulders' (docs/sources.md floorpress).",
  lehman: "Lehman GJ et al. (2004), Variations in muscle activation levels during traditional latissimus dorsi weight training exercises, Dyn Med 3:4, https://pmc.ncbi.nlm.nih.gov/articles/PMC449729/ : seated rows and pulldowns; pulling the shoulder blades back raised middle trapezius/rhomboid activity (35.5% against 29.8% of maximum). No joint angles.",
};

// ---------------------------------------------------------------- shared pieces
// A hex dumbbell (about 10 kg: 29 cm long, heads 10 across) on a segment: centre c, handle along `axis`
const AXES = { x: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], y: [[0, 1, 0], [0, 0, 1], [1, 0, 0]], z: [[0, 0, 1], [1, 0, 0], [0, 1, 0]] };
export const DUMBBELL = { handle: 12.5, head: 8.5, across: 10.2, kg: 10 };
// (axis: a key of AXES, or the three directions themselves: the handle's, then two across it)
function dumbbell(seg, c, axis, side) {
  const [A, B, C] = Array.isArray(axis) ? axis : AXES[axis], h = DUMBBELL.handle / 2, r = 1.1, R = DUMBBELL.across / 2 - r;
  const p = (a, b, cc, rad) => [seg, c[0] + A[0] * a + B[0] * b + C[0] * cc, c[1] + A[1] * a + B[1] * b + C[1] * cc, c[2] + A[2] * a + B[2] * b + C[2] * cc, rad];
  const head = (s) => { const pts = []; for (const a of [h + r, h + DUMBBELL.head - r]) for (let i = 0; i < 6; i++) pts.push(p(s * a, R * Math.cos(i * Math.PI / 3), R * Math.sin(i * Math.PI / 3), r)); return { pts, side, lift: 0.5, part: "dumbbell" }; };
  // part and at: what kit.mjs needs to make it again in another look (the handle, and so the grip, stays as it is)
  return [{ pts: [p(-h - 1, 0, 0, 1.6), p(h + 1, 0, 0, 1.6)], side, lift: 0.5, part: "dumbbell", at: { seg, c, axis } }, head(-1), head(1)];
}
// Newton's method for one or two unknowns, used once per exercise to seat the pelvis
export function settle(f, x) {
  const size = (r) => Math.max(...r.map(Math.abs));
  let r = f(x);
  for (let it = 0; it < 60 && size(r) > 1e-7; it++) {
    const J = x.map((_, j) => { const xh = x.slice(); xh[j] += 0.01; return f(xh).map((v, i) => (v - r[i]) / 0.01); });      // J[j][i] = d r_i / d x_j
    let dx;
    if (x.length === 1) dx = [-r[0] / J[0][0]];
    else { const det = J[0][0] * J[1][1] - J[1][0] * J[0][1]; dx = [(-r[0] * J[1][1] + r[1] * J[1][0]) / det, (-r[1] * J[0][0] + r[0] * J[0][1]) / det]; }
    let k = Math.min(1, 3 / size(dx)), next, rn;              // never more than 3 cm at a time, and only downhill
    for (let tries = 0; tries < 12; tries++, k /= 2) { next = x.map((v, i) => v + dx[i] * k); rn = f(next); if (size(rn) < size(r)) break; }
    if (!(size(rn) < size(r))) break;
    x = next; r = rn;
  }
  if (!(size(r) < 1e-4)) throw new Error("settle: no pose found, residual " + r);
  return x;
}

// ---------------------------------------------------------------- Goblet Squat
// library.js: "Chest tall; elbows inside your knees". Feet a little wider than the hips and turned out; the
// dumbbell stands on end against the chest, cupped under its top head.
// squatOf(bottom, { tuck }): the squat with its bottom at bottom's knee, ankle and lean (the #depth stills, 2026-12-02);
// tuck: past MATA_HIP degrees of hip flexion the pelvis tilts back instead of the hip bending further (Mata 2021 found
// the tuck starts at about 110 degrees, "as the femur compresses into the acetabulum once hip flexion has been exhausted"),
// the lower back rounding by as much, so the trunk above keeps its lean. The one-for-one share is that reading, not a
// rate the paper gives [m].
// The owner's rule (2026-12-02, design/muscle-visuals.md "The text decides what the picture shows"): the text stands, so
// the bottom is #depth's option 2, the thighs just past level with the chest taller and the back flat. Its numbers:
// the ankle at Konor 2012's mean (38.8), the knee 92 more so the thigh passes level [m], and the most lean that keeps the
// hip at or under MATA_HIP. SQUAT_BOTTOM_WAS is the bottom before it (#depth's option 1, now in the page's history).
export const MATA_HIP = 110;
export const SQUAT_BOTTOM = { knee: 130.8, ankle: 38.8, lean: 17 };
export const SQUAT_BOTTOM_WAS = { knee: 115, ankle: 36, lean: 31 };
// The dumbbell on the chest (thorax coordinates, cm; tilted back `back` degrees from the ribcage's long axis) [m], fitted
// on Now's body (check.mjs, the squat's text): "Hold one dumbbell upright against your chest, just under your chin". Its
// lower head rests on the chest, its top 2 to 5 cm under the chin, and it stays within 6 degrees of upright through the rep
// (the ribcage leans 15 degrees at the bottom and 3.5 at the top, so the tilt back is about half of the most it leans).
// The upper chest falls away toward the throat, so the top head stands a few cm off it, as a dumbbell held upright does.
// On a body whose chest stands further back the dumbbell comes in with it (skin.mjs GOBLET).
export const BELL = { x: 15.5 - GOBLET.nearer, y: 47 - GOBLET.lower, back: 9 };
// the squat's feet and elbows (round 11, each of the text's lines asserted on the pose, check.mjs): the feet 19 cm either
// side of his centre at the ankle, turned out 25 degrees (the heel-to-toe line 19), so the foot centres are 1.23 times
// ANSUR II's men's hip breadth apart ("a little wider than your hips, toes turned slightly out" [m]) and the knees, bent
// out over the feet, pass outside the elbows' centres at the bottom (the elbows against the inside of the knees, as a
// goblet squat's are: they push the knees out); the elbows down at the sides of the trunk (the arm's pole [m]) ("Tuck
// your elbows in"; the Focus, "elbows inside your knees")
export const STANCE = { z: 19, toeOut: 25 }, ELBOWS = -0.9;
// the hands on the dumbbell, the goblet hold (hold W): both palms cupped under the top head, the fingers wrapped up round
// its sides (person.mjs, the wrap) [m], the forearms rising in a V from the elbows to the hands, in front of the chest.
// The palm's middle (LANDMARK.palm) `up` cm along the handle past its end (the top head's underside; plus skin.mjs
// GOBLET.palm on a body whose hand meets the head differently), `out` across and `fwd` forward of the handle's line; the
// forearm turned `pron` degrees from palm-forward and the hand bent back `wrist` degrees, so each palm faces up and in
// under the head's rim, the heels of the hands under it and the fingers on its sides and front. The collarbones
// `protract` degrees forward and `depress` down (the shoulders round a little to hold a weight in front, 15 degrees the
// bottom of the 15-30 a front hold takes), so the forearms clear the chest with the elbows at the flanks. `ahead` is the
// forward part of the arm's pole. Picked by measure on both bodies (check.mjs: the forearm's skin outside the chest's,
// the cup, the elbows inside the knees): with the elbows any more tucked the forearms sink into the chest
export const HOLD = { up: -0.9, out: 3.5, fwd: 4.5, pron: 70, wrist: -55, ahead: 1.15, protract: 15, depress: 10 };
// how far the right knee joint is out from the line from the heel to the second toe, on the floor (cm, + outward)
export const kneeOver = (F, side = "R") => {
  const h = landmark(F, "heel", side), t = landmark(F, "toe", side), k = F.P["tibia" + side], d = [t[0] - h[0], t[2] - h[2]], l = Math.hypot(d[0], d[1]), s = side === "R" ? 1 : -1;
  return (s * ((k[0] - h[0]) * -d[1] + (k[2] - h[2]) * d[0])) / l;
};
// How the player teaches an exercise (player.mjs, teach.mjs; data, so a new exercise needs no code there):
//   loop: "still" (the set-up held still with its lines, one camera move to framing B, counted reps, a close rep with the
//     main muscles named; teach.mjs STILL) or "shot" (the row's: one camera that turns and glides; teach.mjs SHOT)
//   look: sheet.mjs OPTIONS key (the man, his shorts, where the window onto the muscles may open)
//   still loops: split, the whole man's share of the panel's width in framing B; whole, his camera in B; setup, his
//     camera for the set-up (the whole panel his); close, the close view's camera (fitted to the main muscles, the near
//     side only); setupTime, how long the set-up holds (2 s a line)
//   marks: what the set-up marks on the floor or the kit: { kind: "print", side } a foot's outline on the floor;
//     { kind: "ring", lm, side, plane, r } a ring on a surface round a landmark (several landmarks: their mean, set on the plane)
// The goblet squat's set-up camera: near the front and a little above, so the stance (feet a little wider than the hips,
// toes turned slightly out) and the hold (the dumbbell upright under the chin, the elbows tucked) both read at 393x221 [m]
export const SQUAT_VIEW = { loop: "still", look: "nowSquat", split: 150 / 450, whole: { yaw: -45, pitch: 6 }, setup: { yaw: -80, pitch: 15 }, close: { yaw: 0, pitch: 5 },
  marks: [{ kind: "print", side: "R" }, { kind: "print", side: "L" }] };
export const squatOf = (BOTTOM, { tuck = false, bell: BL = BELL, stance = STANCE, elbows = ELBOWS, knees = "over", hold = HOLD } = {}) => {
  const STANCE = stance;                                    // [m] library.js: "feet a little wider than your hips, toes slightly out" (hip breadth 34.3 [A])
  const TOP = { knee: 5, ankle: 1, lean: 4 };                               // [m] standing tall, as before
  const tb = BL.back * RAD, AX = [[-Math.sin(tb), Math.cos(tb), 0], [0, 0, 1], [Math.cos(tb), Math.sin(tb), 0]];      // the handle's direction, then across it
  const bell = [BL.x, BL.y, 0], along = (d, s, f = 0) => bell.map((v, i) => v + AX[0][i] * d + AX[1][i] * s + AX[2][i] * f);
  const cup = (s) => ["thorax", ...along(DUMBBELL.handle / 2 + hold.up + GOBLET.palm, s * hold.out, hold.fwd)];      // the palm's middle against the top head
  // the knee bends out over the foot ("push them out in line with your toes"): the direction it bends in is turned until,
  // at the bottom, the knee joint is over the line from the heel to the second toe (below, `turn`)
  let turn = STANCE.toeOut * RAD;
  const toe = (s) => [Math.cos(turn), 0, s * Math.sin(turn)];
  let wrists = { R: cup(1), L: cup(-1) };
  const make = (pelvis, lean, back = 0) => ({
    pelvis: { x: pelvis[0], y: pelvis[1], lean: lean - back },
    spine: { lumbar: back, thorax: -lean * 0.12, neck: -lean * 0.3, head: -lean * 0.45 },      // chest tall, eyes ahead
    R: { pron: hold.pron, wrist: hold.wrist, sc: [-hold.protract, -hold.depress] }, L: { pron: hold.pron, wrist: hold.wrist, sc: [-hold.protract, -hold.depress] },
    reach: {
      legR: { ankle: [0, BODY.ankleHeight, STANCE.z], pole: toe(1), foot: { yaw: STANCE.toeOut } },
      legL: { ankle: [0, BODY.ankleHeight, -STANCE.z], pole: toe(-1), foot: { yaw: STANCE.toeOut } },
      armR: { wrist: wrists.R, pole: ["thorax", hold.ahead, -1, elbows] },        // elbows down, a little out
      armL: { wrist: wrists.L, pole: ["thorax", hold.ahead, -1, -elbows] },
    },
  });
  // Seat the pelvis so the knee and ankle are at the angles asked for (the feet stay where they are)
  const seat = (want) => {
    const k = want.knee * RAD, d = want.ankle * RAD;
    const guess = [BODY.shank * Math.sin(d) - BODY.thigh * Math.sin(k - d), BODY.ankleHeight + BODY.shank * Math.cos(d) + BODY.thigh * Math.cos(k - d) - 2];     // the side view's answer, a little low so the leg can reach
    return settle((x) => { const a = angles(solve(make(x, want.lean, want.back || 0)), "R"); return a.knee < 0.01 ? [1e3, 1e3] : [a.knee - want.knee, a.ankle - want.ankle]; }, guess);     // a leg pulled straight is out of reach: step back
  };
  // with the tuck: the bottom's tilt found so the hip stays at MATA_HIP (the knee and ankle held where asked)
  let back = 0;
  if (tuck) for (let i = 0; i < 12; i++) { const h = angles(solve(make(seat({ ...BOTTOM, back }), BOTTOM.lean, back)), "R").hip.flex; if (Math.abs(h - MATA_HIP) < 0.05) break; back = Math.max(0, back + h - MATA_HIP); }
  if (knees === "over") { const off = (a) => { turn = a; return kneeOver(solve(make(seat({ ...BOTTOM, back }), BOTTOM.lean, back))); };
    let a0 = turn, o0 = off(a0), a1 = a0 + 2 * RAD, o1 = off(a1);
    for (let i = 0; i < 12 && Math.abs(o1) > 0.02 && o1 !== o0; i++) { const a2 = a1 - (o1 * (a1 - a0)) / (o1 - o0); a0 = a1; o0 = o1; a1 = a2; o1 = off(a1); }
    turn = a1; }
  const top = seat(TOP), bottom = seat({ ...BOTTOM, back });
  // Seat the hands: move each wrist until the palm is on the dumbbell's top head. The arms ride on the chest,
  // so this is done once and holds for the whole rep.
  for (let i = 0; i < 8; i++) {
    const F = solve(make(bottom, BOTTOM.lean, back)), next = {};
    for (const side of SIDES) {
      const s = side === "L" ? -1 : 1, miss = sub(at(F, cup(s)), landmark(F, "palm", side));
      const local = [0, 1, 2].map((j) => miss[0] * F.R.thorax[0][j] + miss[1] * F.R.thorax[1][j] + miss[2] * F.R.thorax[2][j]);
      next[side] = ["thorax", ...add(wrists[side].slice(1), local)];
    }
    wrists = next;
  }
  // The way down and up (2026-12-02, with option 2): the knee and the lean move evenly between the top and the bottom,
  // and the pelvis is seated at each moment so the centre of mass (with the dumbbell) moves evenly too, from where it is
  // standing to where it is at the bottom, along the foot; the ankle is what that leaves. Until then the pelvis moved in a
  // straight line, which took the ankle 3 degrees past the bottom's on the way down; moving the ankle evenly as well put
  // the centre of mass behind the heels half-way. Just above the bottom this would bend the ankle a little past the
  // bottom's, which is all it has (Konor's mean), so there it stays at the bottom's and the centre of mass sits a little back. Each moment's seat is found once and kept. The tuck's stills (#depth,
  // option 3) keep the straight line.
  const seats = new Map(), heelToe = (F) => [landmark(F, "heel", "R")[0], landmark(F, "toe", "R")[0]];
  const comAt = (F) => { const c = centreOfMass(F, [{ kg: DUMBBELL.kg, at: at(F, ["thorax", ...bell]) }]), [h, t] = heelToe(F); return (c[0] - h) / (t - h); };
  const com0 = comAt(solve(make(bottom, BOTTOM.lean))), com1 = comAt(solve(make(top, TOP.lean)));
  const seatAt = (u) => {
    const k = Math.round(u * 1e4); let p = seats.get(k); if (p) return p;
    const knee = lerp(BOTTOM.knee, TOP.knee, u), lean = lerp(BOTTOM.lean, TOP.lean, u), com = lerp(com0, com1, u);
    p = settle((x) => { const F = solve(make(x, lean)), a = angles(F, "R"); return a.knee < 0.01 ? [1e3, 1e3] : [a.knee - knee, (comAt(F) - com) * 100]; }, mix(bottom, top, u));
    if (angles(solve(make(p, lean)), "R").ankle > BOTTOM.ankle) p = seat({ knee, ankle: BOTTOM.ankle, lean });      // never past the bottom's ankle: that is all it has
    seats.set(k, p); return p;
  };
  // the tuck through the rep: at each moment, as much as the hip would pass MATA_HIP without it
  const backAt = (p, lean) => (back ? Math.max(0, angles(solve(make(p, lean)), "R").hip.flex - MATA_HIP) : 0);
  const pose = (u) => {
    const lean = lerp(BOTTOM.lean, TOP.lean, u);
    if (!tuck) return make(u <= 0 ? bottom : u >= 1 ? top : seatAt(u), lean);
    const p = mix(bottom, top, u); return make(p, lean, u === 0 ? back : backAt(p, lean));
  };
  const bellAt = (F) => at(F, ["thorax", ...bell]);
  return {
    id: "gobletsquat", name: "Goblet Squat", focus: "Chest tall; elbows inside your knees", facts: "Beginner · One dumbbell · Loads knees",
    muscles: { main: ["quads", "glutes"], help: ["adductors", "hams"] },    // library.js; its third helper, the upper back, holds still here and isn't drawn
    sides: ["R"], hands: { R: "open", L: "open" },      // muscles are drawn on the near leg only; the far leg's would hide behind it
    pose, props: dumbbell("thorax", bell, AX), stance: STANCE, bell: { c: bell, axis: AX[0] },
    tempo: { lower: 2.0, bottom: 0.3, lift: 1.4, top: 0.7 },
    cam: { yaw: -22, pitch: 5 },
    figure: { cam: { yaw: -45, pitch: 6 }, sides: ["R", "L"], arrow: [24, 0, 0],
      say: { lift: "Drive through your feet to stand", lower: "Sit down between your heels, chest tall" },      // library.js cues, for the follow-along picture
      why: "From the front and to the right, half-way round. Both feet and both knees show, so you can see how wide the feet are and that the knees follow the toes; the side shows how deep the hips go and that the dumbbell stays at the chest. Straight from the side hides the far leg; straight from the front hides the depth." },
    closeUp: { focus: ["glutmax", "vaslat", "rectfem"], cam: { yaw: -22, pitch: 5 }, zoom: 0.9 },
    say: { lift: "Standing up: quads and glutes shorten", lower: "Lowering: quads and glutes lengthen under load" },
    view: SQUAT_VIEW,
    load: (F) => [{ kg: DUMBBELL.kg, at: bellAt(F) }],
    // what must touch what: [name, gap in cm]
    contacts: (F) => SIDES.flatMap((side) => [
      [`${side} heel on the floor`, landmark(F, "heel", side)[1]], [`${side} ball of the foot on the floor`, landmark(F, "ballIn", side)[1]],
      [`${side} palm on the dumbbell`, Math.hypot(...sub(landmark(F, "palm", side), at(F, cup(side === "L" ? -1 : 1))))],
    ]),
    // the ground under the body: the centre of mass must stay over it. [x, z] points
    support: (F) => SIDES.flatMap((side) => ["heelIn", "heelOut", "ballIn", "ballOut", "toe"].map((n) => { const p = landmark(F, n, side); return [p[0], p[2]]; })),
    feetFlat: ["R", "L"],
    // [what, value at frame F, low, high, where the range comes from]
    ranges: (F) => { const a = angles(F, "R"); return [
      ["knee flexion at the bottom", a.knee, 109.3, 140.3, "zawadka (mean +/- 1 SD, deep bodyweight squat, men)"],
      ["ankle dorsiflexion at the bottom, against what the ankle can do", a.ankle, 33.6, 44.0, "konor (weight-bearing lunge, mean +/- 1 SD); above zawadka's squatters (30.3 +/- 6.4: mean + 1.3 SD), the cost of the thighs passing level with the chest tall"],
      ["hip flexion at the bottom", a.hip.flex, 88.6, 110.6, "zawadka (mean +/- 1 SD); mata: the pelvis starts to tuck at about 110"],
    ]; },
  };
};
const squat = squatOf(SQUAT_BOTTOM);

// ---------------------------------------------------------------- Single-Arm Row
// The usual bench version: one knee and the same-side hand on a flat bench, the other foot on the floor, back
// flat and close to level; the dumbbell is pulled from a straight arm up toward the hip until the elbow is
// just above the back, the shoulder blade drawing back as it goes.
const BENCH = { top: 43, pad: 7, z: [-23, 5], x: [-42, 76] };               // [m] a flat gym bench
const row = (() => {
  const LEAN = 84;                                                          // [m] trunk close to level (82 until the shoulder centre was read from the bone meshes, 2.2 cm further back: the supporting arm then fell short of the bench)
  const ARM = { flex: [LEAN - 4, -28], abd: [6, 16], sc: [-10, 12], twist: [0, 0] };       // library.js: "Lower slowly without twisting"     // [m] start -> end of the lift
  const foot = { ankle: [-4, BODY.ankleHeight, 16], pole: [1, 0, 0.12], foot: { yaw: 8 } };
  const hand = [0, BENCH.top + (LANDMARK.palm[1] - GH[0]), -15.5];          // the wrist stands the palm's thickness above the pad
  const make = (y, u) => {
    const flex = lerp(ARM.flex[0], ARM.flex[1], u);
    return {
      pelvis: { x: 0, y, lean: LEAN },
      spine: { lumbar: 0, thorax: 0, neck: -6, head: -8, twist: lerp(ARM.twist[0], ARM.twist[1], u) },
      R: { sc: [lerp(ARM.sc[0], ARM.sc[1], u), 0], shoulder: [flex, lerp(ARM.abd[0], ARM.abd[1], u), 0], elbow: LEAN - flex + lerp(4, 2, u), pron: 90 },   // the forearm hangs straight down throughout
      L: { hip: [LEAN, 0, 0], knee: 90, ankle: -35 },
      reach: { legR: foot, armL: { wrist: hand, pole: [-1, 0, -0.35], flat: 0 } },
    };
  };
  // Seat the pelvis so the left knee rests on the bench, and put the left hand under its shoulder
  const [y] = settle((x) => [landmark(solve(make(x[0], 0)), "kneeFront", "L")[1] - BENCH.top], [BENCH.top + BODY.thigh + 5]);
  hand[0] = solve(make(y, 0.5)).P.humerusL[0];
  const pose = (u) => make(y, u);
  // a body whose supporting arm reaches less far (a person's mesh, its palm skin standing off the hand's axis): the trunk
  // tips `deg` further toward level about the knee on the bench, the hanging forearm kept plumb
  const sink = (p, deg) => ({ ...p, pelvis: { ...p.pelvis, lean: p.pelvis.lean + deg }, L: { ...p.L, hip: [p.L.hip[0] + deg, ...p.L.hip.slice(1)] }, R: { ...p.R, elbow: p.R.elbow + deg } });
  const grip = LANDMARK.grip.slice(1);
  const z0 = BENCH.z[0] + 2.5, z1 = BENCH.z[1] - 2.5, x0 = BENCH.x[0] + 2.5, x1 = BENCH.x[1] - 2.5, yt = BENCH.top - 2.5, yb = BENCH.top - BENCH.pad + 2.5;
  const leg = (x) => ({ backdrop: true, part: "bench", pts: [[x, BENCH.top - BENCH.pad, -9, 2.2], [x, 2, -9, 2.2], [x, 2, z0 - 3, 2], [x, 2, z1 + 3, 2]] });
  return {
    id: "sarow", name: "Single-Arm Row", focus: "Pull toward your hip, not your chest", facts: "Beginner · Dumbbell, bench · Easy on lower back, shoulders",
    muscles: { main: ["lats", "upperback"], help: ["biceps", "reardelts", "forearms"] },     // library.js
    sides: ["R"], hands: { R: "fist", L: "open" },
    pose, sink,
    props: [leg(BENCH.x[0] + 16), leg(BENCH.x[1] - 16),
      { backdrop: true, part: "bench", pts: [x0, x1].flatMap((x) => [z0, z1].flatMap((z) => [yt, yb].map((yy) => [x, yy, z, 2.5]))) },
      ...dumbbell("hand", grip, "z", "R")],
    tempo: { lower: 2.0, bottom: 0.3, lift: 1.3, top: 0.2 },      // no pause at the top: library.js states none (its follow-along rewrite dropped it, unsourced); 0.2 s is the turn from up to down; lowering slower than the lift ("lower it slowly")
    cam: { yaw: 38, pitch: 22 },
    figure: { cam: { yaw: 25, pitch: 15 }, sides: ["R"], arrow: [18, 0, 0],
      say: { lift: "Drive your elbow straight back", lower: "Lower slowly without twisting" },      // library.js cues
      why: "From behind and to the right, a little from above. The bench runs across the picture with the left knee and shin along it and the left hand at its far end, the right foot is on the floor beside it, and the dumbbell hangs clear of the bench and rises to the hip. From the front and to the right, the dumbbell at the bottom sits among the bench's legs and reads as if it were under the bench." },
    closeUp: { focus: ["lat", "rhomboids", "midtrap"], cam: { yaw: 46, pitch: 30 }, zoom: 0.7 },
    view: { loop: "shot", look: "now", marks: [{ kind: "ring", lm: "palm", side: "L", plane: BENCH.top, r: 6 }, { kind: "ring", lm: ["kneeFront", "kneeFront", "shinFront"], side: "L", plane: BENCH.top, r: 7 }, { kind: "print", side: "R" }] },
    surfaces: [{ y: 0 }, { y: BENCH.top, x: BENCH.x, z: BENCH.z }],
    say: { lift: "Pulling: lats and upper back shorten", lower: "Lowering: lats and upper back lengthen under load" },
    load: (F) => [{ kg: DUMBBELL.kg, at: landmark(F, "grip", "R") }],
    contacts: (F) => [
      ["R heel on the floor", landmark(F, "heel", "R")[1]], ["R ball of the foot on the floor", landmark(F, "ballIn", "R")[1]],
      ["L knee on the bench", landmark(F, "kneeFront", "L")[1] - BENCH.top], ["L palm on the bench", landmark(F, "palm", "L")[1] - BENCH.top],
    ],
    support: (F) => [...["heelIn", "heelOut", "ballIn", "ballOut", "toe"].map((n) => landmark(F, n, "R")), landmark(F, "kneeFront", "L"), landmark(F, "shinFront", "L"), landmark(F, "palm", "L")].map((p) => [p[0], p[2]]),
    feetFlat: ["R"],
    ranges: (F) => { const a = angles(F, "R"), l = angles(F, "L"), sc = pose(1).R.sc[0], sc0 = pose(0).R.sc[0]; return [
      ["shoulder extension at the top", -a.shoulder.flex, 0, 40, "aaos (40-60; the lower figure is used)"],
      ["elbow flexion at the top", a.elbow, 0, 144.6, "soucie"],
      ["shoulder blade drawn back at the top", sc, 0, 30, "clavicle (15-30)"],
      ["shoulder blade let forward at the start", -sc0, 0, 30, "clavicle (15-30)"],
      ["supporting hip flexion", l.hip.flex, 0, 130.4, "soucie"],
      ["supporting elbow flexion", l.elbow, 0, 40, "[m] a nearly straight supporting arm"],
    ]; },
    rangesAt: 1,
  };
})();

// ---------------------------------------------------------------- Box Squat to Bench
// library.js boxsquat (sources: docs/sources.md "boxsquat"): sit back until the buttocks touch a bench lightly, then stand,
// a dumbbell hanging at each side. The Focus is "Touch the bench lightly, then stand". Nobody has published joint angles
// for it (as for the goblet squat), so the bottom is set by what the text and its sources ask, each held in check.mjs:
//   the seat: the row's bench (43 cm, the IPF's 42 to 45), end-on behind him, its end just behind his heels ("Stand close
//     enough to a bench or chair to sit without looking back", Prehab Guys); "a seat that leaves your thighs about level
//     when you sit" (Healthline): sat on it normally, shins upright, his thighs are about 7 degrees from level (check.mjs)
//   the feet: "about shoulder-width apart" (Prehab Guys): the ankles as far apart as the shoulder joints [m on the
//     reading]; "toes turned slightly out", no more than 10 degrees (Myer 2014): the foot turned 13 [m] (its heel-to-toe
//     line about 7); each body's own (skin.mjs BOX_FIT.stance: wider shoulders, a wider stance, the foot turned more)
//   the shins: "allow knees to move naturally over toes" (HSS; the old "shins vertical" was dropped, sources.md): how far
//     is not set but follows from the flat back and the balance below (about 28 degrees at the ankle at the touch)
//   the lean: "Lean your chest forward a little, back straight" (Physitrack): the back flat (lumbar 0) and the hip short of
//     where the pelvis starts to tuck under (BOX.hip, under Mata 2021's 110), the chest kept up as the goblet squat's
//   the balance: "Touch the bench lightly" is a touch, not a sit: the centre of mass (with both dumbbells) stays over the
//     feet, BOX.com of the way from heel to toe [m]; that and the flat back set how far the knees travel (the ankle)
//   the way up: "push through your heels to stand, hips and shoulders together" (ACE, Myer): the knee and the lean move
//     evenly, so the hips and shoulders rise at one pace; the centre of mass moves evenly along the foot
//   the arms: "Arms by your sides, with a dumbbell in each hand": each hangs plumb from its shoulder, the elbow nearly
//     straight, the palm in, the hand as far out as the dumbbell's inner head needs to pass outside the leg (the leg as
//     tapered rods round the bones, BOX.leg [m]; check.mjs measures it on the skin)
//   the bottom: the hip joint BOX.sit cm above the seat (the seated thigh's underside under the hip joint, measured on Now's
//     posed skin in check.mjs: it touches the pad within 1 cm, "lightly")
// At the light touch his weight is over his feet and his shins lean, so his knees are lower than when he sits and the
// thighs slope about 14 degrees; sat normally on the same seat they are about 7 (check.mjs reports both).
export const BOX = { stance: BOX_FIT.stance, hip: 108, com: 0.15, sit: 13.2, elbow: 4, leg: { thigh: [9.5, 7], shank: [6.5, 4.5] }, clear: 1 };
const boxSquat = (() => {
  const STANCE = BOX.stance, TOP = { knee: 5, ankle: 1, lean: 4 };                 // standing tall [m], as the goblet squat
  const toe = (sd) => [Math.cos(STANCE.toeOut * RAD), 0, sd * Math.sin(STANCE.toeOut * RAD)];
  const legs = { legR: { ankle: [0, BODY.ankleHeight, STANCE.z], pole: toe(1), foot: { yaw: STANCE.toeOut } }, legL: { ankle: [0, BODY.ankleHeight, -STANCE.z], pole: toe(-1), foot: { yaw: STANCE.toeOut } } };
  const body = (pelvis, lean) => ({
    pelvis: { x: pelvis[0], y: pelvis[1], lean },
    spine: { lumbar: 0, thorax: -lean * 0.08, neck: -lean * 0.3, head: -lean * 0.45 },      // back flat (ribcage within 3 degrees of the pelvis), chest up, eyes ahead
    R: { pron: 90 }, L: { pron: 90 }, reach: { ...legs },
  });
  // the arms hang plumb from the shoulders, found from the body without them, and the hands out as far as the legs need;
  // with BOX_FIT.framed the shoulders where this body's frame puts them (skin.mjs BOX_FIT says why)
  const FRAME = BOX_FIT.framed ? frameOf("fittedLean") : 0;
  const reachLen = (BODY.upperArm + BODY.forearm) * Math.cos((BOX.elbow / 2) * RAD);
  // how far out from the midline the leg's surface is near a point (x, y): the bones as rods, each tapering from its top
  // radius to its bottom one, looked at over the dumbbell's length along x and its heads' height
  const HEAD = DUMBBELL.across / 2, HALF = DUMBBELL.handle / 2 + DUMBBELL.head;
  const legOut = (F, sd, x, y) => {
    let out = 0;
    for (const [a, b, [r0, r1]] of [[F.P["femur" + sd], F.P["tibia" + sd], BOX.leg.thigh], [F.P["tibia" + sd], F.P["foot" + sd], BOX.leg.shank]])
      for (let i = 0; i <= 20; i++) { const t = i / 20, q = a.map((v, j) => v + (b[j] - v) * t), r = r0 + (r1 - r0) * t;
        if (Math.abs(q[0] - x) < HALF + r && Math.abs(q[1] - y) < HEAD + r) out = Math.max(out, Math.abs(q[2]) + r); }
    return out;
  };
  const make = (pelvis, lean) => {
    const p = body(pelvis, lean), F = solve(FRAME ? { ...p, frame: FRAME } : p), arm = (sd, s) => {
      const S = F.P["humerus" + sd], x = S[0], y = S[1] - reachLen - 6, z = Math.max(Math.abs(S[2]), legOut(F, sd, x, y) + HEAD + BOX.clear);
      const w = [x, S[1] - Math.sqrt(reachLen ** 2 - (z - Math.abs(S[2])) ** 2), s * z];
      // framed: the wrist as an offset from the shoulder joint (engine.mjs reach `from`), so it is in reach with or without the frame
      return FRAME ? { from: "shoulder", wrist: sub(w, S), pole: [-1, 0, 0] } : { wrist: w, pole: [-1, 0, 0] };
    };
    return { ...p, reach: { ...p.reach, armR: arm("R", 1), armL: arm("L", -1) } };
  };
  const grip = LANDMARK.grip.slice(1), bells = SIDES.map((sd) => ({ kg: DUMBBELL.kg, sd }));
  const loadOf = (F) => bells.map((b) => ({ kg: b.kg, at: landmark(F, "grip", b.sd) }));
  const comAt = (F) => { const c = centreOfMass(F, loadOf(F)), h = landmark(F, "heel", "R")[0], t = landmark(F, "toe", "R")[0]; return (c[0] - h) / (t - h); };
  const hipY = (F) => F.P.femurR[1];
  // the bottom: for a lean, the pelvis where the hip joint is BOX.sit above the seat and the ankle at BOX.ankle; the lean
  // where the centre of mass is BOX.com along the foot
  // the bottom: the hip joint BOX.sit over the seat and the centre of mass at BOX.com along the foot (the pelvis), the lean
  // that puts the hip at BOX.hip (the back flat)
  let lean = 30, bottom = [-20, BENCH.top + BOX.sit];
  for (let i = 0; i < 12; i++) {
    bottom = settle((x) => { const F = solve(make(x, lean)), a = angles(F, "R"); return a.knee < 0.01 ? [1e3, 1e3] : [hipY(F) - (BENCH.top + BOX.sit), (comAt(F) - BOX.com) * 100]; }, bottom);
    const h = angles(solve(make(bottom, lean)), "R").hip.flex; if (Math.abs(h - BOX.hip) < 0.02) break; lean += BOX.hip - h;
  }
  const BOTTOM = { knee: angles(solve(make(bottom, lean)), "R").knee, lean };
  const top = settle((x) => { const a = angles(solve(make(x, TOP.lean)), "R"); return a.knee < 0.01 ? [1e3, 1e3] : [a.knee - TOP.knee, a.ankle - TOP.ankle]; }, [0, BENCH.top + BODY.thigh]);
  // the way down and up: the knee and the lean evenly, the pelvis seated so the centre of mass moves evenly along the foot
  const com0 = comAt(solve(make(bottom, lean))), com1 = comAt(solve(make(top, TOP.lean))), seats = new Map();
  const seatAt = (u) => {
    const k = Math.round(u * 1e4); let q = seats.get(k); if (q) return q;
    const knee = lerp(BOTTOM.knee, TOP.knee, u), ln = lerp(BOTTOM.lean, TOP.lean, u), com = lerp(com0, com1, u);
    q = settle((x) => { const F = solve(make(x, ln)), a = angles(F, "R"); return a.knee < 0.01 ? [1e3, 1e3] : [a.knee - knee, (comAt(F) - com) * 100]; }, mix(bottom, top, u));
    seats.set(k, q); return q;
  };
  const posed = new Map();
  const pose = (u) => { const k = Math.round(u * 1e4); let p = posed.get(k); if (!p) posed.set(k, p = make(u <= 0 ? bottom : u >= 1 ? top : seatAt(u), lerp(BOTTOM.lean, TOP.lean, u))); return p; };
  // the bench end-on behind him, running away from him (he sits on its end, the usual way to box squat to a flat bench;
  // turned across, its near end stood between the close view's camera and him): its end 8 cm in front of where the hip
  // joint is at the bottom [m], so the backs of the thighs touch the pad just in from its end
  const F0 = solve(pose(0)), edge = F0.P.femurR[0] + 8, wide = BENCH.z[1] - BENCH.z[0], B = { top: BENCH.top, pad: BENCH.pad, x: [edge - (BENCH.x[1] - BENCH.x[0]), edge], z: [-wide / 2, wide / 2] };
  const benchTop = { backdrop: true, part: "bench", bench: B, pts: [B.x[0] + 2.5, B.x[1] - 2.5].flatMap((x) => [B.z[0] + 2.5, B.z[1] - 2.5].flatMap((z) => [B.top - 2.5, B.top - B.pad + 2.5].map((y) => [x, y, z, 2.5]))) };
  return {
    id: "boxsquat", name: "Box Squat to Bench", focus: "Touch the bench lightly, then stand", facts: "Beginner · Bench or chair; dumbbells optional · Loads knees",
    muscles: { main: ["quads", "glutes"], help: ["adductors", "hams", "lowerback"] },     // library.js
    sides: ["R"], hands: { R: "fist", L: "fist" },
    pose, bench: B, bottom: { ...BOTTOM, pelvis: bottom },
    props: [benchTop, ...dumbbell("hand", grip, "z", "R"), ...dumbbell("hand", grip, "z", "L")],
    tempo: { lower: 2.0, bottom: 0.3, lift: 1.4, top: 0.7 },          // [m] the goblet squat's: the text gives no pace
    cam: { yaw: -22, pitch: 5 },
    figure: { cam: { yaw: -45, pitch: 6 }, sides: ["R", "L"], arrow: [24, 0, 0],
      say: { lift: "Push through your heels to stand", lower: "Push your hips back and bend your knees" },
      why: "From the front and to the right, half-way round: both feet and both knees, the dumbbells at his sides, the bench behind him." },
    closeUp: { focus: ["glutmax", "vaslat", "rectfem"], cam: { yaw: -22, pitch: 5 }, zoom: 0.9 },
    say: { lift: "Standing up: quads and glutes shorten", lower: "Lowering: quads and glutes lengthen under load" },
    // its set-up: four lines, 2 s each; from the front and to his right, high enough to see the bench behind him [m]
    view: { ...SQUAT_VIEW, setup: { yaw: -50, pitch: 14 }, setupTime: 8, enter: 0.9 },   // the bench widens the set-up, so he reaches his third later
    surfaces: [{ y: 0 }, { y: B.top, x: B.x, z: B.z }],
    load: loadOf,
    contacts: (F) => SIDES.flatMap((side) => [[`${side} heel on the floor`, landmark(F, "heel", side)[1]], [`${side} ball of the foot on the floor`, landmark(F, "ballIn", side)[1]]]),
    support: (F) => SIDES.flatMap((side) => ["heelIn", "heelOut", "ballIn", "ballOut", "toe"].map((n) => { const p = landmark(F, n, side); return [p[0], p[2]]; })),
    feetFlat: ["R", "L"],
    ranges: (F) => { const a = angles(F, "R"); return [
      ["hip flexion at the bottom, short of where the pelvis tucks", a.hip.flex, 0, 110, "mata (the tuck starts at about 110)"],
      ["ankle dorsiflexion at the bottom, against what the ankle can do", a.ankle, 0, 44.0, "konor (weight-bearing lunge, mean + 1 SD)"],
      ["knee flexion at the bottom", a.knee, 0, 137.7, "soucie"],
    ]; },
  };
})();

// ---------------------------------------------------------------- Romanian Deadlift
// library.js rdl (sources: docs/sources.md "rdl"): a dumbbell in each hand against the front of the thighs, the hips
// pushed back with the back long and the knees soft, the weights sliding down the legs until the hamstrings stop him,
// then the hips driven forward to stand tall. Nobody has published joint angles to copy (Lee 2018 measured the knee,
// below), so the bottom is set by what the text and its sources ask, each held in check.mjs:
//   the feet: "hip-width apart" (NASM): the ankles under the hip joints; the toes turned out RDL.toeOut [m] (sources.md:
//     the toe angle is unanswered)
//   the dumbbells: "against the front of your thighs": palms to the thighs, the handles across; each hand under its
//     shoulder, as far out as the two dumbbells need to pass each other [m on the reading], the hands turned in RDL.turn
//     degrees so each dumbbell lies along the front of its thigh rather than square across it, its outer head back
//     against the leg [m]; "slide the weights down your legs, close to them": the grips placed against the leg (the leg as
//     RDL.leg's tapered rods, RDL.clear from them: the rods are rough, so the clearance is set where, on Now's own skin,
//     the dumbbells touch [m]; check.mjs measures it on the skin at every moment of the rep)
//   "draw your shoulders back and down": the shoulder blades drawn back RDL.sc[0] and down RDL.sc[1] [m]
//   "soft knees" (the Focus) and "keep your shins upright" (watch 2; Nebraska, "shins remain vertical"): the knee unlocks
//     from RDL.knee[1] standing to RDL.knee[0] at the bottom, midway [m] between the two measured bottoms (Lee 2018: its
//     men were told "about 15 degrees" and bent 33.9; Lyons 2024: 42.7), and the centre of mass stays RDL.com of the way
//     from heel to toe [m; each body's own, skin.mjs RDL_FIT]; that keeps the shins within a few degrees of vertical
//   "your back long", "your eyes follow the floor ... your head in line with your spine": the lower back, ribcage, neck
//     and head all straight with the pelvis; the whole trunk turns at the hips
//   "lower until your hamstrings stop you, around mid-shin" (HSS; NASM: "typically at mid-shin height"): lowered, the
//     back long, until the grips are half way up the shin (RDL.shin; check.mjs holds them in its middle third [m]): the
//     hip flexes about 124 degrees, the trunk about level. That is where his hamstrings (semitendinosus, semimembranosus,
//     biceps femoris long head, their mean length) stop him: as long as at the end of a straight-leg raise of about 82
//     degrees (ex.slr), against ordinary young men's measured 79.4 (17.8) (SOURCES.slr), which check.mjs holds it within.
//     An earlier build stopped the hamstrings at a straight-leg raise of 65 (read through search summaries), with the
//     hands above the knees; the measured figure replaced it
//   the path: the hips go back evenly from top to bottom (the pelvis seated so they do), with the lean; the knee unlocks
//     first going down and straightens last coming up (the knee's bend eased by u ** RDL.ease [m]; 1.5 tilted the shins 5.4
//     degrees), so the hamstrings are longest at the bottom and the hips move back at every step (the dumbbells, sliding
//     back past the knee onto the shin, would otherwise pull the hips forward under a fixed balance)
//   the legs' front, for the dumbbells: tapered rods round the bones (RDL.leg, each body's own: skin.mjs RDL_FIT; the
//     default's thigh 9.5 to 4.5 cm, tapering as the square of the way down it, so it stays full to mid-thigh and narrows
//     to the knee; the shin 4 to 2.5, evenly) fitted [m] so the dumbbells touch Now's skin from the thigh down to the shin
//     without entering it; BOX.leg's rounder rods hold them 3 cm off it at the knee and the shin
export const RDL = { shin: 0.6, slrMen: [79.4, 17.8], knee: [(33.9 + 42.7) / 2, 5], ease: 1.25, com: RDL_FIT.com, toeOut: 5, sc: [10, -4], clear: -5, turn: -40, leg: RDL_FIT.leg };
const rdl = (() => {
  const TO = RDL.toeOut, TOP = { lean: 0 }, toe = (sd) => [Math.cos(TO * RAD), 0, sd * Math.sin(TO * RAD)];
  let Z = 9;
  const legs = () => ({ legR: { ankle: [0, BODY.ankleHeight, Z], pole: toe(1), foot: { yaw: TO } }, legL: { ankle: [0, BODY.ankleHeight, -Z], pole: toe(-1), foot: { yaw: TO } } });
  const body = (pelvis, lean) => ({
    pelvis: { x: pelvis[0], y: pelvis[1], lean },
    spine: { lumbar: 0, thorax: 0, neck: 0, head: 0 },                    // back long, head in line with the spine
    R: { pron: RDL.turn, sc: RDL.sc }, L: { pron: RDL.turn, sc: RDL.sc }, reach: legs(),
  });
  { const F = solve(body([-3, 93], 0)); Z = Math.abs(F.P.femurR[2]); }  // hip-width: each ankle under its hip joint
  // how far forward the front of the leg is at a height y (the bones as tapered rods, RDL.leg)
  const front = (F, sd, y) => { let f = -1e9; for (const [a, b, [r0, r1, p]] of [[F.P["femur" + sd], F.P["tibia" + sd], RDL.leg.thigh], [F.P["tibia" + sd], F.P["foot" + sd], RDL.leg.shank]]) for (let i = 0; i <= 40; i++) { const t = i / 40, q = a.map((v, j) => v + (b[j] - v) * t), r = r0 + (r1 - r0) * t ** p, dy = q[1] - y; if (Math.abs(dy) < r) f = Math.max(f, q[0] + Math.sqrt(r * r - dy * dy)); } return f; };
  const reachLen = BODY.upperArm + BODY.forearm, HEAD = DUMBBELL.across / 2;
  // the arms: each nearly straight (its wrist reachLen - 1 from the shoulder, in line with it across), its grip as far in
  // front of its leg as the dumbbell's heads need at the grip's own height; the grip's offset from the wrist (off, which
  // turns with the hand) found by posing again
  // option b (ARMS): the arm's reach for a soft elbow of LOOSE.rdlElbow degrees (engine.mjs armShape), the pose carrying the
  // player's rhythm and frame so the elbow is that soft where he is drawn (before: reachLen - 1, a 22 degree bend standing
  // and, with the rhythm, out of reach and locked straight at the bottom)
  const LOOSE_ARM = ARMS === "b", FRAME = LOOSE_ARM ? frameOf("fittedLean") : 0;
  const reachB = Math.sqrt(BODY.upperArm ** 2 + BODY.forearm ** 2 + 2 * BODY.upperArm * BODY.forearm * Math.cos(LOOSE.rdlElbow * RAD));
  const make = (pelvis, lean) => {
    let p = body(pelvis, lean); if (LOOSE_ARM) p = { ...p, rhythm: true, frame: FRAME };
    let F = solve(p);
    const off = { R: [0, -8], L: [0, -8] };
    for (let it = 0; it < (LOOSE_ARM ? 5 : 3); it++) {
      const arm = (sd, s) => {
        const S = F.P["humerus" + sd], r = LOOSE_ARM ? reachB : reachLen - 1; let wy = S[1] - r, wx = S[0];
        for (let k = 0; k < 6; k++) { wx = Math.max(S[0] - r * 0.7, front(F, sd, wy + off[sd][1]) + HEAD + RDL.clear - off[sd][0]); wy = S[1] - Math.sqrt(Math.max(1, r * r - (wx - S[0]) ** 2)); }
        return { wrist: [wx, wy, s * Math.abs(S[2])], pole: [-1, 0, 0] };
      };
      p = { ...p, reach: { ...legs(), armR: arm("R", 1), armL: arm("L", -1) } }; F = solve(p);
      for (const sd of SIDES) { const g = landmark(F, "grip", sd), w = F.P["hand" + sd]; off[sd] = [g[0] - w[0], g[1] - w[1]]; }
    }
    return p;
  };
  const grip = LANDMARK.grip.slice(1), loadOf = (F) => SIDES.map((sd) => ({ kg: DUMBBELL.kg, at: landmark(F, "grip", sd) }));
  const comAt = (F) => { const c = centreOfMass(F, loadOf(F)), h = landmark(F, "heel", "R")[0], t = landmark(F, "toe", "R")[0]; return (c[0] - h) / (t - h); };
  const HAMS = ["semiten", "semimem", "bifem"], hams = (F) => HAMS.reduce((t, k) => t + muscleLength(F, k, "R"), 0) / HAMS.length;
  // the pelvis where the knee is bent `knee` and the centre of mass is `com` along the foot, for a lean
  const seat = (knee, com, lean, x0) => settle((x) => { const F = solve(make(x, lean)), a = angles(F, "R"); return a.knee < 0.01 ? [1e3, 1e3] : [a.knee - knee, (comAt(F) - com) * 100]; }, x0);
  // the bottom: the lean at which the grips are RDL.shin of the way up the shin, from the ankle joint to the knee joint
  const upShin = (F) => (landmark(F, "grip", "R")[1] - F.P.footR[1]) / (F.P.tibiaR[1] - F.P.footR[1]);
  let lean = 86, bottom = [-24, 84];
  for (let i = 0; i < 40; i++) { bottom = seat(RDL.knee[0], RDL.com, lean, bottom); const e = upShin(solve(make(bottom, lean))) - RDL.shin; if (Math.abs(e) < 0.001) break; lean += e * 50; }
  const BOTTOM = { knee: RDL.knee[0], lean };
  // the hamstrings' stop: their length there; and the straight-leg raise that stretches them as far (lying, the knee
  // straight as standing tall), for check.mjs to hold against ordinary young men's measured ones (SOURCES.slr)
  const STOP = hams(solve(body(bottom, lean)));
  let ls = 80; const ps = [-2, 93];
  for (let i = 0; i < 40; i++) { const e = STOP - hams(solve(body(ps, ls))); if (Math.abs(e) < 0.001) break; ls += e * 4; }
  const SLR = angles(solve(body(ps, ls)), "R").hip.flex;
  // standing tall: knee RDL.knee[1], ankle 1 [m], as the squats
  const top = settle((x) => { const a = angles(solve(make(x, TOP.lean)), "R"); return a.knee < 0.01 ? [1e3, 1e3] : [a.knee - RDL.knee[1], a.ankle - 1]; }, [-2.5, 93]);
  // the way down and up: the hips back evenly, the lean evenly, the knee eased (above)
  const hipOf = (F) => (F.P.femurR[0] + F.P.femurL[0]) / 2, hx0 = hipOf(solve(make(bottom, lean))), hx1 = hipOf(solve(make(top, TOP.lean))), seats = new Map();
  // the pelvis where the knee is bent `knee` and the hip joints are `hx` forward of the ankles, for a lean
  const seatX = (knee, hx, ln, x0) => settle((x) => { const F = solve(make(x, ln)), a = angles(F, "R"); return a.knee < 0.01 ? [1e3, 1e3] : [a.knee - knee, (hipOf(F) - hx) * 10]; }, x0);
  const seatAt = (u) => {
    const k = Math.round(u * 1e4); let q = seats.get(k); if (q) return q;
    // started from the nearest moment already seated (near the top the straight line between bottom and top starts it
    // where it finds no pose)
    let near = null, dk = Infinity; for (const [j, s] of seats) if (Math.abs(j - k) < dk) { dk = Math.abs(j - k); near = s; }
    const args = [lerp(BOTTOM.knee, RDL.knee[1], u ** RDL.ease), lerp(hx0, hx1, u), lerp(BOTTOM.lean, TOP.lean, u)];
    try { q = seatX(...args, near || mix(bottom, top, u)); }
    catch (e) { let x = bottom; for (let w = 0.05; w < u; w += 0.05) x = seatAt(Math.round(w * 20) / 20); q = seatX(...args, x); }   // walked up from the bottom
    seats.set(k, q); return q;
  };
  const posed = new Map();
  const pose = (u) => { const k = Math.round(u * 1e4); let p = posed.get(k); if (!p) posed.set(k, p = make(u <= 0 ? bottom : u >= 1 ? top : seatAt(u), lerp(BOTTOM.lean, TOP.lean, u))); return p; };
  return {
    id: "rdl", name: "Romanian Deadlift", focus: "Hinge at the hips with soft knees", facts: "Beginner · Dumbbells · Loads lower back",
    muscles: { main: ["hams", "glutes"], help: ["lowerback", "forearms", "adductors"] },     // library.js
    sides: ["R"], hands: { R: "fist", L: "fist" },
    pose, bottom: { ...BOTTOM, pelvis: bottom }, stop: STOP, slr: SLR, hams,
    // for check.mjs's depth report: him posed with the knee bent `knee` and the lean at which measure(F) reaches target
    // (a study's hip angle), the centre of mass at RDL.com, the back long as in the rep
    posedAt: (knee, measure, target) => { let ln = BOTTOM.lean, x = bottom; for (let i = 0; i < 40; i++) { x = seat(knee, RDL.com, ln, x); const e = target - measure(solve(make(x, ln))); if (Math.abs(e) < 0.05) break; ln += e * 0.9; } return make(x, ln); },
    props: [...dumbbell("hand", grip, "z", "R"), ...dumbbell("hand", grip, "z", "L")],
    tempo: { lower: 2.0, bottom: 0.3, lift: 1.4, top: 0.7 },          // [m] the squats': the text gives no pace
    cam: { yaw: -15, pitch: 5 },
    figure: { cam: { yaw: -20, pitch: 6 }, sides: ["R", "L"], arrow: [24, 0, 0],
      say: { lift: "Drive your hips forward to stand tall", lower: "Push your hips back, your back long" },
      why: "From his right side, a little to the front: the hinge (the hips back, the back long, the shins upright) and the weights sliding down the front of the legs read in profile." },
    closeUp: { focus: ["bifem", "semiten", "glutmax"], cam: { yaw: 15, pitch: 5 }, zoom: 0.9 },
    say: { lift: "Standing up: hamstrings and glutes shorten", lower: "Lowering: hamstrings and glutes lengthen under load" },
    // its set-up: from the front and to his right, so the feet's width and the weights on the thighs both read [m]; the
    // reps from his right side, the hinge in profile; the close view from his right and behind (45 [m]; 60 and 70 compared:
    // there the other hand's dumbbell comes into the panel's edge), so the back of the thigh and the buttock face the
    // viewer; the window reaches 8 cm under the skin (cut.at, teach.mjs cutAtOf: the glutes and hamstrings lie 6 to 7 cm
    // under Now's skin there, so at the squats' 5 the hamstrings opened only below the shorts), so the hamstrings open
    // their length through the shorts; the on-screen mask keeps it to the muscles' outline (8, 10 and 12 compared: the same)
    view: { ...SQUAT_VIEW, whole: { yaw: -15, pitch: 6 }, setup: { yaw: -55, pitch: 12 }, close: { yaw: 45, pitch: 5 }, cut: { at: 8 } },
    surfaces: [{ y: 0 }],
    load: loadOf,
    contacts: (F) => SIDES.flatMap((side) => [[`${side} heel on the floor`, landmark(F, "heel", side)[1]], [`${side} ball of the foot on the floor`, landmark(F, "ballIn", side)[1]]]),
    support: (F) => SIDES.flatMap((side) => ["heelIn", "heelOut", "ballIn", "ballOut", "toe"].map((n) => { const p = landmark(F, n, side); return [p[0], p[2]]; })),
    feetFlat: ["R", "L"],
    ranges: (F) => { const a = angles(F, "R"); return [
      ["hip flexion at the bottom", a.hip.flex, 0, 130.4, "soucie"],
      ["knee flexion at the bottom, soft", a.knee, 0, 33.9 + 12.6, "lee (measured knee, mean + 1 SD)"],
      ["ankle at the bottom, the shin upright", Math.abs(a.ankle), 0, 5, "[m] Nebraska: shins remain vertical"],
    ]; },
  };
})();

// ---------------------------------------------------------------- Couch Stretch
// library.js couch (sources: docs/sources.md "couch"): kneeling, the back knee on a cushion, the top of that foot on the
// couch's seat behind, the front foot forward with its knee over the ankle, the hands on the front thigh; the tailbone
// tucked slightly under, then rising only as far as it stays tucked; held, breathing. Nobody has published joint angles
// for it, so the pose is built from the text and the model's limits, each choice marked:
//   the couch: a low sofa, its seat COUCH.seat cm high [m] (a 45 cm seat needs the back knee bent past the 120 degrees
//     the model's knee is defined to, Delp's tables; this one lets it stay at COUCH.knee), its front edge where the
//     shin's front touches it; it runs away from the camera, its near end just past his right foot (no arm drawn [m])
//   the cushion: COUCH.cushion cm thick [m] (a folded sofa cushion), the knee resting on it at the skin over the tibial
//     tuberosity ("padding spares your kneecap": the kneecap itself clear of it)
//   the back leg: the knee bent COUCH.knee [m] (under the model's 120 and the passive range, soucie's 137.7); the thigh's
//     slope then set by the seat's height, the foot laid level on the seat top (its top over the midfoot and the ball on it)
//   the front leg: the knee over the ankle (the knee joint plumb over the ankle joint, ACE, Acibadem), foot flat
//   the trunk: at the set-up COUCH.lean[0] degrees forward [m], the back straight, the hands resting on the front thigh;
//     "Tuck your tailbone slightly under": the pelvis tips back COUCH.tuck degrees [m] ("slightly") under a trunk that
//     stays put, the lower back rounding by as much (never arched); "Rise only as far as you can keep it tucked": the
//     trunk rises to COUCH.lean[1] degrees forward [m] with the tuck kept, the hips where they were (they turn about the
//     hip joints, so both legs stay planted and the hands stay on the thigh). How far a person rises is theirs; this is
//     the model's choice: risen to 20 degrees forward the back hip is about 13 degrees past straight, inside the 20 or so
//     usually given for the hip's extension (no measured limit for the rectus femoris at this knee angle was read: the
//     Ely test's norms were looked for and not reached), where rising tall would take it to 23
// u: 0 the set-up, HOLD_TUCK (0.5) tucked, 1 tucked and risen: the hold
//   on the skin: the knee and the foot are placed by bone landmarks (kneeFront, instep, ballTop), and the skin the player
//     draws (Now's body, the shoe on the foot) lies COUCH.skin cm beyond them, measured on the posed skin by check.mjs; so
//     the landmarks are held that far above the cushion's and the seat's tops, and the skin rests on them
//   the hands: each palm's landmark COUCH.palm cm above the top of the thigh as tapered rods (BOX.leg), set so the palm's
//     skin meets the thigh's skin (check.mjs measures it); a body whose hand rests differently adds skin.mjs COUCH_FIT.palm
export const COUCH = { seat: 42, cushion: 12, skin: { knee: 4.1, foot: 3.9 }, knee: 118, lean: [35, 20], tuck: 10, toeOut: 5, hands: [6, 17], palm: { L: -0.7, R: 1.3 } };
const couch = (() => {
  const C = COUCH, KNEE_Y = C.cushion + C.skin.knee, FOOT_Y = C.seat + C.skin.foot;       // where the landmarks are held
  let Z = 9;
  const trunkAt = (u) => { const lumbar = C.tuck * Math.min(1, u / 0.5), thorax = u <= 0.5 ? C.lean[0] : lerp(C.lean[0], C.lean[1], (u - 0.5) / 0.5); return { lumbar, lean: thorax - lumbar }; };
  const base = (pel, lean, lumbar) => ({ pelvis: { x: pel[0], y: pel[1], lean }, spine: { lumbar, thorax: 0, neck: 0, head: 0 }, R: { pron: 0 }, L: { pron: 0 } });
  { const F = solve(base([0, 93], 0, 0)); Z = Math.abs(F.P.femurR[2]); }
  // --- the back leg, at the set-up, by its angles: the pelvis seated so the knee rests on the cushion; the foot turned
  // level (ballTop and instep at one height); the thigh's slope (phi, behind plumb) so the foot's top is on the seat
  const L0 = C.lean[0];
  const direct = (pel, phi, ank) => { const p = base(pel, L0, 0); return { ...p, R: { ...p.R, hip: [L0 - phi, 0, 0], knee: C.knee, ankle: ank }, L: { ...p.L, hip: [80, 0, 0], knee: 90 } }; };
  const bisect = (g, lo, hi) => { for (let k = 0; k < 40; k++) { const m = (lo + hi) / 2; if (g(m) > 0) lo = m; else hi = m; } return (lo + hi) / 2; };
  const place = (phi) => {
    let pel = [20, 50], ank = -20;
    for (let it = 0; it < 4; it++) {
      pel = settle((x) => { const k = landmark(solve(direct(x, phi, ank)), "kneeFront", "R"); return [k[0], k[1] - KNEE_Y]; }, pel);
      ank = bisect((a) => { const F = solve(direct(pel, phi, a)); return landmark(F, "ballTop", "R")[1] - landmark(F, "instep", "R")[1]; }, -70, 10);
    }
    return { pel, ank, F: solve(direct(pel, phi, ank)) };
  };
  const phi = bisect((q) => FOOT_Y - landmark(place(q).F, "instep", "R")[1], -10, 45);
  const P0 = place(phi), F0 = P0.F, HIP = F0.P.femurR.slice(0, 2), ANKLE_R = F0.P.footR.slice(), RF = F0.R.footR;
  const footPitch = Math.atan2(RF[1][0], RF[0][0]) / RAD;
  const backLeg = { ankle: ANKLE_R, pole: [1, 0, 0], foot: { yaw: 0, pitch: footPitch } };
  // --- the pelvis for a trunk: turned about the hip joints, which stay where the set-up put them
  const seatPelvis = (lean, lumbar, x0) => settle((x) => { const F = solve(base(x, lean, lumbar)); return [F.P.femurR[0] - HIP[0], F.P.femurR[1] - HIP[1]]; }, x0);
  // --- the front leg: the knee joint plumb over the ankle joint, the foot flat
  const TO = C.toeOut * RAD, frontLeg = (x) => ({ ankle: [x, BODY.ankleHeight, -Z], pole: [Math.cos(TO), 0, -Math.sin(TO)], foot: { yaw: C.toeOut } });
  const pel0 = seatPelvis(L0, 0, P0.pel);
  const legsAt = (pel, lean, lumbar, xf) => ({ ...base(pel, lean, lumbar), reach: { legR: backLeg, legL: frontLeg(xf) } });
  const [XF] = settle((x) => { const F = solve(legsAt(pel0, L0, 0, x[0])); return [F.P.tibiaL[0] - x[0]]; }, [HIP[0] + 40]);
  // --- the hands: palms resting on the top of the front thigh, the left nearer the knee, C.hands cm from the knee joint
  // along the thigh; the top of the thigh there from the leg as tapered rods (BOX.leg) [m]; check.mjs measures the palms
  // against the posed skin
  const Fl = solve(legsAt(pel0, L0, 0, XF)), KN = Fl.P.tibiaL, HP = Fl.P.femurL, len = Math.hypot(...sub(HP, KN));
  const onThigh = (d, palm) => { const t = d / len, q = add(KN, sub(HP, KN).map((v) => v * t)), r = lerp(BOX.leg.thigh[1], BOX.leg.thigh[0], t); return [q[0], q[1] + r + palm, q[2]]; };
  const HANDS = { L: onThigh(C.hands[0], C.palm.L + COUCH_FIT.palm.L), R: onThigh(C.hands[1], C.palm.R + COUCH_FIT.palm.R) };      // skin.mjs COUCH_FIT: per body
  const make = (u) => {
    const { lumbar, lean } = trunkAt(u), pel = seatPelvis(lean, lumbar, pel0);
    let p = legsAt(pel, lean, lumbar, XF), off = { R: [0, 0, 0], L: [0, 0, 0] };
    for (let it = 0; it < 3; it++) {
      const arm = (sd, s) => ({ wrist: sub(HANDS[sd], off[sd]), pole: [-0.4, 0, s], flat: 0 });
      p = { ...p, reach: { ...p.reach, armR: arm("R", 1), armL: arm("L", -1) } };
      const F = solve(p); for (const sd of SIDES) { const q = landmark(F, "palm", sd), w = F.P["hand" + sd]; off[sd] = [q[0] - w[0], q[1] - w[1], q[2] - w[2]]; }
    }
    return p;
  };
  const posed = new Map();
  const pose = (u) => { const k = Math.round(u * 1e4); let p = posed.get(k); if (!p) posed.set(k, p = make(u)); return p; };
  // the couch: its front edge where the shin's front crosses the seat's height; the cushion under the knee
  const kf = landmark(F0, "kneeFront", "R"), sf = landmark(F0, "shinFront", "R"), cross = kf[0] + (FOOT_Y - kf[1]) / (sf[1] - kf[1]) * (sf[0] - kf[0]);
  const SOFA_AT = { seat: C.seat, edge: cross, depth: 58, back: [20, 82], z: [-160, Z + 16] };          // [m] a sofa's seat and back
  const PAD = { lo: [kf[0] - 18, 0, Z - 18], hi: [kf[0] + 18, C.cushion, Z + 18] };                    // [m] 36 cm square
  const corners = (lo, hi, r) => [lo[0] + r, hi[0] - r].flatMap((x) => [lo[1] + r, hi[1] - r].flatMap((y) => [lo[2] + r, hi[2] - r].map((z) => [x, y, z, r])));
  const RF_ = ["rectfem"], HF = ["iliacus", "psoas"], len3 = (F) => ({ rf: muscleLength(F, "rectfem", "R"), il: muscleLength(F, "iliacus", "R"), ps: muscleLength(F, "psoas", "R") });
  return {
    id: "couch", name: "Couch Stretch", focus: "Squeeze the glute of your back leg", facts: "Beginner · Couch, cushion · Loads knees",
    muscles: { main: ["quads", "hipflexors"], help: [] },     // library.js
    sides: ["R"], hands: { R: "open", L: "open" },
    pose, phi, footPitch, hipAt: HIP, frontAnkle: XF, handsAt: HANDS, lengths: len3, stretched: [...RF_, ...HF],
    couch: SOFA_AT, cushion: PAD,
    props: [
      { backdrop: true, part: "couch", couch: SOFA_AT, fit: false, pts: corners([SOFA_AT.edge - SOFA_AT.depth, 8, SOFA_AT.z[0]], [SOFA_AT.edge, SOFA_AT.seat, SOFA_AT.z[1]], 5) },
      { backdrop: true, part: "cushion", cushion: PAD, pts: corners(PAD.lo, PAD.hi, 4) },
    ],
    tempo: { lower: 0, bottom: 0, lift: 5, top: 0 },          // (the generic stages' rep: u from the set-up to the hold, the move's 2.5 + 2.5 s)
    cam: { yaw: -20, pitch: 8 },
    figure: { cam: { yaw: -20, pitch: 8 }, sides: ["R"], arrow: [0, 18, 0],
      say: { lift: "Tuck your tailbone slightly under, then rise", lower: "Back to the start" },
      why: "From his right side, a little to the front: the back knee on the cushion, the foot on the seat behind, the front shin upright and the tilt of the pelvis read in profile." },
    closeUp: { focus: ["rectfem", "iliacus", "psoas"], cam: { yaw: -10, pitch: 5 }, zoom: 0.9 },
    say: { lift: "Tucking and rising: the front of the back hip and thigh lengthen", lower: "Easing off: they shorten" },
    // the set-up from the front and to his right, the foot on the seat, the knee on the cushion and the front foot all in
    // view; the move and hold from his right side, a little to the front, the tilt in profile; the close view of the
    // front of the back hip and thigh, turned toward his front so the iliacus and psoas show beside the rectus femoris
    // (at -50 twice the hip flexors' share of the picture at -10) [m]
    view: { loop: "hold", look: "nowSquat", split: 150 / 450, whole: { yaw: -15, pitch: 6 }, setup: { yaw: -40, pitch: 12 }, close: { yaw: -50, pitch: 5 },
      enter: 0.92,           // the close view enters once he is inside his third (0.85 veils him for a few frames; check.mjs)
      setupTime: 8, hold: { moves: [2.5, 2.5], hold: 6, swap: 1.2, second: 4 },
      marks: [{ kind: "ring", lm: "kneeFront", side: "R", plane: C.cushion, r: 7 }, { kind: "ring", lm: ["instep", "ballTop"], side: "R", plane: C.seat, r: 8 }, { kind: "print", side: "L" }] },
    surfaces: [{ y: 0 }, { y: C.cushion, x: [PAD.lo[0], PAD.hi[0]], z: [PAD.lo[2], PAD.hi[2]] }, { y: C.seat, x: [SOFA_AT.edge - SOFA_AT.depth, SOFA_AT.edge], z: SOFA_AT.z }],
    load: () => [],
    contacts: (F) => [
      ["R knee on the cushion (its skin, COUCH.skin)", landmark(F, "kneeFront", "R")[1] - KNEE_Y],
      ["R top of the foot (midfoot) on the seat (the shoe's top)", landmark(F, "instep", "R")[1] - FOOT_Y], ["R top of the foot (ball) on the seat (the shoe's top)", landmark(F, "ballTop", "R")[1] - FOOT_Y],
      ["L heel on the floor", landmark(F, "heel", "L")[1]], ["L ball of the foot on the floor", landmark(F, "ballIn", "L")[1]],
    ],
    support: (F) => [...["heelIn", "heelOut", "ballIn", "ballOut", "toe"].map((n) => landmark(F, n, "L")), landmark(F, "kneeFront", "R"), landmark(F, "instep", "R")].map((q) => [q[0], q[2]]),
    feetFlat: ["L"],
    ranges: (F) => { const a = angles(F, "R"), l = angles(F, "L"); return [
      ["back knee flexion", a.knee, 0, 120, "Delp's knee (gait2392.mjs), defined to 120; under soucie's 137.7"],
      ["back hip extension at the hold", -a.hip.flex, 0, 20, "[m] short of the 20-30 usually given for the hip's extension"],
      ["back ankle pointed (plantarflexion)", -a.ankle, 0, 50, "[m] within the 40-50 usually given"],
      ["front hip flexion", l.hip.flex, 0, 130.4, "soucie"],
      ["front knee flexion", l.knee, 0, 137.7, "soucie"],
    ]; },
    rangesAt: 1,
  };
})();

// ---------------------------------------------------------------- Floor Press
// library.js floorpress (sources: docs/sources.md "floorpress"): lying on the back, knees bent and feet flat, a dumbbell
// in each hand pressed up over the shoulders, palms in; lowered until the upper arms rest on the floor, the elbows tucked
// in, the lower back kept flat. Nobody has published joint angles for it (none was found), so the pose is built from the
// text, each choice marked:
//   lying on the floor (skin.mjs restOn: the pose's `rest`): the skeleton placed so the flesh under the buttocks gives
//     FLOOR_PRESS.skin.buttocks cm and under the upper back skin.back, each body's own (skin.mjs FLOOR_SKIN: Now's mesh
//     5.5 cm of flesh under the sacrum, 2.3 under the ribs at T6, so 45% and 43% of it, under the 48 (14)% measured under
//     30% of body weight, SOURCES.flesh; another body the same shares of its own flesh);
//     the back of the head skin.head [m]; the skin then pressed flat on the floor, the bones above it (check.mjs)
//   "knees bent and feet flat": the knees bent FLOOR_PRESS.knee [m] ("at least 90", SOURCES.prehab), the feet flat,
//     hip-width, each ankle under its hip joint across
//   "keep it flat" (the low back, watch 2): the pelvis tipped back FLOOR_PRESS.tilt degrees, an average posterior tilt
//     (SOURCES.tilt), the lower back flexing as much, so the ribcage lies as it did; on Now's mesh the low back's skin
//     then lies under a centimetre off the floor (check.mjs measures it; flesh that flattens under the low back itself
//     is not modelled)
//   the shoulder blades drawn back FLOOR_PRESS.sc[0] [m] as they settle on the floor (lying, the floor pushes them back;
//     further, the blade's bone reaches the floor before the back of the shoulder does on Now's mesh)
//   "Palms in" (the Focus): the palms facing each other, the dumbbells' handles along the body: with the upper arm
//     FLOOR_PRESS.abd out from the side, a forearm in neutral (pron 90) would hold its handle along the arm's plane, as
//     far across; so each forearm is turned that much out of neutral, toward pronation (pron 90 - abd: the palm then faces
//     straight across the body, measured on the hand's frame)
//   "Elbows tucked in, not flared": each upper arm FLOOR_PRESS.abd degrees out from the side of the body (SOURCES.bowman's
//     45, against 90 flared), the arm moving in that one plane through the rep
//   "lower ... until your upper arms rest on the floor" (the floor limits the range): at the bottom the forearm upright,
//     the dumbbell over the elbow, the upper arm lowered until the skin under the elbow presses skin.elbow [m] into the
//     floor
//   "press back up over your shoulders": at the top each grip straight over its shoulder joint, the elbow bent
//     FLOOR_PRESS.topBend [m] (not locked)
// u: 0 the bottom, 1 the top. FLOOR_PRESS.fit (skin.mjs FLOOR_FIT, each body's own): the pelvis's height and the lean
// beyond the tilt, the neck, the ankles along the floor and the upper arm's slope at the bottom, solved on that body's
// posed skin for the numbers above by tools/floor-fit.mjs (check.mjs measures each on the skin); the slope with the
// player's pose, the shoulder blade's rhythm on (its shoulder then lies 0.7 cm lower than without, and the upper arm all
// but level reaches the floor). floorPressOf(fit): the exercise for another fit (the solver's)
export const FLOOR_PRESS = { knee: 100, tilt: 8.9, sc: [10, 0], abd: 45, topBend: 10, skin: { ...FLOOR_SKIN, head: 0.3, elbow: 0.3 },
  fit: FLOOR_FIT };
export const floorPressOf = (f) => {
  const P = FLOOR_PRESS;
  let Z = 9;
  const legs = () => ({ legR: { ankle: [f.ankle, BODY.ankleHeight, Z], pole: [0, 1, 0], foot: { yaw: 0 } }, legL: { ankle: [f.ankle, BODY.ankleHeight, -Z], pole: [0, 1, 0], foot: { yaw: 0 } } });
  const arm = { pron: 90 - P.abd, sc: P.sc };
  const lying = (reach = {}) => ({ pelvis: { x: 0, y: f.y, lean: -90 - P.tilt + f.lean }, spine: { lumbar: P.tilt, thorax: 0, neck: f.neck, head: 0 }, R: arm, L: arm, reach: { ...legs(), ...reach }, rest: { y: 0 } });
  { const F = solve(lying()); Z = Math.abs(F.P.femurR[2]); }           // hip-width: each ankle under its hip joint
  const ua = BODY.upperArm, fa = BODY.forearm;
  // each arm's plane: out abd degrees from the side, toward the feet; the elbow at the bottom slope degrees below the shoulder
  const dirOf = (s) => { const c = Math.cos(f.slope * RAD); return [Math.cos(P.abd * RAD) * c, -Math.sin(f.slope * RAD), s * Math.sin(P.abd * RAD) * c]; };
  // the wrist's targets as offsets from the shoulder joint where it lies (engine.mjs reach `from`), so the girdle's rhythm
  // and the body's frame, which the player adds, carry them: the grips stay over the shoulders and within reach
  const ends = Object.fromEntries(SIDES.map((sd) => {
    const s = sd === "R" ? 1 : -1, d = dirOf(s), el = d.map((v) => ua * v);
    const reach = Math.sqrt(ua * ua + fa * fa + 2 * ua * fa * Math.cos(P.topBend * RAD));
    return [sd, { bottom: [el[0], el[1] + fa, el[2]], top: [0, reach, 0], pole: [d[0], -0.3, d[2]] }];
  }));
  // the grip, not the wrist, over the shoulder at the top: the wrist moved by the grip's offset, found by posing once
  const make = (u, off = { R: [0, 0, 0], L: [0, 0, 0] }) => lying(Object.fromEntries(SIDES.map((sd) => {
    const e = ends[sd], top = e.top.map((v, i) => v - off[sd][i] * (i === 1 ? 0 : 1));
    return ["arm" + sd, { from: "shoulder", wrist: e.bottom.map((v, i) => lerp(v, top[i], u)), pole: e.pole }];
  })));
  const off = (() => { const F = solve(make(1)), o = {}; for (const sd of SIDES) { const g = landmark(F, "grip", sd), w = F.P["hand" + sd]; o[sd] = g.map((v, i) => v - w[i]); } return o; })();
  const posed = new Map();
  const pose = (u) => { const k = Math.round(u * 1e4); let p = posed.get(k); if (!p) posed.set(k, p = make(Math.max(0, Math.min(1, u)), off)); return p; };
  const grip = LANDMARK.grip.slice(1);
  return {
    id: "floorpress", name: "Floor Press", focus: "Palms in; the floor limits the range", facts: "Beginner · Dumbbells · Easy on shoulders",
    muscles: { main: ["chest", "triceps"], help: ["delts"] },     // library.js
    sides: ["R"], hands: { R: "fist", L: "fist" },
    pose, ends,
    props: [...dumbbell("hand", grip, "z", "R"), ...dumbbell("hand", grip, "z", "L")],
    tempo: { lower: 2.0, bottom: 0.4, lift: 1.4, top: 0.7 },          // [m] lowered with control, touched down lightly (a moment, no bounce)
    cam: { yaw: -30, pitch: 30 },
    figure: { cam: { yaw: -30, pitch: 30 }, sides: ["R", "L"], arrow: [0, 24, 0],
      say: { lift: "Breathe out and press back up over your shoulders", lower: "Breathe in and lower until your upper arms rest on the floor" },
      why: "From his right and above: the press over the shoulders, the elbows tucked and the floor under the upper arms." },
    closeUp: { focus: ["pecStern", "pecClav", "tricepsLat"], cam: { yaw: 60, pitch: 35 }, zoom: 0.9 },
    say: { lift: "Pressing: chest and triceps shorten", lower: "Lowering: chest and triceps lengthen under load" },
    // [m] cameras: see the stills on the prototype page
    // the close view (2026-12-03, the owner: "the chest is too zoomed in"; option A of index.html #options-floorpress):
    // from above, from his head's side and a little to his right, pulled back to his head, chin, both shoulders and both
    // dumbbells at every moment, so the chest reads as a chest and the triceps stand beside it, never over it (the margin
    // round them each body's own, skin.mjs FLOOR_VIEW). No footprints: lying, the feet are not the point
    view: { loop: "still", look: "now", split: 150 / 450, whole: { yaw: -40, pitch: 30 }, setup: { yaw: -55, pitch: 35 },
      close: { yaw: 70, pitch: 45, fit: { pts: ["vertex", "chin", "acromion", "grip"], kit: true, pad: FLOOR_VIEW.pad } },
      cut: { parts: ["humerusR"] } },
    surfaces: [{ y: 0 }],
    load: (F) => SIDES.map((sd) => ({ kg: DUMBBELL.kg, at: landmark(F, "grip", sd) })),
    contacts: (F) => SIDES.flatMap((side) => [[`${side} heel on the floor`, landmark(F, "heel", side)[1]], [`${side} ball of the foot on the floor`, landmark(F, "ballIn", side)[1]]]),
    // lying: what he rests on is his back from the shoulders to the buttocks, and his feet
    support: (F) => [...SIDES.flatMap((sd) => ["heelIn", "heelOut", "ballIn", "ballOut", "toe"].map((n) => landmark(F, n, sd))), F.P.humerusR, F.P.humerusL, F.P.femurR, F.P.femurL].map((q) => [q[0], q[2]]),
    feetFlat: ["R", "L"],
    ranges: (F) => { const a = angles(F, "R"); return [
      ["shoulder extension at the bottom (the upper arm behind the body's plane)", Math.max(0, -a.shoulder.flex), 0, 27.7 - 11.0, "gunal (active extension, a standard deviation under the mean)"],
      ["shoulder external rotation at the bottom", a.shoulder.rot, -90, 71.5 / 2, "gunal (half the passive range)"],
      ["shoulder abduction at the bottom", a.shoulder.abd, 0, 45 + 5, "bowman (45, tucked), 5 for the arm's slope"],
      ["elbow flexion at the bottom", a.elbow, 0, 144.6, "soucie"],
      ["knee flexion", a.knee, 90, 137.7, "prehab (at least 90); soucie"],
    ]; },
  };
};
const floorPress = floorPressOf(FLOOR_PRESS.fit);

export const EXERCISES = [squat, row, boxSquat, rdl, couch, floorPress];
export { BENCH, AXES };
