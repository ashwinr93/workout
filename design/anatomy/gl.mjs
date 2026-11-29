// The close-up drawn with WebGL 2: the bone meshes, the muscles as spindles and sheets (mesh.mjs), attachment patches
// painted on the bones, two-tone shading and a dark outline. Hand-written, no library: one shared context renders each
// panel offscreen and copies it into that panel's own 2D canvas.
//
// Outlines come from a second pass over the picture: every object writes an id with its colour, and a pixel whose
// neighbour is a different object (or the same one much further back) behind it is drawn in ink.
// The camera and the fit are engine.mjs's, so the close-up frames the same muscles the SVG options do.
import { BONES3D, muscleMesh, patchPoints, drawnLength } from "./mesh.mjs";
import { MUSCLES } from "./muscles.mjs";
import { solve, camera, fit, study, at } from "./engine.mjs";

// ---------------------------------------------------------------- looks
// light: a plate on paper; dark: the app's colours (main muscles green, helping ones striped like the muscle map).
// Patches: origin blue, insertion amber, in both, clear of the muscle map's green.
export const LOOKS = {
  light: { bg: "#f4eee3", ink: "#3b342a", bone: "#fbf7ef", boneShade: "#ddd0b9", relaxed: "#dc9a88", contracted: "#a3301f", passive: "#e2b4a5",
    help: "#ecd2c6", tendon: "#f4ecdc", tendonShade: "#d8cab0", fibre: "#5e180f", origin: "#2f6fd6", insertion: "#d48a00", shade: 0.84 },
  dark: { bg: "#0d1015", ink: "#030405", bone: "#69717e", boneShade: "#4c535f", relaxed: "#1c8a5f", contracted: "#3ddc97", passive: "#27755a",
    help: "stripes", stripeA: "#3ddc97", stripeB: "#4b5260", tendon: "#b7c0cc", tendonShade: "#8b94a1", fibre: "#0a5035", origin: "#6aa8ff", insertion: "#ffb547", shade: 0.74 },
};
// registers: schematic is flat colour, no fibre lines; plate shades in two tones and draws the fibres
export const REGISTERS = { schematic: { twoTone: 0, fibres: 0 }, plate: { twoTone: 1, fibres: 1 } };
const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
const mixc = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);

// ---------------------------------------------------------------- shaders
const SCENE_VS = `#version 300 es
in vec3 aPos; in vec3 aNrm; in vec4 aUv;
uniform mat4 uModel; uniform mat3 uView; uniform vec4 uFit; uniform vec2 uSize;
out vec3 vLocal; out vec3 vN; out vec4 vUv;
void main() {
  vec3 w = (uModel * vec4(aPos, 1.0)).xyz, q = uView * w;
  vec2 s = vec2(uFit.y + q.x * uFit.x, uFit.z - q.y * uFit.x);
  gl_Position = vec4(s.x / uSize.x * 2.0 - 1.0, 1.0 - s.y / uSize.y * 2.0, -q.z / uFit.w, 1.0);
  vLocal = aPos; vN = uView * (mat3(uModel) * aNrm); vUv = aUv;
}`;
const SCENE_FS = `#version 300 es
precision highp float;
in vec3 vLocal; in vec3 vN; in vec4 vUv;
uniform int uKind;                 // 0 bone, 1 muscle
uniform vec3 uLit, uShade, uTendon, uTendonShade, uFibre, uStripeA, uStripeB, uOrigin, uInsertion;
uniform float uTwoTone, uFibres, uFibreAlpha, uStripes, uStripePx, uId, uPatchR;
uniform vec4 uPatch[64]; uniform int uPatches;
out vec4 o;
void main() {
  vec3 n = length(vN) < 1e-4 ? vec3(0.0, 0.0, 1.0) : normalize(vN);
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
  if (uKind == 0) for (int i = 0; i < 64; i++) {
    if (i >= uPatches) break;
    vec4 p = uPatch[i]; float d = distance(vLocal, p.xyz), e = fwidth(d);
    float a = 1.0 - smoothstep(uPatchR - e, uPatchR + e, d);
    c = mix(c, (p.w < 0.5 ? uOrigin : uInsertion) * mix(0.82, 1.0, lit), a);
  }
  if (uKind == 1 && uFibres > 0.0 && !tendon) {             // fibre lines: constant across-coordinate, so they run with the fibres
    float f = vUv.y * uFibres, d = abs(fract(f + 0.5) - 0.5) / max(fwidth(f), 1e-4);
    c = mix(c, uFibre, (1.0 - clamp(d - 0.35, 0.0, 1.0)) * uFibreAlpha);
  }
  o = vec4(c, uId / 255.0);
}`;
const EDGE_VS = `#version 300 es
in vec2 aXy; out vec2 vT;
void main() { vT = aXy * 0.5 + 0.5; gl_Position = vec4(aXy, 0.0, 1.0); }`;
const EDGE_FS = `#version 300 es
precision highp float;
in vec2 vT; uniform sampler2D uCol, uDep; uniform float uR, uJump; uniform vec3 uInk, uBg;
out vec4 o;
void main() {
  vec2 px = 1.0 / vec2(textureSize(uCol, 0));
  vec4 c = texture(uCol, vT); float d = texture(uDep, vT).r;
  if (d >= 1.0) { o = vec4(uBg, 1.0); return; }
  float edge = 0.0;
  for (int i = 0; i < 12; i++) {
    float a = float(i) * 0.5235988;
    vec2 t = vT + vec2(cos(a), sin(a)) * uR * px;
    vec4 c2 = texture(uCol, t); float d2 = texture(uDep, t).r;
    if (d2 > d && (abs(c2.a - c.a) > 0.5 / 255.0 || d2 - d > uJump)) edge = 1.0;
  }
  o = vec4(mix(c.rgb, uInk, edge), 1.0);
}`;

// ---------------------------------------------------------------- the renderer
export function createRenderer() {
  const canvas = document.createElement("canvas");
  const gl = canvas.getContext("webgl2", { antialias: false, alpha: false, preserveDrawingBuffer: false, powerPreference: "low-power" });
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
    const col = tex(gl.RGBA8), dep = tex(gl.DEPTH_COMPONENT24), fb = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, col, 0);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, dep, 0);
    targets.set(key, t = { fb, col, dep }); return t;
  };

  const DEPTH = 300;                                        // cm either side of the world's origin, front to back
  const ID = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);

  // Render one picture of `sc` (from prepare) at lift fraction u into a 2D canvas
  function render(out, sc, u, lookName, registerName) {
    const L = LOOKS[lookName], R = REGISTERS[registerName], k = sc.k, W = Math.round(sc.W * k), H = Math.round(sc.H * k);
    const fr = sc.frame(u), t = target(W, H);
    if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; }
    gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.viewport(0, 0, W, H);
    const bg = rgb(L.bg); gl.clearColor(bg[0], bg[1], bg[2], 0); gl.clearDepth(1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LESS); gl.disable(gl.CULL_FACE);
    gl.useProgram(scene.p); const U = scene.u;
    gl.uniformMatrix3fv(U.uView, false, sc.view3); gl.uniform4f(U.uFit, sc.fit.scale, sc.fit.ox, sc.fit.oy, DEPTH); gl.uniform2f(U.uSize, sc.W, sc.H);
    gl.uniform1f(U.uTwoTone, R.twoTone); gl.uniform1f(U.uPatchR, 1.0);
    gl.uniform3fv(U.uOrigin, rgb(L.origin)); gl.uniform3fv(U.uInsertion, rgb(L.insertion));
    gl.uniform3fv(U.uTendon, rgb(L.tendon)); gl.uniform3fv(U.uTendonShade, rgb(L.tendonShade));
    gl.uniform3fv(U.uStripeA, rgb(L.stripeA || "#000000")); gl.uniform3fv(U.uStripeB, rgb(L.stripeB || "#000000")); gl.uniform1f(U.uStripePx, 5 * Math.SQRT2 * k);
    let id = 1;
    // bones
    gl.bindVertexArray(boneVao); gl.uniform1i(U.uKind, 0); gl.uniform1f(U.uFibres, 0); gl.uniform1f(U.uStripes, 0);
    gl.uniform3fv(U.uLit, rgb(L.bone)); gl.uniform3fv(U.uShade, rgb(L.boneShade));
    gl.vertexAttrib4f(scene.a("aUv"), 0, 0, 0, 0);
    let drawn = 0;
    for (const pc of pieces) for (const side of pc.pair ? ["R", "L"] : ["R"]) {
      const M = fr.model(pc.seg, side), c = [M[0] * pc.c[0] + M[4] * pc.c[1] + M[8] * pc.c[2] + M[12], M[1] * pc.c[0] + M[5] * pc.c[1] + M[9] * pc.c[2] + M[13], M[2] * pc.c[0] + M[6] * pc.c[1] + M[10] * pc.c[2] + M[14]];
      const q = sc.C.to(c), r = pc.r * sc.fit.scale;
      const pid = pc.part === "hand" ? (side === "R" ? 250 : 251) : pc.part === "disc" ? 252 : id++;
      if (q[0] < -r || q[0] > sc.W + r || q[1] < -r || q[1] > sc.H + r) continue;     // off the panel
      const P = sc.patches[pc.seg + side] || [];
      gl.uniform4fv(U.uPatch, P.length ? P : new Float32Array(4)); gl.uniform1i(U.uPatches, P.length / 4);
      gl.uniformMatrix4fv(U.uModel, false, M); gl.uniform1f(U.uId, pid);
      gl.drawElements(gl.TRIANGLES, pc.count, gl.UNSIGNED_INT, pc.first); drawn++;
    }
    // muscles
    const mm = fr.muscles;
    gl.bindVertexArray(muscleVao); gl.bindBuffer(gl.ARRAY_BUFFER, mvb); gl.bufferData(gl.ARRAY_BUFFER, mm.vb, gl.STREAM_DRAW);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, mm.ib, gl.STREAM_DRAW);
    gl.uniform1i(U.uKind, 1); gl.uniformMatrix4fv(U.uModel, false, ID); gl.uniform1i(U.uPatches, 0);
    for (const m of mm.list) {
      const fill = m.role === "active" ? mixc(rgb(L.relaxed), rgb(L.contracted), m.c) : m.role === "passive" ? rgb(L.passive) : L.help === "stripes" ? [0, 0, 0] : rgb(L.help);
      gl.uniform3fv(U.uLit, fill); gl.uniform3fv(U.uShade, fill.map((v) => v * L.shade));
      gl.uniform1f(U.uStripes, m.role === "help" && L.help === "stripes" ? 1 : 0);
      gl.uniform3fv(U.uFibre, rgb(L.fibre)); gl.uniform1f(U.uFibres, R.fibres ? m.fibres : 0);
      gl.uniform1f(U.uFibreAlpha, m.role === "active" ? 0.3 + 0.35 * m.c : m.role === "help" && L.help === "stripes" ? 0 : 0.35);
      gl.uniform1f(U.uId, id++);                           // well under the 250 kept for the hands and discs
      gl.drawElements(gl.TRIANGLES, m.count, gl.UNSIGNED_INT, m.first);
    }
    // outline pass, to the canvas
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.disable(gl.DEPTH_TEST);
    gl.useProgram(edge.p); gl.bindVertexArray(quadVao);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.col); gl.uniform1i(edge.u.uCol, 0);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, t.dep); gl.uniform1i(edge.u.uDep, 1);
    gl.uniform1f(edge.u.uR, 1.1 * k); gl.uniform1f(edge.u.uJump, 2.0 * 0.5 / DEPTH);
    gl.uniform3fv(edge.u.uInk, rgb(L.ink)); gl.uniform3fv(edge.u.uBg, bg);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.bindVertexArray(null);
    const ctx = out.getContext("2d");
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = "high";
    ctx.drawImage(canvas, 0, 0, W, H, 0, 0, out.width, out.height);
    return { bones: drawn, muscles: mm.list.length };
  }

  const debug = gl.getExtension("WEBGL_debug_renderer_info");
  return { render, gpu: debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER) };
}

// ---------------------------------------------------------------- a scene: one exercise, one camera, one panel size
// opts: { cam, focus, zoom, pad, fit (a ready { scale, ox, oy } instead), keys (muscles to draw; default every muscle the exercise works), W, H, k (render pixels per CSS pixel) }
export function prepare(ex, opts) {
  const info = study(ex), W = opts.W, H = opts.H;
  const fitted = opts.fit || fit(ex, opts.cam, W, H, { focus: opts.focus, pad: opts.pad ?? 14, zoom: opts.zoom ?? 1 });
  const C = camera(opts.cam, fitted.scale, fitted.ox, fitted.oy), V = C.V;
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
  const frames = new Map();
  const frame = (u) => {
    const key = Math.round(u * 1000); let f = frames.get(key); if (f) return f;
    const F = solve(ex.pose(u)), models = new Map();
    const model = (seg, side) => { const n = seg + side; let M = models.get(n); if (!M) models.set(n, M = modelOfF(F, seg, side)); return M; };
    // every muscle's triangles in one buffer
    const meshes = list.map((m, i) => ({ m, i, g: muscleMesh(F, m.key, m.side, ends[i].L0) }));
    let nv = 0, ni = 0; for (const { g } of meshes) { nv += g.pos.length / 3; ni += g.idx.length; }
    const vb = new Float32Array(nv * 10), ib = new Uint32Array(ni); let vo = 0, io = 0; const out = [];
    for (const { m, i, g } of meshes) {
      const n = g.pos.length / 3;
      for (let v = 0; v < n; v++) vb.set([g.pos[3 * v], g.pos[3 * v + 1], g.pos[3 * v + 2], g.nrm[3 * v], g.nrm[3 * v + 1], g.nrm[3 * v + 2], g.uv[4 * v], g.uv[4 * v + 1], g.uv[4 * v + 2], g.uv[4 * v + 3]], (vo + v) * 10);
      for (let t = 0; t < g.idx.length; t++) ib[io + t] = g.idx[t] + vo;
      const e = ends[i], span = Math.abs(e.b - e.a) || 1, c = Math.max(0, Math.min(1, (e.L0 - g.L) / span));
      const mu = MUSCLES[m.key], fibres = g.sheet ? Math.max(2, (g.strands.length - 1) * 2) : 8;
      out.push({ key: m.key, side: m.side, role: m.role, c, L: g.L, first: io * 4, count: g.idx.length, fibres, sheet: g.sheet, name: mu.name });
      vo += n; io += g.idx.length;
    }
    f = { model, muscles: { vb, ib, list: out } }; frames.set(key, f); return f;
  };
  const view3 = new Float32Array([V[0][0], V[1][0], V[2][0], V[0][1], V[1][1], V[2][1], V[0][2], V[1][2], V[2][2]]);
  return { ex, info, W, H, k: opts.k || 2, fit: fitted, C, view3, frame, patches, list, ends };
}
// A segment's neutral-to-world matrix in frame F (column-major mat4); the left side's mirror is in it
function modelOfF(F, seg, side) {
  const o = at(F, [seg, 0, 0, 0], side), x = at(F, [seg, 1, 0, 0], side), y = at(F, [seg, 0, 1, 0], side), z = at(F, [seg, 0, 0, 1], side);
  return new Float32Array([x[0] - o[0], x[1] - o[1], x[2] - o[2], 0, y[0] - o[0], y[1] - o[1], y[2] - o[2], 0, z[0] - o[0], z[1] - o[1], z[2] - o[2], 0, o[0], o[1], o[2], 1]);
}
