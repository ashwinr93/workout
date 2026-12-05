# Route B, stage 1b (the definition): Blender's man's surface directions baked onto OUR skin's layout, as a normal map
# relative to our surface (tangent space), so his definition shows on the wrapped man (person-body-<shape>.mjs, the
# whole mesh, ~13k points) and keeps working when he bends.
#
# For each texel of our skin's layout: the triangle of ours it lies in, the place on the wrapped mesh (wrap-wrapped.f32,
# our mesh set on his surface in his pose, tools/wrap-man.py) and our smooth normal there; a ray along that normal, both
# ways, finds his level-3 sculpt (wrap-him.f32, the same frame); his smooth normal at the hit is written in our triangle's
# frame: T and B the surface's change along our texture's u and v (the triangle's dP/du and dP/dv, which is exactly what
# gl.mjs gets from screen-space derivatives of position and texture coordinate), made square to our normal N. The
# renderer rebuilds the same frame on the posed mesh and turns the stored direction back, so nothing is stored in world
# directions. Where his surface is not within reach (our head, kept; our feet, kept; the neck's blend into our head),
# the map fades to flat (no change), so the head and feet are drawn as before.
#
# Run (Blender's Python: numpy and mathutils' BVH; no add-ons, no file):
#   Blender -b --factory-startup --disable-autoexec --python tools/bake-normals.py -- <wrap dir> <body dump dir> <out.npy> [size=2048]
# <body dump dir>: body.corner, body.uv, body.ib (u32/f32 raw, dumped from the built person-body module); writes
# <out.npy> (size x size x 4 float32: the direction in the frame, -1..1, and the weight 0..1, image rows top first as
# the skin picture is), <out>-cov.npy (which texels our triangles cover) and <out>.json (numbers).
import sys, os, json, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index("--") + 1:]
wrap, dump, out = a[0], a[1], a[2]
S = int(a[3]) if len(a) > 3 else 2048
REACH = 1.5            # cm either way along our normal to look for his surface
FADE = (0.6, 1.2)      # cm: his surface this far off ours -> the map fades to flat (our kept head and feet)
t0 = time.time(); REC = {"size": S, "reach": REACH, "fade": FADE}
def log(*x): print("[bake %.1fs]" % (time.time() - t0), *x, flush=True)

# ours: the whole mesh's corners, texture coordinates and triangles; the wrapped positions
corner = np.fromfile(os.path.join(dump, "body.corner"), np.uint32).astype(np.int64)
uv = np.fromfile(os.path.join(dump, "body.uv"), np.float32).reshape(-1, 2).astype(np.float64)
ib = np.fromfile(os.path.join(dump, "body.ib"), np.uint32).astype(np.int64).reshape(-1, 3)
NV = int(corner.max()) + 1
X = np.fromfile(os.path.join(wrap, "wrap-wrapped.f32"), np.float32).reshape(-1, 3).astype(np.float64)[:NV]
iv = corner[ib]
def vnormals(P, T):
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P)
    for k in range(3): np.add.at(N, T[:, k], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
NX = vnormals(X, iv)
# each triangle's frame: dP/du, dP/dv
e1, e2 = X[iv[:, 1]] - X[iv[:, 0]], X[iv[:, 2]] - X[iv[:, 0]]
d1, d2 = uv[ib[:, 1]] - uv[ib[:, 0]], uv[ib[:, 2]] - uv[ib[:, 0]]
det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(np.abs(det) < 1e-14, 1e-14, det)
Tt = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]
Bt = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det[:, None]
log("ours: %d vertices, %d triangles" % (NV, len(ib)))

# him: his sculpt in the same frame, his smooth normals
H = np.fromfile(os.path.join(wrap, "wrap-him.f32"), np.float32).reshape(-1, 3).astype(np.float64)
HT = np.fromfile(os.path.join(wrap, "wrap-him.tri.u32"), np.uint32).astype(np.int64).reshape(-1, 3)
NH = vnormals(H, HT)
bvh = BVHTree.FromPolygons(H.tolist(), HT.tolist(), all_triangles=True)
log("him: %d vertices, %d triangles" % (len(H), len(HT)))
W = json.load(open(os.path.join(wrap, "wrap.json")))
lo_y = X[:, 1].min(); yA = lo_y + W["neck_join"]["neck_joint_y"]; yB = lo_y + W["neck_join"]["head_joint_y"]

# rasterise our triangles into the layout (texel centres; v up, so image row = S - 1 - floor(v S))
tri_of = np.full((S, S), -1, np.int64); bary = np.zeros((S, S, 3))
for t in range(len(ib)):
    q = uv[ib[t]] * S
    x0, y0 = np.floor(q.min(0) - 0.5).astype(int); x1, y1 = np.ceil(q.max(0) + 0.5).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, S), min(y1, S)
    if x1 <= x0 or y1 <= y0: continue
    xs, ys = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
    v0, v1 = q[1] - q[0], q[2] - q[0]; dd = v0[0] * v1[1] - v0[1] * v1[0]
    if abs(dd) < 1e-12: continue
    px, py = xs - q[0, 0], ys - q[0, 1]
    b1 = (px * v1[1] - py * v1[0]) / dd; b2 = (v0[0] * py - v0[1] * px) / dd; b0 = 1 - b1 - b2
    m = (b0 >= -1e-9) & (b1 >= -1e-9) & (b2 >= -1e-9)
    if not m.any(): continue
    cx, cy = (xs[m] - 0.5).astype(int), (ys[m] - 0.5).astype(int); r = S - 1 - cy
    tri_of[r, cx] = t; bary[r, cx] = np.stack([b0[m], b1[m], b2[m]], 1)
cov = tri_of >= 0; R_, C_ = np.nonzero(cov); tt = tri_of[R_, C_]; bb = bary[R_, C_]
REC["texels"] = int(cov.sum()); log("rasterised: %d texels (%.1f%%)" % (cov.sum(), 100 * cov.mean()))

P = (X[iv[tt]] * bb[:, :, None]).sum(1)
N = (NX[iv[tt]] * bb[:, :, None]).sum(1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)

# his surface along our normal, both ways; the nearer hit facing our way; failing that, his nearest point
n = len(P); hitP = np.zeros((n, 3)); hitF = np.full(n, -1, np.int64); hitD = np.full(n, np.inf)
for i in range(n):
    p, d = Vector(P[i]), Vector(N[i]); best = None
    for s in (1.0, -1.0):
        loc, nrm, f, dist = bvh.ray_cast(p, d * s, REACH)
        if loc is None or nrm.dot(d) < 0.2: continue
        if best is None or dist < best[2]: best = (loc, f, dist)
    if best is None:
        loc, nrm, f, dist = bvh.find_nearest(p, REACH)
        if loc is not None and nrm.dot(d) >= 0.2: best = (loc, f, dist)
    if best is not None: hitP[i] = best[0]; hitF[i] = best[1]; hitD[i] = best[2]
    if i % 500000 == 0: log("rays %d / %d" % (i, n))
ok = hitF >= 0
REC["hit"] = float(ok.mean()); REC["hit_dist_mean"] = float(hitD[ok].mean()); REC["hit_dist_p99"] = float(np.percentile(hitD[ok], 99))
log("hits: %.2f%%, mean %.3f cm, p99 %.3f cm" % (100 * ok.mean(), hitD[ok].mean(), np.percentile(hitD[ok], 99)))

# his smooth normal at each hit (barycentric in his triangle)
G = np.zeros((n, 3)); G[:, 2] = 0
f = HT[hitF[ok]]; A_, B_, C_h = H[f[:, 0]], H[f[:, 1]], H[f[:, 2]]; p = hitP[ok]
v0, v1, v2 = B_ - A_, C_h - A_, p - A_
d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1); d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
den = np.maximum(d00 * d11 - d01 * d01, 1e-20); bv = (d11 * d20 - d01 * d21) / den; bw = (d00 * d21 - d01 * d20) / den
bv, bw = np.clip(bv, 0, 1), np.clip(bw, 0, 1); bu = np.clip(1 - bv - bw, 0, 1)
nh = NH[f[:, 0]] * bu[:, None] + NH[f[:, 1]] * bv[:, None] + NH[f[:, 2]] * bw[:, None]
nh /= np.maximum(np.linalg.norm(nh, axis=1, keepdims=True), 1e-12)

# into our triangle's frame
T = Tt[tt]; B = Bt[tt]
T1 = T - N * (T * N).sum(1, keepdims=True); T1 /= np.maximum(np.linalg.norm(T1, axis=1, keepdims=True), 1e-12)
hand = np.sign((np.cross(T, B) * N).sum(1)); hand[hand == 0] = 1
B1 = np.cross(N, T1) * hand[:, None]
enc = np.zeros((n, 3)); enc[:, 2] = 1
e = np.stack([(nh * T1[ok]).sum(1), (nh * B1[ok]).sum(1), (nh * N[ok]).sum(1)], 1); enc[ok] = e
REC["handedness"] = {"right": int((hand > 0).sum()), "left": int((hand < 0).sum())}
# the weight: his surface near ours, and not on our head
w = np.zeros(n)
dd = hitD[ok]; w[ok] = 1 - np.clip((dd - FADE[0]) / (FADE[1] - FADE[0]), 0, 1)
if "head" in W.get("kept", ["head"]):      # our head kept (a wrap with his head, "hishead", bakes his face too)
    h = np.clip((P[:, 1] - yA) / max(0.6 * (yB - yA), 1e-6), 0, 1); w *= 1 - h * h * (3 - 2 * h)
if "groin" in W:                         # the groin flattened by the wrap ("flatgroin"): flat there, so his bulge is not drawn back as light
    gr = W["groin"]; r = np.hypot((P[:, 1] - gr["lo_y"] - gr["cy"]) / gr["ry"], P[:, 2] / gr["rz"])
    gm = np.clip((1.15 - r) / 0.35, 0, 1) * np.clip((N[:, 0] + 0.2) / 0.3, 0, 1); w *= 1 - gm * gm * (3 - 2 * gm)
# our feet are kept as ours (and in shoes): flat below the ankle, his from just above it
h = np.clip((P[:, 1] - lo_y - 9) / 3, 0, 1); w *= h * h * (3 - 2 * h)
# our hands kept as ours (tools/keep-hands.py): flat on them, his over the blend into his forearm
if os.path.exists(os.path.join(wrap, "wrap-kept.f32")):
    kf = np.fromfile(os.path.join(wrap, "wrap-kept.f32"), np.float32).astype(np.float64)[:NV]
    w *= 1 - (kf[iv[tt]] * bb).sum(1); REC["kept_hands_flat"] = float((kf[iv[tt]] * bb).sum(1).mean())
REC["weight_mean"] = float(w.mean()); REC["weight_full"] = float((w > 0.99).mean())
REC["tilt_deg_mean"] = float(np.degrees(np.arccos(np.clip(enc[ok][:, 2], -1, 1))).mean())
REC["tilt_deg_p99"] = float(np.percentile(np.degrees(np.arccos(np.clip(enc[ok][:, 2], -1, 1))), 99))
log("weight mean %.3f; tilt from ours mean %.1f deg, p99 %.1f" % (w.mean(), REC["tilt_deg_mean"], REC["tilt_deg_p99"]))
img = np.zeros((S, S, 4), np.float32); img[:, :, 2] = 1
img[R_, C_, :3] = enc; img[R_, C_, 3] = w
np.save(out, img); np.save(out.replace(".npy", "-cov.npy"), cov)

json.dump(REC, open(out.replace(".npy", ".json"), "w"), indent=1)
log("written", out)
