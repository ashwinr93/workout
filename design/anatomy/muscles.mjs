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
//   [M]  an [m] site moved onto the surface of the bone mesh (bones.mjs, from the same two OpenSim models) at the
//        place the anatomy text names; each says where it was and how far it moved. The spinous sites (S.*) are
//        the tips of the mesh's vertebrae (skeleton.mjs), 2.6 to 4.3 cm from the old drawn spine.
// `attach` states the origin and insertion as given in OpenStax Anatomy & Physiology 2e, sections 11.5 and 11.6
// (facts restated, not quoted: the book is now CC BY-NC-SA), with Gray's Anatomy 1918 (public domain) where
// OpenStax doesn't split a muscle into its parts.
import { PATHS, ARM_PATHS } from "./gait2392.mjs";
import { SPINOUS, GH, EJC, WJC } from "./skeleton.mjs";

export const SOURCES = {
  ackland: "Ackland DC et al. (2008), Moment arms of the muscles crossing the anatomical shoulder, J Anat 213:383-390, https://pmc.ncbi.nlm.nih.gov/articles/PMC2644775/ : eight cadaver arms, tendon excursion, scapula fixed, flexion 2.5 to 120 degrees. Table 1: posterior deltoid largest extensor arm 33.0 mm at 30 degrees, 16.3 at 120; latissimus superior 22.1 at 45 (0.1 at 120), middle 7.8 at 30, inferior 10.8 at 53. Curves read from Fig. 3 (+/-2 mm).",
  wheeless: "Deltoid muscle, Wikipedia (https://en.wikipedia.org/wiki/Deltoid_muscle, citing Wheeless' Textbook of Orthopaedics): posterior fibres arise from the lower lip of the posterior border of the spine of the scapula.",
  openstax: "Betts JG et al., Anatomy and Physiology 2e, OpenStax 2022, sections 11.5 (pectoral girdle and upper limbs) and 11.6 (pelvic girdle and lower limbs). Access for free at https://openstax.org/books/anatomy-and-physiology-2e/pages/1-introduction. Licence at the time of reading (2026-11-29): CC BY-NC-SA 4.0, changed from CC BY 4.0 in March 2026.",
  goldberg: "Goldberg BA et al. (2009), Latissimus dorsi tendon: an anatomic study, Am J Orthop 38(3):E64-E67, https://cdn.mdedge.com/files/s3fs-public/Document/September-2017/038030064E.pdf : the insertion tendon is 7.3 cm long on average (12 cadavers).",
  gerling: "Gerling ME, Brown SHM (2013), Architectural analysis and predicted functional capability of the human latissimus dorsi muscle, J Anat 223(2):112-122, https://pmc.ncbi.nlm.nih.gov/articles/PMC3724205 : Table 1 fascicle lengths, thoracic part 19.9 to 29.6 cm, lumbar-pelvic-costal part 25.7 to 32.9 cm.",
  tsm: "The thoracoscapular shoulder model (TSM_Ajay2019_noWeight.osim, github.com/ComputationalBiomechanicsLab/rmr-solver-py; parameters from van der Helm and Klein Breteler), optimal fibre length / tendon slack length, m: TrapeziusScapula_M 0.086/0.033, Rhomboideus_S 0.103/0.016, Rhomboideus_I 0.117/0.028, DeltoideusScapula_P 0.084/0.067.",
  charles: "Charles JP et al. (2016), Musculoskeletal geometry, muscle architecture and functional specialisations of the mouse hindlimb, J Anat 229(4):514-535, https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5013061/fullTextXML : a Hill-type model's tendon slack length stands for all the in-series elastic tissue, aponeurosis included, so even a muscle with no external tendon has one.",
  gray: "Gray H (1918), Anatomy of the Human Body, 20th ed. (public domain): the trapezius, latissimus dorsi and rhomboids (https://web.archive.org/web/20210410173450/https://www.bartleby.com/107/121.html) the deltoid (https://web.archive.org/web/20210108125221/https://www.bartleby.com/107/123.html), and the gluteals and adductor magnus (https://web.archive.org/web/2021/https://www.bartleby.com/107/128.html).",
};

const S = SPINOUS;
// Shoulder blade sites [M], on the Arm26 scapula mesh. The root of the spine: the medial border at the height where
// the spine's ridge meets it (was -7.2, 53.5, 7.6 on the drawn plate, 2.9 cm off the mesh; moved 2.88 cm). The
// inferior angle: the mesh's lowest point (was -10.2, 43.2, 9.0; moved 1.78 cm).
const rootOfSpine = ["scapula", -9.85, 53.88, 6.54], inferiorAngle = ["scapula", -11.97, 43.09, 8.84];
// Humerus sites [m]: the floor of the groove between the tubercles, on the front of the shaft below the head;
// the tendon reaches it round the inner side of the shaft
// (`groove` is now only the guess the lat's insertions were moved from; see the lat)
const groove = (dy) => ["humerus", GH[0] + 1.3, GH[1] - 5.6 + dy, GH[2] - 1.2];
const innerShaft = (dy) => ["humerus", GH[0] - 1.1, GH[1] - 6.6 + dy, GH[2] - 1.9];
const deltoidTuberosity = (dx) => ["humerus", GH[0] + 0.2 + dx, GH[1] - 14.0, GH[2] + 1.6];   // "the middle of the lateral side of the body of the humerus" (Gray)

// group: the app's name for it (library.js MUSCLES). belly: half-width of a drawn strand at its thickest, cm.
// tendon: the pale part at the origin end and the insertion end, as fractions of the length.
// drawFrom: where the drawn belly starts when the measured path starts part-way along a long origin.
// kind: how it is drawn (mesh.mjs). "spindle": one belly round its path, thicker as it shortens. "sheet": a surface
// between its fibres, with fibre lines converging on the tendon; it changes outline, it doesn't bulge.
//   The vasti are spindles: Delp gives each one path, not a spread of fibres, so there is nothing measured to span a
//   sheet with; each is a thick fleshy belly along the femur that visibly bulges as the knee straightens.
//   The rear deltoid is a sheet: its posterior fibres fan out along the spine of the shoulder blade and converge on
//   one tendon at the deltoid tuberosity (Gray), a triangle rather than a belly round one line.
// tendonFibres (sheets): each fibre's pale part as [origin, insertion] fractions of its length; strands in between
//   interpolate. No source read splits a fibre's tendon between its two ends, so each end is set from what is cited:
//   Gray says which end is tendinous; a measured tendon, or a model's tendon share (slack length over slack plus fibre
//   length), says how much. Where a model gives one tendon for both ends and Gray names neither, it is split evenly
//   (marked "split evenly"). A model's tendon slack length includes aponeurosis (charles), so its share is an upper
//   bound on the pale area seen on the surface.
// These are for drawing only: lengths are always measured along `fibres`.
export const MUSCLES = {
  glutmax: {
    name: "Gluteus maximus", group: "glutes", src: "D", kind: "sheet",
    attach: "From the back of the ilium, the sacrum and the coccyx to the gluteal tuberosity of the femur and the iliotibial tract. Extends the hip.",
    fibres: [PATHS.glut_max1, PATHS.glut_max2, PATHS.glut_max3], strands: 7, belly: 1.5, tendon: [0.02, 0.1],
    // fleshy at the origin, a thick tendinous lamina at the insertion (Gray); how much: Delp's tendon
    // share in Gait 2392 (slack 0.125, 0.127, 0.145 m; fibres 0.142, 0.147, 0.144 m)
    tendonFibres: [[0, 0.47], [0, 0.46], [0, 0.50]],
  },
  glutmed: {
    name: "Gluteus medius", group: "glutes", src: "D", kind: "sheet",
    attach: "From the outer surface of the ilium to the greater trochanter. Abducts the hip.",
    fibres: [PATHS.glut_med1, PATHS.glut_med2, PATHS.glut_med3], strands: 5, belly: 1.1, tendon: [0.03, 0.22],
    // "the fibers converge to a strong flattened tendon" at the trochanter (Gray); Delp's shares
    // (slack 0.078, 0.053, 0.053 m; fibres 0.0535, 0.0845, 0.0646 m)
    tendonFibres: [[0, 0.60], [0, 0.39], [0, 0.46]],
  },
  rectfem: {
    name: "Rectus femoris", group: "quads", src: "D", kind: "spindle",
    attach: "From the anterior inferior iliac spine and the rim of the hip socket to the patella, and through the patellar ligament to the tibial tuberosity. Extends the knee and helps flex the hip: it crosses both joints.",
    fibres: [PATHS.rect_fem], patella: "rect_fem", belly: 2.5, tendon: [0.1, 0.17],
  },
  vaslat: {
    name: "Vastus lateralis", group: "quads", src: "D", kind: "spindle",
    attach: "From the greater trochanter, the intertrochanteric line and the linea aspera to the patella and tibial tuberosity. Extends the knee.",
    fibres: [PATHS.vas_lat], patella: "vas_lat", belly: 3.5, tendon: [0.0, 0.14],
    drawFrom: ["femur", -0.9, -5.6, 13.5],      // [m] below the greater trochanter: Delp's path starts at the middle of the broad origin
  },
  vasmed: {
    name: "Vastus medialis", group: "quads", src: "D", kind: "spindle",
    attach: "From the linea aspera and the intertrochanteric line to the patella and tibial tuberosity. Extends the knee.",
    fibres: [PATHS.vas_med], patella: "vas_med", belly: 2.8, tendon: [0.0, 0.1],
    drawFrom: ["femur", 0.7, -11.0, 9.7],       // [m] the lower end of the intertrochanteric line
  },
  vasint: {
    name: "Vastus intermedius", group: "quads", src: "D", kind: "spindle", hidden: true,     // under the rectus femoris: measured, not drawn
    attach: "From the upper shaft of the femur to the patella and tibial tuberosity. Extends the knee.",
    fibres: [PATHS.vas_int], patella: "vas_int", belly: 2.0, tendon: [0, 0.14],
  },
  addmag: {
    name: "Adductor magnus", group: "adductors", src: "D", kind: "sheet",
    attach: "From the ischial and pubic rami and the ischial tuberosity to the linea aspera and the adductor tubercle. Adducts the thigh; its back part extends the hip.",
    fibres: [PATHS.add_mag1, PATHS.add_mag2, PATHS.add_mag3], strands: 5, belly: 1.2, tendon: [0.03, 0.08],
    // into the linea aspera "by means of a broad aponeurosis", the medial part in "a rounded tendon" (Gray);
    // Delp's shares (slack 0.06, 0.12, 0.249 m; fibres 0.087, 0.121, 0.131 m)
    tendonFibres: [[0, 0.41], [0, 0.50], [0, 0.66]],
  },
  bifem: {
    name: "Biceps femoris, long head", group: "hams", src: "D", kind: "spindle",
    attach: "From the ischial tuberosity to the head of the fibula and the lateral condyle of the tibia. Bends the knee and extends the hip.",
    fibres: [PATHS.bifemlh], belly: 1.9, tendon: [0.12, 0.2],
  },
  semiten: {
    name: "Semitendinosus", group: "hams", src: "D", kind: "spindle",
    attach: "From the ischial tuberosity to the upper shaft of the tibia. Bends the knee and extends the hip.",
    fibres: [PATHS.semiten], belly: 1.6, tendon: [0.06, 0.3],
  },
  semimem: {
    name: "Semimembranosus", group: "hams", src: "D", kind: "spindle", hidden: true,        // under the semitendinosus
    attach: "From the ischial tuberosity to the medial condyle of the tibia. Bends the knee and extends the hip.",
    fibres: [PATHS.semimem], belly: 1.8, tendon: [0.15, 0.1],
  },
  lat: {
    name: "Latissimus dorsi", group: "lats", src: "m", kind: "sheet", wrap: ["ribs"],
    attach: "From the spines of T7 to T12 and the lumbar vertebrae, the back of the iliac crest and the lowest three or four ribs, to the floor of the groove between the humerus's tubercles. Draws the arm down and back and turns it inward.",
    // top edge first; the upper fibres end lowest on the humerus (the tendon twists). Insertions [M]: the floor of the
    // groove, the nearest point of the humerus mesh to the old guess `groove(dy)` (0.9 to 1.1 cm in front of the bone;
    // moved 1.08, 1.03, 0.97, 0.93, 0.89, 0.87 cm)
    fibres: [
      [S.T7, innerShaft(-1.2), ["humerus", -1.97, 45.21, 16.7]],
      [S.T10, innerShaft(-0.6), ["humerus", -1.94, 45.8, 16.66]],
      [S.L1, innerShaft(0), ["humerus", -1.91, 46.4, 16.61]],
      [S.L4, innerShaft(0.5), ["humerus", -1.89, 46.89, 16.57]],
      // [M] the back third of the iliac crest's outer lip, on the hip bone mesh (was -3.6, 13.6, 9.6; moved 2.42 cm)
      [["pelvis", -3.64, 14.01, 7.22], innerShaft(0.9), ["humerus", -1.9, 47.29, 16.52]],
      // [M] the slips from the lowest ribs: on rib 11 (was -3.2, 26.5, 12.6, in the air beside it; moved 1.68 cm)
      [["thorax", -3.29, 26.86, 10.96], innerShaft(1.2), ["humerus", -1.91, 47.58, 16.48]],
    ], strands: 11, belly: 0.9, tendon: [0.1, 0.12],
    // Insertion: the 7.3 cm tendon (goldberg) over each fibre's length here in the anatomical position (21.6, 27.0,
    // 37.0, 40.8, 36.2, 25.1 cm). Origin: the thoracic and lumbar fibres arise "by tendinous fibers" through the
    // lumbodorsal fascia, the outer crest and rib slips are fleshy (Gray); what is left of each fibre once the
    // measured fascicle (gerling, the middle of each range: 24.75 cm thoracic, 29.3 cm lumbar) and the insertion
    // tendon are taken off: nothing for the thoracic fibres, 1% and 10% for the lumbar ones. The length of the lumbar
    // aponeurosis itself was not found measured. The thoracic fibres here are shorter than the measured fascicles plus
    // tendon (21.6 and 27.0 against 32 cm): the [m] paths, not the data, are the likelier fault.
    tendonFibres: [[0, 0.34], [0, 0.27], [0.01, 0.20], [0.10, 0.18], [0, 0.20], [0, 0.29]],
  },
  rhomboids: {
    name: "Rhomboids", group: "upperback", src: "m", kind: "sheet", wrap: ["ribs"],
    attach: "Minor: from the spines of C7 and T1 to the shoulder blade's inner border at the root of its spine. Major: from the spines of T2 to T5 to the inner border below that, down to the lower angle. They pull the shoulder blade back toward the spine.",
    // [M] major's upper insertion: the medial border, the same fraction of the way from the root to the angle as before
    // (was -8.0, 50.6, 7.9; moved 3.24 cm)
    fibres: [[S.C7, rootOfSpine], [S.T2, ["scapula", -10.65, 51.31, 6.18]], [S.T5, inferiorAngle]], strands: 7, belly: 0.7, tendon: [0.05, 0.05],
    // Minor: the tsm's Rhomboideus_S share (13%), split evenly (Gray names no tendinous end). Major: tendinous at the
    // spines and into "a narrow tendinous arch" at the border (Gray); Rhomboideus_I's share (19%), split evenly
    tendonFibres: [[0.07, 0.07], [0.10, 0.10], [0.10, 0.10]],
  },
  midtrap: {
    name: "Trapezius, middle fibres", group: "upperback", src: "m", kind: "sheet",
    attach: "From the spines of C7 and the upper thoracic vertebrae, running straight out to the inner edge of the acromion and the upper lip of the shoulder blade's spine (Gray). Pulls the shoulder blade back.",
    fibres: [[S.C7, ["scapula", -2.6, 55.5, 17.6]], [S.T1, ["scapula", -4.6, 55.1, 15.0]], [S.T3, ["scapula", -6.4, 54.4, 10.6]]], strands: 7, belly: 0.7, tendon: [0.12, 0.08],
    // from "a broad semi-elliptical aponeurosis" over C6 to T3, no tendon at the acromion (Gray): all of the tsm's
    // TrapeziusScapula_M share (28%) at the origin
    tendonFibres: [[0.28, 0], [0.28, 0], [0.28, 0]],
  },
  reardelt: {
    name: "Deltoid, posterior fibres", group: "reardelts", src: "m", kind: "sheet", wrap: ["humeralHead"],
    attach: "From the lower lip of the shoulder blade's spine, running forward and out to the deltoid tuberosity half-way down the outside of the humerus (Gray). Draws the arm back.",
    // [M] origins on the lower lip of the spine of the scapula ("Posterior or spinal fibers arise from the
    // lower lip of the posterior border of the spine of the scapula", Wikipedia citing Wheeless). The lip
    // was found on the Arm26 mesh as the edge just below the spine's dorsal ridge, keeping the old
    // medial-to-lateral spread. The earlier points sat 1.8–2.4 cm in front of the ridge, and one had been
    // snapped onto the top of the acromion (the middle deltoid's origin). Old → new: (-6.6, 53.5, 10.8) →
    // moved 1.74 cm; (-5.0, 54.2, 14.6) → moved 1.66 cm; (-3.46, 55.14, 17.08) → moved 2.34 cm.
    fibres: [[["scapula", -8.18, 54.21, 10.66], deltoidTuberosity(-0.5)], [["scapula", -6.62, 54.02, 14.27], deltoidTuberosity(0)], [["scapula", -5.72, 54.69, 16.68], deltoidTuberosity(0.4)]], strands: 7, belly: 0.9, tendon: [0.03, 0.14],
    // a plain attachment on the spine, "a thick tendon" at the tuberosity (Gray): the tsm's
    // DeltoideusScapula_P share (44%) at the insertion
    tendonFibres: [[0, 0.44], [0, 0.44], [0, 0.44]],
  },
  bicepsLong: {
    name: "Biceps brachii, long head", group: "biceps", src: "H", kind: "spindle",
    attach: "From the tubercle above the shoulder socket to the radial tuberosity. Bends the elbow and turns the palm up.",
    fibres: [ARM_PATHS.BIClong], belly: 1.7, tendon: [0.32, 0.16],
  },
  bicepsShort: {
    name: "Biceps brachii, short head", group: "biceps", src: "H", kind: "spindle",
    attach: "From the coracoid process to the radial tuberosity.",
    fibres: [ARM_PATHS.BICshort], belly: 1.7, tendon: [0.2, 0.17],
  },
  brachioradialis: {
    name: "Brachioradialis", group: "forearms", src: "m", kind: "spindle",
    attach: "From the ridge above the humerus's outer epicondyle to the base of the radius's styloid process, at the wrist. Helps bend the elbow.",
    // [M] origin on the lateral supracondylar ridge of the humerus mesh (was EJC + (-0.2, 6.2, 2.3); moved 1.42 cm)
    fibres: [[["humerus", -3.41, 29.7, 18], ["forearm", EJC[0] + 1.3, EJC[1] - 3.0, EJC[2] + 2.9], ["forearm", WJC[0] + 0.4, WJC[1] + 1.6, WJC[2] + 2.2]]], belly: 1.5, tendon: [0.02, 0.45],
  },
};

// The app's groups -> the muscles drawn for them
export const GROUPS = {};
for (const [key, m] of Object.entries(MUSCLES)) (GROUPS[m.group] ||= []).push(key);
