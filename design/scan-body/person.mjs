// Stage 7: the body as a person. Two things the model body (stage 6, skin.mjs on body.mjs's 3,500 vertices) lacks:
//   the head's pieces: hair, eyebrows, eyes with an iris, eyelashes, MakeHuman's own (tools/person.py, person-head.mjs,
//     textures in person/), fitted to the shape by MakeHuman's own references and posed by the same influences
//   the whole mesh: MakeHuman's 13,380 vertices with their texture coordinates (person-body.mjs), so a skin texture
//     (MakeHuman's young light-skinned man, person/skin.jpg) can lie on it, and the navel, nipples, lips and the line
//     down the chest it has can show
// and one thing for the ground: a soft contact shadow where the body is on the floor or the bench (contactShadow).
// Nothing here is drawn by hand: every shape and texture is MakeHuman's (CC0), and where the whole mesh needs the
// reduced mesh's per-vertex fields (the cutaway's window, the shorts), they are carried over by where each whole-mesh
// vertex lies on the reduced surface in the rest pose (`carry`).
import { poseBody, bodyNormals, shapeRest, shapeBones, shortsField, restOn, unpackAlt, BODY_INDEX, BODY_SIZE } from "./skin.mjs";
import { BODY_MESH } from "./body.mjs";
import { unpackMoves, applyMoves, keepJoints, restPosed, JOINT_DQ } from "./moves.mjs";
import { finishPieces, onGarment } from "./finish.mjs";

const bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const u16 = (s) => new Uint16Array(bytes(s).buffer);
export function unpackMesh(D) {
  const q = u16(D.pos), N = D.vertices, REST = new Float32Array(N * 3);
  for (let i = 0; i < N * 3; i++) REST[i] = D.lo[i % 3] + q[i] * D.step[i % 3];
  const uvq = u16(D.uv), uv = new Float32Array(uvq.length); for (let i = 0; i < uvq.length; i++) uv[i] = uvq[i] / 65535;
  const corner = Uint32Array.from(u16(D.corner)), ib = Uint32Array.from(u16(D.idx));
  // the triangles over the vertices themselves (for normals smooth across the texture's seams)
  const iv = new Uint32Array(ib.length); for (let i = 0; i < ib.length; i++) iv[i] = corner[ib[i]];
  const M = { N, REST, INF: bytes(D.inf), WT: bytes(D.wt), corner, uv, ib, iv, texture: D.texture };
  if (D.alt) M.ALT = unpackAlt(D.alt, D);           // the scan man's arm (skin.mjs unpackAlt)
  return M;
}

// The textures, as images (decoded once); the skin's mean colour, so it can be tinted to stage 6's skin tone. Round two
// adds the same skin evened (tools/even-skin.py: its broad tone divided out from its own data, its detail kept); route B
// stage 2 adds it plain (tools/plain-skin.py: one tone, the head evened; options/scan-look.html)
const TEXTURES = { skin: "person/skin.jpg", skinEven: "person/skin-even.jpg", skinPlain: "person/skin-plain.jpg", hair: "person/hair.png", brows: "person/brows.png", lashes: "person/lashes.png", eyes: "person/eyes.jpg" };
// the picked man (route B, stage 3a; built by options/build-scan.sh): the plain skin always
TEXTURES.skin = TEXTURES.skinPlain;
// the whole mesh, one module per shape (tools/person.py); the head's pieces are the same for every shape
const BODIES = { builtChest50: "./person-body.mjs", builtWide: "./person-body-builtWide.mjs", builtWider: "./person-body-builtWider.mjs", fitted: "./person-body-fitted.mjs", fittedLean: "./person-body-fittedLean.mjs" };
// the woman (2026-12-02, a first look): her three builds, each with its own head's pieces (fitted to her face and neck by
// the same references); every other shape shares the man's head
const WOMEN = ["womanToned", "womanAthletic", "womanStrong"];
for (const w of WOMEN) BODIES[w] = `./person-body-${w}.mjs`;
const HEADS = Object.fromEntries(WOMEN.map((w) => [w, `./person-head-${w}.mjs`])); HEADS.fittedLean = "./person-head-fittedLean.mjs";
function image(src) { return new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => no(new Error("no texture " + src)); im.src = src; }); }
function meanColour(im) {
  const c = document.createElement("canvas"); c.width = 64; c.height = 64; const x = c.getContext("2d"); x.drawImage(im, 0, 0, 64, 64);
  const d = x.getImageData(0, 0, 64, 64).data; let r = 0, g = 0, b = 0, n = 0;
  for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200 && d[i] + d[i + 1] + d[i + 2] > 60) { r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; }
  return [r / n / 255, g / n / 255, b / n / 255];
}

const cache = new Map(), once = (k, f) => cache.get(k) || cache.set(k, f()).get(k);
// { head, body (null unless asked), images (images.skin: the chosen skin), skinMean, shape, ms } ; base: the page's URL
// to resolve against; query: added to each texture's URL (the app's release stamp, player.mjs); shape: which whole mesh; skin: which texture (a TEXTURES name)
// relief (stage 8): also the skin's relief from the muscles under it (relief-<shape>.mjs), for personFrame's `relief`
// moves (stage 10): also the skin's binding to the muscles under it (moves-<shape>.mjs), for personFrame's `moves`
// swap (step 5): another of MakeHuman's pieces in place of one of the head's ({ hair: "short01", brows: "eyebrow003" };
// person-piece-<name>.mjs, its texture person/<kind>-<name>.png)
export async function loadPerson({ body = false, base = "", query = "", shape = "builtChest50", skin = "skin", relief = false, moves = false, swap = null } = {}) {
  const key = [body, shape, skin, relief, moves, JSON.stringify(swap)].join("|");
  return once("person|" + key, async () => {
    const t0 = performance.now();
    const headFile = HEADS[shape] || "./person-head.mjs";
    const head = await once("head|" + headFile, async () => {
      const { PERSON_HEAD } = await import(headFile);
      if (PERSON_HEAD.influences.join() !== BODY_MESH.influences.join()) throw new Error(headFile + ": its influences are not body.mjs's");
      return Object.fromEntries(Object.entries(PERSON_HEAD.pieces).map(([n, D]) => [n, unpackMesh(D)]));
    });
    let whole = null;
    if (body) whole = await once("body|" + shape, async () => {
      const { PERSON_BODY, PERSON_BODY_NORMALS } = await import(BODIES[shape]);
      if (PERSON_BODY.influences.join() !== BODY_MESH.influences.join()) throw new Error(BODIES[shape] + ": its influences are not body.mjs's");
      if (PERSON_BODY.shape !== shape) throw new Error(BODIES[shape] + " is " + PERSON_BODY.shape + ", not " + shape);
      return { ...unpackMesh(PERSON_BODY.body), shape, normals: PERSON_BODY_NORMALS || null };
    });
    let pieces = head;
    if (swap) for (const [slot, name] of Object.entries(swap)) {
      const M = await once("piece|" + name, async () => {
        const { PERSON_PIECE } = await import(`./person-piece-${name}.mjs`);
        if (PERSON_PIECE.influences.join() !== BODY_MESH.influences.join()) throw new Error(`person-piece-${name}.mjs: its influences are not body.mjs's`);
        return unpackMesh(PERSON_PIECE.piece);
      });
      pieces = { ...pieces, [slot]: M };
    }
    const names = [...new Set(Object.values(pieces).map((M) => M.texture))].concat(body ? [skin] : []);
    const images = Object.fromEntries(await Promise.all(names.map(async (n) => [n, await once("im|" + n, () => image(base + (TEXTURES[n] || `person/${n}.png`) + query))])));
    if (body) images.skin = images[skin];
    // route B, stage 1b: a whole mesh may name its own normal map (tools/bake-normals.py), drawn over its skin by gl.mjs
    if (whole && whole.normals) images.bodyNormals = await once("im|" + whole.normals, () => image(base + whole.normals + query));
    const skinMean = body ? await once("mean|" + skin, async () => meanColour(images.skin)) : null;
    const rel = relief && body ? await once("relief|" + shape, async () => (await import(`./relief-${shape}.mjs`)).RELIEF) : null;
    const mv = moves && body ? await once("moves|" + shape, async () => unpackMoves((await import(`./moves-${shape}.mjs`)).MOVES_DATA)) : null;
    // a swapped hair in the head's own hair colour (its texture's mean colour over its own), so only the style differs
    const tints = {};
    if (swap && swap.hair) {
      const own = await once("im|hair", () => image(base + TEXTURES.hair + query)), a = await once("mean|hair", async () => meanColour(own));
      const b = await once("mean|" + pieces.hair.texture, async () => meanColour(images[pieces.hair.texture])); tints.hair = a.map((x, i) => x / b[i]);
    }
    return { head: pieces, body: whole, images, skinMean, shape, relief: rel, moves: mv, tints, ms: performance.now() - t0 };
  });
}

// ---------------------------------------------------------------- the reduced mesh's fields on the whole mesh
// Each whole-mesh vertex: the reduced triangle nearest it in the rest pose (searched among the triangles round its
// nearest reduced vertices) and its barycentric weights there. The reduction kept a subset of MakeHuman's own vertices
// where they were, so most of the whole mesh lies on or within a few mm of the reduced surface.
const carried = new Map();
function carry(M, shape) { const steps = carrySteps(M, shape); for (;;) { const r = steps.next(); if (r.done) return r.value; } }
// carry in steps of 1500 vertices, for a caller that lets a frame through between them (sheet.mjs prepareTeachPersonSteps)
export function* carrySteps(M, shape) {
  let c = carried.get(shape); if (c) return c;
  const R = shapeRest(shape), n = BODY_SIZE.vertices, I = BODY_INDEX, cell = 3, grid = new Map(), key = (x, y, z) => x + "," + y + "," + z;
  for (let v = 0; v < n; v++) { const k = key(Math.floor(R[3 * v] / cell), Math.floor(R[3 * v + 1] / cell), Math.floor(R[3 * v + 2] / cell)); (grid.get(k) || grid.set(k, []).get(k)).push(v); }
  const tris = Array.from({ length: n }, () => []); for (let t = 0; t < I.length; t += 3) for (let k = 0; k < 3; k++) tris[I[t + k]].push(t);
  const idx = new Uint32Array(M.N * 3), w = new Float32Array(M.N * 3);
  const P = (v) => [R[3 * v], R[3 * v + 1], R[3 * v + 2]];
  for (let v = 0; v < M.N; v++) {
    const p = [M.REST[3 * v], M.REST[3 * v + 1], M.REST[3 * v + 2]], g = p.map((x) => Math.floor(x / cell)), near = [];
    for (let r = 1; near.length < 4 && r < 6; r++) {
      near.length = 0;
      for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) for (let d = -r; d <= r; d++) for (const u of grid.get(key(g[0] + a, g[1] + b, g[2] + d)) || []) near.push(u);
    }
    near.sort((a, b) => dist2(P(a), p) - dist2(P(b), p));
    let best = Infinity;
    for (const u of near.slice(0, 4)) for (const t of tris[u]) {
      const q = closest(p, P(I[t]), P(I[t + 1]), P(I[t + 2]));
      if (q.d < best) { best = q.d; idx.set([I[t], I[t + 1], I[t + 2]], 3 * v); w.set(q.w, 3 * v); }
    }
    if (v % 1500 === 1499) yield;
  }
  carried.set(shape, c = { idx, w }); return c;
}
const dist2 = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2;
// the point of triangle abc nearest p: its squared distance and barycentric weights (Ericson, Real-Time Collision Detection, 5.1.5)
function closest(p, a, b, c) {
  const s = (x, y) => [x[0] - y[0], x[1] - y[1], x[2] - y[2]], d = (x, y) => x[0] * y[0] + x[1] * y[1] + x[2] * y[2];
  const ab = s(b, a), ac = s(c, a), ap = s(p, a), d1 = d(ab, ap), d2 = d(ac, ap);
  let w;
  if (d1 <= 0 && d2 <= 0) w = [1, 0, 0];
  else {
    const bp = s(p, b), d3 = d(ab, bp), d4 = d(ac, bp), cp = s(p, c), d5 = d(ab, cp), d6 = d(ac, cp);
    const vc = d1 * d4 - d3 * d2, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4;
    if (d3 >= 0 && d4 <= d3) w = [0, 1, 0];
    else if (d6 >= 0 && d5 <= d6) w = [0, 0, 1];
    else if (vc <= 0 && d1 >= 0 && d3 <= 0) { const t = d1 / (d1 - d3); w = [1 - t, t, 0]; }
    else if (vb <= 0 && d2 >= 0 && d6 <= 0) { const t = d2 / (d2 - d6); w = [1 - t, 0, t]; }
    else if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { const t = (d4 - d3) / ((d4 - d3) + (d5 - d6)); w = [0, 1 - t, t]; }
    else { const den = 1 / (va + vb + vc); w = [1 - (vb + vc) * den, vb * den, vc * den]; }
  }
  const q = [0, 1, 2].map((k) => w[0] * a[k] + w[1] * b[k] + w[2] * c[k]);
  return { d: dist2(p, q), w };
}
const pick = (C, field, stride, v, k) => C.w[3 * v] * field[stride * C.idx[3 * v] + k] + C.w[3 * v + 1] * field[stride * C.idx[3 * v + 1] + k] + C.w[3 * v + 2] * field[stride * C.idx[3 * v + 2] + k];
// how much of each vertex of the whole mesh M the shorts cover (0 to 1): stage 10 leaves the cloth to the bones
export function shortsOf(M, shape) { const C = carry(M, shape), sh = shortsField(shape), out = new Float32Array(M.N); for (let v = 0; v < M.N; v++) out[v] = pick(C, sh, 1, v, 0); return out; }

// ---------------------------------------------------------------- the woman's top (2026-12-02, a first look)
// As the shorts (step 7, option 3): a region of the skin itself, painted in their navy, no cloth, so the cutaway's window
// cuts skin and top alike along its one raised edge. Each vertex of the trunk and upper arms (its strongest influence the
// thorax, the lumbar spine, a collarbone, a shoulder blade or a humerus; the neck and head never) gets how far, in cm, it lies inside the
// top's edges in the rest pose; the shader paints where that is above 0, so every edge is a contour through the triangles
// (the upper arm's own vertices are reckoned too, so the edge by the armpit is cut by position, TOP.arm cm inside the
// shoulder joint's centre, not along the jagged line where the arm's weights take over).
// The edges come from her own landmarks (MakeHuman's bones and her mesh), none drawn:
//   the band's lower edge  TOP.under cm below the bust's point (the forward-most point of the chest, either side)
//   the front's neckline   a scoop TOP.scoop cm above the bust's point at the middle, rising TOP.join cm to the straps,
//                          and outside them dropping within 3 cm to the sides' level
//   the sides              level TOP.armpit cm below the shoulder joint's centre (MakeHuman's upperarm01), under the arm
//   the straps             TOP.strap cm wide, centred over MakeHuman's shoulder01 joint (half way out the collarbone),
//                          over the shoulder and down the back
// and the back as the cut says:
//   full   TOP.back cm higher than the sides, over the lower shoulder blades: a crop top's back, the straps above it
//   racer  the band TOP.band cm deep, and one strip TOP.spine cm wide up the spine from it that splits, level with the
//          sides, into the two straps, which reach their own line at the top of the shoulder blades
//   low    the band, and the straps straight down to it: the upper back bare
export const TOP = { under: 9, scoop: 5, join: 6, armpit: 9, arm: 2, back: 6, strap: 3.5, band: 5, spine: 6 };
export const TOP_CUTS = { full: "Full back", racer: "Racer back", low: "Low back" };
const TRUNK = /^(thorax|lumbar|clavicle[LR]|scapula[LR]|humerus[LR])$/;
const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export function topField(M, shape, cut) {
  const memo = (M.tops ||= {}), key = shape + "|" + cut; if (memo[key]) return memo[key];
  const Bn = shapeBones(shape), R = M.REST, I = BODY_MESH.influences, out = new Float32Array(M.N).fill(-5);
  let bust = null, back = Infinity;
  for (let v = 0; v < M.N; v++) if (I[M.INF[4 * v]] === "thorax") {
    const x = R[3 * v], z = Math.abs(R[3 * v + 2]);
    if (z > 4 && z < 16 && (!bust || x > bust[0])) bust = [x, R[3 * v + 1]];
    if (z < 3) back = Math.min(back, x);
  }
  const yB = bust[1] - TOP.under, yS = bust[1] + TOP.scoop, yA = Bn["upperarm01.R"][0][1] - TOP.armpit, zs = Bn["shoulder01.R"][0][2], w = TOP.strap / 2;
  const xc = (bust[0] + back) / 2, yT = Bn["clavicle.R"][0][1], band = yB + TOP.band, yJ = yS + TOP.join, zArm = Bn["upperarm01.R"][0][2] - TOP.arm;
  for (let v = 0; v < M.N; v++) {
    if (!TRUNK.test(I[M.INF[4 * v]])) continue;
    const x = R[3 * v], y = R[3 * v + 1], a = Math.abs(R[3 * v + 2]), th = Math.atan2(a, x - xc);      // 0 in front, pi behind
    // the front: under the scoop between the straps, level with the sides outside them
    const front = a < zs ? yS + (yJ - yS) * (a / zs) ** 2 : yJ - (yJ - yA) * smooth(zs + w, zs + w + 3, a);
    // the back's own top edge, and the sides between the two (the front's edge turning into the back's over the side)
    const backTop = cut === "full" ? yA + TOP.back : band, edge = front + (backTop - front) * smooth(Math.PI * 0.5, Math.PI * 0.68, th);
    const racerBack = cut === "racer" && th > Math.PI * 0.6;
    let f = Math.min(y - yB, edge - y);
    if (!racerBack) f = Math.max(f, Math.min(w - Math.abs(a - zs), y - yB));                    // the straps, down to the band
    else {                                                                                     // the strip, splitting into the straps
      const k = smooth(yA - 2, yT, y), c = zs * k, half = TOP.spine / 2 + (w - TOP.spine / 2) * k;
      f = Math.max(f, Math.min(half - Math.abs(a - c), y - yB));
    }
    out[v] = Math.min(f, zArm - a);                                                           // never onto the arm
  }
  return (memo[key] = out);
}

// ---------------------------------------------------------------- one frame's buffers
// A mesh posed: { vb (per corner, gl.mjs's body layout: position, normal, paint 2, shorts, crease), tex (per corner), ib }
function buffers(M, P, field) {
  const Nn = bodyNormals(P, new Float32Array(P.length), M.iv), nc = M.corner.length, vb = new Float32Array(nc * 10), cav = field ? crease(M, P, Nn) : null;
  for (let c = 0; c < nc; c++) {
    const v = M.corner[c], o = c * 10;
    vb[o] = P[3 * v]; vb[o + 1] = P[3 * v + 1]; vb[o + 2] = P[3 * v + 2]; vb[o + 3] = Nn[3 * v]; vb[o + 4] = Nn[3 * v + 1]; vb[o + 5] = Nn[3 * v + 2];
    if (field) { vb[o + 6] = field.paint ? field.paint[2 * v] : 0; vb[o + 7] = field.paint ? field.paint[2 * v + 1] : 0; vb[o + 8] = field.shorts[v]; vb[o + 9] = cav[v]; } else vb[o + 8] = -5;
  }
  return { vb, tex: M.uv, ib: M.ib };
}
// Stage 8: how deep in a crease each vertex of the posed mesh lies, 0 to 1 (gl.mjs darkens the light that reaches it):
// how far its neighbours' mean stands out along its normal, over their mean distance (a sphere of radius R gives
// -e / 2R, a fold of radius r about e / 2r), then smoothed once over the neighbours so a crease reads as a band
export function ringOf(M) {
  if (M.ring) return M.ring;
  const sets = Array.from({ length: M.N }, () => new Set());
  for (let t = 0; t < M.iv.length; t += 3) for (let k = 0; k < 3; k++) { const a = M.iv[t + k], b = M.iv[t + (k + 1) % 3]; sets[a].add(b); sets[b].add(a); }
  const start = new Uint32Array(M.N + 1); for (let v = 0; v < M.N; v++) start[v + 1] = start[v] + sets[v].size;
  const list = new Uint32Array(start[M.N]); for (let v = 0; v < M.N; v++) list.set([...sets[v]], start[v]);
  return (M.ring = { start, list });
}
export const CREASE = { from: 0.04, to: 0.5 };
function crease(M, P, Nn) {
  const { start, list } = ringOf(M), raw = new Float32Array(M.N), out = new Float32Array(M.N);
  for (let v = 0; v < M.N; v++) {
    let mx = 0, my = 0, mz = 0, e = 0; const n = start[v + 1] - start[v]; if (!n) continue;
    for (let i = start[v]; i < start[v + 1]; i++) { const u = list[i], dx = P[3 * u] - P[3 * v], dy = P[3 * u + 1] - P[3 * v + 1], dz = P[3 * u + 2] - P[3 * v + 2]; mx += dx; my += dy; mz += dz; e += Math.hypot(dx, dy, dz); }
    const c = (mx * Nn[3 * v] + my * Nn[3 * v + 1] + mz * Nn[3 * v + 2]) / (e || 1);
    raw[v] = Math.max(0, Math.min(1, (c - CREASE.from) / (CREASE.to - CREASE.from)));
  }
  for (let v = 0; v < M.N; v++) { let s = raw[v], n = 1; for (let i = start[v]; i < start[v + 1]; i++) { s += raw[list[i]]; n++; } out[v] = s / n; }
  return out;
}
// Stage 8: the whole mesh with its skin moved out along its rest normal by `share` of the relief (tools/relief.mjs: the
// muscles' shape under it), before it is posed, so the shape rides with the skin. One per share
function reliefMesh(M, R, share) {
  const memo = (M.reliefs ||= new Map()); let out = memo.get(share); if (out) return out;
  const d = new Int8Array(bytes(R.data).buffer), Nn = bodyNormals(M.REST, new Float32Array(M.REST.length), M.iv), REST = M.REST.slice();
  for (let v = 0; v < M.N; v++) {
    const l = Math.hypot(Nn[3 * v], Nn[3 * v + 1], Nn[3 * v + 2]) || 1, m = d[v] * R.step * share / l;
    REST[3 * v] += Nn[3 * v] * m; REST[3 * v + 1] += Nn[3 * v + 1] * m; REST[3 * v + 2] += Nn[3 * v + 2] * m;
  }
  out = { ...M, REST, ring: undefined, reliefs: undefined };
  if (M.ALT) {                                         // the second weighting's vertices moved as the first's (skin.mjs unpackAlt)
    const A = M.ALT, R2 = A.REST.slice();
    for (let i = 0; i < A.N; i++) for (let k = 0; k < 3; k++) R2[3 * i + k] += REST[3 * A.idx[i] + k] - M.REST[3 * A.idx[i] + k];
    out.ALT = { ...A, REST: R2 };
  }
  memo.set(share, out); return out;
}
// The person in frame F: `head` pieces always; `whole` the whole mesh instead of the reduced one, with the reduced
// mesh's paint (2 per reduced vertex: the cutaway's window, or null) carried over. opts: { blend, whole, paint, shape,
// relief (stage 8: the share of the muscles' relief the skin takes, 0 for none), moves (stage 10: the share of the skin's
// following the muscles under it as he moves, moves.mjs; 0 for the bones alone) }
// finish (step 5): what he wears, finish.mjs's pieces ({ shorts, shoes, socks }), posed with the skin and carried by its moves
// top (the woman): one of TOP_CUTS, painted with the shorts
export function personFrame(L, F, pose, influences, { blend, whole = false, paint = null, shape, relief = 0, moves = 0, finish = null, top = null } = {}) {
  const out = { pieces: [] };
  for (const [name, M] of Object.entries(L.head)) {
    const P = poseBody(F, pose, undefined, influences, { mesh: M, blend });
    out.pieces.push({ name, ...buffers(M, P, null), image: L.images[M.texture], alpha: name !== "eyes", tint: (L.tints && L.tints[name]) || null });
  }
  if (whole && L.body) {
    const M = L.body, C = carry(M, shape), MR = relief && L.relief ? reliefMesh(M, L.relief, relief) : M, mv = moves && L.moves;
    // stage 10: the knee and elbow blended as dual quaternions, the skin following its muscles, the hinges keeping their volume
    const dq = mv ? JOINT_DQ : null, P = poseBody(F, pose, undefined, influences, { mesh: MR, blend, dq }), bones = finish && mv ? P.slice() : null;
    if (mv) { applyMoves(L.moves, F, P, MR, moves, ringOf(MR), restPosed(MR, shape)); keepJoints(L.moves, F, P, MR, moves); if (pose.rest) restOn(P, pose.rest, (v) => influences[MR.INF[4 * v]].seg); }   // the skin moved by its muscles, still on the surface it lies on
    const sh = shortsField(shape), shorts = new Float32Array(M.N), pp = paint ? new Float32Array(M.N * 2) : null;
    for (let v = 0; v < M.N; v++) { shorts[v] = pick(C, sh, 1, v, 0); if (pp) { pp[2 * v] = pick(C, paint, 2, v, 0); pp[2 * v + 1] = pick(C, paint, 2, v, 1); } }
    if (top) { const tf = topField(M, shape, top); for (let v = 0; v < M.N; v++) shorts[v] = Math.max(shorts[v], tf[v]); }
    out.body = { ...buffers(MR, P, { paint: pp, shorts }), image: L.images.skin, tint: L.skinMean, normals: L.images.bodyNormals || null, P };
    if (finish) {                                        // posed with the skin's influences, then moved as the skin under it was
      const moved = bones ? Float32Array.from(P, (x, i) => x - bones[i]) : null;
      for (const g of finishPieces(MR, ((M.shortsOf ||= {})[shape] ||= shortsOf(M, shape)), finish)) {
        const G = g.mesh, Pg = poseBody(F, pose, undefined, influences, { mesh: G, blend, dq });
        if (moved) { const d = onGarment(G, moved, 3); for (let i = 0; i < Pg.length; i++) Pg[i] += d[i]; }
        out.pieces.push({ name: g.name, ...buffers(G, Pg, { paint: pp ? onGarment(G, pp, 2) : null, shorts: G.field }), image: null, alpha: false, cloth: { colour: g.colour, second: g.second || null }, P: Pg });
      }
    }
  }
  return out;
}

// ---------------------------------------------------------------- the contact shadow
// Where the body is on a surface: the posed vertices within REACH cm above it (the floor, y = 0, or a prop's top face
// given as { y, x: [lo, hi], z: [lo, hi] }), each a soft disc that grows and fades with its height (so the shadow is
// darkest right under the contact and the arch of the foot shades less than its heel). Returned as points for the
// floor (drawn on the 2D canvas under the picture, contactShadow) and for a prop's top (the GL shader darkens the prop
// round them, gl.mjs uShade).
export const SHADOW = { reach: 6, alpha: 0.42 };
export function contactPoints(P, surfaces = [{ y: 0 }]) {
  const out = surfaces.map(() => []), cell = 1.5, seen = surfaces.map(() => new Set());
  for (let v = 0; v < P.length; v += 3) {
    const x = P[v], y = P[v + 1], z = P[v + 2];
    surfaces.forEach((s, i) => {
      const h = y - s.y; if (h < -1 || h > SHADOW.reach) return;
      if (s.x && (x < s.x[0] || x > s.x[1] || z < s.z[0] || z > s.z[1])) return;
      const k = Math.round(x / cell) + "," + Math.round(z / cell) + "," + Math.round(h);
      if (seen[i].has(k)) return; seen[i].add(k); out[i].push([x, s.y, z, Math.max(h, 0)]);
    });
  }
  return out;
}
// The floor's shadow on the 2D canvas (panel coordinates, before the picture goes over it): drawn at a quarter size in
// black, then scaled up, which softens it, and laid on at SHADOW.alpha
export function contactShadow(ctx, sc, pts) {
  if (!pts.length) return;
  const W = Math.ceil(sc.W / 4), H = Math.ceil(sc.H / 4), c = sc.shadowCanvas || (sc.shadowCanvas = document.createElement("canvas"));
  if (c.width !== W || c.height !== H) { c.width = W; c.height = H; }
  const x = c.getContext("2d"); x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, W, H);
  // the floor plane's axes on screen (the camera is orthographic: a disc on the floor is an ellipse, the same everywhere)
  const o = sc.C.to([0, 0, 0]), ex = sc.C.to([1, 0, 0]), ez = sc.C.to([0, 0, 1]);
  x.fillStyle = "#000";
  for (const [px, , pz, h] of pts) {
    const r = 2.2 + h * 0.9, a = (1 - h / SHADOW.reach) ** 2 * 0.22, p = sc.C.to([px, 0, pz]);
    x.setTransform((ex[0] - o[0]) * r / 4, (ex[1] - o[1]) * r / 4, (ez[0] - o[0]) * r / 4, (ez[1] - o[1]) * r / 4, p[0] / 4, p[1] / 4);
    x.globalAlpha = a; x.beginPath(); x.arc(0, 0, 1, 0, 2 * Math.PI); x.fill();
  }
  ctx.save(); ctx.globalAlpha = SHADOW.alpha; ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = "high";
  ctx.drawImage(c, 0, 0, W, H, 0, 0, W * 4, H * 4); ctx.restore();
}

// ---------------------------------------------------------------- the cast shadow on the floor (the light round, 2026-12-01)
// A large light overhead, as in a studio: what is above a patch of floor shades it, softer the higher it is. The body's
// lowest point over each 3 cm cell of floor (its posed vertices), and the bench's pad as a slab, each a disc on the floor
// that grows and fades with its height; drawn at an eighth of the panel's size and scaled up, which softens it.
// occluders: [{ y, x: [lo, hi], z: [lo, hi] }] (a prop's underside)
export function castPoints(P, occluders = []) {
  const cell = 3, low = new Map();
  for (let v = 0; v < P.length; v += 3) {
    const y = P[v + 1]; if (y < 2) continue;                     // at the floor: the contact shadow's
    const k = Math.round(P[v] / cell) * 4096 + Math.round(P[v + 2] / cell), c = low.get(k);
    if (c === undefined || y < c[3]) low.set(k, [P[v], 0, P[v + 2], y]);
  }
  const out = [...low.values()];
  for (const o of occluders) for (let x = o.x[0] + 2; x <= o.x[1] - 2; x += 4) for (let z = o.z[0] + 2; z <= o.z[1] - 2; z += 4) out.push([x, 0, z, o.y]);
  return out;
}
export function castShadow(ctx, sc, pts, alpha) {
  if (!pts || !pts.length) return;
  const W = Math.ceil(sc.W / 8), H = Math.ceil(sc.H / 8), c = sc.castCanvas || (sc.castCanvas = document.createElement("canvas"));
  if (c.width !== W || c.height !== H) { c.width = W; c.height = H; }
  const x = c.getContext("2d"); x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, W, H);
  const o = sc.C.to([0, 0, 0]), ex = sc.C.to([1, 0, 0]), ez = sc.C.to([0, 0, 1]);
  // a camera rolled (the floor press's option D, head at the top): straight down would fall up the picture, so the
  // light is slanted to cast the shadow down the picture by as much as straight down falls in the unrolled view: a floor
  // step [sx, sz] per cm of height that moves the shadow by twice the picture offset of a point 1 cm lower, the other way
  let sx = 0, sz = 0;
  if (sc.C.roll) { const dn = sc.C.to([0, -1, 0]), t = [-2 * (dn[0] - o[0]), -2 * (dn[1] - o[1])], a11 = ex[0] - o[0], a12 = ez[0] - o[0], a21 = ex[1] - o[1], a22 = ez[1] - o[1], det = a11 * a22 - a12 * a21;
    if (Math.abs(det) > 1e-9) { sx = (t[0] * a22 - a12 * t[1]) / det; sz = (a11 * t[1] - a21 * t[0]) / det; } }
  x.fillStyle = "#000";
  for (const [px0, , pz0, h] of pts) {
    const px = px0 + sx * h, pz = pz0 + sz * h, r = 2 + h * 0.12, a = 0.07 / (1 + h / 25), p = sc.C.to([px, 0, pz]);
    x.setTransform((ex[0] - o[0]) * r / 8, (ex[1] - o[1]) * r / 8, (ez[0] - o[0]) * r / 8, (ez[1] - o[1]) * r / 8, p[0] / 8, p[1] / 8);
    x.globalAlpha = a; x.beginPath(); x.arc(0, 0, 1, 0, 2 * Math.PI); x.fill();
  }
  ctx.save(); ctx.globalAlpha = alpha; ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = "high";
  ctx.drawImage(c, 0, 0, W, H, 0, 0, W * 8, H * 8); ctx.restore();
}

// ---------------------------------------------------------------- relaxed fingers, and a hand round what it holds
// The hand at rest: each finger (index to little; the thumb stays) bent a little at each joint, more toward the little
// finger (the hand's resting "cascade"). The angles are [m], a choice, not a measurement. Turned about each joint, across
// the hand, toward the palm.
//   RELAX (round one): knuckle 15 + 4 per finger, middle joint 25 + 5 per finger, end joint 10 degrees; the fingers as
//     MakeHuman spreads them
//   HAND (round two): a softer cascade, and the fingers drawn together first: each turned in the palm's plane toward the
//     middle finger by `close` of the angle between them [m]. MakeHuman's rest hand spreads them, which read as a claw.
//     The thumb is drawn in toward the index finger by `thumb` degrees [m], in the palm's plane, at its base
// A wrap (`wrap[side]`: the distance from a point to what the hand holds, in that hand's coordinates): the finger closes
// joint by joint, from the knuckle out, about the hand's own flexion axis; each joint turns until the finger beyond it
// would come within a finger's half-thickness (`thick`, [m]) of the surface, so the finger lies along what it holds
// (closeOn, below)
export const RELAX = { mcp: [15, 4], pip: [25, 5], dip: [10, 0], close: 0 };
// &hands=closed (staging option, 3c; options/scan-arms.html): a hand laid flat (the row's supporting hand, the couch
// stretch's hands) draws its fingers together as a hanging or holding hand does (the angles' own `close`); none: they keep
// the mesh's own spread when laid flat, as before. Node reads process.env.HANDS
export const LAY_CLOSE = (() => { try { const q = globalThis.location && new URLSearchParams(globalThis.location.search).get("hands"); return (q || (globalThis.process && globalThis.process.env && globalThis.process.env.HANDS)) === "closed"; } catch { return false; } })();
// lay: a hand laid flat bends each finger joint this much past level (knuckle, middle, end), since the mesh's finger
// thins toward the tip and its underside would otherwise rise off the surface (measured: 1 to 2 cm at the tips)
export const HAND = { mcp: [14, 4], pip: [22, 5], dip: [10, 2], close: 0.75, thumb: 15, thick: 0.9, most: 110, lay: [10, 4, 0] };
// lay: a hand that bears weight on a surface (the row's supporting hand on the bench), given as a signed distance above
// that surface in the hand's coordinates (heldPlane): the fingers are not curled but laid level with it, bone by bone
// (by direction, not by joint height: MakeHuman's finger bones run well above the finger's underside), then bent
// angles.lay past level; the thumb turns about the hand's length until its tip is level with its base
// HANG (stage 10): the free hand by measurement, not choice. Neff and Seidel 2006 ("Modeling relaxed hand shape for
// character animation", AMDO, Table 2): a relaxed hand's joint angles held with the plane of finger flexion level (no
// pull of gravity on it: `rest`), and how far gravity opens each joint with the hand hanging straight down (`dev`), for the
// index, middle, ring and little fingers; the fingers' spread there is 1, 0, -1.5 and -6 degrees, near parallel (close 1).
// Each joint is set to rest + dev x g, g the share of gravity along the hand toward the fingertips (1 hanging, 0 level,
// -1 pointing up): a straight line through their two measured orientations, a first-order reading of their spring model
export const HANG = {
  rest: { mcp: [40, 42, 42, 29], pip: [50, 50, 50, 42], dip: [35, 38, 38, 40] },
  dev: { mcp: [-21, -21, -21, -14], pip: [-30, -25, -25, -24], dip: [-34, -35, -35, -28] },
  close: 1, thumb: 15, thick: 0.9, most: 110, lay: [10, 4, 0],
};
// step 5, the raised free hand: g below 0 (the hand pointing up) lies outside the two orientations measured, and the
// straight line closes the hand past its resting curl into a loose fist. `up`: "level" holds g to the measured range (a
// hand pointing up takes the level hand's angles), "hanging" gives every free hand the hanging hand's (the most open)
const hangAngles = (g, H = HANG) => {
  g = H.up === "level" ? Math.max(0, g) : H.up === "hanging" ? 1 : g;
  const at = (k, i) => Math.max(0, Math.min(95, H.rest[k][i] + H.dev[k][i] * g)); return { ...H, mcp: null, pip: null, dip: null, per: [0, 1, 2, 3].map((i) => [at("mcp", i), at("pip", i), at("dip", i)]) };
};
export function relaxedInfluences(influences, sides = ["R", "L"], { angles = RELAX, wrap = {}, lay = {}, along = {} } = {}) {
  const out = influences.slice(); out.shape = influences.shape;
  const S = influences.shape, ap = (A, p) => [0, 1, 2].map((r) => A.L[3 * r] * p[0] + A.L[3 * r + 1] * p[1] + A.L[3 * r + 2] * p[2] + A.t[r]);
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], unit = (a) => { const l = Math.hypot(...a); return a.map((x) => x / l); };
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const turn = (pivot, axis, deg) => {
    const [x, y, z] = unit(axis), a = deg * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), C = 1 - c;
    const L = [c + x * x * C, x * y * C - z * s, x * z * C + y * s, y * x * C + z * s, c + y * y * C, y * z * C - x * s, z * x * C - y * s, z * y * C + x * s, c + z * z * C];
    return { L, t: sub(pivot, [0, 1, 2].map((r) => L[3 * r] * pivot[0] + L[3 * r + 1] * pivot[1] + L[3 * r + 2] * pivot[2])) };
  };
  const compose = (A, B) => ({ L: [0, 1, 2].flatMap((r) => [0, 1, 2].map((c) => A.L[3 * r] * B.L[c] + A.L[3 * r + 1] * B.L[3 + c] + A.L[3 * r + 2] * B.L[6 + c])), t: ap(A, B.t) });
  const all = [...new Set([...sides, ...Object.keys(wrap), ...Object.keys(lay)])];
  for (const side of all) {
    const ang = angles.rest ? hangAngles(along[side] ?? 1, angles) : angles;
    const hand = influences.find((i) => i.name === "hand" + side).A, bone = (n, e = 0) => ap(hand, S.bones[n][e]), dist = wrap[side], flat = lay[side];
    // the palm's side: the hand's surface normal, from the index and little knuckles and the wrist (toward the palm is
    // where the fingertip's flexion goes: checked below by the tip moving that way)
    const ix = bone(`finger2-1.${side}`), lt = bone(`finger5-1.${side}`), across = unit(sub(ix, lt));
    const middle = unit(sub(bone("finger3-2." + side), bone("finger3-1." + side)));
    if (ang.thumb && !flat) {                         // the thumb toward the index: the way that brings its tip nearer
      const pts = [1, 2, 3].map((k) => bone(`finger1-${k}.${side}`)).concat([bone(`finger1-3.${side}`, 1)]), normal = cross(across, middle);
      const near = (g) => Math.hypot(...sub(ap(turn(pts[0], normal, g), pts[3]), ix)), R = turn(pts[0], normal, near(5) < near(-5) ? ang.thumb : -ang.thumb);
      for (let k = 1; k <= 3; k++) { const n = out.findIndex((i) => i.name === `f1${k}${side}`); out[n] = { ...out[n], A: compose(R, hand) }; }
    } else if (flat) {                                   // laid flat: the thumb turns about the hand's length, the least
      // either way, until its tip is level with its base (MakeHuman's rests below the palm, which would sink it)
      const base = bone(`finger1-1.${side}`), tip = bone(`finger1-3.${side}`, 1), h = (g) => Math.abs(flat(ap(turn(base, middle, g), tip)) - flat(base));
      let best = 0; for (let g = 1; g <= 60; g++) for (const t of [g, -g]) if (h(t) < h(best) - 0.05) best = t;
      const R = turn(base, middle, best);
      for (let k = 1; k <= 3; k++) { const n = out.findIndex((i) => i.name === `f1${k}${side}`); out[n] = { ...out[n], A: compose(R, hand) }; }
    }
    // the wrap: the finger closes joint by joint from the knuckle out, as a grip does: each turns a degree at a time until
    // the finger beyond it would come nearer the surface than `thick` (a point already nearer stays put), so the finger lies
    // on what it holds and no part of it goes in. The least turn that brought the next joint to the surface, joint by
    // joint, let the rest of the finger (still straight) through the weight's head
    const closeOn = (pts, axis, sign) => {
      const a = [0, 0, 0], at = (g) => {
        let P = pts; for (let k = 0; k < 3; k++) { const R = turn(P[k], axis, sign * g[k]); P = P.map((p, i) => (i > k ? ap(R, p) : p)); }
        return P;
      };
      const T = [0.25, 0.5, 0.75, 1], on = (P, k, t) => dist(P[k].map((x, i) => x + (P[k + 1][i] - x) * t));
      const lim = [0, 1, 2].map((k) => T.map((t) => Math.min(ang.thick, on(pts, k, t) - 0.1)));
      const clear = (P, from) => { for (let k = from; k < 3; k++) for (let j = 0; j < T.length; j++) if (on(P, k, T[j]) < lim[k][j]) return false; return true; };
      for (let j = 0; j < 3; j++) while (a[j] < ang.most) { const g = a.slice(); g[j]++; if (!clear(at(g), j)) break; a[j] = g[j]; }
      return a;
    };
    for (let f = 2; f <= 5; f++) {
      const name = (k) => `finger${f}-${k}.${side}`, deg = ang.per ? ang.per[f - 2] : [ang.mcp[0] + ang.mcp[1] * (f - 2), ang.pip[0] + ang.pip[1] * (f - 2), ang.dip[0] + ang.dip[1] * (f - 2)];
      let pts = [1, 2, 3].map((k) => bone(name(k))).concat([bone(name(3), 1)]);
      let T = { L: [1, 0, 0, 0, 1, 0, 0, 0, 1], t: [0, 0, 0] };
      if (ang.close && f !== 3 && (!flat || LAY_CLOSE)) {      // drawn toward the middle finger, about the knuckle
        const d = unit(sub(pts[1], pts[0])), ax = cross(d, middle), a = Math.asin(Math.min(1, Math.hypot(...ax))) / Math.PI * 180;
        if (a > 0.5) { const R = turn(pts[0], ax, ang.close * a); T = R; pts = pts.map((p) => ap(R, p)); }
      }
      // which way round `across` is flexion: the way that moves the fingertip toward the palm (our hand frames face the
      // palm forward, +x, in the anatomical position, for both sides' own coordinates)
      const test = ap(turn(pts[0], across, 10), pts[3]), sign = test[0] > pts[3][0] ? 1 : -1;
      const closed = dist && !flat ? closeOn(pts, across, sign) : null;
      for (let k = 0; k < 3; k++) {
        let a = deg[k];
        if (flat) {                                      // laid flat: the turn, either way, that sets the bone level with the surface
          let best = 0, bestE = Infinity;
          for (let g = -45; g <= 75; g++) { const e = Math.abs(flat(ap(turn(pts[k], across, sign * g), pts[k + 1])) - flat(pts[k])); if (e < bestE) { bestE = e; best = g; } }
          a = best + (ang.lay ? ang.lay[k] : 0);
        } else if (closed) a = closed[k];
        const R = turn(pts[k], across, sign * a); T = compose(R, T); pts = pts.map((p, i) => (i > k ? ap(R, p) : p));
        const n = out.findIndex((i) => i.name === `f${f}${k + 1}${side}`);
        out[n] = { ...out[n], A: compose(T, hand), ...(dist ? { grip: a } : {}) };
      }
    }
  }
  return out;
}
// A surface a hand rests on, as a signed distance above it in that hand's coordinates at pose F: the plane through
// `point` (world) with the upward normal `normal` (world)
export function heldPlane(F, at, side, { point, normal }) {
  const o = at(F, ["hand", 0, 0, 0], side), M = [[1, 0, 0], [0, 1, 0], [0, 0, 1]].map((e) => at(F, ["hand", ...e], side).map((x, i) => x - o[i]));
  const c = M.map((m) => m[0] * (point[0] - o[0]) + m[1] * (point[1] - o[1]) + m[2] * (point[2] - o[2])), n = M.map((m) => m[0] * normal[0] + m[1] * normal[1] + m[2] * normal[2]);
  return (p) => (p[0] - c[0]) * n[0] + (p[1] - c[1]) * n[1] + (p[2] - c[2]) * n[2];
}
// What a hand holds, as a distance in that hand's coordinates: a capped cylinder (a dumbbell's head) given on any
// segment, carried into the hand's frame at pose F. Used where the hand stays put against it (the goblet's cupped hands
// ride on the chest with the weight, so one frame holds for the whole rep)
export function heldCylinder(F, at, side, { seg, base, axis, r, len }) {
  const o = at(F, ["hand", 0, 0, 0], side), M = [[1, 0, 0], [0, 1, 0], [0, 0, 1]].map((e) => at(F, ["hand", ...e], side).map((x, i) => x - o[i]));
  const local = (w) => M.map((m) => m[0] * (w[0] - o[0]) + m[1] * (w[1] - o[1]) + m[2] * (w[2] - o[2]));       // M's rows are its columns: orthonormal
  const b0 = at(F, [seg, ...base]), b1 = at(F, [seg, base[0] + axis[0], base[1] + axis[1], base[2] + axis[2]]);
  const c = local(b0), a = (() => { const d = local(b1).map((x, i) => x - c[i]), l = Math.hypot(...d); return d.map((x) => x / l); })();
  return (p) => {
    const d = [p[0] - c[0], p[1] - c[1], p[2] - c[2]], t = d[0] * a[0] + d[1] * a[1] + d[2] * a[2];
    const rho = Math.hypot(d[0] - a[0] * t, d[1] - a[1] * t, d[2] - a[2] * t), dr = rho - r, dt = Math.max(-t, t - len);
    return dr > 0 || dt > 0 ? Math.hypot(Math.max(dr, 0), Math.max(dt, 0)) : Math.max(dr, dt);
  };
}
