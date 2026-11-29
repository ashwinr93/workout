// Muscles: where each one attaches, what it wraps round, and which on-screen group it belongs to.
//
// A muscle is a few fibres. A fibre is a path of points [segment, x, y, z], origin first, in the neutral global
// coordinates of skeleton.mjs (right side; the left mirrors Z). The drawn sheet is filled in between the fibres.
//
// Where the coordinates come from:
//   [D]  hip and thigh muscles: Delp 1990's measured paths, read from the OpenSim Gait 2392 file (gait2392.mjs).
//        Nothing changed but the origin, the units and the scale.
//   [H]  biceps: the OpenSim Arm26 file (after Holzbaur), the same way.
//   [m]  back and shoulder muscles: no open model file with these was found, so the points are placed on this
//        skeleton's bones where the anatomy texts say the muscle attaches. The attachment SITES are sourced
//        (`attach`); the coordinates of those sites are this model's own. check.mjs is the test of whether
//        they behave like the real muscle.
// `attach` states the origin and insertion as given in OpenStax Anatomy & Physiology 2e, sections 11.5 and 11.6
// (facts restated, not quoted: the book is now CC BY-NC-SA), with Gray's Anatomy 1918 (public domain) where
// OpenStax doesn't split a muscle into its parts.
import { PATHS, ARM_PATHS } from "./gait2392.mjs";
import { SPINOUS, GH, EJC, WJC } from "./skeleton.mjs";

export const SOURCES = {
  openstax: "Betts JG et al., Anatomy and Physiology 2e, OpenStax 2022, sections 11.5 (pectoral girdle and upper limbs) and 11.6 (pelvic girdle and lower limbs). Access for free at https://openstax.org/books/anatomy-and-physiology-2e/pages/1-introduction. Licence at the time of reading (2026-11-29): CC BY-NC-SA 4.0, changed from CC BY 4.0 in March 2026.",
  gray: "Gray H (1918), Anatomy of the Human Body, 20th ed. (public domain): the trapezius, latissimus dorsi and rhomboids (https://web.archive.org/web/20210410173450/https://www.bartleby.com/107/121.html) and the deltoid (https://web.archive.org/web/20210108125221/https://www.bartleby.com/107/123.html).",
};

const S = SPINOUS;
// Shoulder blade sites [m], on the plate drawn in skeleton.mjs
const rootOfSpine = ["scapula", -7.2, 53.5, 7.6], inferiorAngle = ["scapula", -10.2, 43.2, 9.0];
// Humerus sites [m]: the floor of the groove between the tubercles, on the front of the shaft below the head;
// the tendon reaches it round the inner side of the shaft
const groove = (dy) => ["humerus", GH[0] + 1.3, GH[1] - 5.6 + dy, GH[2] - 1.2];
const innerShaft = (dy) => ["humerus", GH[0] - 1.1, GH[1] - 6.6 + dy, GH[2] - 1.9];
const deltoidTuberosity = (dx) => ["humerus", GH[0] + 0.2 + dx, GH[1] - 14.0, GH[2] + 1.6];   // "the middle of the lateral side of the body of the humerus" (Gray)

// group: the app's name for it (library.js MUSCLES). belly: half-width of a drawn strand at its thickest, cm.
// tendon: the pale part at the origin end and the insertion end, as fractions of the length.
// drawFrom: where the drawn belly starts when the measured path starts part-way along a long origin.
// These three are for drawing only: lengths are always measured along `fibres`.
export const MUSCLES = {
  glutmax: {
    name: "Gluteus maximus", group: "glutes", src: "D",
    attach: "From the back of the ilium, the sacrum and the coccyx to the gluteal tuberosity of the femur and the iliotibial tract. Extends the hip.",
    fibres: [PATHS.glut_max1, PATHS.glut_max2, PATHS.glut_max3], strands: 7, belly: 1.5, tendon: [0.02, 0.1],
  },
  glutmed: {
    name: "Gluteus medius", group: "glutes", src: "D",
    attach: "From the outer surface of the ilium to the greater trochanter. Abducts the hip.",
    fibres: [PATHS.glut_med1, PATHS.glut_med2, PATHS.glut_med3], strands: 5, belly: 1.1, tendon: [0.03, 0.22],
  },
  rectfem: {
    name: "Rectus femoris", group: "quads", src: "D",
    attach: "From the anterior inferior iliac spine and the rim of the hip socket to the patella, and through the patellar ligament to the tibial tuberosity. Extends the knee and helps flex the hip: it crosses both joints.",
    fibres: [PATHS.rect_fem], patella: "rect_fem", belly: 2.5, tendon: [0.1, 0.17],
  },
  vaslat: {
    name: "Vastus lateralis", group: "quads", src: "D",
    attach: "From the greater trochanter, the intertrochanteric line and the linea aspera to the patella and tibial tuberosity. Extends the knee.",
    fibres: [PATHS.vas_lat], patella: "vas_lat", belly: 3.5, tendon: [0.0, 0.14],
    drawFrom: ["femur", -0.9, -5.6, 13.5],      // [m] below the greater trochanter: Delp's path starts at the middle of the broad origin
  },
  vasmed: {
    name: "Vastus medialis", group: "quads", src: "D",
    attach: "From the linea aspera and the intertrochanteric line to the patella and tibial tuberosity. Extends the knee.",
    fibres: [PATHS.vas_med], patella: "vas_med", belly: 2.8, tendon: [0.0, 0.1],
    drawFrom: ["femur", 0.7, -11.0, 9.7],       // [m] the lower end of the intertrochanteric line
  },
  vasint: {
    name: "Vastus intermedius", group: "quads", src: "D", hidden: true,     // under the rectus femoris: measured, not drawn
    attach: "From the upper shaft of the femur to the patella and tibial tuberosity. Extends the knee.",
    fibres: [PATHS.vas_int], patella: "vas_int", belly: 2.0, tendon: [0, 0.14],
  },
  addmag: {
    name: "Adductor magnus", group: "adductors", src: "D",
    attach: "From the ischial and pubic rami and the ischial tuberosity to the linea aspera and the adductor tubercle. Adducts the thigh; its back part extends the hip.",
    fibres: [PATHS.add_mag1, PATHS.add_mag2, PATHS.add_mag3], strands: 5, belly: 1.2, tendon: [0.03, 0.08],
  },
  bifem: {
    name: "Biceps femoris, long head", group: "hams", src: "D",
    attach: "From the ischial tuberosity to the head of the fibula and the lateral condyle of the tibia. Bends the knee and extends the hip.",
    fibres: [PATHS.bifemlh], belly: 1.9, tendon: [0.12, 0.2],
  },
  semiten: {
    name: "Semitendinosus", group: "hams", src: "D",
    attach: "From the ischial tuberosity to the upper shaft of the tibia. Bends the knee and extends the hip.",
    fibres: [PATHS.semiten], belly: 1.6, tendon: [0.06, 0.3],
  },
  semimem: {
    name: "Semimembranosus", group: "hams", src: "D", hidden: true,        // under the semitendinosus
    attach: "From the ischial tuberosity to the medial condyle of the tibia. Bends the knee and extends the hip.",
    fibres: [PATHS.semimem], belly: 1.8, tendon: [0.15, 0.1],
  },
  lat: {
    name: "Latissimus dorsi", group: "lats", src: "m", wrap: ["ribs"],
    attach: "From the spines of T7 to T12 and the lumbar vertebrae, the back of the iliac crest and the lowest three or four ribs, to the floor of the groove between the humerus's tubercles. Draws the arm down and back and turns it inward.",
    fibres: [                         // top edge first; the upper fibres end lowest on the humerus (the tendon twists)
      [S.T7, innerShaft(-1.2), groove(-1.2)],
      [S.T10, innerShaft(-0.6), groove(-0.6)],
      [S.L1, innerShaft(0), groove(0)],
      [S.L4, innerShaft(0.5), groove(0.5)],
      [["pelvis", -3.6, 13.6, 9.6], innerShaft(0.9), groove(0.9)],          // the outer lip of the crest, beside the erector spinae
      [["thorax", -3.2, 26.5, 12.6], innerShaft(1.2), groove(1.2)],         // the slips from ribs 10 to 12
    ], strands: 11, belly: 0.9, tendon: [0.1, 0.12],
  },
  rhomboids: {
    name: "Rhomboids", group: "upperback", src: "m",
    attach: "Minor: from the spines of C7 and T1 to the shoulder blade's inner border at the root of its spine. Major: from the spines of T2 to T5 to the inner border below that, down to the lower angle. They pull the shoulder blade back toward the spine.",
    fibres: [[S.C7, rootOfSpine], [S.T2, ["scapula", -8.0, 50.6, 7.9]], [S.T5, inferiorAngle]], strands: 7, belly: 0.7, tendon: [0.05, 0.05],
  },
  midtrap: {
    name: "Trapezius, middle fibres", group: "upperback", src: "m",
    attach: "From the spines of C7 and the upper thoracic vertebrae, running straight out to the inner edge of the acromion and the upper lip of the shoulder blade's spine (Gray). Pulls the shoulder blade back.",
    fibres: [[S.C7, ["scapula", -2.6, 55.5, 17.6]], [S.T1, ["scapula", -4.6, 55.1, 15.0]], [S.T3, ["scapula", -6.4, 54.4, 10.6]]], strands: 7, belly: 0.7, tendon: [0.12, 0.08],
  },
  reardelt: {
    name: "Deltoid, posterior fibres", group: "reardelts", src: "m", wrap: ["humeralHead"],
    attach: "From the lower lip of the shoulder blade's spine, running forward and out to the deltoid tuberosity half-way down the outside of the humerus (Gray). Draws the arm back.",
    fibres: [[["scapula", -6.6, 53.5, 10.8], deltoidTuberosity(-0.5)], [["scapula", -5.0, 54.2, 14.6], deltoidTuberosity(0)], [["scapula", -3.5, 54.7, 18.3], deltoidTuberosity(0.4)]], strands: 7, belly: 0.9, tendon: [0.03, 0.14],
  },
  bicepsLong: {
    name: "Biceps brachii, long head", group: "biceps", src: "H",
    attach: "From the tubercle above the shoulder socket to the radial tuberosity. Bends the elbow and turns the palm up.",
    fibres: [ARM_PATHS.BIClong], belly: 1.7, tendon: [0.32, 0.16],
  },
  bicepsShort: {
    name: "Biceps brachii, short head", group: "biceps", src: "H",
    attach: "From the coracoid process to the radial tuberosity.",
    fibres: [ARM_PATHS.BICshort], belly: 1.7, tendon: [0.2, 0.17],
  },
  brachioradialis: {
    name: "Brachioradialis", group: "forearms", src: "m",
    attach: "From the ridge above the humerus's outer epicondyle to the base of the radius's styloid process, at the wrist. Helps bend the elbow.",
    fibres: [[["humerus", EJC[0] - 0.2, EJC[1] + 6.2, EJC[2] + 2.3], ["forearm", EJC[0] + 1.3, EJC[1] - 3.0, EJC[2] + 2.9], ["forearm", WJC[0] + 0.4, WJC[1] + 1.6, WJC[2] + 2.2]]], belly: 1.5, tendon: [0.02, 0.45],
  },
};

// The app's groups -> the muscles drawn for them
export const GROUPS = {};
for (const [key, m] of Object.entries(MUSCLES)) (GROUPS[m.group] ||= []).push(key);
