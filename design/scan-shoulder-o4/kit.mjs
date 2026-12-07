// Step 3 of the agreed order (2026-12-01): the bench and the dumbbell made again, to real dimensions, in materials that
// read at the phone's panel size. Nothing about his pose changes: the bench's top stays where his knee and hand rest
// (exercises.mjs BENCH: 43 cm high, 118 cm long), the handle stays where his hand closes round it (DUMBBELL.handle 12.5 cm,
// 3.2 cm thick), and the hands are still fitted to the props the exercise was posed with (sheet.mjs draws these instead).
// Every piece is a hull of spheres, as before (figure.mjs propSolid), now shaded smooth (each point's normal is its
// sphere's) and lit as its material (gl.mjs propLit).
//
// Where the dimensions come from:
//   the bench's top: the IPF's rule for a competition bench (Technical Rules, "Bench"): 42 to 45 cm from the floor to the
//     top of the pad, 29 to 32 cm wide, at least 1.22 m long. Ours: 43 high (as posed), 29 wide (BENCH's 28, a half
//     centimetre more each side, outside where his hand and knee rest), 118 long (as posed: 4 cm under the rule's length,
//     kept because the pose was solved on it). As recalled, not re-read in this round.
//   the pad: 7 cm deep (BENCH.pad, as posed) with edges rounded to 2 cm [m]; vinyl over foam [m]
//   the frame: steel box tube 5 x 7.5 cm [m] (a choice, no published figure used): a rail under the pad, two posts and
//     two feet across, where today's legs stand
//   the dumbbell: 10 kg (exercises.mjs DUMBBELL.kg), round heads 10.2 cm across (today's corner-to-corner, so the
//     goblet's cupped hands still meet it), each head's length from the metal's density so that the whole weighs 10 kg:
//     steel 7.85 g/cm3 gives 7.2 cm, cast iron 7.2 g/cm3 gives 7.9 cm (the handle's steel counted)
import { BENCH, AXES, DUMBBELL } from "./exercises.mjs";

const HANDLE_R = 1.6, HEAD_R = DUMBBELL.across / 2;
// a head's cross-section across its axis: round, or six-sided with its corners on the same 10.2 cm circle
const AREA = { round: Math.PI * HEAD_R ** 2, plates: Math.PI * HEAD_R ** 2, hex: 1.5 * Math.sqrt(3) * HEAD_R ** 2 };
// a 10 kg dumbbell's head length for a metal of density rho (g/cm3): handle and two heads, all of that metal (the bevels
// and the plates' groove, a few percent of the head, not counted)
export const headLength = (rho, shape = "round") => (DUMBBELL.kg * 1000 / rho - Math.PI * HANDLE_R ** 2 * DUMBBELL.handle) / (2 * AREA[shape]);

// the materials [m]: colour, metal (0 a painted or vinyl surface, 1 bare metal), gloss (the highlight's tightness)
export const KITS = {
  studio: {
    label: "Navy vinyl, black frame, chrome",
    pad: { colour: "#26344f", metal: 0, gloss: 30 }, frame: { colour: "#1d1f23", metal: 0, gloss: 60 },
    bell: { colour: "#c9ccd1", metal: 1, gloss: 80, rho: 7.85 },
  },
  iron: {
    label: "Black vinyl, grey frame, cast iron",
    pad: { colour: "#1c1d20", metal: 0, gloss: 30 }, frame: { colour: "#8c9198", metal: 0, gloss: 40 },
    bell: { colour: "#4a4c50", metal: 1, gloss: 14, rho: 7.2 },
  },
};

// step 3's close (2026-12-02): the studio kit's dumbbell heads read as cubes at the panel's size (chrome's sharp line
// between the room above and the floor below splits each head into two faces); tried in satin steel (gloss 22 [m]) round
// with wide edges, six-sided, and as two plates face to face. Now has the two plates
for (const [k, bell] of Object.entries({ platesSatin: { head: "plates", bevel: 0.9, gloss: 22 }, roundSatin: { head: "round", bevel: 1.8, gloss: 22 }, hexSatin: { head: "hex", bevel: 0.7, gloss: 22 } }))
  KITS["studio_" + k] = { ...KITS.studio, label: KITS.studio.label + ", " + k, bell: { ...KITS.studio.bell, ...bell } };

// a box with rounded edges (r) between lo and hi, as the eight spheres of its corners
const box = (lo, hi, r) => { const pts = []; for (const x of [lo[0] + r, hi[0] - r]) for (const y of [lo[1] + r, hi[1] - r]) for (const z of [lo[2] + r, hi[2] - r]) pts.push([x, y, z, r]); return pts; };

// B: where the bench stands (exercises.mjs BENCH's shape: top, pad, x and z extents); its long side may run along x (the
// row's) or z (across the body, the box squat's); the rail, posts and feet follow the long side
function bench(K, B = BENCH) {
  const alongX = B.x[1] - B.x[0] >= B.z[1] - B.z[0], [La, Lb] = alongX ? B.x : B.z, [Sa, Sb] = alongX ? B.z : B.x;
  const sc = (Sa + Sb) / 2, half = 14.5, top = B.top, under = top - B.pad, T = 2.5, D = 3.75;   // half the 5 cm tube; half its 7.5 cm depth
  const legL = [La + 16, Lb - 16], foot = [Sa - 3, Sb + 3];
  // a box given along the long side (l), up (y) and across it (s)
  const bx = (l0, y0, s0, l1, y1, s1, r) => (alongX ? box([l0, y0, s0], [l1, y1, s1], r) : box([s0, y0, l0], [s1, y1, l1], r));
  const piece = (pts, m) => ({ backdrop: true, part: "bench", smooth: true, colour: m.colour, mat: m, pts });
  return [
    piece(bx(La, under, sc - half, Lb, top, sc + half, 2), K.pad),
    piece(bx(legL[0] - T, under - 7.5, sc - D, legL[1] + T, under, sc + D, 0.6), K.frame),       // the rail under the pad
    ...legL.flatMap((l) => [
      piece(bx(l - T, 5, sc - D, l + T, under - 7.5, sc + D, 0.6), K.frame),                       // a post
      piece(bx(l - T, 0, foot[0], l + T, 5, foot[1], 0.6), K.frame),                                // a foot across
    ]),
  ];
}
// the heads (K.bell.head): "round" a cylinder, "plates" two discs face to face, the groove their bevels (as cast plates stacked), "hex"
// six-sided; e: the edges' rounding [m]
function dumbbell(K, { seg, c, axis }, side) {
  const shape = K.bell.head || "round", e = K.bell.bevel ?? 0.5, [A, B, C] = Array.isArray(axis) ? axis : AXES[axis], h = DUMBBELL.handle / 2, L = headLength(K.bell.rho, shape);
  const p = (a, b, cc, rad) => [seg, c[0] + A[0] * a + B[0] * b + C[0] * cc, c[1] + A[1] * a + B[1] * b + C[1] * cc, c[2] + A[2] * a + B[2] * b + C[2] * cc, rad];
  const m = K.bell, part = (pts) => ({ pts, side, lift: 0.5, part: "dumbbell", smooth: true, colour: m.colour, mat: m });
  const n = shape === "hex" ? 6 : 16, R = HEAD_R - e;
  const ring = (a, r) => Array.from({ length: n }, (_, i) => [r * Math.cos((i + (shape === "hex" ? 0.5 : 0)) * 2 * Math.PI / n), r * Math.sin((i + (shape === "hex" ? 0.5 : 0)) * 2 * Math.PI / n)]);
  const slab = (s, a0, a1) => { const pts = []; for (const a of [a0 + e, a1 - e]) for (const [b, cc] of ring(a, R)) pts.push(p(s * a, b, cc, e)); return part(pts); };
  const head = (s) => {
    if (shape !== "plates") return [slab(s, h, h + L)];
    const w = L / 2;                                                  // two plates face to face: their bevels make the groove
    return [slab(s, h, h + w), slab(s, h + w, h + L)];
  };
  return [part([p(-h - 1, 0, 0, HANDLE_R), p(h + 1, 0, 0, HANDLE_R)]), ...head(-1), ...head(1)];
}
// Batch 1's couch stretch: a sofa and a cushion, hulls of spheres as the bench is, in fabric (no published figure used for
// the materials [m]). C: exercises.mjs COUCH's shape, placed there: the seat a box from the floor to its top (upholstered,
// edges rounded 5 cm), its front edge at C.edge, running away from the camera along z; the back cushion along its back
// edge; four short legs. The cushion under the knee a soft box, edges rounded 4 cm.
const FABRIC = { couch: { colour: "#6b7380", metal: 0, gloss: 6 }, legs: { colour: "#2a2622", metal: 0, gloss: 20 }, cushion: { colour: "#a9805f", metal: 0, gloss: 4 } };
function sofa(C) {
  const piece = (pts, m, part = "couch") => ({ backdrop: true, part, smooth: true, colour: m.colour, mat: m, pts });
  const [z0, z1] = C.z, x0 = C.edge - C.depth, legY = 8;
  return [
    piece(box([x0, legY, z0], [C.edge, C.seat, z1], 5), FABRIC.couch),
    piece(box([x0, legY, z0], [x0 + C.back[0], C.back[1], z1], 6), FABRIC.couch),
    ...[[x0 + 4, z0 + 4], [x0 + 4, z1 - 4], [C.edge - 4, z0 + 4], [C.edge - 4, z1 - 4]].map(([x, z]) => piece(box([x - 2, 0, z - 2], [x + 2, legY + 1, z + 2], 0.8), FABRIC.legs)),
  ];
}
function pad(P) { return [{ backdrop: true, part: "cushion", smooth: true, colour: FABRIC.cushion.colour, mat: FABRIC.cushion, pts: box(P.lo, P.hi, 4) }]; }
export const SOFA = { sofa, pad, FABRIC };
// an exercise's props in a kit's look: the bench's pieces replaced by the new bench once, the dumbbell's by the new one
export function kitProps(props, look) {
  const K = KITS[look]; if (!K) return props;
  const out = []; let benched = false;
  for (const pr of props) {
    if (pr.part === "bench") { if (!benched) out.push(...bench(K, pr.bench)); benched = true; }
    else if (pr.part === "dumbbell") { if (pr.at) out.push(...dumbbell(K, pr.at, pr.side || "R")); }
    else if (pr.part === "couch" && pr.couch) out.push(...sofa(pr.couch).map((q) => ({ ...q, fit: pr.fit })));      // a backdrop (fit: false) stays out of the picture's fit
    else if (pr.part === "cushion" && pr.cushion) out.push(...pad(pr.cushion));
    else out.push(pr);
  }
  return out;
}
