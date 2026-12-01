// Stage 7: the body as a person. The model body (teach.mjs MODEL_BODY: B, the chest at half) in seven still poses (the
// pose sheet), today's linear blending against dual quaternions at the raised shoulder and the deep hip, and two
// options beside today's look, on the sheet and in stage 5's row loop:
//   Option 1, head and ground: MakeHuman's short hair, eyebrows, eyes with an iris and eyelashes, and a soft contact
//     shadow where he is on the floor or the bench; the reduced mesh and the flat skin as today
//   Option 2: the same on MakeHuman's whole mesh (13,380 vertices, not 3,500) with its young light-skinned man's skin
//     texture, tinted to today's skin tone
// Both relax the hands that hold nothing (person.mjs RELAX). person.mjs says where each piece comes from.
import { prepareFigure, drawFigure, influencesFor, bodyBuffer } from "./figure.mjs";
import { solve, at, camera } from "./engine.mjs";
import { poseBody } from "./skin.mjs";
import { LANDMARK, BODY } from "./skeleton.mjs";
import { EXERCISES, BENCH } from "./exercises.mjs";
import { GROUNDS } from "./real.mjs";
import { MODEL_BODY, prepareTeach } from "./teach.mjs";
import { loadPerson, personFrame, contactPoints, contactShadow, relaxedInfluences, SHADOW } from "./person.mjs";

export const OPTIONS = {
  today: { label: "B as it is", note: ": stage 6's model body (3,500 vertices, flat skin, no hair or face)", head: false, whole: false, relax: false },
  head: { label: "Option 1: head and ground", note: ": MakeHuman's short hair, eyebrows, eyes and eyelashes, a contact shadow, relaxed hands; today's mesh and flat skin", head: true, whole: false, relax: true },
  skin: { label: "Option 2: skin and the whole mesh", note: ": option 1 on MakeHuman's whole mesh (13,380 vertices) with its skin texture, tinted to today's tone", head: true, whole: true, relax: true },
};
// the blending the options use: linear, as today. Dual quaternions (the close-ups) keep the raised arm's thickness but
// fold the skin below the armpit into a flap, which is worse than linear's pinch; at the hip the two barely differ
export const PERSON_BLEND = { mode: "linear" };

const squat = EXERCISES.find((e) => e.id === "gobletsquat"), row = EXERCISES.find((e) => e.id === "sarow");
const STAND_Y = -at(solve({ pelvis: { x: 0, y: 0 } }), LANDMARK.heel, "R")[1];
const stand = (extra = {}) => ({ pelvis: { x: 0, y: STAND_Y }, ...extra });
// the hip hinge: the trunk 60 degrees forward [m], the hips pushed back over heels a little ahead of them, the knees soft
// (the feet reach the floor wherever the pelvis is), the arms hanging straight down
const HINGE = { lean: 60, back: -16, drop: 7 };
const hinge = () => ({
  pelvis: { x: HINGE.back, y: STAND_Y - HINGE.drop, lean: HINGE.lean }, spine: { neck: -10, head: -15 },
  R: { shoulder: [HINGE.lean, 0, 0] }, L: { shoulder: [HINGE.lean, 0, 0] },
  reach: { legR: { ankle: [0, BODY.ankleHeight, 9], pole: [1, 0, 0.1] }, legL: { ankle: [0, BODY.ankleHeight, -9], pole: [1, 0, -0.1] } },
});
// lying on the back, the arms pressed straight up (as at the top of a floor press), legs straight: the pelvis turned
// 90 degrees back, then lowered until the lowest point of the body is on the floor (placed() below)
const supine = () => ({ pelvis: { x: 0, y: 12, lean: -90 }, spine: { head: 6 }, R: { shoulder: [90, 0, 0], pron: 90 }, L: { shoulder: [90, 0, 0], pron: 90 } });
export const POSES = {
  front: { label: "Standing, from the front", ex: null, pose: () => stand(), cam: { yaw: -72, pitch: 6 } },
  back: { label: "Standing, from behind", ex: null, pose: () => stand(), cam: { yaw: 108, pitch: 6 } },
  overhead: { label: "Right arm straight overhead", ex: null, pose: () => stand({ R: { sc: [0, 20], shoulder: [170, 0, 0] } }), cam: { yaw: -62, pitch: 6 }, close: { lm: "humerus", side: "R", zoom: 3.2 } },
  squat: { label: "The bottom of the goblet squat", ex: squat, pose: () => squat.pose(0), cam: squat.figure.cam, close: { lm: "femur", side: "R", zoom: 3.2 } },
  hinge: { label: "A hip hinge", ex: null, pose: hinge, cam: { yaw: -22, pitch: 6 } },
  supine: { label: "On the back, the arms pressed up", ex: null, pose: supine, cam: { yaw: -28, pitch: 16 }, floor: true },
  rowtop: { label: "The top of the row", ex: row, pose: () => row.pose(1), cam: row.figure.cam },
};
const placed = new Map();
function poseOf(id) {
  let p = placed.get(id); if (p) return p;
  p = POSES[id].pose();
  if (POSES[id].floor) {                                 // set the body down on the floor
    const P = poseBody(solve(p), p, undefined, influencesFor(exOf(id), MODEL_BODY.shape));
    let lo = Infinity; for (let v = 1; v < P.length; v += 3) lo = Math.min(lo, P[v]);
    p = { ...p, pelvis: { ...p.pelvis, y: p.pelvis.y - lo } };
  }
  placed.set(id, p); return p;
}
const exs = new Map();
function exOf(id) {
  let e = exs.get(id); if (e) return e;
  const P = POSES[id], base = P.ex || squat;
  e = { ...base, id: "sheet-" + id, pose: () => poseOf(id), props: P.ex ? P.ex.props : [], hands: P.ex ? P.ex.hands : {}, muscles: { main: [], help: [] },
    figure: { ...base.figure, cam: P.cam, sides: [], arrow: [0, 0, 0] } };
  exs.set(id, e); return e;
}
// where the body can rest: the floor, and the bench's top in the row
const surfacesOf = (ex) => (ex.id.endsWith("rowtop") || ex.id === "sarow" ? [{ y: 0 }, { y: BENCH.top, x: BENCH.x, z: BENCH.z }] : [{ y: 0 }]);

// The person's parts for one frame: the reduced body re-posed (with this blending and the hands relaxed), or the whole
// mesh; the head's pieces; the shadow's points. paint: the cutaway's field on the reduced mesh, or null
function personParts(L, opt, ex, F, pose, blend, paint, shape) {
  let inf = influencesFor(ex, shape);
  if (opt.relax) inf = relaxedInfluences(inf, ["R", "L"].filter((s) => !ex.hands || !ex.hands[s]));
  const P = poseBody(F, pose, undefined, inf, { blend });
  const out = { reduced: bodyBuffer(P, paint, shape) };
  if (opt.head) {
    const pf = personFrame(L, F, pose, inf, { blend, whole: opt.whole, paint, shape });
    const shadowP = pf.body ? pf.body.P : P, surf = surfacesOf(ex), pts = contactPoints(shadowP, surf);
    out.person = { pieces: pf.pieces, body: pf.body || null, floor: pts[0] };
    if (pts[1] && pts[1].length) {                     // the bench: the lowest point in each 4 cm cell, then the 48 lowest
      const cells = new Map();
      for (const q of pts[1]) { const k = Math.round(q[0] / 4) + "," + Math.round(q[2] / 4), o = cells.get(k); if (!o || q[3] < o[3]) cells.set(k, q); }
      const lowest = [...cells.values()].sort((a, b) => a[3] - b[3]).slice(0, 48);
      out.person.benchShade = { pts: new Float32Array(lowest.flat()), reach: SHADOW.reach, alpha: 0.5 };
    }
  }
  return out;
}

// ---------------------------------------------------------------- the pose sheet
// one pose in one option: a figure scene (stage 3's "form" look with stage 6's skin), its body and pieces our own
export function prepareSheet(L, option, id, { W, H, k = 2, blend, close = false }) {
  const opt = OPTIONS[option], ex = exOf(id), shape = MODEL_BODY.shape, G = GROUNDS.paper;
  blend ||= opt.head ? PERSON_BLEND.mode : "linear";
  let sc = prepareFigure(ex, { W, H, look: "form", k, pad: 10, shape });
  if (close) {                                           // a close-up: the camera centred on the joint, zoomed in
    const c = close === true ? POSES[id].close : close, F = solve(poseOf(id)), j = F.P[c.lm + c.side] || F.P[c.lm], anchor = [j[0] + (c.dx || 0), j[1] + (c.dy || 0), j[2]], scale = sc.fit.scale * c.zoom;
    const q = camera(POSES[id].cam, scale).to(anchor), fit = { scale, ox: W / 2 - q[0], oy: H / 2 - q[1] };
    sc = { ...sc, fit, C: camera(POSES[id].cam, fit.scale, fit.ox, fit.oy) };
  }
  if (POSES[id].floor) {                                 // lying down: the floor runs under the whole body, not only the feet
    const P = poseBody(solve(poseOf(id)), poseOf(id), undefined, influencesFor(ex, shape)), m = 14;
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (let v = 0; v < P.length; v += 3) { x0 = Math.min(x0, P[v]); x1 = Math.max(x1, P[v]); z0 = Math.min(z0, P[v + 2]); z1 = Math.max(z1, P[v + 2]); }
    sc = { ...sc, floor: [[x0 - m, 0, z0 - m], [x1 + m, 0, z0 - m], [x1 + m, 0, z1 + m], [x0 - m, 0, z1 + m]] };
  }
  const base = sc.frame, memo = new Map();
  const frame = (u) => {
    let f = memo.get(u); if (f) return f;
    const f0 = base(u), pose = ex.pose(u), parts = personParts(L, opt, ex, f0.F, pose, blend, null, shape);
    memo.set(u, f = { ...f0, body: parts.reduced, person: parts.person || null }); return f;
  };
  return { ...sc, frame, body: "solid", skin: MODEL_BODY.look.skin, bodyLook: MODEL_BODY.look, pathAlpha: 0, bgColor: G.bg, colors: G.colors, lookName: G.look, gl: G.gl,
    underlay: opt.head ? (ctx, fr, u, s) => fr.person && contactShadow(ctx, s, fr.person.floor) : null };
}
export function drawSheet(R, out, sc) { drawFigure(R, out, sc, 0, "lift"); }

// ---------------------------------------------------------------- the row's loop with an option
// stage 5's loop (teach.mjs, the model body) with this option's person: its frames gain the person; the cutaway's
// frames carry the window's field onto the whole mesh (teach.mjs calls sc.personCut)
export function prepareTeachPerson(L, option, ex, opts) {
  const opt = OPTIONS[option], sc = prepareTeach(ex, opts), shape = sc.shape;
  if (!opt.head && !opt.relax) return sc;
  const blend = PERSON_BLEND.mode, base = sc.frame, memo = new Map();
  sc.frame = (u) => {
    const key = Math.round(u * 1000); let f = memo.get(key); if (f) return f;
    const f0 = base(u), parts = personParts(L, opt, ex, f0.F, ex.pose(u), blend, null, shape);
    memo.set(key, f = { ...f0, body: parts.reduced, person: parts.person || null }); return f;
  };
  // the cutaway: the reduced body's window field (computed by teach.mjs on the reduced body) carried onto the whole mesh
  sc.personCut = (f0, paint, u) => {
    if (!opt.whole) return f0.person;
    const parts = personParts(L, opt, ex, f0.F, ex.pose(u), blend, paint, shape);
    return parts.person;
  };
  sc.underlay = (ctx, fr, u, s) => fr.person && contactShadow(ctx, s, fr.person.floor);
  return sc;
}
export { loadPerson };
