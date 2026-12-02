// The body: segments, joint centres, landmarks, masses, bone shapes and the outline.
//
// Coordinates (ISB): X forward, Y up, Z to the person's right; cm; origin midway between the hip joint
// centres (MIDH); standing in the anatomical position. Everything is written for the RIGHT side in these
// neutral global coordinates, as in an atlas; the left side mirrors Z.
//
// Every number says where it comes from:
//   [dL]  de Leva 1996, read from the paper's Table 4 (males)            -> SOURCES.deLeva
//   [D]   Delp 1990, read from the OpenSim Gait 2392 file (gait2392.mjs) -> SOURCES.delp
//   [M]   read from the bone meshes of the Gait 2392 and Arm26 models (gait2392.mjs, bones.mjs)
//   [A]   ANSUR II, mean of the 1,177 men 171.5-176.5 cm tall            -> SOURCES.ansur
//   [W]   Winter / Drillis & Contini segment proportions                -> SOURCES.winter
//   [m]   modelled: placed to agree with the cited points around it and the textbook description.
//         No measured coordinate exists for these; they shape the drawing, and the checks don't lean on them
//         except where muscles.mjs says so.
import { HJC, KNEE0, AJC, ASIS_MID, TUBEROSITY, SHOULDER, ELBOW, SPINE_JOINTS, VERTEBRAE as SPINE_MESH, ARM_WRAPS } from "./gait2392.mjs";
import { TSM_WRAPS } from "./tsm.mjs";

export const SOURCES = {
  deLeva: 'de Leva P (1996), "Adjustments to Zatsiorsky-Seluyanov\'s segment inertia parameters", J Biomech 29(9):1223-1230, Table 4, males (73.0 kg, 1.741 m). Read at https://ebm.ufabc.edu.br/wp-content/uploads/2013/12/Leva-1996.pdf; masses and centres of mass cross-checked against https://github.com/BMClab/BMC/blob/master/data/BSPmale_ZdeLeva.txt',
  delp: 'Delp SL et al. (1990), IEEE Trans Biomed Eng 37:757-767, as the OpenSim Gait 2392 model (CC BY 3.0). See gait2392.mjs.',
  ansur: "ANSUR II (US Army anthropometric survey, 2012), public data, men: https://tools.openlab.psu.edu/publicData/ANSUR_II_MALE_Public.csv. Means computed here for the 1,177 men with stature 171.5-176.5 cm (mean 174.0 cm, 83.9 kg).",
  winter: 'Winter DA, "Biomechanics and Motor Control of Human Movement", Fig. 4.1 (after Drillis & Contini 1966): ankle joint 0.039 of stature above the floor. Read at https://courses.grainger.illinois.edu/me481/sp2021/Anthro-Winter.pdf',
  bell: "Bell AL, Pedersen DR, Brand RA (1990), J Biomech 23(6):617-621: hip joint centre from the ASIS as a fraction of ASIS-to-ASIS width. NOT read directly (paywalled). Fractions as quoted by Kirkwood et al. 1999 (Clin Biomech 14:227: 14% medial, 30% distal, 22% posterior, which Yousefi et al. 2014 attribute to Bell 1989) and by Yousefi et al. 2014 (SDU J Nat Appl Sci 18:157, Table 2: Bell 1990 = 19.3% posterior, 14.1% medial, 30.4% distal).",
};

// ---------------------------------------------------------------- body size
export const BODY = {
  stature: 174.1, mass: 73.0,                                   // [dL] the sample's means
  thigh: 42.22, shank: 44.03, foot: 25.81,                      // [dL] HJC-KJC, KJC-AJC, heel-toe tip
  upperArm: 28.17, forearm: 26.89, hand: 8.62, handToTip: 18.79, // [dL] SJC-EJC, EJC-WJC, WJC-3rd knuckle, WJC-fingertip
  toC7: 60.33,                                                  // [dL] MIDH to cervicale (the tip of C7's spine)
  toSuprasternale: 53.19,                                       // [dL] MIDH to the notch at the top of the breastbone
  toShoulders: 51.55,                                           // [dL] MIDH to midway between the shoulder joint centres
  head: 24.29, headToGonion: 20.33,                             // [dL] vertex to cervicale; vertex to the jaw angles
  upperTrunk: 17.07, middleTrunk: 21.55, lowerTrunk: 14.57,     // [dL] suprasternale-xiphion, xiphion-navel, navel-MIDH
  ankleHeight: 6.8,                                             // [W] 0.039 x 174.1; ANSUR II's lateral malleolus is 7.2
  asisWidth: 25.57,                                             // [dL] Table 3, bispinous breadth scaled to the sample (from Clauser 1969)
};
// The plan's recalled numbers that were wrong, for the record:
//   "MIDH to C7 53.2": 53.19 is to the suprasternale; C7 is 60.33.
//   "shank 43.4": 43.40 is knee centre to lateral malleolus; to the ankle joint centre it's 44.03.
//   "ASIS (3.4, 7.2, 12) from Bell": Bell puts the hip centre 19-22% of the ASIS width behind the ASIS (4.9-5.6 cm),
//   not 14% (that is the medial fraction). The pelvis here is Delp's, whose hip centre is 7.07 cm behind,
//   6.61 below and 4.2 medial of the ASIS; check.mjs prints both.
// Stacked, de Leva's lengths stand 177.7 cm tall against the sample's 174.1 (and ANSUR II's leg heights are about
// 3.5 cm shorter). The lengths are kept as published; nothing here was stretched to hide the difference.

export const FLOOR = AJC[1] - BODY.ankleHeight;
const Y = { c7: BODY.toC7, supra: BODY.toSuprasternale, sh: BODY.toShoulders };
Y.supra -= 3.300; Y.xiph = Y.supra - BODY.upperTrunk * 0.9178; Y.navel = 14.57 + 0; Y.vertex = Y.c7 + BODY.head;

// ---------------------------------------------------------------- joints (each segment turns about its joint)
// The shoulder's centre [M]: where the arm model's shoulder sits once its trunk is laid on Gait 2392's (they share one rib
// mesh). It stands 0.36 cm above de Leva's 51.55; it was [-0.5, 51.55, 18.2], placed by hand under the acromion.
const GH = SHOULDER, EJC = ELBOW, WJC = [GH[0], EJC[1] - BODY.forearm, GH[2]];
export const JOINT = {
  pelvis: [0, 0, 0],
  // [M] the centres of the L5/S1, T12/L1 and C7/T1 discs of the trunk mesh (were [m] (-3.5, 10.5), (-5.5, 29.8), (-4.8, 60.3)).
  // The mesh's C7 stands 4 cm below de Leva's cervicale: his trunk is a different body's; both are kept as published.
  lumbar: SPINE_JOINTS.lumbar, thorax: SPINE_JOINTS.thorax, neck: SPINE_JOINTS.neck,
  head: [-2.0, Y.vertex - 13.1, 0], // [m] skull on C1, at ear level: tragion is 13.1 below the vertex [A]
  clavicle: [5.5, 49.10, 2.3],       // [m] sternoclavicular joint, beside the suprasternal notch
  scapula: [-1.0, 51.70, 17.2],      // [m] acromioclavicular joint; shoulder centre is 3.45 below the acromion [dL Table 2]
  humerus: GH, forearm: EJC, hand: WJC,
  // the ulna: the forearm before its turn (engine.mjs), for what attaches to the ulna (the triceps at the olecranon)
  ulna: EJC,
  femur: HJC, tibia: KNEE0, foot: AJC,   // [D], scaled to [dL]
};
export const PARENT = {
  lumbar: "pelvis", thorax: "lumbar", neck: "thorax", head: "neck",
  clavicle: "thorax", scapula: "clavicle", humerus: "scapula", forearm: "humerus", hand: "forearm",
  femur: "pelvis", tibia: "femur", foot: "tibia",
};
export const AXIAL = new Set(["pelvis", "lumbar", "thorax", "neck", "head"]);
export const SIDES = ["R", "L"];

// The ribcage as an ellipsoid on the thorax: where the shoulder blade glides, and (squarer) what sheets are drawn over.
// Top at the first rib (y 59), back 12 behind the hips, 13.5 to each side (chest breadth 28.8, depth 25.2 with flesh [A]).
export const RIBCAGE = { c: [-1.5, 34.11, 0], r: [10.5, 20.96, 13.5] };   // [m]

// ---------------------------------------------------------------- the spine [M]: each vertebra's body and spinous tip, from the trunk mesh
const SEG_OF = (name) => (name[0] === "L" ? "lumbar" : name[0] === "T" ? "thorax" : "neck");
export const VERTEBRAE = Object.entries(SPINE_MESH).map(([name, v]) => ({ name, seg: SEG_OF(name), c: v.body, r: name[0] === "L" ? 2.0 : name[0] === "T" ? 1.6 : 1.15, tip: v.tip }));
export const SPINOUS = Object.fromEntries(VERTEBRAE.map((v) => [v.name, [v.seg, ...v.tip]]));

// ---------------------------------------------------------------- named landmarks: [segment, x, y, z]
const ASIS = ["pelvis", ASIS_MID[0], ASIS_MID[1], 12.6];           // [D] the model's origin; z from its sartorius and TFL origins
export const LANDMARK = {
  asis: ASIS,
  vertex: ["head", -0.5, Y.vertex, 0], c7: SPINOUS.C7,
  chin: ["head", 7.5, Y.vertex - BODY.headToGonion - 1.5, 0],     // [m] the chin's point, a little below the jaw angles [dL] and forward: what a close view keeps in to say "this is his chest"
  suprasternale: ["thorax", 6.0, Y.supra, 0], xiphion: ["thorax", 9.3, Y.xiph, 0], navel: ["lumbar", 10.0, Y.navel, 0],
  acromion: ["scapula", -0.5, GH[1] + 3.45, 20.65],                // [dL] 3.45 above the shoulder centre; [A] biacromial 41.3
  heel: ["foot", AJC[0] - 5.3, FLOOR, AJC[2]],                     // [D] calcaneus 4.9 behind the ankle
  toe: ["foot", AJC[0] - 5.3 + BODY.foot, FLOOR, AJC[2] - 2.6],    // [dL] foot length
  ballIn: ["foot", AJC[0] + 13.2, FLOOR, AJC[2] - 3.4], ballOut: ["foot", AJC[0] + 11.4, FLOOR, AJC[2] + 4.6],   // [A] ball of foot 19.9 from the heel, 10.1 wide
  heelIn: ["foot", AJC[0] - 3.5, FLOOR, AJC[2] - 2.6], heelOut: ["foot", AJC[0] - 3.5, FLOOR, AJC[2] + 2.6],     // [A] heel breadth 7.2
  kneeFront: ["tibia", KNEE0[0] + TUBEROSITY[0] + 1.6, KNEE0[1] + TUBEROSITY[1], KNEE0[2]],   // skin over the tibial tuberosity [D]: what rests on a bench when kneeling
  shinFront: ["tibia", AJC[0] + 3.2, AJC[1] + 6, AJC[2]],
  // the top of the foot, what rests on a seat when the foot is laid on it upside down (the couch stretch): over the
  // midfoot and over the ball of the foot [m]; check.mjs measures them against the posed skin
  instep: ["foot", AJC[0] + 5, FLOOR + 6.5, AJC[2]], ballTop: ["foot", AJC[0] + 13, FLOOR + 3.2, AJC[2] - 1],
  palm: ["hand", WJC[0] + 2.2, WJC[1] - 6.5, WJC[2]],             // [m] middle of the palm
  grip: ["hand", WJC[0] + 1.2, WJC[1] - 7.5, WJC[2]],             // [m] where a handle sits in a closed hand
  knuckle: ["hand", WJC[0], WJC[1] - BODY.hand, WJC[2]],           // [dL] 3rd knuckle
};

// ---------------------------------------------------------------- mass [dL]: % of body mass, at the centre of mass
// A limb's centre of mass sits on the line between its joint centres; the trunk's parts and the head on the body's long axis.
const along = (a, b, f) => a.map((v, i) => v + (b[i] - v) * f);
const trunkAxis = (y) => [GH[0] * y / Y.sh, y, 0];
export const MASS = [
  { seg: "head", pct: 6.94, at: [-1.2, Y.vertex - 0.5002 * BODY.head, 0] },                       // vertex-cervicale, 50.02%
  { seg: "thorax", pct: 15.96, at: trunkAxis(Y.supra - 0.2999 * BODY.upperTrunk) },               // suprasternale-xiphion, 29.99%
  { seg: "lumbar", pct: 16.33, at: trunkAxis(Y.xiph - 0.4502 * BODY.middleTrunk) },               // xiphion-navel, 45.02%
  { seg: "pelvis", pct: 11.17, at: trunkAxis(Y.navel - 0.6115 * BODY.lowerTrunk) },               // navel-MIDH, 61.15%
  { seg: "humerus", pair: true, pct: 2.71, at: along(GH, EJC, 0.5772) },
  { seg: "forearm", pair: true, pct: 1.62, at: along(EJC, WJC, 0.4574) },
  { seg: "hand", pair: true, pct: 0.61, at: along(WJC, [WJC[0], WJC[1] - BODY.hand, WJC[2]], 0.79) },
  { seg: "femur", pair: true, pct: 14.16, at: along(HJC, KNEE0, 0.4095) },
  { seg: "tibia", pair: true, pct: 4.33, at: along(KNEE0, AJC, 0.4395) },
  { seg: "foot", pair: true, pct: 1.37, at: [AJC[0] - 5.3 + 0.4415 * BODY.foot, FLOOR + 3, AJC[2]] },   // heel-toe, 44.15%
];

// ---------------------------------------------------------------- bones [m unless noted]
// Simple shapes on purpose: a diagram, not a portrait. ball: sphere. cap: tapered capsule. hull: the skin
// stretched over a few spheres [x, y, z, r]. plate: a flat bone's outline. line: a ridge or a rib.
const hz = HJC[2], kx = KNEE0[0], ky = KNEE0[1], ax = AJC[0], ay = AJC[1];
const ribPoint = (y0, phi) => {           // a rib runs round the ribcage, dropping about 25 degrees toward the front
  const { c, r } = RIBCAGE; let y = y0, x = 0, z = 0;
  for (let k = 0; k < 5; k++) {
    const rho = Math.sqrt(Math.max(0.02, 1 - ((y - c[1]) / r[1]) ** 2));
    x = c[0] + r[0] * rho * Math.cos(phi); z = r[2] * rho * Math.sin(phi);
    y = y0 - 0.47 * (x - (c[0] - r[0] * rho));
  }
  return [x, y, z];
};
const thoracic = VERTEBRAE.filter((v) => v.name[0] === "T").reverse();      // T1 first
const RIBS = thoracic.slice(0, 10).map((v, i) => {
  const front = i < 7 ? 0.12 : 0.35 + (i - 7) * 0.22;      // ribs 1-7 reach the breastbone; 8-10 stop at the costal margin
  const pts = []; for (let k = 0; k <= 14; k++) pts.push(ribPoint(v.c[1] + 0.8, Math.PI - 0.22 - (Math.PI - 0.22 - front) * k / 14));
  return { t: "line", part: "rib", seg: "thorax", pair: true, w: 0.95, pts };
});

export const BONES = [
  // pelvis: hip bone outline through Delp's attachment sites [D] (ASIS, AIIS, posterior crest, ischial tuberosity, pubis)
  { t: "plate", part: "hipbone", seg: "pelvis", pair: true, pts: [
    [ASIS[1], ASIS[2], ASIS[3]], [4.2, 12.4, 14.0], [-0.5, 14.3, 13.2], [-4.4, 13.2, 8.4], [-6.6, 9.4, 4.6], [-6.2, 5.2, 5.2],
    [-4.6, 1.0, 5.6], [-5.9, -3.6, 6.6], [-4.4, -5.6, 5.4], [-0.8, -5.5, 2.9], [3.9, -2.2, 1.4], [5.3, -0.4, 2.2], [3.4, 1.6, 6.4], [4.2, 3.6, 9.8],
  ] },
  { t: "hull", part: "sacrum", seg: "pelvis", pts: [[-5.9, 9.6, 3.6, 1.6], [-5.9, 9.6, -3.6, 1.6], [-3.9, 9.6, 0, 2.0], [-7.6, 3.4, 0, 1.6], [-7.0, -1.2, 0, 0.8]] },
  { t: "cap", part: "pubis", seg: "pelvis", a: [4.6, -1.4, 2.0], b: [4.6, -1.4, -2.0], ra: 1.3, rb: 1.3 },
  // femur [D]: head at the hip centre, greater trochanter at the gluteus medius insertions, condyles at the knee
  { t: "ball", part: "femur", seg: "femur", pair: true, c: HJC, r: 2.4 },
  { t: "cap", part: "femur", seg: "femur", pair: true, a: HJC, b: [-1.0, -2.2, hz + 4.6], ra: 1.7, rb: 1.6 },
  { t: "ball", part: "femur", seg: "femur", pair: true, c: [-2.4, -0.9, hz + 5.9], r: 1.75 },
  { t: "cap", part: "femur", seg: "femur", pair: true, a: [-1.3, -4.5, hz + 4.8], b: [kx + 0.6, ky + 4.2, hz + 0.7], ra: 1.75, rb: 1.6 },
  { t: "hull", part: "femur", seg: "femur", pair: true, pts: [[kx + 0.3, ky + 0.2, hz - 2.4, 2.9], [kx + 0.3, ky + 0.2, hz + 2.5, 2.8], [kx + 0.5, ky + 3.6, hz + 0.4, 2.0]] },
  // tibia and fibula [D]: plateau under the knee centre, tuberosity where the patellar ligament ends, fibular head at biceps femoris
  { t: "hull", part: "tibia", seg: "tibia", pair: true, pts: [[kx + 0.2, ky - 4.4, hz - 2.4, 2.25], [kx + 0.2, ky - 4.4, hz + 2.4, 2.2], [kx + TUBEROSITY[0] - 1.1, ky + TUBEROSITY[1], hz, 1.3], [kx + 0.5, ky - 9.5, hz - 0.2, 1.8]] },
  { t: "cap", part: "tibia", seg: "tibia", pair: true, a: [kx + 0.5, ky - 9, hz - 0.2], b: [ax + 0.2, ay + 2.2, hz - 0.6], ra: 1.8, rb: 1.35 },
  { t: "hull", part: "tibia", seg: "tibia", pair: true, pts: [[ax + 0.2, ay + 1.6, hz - 0.8, 1.9], [ax, ay - 0.6, hz - 3.0, 1.3]] },
  { t: "ball", part: "fibula", seg: "tibia", pair: true, c: [-2.9, -47.9, hz + 3.5], r: 1.1 },
  { t: "cap", part: "fibula", seg: "tibia", pair: true, a: [-2.9, -48.5, hz + 3.5], b: [ax - 0.9, ay - 0.6, hz + 3.1], ra: 0.65, rb: 0.6 },
  { t: "ball", part: "fibula", seg: "tibia", pair: true, c: [ax - 0.9, ay - 0.9, hz + 3.1], r: 1.15 },      // [A] 7.4 between the malleoli
  { t: "ball", part: "patella", seg: "patella", pair: true, c: [-0.9, -0.3, 0], r: 2.0 },                   // behind the quadriceps' end point [D]
  // foot: heel to toe tip is de Leva's foot length [dL]; the ankle stands [W] above the floor
  { t: "hull", part: "foot", seg: "foot", pair: true, pts: [[ax - 3.1, FLOOR + 2.6, hz, 2.2], [ax - 0.2, ay - 1.5, hz, 2.1], [ax + 3.5, FLOOR + 3.6, hz, 1.9]] },
  { t: "hull", part: "foot", seg: "foot", pair: true, pts: [[ax + 3.5, FLOOR + 3.6, hz - 0.4, 1.9], [ax + 8.2, FLOOR + 2.6, hz - 1.6, 1.4], [ax + 8.0, FLOOR + 2.2, hz + 2.6, 1.2]] },
  { t: "cap", part: "foot", seg: "foot", pair: true, a: [ax + 8.2, FLOOR + 2.4, hz - 2.2], b: [ax + 14.4, FLOOR + 1.2, hz - 3.0], ra: 1.0, rb: 0.95 },
  { t: "cap", part: "foot", seg: "foot", pair: true, a: [ax + 8.0, FLOOR + 2.1, hz + 2.6], b: [ax + 12.6, FLOOR + 1.0, hz + 4.2], ra: 0.85, rb: 0.8 },
  { t: "cap", part: "foot", seg: "foot", pair: true, a: [ax + 14.8, FLOOR + 1.0, hz - 3.0], b: [ax + 19.6, FLOOR + 0.8, hz - 2.7], ra: 0.75, rb: 0.65 },
  { t: "cap", part: "foot", seg: "foot", pair: true, a: [ax + 13.0, FLOOR + 0.9, hz + 3.6], b: [ax + 16.6, FLOOR + 0.7, hz + 2.8], ra: 0.6, rb: 0.5 },
  // spine: a body and a spinous process per vertebra
  ...VERTEBRAE.flatMap((v) => [
    { t: "cap", part: "spinous", seg: v.seg, a: [v.c[0] - v.r * 0.6, v.c[1], 0], b: v.tip, ra: 0.5, rb: 0.42 },
    { t: "cap", part: "vertebra", seg: v.seg, a: [v.c[0], v.c[1], -0.9 * v.r], b: [v.c[0], v.c[1], 0.9 * v.r], ra: v.r * 0.82, rb: v.r * 0.82 },
  ]),
  // skull and jaw: inside the head's outline [A], jaw angles at gonion height [dL]
  { t: "hull", part: "skull", seg: "head", pts: [[-2.6, Y.vertex - 8.1, 0, 7.4], [1.2, Y.vertex - 8.8, 0, 6.6], [3.7, 72.6, 0, 3.5]] },
  { t: "hull", part: "jaw", seg: "head", pts: [[4.3, 66.0, 0, 1.8], [-0.7, 66.8, 4.2, 1.4], [-0.7, 66.8, -4.2, 1.4], [-1.0, 71.4, 4.7, 1.2], [-1.0, 71.4, -4.7, 1.2]] },
  // ribcage: ten ribs a side on the RIBCAGE ellipsoid, and the breastbone between the suprasternal notch and xiphion [dL]
  ...RIBS,
  { t: "cap", part: "sternum", seg: "thorax", a: [5.4, Y.supra - 1.2, 0], b: [8.7, Y.xiph + 0.6, 0], ra: 1.5, rb: 1.1 },
  // shoulder girdle
  { t: "cap", part: "clavicle", seg: "clavicle", pair: true, a: JOINT.clavicle, b: JOINT.scapula, ra: 0.8, rb: 0.7 },
  { t: "plate", part: "scapula", seg: "scapula", pair: true, pts: [[-5.8, 57.3, 8.2], [-7.2, 53.5, 7.6], [-8.8, 48.0, 8.2], [-10.4, 42.6, 9.2], [-6.6, 46.0, 12.6], [-2.6, 48.9, 15.6], [-1.6, 52.6, 16.2], [-3.2, 55.6, 13.2]] },
  { t: "line", part: "scapula-spine", seg: "scapula", pair: true, w: 1.1, pts: [[-7.4, 53.5, 7.6], [-5.6, 54.6, 13.5], [-3.8, 55.0, 18.4], [-0.5, GH[1] + 3.45, 20.2]] },
  // arm
  { t: "ball", part: "humerus", seg: "humerus", pair: true, c: GH, r: 2.5 },
  { t: "cap", part: "humerus", seg: "humerus", pair: true, a: [GH[0] + 0.2, GH[1] - 2.2, GH[2] + 0.8], b: [EJC[0], EJC[1] + 2.4, EJC[2]], ra: 1.35, rb: 1.1 },
  { t: "cap", part: "humerus", seg: "humerus", pair: true, a: [EJC[0], EJC[1] + 0.3, EJC[2] - 3.0], b: [EJC[0], EJC[1] + 0.3, EJC[2] + 2.8], ra: 1.2, rb: 1.1 },
  { t: "cap", part: "ulna", seg: "forearm", pair: true, a: [EJC[0] - 1.5, EJC[1] + 0.9, EJC[2] - 1.2], b: [WJC[0] - 0.3, WJC[1] + 0.6, WJC[2] - 2.1], ra: 1.0, rb: 0.6 },
  { t: "cap", part: "radius", seg: "forearm", pair: true, a: [EJC[0] + 0.5, EJC[1] - 1.4, EJC[2] + 1.6], b: [WJC[0], WJC[1] + 0.6, WJC[2] + 1.2], ra: 0.75, rb: 1.05 },
  // hand: the wrist and palm as one block, to the knuckles [dL]; fingers are left to the outline
  { t: "hull", part: "hand", seg: "hand", pair: true, pts: [[WJC[0], WJC[1] - 1.2, WJC[2] - 1.5, 1.2], [WJC[0], WJC[1] - 1.2, WJC[2] + 1.6, 1.2], [WJC[0], WJC[1] - BODY.hand + 0.4, WJC[2] - 2.9, 0.75], [WJC[0], WJC[1] - BODY.hand + 0.4, WJC[2] + 2.9, 0.75]] },
];

// A hand is drawn open or closed round a handle: hull spheres [x, y, z, r] on the hand segment
const wx = WJC[0], wy = WJC[1], wz = WJC[2];
export const HAND = {
  open: [[wx, wy - 2.2, wz - 1.0, 2.0], [wx, wy - 2.2, wz + 1.2, 2.0], [wx, wy - BODY.hand, wz - 2.9, 1.25], [wx, wy - BODY.hand, wz + 2.9, 1.25], [wx + 0.3, wy - BODY.handToTip + 1.2, wz - 2.2, 0.85], [wx + 0.3, wy - BODY.handToTip + 0.8, wz + 1.4, 0.85]],
  fist: [[wx, wy - 2.2, wz - 1.0, 2.0], [wx, wy - 2.2, wz + 1.2, 2.0], [wx + 1.4, wy - 7.4, wz - 2.2, 2.5], [wx + 1.4, wy - 7.4, wz + 2.2, 2.5]],
};

// ---------------------------------------------------------------- the outline (skin), from ANSUR II girths and breadths [A]
// A girth g gives a radius g / 2 pi. Parts are hulls of spheres so that a bent joint never opens a gap.
const g = (girth) => girth / (2 * Math.PI);
export const FLESH = [
  { part: "head", group: "head", pts: [["head", -2.6, Y.vertex - 8.1, 0, 8.1], ["head", 1.4, Y.vertex - 8.6, 0, 7.6], ["head", 4.4, 70.2, 0, 4.9], ["head", 5.1, 64.6, 0, 2.6], ["head", -0.8, 66.2, 4.4, 2.3], ["head", -0.8, 66.2, -4.4, 2.3]] },   // head length 19.9, breadth 15.4; jaw angles at [dL] gonion height
  { part: "neck", group: "trunk", pts: [["thorax", -2.8, 58.5, 0, g(43.3)], ["neck", -2.4, 68.5, 0, g(39.7) - 0.4]] },      // neck girth 39.7, at the base 43.3
  { part: "chest", group: "trunk", pts: [["thorax", 3.0, 43.5, 6.0, 8.6], ["thorax", 3.0, 43.5, -6.0, 8.6], ["thorax", -5.0, 45, 6.0, 8.3], ["thorax", -5.0, 45, -6.0, 8.3], ["thorax", -1.4, 52.5, 11.0, 5.6], ["thorax", -1.4, 52.5, -11.0, 5.6], ["thorax", 0, 33, 6.2, 8.4], ["thorax", 0, 33, -6.2, 8.4], ["thorax", -4.4, 33, 5.6, 8.0], ["thorax", -4.4, 33, -5.6, 8.0]] },   // chest breadth 28.8, depth 25.2
  { part: "waist", group: "trunk", pts: [["thorax", 0, 33, 6.2, 8.4], ["thorax", 0, 33, -6.2, 8.4], ["thorax", -4.4, 33, 5.6, 8.0], ["thorax", -4.4, 33, -5.6, 8.0], ["lumbar", 1.6, 20, 7.0, 8.6], ["lumbar", 1.6, 20, -7.0, 8.6], ["lumbar", -4.0, 20, 7.0, 8.2], ["lumbar", -4.0, 20, -7.0, 8.2], ["pelvis", 1.6, 8, 7.4, 8.6], ["pelvis", 1.6, 8, -7.4, 8.6], ["pelvis", -4.2, 8, 7.2, 8.4], ["pelvis", -4.2, 8, -7.2, 8.4]] },   // waist breadth 32.4, depth 23.6
  { part: "hips", group: "trunk", pts: [["pelvis", 1.6, 8, 7.4, 8.6], ["pelvis", 1.6, 8, -7.4, 8.6], ["pelvis", -4.2, 8, 7.2, 8.4], ["pelvis", -4.2, 8, -7.2, 8.4], ["pelvis", -5.4, -1.5, 7.6, 8.8], ["pelvis", -5.4, -1.5, -7.6, 8.8], ["pelvis", 1.4, 0.5, 8.0, 7.8], ["pelvis", 1.4, 0.5, -8.0, 7.8], ["pelvis", -1, -1, 8.6, 8.5], ["pelvis", -1, -1, -8.6, 8.5]] },   // hip breadth 34.3, buttock depth 24.4
  { part: "shoulder", group: "arm", pair: true, pts: [["thorax", -1.4, 52.5, 11.0, 5.6], ["scapula", GH[0], GH[1] - 0.6, GH[2] + 0.4, 6.6], ["humerus", GH[0], GH[1] - 7, GH[2] + 0.2, 5.6]] },   // bideltoid breadth 50.9
  { part: "upperarm", group: "arm", pair: true, pts: [["humerus", GH[0], GH[1] - 7, GH[2] + 0.2, 5.6], ["humerus", EJC[0] + 0.4, EJC[1] + 9, EJC[2], g(35.7) - 0.5], ["humerus", EJC[0], EJC[1] + 0.5, EJC[2], 4.5]] },   // biceps girth 35.7 flexed
  { part: "forearm", group: "arm", pair: true, pts: [["humerus", EJC[0], EJC[1] + 0.5, EJC[2], 4.5], ["forearm", EJC[0] + 0.3, EJC[1] - 6, EJC[2], g(30.9) - 0.2], ["forearm", WJC[0], WJC[1] + 1, WJC[2], g(17.5) + 0.1]] },   // forearm 30.9, wrist 17.5
  { part: "thigh", group: "leg", pair: true, pts: [["pelvis", -1, -1, 8.6, 8.5], ["femur", 0.6, -9, hz + 0.5, g(62.1) - 0.3], ["femur", kx + 0.6, ky + 9, hz, g(40.7) + 0.2], ["femur", kx + 0.4, ky + 0.5, hz, 5.9]] },   // thigh girth 62.1, lower thigh 40.7
  { part: "shank", group: "leg", pair: true, pts: [["tibia", kx + 0.4, ky - 2.5, hz, 5.6], ["tibia", kx - 1.6, ky - 13.5, hz, g(39.1) - 0.1], ["tibia", ax - 0.3, ay + 3, hz, g(22.8) + 0.1]] },   // calf 39.1, ankle 22.8
  { part: "foot", group: "leg", pair: true, pts: [["foot", ax - 0.3, ay + 1, hz, 3.6], ["foot", ax - 2.6, FLOOR + 2.8, hz, 2.8], ["foot", ax + 13.0, FLOOR + 1.7, hz - 3.3, 1.7], ["foot", ax + 11.6, FLOOR + 1.5, hz + 3.4, 1.5], ["foot", ax - 5.3 + BODY.foot - 1.1, FLOOR + 1.1, hz - 2.6, 1.1], ["foot", ax + 16.2, FLOOR + 1.0, hz + 2.8, 1.0], ["foot", ax + 5, FLOOR + 4.2, hz, 2.6]] },
];

// Wrapping surfaces for muscles.mjs: the thoracoscapular model's own ellipsoids, read with its paths (tsm.mjs).
//   thorax:  "Thorax", on the thorax: the back of the ribcage that the lat, rhomboids and trapezius run over
//   deltsca: "deltsca", on the shoulder blade: what the posterior deltoid wraps over behind the shoulder
// They replace the modelled ribcage (power 3) and humeral-head sphere used until 2026-11-29: with those, the rear
// deltoid slid over the top of the head past 45 degrees of flexion and turned into a flexor (check.mjs, moment arms).
//   tri:     Arm26's "TRI", on the humerus at the elbow: what the triceps' common tendon wraps over behind the elbow
//            (gait2392.mjs ARM_WRAPS; a cylinder there, an ellipsoid 20 cm along its axis here). Batch 1, the floor press
export const OBSTACLE = { thorax: TSM_WRAPS.thorax, deltsca: TSM_WRAPS.deltsca, tri: ARM_WRAPS.TRI };
// Drawing only (muscles' `drawOver`; lengths never see it): the ribcage plus the serratus over it, so a drawn sheet lies
// on the ribs rather than through them. The tsm's "Thorax" ellipsoid is smaller than the rib mesh (the lat never touches
// it in these poses), so without this the lat and rhomboids dip up to 1.1 and 1.7 cm under the ribs. Squarer than an
// ellipsoid (power 3): as an ellipsoid a fifth of the rib mesh's vertices (bones.mjs) lay outside it, at the angles of
// the ribs; at power 3 every one lies inside (they would at 1.047 times the radii). [m]
export const DRAWN_OVER = { ribs: { seg: "thorax", c: RIBCAGE.c, r: RIBCAGE.r.map((v) => v * 1.07), axes: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], power: 3 } };

export { GH, EJC, WJC, Y as LEVEL };
