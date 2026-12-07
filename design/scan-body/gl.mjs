// The close-up drawn with WebGL 2: the bone meshes, the muscles as spindles and sheets (mesh.mjs), attachment patches
// painted on the bones, two-tone shading and a dark outline. Hand-written, no library: one shared context renders each
// panel offscreen and copies it into that panel's own 2D canvas.
//
// Outlines come from a second pass over the picture: every object writes an id with its colour, and a pixel whose
// neighbour is a different object (or the same one much further back) behind it is drawn in ink.
// The camera is engine.mjs's. The framing is the close-up's own: the working region (some muscles and the bone pieces
// they attach to), over the whole rep, centred in the room the caption leaves, with a camera that never moves.
import { BONES3D, muscleMesh, patchPoints, drawnLength, attachments, nearestBone } from "./mesh.mjs";
import { MUSCLES } from "./muscles.mjs";
import { solve, camera, study, at } from "./engine.mjs";

// ---------------------------------------------------------------- looks
// light: a plate on paper; dark: the app's colours (main muscles green, helping ones striped like the muscle map).
// Patches: origin blue, insertion amber, in both, clear of the muscle map's green.
export const LOOKS = {
  light: { bg: "#f4eee3", ink: "#3b342a", bone: "#fbf7ef", boneShade: "#ddd0b9", relaxed: "#dc9a88", contracted: "#a3301f", passive: "#e2b4a5",
    help: "#ecd2c6", tendon: "#f4ecdc", tendonShade: "#d8cab0", fibre: "#5e180f", origin: "#2f6fd6", insertion: "#d48a00", shade: 0.84 },
  dark: { bg: "#0d1015", ink: "#030405", bone: "#69717e", boneShade: "#4c535f", relaxed: "#1c8a5f", contracted: "#3ddc97", passive: "#27755a",
    help: "stripes", stripeA: "#3ddc97", stripeB: "#4b5260", tendon: "#b7c0cc", tendonShade: "#8b94a1", fibre: "#0a5035", origin: "#6aa8ff", insertion: "#ffb547", shade: 0.74 },
  // stage 4's light ground: the stage 1 plate's paper and bones, the muscle map's colours (main solid, helping striped)
  paper: { bg: "#f4eee3", ink: "#3b342a", bone: "#fbf7ef", boneShade: "#ddd0b9", relaxed: "#3ddc97", contracted: "#3ddc97", passive: "#3ddc97",
    help: "stripes", stripeA: "#3ddc97", stripeB: "#4b5260", tendon: "#f6efe0", tendonShade: "#d9cbb0", fibre: "#0a5035", origin: "#2f6fd6", insertion: "#d48a00", shade: 0.74 },
  // stage 3's whole-body figure: the app's player ground, the muscle map's colours (main solid, helping striped)
  figure: { bg: "#0d1015", ink: "#030405", bone: "#a9b1bc", boneShade: "#7d8693", relaxed: "#3ddc97", contracted: "#3ddc97", passive: "#3ddc97",
    help: "stripes", stripeA: "#3ddc97", stripeB: "#4b5260", tendon: "#b7c0cc", tendonShade: "#8b94a1", fibre: "#0a5035", origin: "#6aa8ff", insertion: "#ffb547", shade: 0.74 },
};
// registers: schematic is flat colour, no fibre lines; plate shades in two tones and draws the fibres
// real (stage 4): smooth shading, for surfaces measured from a body (BodyParts3D), whose form is the point
// anatomy (stage 4, second round): the real surfaces modelled for their form (a soft key light, darker where the
// surface turns away, a small highlight), with fibre lines along their strands and pale tendons
export const REGISTERS = { schematic: { twoTone: 0, fibres: 0 }, plate: { twoTone: 1, fibres: 1 }, real: { twoTone: 0, fibres: 0, smooth: 1 },
  anatomy: { twoTone: 0, fibres: 1, smooth: 2 } };
const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
const mixc = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
// the ragged pale edge's options (options/scan-edge.html; staging only, not picked): &edge=o1 leaves a screen-space
// occlusion sample that lands more than 10 cm nearer out of the share, as the room's are; o2 does that and counts a pixel
// with fewer than 3 samples left as if it had 3, so a thin sliver does not speckle. Neither: as before (counted as open)
const EDGE_AO = (() => { const m = typeof location !== "undefined" && /[?&]edge=(o1|o2)(?:&|$)/.exec(location.search);
  return m ? { far: 1, floor: m[1] === "o2" ? 3 : 1e-3 } : { far: 0, floor: 1 }; })();

// ---------------------------------------------------------------- shaders
const SCENE_VS = `#version 300 es
in vec3 aPos; in vec3 aNrm; in vec4 aUv; in vec2 aTex;
uniform mat4 uModel; uniform mat3 uView; uniform vec4 uFit; uniform vec2 uSize;
uniform float uLead;               // cm the surface is drawn nearer than it is (the cutaway's skin over the muscles)
out vec3 vLocal; out vec3 vN; out vec4 vUv; out vec2 vTex; out vec3 vView;
void main() {
  vec3 w = (uModel * vec4(aPos, 1.0)).xyz, q = uView * w; vView = q;
  vec2 s = vec2(uFit.y + q.x * uFit.x, uFit.z - q.y * uFit.x);
  gl_Position = vec4(s.x / uSize.x * 2.0 - 1.0, 1.0 - s.y / uSize.y * 2.0, -(q.z + uLead) / uFit.w, 1.0);
  vLocal = aPos; vN = uView * (mat3(uModel) * aNrm); vUv = aUv; vTex = aTex;
}`;
const SCENE_FS = `#version 300 es
precision highp float;
in vec3 vLocal; in vec3 vN; in vec4 vUv; in vec2 vTex; in vec3 vView;
uniform int uKind;                 // 0 bone, 1 muscle, 2 the body's surface
uniform vec3 uLit, uShade, uTendon, uTendonShade, uFibre, uStripeA, uStripeB, uOrigin, uInsertion;
uniform float uTwoTone, uFibres, uFibreAlpha, uStripes, uStripePx, uId, uPatchR, uSmooth, uCut, uRimPx, uSkinLook, uShorts, uClosed;
uniform float uSheer;              // step 6: the shorts over the window drawn see-through, at this alpha (0: not)
uniform vec3 uRim, uShortsCol;
uniform vec4 uPatch[64]; uniform int uPatches;
// stage 7: a texture on the body or a piece of the head (uTexOn 1: its colour times uTexTint; 2: the same, cut out where
// its alpha is under a half: hair, eyebrows, eyelashes), and the contact shadow on a prop's top (uShade: points, w = height)
uniform sampler2D uTex; uniform float uTexOn; uniform vec3 uTexTint;
uniform vec4 uShadePts[48]; uniform int uShades; uniform float uShadeReach, uShadeAlpha;
// stage 8 (REAL below): the skin in linear light from a room-like rig, tone-mapped; uReal on the body and its pieces
// (uSpec: the sheen's share, less on hair and eyes), uRealMuscle on the opening's muscles when they take the same light
uniform float uReal, uRealMuscle, uSpec, uExposure, uShadowOn, uSss, uCavity;
// the light round (2026-12-01): uKeyFloor how dark the key's shadow goes on skin; uPropShade how far the key's shadow
// darkens a prop; uKeyBias cm further off the surface before the key's map is read (a deeper shadow shows the map's grain)
uniform float uKeyFloor, uPropShade, uKeyBias;
// step 3's kit (kit.mjs): a prop lit as its material, uPropMat = (on, metal, gloss, 0)
uniform vec4 uPropMat;
// stage 3a (the tear): uBackPass, the inside-of-the-skin pre-pass (render()): only the skin's back faces that the open
// window would draw, depth alone. uBackOn on a working muscle in the cutaway: it is left out (and so does not open the
// window) where the inside of the skin, uBackDep, is nearer than it
uniform float uBackPass, uBackOn; uniform highp sampler2D uBackDep;
uniform vec3 uKeyDir, uKeyCol, uFillDir, uFillCol, uRimDir, uRimCol, uSky, uGround;
uniform highp sampler2DShadow uKeyMap; uniform mat3 uKeyM; uniform vec4 uKeyBox; uniform vec2 uKeyZ; uniform float uKeySoft;
out vec4 o;
const vec2 DISC[12] = vec2[12](vec2(-0.326, -0.406), vec2(-0.840, -0.074), vec2(-0.696, 0.457), vec2(-0.203, 0.621), vec2(0.962, -0.195),
  vec2(0.473, -0.480), vec2(0.519, 0.767), vec2(0.185, -0.893), vec2(0.507, 0.064), vec2(0.896, 0.412), vec2(-0.322, -0.933), vec2(-0.792, -0.598));
// the key light's shadow: 12 taps of a disc turned by a per-pixel angle (so its steps read as fine grain), each a 2x2
// comparison; the point pushed out along its normal first, so a surface does not shadow itself
float keyShadow(vec3 p, vec3 n) {
  vec3 l = uKeyM * (p + n * (0.7 + uKeyBias)); vec2 uv = (l.xy - uKeyBox.xy) / uKeyBox.zw; float d = (uKeyZ.y - l.z) / (uKeyZ.y - uKeyZ.x) - 0.002 - uKeyBias / (uKeyZ.y - uKeyZ.x);
  if (uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) return 1.0;      // outside the body's own shadow box: lit
  float a = 6.2831853 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))), c = cos(a), s = sin(a), sum = 0.0;
  for (int i = 0; i < 12; i++) { vec2 q = mat2(c, s, -s, c) * DISC[i] * uKeySoft / uKeyBox.zw; sum += texture(uKeyMap, vec3(uv + q, d)); }
  return sum / 12.0;
}
float ggx(float nh, float a) { float a2 = a * a, d = nh * nh * (a2 - 1.0) + 1.0; return a2 / (3.14159265 * d * d); }
// the two-lobe sheen (Jimenez 2016's dual-lobe skin specular, Kelemen's visibility, Schlick's Fresnel with skin's 0.028)
float sheen(vec3 n, vec3 l) {
  vec3 h = normalize(l + vec3(0.0, 0.0, 1.0)); float nl = max(dot(n, l), 0.0), nh = max(dot(n, h), 0.0), lh = max(dot(l, h), 1e-3);
  float F = 0.028 + 0.972 * pow(1.0 - lh, 5.0);
  return F * mix(ggx(nh, 0.30), ggx(nh, 0.62), 0.85) * nl / (4.0 * lh * lh);
}
// Khronos PBR Neutral (2024): colours under about 0.8 pass through, brighter ones roll off toward white
vec3 neutral(vec3 c) {
  float x = min(c.r, min(c.g, c.b)), off = x < 0.08 ? x - 6.25 * x * x : 0.04; c -= off;
  float peak = max(c.r, max(c.g, c.b)); if (peak < 0.76) return c;
  float d = 0.24, np = 1.0 - d * d / (peak + d - 0.76); c *= np / peak;
  return mix(c, vec3(np), 1.0 - 1.0 / (0.15 * (peak - np) + 1.0));
}
// linear albedo (alb) lit by the rig: key (with its shadow), fill, rim and the room's sky and ground; sss the skin's
// scatter at the edge of shadow (Penner 2011's look, by per-channel wrap, no lookup table), cav the crease (0 to 1)
vec3 realLit(vec3 alb, vec3 n, float sss, float spec, float cav) {
  float nl = dot(n, uKeyDir);
  vec3 w = vec3(0.40, 0.18, 0.12) * sss, diff = clamp((vec3(nl) + w) / (1.0 + w), 0.0, 1.0);
  float sh = uShadowOn > 0.5 ? keyShadow(vView, n) : 1.0;
  // the shadow only where the surface faces the key (past the edge of shadow the wrap is the scatter, not light
  // through the body); its penumbra warmer, as light scattered in skin is reddened (GPU Gems 3, ch. 14)
  // and never quite black: a large source is only partly hidden by a blocker this near (a floor, [m], where a
  // percentage-closer filter of one size cannot widen the penumbra with the distance to the blocker)
  sh = mix(1.0, uKeyFloor + (1.0 - uKeyFloor) * sh, smoothstep(-0.05, 0.3, nl));
  vec3 shc = sss > 0.0 ? vec3(sh, pow(sh, 1.5), pow(sh, 1.8)) : vec3(sh);
  float ao = 1.0 - uCavity * cav;
  vec3 c = alb * uKeyCol * diff * shc * mix(1.0, ao, 0.5);
  c += alb * uFillCol * max(dot(n, uFillDir) * 0.8 + 0.2, 0.0) * ao;
  c += alb * uRimCol * max(dot(n, uRimDir), 0.0) * ao;
  c += alb * mix(uGround, uSky, 0.5 + 0.5 * n.y) * ao;
  c += spec * ao * (uKeyCol * sheen(n, uKeyDir) * shc + uRimCol * sheen(n, uRimDir) + uFillCol * 0.5 * sheen(n, uFillDir));
  return pow(neutral(c * uExposure), vec3(1.0 / 2.2));
}
// a prop as its material: painted or vinyl (metal 0) lit as the skin's rig lights a surface, with a dielectric's faint
// reflection; bare metal (1) mostly the room it reflects: the bright sky above its horizon, the floor below, and the key
// and fill as highlights as tight as its gloss. The key's shadow as on the skin
vec3 propLit(vec3 alb, vec3 n, float metal, float gloss) {
  float nl = dot(n, uKeyDir), sh = uShadowOn > 0.5 ? keyShadow(vView, n) : 1.0;
  sh = mix(1.0, uKeyFloor + (1.0 - uKeyFloor) * sh, smoothstep(-0.05, 0.3, nl));
  vec3 diff = alb * (uKeyCol * max(nl, 0.0) * sh + uFillCol * max(dot(n, uFillDir) * 0.8 + 0.2, 0.0) + uRimCol * max(dot(n, uRimDir), 0.0) + mix(uGround, uSky, 0.5 + 0.5 * n.y));
  vec3 r = reflect(vec3(0.0, 0.0, -1.0), n);
  vec3 env = mix(uGround * 1.5, uSky * 2.4, smoothstep(-0.2, 0.3, r.y))
    + uKeyCol * pow(max(dot(r, uKeyDir), 0.0), gloss) * 8.0 * sh + uFillCol * pow(max(dot(r, uFillDir), 0.0), gloss) * 3.0;
  vec3 F0 = mix(vec3(0.04), alb, metal), F = F0 + (1.0 - F0) * pow(1.0 - clamp(n.z, 0.0, 1.0), 5.0);
  return pow(neutral((diff * (1.0 - metal) + env * F) * uExposure), vec3(1.0 / 2.2));
}
// route B, stage 1b (tools/bake-normals.py): the body's surface directions from a detailed sculpt, stored relative to
// our surface. The frame is rebuilt here as the bake built it: T and B the surface's change along the texture's u and
// v (from the screen-space change of position and texture coordinate, exact within a triangle), made square to the
// smooth normal N, B's side by the triangle's handedness. Off (uNrmOn 0) for every body without a map
uniform sampler2D uNrm; uniform float uNrmOn;
vec3 nrmMapped(vec3 N, vec3 dp1, vec3 dp2, vec2 du1, vec2 du2) {
  float det = du1.x * du2.y - du1.y * du2.x;
  if (abs(det) < 1e-14) return N;
  vec3 T = (dp1 * du2.y - dp2 * du1.y) / det, B = (dp2 * du1.x - dp1 * du2.x) / det;
  vec3 T1 = T - N * dot(N, T); float lt = length(T1);
  if (lt < 1e-12) return N;
  T1 /= lt; vec3 B1 = cross(N, T1) * (dot(cross(T, B), N) < 0.0 ? -1.0 : 1.0);
  vec3 m = texture(uNrm, vTex).xyz * 2.0 - 1.0;
  return normalize(T1 * m.x + B1 * m.y + N * m.z);
}
void main() {
  if (uBackPass > 0.5) { if (gl_FrontFacing || vUv.x > 0.5) discard; o = vec4(0.0); return; }
  if (uBackOn > 0.5 && gl_FragCoord.z >= texelFetch(uBackDep, ivec2(gl_FragCoord.xy), 0).r) discard;
  vec3 n = length(vN) < 1e-4 ? vec3(0.0, 0.0, 1.0) : normalize(vN);
  vec3 dp1 = dFdx(vView), dp2 = dFdy(vView); vec2 du1 = dFdx(vTex), du2 = dFdy(vTex);
  if (uKind == 2 && uNrmOn > 0.5) n = nrmMapped(n, dp1, dp2, du1, du2);
  if (n.z < 0.0) n = -n;                                     // every surface lit from the viewer's side
  float l = dot(n, normalize(vec3(-0.45, 0.62, 0.64)));
  float w = max(fwidth(l), 1e-3), lit = uTwoTone > 0.5 ? smoothstep(0.12 - w, 0.12 + w, l) : 1.0;
  vec3 hi = uLit, lo = uShade;
  bool tendon = false;
  if (uKind == 1) {
    tendon = vUv.x < vUv.z || vUv.x > 1.0 - vUv.w;
    if (tendon) { hi = uTendon; lo = uTendonShade; }
    else if (uStripes > 0.5) {                               // the muscle map's helping stripes, 45 degrees on screen
      float s = fract((gl_FragCoord.x + gl_FragCoord.y) / uStripePx), aa = 1.5 / uStripePx;
      float g = smoothstep(0.0, aa, s) * (1.0 - smoothstep(0.44 - aa, 0.44, s));
      hi = mix(uStripeB, uStripeA, g); lo = hi * 0.8;
    }
  }
  vec3 c = mix(lo, hi, lit);
  if (uSmooth > 0.5 && uSmooth < 1.5 && uKind != 2) c = hi * (0.36 + 0.64 * clamp(l * 0.85 + 0.2, 0.0, 1.0));   // real: the form, lit smoothly
  if (uSmooth > 1.5 && uKind != 2) {                         // anatomy: modelled, so a muscle's belly and a bone's shaft read round
    float key = clamp(l * 0.8 + 0.25, 0.0, 1.0), turn = mix(0.62, 1.0, smoothstep(0.05, 0.6, n.z));
    vec3 h = normalize(vec3(-0.45, 0.62, 0.64) + vec3(0.0, 0.0, 1.0));
    c = hi * (0.32 + 0.68 * key) * turn + vec3(pow(max(dot(n, h), 0.0), 30.0) * (uKind == 1 ? 0.16 : 0.08));
  }
  if (uKind == 1 && uRealMuscle > 0.5 && !tendon) c = realLit(pow(hi, vec3(2.2)), n, 0.0, 0.5, 0.0);
  if (uKind == 1 && uPropMat.x > 0.5) c = propLit(pow(uLit, vec3(2.2)), n, uPropMat.y, uPropMat.z);
  if (uKind == 0) for (int i = 0; i < 64; i++) {
    if (i >= uPatches) break;
    vec4 p = uPatch[i]; float d = distance(vLocal, p.xyz), e = fwidth(d);
    float a = 1.0 - smoothstep(uPatchR - e, uPatchR + e, d);
    c = mix(c, (p.w < 0.5 ? uOrigin : uInsertion) * mix(0.82, 1.0, lit), a);
  }
  // stage 5's cutaway: the body's skin is left out where a main working muscle lies just under it, so the muscle itself
  // shows (helping muscles stay under the skin, so the arm stays whole). uClosed: stage 6's bodies, where no working
  // muscle is behind this pixel on screen (render(), the stencil): the skin stays shut, with no rim
  float inside = 0.0, fringe = 1.0;
  if (uKind == 2 && uCut > 0.5 && uClosed < 0.5 && vUv.x > 0.5 && uSheer <= 0.0) discard;
  // step 6's see-through shorts: this pass draws only the cloth's near face over the window, blended over the muscles
  if (uSheer > 0.0 && (vUv.x <= 0.5 || !gl_FrontFacing)) discard;
  if (uKind == 2) {                                         // the body surface: shaded for its form, the working muscles painted on
    vec3 b = uLit;
    if (uTexOn > 0.5) {
      vec4 tx = texture(uTex, vTex);
      // a soft edge without blending (the target's alpha holds the ids): each pixel kept where the texture's alpha beats
      // a 4x4 ordered-dither threshold, so at the drawing's 2x size, shown at 1x, the edge reads as partly covered
      if (uTexOn > 1.5 && uTexOn < 2.5) { ivec2 q = ivec2(gl_FragCoord.xy) % 4; int i = q.x + 4 * q.y;
        float bayer[16] = float[16](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);
        if (tx.a < (bayer[i] + 0.5) / 16.0) discard; }
      // stage 7, second round: the soft edge in two passes. 3: the solid part only (alpha 0.9 and over), with the body's
      // id, so the outline goes round it; 4: the rest of the edge, blended over what is there by its own alpha, its
      // colour only (the target's alpha, the ids, is left as it was: blendFuncSeparate below). Cut at a half instead,
      // the solid part ended in a hard step
      if (uTexOn > 2.5 && uTexOn < 3.5 && tx.a < 0.9) discard;
      if (uTexOn > 3.5) { if (tx.a >= 0.9 || tx.a < 0.02) discard; fringe = tx.a; }
      b = tx.rgb * uTexTint;
    }
    // stage 6's gym shorts: a region of the skin itself (vUv.z, cm inside the shorts' edges, from figure.mjs), its hem a
    // contour through the triangles as the cutaway's window is
    float shorts = uShorts > 0.5 ? clamp(vUv.z / max(fwidth(vUv.z), 1e-5) + 0.5, 0.0, 1.0) : 0.0;
    b = mix(b, uShortsCol, shorts);
    if (uCut < 0.5 && vUv.y > 0.0) {
      float s = fract((gl_FragCoord.x + gl_FragCoord.y) / uStripePx), aa = 1.5 / uStripePx;
      float g = smoothstep(0.0, aa, s) * (1.0 - smoothstep(0.44 - aa, 0.44, s));
      b = mix(b, mix(uStripeB, uStripeA, g), vUv.y);
    }
    if (uCut < 0.5) b = mix(b, uStripeA, vUv.x);                 // (the cutaway paints nothing on the skin: no glow)
    c = b * (0.6 + 0.4 * clamp(l * 0.8 + 0.3, 0.0, 1.0));
    if (uSkinLook > 0.5) {                                  // stage 6: skin, modelled for its form (the anatomy register's
      float key = clamp(l * 0.8 + 0.25, 0.0, 1.0), turn = mix(0.72, 1.0, smoothstep(0.0, 0.6, n.z));   // key and turn), its
      vec3 h = normalize(vec3(-0.45, 0.62, 0.64) + vec3(0.0, 0.0, 1.0));                             // shadows a little warmer
      c = b * (0.46 + 0.54 * key) * turn * mix(vec3(1.0, 0.88, 0.84), vec3(1.0), key);              // and a soft sheen
      c += vec3(pow(max(dot(n, h), 0.0), 18.0) * 0.07 * (1.0 - 0.6 * shorts));
    }
    if (uReal > 0.5) c = realLit(pow(b, vec3(2.2)), n, uSss * (1.0 - shorts), uSpec * (1.0 - 0.8 * shorts), clamp(vUv.w, 0.0, 1.0));
    // the cutaway's rim: a thin dark line along the window's edge, a constant uRimPx wide on screen, so the window reads
    // as an opening in the skin (the field's slope across the pixel, fwidth, turns its distance to 0.5 into pixels)
    if (uCut > 0.5 && uClosed < 0.5 && uSheer <= 0.0) { float e = (0.5 - vUv.x) / max(fwidth(vUv.x), 1e-5); c = mix(c, uRim, 1.0 - smoothstep(uRimPx * 0.5, uRimPx, e)); }
    // stage 6: through the window the inside of the skin shows (its back faces). Lit as skin it read as shards of skin
    // standing in the opening; drawn as one unlit cavity tone, id 254, with no ink between two of its pixels, it reads as
    // the inside of the body, in shadow behind the muscles. Only where the window is open (stage 3a, the tear): where it
    // is shut a back face is the skin folded inside out (the scan man's cleft at the deadlift's bottom), which the solid
    // body draws as skin, and so does this; painted as the inside it read as a slit in the shorts
    if (uCut > 0.5 && uClosed < 0.5 && uSkinLook > 0.5 && !gl_FrontFacing) { c = uLit * 0.6; inside = 1.0; }
  }
  // fibre lines: constant across-coordinate, so they run with the fibres. In the anatomy register a tendon carries them
  // too, half as strong and in its own shade: it is fibrous, which is what sets it apart from the smooth bone it meets
  if (uKind == 1 && uFibres > 0.0 && (!tendon || uSmooth > 1.5)) {
    float f = vUv.y * uFibres, fw = fwidth(f), d = abs(fract(f + 0.5) - 0.5) / max(fw, 1e-4);
    // anatomy: lines closer than about 3 px fade out (they would only grey the surface), and so does the one seam where
    // a spindle's round coordinate wraps from 1 to 0
    float keep = uSmooth > 1.5 ? 1.0 - smoothstep(0.3, 0.45, fw) : 1.0;
    c = mix(c, tendon ? uTendonShade * 0.8 : uFibre, (1.0 - clamp(d - 0.35, 0.0, 1.0)) * uFibreAlpha * keep * (tendon ? 0.5 : 1.0));
  }
  if (uKind == 1 && uShades > 0) {                          // stage 7: the body's contact shadow on the bench
    float sh = 0.0;
    for (int i = 0; i < 48; i++) {
      if (i >= uShades) break;
      vec4 p = uShadePts[i]; float r = 4.0 + p.w * 1.2, d = distance(vLocal.xz, p.xz) / r, dy = abs(vLocal.y - p.y);
      sh = max(sh, (1.0 - smoothstep(0.0, 1.0, d)) * pow(1.0 - p.w / uShadeReach, 2.0) * (1.0 - smoothstep(0.5, 3.0, dy)));
    }
    c *= 1.0 - uShadeAlpha * sh;
  }
  if (uKind == 1 && uPropShade > 0.0 && uShadowOn > 0.5 && uPropMat.x < 0.5) c *= 1.0 - uPropShade * (1.0 - keyShadow(vView, n));   // the body's shadow on a prop
  // (see-through: the cloth thickens towards its outline, where the eye looks through more of it, so the garment's
  // shape stays drawn over the muscles)
  if (uSheer > 0.0) fringe = clamp(uSheer + (1.0 - uSheer) * pow(1.0 - abs(n.z), 3.0), 0.0, 1.0);
  o = vec4(c, uTexOn > 3.5 || uSheer > 0.0 ? fringe : (inside > 0.5 ? 254.0 : uId) / 255.0);
}`;
const EDGE_VS = `#version 300 es
in vec2 aXy; out vec2 vT;
void main() { vT = aXy * 0.5 + 0.5; gl_Position = vec4(aXy, 0.0, 1.0); }`;
const EDGE_FS = `#version 300 es
precision highp float;
in vec2 vT; uniform sampler2D uCol, uDep; uniform float uR, uJump, uGhost, uClear, uEdgesOnly, uBodyJump; uniform vec3 uInk, uBg;
// stage 8: uSkinInk scales the outline round the skin (0: none); uAO darkens the skin where something nearer lies
// close by on screen (the arm by the trunk, the thighs, under the chin): screen-space occlusion over 0.6 to 4 cm, uCm
// render pixels to the cm, the depth's units to the cm 2 x 300. A sample that falls past the body (the room, nothing
// drawn) is left out of the share rather than counted as open: counted, the skin within 4 cm of every outline lost up
// to half its darkening and read as a pale strip drawn along the edge (the back's outline at the goblet squat's bottom,
// 2026-12-06; options/scan-strip.html). uAOFar 1 leaves a sample more than 10 cm nearer out of the share too, and
// uAOFloor is the least share's denominator (EDGE_AO: the ragged pale edge's options; 0 and 1: as before)
uniform float uSkinInk, uAO, uCm, uAOFar, uAOFloor;
// step 3: uPropInk scales the outline round a prop lit as its material (ids 243 to 246; kit.mjs), as uSkinInk the skin's
uniform float uPropInk;
out vec4 o;
void main() {
  vec2 px = 1.0 / vec2(textureSize(uCol, 0));
  vec4 c = texture(uCol, vT); float d = texture(uDep, vT).r;
  if (d >= 1.0 || (uClear > 0.5 && c.a < 0.5 / 255.0)) { o = uClear > 0.5 ? vec4(0.0) : vec4(uBg, 1.0); return; }   // clear: the layers under the picture show (id 0: drawn for its depth only)
  float edge = 0.0, id0 = c.a * 255.0, R = uR;
  bool skin = abs(id0 - 253.0) < 0.5 || abs(id0 - 254.0) < 0.5;
  bool lit = id0 > 242.5 && id0 < 246.5;
  float inkK = skin ? uSkinInk : lit ? uPropInk : 1.0;
  R *= inkK;
  for (int i = 0; i < 12; i++) {
    if (R < 0.05) break;
    float a = float(i) * 0.5235988;
    vec2 t = vT + vec2(cos(a), sin(a)) * R * px;
    vec4 c2 = texture(uCol, t); float d2 = texture(uDep, t).r;
    if (abs(c.a * 255.0 - 254.0) < 0.5 && abs(c2.a - c.a) < 0.5 / 255.0) continue;   // the inside of the skin (stage 6): no ink within it
    // stage 6: the body against itself (id 253 both sides) is outlined only where it passes behind itself: the depth's
    // jump beyond what its slope across the opposite sample predicts, so a fold seen edge-on draws no line
    if (uBodyJump > 0.0 && abs(c.a * 255.0 - 253.0) < 0.5 && abs(c2.a - c.a) < 0.5 / 255.0) {
      float dm = texture(uDep, vT - vec2(cos(a), sin(a)) * R * px).r;
      if (d2 - d - max(d - dm, 0.0) > uBodyJump) edge = 1.0;
      continue;
    }
    if (d2 > d && (abs(c2.a - c.a) > 0.5 / 255.0 || d2 - d > uJump)) edge = 1.0;
  }
  float id = c.a * 255.0;                                   // ids 128 to 247 are context bones, drawn quieter
  vec3 ink = uGhost > 0.5 && id > 127.5 && id < 247.5 ? mix(uInk, uBg, 0.62) : uInk;
  float ao = 1.0;
  if (uAO > 0.0 && abs(id0 - 253.0) < 0.5) {
    float occ = 0.0, n = 0.0, a0 = 6.2831853 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
    for (int i = 0; i < 12; i++) {
      float a = a0 + float(i) * 2.3999632, r = uCm * (0.6 + 3.4 * (float(i) + 0.5) / 12.0);
      vec2 t = vT + vec2(cos(a), sin(a)) * r * px; float ds = texture(uDep, t).r;
      if (ds >= 1.0 || (uClear > 0.5 && texture(uCol, t).a < 0.5 / 255.0)) continue;
      float dz = (d - ds) * 600.0, near = 1.0 - smoothstep(10.0, 16.0, dz); n += mix(1.0, near, uAOFar);
      occ += smoothstep(0.4, 2.5, dz) * near;
    }
    ao = 1.0 - uAO * occ / max(n, uAOFloor);
  }
  vec3 col = c.rgb * ao; float alpha = 1.0;
  // the skin's own edge with its outline thinned or off: the pixels along it take a share of what lies past it, more
  // the more of their eight neighbours are past it (a corner of a stair step most), so the steps soften as anti-aliasing
  // would; with the outline drawn the ink covers them
  if ((skin || lit) && inkK < 1.0 && uEdgesOnly < 0.5) {
    float bgN = 0.0, farN = 0.0; vec3 farC = vec3(0.0);
    for (int i = 0; i < 9; i++) {
      if (i == 4) continue;
      vec2 t = vT + vec2(float(i % 3) - 1.0, float(i / 3) - 1.0) * px;
      vec4 c2 = texture(uCol, t); float d2 = texture(uDep, t).r;
      if (d2 >= 1.0 || (uClear > 0.5 && c2.a < 0.5 / 255.0)) bgN += 1.0;
      else if (d2 - d > uJump) { farN += 1.0; farC += c2.rgb; }
    }
    float k = (1.0 - inkK) * 0.9 / 8.0;
    if (farN > 0.0) col = mix(col, farC / farN, k * farN);
    if (bgN > 0.0) { if (uClear > 0.5) alpha = 1.0 - k * bgN; else col = mix(col, uBg, k * bgN); }
  }
  o = uEdgesOnly > 0.5 ? vec4(ink * edge, edge) : vec4(mix(col, ink, edge) * alpha, alpha);   // edges only: the outline alone; premultiplied
}`;

// stage 8's shadow map: the body's depth seen from the key light (in the view's frame, so the light stays where it is
// on screen whichever way the camera looks, as in a photographer's studio)
const SHADOW_VS = `#version 300 es
in vec3 aPos; uniform mat3 uView, uKeyM; uniform vec4 uKeyBox; uniform vec2 uKeyZ;
void main() {
  vec3 l = uKeyM * (uView * aPos);
  gl_Position = vec4((l.xy - uKeyBox.xy) / uKeyBox.zw * 2.0 - 1.0, (uKeyZ.y - l.z) / (uKeyZ.y - uKeyZ.x) * 2.0 - 1.0, 1.0);
}`;
const SHADOW_FS = `#version 300 es
precision highp float;
void main() {}`;

// ---------------------------------------------------------------- stage 8: the light of a room
// A body's look (sc.bodyLook.real) for the skin made to read as skin. Every number is [m], chosen by looking, except
// where a source is named in the shader. Directions are in the view's frame (x right, y up, z toward the viewer):
//   key: a large soft source up and to the left of the camera (the arm's shadow on the trunk comes from it)
//   fill: a weak, near-neutral one from the right (a cool one turned the skin olive in shadow); rim: a warm one behind, to the right, catching the edges
//   sky and ground: the room's light from above and its warmer, darker bounce from the floor
// The skin's sheen in two lobes, its scatter at the edge of shadow (sss), its creases (cavity, per vertex), the
// occlusion between parts (ao, on screen) and the outline round it (ink: its width's share, 0 for none)
export const REAL = {
  key: { dir: [-0.4, 0.75, 0.52], col: [1.0, 0.97, 0.93], power: 1.0 }, fill: { dir: [0.8, 0.2, 0.55], col: [0.95, 0.92, 0.9], power: 0.3 },
  rim: { dir: [0.55, 0.38, -0.74], col: [1.0, 0.96, 0.9], power: 0.5 }, sky: [0.44, 0.43, 0.42], ground: [0.24, 0.21, 0.18],
  exposure: 1.0, sss: 1, spec: 1, pieceSpec: 0.3, clothSpec: 0.25, cavity: 0.6, ao: 0.4, soft: 2.4, ink: 1, litMuscles: false,
  // the light round (2026-12-01), at today's values: the key's shadow on skin never darker than 0.3 of lit, read where it
  // always was; the body casts no shadow on the props
  keyFloor: 0.3, keyBias: 0, propShade: 0, propInk: 1,
};
const SHADOW_SIZE = 1024;
const unit3 = (a) => { const l = Math.hypot(...a); return a.map((x) => x / l); };

// ---------------------------------------------------------------- the renderer
// stage 6's cutaway: the skin is opened only where a working muscle is behind it on screen (render()). Off: the window
// as round two drew it, kept so the page's makers can show before and after
export const CUT_MASK = { on: true };
export function createRenderer() {
  const canvas = document.createElement("canvas");
  const gl = canvas.getContext("webgl2", { antialias: false, alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: false, powerPreference: "low-power" });
  if (!gl) return null;
  const compile = (vs, fs) => {
    const p = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const sh = gl.createShader(type); gl.shaderSource(sh, src); gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
      gl.attachShader(p, sh);
    }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++) { const name = gl.getActiveUniform(p, i).name.replace(/\[0\]$/, ""); u[name] = gl.getUniformLocation(p, name); }
    return { p, u, a: (name) => gl.getAttribLocation(p, name) };
  };
  const scene = compile(SCENE_VS, SCENE_FS), edge = compile(EDGE_VS, EDGE_FS);
  // stage 8: the shadow map's program reads the scene's vertex arrays, so its position sits where the scene's does
  const shadowProg = (() => {
    const p = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, SHADOW_VS], [gl.FRAGMENT_SHADER, SHADOW_FS]]) {
      const sh = gl.createShader(type); gl.shaderSource(sh, src); gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
      gl.attachShader(p, sh);
    }
    gl.bindAttribLocation(p, scene.a("aPos"), "aPos"); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const u = {}; for (const n of ["uView", "uKeyM", "uKeyBox", "uKeyZ"]) u[n] = gl.getUniformLocation(p, n);
    return { p, u };
  })();
  // its depth texture lives on unit 5 for good (no target's texture is ever there), compared in hardware (2x2)
  const shadowTex = gl.createTexture(); gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, shadowTex);
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, SHADOW_SIZE, SHADOW_SIZE);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE],
    [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  const shadowFb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, shadowFb);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, shadowTex, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.activeTexture(gl.TEXTURE0);

  // bones: one buffer of positions and smooth normals, one of indices; each piece a range of it
  const pieces = []; let nv = 0, ni = 0;
  for (const b of BONES3D) { nv += b.pos.length / 3; ni += b.idx.length; }
  const vb = new Float32Array(nv * 6), ib = new Uint32Array(ni); let vo = 0, io = 0;
  for (const b of BONES3D) {
    const P = b.pos, I = b.idx, n = new Float32Array(P.length), base = vo;
    for (let t = 0; t < I.length; t += 3) {                 // area-weighted face normals, summed at each corner
      const i = I[t] * 3, j = I[t + 1] * 3, k = I[t + 2] * 3;
      const ux = P[j] - P[i], uy = P[j + 1] - P[i + 1], uz = P[j + 2] - P[i + 2], wx = P[k] - P[i], wy = P[k + 1] - P[i + 1], wz = P[k + 2] - P[i + 2];
      const cx = uy * wz - uz * wy, cy = uz * wx - ux * wz, cz = ux * wy - uy * wx;
      for (const v of [i, j, k]) { n[v] += cx; n[v + 1] += cy; n[v + 2] += cz; }
    }
    let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (let v = 0; v < P.length; v += 3) {
      const l = Math.hypot(n[v], n[v + 1], n[v + 2]) || 1;
      vb.set([P[v], P[v + 1], P[v + 2], n[v] / l, n[v + 1] / l, n[v + 2] / l], vo * 6); vo++;
      for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], P[v + k]); hi[k] = Math.max(hi[k], P[v + k]); }
    }
    for (let t = 0; t < I.length; t++) ib[io + t] = I[t] + base;
    const c = lo.map((v, k) => (v + hi[k]) / 2), r = Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) / 2;
    pieces.push({ ...b, first: io * 4, count: I.length, c, r }); io += I.length;
  }
  const boneVao = gl.createVertexArray(); gl.bindVertexArray(boneVao);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, vb, gl.STATIC_DRAW);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ib, gl.STATIC_DRAW);
  gl.enableVertexAttribArray(scene.a("aPos")); gl.vertexAttribPointer(scene.a("aPos"), 3, gl.FLOAT, false, 24, 0);
  gl.enableVertexAttribArray(scene.a("aNrm")); gl.vertexAttribPointer(scene.a("aNrm"), 3, gl.FLOAT, false, 24, 12);
  const muscleVao = gl.createVertexArray(); gl.bindVertexArray(muscleVao);
  const mvb = gl.createBuffer(), mib = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, mvb); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mib);
  for (const [name, size, off] of [["aPos", 3, 0], ["aNrm", 3, 12], ["aUv", 4, 24]]) { gl.enableVertexAttribArray(scene.a(name)); gl.vertexAttribPointer(scene.a(name), size, gl.FLOAT, false, 40, off); }
  const bodyVao = gl.createVertexArray(); gl.bindVertexArray(bodyVao);         // stage 3's body surface: same layout as the muscles
  const bvb = gl.createBuffer(), bib = gl.createBuffer(), btb = gl.createBuffer(); let bodyIb = null, bodyTex = null, bodyVb = null;
  gl.bindBuffer(gl.ARRAY_BUFFER, bvb); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, bib);
  for (const [name, size, off] of [["aPos", 3, 0], ["aNrm", 3, 12], ["aUv", 4, 24]]) { gl.enableVertexAttribArray(scene.a(name)); gl.vertexAttribPointer(scene.a(name), size, gl.FLOAT, false, 40, off); }
  const aTex = scene.a("aTex");
  gl.bindBuffer(gl.ARRAY_BUFFER, btb); gl.vertexAttribPointer(aTex, 2, gl.FLOAT, false, 8, 0);
  // stage 7: the head's pieces (person.mjs), each with its own buffers, drawn after the body
  const pieceVao = gl.createVertexArray(); gl.bindVertexArray(pieceVao);
  const pvb = gl.createBuffer(), pib = gl.createBuffer(), ptb = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, pvb); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, pib);
  for (const [name, size, off] of [["aPos", 3, 0], ["aNrm", 3, 12], ["aUv", 4, 24]]) { gl.enableVertexAttribArray(scene.a(name)); gl.vertexAttribPointer(scene.a(name), size, gl.FLOAT, false, 40, off); }
  gl.bindBuffer(gl.ARRAY_BUFFER, ptb); gl.enableVertexAttribArray(aTex); gl.vertexAttribPointer(aTex, 2, gl.FLOAT, false, 8, 0);
  // stage 7's textures, made once per image (flipped, so MakeHuman's texture coordinates, 0 at the bottom, read right)
  const textures = new Map();
  const textureOf = (im) => {
    let x = textures.get(im); if (x) return x;
    x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    textures.set(im, x); return x;
  };
  const useTexture = (U, im, mode, tint) => {
    if (!im) { gl.uniform1f(U.uTexOn, 0); return; }
    gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, textureOf(im)); gl.uniform1i(U.uTex, 3);
    gl.uniform1f(U.uTexOn, mode); gl.uniform3fv(U.uTexTint, tint || [1, 1, 1]);
  };
  const quadVao = gl.createVertexArray(); gl.bindVertexArray(quadVao);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(edge.a("aXy")); gl.vertexAttribPointer(edge.a("aXy"), 2, gl.FLOAT, false, 0, 0);
  gl.bindVertexArray(null);

  // offscreen targets, one per size: colour (id in alpha) and depth
  const targets = new Map();
  const target = (w, h) => {
    const key = w + "x" + h; let t = targets.get(key); if (t) return t;
    const tex = (internal, format, type) => { const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); gl.texStorage2D(gl.TEXTURE_2D, 1, internal, w, h);
      for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return x; };
    // depth with a stencil: stage 6's cutaway marks there the pixels a working muscle covers (render())
    const col = tex(gl.RGBA8), dep = tex(gl.DEPTH24_STENCIL8), fb = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, col, 0);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_STENCIL_ATTACHMENT, gl.TEXTURE_2D, dep, 0);
    // stage 3a: the inside of the skin's depth (render(), the cutaway's pre-pass), read by the muscles on unit 6
    const back = tex(gl.DEPTH_COMPONENT24), backFb = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, backFb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, back, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE);
    targets.set(key, t = { fb, col, dep, back, backFb }); return t;
  };

  const CUT_LEAD = 1.5, SHEER = 0.3;                        // SHEER: the see-through shorts' alpha face-on [m]                                     // cm: muscles that poke less than this through the skin stay under it
  const DEPTH = 300;
  const BODY_JUMP = 3;                                      // cm: stage 6's body is outlined against itself past this                                        // cm either side of the world's origin, front to back
  const ID = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);

  // Render one picture of `sc` (from prepare) at lift fraction u into a 2D canvas.
  // sc.body (stage 3, with the frame's `body` buffers): "solid" draws the body's surface instead of the bones and
  // muscles (the props stay); "ghost" draws the bones and muscles, then over them the body alone, faint (sc.veil.alpha),
  // and its outline at full strength. The props hide the body behind them but are not veiled themselves.
  function render(out, sc, u, lookName, registerName) {
    const L = sc.lookOverride ? { ...LOOKS[lookName], ...sc.lookOverride } : LOOKS[lookName], R = REGISTERS[registerName], k = sc.k, W = Math.round(sc.W * k), H = Math.round(sc.H * k);
    const fr = sc.frame(u), t = target(W, H), bg = rgb(L.bg), mode = fr.body ? sc.body : null;
    if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; }
    const ctx = out.getContext("2d");
    // stage 8: the key light's shadow map, of the person's body, before the picture
    const RL = sc.bodyLook && sc.bodyLook.real ? { ...REAL, ...sc.bodyLook.real } : null, caster = RL && fr.person && fr.person.body ? fr.person.body : null;
    const key = RL ? unit3(RL.key.dir) : null; let keyM = null, keyBox = null, keyZ = null;
    if (caster) {
      const Lx = unit3([key[2], 0, -key[0]]), Ly = [key[1] * Lx[2] - key[2] * Lx[1], key[2] * Lx[0] - key[0] * Lx[2], key[0] * Lx[1] - key[1] * Lx[0]], V = sc.view3, vb = caster.vb;
      keyM = new Float32Array([Lx[0], Ly[0], key[0], Lx[1], Ly[1], key[1], Lx[2], Ly[2], key[2]]);
      const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
      for (let i = 0; i < vb.length; i += 50) {
        const p = [vb[i], vb[i + 1], vb[i + 2]], q = [0, 1, 2].map((r) => V[r] * p[0] + V[3 + r] * p[1] + V[6 + r] * p[2]);
        const l = [0, 1, 2].map((r) => keyM[r] * q[0] + keyM[3 + r] * q[1] + keyM[6 + r] * q[2]);
        for (let k2 = 0; k2 < 3; k2++) { lo[k2] = Math.min(lo[k2], l[k2]); hi[k2] = Math.max(hi[k2], l[k2]); }
      }
      keyBox = [lo[0] - 4, lo[1] - 4, hi[0] - lo[0] + 8, hi[1] - lo[1] + 8]; keyZ = [lo[2] - 6, hi[2] + (RL.propShade > 0 ? 90 : 6)];   // deep enough to reach the bench and the floor under him
      gl.bindFramebuffer(gl.FRAMEBUFFER, shadowFb); gl.viewport(0, 0, SHADOW_SIZE, SHADOW_SIZE); gl.clearDepth(1); gl.clear(gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LESS); gl.depthMask(true); gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND); gl.disable(gl.STENCIL_TEST);
      gl.useProgram(shadowProg.p); const SU = shadowProg.u;
      gl.uniformMatrix3fv(SU.uView, false, V); gl.uniformMatrix3fv(SU.uKeyM, false, keyM); gl.uniform4fv(SU.uKeyBox, keyBox); gl.uniform2fv(SU.uKeyZ, keyZ);
      gl.bindVertexArray(bodyVao); gl.bindBuffer(gl.ARRAY_BUFFER, bvb); if (bodyVb !== caster.vb) { gl.bufferData(gl.ARRAY_BUFFER, caster.vb, gl.STREAM_DRAW); bodyVb = caster.vb; }
      if (bodyIb !== caster.ib) { gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, bib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, caster.ib, gl.STATIC_DRAW); bodyIb = caster.ib; }
      gl.drawElements(gl.TRIANGLES, caster.ib.length, gl.UNSIGNED_INT, 0);
      // step 5: what he wears casts its shadow too (a hem's on the thigh)
      const worn = fr.person.pieces.filter((pc) => pc.cloth);
      if (worn.length) {
        gl.bindVertexArray(pieceVao);
        for (const pc of worn) { gl.bindBuffer(gl.ARRAY_BUFFER, pvb); gl.bufferData(gl.ARRAY_BUFFER, pc.vb, gl.STREAM_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, pib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, pc.ib, gl.STREAM_DRAW); gl.drawElements(gl.TRIANGLES, pc.ib.length, gl.UNSIGNED_INT, 0); }
      }
      gl.bindVertexArray(null);
    }
    const realUniforms = (U) => {
      gl.uniform1i(U.uKeyMap, 5); gl.uniform1f(U.uReal, 0); gl.uniform1f(U.uRealMuscle, 0); gl.uniform1f(U.uKeyFloor, 0.3); gl.uniform1f(U.uPropShade, 0); gl.uniform1f(U.uKeyBias, 0);
      if (!RL) { gl.uniform1f(U.uShadowOn, 0); return; }
      const pw = (l) => l.col.map((c) => c * l.power);
      gl.uniform3fv(U.uKeyDir, key); gl.uniform3fv(U.uKeyCol, pw(RL.key)); gl.uniform3fv(U.uFillDir, unit3(RL.fill.dir)); gl.uniform3fv(U.uFillCol, pw(RL.fill));
      gl.uniform3fv(U.uRimDir, unit3(RL.rim.dir)); gl.uniform3fv(U.uRimCol, pw(RL.rim)); gl.uniform3fv(U.uSky, RL.sky); gl.uniform3fv(U.uGround, RL.ground);
      gl.uniform1f(U.uExposure, RL.exposure); gl.uniform1f(U.uSss, RL.sss); gl.uniform1f(U.uCavity, RL.cavity); gl.uniform1f(U.uSpec, RL.spec);
      gl.uniform1f(U.uShadowOn, keyM ? 1 : 0); gl.uniform1f(U.uKeySoft, RL.soft); gl.uniform1f(U.uKeyFloor, RL.keyFloor); gl.uniform1f(U.uPropShade, RL.propShade); gl.uniform1f(U.uKeyBias, RL.keyBias);
      if (keyM) { gl.uniformMatrix3fv(U.uKeyM, false, keyM); gl.uniform4fv(U.uKeyBox, keyBox); gl.uniform2fv(U.uKeyZ, keyZ); }
    };
    const pass = (anatomy, body, veil) => {
      gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.viewport(0, 0, W, H);
      gl.clearColor(bg[0], bg[1], bg[2], 0); gl.clearDepth(1); gl.clearStencil(0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT);
      // stage 6's bodies are bigger than the scanned man whose muscles they carry, so under the window's skin there is a
      // gap before the muscle, and through it the inside of the skin showed as a wide band round the muscle. There the
      // skin is opened only where a working muscle is behind it on screen: each muscle marks the stencil where it covers
      // (whether or not it is in front there), and the body is drawn twice, open over the marked pixels, shut elsewhere.
      // So the opening reads skin, rim, muscle. (CUT_MASK.on = false: the window as round two drew it, for comparison)
      const masked = mode === "cut" && !veil && !!sc.bodyLook && CUT_MASK.on;
      gl.disable(gl.STENCIL_TEST);
      gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LESS); gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND); gl.depthMask(true);
      gl.useProgram(scene.p); const U = scene.u;
      gl.uniform1i(U.uTex, 3); gl.uniform1f(U.uTexOn, 0);      // stage 7's textures live on unit 3 only (never a target's)
      gl.uniform1i(U.uNrm, 4); gl.uniform1f(U.uNrmOn, 0);      // stage 1b's normal map lives on unit 4 only (never a target's)
      realUniforms(U);
      gl.uniformMatrix3fv(U.uView, false, sc.view3); gl.uniform4f(U.uFit, sc.fit.scale, sc.fit.ox, sc.fit.oy, DEPTH); gl.uniform2f(U.uSize, sc.W, sc.H);
      gl.uniform1f(U.uTwoTone, R.twoTone); gl.uniform1f(U.uSmooth, R.smooth || 0); gl.uniform1f(U.uPatchR, 1.0);
      gl.uniform3fv(U.uOrigin, rgb(L.origin)); gl.uniform3fv(U.uInsertion, rgb(L.insertion));
      gl.uniform3fv(U.uTendon, rgb(L.tendon)); gl.uniform3fv(U.uTendonShade, rgb(L.tendonShade));
      gl.uniform3fv(U.uStripeA, rgb(L.stripeA || "#000000")); gl.uniform3fv(U.uStripeB, rgb(L.stripeB || "#000000")); gl.uniform1f(U.uStripePx, 5 * Math.SQRT2 * k);
      gl.uniform1f(U.uBackPass, 0); gl.uniform1f(U.uBackOn, 0); gl.uniform1i(U.uBackDep, 6);
      // stage 3a: a muscle covering a pixel on screen is not enough to open the window there. Where the eye, through the
      // window, leaves the flesh through the inside of the skin before it reaches the muscle, the open window showed that
      // inside (1 or 2 px at the goblet and box squats' close views on the fit and scan bodies). So first the inside of the
      // skin (its back faces, and the clothes', that the open window would draw: not those in the window's own region) is
      // drawn for its depth alone, and each working muscle then marks the stencil, and is drawn, only where it is nearer
      // than that inside. Behind it a muscle could never be seen anyway (the inside is drawn over it), so the picture
      // changes only where the window used to open on the inside of the skin: there the skin now stays shut
      if (masked && body) {
        const BB = sc.bodyLook && fr.person && fr.person.body ? fr.person.body : fr.body;
        gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE0);     // not read while drawn
        gl.bindFramebuffer(gl.FRAMEBUFFER, t.backFb); gl.viewport(0, 0, W, H); gl.clearDepth(1); gl.clear(gl.DEPTH_BUFFER_BIT);
        gl.enable(gl.CULL_FACE); gl.cullFace(gl.FRONT);
        gl.uniform1f(U.uBackPass, 1); gl.uniform1i(U.uKind, 2); gl.uniform1f(U.uCut, 1); gl.uniform1f(U.uClosed, 0); gl.uniform1f(U.uLead, CUT_LEAD);
        gl.uniformMatrix4fv(U.uModel, false, ID); gl.uniform1f(U.uTexOn, 0); gl.uniform1f(U.uSheer, 0);
        gl.bindVertexArray(bodyVao); gl.bindBuffer(gl.ARRAY_BUFFER, bvb); if (bodyVb !== BB.vb) { gl.bufferData(gl.ARRAY_BUFFER, BB.vb, gl.STREAM_DRAW); bodyVb = BB.vb; }
        if (bodyIb !== BB.ib) { gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, bib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, BB.ib, gl.STATIC_DRAW); bodyIb = BB.ib; }
        if (BB.tex) { if (bodyTex !== BB.tex) { gl.bindBuffer(gl.ARRAY_BUFFER, btb); gl.bufferData(gl.ARRAY_BUFFER, BB.tex, gl.STATIC_DRAW); bodyTex = BB.tex; } gl.enableVertexAttribArray(aTex); }
        else { gl.disableVertexAttribArray(aTex); gl.vertexAttrib2f(aTex, 0, 0); }
        gl.drawElements(gl.TRIANGLES, BB.ib.length, gl.UNSIGNED_INT, 0);
        const worn = sc.bodyLook && fr.person ? fr.person.pieces.filter((pc) => pc.cloth) : [];
        if (worn.length) {
          gl.bindVertexArray(pieceVao);
          for (const pc of worn) {
            gl.bindBuffer(gl.ARRAY_BUFFER, pvb); gl.bufferData(gl.ARRAY_BUFFER, pc.vb, gl.STREAM_DRAW);
            gl.bindBuffer(gl.ARRAY_BUFFER, ptb); gl.bufferData(gl.ARRAY_BUFFER, pc.tex, gl.STREAM_DRAW);
            gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, pib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, pc.ib, gl.STREAM_DRAW);
            gl.drawElements(gl.TRIANGLES, pc.ib.length, gl.UNSIGNED_INT, 0);
          }
        }
        gl.bindVertexArray(null); gl.disable(gl.CULL_FACE); gl.uniform1f(U.uBackPass, 0); gl.uniform1f(U.uCut, 0); gl.uniform1f(U.uLead, 0);
        gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.viewport(0, 0, W, H);
        gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, t.back); gl.activeTexture(gl.TEXTURE0);
      }
      let id = 1, drawn = 0, ghostId = 0;
      // bones
      gl.bindVertexArray(boneVao); gl.uniform1i(U.uKind, 0); gl.uniform1f(U.uFibres, 0); gl.uniform1f(U.uStripes, 0);
      gl.vertexAttrib4f(scene.a("aUv"), 0, 0, 0, 0);
      const lit = rgb(L.bone), shade = rgb(L.boneShade), quiet = (c) => c.map((v, i) => v + (bg[i] - v) * 0.55);
      // the cutaway's windows show muscle, not bone
      if (anatomy && mode !== "cut") for (const pc of pieces) for (const side of pc.pair ? ["R", "L"] : ["R"]) {
        if (sc.drawSegs && !sc.drawSegs.has(pc.seg + side) && !(!pc.pair && anySide(sc.drawSegs, pc.seg))) continue;
        if (sc.drawPiece && !sc.drawPiece(pc, side)) continue;            // stage 4: pieces a measured bone replaces are left out
        const M = fr.model(pc.seg, side), c = [M[0] * pc.c[0] + M[4] * pc.c[1] + M[8] * pc.c[2] + M[12], M[1] * pc.c[0] + M[5] * pc.c[1] + M[9] * pc.c[2] + M[13], M[2] * pc.c[0] + M[6] * pc.c[1] + M[10] * pc.c[2] + M[14]];
        const q = sc.C.to(c), r = pc.r * sc.fit.scale;
        // a bone outside the region the panel frames is context: lighter, with a lighter outline
        const ghost = !!sc.quietBones || (!!sc.focusSegs && !sc.focusSegs.has(pc.seg + side) && !(!pc.pair && anySide(sc.focusSegs, pc.seg)));
        const pid = ghost ? (pc.part === "hand" ? (side === "R" ? 240 : 241) : pc.part === "disc" ? 242 : 128 + (ghostId++ % 110))
          : pc.part === "hand" ? (side === "R" ? 250 : 251) : pc.part === "disc" ? 252 : sc.idCycle ? 1 + (id++ % 126) : id++;
        gl.uniform3fv(U.uLit, ghost ? quiet(lit) : lit); gl.uniform3fv(U.uShade, ghost ? quiet(shade) : shade);
        if (q[0] < -r || q[0] > sc.W + r || q[1] < -r || q[1] > sc.H + r) continue;     // off the panel
        const P = sc.patches[pc.seg + side] || [];
        gl.uniform4fv(U.uPatch, P.length ? P : new Float32Array(4)); gl.uniform1i(U.uPatches, P.length / 4);
        gl.uniformMatrix4fv(U.uModel, false, M); gl.uniform1f(U.uId, pid);
        gl.drawElements(gl.TRIANGLES, pc.count, gl.UNSIGNED_INT, pc.first); drawn++;
      }
      // muscles (and the props, which ride in the same buffer)
      const mm = fr.muscles;
      gl.bindVertexArray(muscleVao); gl.bindBuffer(gl.ARRAY_BUFFER, mvb); gl.bufferData(gl.ARRAY_BUFFER, mm.vb, gl.STREAM_DRAW);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, mm.ib, gl.STREAM_DRAW);
      gl.uniform1i(U.uKind, 1); gl.uniformMatrix4fv(U.uModel, false, ID); gl.uniform1i(U.uPatches, 0);
      const benchShade = !veil && sc.bodyLook && fr.person && fr.person.benchShade;    // stage 7: the contact shadow on the bench
      gl.uniform1i(U.uShades, 0);
      let mid = 0, litN = 0;
      for (const m of mm.list) {
        if (!anatomy && m.role !== "prop") continue;
        if (mode === "cut" && m.role === "help") continue;            // the cutaway: helpers stay under the skin (no scraps at the window's edge)
        if (mode === "cut" && m.role === "bone") continue;            // the cutaway: no bone in the windows
        if (sc.hideProps && m.role === "prop" && m.backdrop) continue;     // stage 4's moving camera: close in, the bench goes; the weight stays
        if (veil) gl.colorMask(false, false, false, false); else gl.colorMask(true, true, true, true);     // the veil's props: depth only
        const fill = m.role === "bone" && sc.lookOverride ? rgb(L.bone) : m.fill ? rgb(m.fill) : m.role === "active" ? mixc(rgb(L.relaxed), rgb(L.contracted), m.c) : m.role === "passive" ? rgb(L.passive) : L.help === "stripes" ? [0, 0, 0] : rgb(L.help);
        if (m.backdrop && sc.benchFade) for (let i = 0; i < 3; i++) fill[i] += (bg[i] - fill[i]) * sc.benchFade;     // fading into the ground as the camera moves in
        if (m.role === "prop" && !m.backdrop && sc.weightFade) {         // the third round: the weight goes grey and part-way into the ground, still visible
          const y = 0.3 * fill[0] + 0.59 * fill[1] + 0.11 * fill[2], f = sc.weightFade;
          for (let i = 0; i < 3; i++) { fill[i] += (y - fill[i]) * 0.85 * f; fill[i] += (bg[i] - fill[i]) * 0.4 * f; }
        }
        gl.uniform3fv(U.uLit, fill); gl.uniform3fv(U.uShade, fill.map((v) => v * L.shade));
        if (benchShade && benchShade.pts.length && m.role === "prop" && m.backdrop) { gl.uniform4fv(U.uShadePts, benchShade.pts); gl.uniform1i(U.uShades, benchShade.pts.length / 4); gl.uniform1f(U.uShadeReach, benchShade.reach); gl.uniform1f(U.uShadeAlpha, benchShade.alpha); }
        else gl.uniform1i(U.uShades, 0);
        gl.uniform1f(U.uStripes, (m.stripes ?? (m.role === "help" && L.help === "stripes")) ? 1 : 0);
        gl.uniform3fv(U.uFibre, rgb(L.fibre)); gl.uniform1f(U.uFibres, R.fibres ? m.fibres : 0);
        gl.uniform1f(U.uFibreAlpha, m.fibreAlpha ?? (m.role === "active" ? 0.3 + 0.35 * m.c : m.role === "help" && L.help === "stripes" ? 0 : 0.35));
        // well under the 250 kept for the hands and discs; with every skeleton bone quiet (stage 4), the ids under 128 are free
        const mId = RL && m.mat ? 243 + (litN++ % 4) : sc.idCycle ? (sc.quietBones ? 1 + (mid++ % 126) : 128 + (mid++ % 118)) : id++;
        gl.uniform1f(U.uId, mId); if (sc.probe && m.role === "prop") sc.probe.props.add(mId);
        gl.uniform1f(U.uRealMuscle, RL && RL.litMuscles && !veil && m.role !== "prop" ? 1 : 0);
        gl.uniform4f(U.uPropMat, RL && m.mat ? 1 : 0, m.mat ? m.mat.metal : 0, m.mat ? m.mat.gloss : 1, 0);
        if (masked) { if (m.role === "prop") gl.disable(gl.STENCIL_TEST); else { gl.enable(gl.STENCIL_TEST); gl.stencilFunc(gl.ALWAYS, 1, 0xff); gl.stencilOp(gl.REPLACE, gl.REPLACE, gl.REPLACE); } }
        gl.uniform1f(U.uBackOn, masked && body && m.role !== "prop" ? 1 : 0);   // stage 3a: only where nearer than the inside of the skin
        gl.drawElements(gl.TRIANGLES, m.count, gl.UNSIGNED_INT, m.first);
      }
      gl.disable(gl.STENCIL_TEST); gl.uniform1f(U.uRealMuscle, 0); gl.uniform4f(U.uPropMat, 0, 0, 1, 0); gl.uniform1f(U.uBackOn, 0);
      gl.colorMask(true, true, true, true);
      // the body's surface, opaque, with its own id
      gl.uniform1i(U.uShades, 0);
      // stage 7 (fr.person, person.mjs): the whole mesh with its skin texture in place of the reduced one, and the head's
      // pieces after it; only where the body is drawn as skin (not the see-through veil)
      const person = !veil && sc.bodyLook && fr.person ? fr.person : null, BB = person && person.body ? person.body : fr.body;
      if (body) {
        gl.bindVertexArray(bodyVao); gl.bindBuffer(gl.ARRAY_BUFFER, bvb); if (bodyVb !== BB.vb) { gl.bufferData(gl.ARRAY_BUFFER, BB.vb, gl.STREAM_DRAW); bodyVb = BB.vb; }
        if (bodyIb !== BB.ib) { gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, bib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, BB.ib, gl.STATIC_DRAW); bodyIb = BB.ib; }
        if (BB.tex) { if (bodyTex !== BB.tex) { gl.bindBuffer(gl.ARRAY_BUFFER, btb); gl.bufferData(gl.ARRAY_BUFFER, BB.tex, gl.STATIC_DRAW); bodyTex = BB.tex; } gl.enableVertexAttribArray(aTex); }
        else { gl.disableVertexAttribArray(aTex); gl.vertexAttrib2f(aTex, 0, 0); }
        useTexture(U, BB.image || null, 1, BB.tint ? rgb(sc.skin).map((v, i) => v / BB.tint[i]) : null);
        // stage 1b: the body's own normal map, where its whole mesh has one (person.mjs, PERSON_BODY_NORMALS)
        if (BB.normals) { gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, textureOf(BB.normals)); gl.activeTexture(gl.TEXTURE3); gl.uniform1f(U.uNrmOn, 1); }
        gl.uniform1i(U.uKind, 2); gl.uniform1f(U.uStripes, 0); gl.uniform1f(U.uFibres, 0);
        const c = rgb(veil ? sc.veil.color : sc.skin); gl.uniform3fv(U.uLit, c); gl.uniform3fv(U.uShade, c); gl.uniform1f(U.uId, 253);
        gl.uniform1f(U.uCut, mode === "cut" && !veil ? 1 : 0);
        const skinLook = !veil && sc.bodyLook ? sc.bodyLook : null;            // stage 6: { shorts: colour or null }
        gl.uniform1f(U.uSkinLook, skinLook ? 1 : 0); gl.uniform1f(U.uShorts, skinLook && skinLook.shorts ? 1 : 0);
        gl.uniform3fv(U.uShortsCol, rgb(skinLook && skinLook.shorts ? skinLook.shorts : "#000000")); gl.uniform3fv(U.uRim, rgb(L.ink)); gl.uniform1f(U.uRimPx, 1.6 * k);
        // the cutaway: the skin wins over a muscle that pokes a little way through it, so muscle shows only in a window
        gl.uniform1f(U.uLead, mode === "cut" && !veil ? CUT_LEAD : 0);
        gl.uniform1f(U.uReal, RL && !veil && person ? 1 : 0); if (RL) gl.uniform1f(U.uSpec, RL.spec);
        if (!masked) gl.drawElements(gl.TRIANGLES, BB.ib.length, gl.UNSIGNED_INT, 0);
        else {
          gl.enable(gl.STENCIL_TEST); gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP);
          gl.stencilFunc(gl.EQUAL, 1, 0xff); gl.uniform1f(U.uClosed, 0); gl.drawElements(gl.TRIANGLES, BB.ib.length, gl.UNSIGNED_INT, 0);
          gl.stencilFunc(gl.NOTEQUAL, 1, 0xff); gl.uniform1f(U.uClosed, 1); gl.drawElements(gl.TRIANGLES, BB.ib.length, gl.UNSIGNED_INT, 0);
          gl.disable(gl.STENCIL_TEST);
        }
        // the head's pieces: lit as the skin is, in their own textures, the body's id (so no ink between them and the
        // skin, only round the head's outline), never cut
        gl.uniform1f(U.uNrmOn, 0);
        if (person) {
          gl.bindVertexArray(pieceVao); gl.uniform1f(U.uCut, 0); gl.uniform1f(U.uClosed, 1); gl.uniform1f(U.uShorts, 0); if (RL) gl.uniform1f(U.uSpec, RL.pieceSpec);
          for (const pc of person.pieces) {
            gl.bindBuffer(gl.ARRAY_BUFFER, pvb); gl.bufferData(gl.ARRAY_BUFFER, pc.vb, gl.STREAM_DRAW);
            gl.bindBuffer(gl.ARRAY_BUFFER, ptb); gl.bufferData(gl.ARRAY_BUFFER, pc.tex, gl.STREAM_DRAW);
            gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, pib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, pc.ib, gl.STREAM_DRAW);
            if (pc.cloth) {                              // step 5's clothes and shoes (finish.mjs): one colour, the sole in a
              // second by the shorts' slot; no scatter, a cloth's dull sheen; cut by the cutaway's window as the skin is
              useTexture(U, null);
              gl.uniform3fv(U.uLit, rgb(pc.cloth.colour || (skinLook && skinLook.shorts) || "#3e4a5e")); gl.uniform1f(U.uShorts, pc.cloth.second ? 1 : 0);
              if (pc.cloth.second) gl.uniform3fv(U.uShortsCol, rgb(pc.cloth.second));
              if (RL) { gl.uniform1f(U.uSss, 0); gl.uniform1f(U.uSpec, RL.clothSpec); }
              const cut = mode === "cut" && !veil; gl.uniform1f(U.uCut, cut ? 1 : 0); gl.uniform1f(U.uLead, cut ? CUT_LEAD : 0);
              // step 6 (sc.clothCut): "clean" cuts the cloth by the window's own contour, with the skin's rim, not by the
              // muscles' outline on screen (whose gaps left a ragged hem); "sheer" keeps the cloth over the window, see-through
              const how = cut ? sc.clothCut : null;
              if (!cut || !masked || how === "clean") { gl.uniform1f(U.uClosed, cut ? 0 : 1); gl.drawElements(gl.TRIANGLES, pc.ib.length, gl.UNSIGNED_INT, 0); }
              else {
                gl.enable(gl.STENCIL_TEST); gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP);
                gl.stencilFunc(gl.EQUAL, 1, 0xff); gl.uniform1f(U.uClosed, 0); gl.drawElements(gl.TRIANGLES, pc.ib.length, gl.UNSIGNED_INT, 0);
                gl.stencilFunc(gl.NOTEQUAL, 1, 0xff); gl.uniform1f(U.uClosed, 1); gl.drawElements(gl.TRIANGLES, pc.ib.length, gl.UNSIGNED_INT, 0);
                if (how === "sheer") {
                  gl.stencilFunc(gl.EQUAL, 1, 0xff); gl.uniform1f(U.uClosed, 0); gl.uniform1f(U.uSheer, SHEER);
                  gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); gl.depthMask(false);
                  gl.drawElements(gl.TRIANGLES, pc.ib.length, gl.UNSIGNED_INT, 0);
                  gl.disable(gl.BLEND); gl.depthMask(true); gl.uniform1f(U.uSheer, 0);
                }
                gl.disable(gl.STENCIL_TEST);
              }
              gl.uniform3fv(U.uLit, c); gl.uniform1f(U.uShorts, 0); gl.uniform1f(U.uCut, 0); gl.uniform1f(U.uLead, 0); gl.uniform1f(U.uClosed, 1);
              if (RL) { gl.uniform1f(U.uSss, RL.sss); gl.uniform1f(U.uSpec, RL.pieceSpec); }
              continue;
            }
            useTexture(U, pc.image, pc.alpha ? (person.soft ? 3 : 2) : 1, pc.tint || null);
            gl.drawElements(gl.TRIANGLES, pc.ib.length, gl.UNSIGNED_INT, 0);
          }
          if (person.soft) {                                 // the soft edge's fringe: blended, no depth written
            gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); gl.depthMask(false);
            for (const pc of person.pieces) {
              if (!pc.alpha) continue;
              gl.bindBuffer(gl.ARRAY_BUFFER, pvb); gl.bufferData(gl.ARRAY_BUFFER, pc.vb, gl.STREAM_DRAW);
              gl.bindBuffer(gl.ARRAY_BUFFER, ptb); gl.bufferData(gl.ARRAY_BUFFER, pc.tex, gl.STREAM_DRAW);
              gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, pib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, pc.ib, gl.STREAM_DRAW);
              useTexture(U, pc.image, 4, pc.tint || null);
              gl.drawElements(gl.TRIANGLES, pc.ib.length, gl.UNSIGNED_INT, 0);
            }
            gl.disable(gl.BLEND); gl.depthMask(true);
          }
        }
        gl.uniform1f(U.uTexOn, 0);
        gl.uniform1f(U.uLead, 0); gl.uniform1f(U.uCut, 0); gl.uniform1f(U.uSkinLook, 0); gl.uniform1f(U.uShorts, 0); gl.uniform1f(U.uClosed, 0); gl.uniform1f(U.uReal, 0);
      }
      return drawn;
    };
    // the outline pass, to the canvas: the picture with its outlines, or the outlines alone
    const outline = (ink, edgesOnly, alpha) => {
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.disable(gl.DEPTH_TEST);
      gl.useProgram(edge.p); gl.bindVertexArray(quadVao);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.col); gl.uniform1i(edge.u.uCol, 0);
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, t.dep); gl.uniform1i(edge.u.uDep, 1);
      gl.uniform1f(edge.u.uR, 1.1 * k); gl.uniform1f(edge.u.uJump, 2.0 * 0.5 / DEPTH);
      gl.uniform1f(edge.u.uBodyJump, sc.bodyLook ? BODY_JUMP * 0.5 / DEPTH : 0);
      gl.uniform3fv(edge.u.uInk, rgb(ink)); gl.uniform3fv(edge.u.uBg, bg); gl.uniform1f(edge.u.uGhost, sc.focusSegs || sc.quietBones ? 1 : 0);
      gl.uniform1f(edge.u.uClear, sc.clear ? 1 : 0); gl.uniform1f(edge.u.uEdgesOnly, edgesOnly ? 1 : 0);
      gl.uniform1f(edge.u.uSkinInk, RL && !edgesOnly ? RL.ink : 1); gl.uniform1f(edge.u.uPropInk, RL && !edgesOnly ? RL.propInk ?? 1 : 1); gl.uniform1f(edge.u.uAO, RL && !edgesOnly && ink === L.ink ? RL.ao : 0); gl.uniform1f(edge.u.uCm, sc.fit.scale * k);
      gl.uniform1f(edge.u.uAOFar, EDGE_AO.far); gl.uniform1f(edge.u.uAOFloor, EDGE_AO.floor);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.bindVertexArray(null);
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = "high"; ctx.globalAlpha = alpha;
      ctx.drawImage(canvas, 0, 0, W, H, 0, 0, out.width, out.height); ctx.globalAlpha = 1;
    };
    // "cut" (stage 5): the working muscles and their bones, and over them the body solid, with windows where the muscles lie
    const drawn = pass(mode !== "solid", mode === "solid" || mode === "cut", false);
    if (sc.probe) { const ids = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, ids); sc.probe.shots.push({ ids, W, H, body: !!fr.body }); }   // the stills: the ids drawn
    outline(L.ink, false, 1);
    if (mode === "ghost") { pass(false, true, true); outline(sc.veil.ink, false, sc.veil.alpha); if ((sc.veil.edge ?? 1) > 0) outline(sc.veil.ink, true, sc.veil.edge ?? 1); }
    return { bones: drawn, muscles: fr.muscles.list.length };
  }

  const debug = gl.getExtension("WEBGL_debug_renderer_info");
  return { render, gpu: debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER) };
}

// ---------------------------------------------------------------- a scene: one exercise, one camera, one panel size
// The working region of some muscles: the bone pieces their ends lie on (a kneecap end counts as the tibia, where the
// patellar ligament inserts), each with the side it is drawn on. [{ piece, seg, side }]
export function regionOf(keys, sides) {
  const out = new Map();
  const add = (piece, side) => { const s = piece.pair ? side : "R"; out.set(BONES3D.indexOf(piece) + s, { piece, seg: piece.seg, side: s }); };
  for (const key of keys) {
    for (const a of attachments(key)) { const r = nearestBone(a.ref[0], a.ref.slice(1)); if (r.piece) for (const side of sides) add(r.piece, side); }
    if (MUSCLES[key].fibres.some((f) => f.some((p) => p[1] === "patella"))) for (const b of BONES3D) if (b.part === "tibia") for (const side of sides) add(b, side);
  }
  return [...out.values()];
}
// opts: { cam, W, H, k (render pixels per CSS pixel),
//   keys (muscles to draw; default every muscle the exercise works),
//   region (muscle keys whose muscles and bones must be in frame, every moment of the rep),
//   pad (px at the sides and top), bottom (px kept clear for the caption),
//   anchor ({ seg, side }: draw everything in that bone's frame, the bone held where it is most upright in the rep),
//   follow ({ seg, side }: slide everything so that bone stays put; nothing turns or scales, so the camera only travels),
//   fitAt (the moments the fit covers; default the whole rep),
//   regionBones (false: frame the region's muscles only, letting their bones run off the edge),
//   onlyRegion (draw only the bones the region's muscles attach to and those between them: one muscle on its own bones, as in an atlas) }
export function prepare(ex, opts) {
  const info = study(ex), W = opts.W, H = opts.H;
  const list = info.muscles.filter((m) => !MUSCLES[m.key].hidden && (!opts.keys || opts.keys.includes(m.key)));
  const F0 = info.F0, F1 = info.F1;
  // the drawn lengths at the two ends of the lift: the stretched length shapes a spindle, the span sets the colour
  const ends = list.map((m) => { const a = drawnLength(F0, m.key, m.side), b = drawnLength(F1, m.key, m.side); return { a, b, L0: Math.max(a, b) }; });
  const pts = patchPoints([...new Set(list.map((m) => m.key))]), patches = {};
  for (const [seg, arr] of Object.entries(pts)) for (const side of ex.sides) {
    if (!list.some((m) => m.side === side)) continue;
    const key = seg + side, have = (patches[key] ||= []);
    for (const p of arr) if (have.length < 64 * 4) have.push(...p);
  }
  for (const k of Object.keys(patches)) patches[k] = new Float32Array(patches[k]);
  // the anchor: T = (the bone at its most upright) x (the bone now)^-1, applied to everything
  let Tref = null; const hold = opts.anchor || opts.follow;
  if (opts.follow) { const M = modelOfF(solve(ex.pose(0)), hold.seg, hold.side); Tref = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, M[12], M[13], M[14], 1]); }
  if (opts.anchor) {
    let best = -2;
    for (let i = 0; i <= 10; i++) { const M = modelOfF(solve(ex.pose(i / 10)), opts.anchor.seg, opts.anchor.side), up = M[5] / Math.hypot(M[4], M[5], M[6]); if (up > best + 1e-6) { best = up; Tref = M; } }
  }
  const frames = new Map();
  const frame = (u) => {
    const key = Math.round(u * 1000); let f = frames.get(key); if (f) return f;
    const F = solve(ex.pose(u)), models = new Map();
    let T = null;
    if (opts.anchor) T = mul4(Tref, rigidInverse(modelOfF(F, hold.seg, hold.side)));
    if (opts.follow) { const M = modelOfF(F, hold.seg, hold.side); T = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, Tref[12] - M[12], Tref[13] - M[13], Tref[14] - M[14], 1]); }
    const model = (seg, side) => { const n = seg + side; let M = models.get(n); if (!M) models.set(n, M = T ? mul4(T, modelOfF(F, seg, side)) : modelOfF(F, seg, side)); return M; };
    // every muscle's triangles in one buffer
    const meshes = list.map((m, i) => ({ m, i, g: muscleMesh(F, m.key, m.side, ends[i].L0) }));
    let nv = 0, ni = 0; for (const { g } of meshes) { nv += g.pos.length / 3; ni += g.idx.length; }
    const vb = new Float32Array(nv * 10), ib = new Uint32Array(ni); let vo = 0, io = 0; const out = [];
    for (const { m, i, g } of meshes) {
      const n = g.pos.length / 3;
      for (let v = 0; v < n; v++) {
        let p = [g.pos[3 * v], g.pos[3 * v + 1], g.pos[3 * v + 2]], q = [g.nrm[3 * v], g.nrm[3 * v + 1], g.nrm[3 * v + 2]];
        if (T) { p = xform(T, p, 1); q = xform(T, q, 0); }
        vb.set([...p, ...q, g.uv[4 * v], g.uv[4 * v + 1], g.uv[4 * v + 2], g.uv[4 * v + 3]], (vo + v) * 10);
      }
      for (let t = 0; t < g.idx.length; t++) ib[io + t] = g.idx[t] + vo;
      const e = ends[i], span = Math.abs(e.b - e.a) || 1, c = Math.max(0, Math.min(1, (e.L0 - g.L) / span));
      const mu = MUSCLES[m.key], fibres = g.sheet ? Math.max(2, (g.strands.length - 1) * 2) : 8;
      out.push({ key: m.key, side: m.side, role: m.role, c, L: g.L, first: io * 4, count: g.idx.length, v0: vo, nv: n, fibres, sheet: g.sheet, name: mu.name });
      vo += n; io += g.idx.length;
    }
    f = { model, muscles: { vb, ib, list: out } }; frames.set(key, f); return f;
  };
  // the fit: the region's extent on screen over the whole rep, scaled to the room left and centred in it
  const pad = opts.pad ?? 12, bottom = opts.bottom ?? 34, region = opts.region || list.map((m) => m.key);
  const bones = opts.regionBones === false ? [] : regionOf(region, ex.sides), sc0 = { frame, bones, region, C: camera(opts.cam) }, box = [1e9, 1e9, -1e9, -1e9];
  for (const u of opts.fitAt || [0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => i / 8)) {
    const b = regionBox(sc0, u); box[0] = Math.min(box[0], b[0]); box[1] = Math.min(box[1], b[1]); box[2] = Math.max(box[2], b[2]); box[3] = Math.max(box[3], b[3]);
  }
  const bw = box[2] - box[0], bh = box[3] - box[1], roomW = W - 2 * pad, roomH = H - pad - bottom, scale = Math.min(roomW / bw, roomH / bh);
  const fitted = { scale, ox: pad + roomW / 2 - (box[0] + box[2]) / 2 * scale, oy: pad + roomH / 2 - (box[1] + box[3]) / 2 * scale, room: [pad, pad, W - pad, H - bottom] };
  const C = camera(opts.cam, fitted.scale, fitted.ox, fitted.oy), V = C.V;
  const view3 = new Float32Array([V[0][0], V[1][0], V[2][0], V[0][1], V[1][1], V[2][1], V[0][2], V[1][2], V[2][2]]);
  const drawSegs = opts.onlyRegion ? new Set(ex.sides.flatMap((side) => [...between(regionOf(region, [side]).map((b) => b.seg))].map((seg) => seg + side))) : null;
  // the region's whole segments are drawn in full; the other bones, when asked (quiet), as context
  const focusSegs = opts.quiet ? new Set(regionOf(region, ex.sides).map((b) => b.seg + b.side).concat(regionOf(region, ex.sides).filter((b) => !b.piece.pair).flatMap((b) => ex.sides.map((s) => b.seg + s)))) : null;
  return { ex, info, W, H, k: opts.k || 2, fit: fitted, C, view3, frame, patches, list, ends, bones, region, drawSegs, focusSegs };
}
const anySide = (set, seg) => [...set].some((k) => k.startsWith(seg) && k.length === seg.length + 1);
// Where the region is on screen at moment u: [x0, y0, x1, y1] in the scene's camera (panel px once fitted)
export function regionBox(sc, u) {
  const fr = sc.frame(u), box = [1e9, 1e9, -1e9, -1e9];
  const grow = (w) => { const q = sc.C.to(w); box[0] = Math.min(box[0], q[0]); box[1] = Math.min(box[1], q[1]); box[2] = Math.max(box[2], q[0]); box[3] = Math.max(box[3], q[1]); };
  for (const b of sc.bones) { const M = fr.model(b.seg, b.side), P = b.piece.pos; for (let v = 0; v < P.length; v += 6) grow(xform(M, [P[v], P[v + 1], P[v + 2]], 1)); }
  for (const m of fr.muscles.list) if (sc.region.includes(m.key)) for (let v = m.v0; v < m.v0 + m.nv; v++) grow([fr.muscles.vb[v * 10], fr.muscles.vb[v * 10 + 1], fr.muscles.vb[v * 10 + 2]]);
  return box;
}
// The close-up's scenes for one exercise at one panel size, shared by the page and check.mjs:
//   A, the working region (every muscle of the main groups and the bones it attaches to), the camera never moving;
//   B, the first main group's muscles alone, bones allowed off the edge;
//   pair, the prime mover on its own bones, in the frame of the bone it starts on, fitted to its two stills.
export function closeupScenes(ex, W, H, k = 2) {
  const info = study(ex), shown = (m) => !MUSCLES[m.key].hidden, keys = (f) => [...new Set(info.muscles.filter((m) => shown(m) && f(m)).map((m) => m.key))];
  const prime = info.muscles.filter((m) => m.group === ex.muscles.main[0] && shown(m) && m.side === "R").sort((a, b) => a.change - b.change)[0];
  const working = keys((m) => m.role === "active"), group = keys((m) => m.group === prime.group);
  const originSeg = attachments(prime.key).find((a) => a.end === "origin").ref[0], base = { cam: ex.closeUp.cam, W, H, k, quiet: true };
  return { info, prime, working, group, originSeg,
    A: prepare(ex, { ...base, region: working }),
    B: prepare(ex, { ...base, region: group, regionBones: false }),
    pair: prepare(ex, { ...base, keys: [prime.key], region: [prime.key], anchor: { seg: originSeg, side: "R" }, fitAt: [0, 1], onlyRegion: true, quiet: false }) };
}
// The skeleton's tree (engine.mjs's solve sets each segment from its parent), and the segments that join a set of them
const PARENT = { lumbar: "pelvis", thorax: "lumbar", neck: "thorax", head: "neck", clavicle: "thorax", scapula: "clavicle", humerus: "scapula", forearm: "humerus", hand: "forearm", femur: "pelvis", tibia: "femur", foot: "tibia" };
function between(segs) {
  const up = (s) => { const out = [s]; while (PARENT[out[out.length - 1]]) out.push(PARENT[out[out.length - 1]]); return out; };
  const chains = [...new Set(segs)].map(up), common = chains[0].find((s) => chains.every((c) => c.includes(s)));
  return new Set(chains.flatMap((c) => c.slice(0, c.indexOf(common) + 1)));
}
// column-major 4x4 helpers
const mul4 = (A, B) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += A[k * 4 + r] * B[c * 4 + k]; o[c * 4 + r] = s; } return o; };
const rigidInverse = (M) => {                  // a rotation (or a mirrored one) and a shift: the inverse is the transpose and the shift undone
  const o = new Float32Array(16);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) o[c * 4 + r] = M[r * 4 + c];
  for (let r = 0; r < 3; r++) o[12 + r] = -(o[r] * M[12] + o[4 + r] * M[13] + o[8 + r] * M[14]);
  o[15] = 1; return o;
};
const xform = (M, p, w) => [0, 1, 2].map((r) => M[r] * p[0] + M[4 + r] * p[1] + M[8 + r] * p[2] + w * M[12 + r]);
// A segment's neutral-to-world matrix in frame F (column-major mat4); the left side's mirror is in it
export function modelOfF(F, seg, side) {
  const o = at(F, [seg, 0, 0, 0], side), x = at(F, [seg, 1, 0, 0], side), y = at(F, [seg, 0, 1, 0], side), z = at(F, [seg, 0, 0, 1], side);
  return new Float32Array([x[0] - o[0], x[1] - o[1], x[2] - o[2], 0, y[0] - o[0], y[1] - o[1], y[2] - o[2], 0, z[0] - o[0], z[1] - o[1], z[2] - o[2], 0, o[0], o[1], o[2], 1]);
}
