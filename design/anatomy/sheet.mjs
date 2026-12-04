// Stage 7: the body as a person. Round one (commit 11d1698) put two options beside the model body; the owner took
// option 2, "evened". Round two, here: round one's option 2 as the before, against the body carried forward:
//   - the shoulder: the shoulder blade and collarbone take their share of a raised arm (engine.mjs pose.rhythm, from
//     Ludewig 2009), so the arm on the blade no longer goes the whole way
//   - the frame: MakeHuman's shoulder-width target, at the level that gives ANSUR's average shoulders (builtWide), and
//     one level broader (builtWider) beside it; the collarbones lengthen with it (skin.mjs frameOf)
//   - one skin tone: the skin texture with its broad colour evened out (tools/even-skin.py), its fine detail kept
//   - posture and hands: the arms hanging with the palms to the thighs, the fingers drawn together and softly curled at
//     rest, and the goblet's hands closed round the weight's head (person.mjs HAND, heldCylinder)
//   - the hair's edge soft (gl.mjs: a hard cut, then the fringe blended)
// person.mjs says where each piece comes from.
import { prepareFigure, drawFigure, influencesFor, bodyBuffer } from "./figure.mjs";
import { solve, at, camera } from "./engine.mjs";
import { poseBody, frameOf, PREVIEW } from "./skin.mjs";
import { LANDMARK, BODY } from "./skeleton.mjs";
import { EXERCISES, BENCH } from "./exercises.mjs";
import { kitProps } from "./kit.mjs";
import { GROUNDS, run } from "./real.mjs";
import { MODEL_BODY, prepareTeachSteps, TRUNK } from "./teach.mjs";
import { SWEEPS, SWEEP_STEPS } from "./audit.mjs";
import { loadPerson, personFrame, carrySteps, contactPoints, contactShadow, castPoints, castShadow, relaxedInfluences, heldCylinder, heldPlane, SHADOW, RELAX, HAND, HANG } from "./person.mjs";
import { BODIES, bodyMeasures } from "./bodies.mjs";

const SHADE = { ink: 0, propInk: 0.3, keyFloor: 0.1, keyBias: 0.6, ao: 0.7, propShade: 0.45, ground: [0.1, 0.09, 0.08], sky: [0.5, 0.49, 0.48] };
const STUDIO = { ...SHADE, key: { dir: [-0.2, 0.9, 0.4], col: [1, 1, 1], power: 1.05 }, fill: { dir: [0.7, 0.1, 0.7], col: [1, 1, 1], power: 0.35 }, sky: [0.52, 0.52, 0.52], soft: 4, exposure: 1.2, sss: 0.5 };
const ROUND_TWO = { head: true, whole: true, skin: "skinEven", rhythm: true, posture: true, hands: HAND, wrap: true, soft: true };
export const OPTIONS = {
  before: { label: "Before: round one's option 2", note: " (the chest at half, round one's skin tinted to today's tone, the arm raised at the shoulder joint alone, the hands MakeHuman's spread a little curled)",
    head: true, whole: true, shape: "builtChest50", skin: "skin", rhythm: false, posture: false, hands: RELAX, wrap: false, soft: false },
  after: { label: "Round two", note: ": ANSUR's average shoulders, one skin tone, the shoulder blade sharing the raise, arms and hands at rest", ...ROUND_TWO, shape: "builtWide" },
  // the model's body: stage 8's look (owner, 2026-12-01: C at half with no outline round the skin) on stage 9's B, the
  // shape fitted to ANSUR II's men (owner, 2026-12-01: "Go with B"); its rep is seen from B's own camera (teach.mjs SHAPE_REP)
  // stage 10 at half strength (owner, 2026-12-01: "after moves as smoothly as before. and yes go ahead"): the skin follows
  // the muscles under it at half, the knee and elbow keep their volume, and the free hands take the measured relaxed hand
  // step 5, the finish (owner, 2026-12-01: "The pale trainers with white socks, and the loose shorts"; hair and face as they were)
  // the light round's B (owner, 2026-12-01: "B, shadows and skin"): the body shading itself, his shadow on the bench and the
  // floor, MakeHuman's varying skin in a lighter, less orange tone
  now: { label: "Now", note: ": the shape fitted to ANSUR II's men (stage 9's B), lit as skin in a room's light, shaped at half by the muscles under it, no outline round the skin, the skin following its muscles at half as he moves, in dark trainers with pale soles (the pale on the sole's wall, the tread dark), white socks and loose shorts, the body shading itself and casting a soft shadow, the skin varying in a lighter tone, on a navy padded bench with a satin steel dumbbell, before one seamless pale backdrop", ...ROUND_TWO, lay: true, rest: true, shape: "fittedLean", relief: 0.5, moves: 0.5, hands: HANG, finish: { shoes: "dark", tread: true, socks: true, shorts: "loose" }, real: SHADE, cast: { alpha: 0.45 }, skin: "skin", tone: "#cfa58e" , kit: "studio_platesSatin", ground: "seamless" },
  // Now before step 3: pale trainers, the bench and dumbbell as blocks, the cream wall and floor
  before13: { label: "Before", note: ": Now before step 3: pale trainers, the bench and dumbbell as blocks, a cream wall and floor", ...ROUND_TWO, lay: true, rest: true, shape: "fittedLean", relief: 0.5, moves: 0.5, hands: HANG, finish: { shoes: "pale", socks: true, shorts: "loose" }, real: SHADE, cast: { alpha: 0.45 }, skin: "skin", tone: "#cfa58e"  },
  // Now before the light round's B: dressed, evenly lit in one warm tan
  before12: { label: "Before", note: ": Now before the light round, evenly lit in one warm tan", ...ROUND_TWO, lay: true, rest: true, shape: "fittedLean", real: { ink: 0 }, relief: 0.5, moves: 0.5, hands: HANG, finish: { shoes: "pale", socks: true, shorts: "loose" } },
  // Now before step 5: bare feet, the shorts painted on the skin
  before11: { label: "Before", note: ": Now before step 5, barefoot, the shorts painted on the skin", ...ROUND_TWO, lay: true, rest: true, shape: "fittedLean", real: { ink: 0 }, relief: 0.5, moves: 0.5, hands: HANG },
  // Now as it was before stage 10 (the bones alone carry the skin; the hands' resting curl a choice)
  before10: { label: "Before", note: ": Now before stage 10, the skin carried by the bones alone", ...ROUND_TWO, lay: true, rest: true, shape: "fittedLean", real: { ink: 0 }, relief: 0.5 },
  // stage 10: Now with the skin following the muscles under it as he moves (moves.mjs), at two strengths
  moves: { label: "After · the skin follows the muscles", note: ": Now with the skin carried by the muscles under it as he moves", ...ROUND_TWO, lay: true, rest: true, shape: "fittedLean", real: { ink: 0 }, relief: 0.5, moves: 1, hands: HANG },
  movesHalf: { label: "After, half strength", note: ": the same, the skin taking half of the muscles' say", ...ROUND_TWO, lay: true, rest: true, shape: "fittedLean", real: { ink: 0 }, relief: 0.5, moves: 0.5, hands: HANG },
  // Now as it was before stage 9: the same look on round two's body with ANSUR's average shoulders
  was: { label: "Before", note: ": the same look on round two's body, before stage 9 fitted it to ANSUR II", ...ROUND_TWO, lay: true, rest: true, shape: "builtWide", real: { ink: 0 }, relief: 0.5 },
  // Now as it was drawn before stage 8 (that round's A)
  drawn: { label: "A · Today", note: ": round two with the supporting hand laid flat on the bench and lying at rest on the floor", ...ROUND_TWO, lay: true, rest: true, shape: "builtWide" },
  wider: { label: "Round two, one level broader", note: ": the same with broader shoulders", ...ROUND_TWO, shape: "builtWider", only: ["front", "back"] },
  // stage 8, the first round of making him look real: A's body and poses, B lit as skin in a room's light (gl.mjs
  // REAL), C the same with the skin shaped by the muscles under it (tools/relief.mjs), at two shares of the relief
  real: { label: "B · Light and skin", note: ": A in linear light from a room-like rig, tone-mapped, the skin's sheen, scatter and creases, the arm's shadow", ...ROUND_TWO, lay: true, rest: true, shape: "builtWide", real: {} },
  relief: { label: "C · Muscle shape, gentle", note: ": B with the skin following the muscles under it, at half their relief", ...ROUND_TWO, lay: true, rest: true, shape: "builtWide", real: {}, relief: 0.5 },
  reliefFull: { label: "C · Muscle shape, full", note: ": B with the skin following the muscles under it, their whole relief", ...ROUND_TWO, lay: true, rest: true, shape: "builtWide", real: {}, relief: 1 },
  // stage 9: the look on the two shapes fitted to ANSUR II (tools/from-makehuman.py); the owner picked B
  fitted: { label: "A · In band", note: ": the shape fitted to ANSUR II's men, MakeHuman's heavier whole-body shape at 0.33 and its girth shapes", ...ROUND_TWO, lay: true, rest: true, shape: "fitted", real: { ink: 0 }, relief: 0.5 },
  fittedLean: { label: "B · Leaner", note: ": the same search with the heavier shape held to 0.2, more of the region muscle shapes kept, and the girth shapes", ...ROUND_TWO, lay: true, rest: true, shape: "fittedLean", real: { ink: 0 }, relief: 0.5 },
};
// Step 5, the finish (finish.mjs; owner's go-ahead 2026-12-01): Now with each item's options, one item at a time
const NOW_LOOK = OPTIONS.before11;          // each item tried on Now as it was before step 5
export const FINISH_OPTIONS = {
  shoesPale: { ...NOW_LOOK, label: "Pale trainers", note: ", white socks", finish: { shoes: "pale", socks: true } },
  shoesDark: { ...NOW_LOOK, label: "Dark trainers", note: ", a pale sole and white socks", finish: { shoes: "dark", socks: true } },
  shortsFitted: { ...NOW_LOOK, label: "Shorts as cloth, close", note: ": the hem 1.25 cm off the thigh", finish: { shorts: "fitted" } },
  shortsLoose: { ...NOW_LOOK, label: "Shorts as cloth, loose", note: ": the hem 2.35 cm off the thigh, as gym shorts stand", finish: { shorts: "loose" } },
  hairShort01: { ...NOW_LOOK, label: "MakeHuman's short01", note: ", in his own brown", swap: { hair: "short01" } },
  hairShort04: { ...NOW_LOOK, label: "MakeHuman's short04", note: ", in his own brown", swap: { hair: "short04" } },
  brows3: { ...NOW_LOOK, label: "MakeHuman's eyebrow003", note: ": heavier brows", swap: { brows: "eyebrow003" } },
  handsLevel: { ...NOW_LOOK, label: "The raised hand at rest", note: ": a hand pointing up takes the level hand's measured curl", hands: { ...HANG, up: "level" } },
  handsOpen: { ...NOW_LOOK, label: "The raised hand open", note: ": every free hand takes the hanging hand's measured curl", hands: { ...HANG, up: "hanging" } },
};
Object.assign(OPTIONS, FINISH_OPTIONS);
// The light round (owner, 2026-12-01: "now, improve it"; judged against the photographed frames in photo/, at the landscape
// panel's size). A: the body shades itself (the key's shadow deeper, the light from below darker, so the underside of the
// trunk, between the arm and the chest and behind the knee go dark) and casts a soft shadow on the bench, the dumbbell and
// the floor (person.mjs castShadow). B: A in MakeHuman's own varying skin, tinted to a tone nearer the photograph's,
// lighter and less orange (its skin measured 0.56 light, 0.25 saturated at this size, Now's 0.44, 0.34); the variation
// alone could not be told from A at this size. C: B under a studio's light: a large soft white light high in front, a
// neutral room, more exposure and less of the warm scatter. Every figure here is a choice of look [m], not a measure.
export const LIGHT_OPTIONS = {
  lightA: { ...OPTIONS.before12, label: "A · Shadows", note: ": the body shading itself, and a soft shadow on the bench and the floor", real: SHADE, cast: { alpha: 0.45 } },
  lightB: { ...OPTIONS.before12, label: "B · Shadows and skin", note: ": A with a varying skin in a lighter, less orange tone", real: SHADE, cast: { alpha: 0.45 }, skin: "skin", tone: "#cfa58e" },
  lightC: { ...OPTIONS.before12, label: "C · Studio light", note: ": B under a large soft white light high in front", real: STUDIO, cast: { alpha: 0.5 }, skin: "skin", tone: "#cfa58e" },
};
Object.assign(OPTIONS, LIGHT_OPTIONS);
// Step 3 (2026-12-01): the shoes, the bench and dumbbell (kit.mjs), and the ground, each tried on Now with the owner's
// light (B), one change at a time; "kit" draws kit.mjs's bench and dumbbell in place of the exercise's own (his pose,
// hands and framing keep the exercise's), "ground" paints another ground (GROUND_LOOKS)
export const STEP3_OPTIONS = {
  // the close of the round (2026-12-02): the chosen kit's dumbbell heads, as the round showed them (round, 5 mm edges,
  // chrome: they read as cubes), and tried again: round with wide edges, six-sided, and two plates face to face, in satin
  // steel; the owner's picks with each
  headRound: { ...OPTIONS.before13, label: "Round, satin", note: ": round heads with 1.8 cm edges, satin steel", kit: "studio_roundSatin" },
  headHex: { ...OPTIONS.before13, label: "Six-sided, satin", note: ": six-sided heads, corners on the same 10.2 cm, satin steel", kit: "studio_hexSatin" },
  headPlates: { ...OPTIONS.before13, label: "Two plates, satin", note: ": each head two plates face to face, satin steel", kit: "studio_platesSatin" },
  shoeDark: { ...OPTIONS.before13, label: "Dark pair, pale sole", note: ": the dark trainers with the pale sole from the finish round, white socks", finish: { ...OPTIONS.before13.finish, shoes: "dark" } },
  shoeSole: { ...OPTIONS.before13, label: "Pale pair, dark sole", note: ": the pale trainers on a charcoal sole, white socks", finish: { ...OPTIONS.before13.finish, shoes: "paleDarkSole" } },
  shoeSock: { ...OPTIONS.before13, label: "Pale pair, dark sole, grey socks", note: ": the pale trainers on a charcoal sole, mid-grey socks", finish: { ...OPTIONS.before13.finish, shoes: "paleDarkSole", socks: "grey" } },
  kitStudio: { ...OPTIONS.before13, label: "Navy pad, black frame, chrome", note: ": the bench and dumbbell remade to real dimensions: a navy vinyl pad on a black steel frame, a chrome dumbbell", kit: "studio" },
  kitIron: { ...OPTIONS.before13, label: "Black pad, grey frame, cast iron", note: ": the bench and dumbbell remade to real dimensions: a black vinyl pad on a grey-painted steel frame, a dark cast-iron dumbbell", kit: "iron" },
  groundSeamless: { ...OPTIONS.before13, label: "Seamless pale", note: ": one pale cool backdrop curving from floor to wall, no line", ground: "seamless" },
  groundDark: { ...OPTIONS.before13, label: "Dark", note: ": one graphite backdrop curving from floor to wall, no line", ground: "dark" },
};
// my picks together, played as the round's loop
STEP3_OPTIONS.pick3 = { ...OPTIONS.before13, label: "My picks together", note: ": the dark pair, the navy bench with the chrome dumbbell, the seamless pale ground", finish: STEP3_OPTIONS.shoeDark.finish, kit: "studio", ground: "seamless" };
Object.assign(OPTIONS, STEP3_OPTIONS);
// Step 4 (2026-12-02): how he moves in the row. Now's pose already moves the shoulder blade (Ludewig 2009's rhythm with
// the arm's elevation, and the collarbone drawn back from 10 degrees forward to 12 back [m]) and keeps the forearm plumb, so
// the weight goes up and back toward the hip; the rest of him is still, as library.js asks (no twisting, no swinging).
// What these change is only when he is where: Now poses the rep at 36 positions from bottom to top, so near each end,
// where the weight moves slowly, one position holds for several frames and then steps; these pose it at moments evenly
// spaced in time (teach.mjs sc.motion), with the speed easing in and out as Now's ("smooth") or as the minimum-jerk
// profile (engine.mjs EASES)
export const STEP4_OPTIONS = {
  moveEven: { ...OPTIONS.now, label: "Posed 30 times a second", note: ": Now's movement and timing, posed at moments evenly spaced in time, 30 a second, instead of at 36 positions", motion: { fps: 30 } },
  moveJerk: { ...OPTIONS.now, label: "And minimum-jerk timing", note: ": posed 30 times a second, the weight speeding up and slowing down as the minimum-jerk profile (Flash & Hogan 1985)", motion: { fps: 30, timing: "minjerk" } },
  // the close (2026-12-02): Now's timing stays. The dark pair's foot on the bench, its sole to the camera, read as a white
  // shoe: Now keeps the pale to the sole's side wall, its underside the upper's dark (finish.mjs FINISH.shoes.tread); before14 is Now as it was
  before14: { ...OPTIONS.now, label: "Before", note: ": the dark pair with the whole sole pale, its underside too", finish: { ...OPTIONS.now.finish, tread: false } },
};
Object.assign(OPTIONS, STEP4_OPTIONS);
// Step 5 (2026-12-02): the goblet squat as the same man. Nothing of Now is chosen again; the one thing the squat needs that
// the row did not: the opening (teach.mjs cutPaint) opens on the trunk only, and the squat's main muscles, the quadriceps,
// are on the thigh, so this lets it open on the near thigh too (the far one is behind it)
export const STEP5_OPTIONS = {
  cutThigh: { ...OPTIONS.now, label: "The opening on the thigh too", note: ": Now, its opening allowed on the near thigh as well as the trunk", cutParts: ["femurR"] },
};
Object.assign(OPTIONS, STEP5_OPTIONS);
// step 6 (2026-12-02): how the opening meets the shorts, with both thighs opened (front-on, one opened thigh looks
// lopsided): as step 5 (cut where a muscle covers the pixel), cut cleanly along the window's own contour with the skin's
// rim, or the shorts kept over the window, see-through (gl.mjs SHEER), their outline drawn
const BOTH = ["femurR", "femurL"];
export const STEP6_OPTIONS = {
  cutBoth: { ...STEP5_OPTIONS.cutThigh, label: "As step 5", note: ": the shorts cut where a working muscle is behind them on screen", cutParts: BOTH },
  cleanCut: { ...STEP5_OPTIONS.cutThigh, label: "A clean cut", note: ": the shorts cut along the opening's own line, with the skin's raised edge", cutParts: BOTH, clothCut: "clean" },
  sheer: { ...STEP5_OPTIONS.cutThigh, label: "See-through shorts", note: ": the shorts kept over the opening, see-through, their outline drawn", cutParts: BOTH, clothCut: "sheer" },
};
Object.assign(OPTIONS, STEP6_OPTIONS);
// step 7 (2026-12-02): simpler ways to show the hip and thigh (the owner: the see-through shorts "way too busy"): the
// shorts as part of the body's surface, so one window with one raised edge cuts through cloth and skin alike. Painted:
// the shorts as stage 6 painted them on the skin (no cloth: nothing stands off the thigh, no hem); fitted: the finish
// round's close cloth (the hem 1.25 cm off the thigh), cut along the window's own line
const NO_CLOTH = { ...STEP5_OPTIONS.cutThigh.finish }; delete NO_CLOTH.shorts;
export const STEP7_OPTIONS = {
  painted: { ...STEP6_OPTIONS.cutBoth, label: "Shorts on the skin", note: ": the shorts painted on the skin as stage 6 had them, so one window cuts skin and shorts alike, with one raised edge", finish: NO_CLOTH },
  fittedClean: { ...STEP6_OPTIONS.cleanCut, label: "Close-fitting shorts, a clean cut", note: ": the finish round's close cloth, cut along the opening's own line", finish: { ...STEP5_OPTIONS.cutThigh.finish, shorts: "fitted" } },
  fittedNow: { ...OPTIONS.now, label: "Now in close-fitting shorts", note: ": Now, its shorts the finish round's close cloth", finish: { ...OPTIONS.now.finish, shorts: "fitted" } },
  paintedNow: { ...OPTIONS.now, label: "Now with the shorts on the skin", note: ": Now, its shorts painted on the skin", finish: NO_CLOTH },
};
Object.assign(OPTIONS, STEP7_OPTIONS);
// step 7 closed (2026-12-02, the owner: "Yes, option 3"): Now wears the shorts painted on the skin on every exercise,
// so he is one man everywhere, and the squat in Now is B with option 3 (index.html NOW_SQUAT). looseNow is Now as it
// was, kept for the history's comparisons (steps 3 to 7 drew Now in the loose cloth)
OPTIONS.looseNow = { ...OPTIONS.now, label: "Now as it was", note: ": in the loose cloth shorts, before step 7" };
OPTIONS.now = { ...OPTIONS.now, note: OPTIONS.now.note.replace("white socks and loose shorts", "white socks and shorts painted on the skin (step 7)"), finish: NO_CLOTH };
// the squat's opening on both thighs (step 6), in Now's shorts: as STEP7_OPTIONS.painted
OPTIONS.nowSquat = { ...OPTIONS.now, label: "Now", note: ": the opening on both thighs as well as the trunk", cutParts: BOTH };
// the tendons in the opening: the paper ground draws a tendon in a pale tint of the muscles' green (real.mjs
// GROUNDS.paper.gl), so the gluteus maximus' and medius' tendons at the hip read as a pale patch; this draws them in a
// deeper tint of the same green, so they read as the muscles' ends (tried; the owner kept them pale, 2026-12-02)
// the woman (2026-12-02, a first look, the owner: "the next round is the woman"): Now's look, finish and kit with her in
// his place, in one of her three builds (tools/from-makehuman.py) and one of three cuts of top (person.mjs TOP_CUTS),
// painted on the skin with the shorts; her own head's pieces (person-head-<shape>.mjs), no swapped hair
export const WOMAN_BUILDS = {
  womanToned: { label: "Toned", note: "MakeHuman's young woman, the muscle slider seven tenths of the way up, the stomach a little toned: lean, who trains for health" },
  womanAthletic: { label: "Athletic", note: "the muscle slider at the top, the shoulders, thighs, calves and glutes a little fuller, the stomach toned: who lifts and runs" },
  womanStrong: { label: "Strong", note: "the muscle slider at the top with 45 per cent of MakeHuman's heavier build, fuller shoulders, arms, back, thighs and glutes: who lifts heavy" },
};
export const WOMAN_TOPS = { full: "a crop top with a full back", racer: "a racer-back top", low: "a low-back top" };
for (const [shape, b] of Object.entries(WOMAN_BUILDS)) for (const top of Object.keys(WOMAN_TOPS)) {
  const o = { ...OPTIONS.now, shape, top, swap: null, label: b.label, note: `: ${b.note}; in ${WOMAN_TOPS[top]} and the shorts, painted on the skin` };
  OPTIONS[`${shape}_${top}`] = o;
  OPTIONS[`${shape}_${top}_squat`] = { ...o, cutParts: OPTIONS.nowSquat.cutParts };
}
OPTIONS.nowSquatTendon = { ...OPTIONS.nowSquat, label: "Tendons in a deeper green", note: ": the tendons drawn in a deeper tint of the muscles' green", tendon: { tendon: "#93dcba", tendonShade: "#5f9f84" } };
OPTIONS.nowRowTendon = { ...OPTIONS.now, label: "Tendons in a deeper green", note: OPTIONS.nowSquatTendon.note, tendon: OPTIONS.nowSquatTendon.tendon };
// the grounds [m]: one backdrop, lightest where the floor turns up into the wall (where a sweep catches the most light)
// and darker towards the top of the panel and towards the camera; no horizon line. ink: the colour of the panel's text
export const GROUND_LOOKS = {
  seamless: { stops: [[0, "#d9dee0"], [0.5, "#e8ebec"], [1, "#d6dbdd"]], ink: null },
  dark: { stops: [[0, "#24272c"], [0.5, "#3a3e44"], [1, "#2a2d32"]], ink: "#e9e6df" },
};
// a ground's painter for drawFigure: the gradient's middle stop at the floor's back edge (y0)
const groundOf = (o) => {
  const G = GROUND_LOOKS[o.ground]; if (!G) return null;
  return (ctx, sc, y0) => {
    const g = ctx.createLinearGradient(0, 0, 0, sc.H), m = Math.max(0.05, Math.min(0.95, y0 / sc.H));
    for (const [t, c] of G.stops) g.addColorStop(t === 0.5 ? m : t, c);
    ctx.fillStyle = g; ctx.fillRect(0, 0, sc.W, sc.H);
  };
};
// the person a look needs loaded (loadPerson's options)
// the picked man's &hair=thin preview (skin.mjs PREVIEW): his own hair pulled in towards his scalp (tools/thin-hair.mjs)
const swapOf = (o) => (PREVIEW.hair === "thin" && o.shape === "fittedLean" ? { ...(o.swap || {}), hair: "short02thin" } : o.swap || null);
export const personOf = (option) => { const o = OPTIONS[option]; return { body: true, shape: o.shape, skin: o.skin, relief: !!o.relief, moves: !!o.moves, swap: swapOf(o) }; };
// a look's own settings for the skin's light (gl.mjs REAL), copied per scene so the page can change one panel's
const realOf = (o) => (o.real ? { ...MODEL_BODY.look, ...(o.tone ? { skin: o.tone } : {}), real: { ...o.real } } : MODEL_BODY.look);
// the blending the options use: linear. With the shoulder blade turning under the raised arm, linear's wedge down the
// side of the chest shrinks to a short crease at the armpit; dual quaternions still fold the skin there into a flap
// for the arm straight overhead (the close-ups on the page)
export const PERSON_BLEND = { mode: "linear" };

const squat = EXERCISES.find((e) => e.id === "gobletsquat"), row = EXERCISES.find((e) => e.id === "sarow");
const STAND_Y = -at(solve({ pelvis: { x: 0, y: 0 } }), LANDMARK.heel, "R")[1];
// the arms at rest [m]: hanging a little forward of the trunk and a little out from it, the elbows soft, the forearms
// turned so the palms face the thighs (pron 90 is mid-way: the thumb forward)
const REST_ARM = { shoulder: [5, 6, 0], elbow: 10, pron: 85 };
const arms = (o, extra = {}) => (o.posture ? { R: { ...REST_ARM, ...extra.R }, L: { ...REST_ARM, ...extra.L } } : { ...(extra.R ? { R: extra.R } : {}), ...(extra.L ? { L: extra.L } : {}) });
const stand = (o, extra = {}) => ({ pelvis: { x: 0, y: STAND_Y }, ...extra, ...arms(o, extra) });
// the hip hinge: the trunk 60 degrees forward [m], the hips pushed back over heels a little ahead of them, the knees soft
// (the feet reach the floor wherever the pelvis is), the arms hanging straight down
const HINGE = { lean: 60, back: -16, drop: 7 };
const hinge = (o) => {
  const arm = { shoulder: [HINGE.lean, 0, 0], ...(o.posture ? { pron: 85, elbow: 6 } : {}) };
  return { pelvis: { x: HINGE.back, y: STAND_Y - HINGE.drop, lean: HINGE.lean }, spine: { neck: -10, head: -15 }, R: arm, L: arm,
    reach: { legR: { ankle: [0, BODY.ankleHeight, 9], pole: [1, 0, 0.1] }, legL: { ankle: [0, BODY.ankleHeight, -9], pole: [1, 0, -0.1] } } };
};
// lying on the back, the arms pressed straight up (as at the top of a floor press): the pelvis turned about 90 degrees
// back, then lowered until the lowest point of the body is on the floor (placed() below). Round one's lay on the shoulder
// blades and buttocks with the low back arched and the calves in the air; round two's first try (lumbar 10, lean -92,
// hip -8, ankle -20, chosen from side views) rested on the calves alone and sloped, the upper back 3.5 cm up, the
// buttocks 4.6, the heels 1.7, the head 16 (SUPINE_TWO, kept for round two's panels). Option `rest`, Now's [m]: fitted to the mesh: the lowest skin (|z| < 14 cm) under the head,
// upper back, buttocks, calves and heels, and the deepest gap under the low back, the angles searched within easy
// ranges (neck -16 to 10, feet pointed 15 to 30, knees 0 to 12) for the contacts on the floor, the low back within 1.5
// and the head near it. Found: back, buttocks and heels 0 to 0.1, calves 0.6, head 2.9 (the neck at its limit); the
// low back's arch stays 4.0 deep whatever the angles (the mesh's own lumbar curve, in the skin, which the one lumbar
// joint cannot flatten; flesh settling on the floor is the roadmap's)
const SUPINE = { lumbar: 13, thorax: -9.5, lean: -90.5, hip: 1.5, knee: 11.5, ankle: -28.5, neck: -16, head: -9.5 };
const SUPINE_TWO = { lumbar: 10, thorax: 0, lean: -92, hip: -8, knee: 0, ankle: -20, neck: 0, head: 6 };     // round two's, kept for its panels
// Stage 9: the shapes fitted to ANSUR II carry more buttock and less chest than Now's, so Now's angles left them resting on
// the buttocks alone (A: the upper back 5.6 cm up, the heels 4.4). The same fit, searched again on each one's own mesh
// (the same ranges, a grid over the low back, upper back, neck and tilt, then one angle at a time): A's back, buttocks and
// heels 0 to 0.4 cm off the floor, the head 0.1, the calves 3.6 and the low back's arch 6.0 deep; B's 0 to 0.3, the head
// 0.1, the calves 3.7, the arch 4.5. The bigger buttocks open the arch under the low back, as they do on a real man.
const SUPINE_FOR = { fitted: { lumbar: 4, thorax: -18, lean: -88, hip: 1, knee: 12, ankle: -15, neck: 8, head: -9 },
  fittedLean: { lumbar: -4, thorax: -4, lean: -88, hip: 1.5, knee: 12, ankle: -19, neck: 0, head: -6 } };
const supine = (o) => {
  const arm = { shoulder: [90, 0, 0], pron: 90 }, q = o.rest ? SUPINE_FOR[o.shape] || SUPINE : SUPINE_TWO, leg = o.posture ? { hip: [q.hip, 0, 0], knee: q.knee, ankle: q.ankle } : {};
  return { pelvis: { x: 0, y: 12, lean: o.posture ? q.lean : -90 }, spine: o.posture ? { lumbar: q.lumbar, thorax: q.thorax, neck: q.neck, head: q.head } : { head: 6 }, R: { ...arm, ...leg }, L: { ...arm, ...leg } };
};
// the arms raised: round one raised it at the shoulder joint with the collarbone up 20 degrees (its own fix); round two
// leaves the girdle to the rhythm
const raised = (o, R, L) => stand(o, o.rhythm ? { R, ...(L ? { L } : {}) } : { R: { sc: [0, 20], ...R }, ...(L ? { L: { sc: [0, 20], ...L } } : {}) });
export const POSES = {
  front: { label: "Standing, from the front", ex: null, pose: (o) => stand(o), cam: { yaw: -72, pitch: 6 } },
  back: { label: "Standing, from behind", ex: null, pose: (o) => stand(o), cam: { yaw: 108, pitch: 6 } },
  overhead: { label: "Right arm straight overhead", ex: null, pose: (o) => raised(o, { shoulder: [170, 0, 0] }), cam: { yaw: -62, pitch: 6 }, close: { lm: "humerus", side: "R", zoom: 3.2 } },
  side: { label: "Right arm out to the side at shoulder height", ex: null, pose: (o) => raised(o, { shoulder: [0, 90, 0], pron: 90 }), cam: { yaw: -40, pitch: 6 }, close: { lm: "humerus", side: "R", zoom: 3.2 } },
  press: { label: "Both arms pressed overhead", ex: null, pose: (o) => raised(o, { shoulder: [15, 165, 0] }, { shoulder: [15, 165, 0] }), cam: { yaw: -30, pitch: 6 }, close: { lm: "humerus", side: "R", zoom: 3.2 } },
  forward: { label: "Both arms forward at shoulder height", ex: null, pose: (o) => raised(o, { shoulder: [90, 0, 0], pron: 90 }, { shoulder: [90, 0, 0], pron: 90 }), cam: { yaw: -62, pitch: 6 } },
  squat: { label: "The bottom of the goblet squat", ex: squat, pose: () => squat.pose(0), cam: squat.figure.cam, close: { lm: "femur", side: "R", zoom: 3.2 } },
  hinge: { label: "A hip hinge", ex: null, pose: hinge, cam: { yaw: -22, pitch: 6 } },
  supine: { label: "On the back, the arms pressed up", ex: null, pose: supine, cam: { yaw: -28, pitch: 16 }, floor: true },
  rowtop: { label: "The top of the row", ex: row, pose: () => row.pose(1), cam: row.figure.cam },
};
// an option's own pose: the shoulder rhythm and the frame added to whatever the pose or exercise asks
// LAY: a flat hand bearing weight (the row's hand on the bench), set on the surface by this mesh's palm rather than by
// the figure's palm landmark. MakeHuman's palm skin is not parallel to the hand's axis: posed level, the palm stood 1.4
// to 3.3 cm off the bench and the fingers 3 to 4, propped on a thumb sunk 1.2 cm in. Pitched `tilt` degrees, fingers
// down, the palm and fingers lie level, about 1 cm up; the straight arm cannot reach lower, so the trunk sinks `sink`
// degrees about the knee on the bench (the exercise's own sink). The palm's skin then lies within 0.5 cm of the pad,
// the fingers within 1.2 and the thumb 1 to 2 up (relaxedInfluences lays them; heldPlane). Found by mapping the posed
// mesh's underside on a 2 cm grid. Option `lay` (Now's; round two's panels keep their hand as it was)
const LAY = { tilt: 13, sink: 1 };
const laid = (reach) => Object.fromEntries(Object.entries(reach).map(([k, r]) => [k, r.flat === undefined || r.flat === false ? r : { ...r, tilt: LAY.tilt }]));
const dressed = (o, p, ex) => {
  if (o.lay && p.reach) { p = { ...p, reach: laid(p.reach) }; if (ex && ex.sink) p = ex.sink(p, LAY.sink); }
  return { ...p, rhythm: !!o.rhythm, frame: frameOf(o.shape) };
};

// The option's influences for a body posed at F: the shape's, the hands that hold nothing relaxed, and (round two) the
// goblet's open hands wrapped round the weight's top head, found once from the first frame (the arms ride on the chest)
const wraps = new Map();
function influencesOf(ex, o, F, key) {
  let inf = influencesFor(ex, o.shape);
  if (!o.hands) return inf;
  const free = ["R", "L"].filter((s) => !ex.hands || !ex.hands[s]);
  let wrap = {}, lay = {};
  if (o.wrap) {
    wrap = wraps.get(key);
    if (!wrap) { wraps.set(key, wrap = heldBy(ex, F)); }
  }
  // an "open" hand that holds nothing bears weight (the row's hand on the bench): laid flat on the level surface under
  // its palm; found once from the first frame, as the wrap is (the hand stays planted through the rep)
  if (o.lay) {
    lay = lays.get(key);
    if (!lay) {
      lay = {};
      for (const s of ["R", "L"]) if (ex.hands && ex.hands[s] === "open" && !wrap[s]) {
        const palm = at(F, LANDMARK.palm, s), top = surfacesOf(ex).reduce((b, q) => (Math.abs(q.y - palm[1]) < Math.abs(b.y - palm[1]) ? q : b));
        lay[s] = heldPlane(F, at, s, { point: [palm[0], top.y, palm[2]], normal: [0, 1, 0] });
      }
      lays.set(key, lay);
    }
  }
  // stage 10's free hands (HANG): how much of gravity runs along each hand toward its fingertips (its long axis, col 1,
  // points back up the arm)
  const along = {}; for (const s of free) { const R = F.R["hand" + s]; along[s] = R ? R[1][1] : 1; }
  return relaxedInfluences(inf, free, { angles: o.hands, wrap, lay, along });
}
const lays = new Map();
// a hand marked "open" against a dumbbell on another segment (the goblet): its top head, from the props, as a capped
// cylinder out to the hexagon's corners (so no finger sinks into one)
function heldBy(ex, F) {
  const out = {}, open = ["R", "L"].filter((s) => ex.hands && ex.hands[s] === "open");
  const heads = (ex.props || []).filter((p) => p.pts.length === 12 && p.pts[0][0] !== "hand");
  if (!open.length || !heads.length) return out;
  const geo = heads.map((p) => {
    const m = (k) => [1, 2, 3].map((j) => p.pts.slice(6 * k, 6 * k + 6).reduce((s, q) => s + q[j], 0) / 6), c0 = m(0), c1 = m(1), rr = p.pts[0][4];
    const ax = c1.map((x, i) => x - c0[i]), l = Math.hypot(...ax), u = ax.map((x) => x / l);
    const corner = Math.hypot(p.pts[0][1] - c0[0], p.pts[0][2] - c0[1], p.pts[0][3] - c0[2]);
    return { seg: p.pts[0][0], base: c0.map((x, i) => x - u[i] * rr), axis: u, r: corner + rr, len: l + 2 * rr, y: c0[1] };
  });
  const top = geo.sort((a, b) => b.y - a.y)[0];
  for (const s of open) out[s] = heldCylinder(F, at, s, top);
  return out;
}

// The right arm going up in steps, to the side and to the front, each its own pose kept apart from the sheet's list,
// close on the shoulder: to see whether the shoulder slides or pops between the two angles the sheet draws (out to the
// side at 90, overhead at 170). The side raise seen from the front, the front raise from his right
export const STEPS = { angles: [0, 30, 60, 90, 120, 150, 170], zoom: 2.6,
  planes: { side: { label: "to the side", cam: { yaw: -72, pitch: 6 }, shoulder: (a) => [0, a, 0], pron: 90 }, front: { label: "to the front", cam: { yaw: -10, pitch: 6 }, shoulder: (a) => [a, 0, 0], pron: 0 } } };
const steps = {};
for (const [plane, d] of Object.entries(STEPS.planes)) for (const a of STEPS.angles) {
  steps[`${plane}-${a}`] = { label: `${a}° ${d.label}`, ex: null, pose: (o) => raised(o, { shoulder: d.shoulder(a), pron: d.pron }), cam: d.cam, close: { lm: "humerus", side: "R", zoom: STEPS.zoom } };
}
export const STEP_IDS = Object.keys(steps);
// stage 8's own: standing, seen three-quarter from the front (his right)
export const REAL_POSES = { threeq: { label: "Standing, three-quarter", ex: null, pose: (o) => stand(o), cam: { yaw: -35, pitch: 6 } } };
// Stage 9's: standing from his right; the hardest poses from his right as well as as the sheet draws them; and each joint
// the exercises bend at rest and at the end of its range (audit.mjs SWEEPS), close on the joint
export const SIDE_CAM = { yaw: -10, pitch: 6 };
export const WHOLE_POSES = { standside: { label: "Standing, from his right", ex: null, pose: (o) => stand(o), cam: SIDE_CAM } };
export const HARD = ["side", "press", "hinge", "supine", "squat", "rowtop"];
// stage 10's own: both arms forward from his right
for (const id of [...HARD, "forward"]) WHOLE_POSES[id + "-side"] = { ...POSES[id], label: POSES[id].label + ", from his right", cam: POSES[id].floor ? { yaw: -10, pitch: 16 } : SIDE_CAM };
const SWEEP_CAM = { hipA: { yaw: -72, pitch: 6 }, spineT: { yaw: -35, pitch: 30 }, wristB: SIDE_CAM, wristF: SIDE_CAM };
const SWEEP_AT = { forearmR: ["forearm", "R"], handR: ["hand", "R"], femurR: ["femur", "R"], tibiaR: ["tibia", "R"], footR: ["foot", "R"], lumbar: ["lumbar"], thorax: ["thorax"], neck: ["neck"] };
export const SWEEP_IDS = {};
for (const s of SWEEPS) {
  SWEEP_IDS[s.id] = [];
  for (let i = 0; i <= SWEEP_STEPS; i++) {
    const a = (s.to * i) / SWEEP_STEPS, id = `sweep-${s.id}-${i}`, [lm, side] = SWEEP_AT[s.at];
    WHOLE_POSES[id] = { label: `${s.label}, ${Math.abs(a).toFixed(0)}°`, angle: a, ex: null, pose: (o) => stand(o, s.pose(a)), cam: SWEEP_CAM[s.id] || SIDE_CAM, close: { lm, side, zoom: s.r > 10 ? 1.7 : 2.4 } };
    SWEEP_IDS[s.id].push(id);
  }
}
const poseDef = (id) => POSES[id] || steps[id] || REAL_POSES[id] || WHOLE_POSES[id];
const placed = new Map();
function poseOf(id, option) {
  const key = id + "|" + option; let p = placed.get(key); if (p) return p;
  const o = OPTIONS[option];
  p = dressed(o, poseDef(id).pose(o), poseDef(id).ex);
  if (poseDef(id).floor) {                               // set the body down on the floor
    const F = solve(p), P = poseBody(F, p, undefined, influencesOf(exOf(id), o, F, key));
    let lo = Infinity; for (let v = 1; v < P.length; v += 3) lo = Math.min(lo, P[v]);
    p = { ...p, pelvis: { ...p.pelvis, y: p.pelvis.y - lo } };
  }
  placed.set(key, p); return p;
}
const exs = new Map();
function exOf(id, option) {
  const key = id + "|" + option; let e = exs.get(key); if (e) return e;
  const P = poseDef(id), base = P.ex || squat;
  e = { ...base, id: "sheet-" + id, pose: () => poseOf(id, option), props: P.ex ? P.ex.props : [], hands: P.ex ? P.ex.hands : {}, muscles: { main: [], help: [] },
    figure: { ...base.figure, cam: P.cam, sides: [], arrow: [0, 0, 0] } };
  exs.set(key, e); return e;
}
// where the body can rest: the floor, and the bench's top in the row
// (the exercise's own, exercises.mjs surfaces; the sheet's top of the row is the row's)
const surfacesOf = (ex) => ex.surfaces || (ex.id.endsWith("rowtop") ? [{ y: 0 }, { y: BENCH.top, x: BENCH.x, z: BENCH.z }] : [{ y: 0 }]);

// The person's parts for one frame: the reduced body re-posed (with this blending and the option's hands), or the whole
// mesh; the head's pieces; the shadow's points. paint: the cutaway's field on the reduced mesh, or null
function personParts(L, o, ex, F, pose, blend, paint, key) {
  const inf = influencesOf(ex, o, F, key), shape = o.shape;
  const P = poseBody(F, pose, undefined, inf, { blend });
  const out = { reduced: bodyBuffer(P, paint, shape) };
  if (o.head) {
    const pf = personFrame(L, F, pose, inf, { blend, whole: o.whole, paint, shape, relief: o.relief || 0, moves: o.moves || 0, finish: o.finish || null, top: o.top || null });
    const shadowP = pf.body ? pf.body.P : P, surf = surfacesOf(ex), pts = contactPoints(shadowP, surf);
    out.person = { pieces: pf.pieces, body: pf.body || null, floor: pts[0], soft: !!o.soft };
    if (o.cast) out.person.cast = castPoints(shadowP, surf.length > 1 ? [{ y: BENCH.top - BENCH.pad, x: BENCH.x, z: BENCH.z }] : []);
    if (pts[1] && pts[1].length) {                     // the bench: the lowest point in each 4 cm cell, then the 48 lowest
      const cells = new Map();
      for (const q of pts[1]) { const k = Math.round(q[0] / 4) + "," + Math.round(q[2] / 4), c = cells.get(k); if (!c || q[3] < c[3]) cells.set(k, q); }
      const lowest = [...cells.values()].sort((a, b) => a[3] - b[3]).slice(0, 48);
      out.person.benchShade = { pts: new Float32Array(lowest.flat()), reach: SHADOW.reach, alpha: 0.5 };
    }
  }
  return out;
}

// what goes on the floor under the picture: the contact shadow, and the light round's cast shadow where the option has one
const underlayOf = (o) => (ctx, fr, u, s) => { if (!fr.person) return; if (o.cast) castShadow(ctx, s, fr.person.cast, o.cast.alpha); contactShadow(ctx, s, fr.person.floor); };

// ---------------------------------------------------------------- the pose sheet
// one pose in one option: a figure scene (stage 3's "form" look with stage 6's skin), its body and pieces our own.
// L: loadPerson's result for this option's shape and skin
export function prepareSheet(L, option, id, { W, H, k = 2, blend, close = false }) {
  const o = OPTIONS[option], ex = exOf(id, option), shape = o.shape, G = GROUNDS.paper, key = id + "|" + option;
  blend ||= PERSON_BLEND.mode;
  let sc = prepareFigure(ex, { W, H, look: "form", k, pad: 10, shape, props: o.kit ? kitProps(ex.props || [], o.kit) : null });
  if (close) {                                           // a close-up: the camera centred on the joint, zoomed in
    const c = close === true ? poseDef(id).close : close, F = solve(poseOf(id, option)), j = F.P[c.lm + c.side] || F.P[c.lm], anchor = [j[0] + (c.dx || 0), j[1] + (c.dy || 0), j[2]], scale = sc.fit.scale * c.zoom;
    const cam = c.cam || poseDef(id).cam, q = camera(cam, scale).to(anchor), fit = { scale, ox: W / 2 - q[0], oy: H / 2 - q[1] };
    sc = { ...sc, fit, C: camera(cam, fit.scale, fit.ox, fit.oy) };
  }
  if (poseDef(id).floor) {                               // lying down: the floor runs under the whole body, not only the feet
    const p = poseOf(id, option), P = poseBody(solve(p), p, undefined, influencesFor(ex, shape)), m = 14;
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (let v = 0; v < P.length; v += 3) { x0 = Math.min(x0, P[v]); x1 = Math.max(x1, P[v]); z0 = Math.min(z0, P[v + 2]); z1 = Math.max(z1, P[v + 2]); }
    sc = { ...sc, floor: [[x0 - m, 0, z0 - m], [x1 + m, 0, z0 - m], [x1 + m, 0, z1 + m], [x0 - m, 0, z1 + m]] };
  }
  const base = sc.frame, memo = new Map();
  const frame = (u) => {
    let f = memo.get(u); if (f) return f;
    const f0 = base(u), pose = ex.pose(u), parts = personParts(L, o, ex, f0.F, pose, blend, null, key);
    memo.set(u, f = { ...f0, body: parts.reduced, person: parts.person || null }); return f;
  };
  return { ...sc, frame, body: "solid", skin: o.tone || MODEL_BODY.look.skin, bodyLook: realOf(o), pathAlpha: 0, bgColor: G.bg, colors: G.colors, lookName: G.look, gl: G.gl,
    underlay: o.head ? underlayOf(o) : null, groundPaint: groundOf(o), ink: GROUND_LOOKS[o.ground]?.ink || null };
}
export function drawSheet(R, out, sc) { drawFigure(R, out, sc, 0, "lift"); }

// ---------------------------------------------------------------- the row's loop with an option
// stage 5's loop (teach.mjs, the model body) with this option's person: the exercise posed with the option's shoulder
// and frame, its frames gain the person; the cutaway's frames carry the window's field onto the whole mesh (teach.mjs
// calls sc.personCut)
export const prepareTeachPerson = (L, option, ex0, opts) => run(prepareTeachPersonSteps(L, option, ex0, opts));
export function* prepareTeachPersonSteps(L, option, ex0, opts) {
  const o = OPTIONS[option], ex = { ...ex0, pose: (u) => dressed(o, ex0.pose(u), ex0) }, sc = yield* prepareTeachSteps(ex, { ...opts, shape: o.shape, props: o.kit ? kitProps(ex0.props || [], o.kit) : null }), key = ex.id + "|" + option;
  if (L && o.head && o.whole && L.body) yield* carrySteps(L.body, o.shape);       // the person's skin on this shape (kept), a step at a time
  const blend = PERSON_BLEND.mode, base = sc.frame, memo = new Map();
  sc.frame = (u) => {
    const k = Math.round(u * 1000); let f = memo.get(k); if (f) return f;
    const f0 = base(u), parts = personParts(L, o, ex, f0.F, ex.pose(u), blend, null, key);
    memo.set(k, f = { ...f0, body: parts.reduced, person: parts.person || null }); return f;
  };
  sc.personCut = (f0, paint, u) => personParts(L, o, ex, f0.F, ex.pose(u), blend, paint, key).person;
  sc.underlay = underlayOf(o);
  if (o.real) sc.bodyLook = { ...sc.bodyLook, real: { ...o.real } };
  if (o.tone) { sc.bodyLook = { ...sc.bodyLook, skin: o.tone }; sc.skinColour = o.tone; }
  if (o.ground) { sc.groundPaint = groundOf(o); sc.ink = GROUND_LOOKS[o.ground].ink; }
  if (o.motion) sc.motion = o.motion;
  // the body parts the window may open on: the trunk's, the look's (the squats' thighs) and the exercise's own (the floor
  // press's near upper arm, exercises.mjs view.cut.parts)
  const cutParts = [...(o.cutParts || []), ...((ex0.view && ex0.view.cut && ex0.view.cut.parts) || [])];
  if (cutParts.length) sc.cutParts = new Set([...TRUNK, ...cutParts]);
  if (o.clothCut) sc.clothCut = o.clothCut;
  if (o.tendon) sc.lookOverride = { ...sc.lookOverride, ...o.tendon };
  return sc;
}

// the measures of an option's body standing (bodies.mjs bodyMeasures: shoulders across the deltoids, chest, waist, hips)
export function measuresOf(option) {
  const shape = OPTIONS[option].shape;
  BODIES[shape] ||= { ...BODIES.builtChest50, shape };
  return bodyMeasures(shape);
}
export { loadPerson };
