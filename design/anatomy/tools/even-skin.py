# Stage 7, round two. python3 -I design/anatomy/tools/even-skin.py <MakeHuman skin.png> design/anatomy/person/skin-even.jpg 24
# (person/skin-even.jpg: young_caucasian_male's young_lightskinned_male_diffuse.png, sigma 24) : even a skin texture's broad tone from its own data. The
# texture's low-frequency colour (a masked Gaussian blur of the skin pixels) is divided out and replaced by the skin's
# overall mean, so the fine detail (pores, hair, nipples, lips, creases) keeps its contrast relative to its surroundings
# while the broad differences (pale trunk, dark arms, red knees) go. Prints how uneven the input and output are.
import sys, site; sys.path.append(site.getusersitepackages())   # numpy from the user's site, which -I leaves out
import numpy as np
from PIL import Image, ImageFilter
src, out, sigma = sys.argv[1], sys.argv[2], float(sys.argv[3])
im = Image.open(src).convert("RGB").resize((1024, 1024), Image.LANCZOS)
a = np.asarray(im).astype(np.float64) / 255
lum = a.mean(axis=2)
# the skin: everything but the mouth's lining and tongue (strongly red islands, kept as they are); the background is a
# flat skin colour, so it takes part in the mean but changes nothing
mask = ((lum > 0.08) & (a[..., 0] < 1.6 * a[..., 1])).astype(np.float64)
K = np.exp(-0.5 * (np.arange(-int(3 * sigma), int(3 * sigma) + 1) / sigma) ** 2); K /= K.sum()
def blur(x):                                                   # separable Gaussian, zero outside the image
    x = np.apply_along_axis(lambda r: np.convolve(r, K, mode="same"), 1, x)
    return np.apply_along_axis(lambda c: np.convolve(c, K, mode="same"), 0, x)
w = blur(mask); w[w < 1e-4] = 1e-4
low = np.stack([blur(a[..., c] * mask) / w for c in range(3)], axis=2)
m = mask > 0.5
mean = np.array([a[..., c][m].mean() for c in range(3)])
even = a * (mean / np.maximum(low, 1e-3))
even = np.where(m[..., None], even, a)                         # background untouched
even = np.clip(even, 0, 1)
def spread(x):                                                 # the broad tone's spread: std of the blurred skin, luminance and red/green
    lo = np.stack([blur(x[..., c] * mask) / w for c in range(3)], axis=2)[m]
    return lo.mean(axis=1).std(), (lo[:, 0] / np.maximum(lo[:, 1], 1e-3)).std()
print("%s: broad luminance spread %.3f, red/green spread %.3f -> %.3f, %.3f" % (src.split("/")[-1], *spread(a), *spread(even)))
Image.fromarray((even * 255 + 0.5).astype(np.uint8)).save(out, quality=80)
