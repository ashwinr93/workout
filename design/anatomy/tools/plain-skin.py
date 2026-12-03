# Route B, stage 2 (options/scan-look.html): the plain skin. One tone over the whole body (the skin picture's own mean
# colour over its skin pixels, as tools/even-skin.py measures it: so the player's tint lands on exactly the same tone),
# except the head, which keeps the evened picture (its lips, brows' shadow, eyelids and ears; a face in one flat tone
# reads as a mannequin). The head is where the body mesh's triangles lean on the "head" influence (person-body module,
# MakeHuman's own weights), drawn into the skin's layout and feathered over a few texels down the neck.
#   python3 -I design/anatomy/tools/plain-skin.py <person-body module> <evened skin .jpg> <out .jpg>
#   (person/skin-plain.jpg: person-body-fittedLean.mjs, person/skin-even.jpg)
import sys, site, json, base64; sys.path.append(site.getusersitepackages())   # numpy and PIL from the user's site, which -I leaves out
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
mod, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(mod).read(); key = "export const PERSON_BODY = "; i = s.index(key) + len(key); D = json.loads(s[i:s.index("\n", i)].rstrip(";"))
B = D["body"]; u16 = lambda k: np.frombuffer(base64.b64decode(B[k]), np.uint16)
uv = u16("uv").astype(np.float64).reshape(-1, 2) / 65535; corner = u16("corner").astype(np.int64); ib = u16("idx").astype(np.int64).reshape(-1, 3)
inf = np.frombuffer(base64.b64decode(B["inf"]), np.uint8).reshape(-1, 4); wt = np.frombuffer(base64.b64decode(B["wt"]), np.uint8).reshape(-1, 4).astype(np.float64) / 255
head = D["influences"].index("head")
hw = (wt * (inf == head)).sum(1)                        # each vertex's weight on the head
im = Image.open(src).convert("RGB"); S = im.size[0]
mask = Image.new("L", (S, S), 0); dr = ImageDraw.Draw(mask)
for t in ib:
    w = hw[corner[t]].mean()
    if w <= 0: continue
    pts = [(uv[c, 0] * S, (1 - uv[c, 1]) * S) for c in t]   # v up: row = (1 - v) S, as tools/bake-normals.py
    dr.polygon(pts, fill=int(round(255 * min(1.0, w))))
mask = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
a = np.asarray(im).astype(np.float64) / 255; m = np.asarray(mask).astype(np.float64)[..., None] / 255
lum = a.mean(axis=2); skin = (lum > 0.08) & (a[..., 0] < 1.6 * a[..., 1])     # tools/even-skin.py's skin pixels
mean = np.array([a[..., c][skin].mean() for c in range(3)])
plain = a * m + mean * (1 - m)
Image.fromarray((np.clip(plain, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out, quality=85)
print("%s: head %.1f%% of the layout, mean %s" % (out.split("/")[-1], 100 * float(m.mean()), np.round(mean * 255).astype(int).tolist()))
