# Route B, stage 1b: tools/bake-normals.py's bake turned into the picture the player loads. Each texel's direction is
# blended toward flat (0, 0, 1: no change to our surface) by its weight, averaged down to SIZE (the bake is made at
# twice that, so each texel is the mean of four), padded past each island's edge (so filtering and the smaller mip
# levels never reach the flat background across a seam), and written as RGB = direction * 0.5 + 0.5, JPEG with
# full-resolution colour (4:4:4: the x and y of the direction are in red and green, and halving them blurs the detail).
#   python3 -I tools/normals-image.py <bake .npy> <out .jpg> [size=1024] [quality=90]
import sys, site; sys.path.append(site.getusersitepackages())   # numpy and PIL from the user's site, which -I leaves out
import numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
size = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
quality = int(sys.argv[4]) if len(sys.argv) > 4 else 90
a = np.load(src).astype(np.float64); cov = np.load(src.replace(".npy", "-cov.npy"))
S = a.shape[0]; k = S // size
v = a[..., :3] * a[..., 3:4] + np.array([0, 0, 1.0]) * (1 - a[..., 3:4])
v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
v = v * cov[..., None]
# down to size: the mean of each k x k block of covered texels
vb = v.reshape(size, k, size, k, 3).sum((1, 3)); cb = cov.reshape(size, k, size, k).sum((1, 3)) > 0
vb /= np.maximum(np.linalg.norm(vb, axis=-1, keepdims=True), 1e-9)
# pad: each uncovered texel takes the mean of its covered neighbours, ring by ring
filled = cb.copy(); V = np.where(filled[..., None], vb, 0)
for _ in range(12):
    acc = np.zeros_like(V); n = np.zeros(filled.shape)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0: continue
            acc += np.roll(np.roll(V * filled[..., None], dy, 0), dx, 1); n += np.roll(np.roll(filled, dy, 0), dx, 1)
    new = (~filled) & (n > 0)
    V[new] = acc[new] / n[new][:, None]; filled = filled | new
V[~filled] = [0, 0, 1]
V /= np.maximum(np.linalg.norm(V, axis=-1, keepdims=True), 1e-9)
img = np.clip(np.round((V * 0.5 + 0.5) * 255), 0, 255).astype(np.uint8)
Image.fromarray(img, "RGB").save(out, quality=quality, subsampling=0, optimize=True)
import os
print(out, size, "px,", os.path.getsize(out), "bytes")
