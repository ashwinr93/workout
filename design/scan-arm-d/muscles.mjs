// Muscles: where each one attaches, what it wraps round, and which on-screen group it belongs to.
//
// A muscle is a few fibres. A fibre is a path of points [segment, x, y, z], origin first, in the neutral global
// coordinates of skeleton.mjs (right side; the left mirrors Z). The drawn sheet is filled in between the fibres.
//
// Where the coordinates come from:
//   [D]  hip and thigh muscles: Delp 1990's measured paths, read from the OpenSim Gait 2392 file (gait2392.mjs).
//        Nothing changed but the origin, the units and the scale.
//   [H]  biceps: the OpenSim Arm26 file (after Holzbaur), the same way.
//   [T]  back-of-shoulder muscles: the thoracoscapular shoulder model's measured paths and wrapping surfaces (Seth et al.
//        2019, CC BY 4.0), read from its file into tsm.mjs. Its bones are Arm26's and Gait 2392's own meshes, so the
//        paths land on this skeleton through the bones they were placed on; nothing changed but the subject's scaling,
//        the origin, the units and the scale.
//   [m]  modelled: no open model file with the muscle was found, so the points are placed on this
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
import { EJC, WJC } from "./skeleton.mjs";
import { TSM_PATHS } from "./tsm.mjs";
import { ALL_MUSCLES } from "./allmuscles.mjs";
// a Gait 2392 path that gait2392.mjs does not carry (the hip flexors, batch 1's couch stretch), from the generated file of
// every path, in the same frame
const D_PATH = (name) => ALL_MUSCLES.find((m) => m[0] === "D" && m[1] === name)[3];
// the same for the thoracoscapular model's and Arm26's paths that tsm.mjs and gait2392.mjs do not carry (the chest, the
// front and middle deltoid and the triceps, batch 1's floor press); and each one's tendon share, tendon slack length
// over slack plus optimal fibre length (the model's own numbers, [force, fibre, slack] in the generated file)
const PATH_OF = (model, name) => ALL_MUSCLES.find((m) => m[0] === model && m[1] === name);
const T_PATH = (name) => PATH_OF("T", name)[3];
// Arm26's forearm points of the triceps are on the olecranon: they ride the ulna (engine.mjs), not the turning forearm
const H_PATH = (name) => PATH_OF("H", name)[3].map((p) => (p[0] === "forearm" && /^TRI/.test(name) ? ["ulna", ...p.slice(1)] : p));
const SHARE = (model, name) => { const [, fibre, slack] = PATH_OF(model, name)[2]; return Math.round(100 * slack / (slack + fibre)) / 100; };

export const SOURCES = {
  ackland: "Ackland DC et al. (2008), Moment arms of the muscles crossing the anatomical shoulder, J Anat 213:383-390, https://pmc.ncbi.nlm.nih.gov/articles/PMC2644775/ : eight cadaver arms, tendon excursion, scapula fixed, flexion 2.5 to 120 degrees. Table 1: posterior deltoid largest extensor arm 33.0 mm at 30 degrees, 16.3 at 120; latissimus superior 22.1 at 45 (0.1 at 120), middle 7.8 at 30, inferior 10.8 at 53. Curves read from Fig. 3 (+/-2 mm).",
  wheeless: "Deltoid muscle, Wikipedia (https://en.wikipedia.org/wiki/Deltoid_muscle, citing Wheeless' Textbook of Orthopaedics): posterior fibres arise from the lower lip of the posterior border of the spine of the scapula.",
  openstax: "Betts JG et al., Anatomy and Physiology 2e, OpenStax 2022, sections 11.5 (pectoral girdle and upper limbs) and 11.6 (pelvic girdle and lower limbs). Access for free at https://openstax.org/books/anatomy-and-physiology-2e/pages/1-introduction. Licence at the time of reading (2026-11-29): CC BY-NC-SA 4.0, changed from CC BY 4.0 in March 2026.",
  goldberg: "Goldberg BA et al. (2009), Latissimus dorsi tendon: an anatomic study, Am J Orthop 38(3):E64-E67, https://cdn.mdedge.com/files/s3fs-public/Document/September-2017/038030064E.pdf : the insertion tendon is 7.3 cm long on average (12 cadavers).",
  gerling: "Gerling ME, Brown SHM (2013), Architectural analysis and predicted functional capability of the human latissimus dorsi muscle, J Anat 223(2):112-122, https://pmc.ncbi.nlm.nih.gov/articles/PMC3724205 : Table 1 fascicle lengths, thoracic part 19.9 to 29.6 cm, lumbar-pelvic-costal part 25.7 to 32.9 cm.",
  tsm: "Seth A, Dong M, Matias R, Delp S (2019), Muscle contributions to upper-extremity movement and work from a musculoskeletal model of the human shoulder, Front Neurorobot 13:90 (parameters from van der Helm and Klein Breteler). File TSM_Ajay2019_noWeight.osim (github.com/ComputationalBiomechanicsLab/rmr-solver-py), byte-identical to TSM_subject_noWeight.osim in github.com/ComputationalBiomechanicsLab/rmr-solver, whose LICENSE_data puts the models under CC BY 4.0. Read by tools/from-opensim.py into tsm.mjs: the paths and wrapping ellipsoids of DeltoideusScapula_P, LatissimusDorsi_S/_M/_I, Rhomboideus_S/_I and TrapeziusScapula_S/_M. Optimal fibre length / tendon slack length, m: TrapeziusScapula_S 0.102/0.025, _M 0.086/0.033, Rhomboideus_S 0.103/0.016, _I 0.117/0.028, DeltoideusScapula_P 0.084/0.067, LatissimusDorsi_S 0.225/0.086, _M 0.282/0.100, _I 0.326/0.066.",
  charles: "Charles JP et al. (2016), Musculoskeletal geometry, muscle architecture and functional specialisations of the mouse hindlimb, J Anat 229(4):514-535, https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5013061/fullTextXML : a Hill-type model's tendon slack length stands for all the in-series elastic tissue, aponeurosis included, so even a muscle with no external tendon has one.",
  gray: "Gray H (1918), Anatomy of the Human Body, 20th ed. (public domain): the trapezius, latissimus dorsi and rhomboids (https://web.archive.org/web/20210410173450/https://www.bartleby.com/107/121.html) the deltoid (https://web.archive.org/web/20210108125221/https://www.bartleby.com/107/123.html), and the gluteals and adductor magnus (https://web.archive.org/web/2021/https://www.bartleby.com/107/128.html).",
};

// pad a path to n points by writing its point i twice (adds no length): sheets fill strands in point by point
const padTo = (f, n, i) => (f.length >= n ? f : padTo([...f.slice(0, i + 1), f[i], ...f.slice(i + 1)], n, i));
const DELT = TSM_PATHS.DeltoideusScapula_P;
// The tsm's thorax carries the neck vertebrae; this skeleton has C7 on the neck. An origin that lies on C7's mesh rides
// on the neck here: the same place, on the bone it is on.
const onC7 = (f) => [["neck", ...f[0].slice(1)], ...f.slice(1)];
// The lat's pale areas, [origin, insertion] per part. Insertion: the 7.3 cm tendon (goldberg) over each part's length
// here in the anatomical position (25.8, 28.8, 22.9 cm). Origin: the thoracic fibres arise "by tendinous fibers"
// through the lumbodorsal fascia and the rib slips are fleshy (Gray); for _S and _M, what is left once the measured
// fascicle (gerling, the middle of the thoracic range, 24.75 cm) and the insertion tendon are taken off: nothing for
// either, as both parts are shorter than the two together (32 cm); the rib part _I has none.
const LAT_TENDON = [[0, 0.28], [0, 0.25], [0, 0.32]];

// group: the app's name for it (library.js MUSCLES). belly: half-width of a drawn strand at its thickest, cm.
// tendon: the pale part at the origin end and the insertion end, as fractions of the length.
// drawFrom: where the drawn belly starts when the measured path starts part-way along a long origin.
// wrap: the surfaces its length wraps over (skeleton.mjs OBSTACLE); drawOver: the surfaces it is drawn over, drawing only.
// faces, glides (its BodyParts3D surface only, surface.mjs): faces, the wrapping surface its shell faces out from;
// glides, { bone: [from, to] }, the stretch of its path (0 to 1) that slides over that bone instead of riding it.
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
  // the hip flexors (batch 1, the couch stretch): Delp's two paths, the iliacus from the inside of the ilium and the
  // psoas from the lower spine, each over the brim of the pelvis (a point used only while the hip is short of 45 degrees
  // of flexion) to the lesser trochanter. Belly [m]; tendon at the insertion: Delp's shares (tendon slack over slack plus fibre:
  // iliacus 10 of 20 cm, psoas 16 of 26), the whole share put at the trochanter end, where "the tendon of the psoas
  // receives the fibres of the iliacus" (Gray), none at the origins, which are fleshy (Gray)
  iliacus: {
    name: "Iliacus", group: "hipflexors", src: "D", kind: "spindle",
    attach: "From the iliac fossa on the inside of the hip bone, over the brim of the pelvis, to the lesser trochanter of the femur with the psoas tendon. Flexes the hip.",
    fibres: [D_PATH("iliacus")], belly: 2.0, tendon: [0, 0.5],
  },
  psoas: {
    name: "Psoas major", group: "hipflexors", src: "D", kind: "spindle",
    attach: "From the bodies and transverse processes of the lumbar vertebrae, over the brim of the pelvis, to the lesser trochanter of the femur. Flexes the hip.",
    // its origin on the lumbar spine: Gait 2392 has no lumbar joint, so it puts the origin on the pelvis; this skeleton
    // bends at the lumbar spine, so the same point (the same neutral coordinates) rides the lumbar segment
    fibres: [D_PATH("psoas").map((q, i) => (i === 0 ? ["lumbar", ...q.slice(1)] : q))], belly: 2.2, tendon: [0, 0.6],
  },
  lat: {
    name: "Latissimus dorsi", group: "lats", src: "T", kind: "sheet", wrap: ["thorax"], drawOver: ["ribs"],
    attach: "From the spines of T7 to T12 and the lumbar vertebrae, the back of the iliac crest and the lowest three or four ribs, to the floor of the groove between the humerus's tubercles. Draws the arm down and back and turns it inward.",
    // [T] the thoracoscapular model's three parts, top edge first: _S from the spine at T6-T7, _M at T10, _I from the
    // lowest ribs; each passes two points on the back of the ribcage, then one or two near the armpit that move a little
    // as the arm rises (they ride on the shoulder's elevation, as in the model), to the floor of the groove. The model
    // has no lumbar or iliac fibres: its trunk is the thorax alone. _I has one moving point where the others have two; it
    // is written twice (no length) so the strands in between can be filled in point by point.
    // [M] _I's origin, 1.11 cm off the rib mesh, moved onto rib 11 at its nearest point ("the three or four lower ribs",
    // Gray; was -7.2, 27.13, 9.06; moved 1.11 cm)
    fibres: [TSM_PATHS.LatissimusDorsi_S, TSM_PATHS.LatissimusDorsi_M, padTo([["thorax", -6.98, 28.08, 9.59], ...TSM_PATHS.LatissimusDorsi_I.slice(1)], 5, 2)],
    strands: 9, belly: 0.9, tendon: [0.1, 0.12],
    tendonFibres: LAT_TENDON,
  },
  rhomboids: {
    name: "Rhomboids", group: "upperback", src: "T", kind: "sheet", wrap: ["thorax"], drawOver: ["ribs"],
    attach: "Minor: from the spines of C7 and T1 to the shoulder blade's inner border at the root of its spine. Major: from the spines of T2 to T5 to the inner border below that, down to the lower angle. They pull the shoulder blade back toward the spine.",
    // [T] Rhomboideus_S (C7 to the root of the spine) and Rhomboideus_I (T2 to the lower angle)
    fibres: [onC7(TSM_PATHS.Rhomboideus_S), TSM_PATHS.Rhomboideus_I], strands: 7, belly: 0.7, tendon: [0.05, 0.05],
    // Minor: the tsm's Rhomboideus_S share (13%), split evenly (Gray names no tendinous end). Major: tendinous at the
    // spines and into "a narrow tendinous arch" at the border (Gray); Rhomboideus_I's share (19%), split evenly
    tendonFibres: [[0.07, 0.07], [0.10, 0.10]],
  },
  midtrap: {
    name: "Trapezius, middle fibres", group: "upperback", src: "T", kind: "sheet", wrap: ["thorax"], drawOver: ["ribs"],
    attach: "From the spines of C7 and the upper thoracic vertebrae, running straight out to the inner edge of the acromion and the upper lip of the shoulder blade's spine (Gray). Pulls the shoulder blade back.",
    // [T] TrapeziusScapula_S (from C7) and TrapeziusScapula_M (from T1-T2), the model's parts that run out to the
    // acromion and spine: Gray's middle fibres. (Its TrapeziusClavicle_S, to the collarbone, is the upper fibres; its
    // TrapeziusScapula_I, from T7 to the root of the spine, the lower.)
    fibres: [onC7(TSM_PATHS.TrapeziusScapula_S), TSM_PATHS.TrapeziusScapula_M], strands: 7, belly: 0.7, tendon: [0.12, 0.08],
    // from "a broad semi-elliptical aponeurosis" over C6 to T3, no tendon at the acromion (Gray): all of each part's tsm
    // tendon share at the origin (TrapeziusScapula_S 19%, _M 28%)
    tendonFibres: [[0.19, 0], [0.28, 0]],
  },
  reardelt: {
    name: "Deltoid, posterior fibres", group: "reardelts", src: "T", kind: "sheet", wrap: ["deltsca"],
    attach: "From the lower lip of the shoulder blade's spine, running forward and out to the deltoid tuberosity half-way down the outside of the humerus (Gray). Draws the arm back.",
    // [T] its length is the thoracoscapular model's one path, DeltoideusScapula_P: from the spine, past a point on the
    // back of the shoulder blade, over the "deltsca" ellipsoid to the humerus.
    fibres: [TSM_PATHS.DeltoideusScapula_P],
    // Drawn as a fan (for drawing only; its length is the path above): the measured path in the middle, and either side
    // the medial and lateral ends of the posterior fibres' origin on the lower lip of the spine ("Posterior or spinal
    // fibers arise from the lower lip of the posterior border of the spine of the scapula", Wikipedia citing Wheeless;
    // [M], found on the Arm26 mesh as the edge just below the spine's dorsal ridge), joining the path at its point on
    // the shoulder blade and running with it to the one tendon.
    draw: [[["scapula", -8.18, 54.21, 10.66], ...DELT.slice(1)], DELT, [["scapula", -5.72, 54.69, 16.68], ...DELT.slice(1)]],
    strands: 7, belly: 0.9, tendon: [0.03, 0.14],
    // a plain attachment on the spine, "a thick tendon" at the tuberosity (Gray): the tsm's DeltoideusScapula_P share
    // (44%) at the insertion
    tendonFibres: [[0, 0.44], [0, 0.44], [0, 0.44]],
  },
  // batch 1, the floor press: the chest, the front and middle deltoid ([T], the thoracoscapular model's measured paths,
  // each with the model's own wrapping surface: the pectoralis over its thorax ellipsoid, the deltoid over deltsca, as the
  // posterior fibres) and the triceps ([H], Arm26's paths, over its "TRI" cylinder behind the elbow: skeleton.mjs OBSTACLE). Tendons: the model's share at the insertion (SHARE above;
  // an upper bound on the pale area, charles), none at a fleshy origin (Gray); belly [m] (stage 1's drawing only)
  pecClav: {
    name: "Pectoralis major, clavicular head", group: "chest", src: "T", kind: "spindle", wrap: ["thorax"],
    attach: "From the front of the inner half of the clavicle to the crest of the humerus's greater tubercle, at the outer lip of the groove between its tubercles. Brings the arm forward and across the chest.",
    // [T] PectoralisMajorClavicle_S. Fleshy from the clavicle; inserts by the muscle's one flat tendon (Gray)
    fibres: [T_PATH("PectoralisMajorClavicle_S")], belly: 1.5, tendon: [0, SHARE("T", "PectoralisMajorClavicle_S")],
  },
  pecStern: {
    name: "Pectoralis major, sternal head", group: "chest", src: "T", kind: "sheet", wrap: ["thorax"],
    attach: "From the front of the sternum, the cartilages of the upper six ribs and the aponeurosis of the external oblique, to the crest of the humerus's greater tubercle. Draws the arm down and across the chest and turns it inward.",
    // [T] its two measured parts, top edge first: PectoralisMajorThorax_M (from the sternum at the second rib) and
    // PectoralisMajorThorax_I (from the lower sternum and costal cartilages). Fleshy at the origin, the flat tendon at the
    // humerus (Gray); each part's share there
    fibres: [T_PATH("PectoralisMajorThorax_M"), T_PATH("PectoralisMajorThorax_I")], strands: 7, belly: 1.0, tendon: [0, 0.17],
    tendonFibres: [[0, SHARE("T", "PectoralisMajorThorax_M")], [0, SHARE("T", "PectoralisMajorThorax_I")]],
  },
  frontdelt: {
    name: "Deltoid, anterior fibres", group: "delts", src: "T", kind: "spindle", wrap: ["deltsca"], faces: "deltsca",
    attach: "From the front of the outer third of the clavicle, over the front of the shoulder, to the deltoid tuberosity half-way down the outside of the humerus (Gray). Raises the arm forward and turns it inward.",
    // [T] DeltoideusClavicle_A; "a thick tendon" at the tuberosity (Gray), the model's share there
    fibres: [T_PATH("DeltoideusClavicle_A")], belly: 1.6, tendon: [0, SHARE("T", "DeltoideusClavicle_A")],
    // its surface: a shell over the humeral head, which turns under it on the subdeltoid bursa ("between the deltoid and
    // the capsule of the shoulder-joint", Gray): it faces out from the tsm's deltsca and slides over the humerus for the
    // first 60% of its path (the head and greater tubercle, down to y 47, 6 cm above the tuberosity), riding it only
    // towards the tuberosity
    glides: { humerus: [0, 0.6] },
  },
  middelt: {
    name: "Deltoid, middle fibres", group: "delts", src: "T", kind: "spindle", wrap: ["deltsca"], faces: "deltsca",
    attach: "From the outer edge and top of the acromion, over the top of the shoulder, to the deltoid tuberosity of the humerus (Gray). Raises the arm out to the side.",
    // [T] DeltoideusScapula_M; the same thick tendon, the model's share
    fibres: [T_PATH("DeltoideusScapula_M")], belly: 1.8, tendon: [0, SHARE("T", "DeltoideusScapula_M")],
    glides: { humerus: [0, 0.6] },          // the same bursa, over the greater tubercle
  },
  tricepsLong: {
    name: "Triceps brachii, long head", group: "triceps", src: "H", kind: "spindle", wrap: ["tri"],
    attach: "From the infraglenoid tubercle under the shoulder socket to the olecranon of the ulna. Straightens the elbow and helps draw the arm back.",
    // [H] TRIlong. "A flattened tendon" at the shoulder blade and the common tendon at the olecranon (Gray, both ends
    // tendinous, how much each not given): Arm26's share, split evenly
    fibres: [H_PATH("TRIlong")], belly: 1.8, tendon: [SHARE("H", "TRIlong") / 2, SHARE("H", "TRIlong") / 2],
  },
  tricepsLat: {
    name: "Triceps brachii, lateral head", group: "triceps", src: "H", kind: "spindle", wrap: ["tri"],
    attach: "From the back of the humerus above the groove for the radial nerve to the olecranon of the ulna. Straightens the elbow.",
    // [H] TRIlat; fleshy from the humerus, the common tendon at the olecranon (Gray): Arm26's share there
    fibres: [H_PATH("TRIlat")], belly: 1.8, tendon: [0, SHARE("H", "TRIlat")],
    // its surface rides the humerus only where it arises, above the radial groove (the top quarter of its path); below,
    // it lies over the medial head and slides with it
    glides: { humerus: [0.25, 1] },
  },
  tricepsMed: {
    name: "Triceps brachii, medial head", group: "triceps", src: "H", kind: "spindle", wrap: ["tri"],
    attach: "From the back of the humerus below the groove for the radial nerve to the olecranon of the ulna. Straightens the elbow.",
    // [H] TRImed; the same
    fibres: [H_PATH("TRImed")], belly: 1.5, tendon: [0, SHARE("H", "TRImed")],
    // its origin "extends down to within 2.5 cm of the trochlea" (Gray): below that (the path's last 10%, y 26.2 down,
    // the elbow's centre at 23.7) it slides over the back of the lower humerus instead of riding it
    glides: { humerus: [0.9, 1] },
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
