// Stage 6: the body. The muscles and skeleton stay as they are; the body's shape and how it is drawn are the options.
// Each option is a shape (skin.mjs: MakeHuman's base mesh moved by its own macro targets) and a look: the skin's colour,
// shaded for its form (gl.mjs, uSkinLook), outlined at its silhouette only, and optionally gym shorts as a region of the
// skin. Each is shown standing, three-quarter from the front and from the back, and in the row's teaching loop.
import { prepareFigure, drawFigure } from "./figure.mjs";
import { solve, at } from "./engine.mjs";
import { poseBody, shapeInfluences, BODY_PART, BODY_INDEX } from "./skin.mjs";
import { JOINT, LANDMARK, LEVEL } from "./skeleton.mjs";
import { GROUNDS } from "./real.mjs";
import { REP_CAMS } from "./teach.mjs";

// the skin: a warm mid tan, darker than the paper ground and the bones, far in hue from the muscle map's green and its
// slate stripes, so the cutaway's window still reads as the brightest, greenest thing in the picture
export const SKIN_TONE = "#c49a7c", SHORTS_COLOUR = "#3e4a5e";
// the rep's view for the new bodies: the owner's raised view (40° above), turned 15° toward the supporting arm instead of
// 10°. Their deeper chests hide more of that arm's upper half: at 10° it showed 44-49% (the limit is 50%), at 15° 51-53%,
// with the window into the trunk at 86-92% of today's body's (check.mjs, stage 6). B's chest and shoulders hide more
// again (48-50% at 15°), so its rep is turned 17° (50-51%)
export const TURNED = { ...REP_CAMS.raised, yaw: REP_CAMS.raised.yaw - 5 }, TURNED_MORE = { ...REP_CAMS.raised, yaw: REP_CAMS.raised.yaw - 7 };
export const BODIES = {
  today: { label: "Today's body", note: ": MakeHuman's base mesh as stage 3 fitted it, drawn as before (for comparison)", shape: "today", look: null },
  athletic: { label: "Round one's athletic man", note: ": MakeHuman's young man, its muscle slider three-quarters of the way up, in gym shorts (the reference)", shape: "athletic", rep: TURNED, look: { skin: SKIN_TONE, shorts: SHORTS_COLOUR } },
  regular: { label: "A. Trains regularly", note: ": the muscle slider seven-eighths of the way up, MakeHuman's shoulder, arm, chest, back and leg muscle shapes at half, a little V-shape, stomach tone and neck", shape: "regular", rep: TURNED, look: { skin: SKIN_TONE, shorts: SHORTS_COLOUR } },
  built: { label: "B. Clearly built", note: ": the muscle slider at the top and the same region shapes all the way (its rep turned 17°, so its chest hides no more of the supporting arm)", shape: "built", rep: TURNED_MORE, look: { skin: SKIN_TONE, shorts: SHORTS_COLOUR } },
};
// standing: the neutral pose (the anatomical position) seen three-quarter from the front and from the back
export const STAND_VIEWS = { front: { yaw: -50, pitch: 6 }, back: { yaw: 130, pitch: 6 } };

// standing on the floor: the pelvis raised until the heels are at floor level (y = 0)
const STAND_Y = -at(solve({ pelvis: { x: 0, y: 0 } }), LANDMARK.heel, "R")[1];
function standingEx(ex, view) {
  const cam = STAND_VIEWS[view];
  return { ...ex, id: "stand-" + view, pose: () => ({ pelvis: { x: 0, y: STAND_Y } }), props: [], hands: {}, muscles: { main: [], help: [] },
    figure: { ...ex.figure, cam, sides: [], arrow: [0, 0, 0] } };
}
export function prepareStanding(ex, body, view, { W, H, k = 2 }) {
  const B = BODIES[body], sc = prepareFigure(standingEx(ex, view), { W, H, look: "form", k, pad: 8, shape: B.shape });
  const G = GROUNDS.paper;
  return { ...sc, body: "solid", skin: B.look ? B.look.skin : "#a69d8f", bodyLook: B.look, pathAlpha: 0, bgColor: G.bg, colors: G.colors, lookName: G.look, gl: G.gl };
}
export function drawStanding(R, out, sc) { drawFigure(R, out, sc, 0, "lift"); }

// A few measures of each body, standing in the neutral pose (cm). Widths are across (our z): the shoulders at their widest
// (the deltoids, within 6 cm of the shoulder joints' height), the waist at its narrowest (trunk only, between 8 cm above
// the hip joints and the T12/L1 joint) and at the navel, the chest at nipple height (the ribcage only, the arms left out),
// the hips at their widest (the pelvis and thighs, from 12 cm below the hip joints to 8 cm above). Girths are a tape's
// length round a level cut (the convex hull of where the cut crosses the part's triangles): the right upper arm halfway
// from shoulder to elbow (hanging, relaxed), the right thigh at its largest from 5 to 20 cm below the hip joint.
// ANSUR_MEN: the same measures' means for ANSUR II's 1,177 men 171.5-176.5 cm tall, as skeleton.mjs records them (FLESH);
// the arm's is flexed there, ours relaxed; no spread is on hand, so no percentiles
export const ANSUR_MEN = { shoulder: 50.9, chest: 28.8, waistNavel: 32.4, hip: 34.3, arm: 35.7, thigh: 62.1 };
export function bodyMeasures(body) {
  const B = BODIES[body], P = poseBody(solve({ pelvis: { x: 0, y: 0 } }), {}, undefined, shapeInfluences(B.shape));
  // where the level plane at y crosses the edges of the parts' triangles: [z, x] points
  const cut = (parts, y) => {
    const pts = [];
    for (let t = 0; t < BODY_INDEX.length; t += 3) {
      const v = [BODY_INDEX[t], BODY_INDEX[t + 1], BODY_INDEX[t + 2]];
      if (!v.every((i) => parts.has(BODY_PART[i]))) continue;
      for (let e = 0; e < 3; e++) {
        const a = v[e], b = v[(e + 1) % 3], ya = P[3 * a + 1], yb = P[3 * b + 1];
        if ((ya - y) * (yb - y) > 0 || ya === yb) continue;
        const f = (y - ya) / (yb - ya); pts.push([P[3 * a + 2] + f * (P[3 * b + 2] - P[3 * a + 2]), P[3 * a] + f * (P[3 * b] - P[3 * a])]);
      }
    }
    return pts;
  };
  const span = (pts) => pts.length ? Math.max(...pts.map((p) => p[0])) - Math.min(...pts.map((p) => p[0])) : 0;
  const hull = (pts) => {
    if (pts.length < 3) return 0;
    const q = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]), x = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lo = [], hi = []; for (const p of q) { while (lo.length > 1 && x(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
    for (const p of q.reverse()) { while (hi.length > 1 && x(hi[hi.length - 2], hi[hi.length - 1], p) <= 0) hi.pop(); hi.push(p); }
    const h = lo.slice(0, -1).concat(hi.slice(0, -1)); let L = 0; for (let i = 0; i < h.length; i++) { const a = h[i], b = h[(i + 1) % h.length]; L += Math.hypot(a[0] - b[0], a[1] - b[1]); } return L;
  };
  const range = (y0, y1) => { const ys = []; for (let y = y0; y <= y1; y += 1) ys.push(y); return ys; };
  const shY = JOINT.humerus[1], hipY = JOINT.femur[1], ribY = JOINT.thorax[1], elY = JOINT.forearm[1];
  const TRUNK = new Set(["thorax", "lumbar", "pelvis"]);
  const shoulder = Math.max(...range(shY - 6, shY + 6).map((y) => span(cut(new Set(["thorax", "scapulaL", "scapulaR", "clavicleL", "clavicleR", "humerusL", "humerusR"]), y))));
  const waist = Math.min(...range(hipY + 8, ribY).map((y) => span(cut(TRUNK, y))).filter((w) => w > 0));
  const waistNavel = span(cut(TRUNK, LEVEL.navel)), chest = span(cut(new Set(["thorax"]), (LEVEL.xiph + LEVEL.supra) / 2));
  const hip = Math.max(...range(hipY - 12, hipY + 8).map((y) => span(cut(new Set(["pelvis", "femurL", "femurR"]), y))));
  const arm = hull(cut(new Set(["humerusR"]), (shY + elY) / 2)), thigh = Math.max(...range(hipY - 20, hipY - 5).map((y) => hull(cut(new Set(["femurR"]), y))));
  const r1 = (x) => Math.round(x * 10) / 10, r2 = (x) => Math.round(x * 100) / 100;
  return { shoulder: r1(shoulder), chest: r1(chest), waist: r1(waist), waistNavel: r1(waistNavel), hip: r1(hip), arm: r1(arm), thigh: r1(thigh),
    shoulderToWaist: r2(shoulder / waist), waistToHip: r2(waist / hip), shoulderToHip: r2(shoulder / hip) };
}
