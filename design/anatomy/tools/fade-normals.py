# The scan man's bent shoulder (options O4/O6, tools/keep-shoulder.mjs): his normal map faded flat where A's shape now lies.
# Fade the scan man's normal map (his sculpt's definition) to flat where r says (r per whole-mesh vertex, 1 = flat):
# the region whose shape now comes from the default body, where his sculpt's grooves no longer lie on the surface.
#   python3 -P fade-normals.py <uv.json> <r.json> <in skin-normals.jpg> <out jpg>   (numpy, Pillow; uv.json from dumpuv.mjs)
import sys, json
import numpy as np
from PIL import Image
uvj, rj, src, dst = sys.argv[1:5]
U = json.load(open(uvj)); r = np.array(json.load(open(rj))["whole"], np.float64)
uv = np.array(U["uv"]).reshape(-1, 2); ib = np.array(U["ib"]).reshape(-1, 3); corner = np.array(U["corner"])
im = Image.open(src).convert("RGB"); W, H = im.size; A = np.asarray(im).astype(np.float64)
acc = np.zeros((H, W)); cnt = np.zeros((H, W))
rc = r[corner]
for t in ib:
    if rc[t].max() <= 0.002: continue
    p = uv[t] * [W, H]; p[:, 1] = H - p[:, 1]          # texture v up -> image row down
    x0, y0 = np.floor(p.min(0)).astype(int) - 1; x1, y1 = np.ceil(p.max(0)).astype(int) + 1
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
    ys, xs = np.mgrid[y0:y1 + 1, x0:x1 + 1]; P = np.stack([xs + 0.5, ys + 0.5], -1)
    a, b, c = p; v0, v1 = b - a, c - a; d = v0[0] * v1[1] - v0[1] * v1[0]
    if abs(d) < 1e-12: continue
    q = P - a; l1 = (q[..., 0] * v1[1] - q[..., 1] * v1[0]) / d; l2 = (v0[0] * q[..., 1] - v0[1] * q[..., 0]) / d; l0 = 1 - l1 - l2
    e = -1.5 / max(abs(d) ** 0.5, 1)                    # a pixel's margin, so seams are covered
    inside = (l0 >= e) & (l1 >= e) & (l2 >= e)
    val = l0 * rc[t[0]] + l1 * rc[t[1]] + l2 * rc[t[2]]
    acc[ys[inside], xs[inside]] = np.maximum(acc[ys[inside], xs[inside]], np.clip(val[inside], 0, 1))
n = A / 255 * 2 - 1; flat = np.array([0, 0, 1.0])
f = acc[..., None]; n = n * (1 - f) + flat * f; n /= np.linalg.norm(n, axis=-1, keepdims=True)
out = ((n + 1) / 2 * 255).round().clip(0, 255).astype(np.uint8)
Image.fromarray(out, "RGB").save(dst, quality=90, subsampling=0, optimize=True)
print("faded texels", int((acc > 0.01).sum()), "of", W * H, "fully", int((acc > 0.99).sum()))
