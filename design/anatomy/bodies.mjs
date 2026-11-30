// Stage 6: the body. The muscles and skeleton stay as they are; the body's shape and how it is drawn are the options.
// Each option is a shape (skin.mjs: MakeHuman's base mesh moved by its own macro targets) and a look: the skin's colour,
// shaded for its form (gl.mjs, uSkinLook), outlined at its silhouette only, and optionally gym shorts as a region of the
// skin. Each is shown standing, three-quarter from the front and from the back, and in the row's teaching loop.
import { prepareFigure, drawFigure } from "./figure.mjs";
import { solve, at } from "./engine.mjs";
import { poseBody, shapeInfluences, BODY_PART, BODY_INDEX } from "./skin.mjs";
import { JOINT, LANDMARK } from "./skeleton.mjs";
import { GROUNDS } from "./real.mjs";
import { REP_CAMS } from "./teach.mjs";

// the skin: a warm mid tan, darker than the paper ground and the bones, far in hue from the muscle map's green and its
// slate stripes, so the cutaway's window still reads as the brightest, greenest thing in the picture
export const SKIN_TONE = "#c49a7c", SHORTS_COLOUR = "#3e4a5e";
// the rep's view for the new bodies: the owner's raised view (40° above), turned 15° toward the supporting arm instead of
// 10°. Their deeper chests hide more of that arm's upper half: at 10° it showed 44-49% (the limit is 50%), at 15° 51-53%,
// with the window into the trunk at 90-102% of today's body's (check.mjs, stage 6)
export const TURNED = { ...REP_CAMS.raised, yaw: REP_CAMS.raised.yaw - 5 };
export const BODIES = {
  today: { label: "Today's body", note: ": MakeHuman's base mesh as stage 3 fitted it, drawn as before (for comparison)", shape: "today", look: null },
  athletic: { label: "1. Athletic man", note: ": MakeHuman's young man, its muscle slider three-quarters of the way up (half its maximum muscle shape), in gym shorts", shape: "athletic", rep: TURNED, look: { skin: SKIN_TONE, shorts: SHORTS_COLOUR } },
  muscular: { label: "2. More muscular man", note: ": the same man with the muscle slider at the top (its whole muscle shape)", shape: "muscular", rep: TURNED, look: { skin: SKIN_TONE, shorts: null } },
  scan: { label: "3. The scanned man's own skin", note: ": BodyParts3D's man, whose bones and muscles these are, his trunk, hips and legs worn by MakeHuman's mesh (its arms, hands, feet and head kept: his are posed differently), in gym shorts", shape: "scan", rep: TURNED, look: { skin: SKIN_TONE, shorts: SHORTS_COLOUR } },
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

// A few measures of each body, standing in the neutral pose (cm, across: our z): the shoulders at their widest (the
// deltoids, within 6 cm of the shoulder joints' height), the waist at its narrowest (trunk only, between the hip joints
// and the T12/L1 joint), the hips at their widest (the pelvis and thighs, from 12 cm below the hip joints to 8 cm above)
export function bodyMeasures(body) {
  const B = BODIES[body], P = poseBody(solve({ pelvis: { x: 0, y: 0 } }), {}, undefined, shapeInfluences(B.shape));
  // the body cut by level planes a centimetre apart: where each plane crosses the edges of the parts' triangles, the
  // widest span across (z) at that level
  const width = (parts, y0, y1) => {
    const out = [];
    for (let y = y0; y <= y1; y += 1) {
      let lo = 1e9, hi = -1e9;
      for (let t = 0; t < BODY_INDEX.length; t += 3) {
        const v = [BODY_INDEX[t], BODY_INDEX[t + 1], BODY_INDEX[t + 2]];
        if (!v.every((i) => parts.has(BODY_PART[i]))) continue;
        for (let e = 0; e < 3; e++) {
          const a = v[e], b = v[(e + 1) % 3], ya = P[3 * a + 1], yb = P[3 * b + 1];
          if ((ya - y) * (yb - y) > 0 || ya === yb) continue;
          const f = (y - ya) / (yb - ya), z = P[3 * a + 2] + f * (P[3 * b + 2] - P[3 * a + 2]); lo = Math.min(lo, z); hi = Math.max(hi, z);
        }
      }
      if (hi > lo) out.push(hi - lo);
    }
    return out;
  };
  const shY = JOINT.humerus[1], hipY = JOINT.femur[1], ribY = JOINT.thorax[1];
  const shoulder = Math.max(...width(new Set(["thorax", "scapulaL", "scapulaR", "clavicleL", "clavicleR", "humerusL", "humerusR"]), shY - 6, shY + 6));
  const waist = Math.min(...width(new Set(["thorax", "lumbar", "pelvis"]), hipY + 8, ribY));
  const hip = Math.max(...width(new Set(["pelvis", "femurL", "femurR"]), hipY - 12, hipY + 8));
  const r2 = (x) => Math.round(x * 100) / 100;
  return { shoulder: r2(shoulder), waist: r2(waist), hip: r2(hip), shoulderToWaist: r2(shoulder / waist), waistToHip: r2(waist / hip), shoulderToHip: r2(shoulder / hip) };
}
