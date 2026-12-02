"""Real muscle and bone surfaces for the two exercises, from BodyParts3D release 3.0 (design/anatomy/bp3d.mjs).

    python3 -I design/anatomy/tools/from-bodyparts3d.py design/anatomy/sources/bodyparts3d design/anatomy/bones.mjs > design/anatomy/bp3d.mjs

Reads, from the release 3.0 archive's "99%" OBJ set (BodyParts3D_3.0_obj_99.zip, unpacked into <dir>/obj, one file per
structure named by its FMA id) and its parts list (<dir>/parts_list_e.txt, id and English name):
  the muscles in MUSCLES below and the bones in GROUPS below.
BodyParts3D, Copyright(C) 2010-2011 The Database Center for Life Science licensed under CC Attribution-Share Alike 2.1 Japan
The reduced meshes this tool writes (bp3d.mjs) are a derivative of BodyParts3D and are shared under the same licence,
CC Attribution-Share Alike 2.1 Japan (https://creativecommons.org/licenses/by-sa/2.1/jp/). Every OBJ's header carries
the credit line above; the generated file carries it too.

What it does:
  1. reads each OBJ (units mm; z up; x below zero is the body's right; y above zero is the back), welds the vertices the
     file repeats (the same position written twice, for split normals: welded, every surface used here is closed), and
     turns the axes into ours (X forward, Y up, Z to the right, cm): ours = (-y, z, -x) / 10
  2. fits each group of BodyParts3D bones to the same bones of this skeleton (bones.mjs, in its neutral pose: both are
     standing in the anatomical position) by a rotation, one scale and a shift: symmetric iterative closest points,
     the worst 10% of pairs left out each round (Horn 1987's closed form for each step). Long bones (LONG) are then
     refitted with the scale along their length only, so a thigh keeps the scanned man's girth and takes this skeleton's
     length; the spine's segments share one fit (SHARED). Each fit is printed
  3. carries each muscle into our skeleton by the fits of the bone groups it touches (comes within TOUCH mm of, in
     the file's own body; a bone it only passes near, as the biceps passes the ribs, would squash it toward that bone's
     fit): every vertex takes a blend of those groups' fits, weighted by how near it lies to each group's bones
     (exp(-(d - nearest) / 1.5 cm)), so a muscle's two ends land on the bones they attach to and the belly follows both
  4. reduces each surface by edge collapses ordered by quadric error (Garland & Heckbert 1997), as tools/from-makehuman.py
     does (each kept vertex is one of the file's own; a collapse that would fold a triangle or open the surface is
     skipped), to about the triangle count in MUSCLES / GROUPS
  5. notes, for each muscle, which of its kept vertices lie within FOOT mm of a bone in the file's own body: where it
     attaches (its footprint). check.mjs holds those vertices to their bones through the rep
  6. writes the reduced bones too (each in its group's fit), for drawing in place of this skeleton's coarser ones

Re-run it if bones.mjs changes (the fits are to its bones).
"""
import base64, heapq, json, math, os, re, struct, sys

src, bones_path = sys.argv[1], sys.argv[2]
# --skin <out.json>: instead of bp3d.mjs, write the muscles that lie under the skin (SKIN below) carried into our skeleton
# by the same fits, for tools/relief.mjs (stage 8: the skin shaped by the muscles under it). Not shipped: an input
SKIN_OUT = sys.argv[sys.argv.index("--skin") + 1] if "--skin" in sys.argv else None
FOOT = 3.0          # mm: a muscle vertex this close to a bone, in the file's own body, is part of its attachment
TOUCH = 10.0        # mm: a muscle is carried only by the bone groups it comes this close to (its own bones, in effect)

# ---------------------------------------------------------------- what is read
# muscle: [FMA id, our key (muscles.mjs), triangles to keep]
MUSCLES = [
    ["FMA38928", "rectfem", 1800], ["FMA38930", "vaslat", 2400], ["FMA38932", "vasmed", 2000], ["FMA38934", "vasint", 1600],
    ["FMA22328", "glutmax", 2400], ["FMA22330", "glutmed", 1600], ["FMA22358", "semiten", 1200], ["FMA22448", "semimem", 1400],
    ["FMA45888", "bifem", 1400], ["FMA22459", "addmag", 2000],
    ["FMA13358", "lat", 3200], ["FMA13381", "rhomboids", 1000], ["FMA13383", "rhomboids", 500], ["FMA33584", "midtrap", 1200],
    ["FMA34684", "reardelt", 1400], ["FMA37686", "bicepsLong", 1200], ["FMA37684", "bicepsShort", 1000], ["FMA38486", "brachioradialis", 1400],
    # batch 1, the couch stretch: the hip flexors it stretches
    ["FMA22322", "iliacus", 1200], ["FMA22342", "psoas", 1400],
    # batch 1, the floor press: the chest and triceps it works, the deltoid's front and middle fibres that help
    # (the pectoralis major's abdominal part, FMA45874, is left out: no measured path reaches below the sixth rib)
    ["FMA34690", "pecClav", 1000], ["FMA79979", "pecStern", 1800],
    ["FMA34680", "frontdelt", 1200], ["FMA34682", "middelt", 1200],
    ["FMA37699", "tricepsLong", 1400], ["FMA37697", "tricepsLat", 1400], ["FMA37695", "tricepsMed", 1000],
]
# bone groups: segment -> [BodyParts3D ids], [our bones.mjs parts on that segment], triangles to keep per bone (0: as is)
RIBS = ["FMA7857", "FMA7882", "FMA7909", "FMA7957", "FMA8066", "FMA8175", "FMA8229", "FMA8283", "FMA8364", "FMA8445", "FMA8531", "FMA8533"]
THORACIC = ["FMA9165", "FMA9187", "FMA9209", "FMA9248", "FMA9922", "FMA9945", "FMA9968", "FMA9991", "FMA10014", "FMA10037", "FMA10059", "FMA10081"]
LUMBAR = ["FMA13072", "FMA13073", "FMA13074", "FMA13075", "FMA13076"]
GROUPS = {
    "pelvis": (["FMA16586", "FMA16587", "FMA16202"], ["hipbone", "sacrum"], 1800),
    "femur": (["FMA24474"], ["femur"], 1800),
    "tibia": (["FMA24477", "FMA24480"], ["tibia", "fibula"], 1000),
    "scapula": (["FMA13395"], ["scapula"], 2600),
    "clavicle": (["FMA13322"], ["clavicle"], 600),
    "humerus": (["FMA23130"], ["humerus"], 1600),
    "forearm": (["FMA23464", "FMA23467"], ["radius", "ulna"], 700),
    "thorax": (RIBS + THORACIC, ["rib%dR" % i for i in range(1, 13)] + ["T%d" % i for i in range(1, 13)], 240),
    "lumbar": (LUMBAR, ["L1", "L2", "L3", "L4", "L5"], 300),
    "neck": (["FMA12525"], ["C7"], 300),
}
# the spine's three segments are fitted together (one vertebra alone, or five, is too little to fit a scale to); the
# sternum is left out of the fit and the drawing (this skeleton's sternum carries the rib cartilages, BodyParts3D's does not)
SHARED = {"spine": ["thorax", "lumbar", "neck"]}
# long bones keep the scanned man's girth: their fit scales along the bone's length only (see fit())
LONG = {"femur", "tibia", "humerus", "forearm", "clavicle"}
PATELLA = "FMA24486"            # no kneecap in bones.mjs: it is carried by the femur's fit and posed as the kneecap
NAMES = {}
with open(os.path.join(src, "parts_list_e.txt"), encoding="utf-8", errors="replace") as f:
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 2: NAMES[p[0].strip('"')] = p[1]
CREDIT = None

def read_obj(id):
    """positions (our axes, cm) and triangles, with the file's repeated vertices welded"""
    global CREDIT
    V, T = [], []
    with open(os.path.join(src, "obj", id + ".obj"), encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("v "): x, y, z = (float(t) for t in line.split()[1:4]); V.append((-y / 10, z / 10, -x / 10))
            elif line.startswith("f "): T.append([int(t.split("/")[0]) - 1 for t in line.split()[1:4]])
            elif line.startswith("# BodyParts3D, Copyright"):
                c = line[2:].strip()
                if CREDIT is None: CREDIT = c
                elif c != CREDIT: raise SystemExit("the credit line differs in " + id)
    key, remap, P = {}, [], []
    for v in V:
        k = tuple(round(c * 1e5) for c in v)
        if k not in key: key[k] = len(P); P.append(list(v))
        remap.append(key[k])
    tris = []
    for t in T:
        q = [remap[i] for i in t]
        if len(set(q)) == 3: tris.append(q)
    return P, tris

# ---------------------------------------------------------------- small vector helpers
def sub(a, b): return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
def addv(a, b): return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
def mulv(a, s): return [a[0] * s, a[1] * s, a[2] * s]
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def norm(a): return math.sqrt(dot(a, a))
def mv(R, v): return [R[0][0] * v[0] + R[0][1] * v[1] + R[0][2] * v[2], R[1][0] * v[0] + R[1][1] * v[1] + R[1][2] * v[2], R[2][0] * v[0] + R[2][1] * v[1] + R[2][2] * v[2]]

class Grid:
    """nearest of a point set, by a uniform grid"""
    def __init__(self, pts, h):
        self.p, self.h, self.c = pts, h, {}
        for i, q in enumerate(pts): self.c.setdefault(self.k(q), []).append(i)
    def k(self, q): return (math.floor(q[0] / self.h), math.floor(q[1] / self.h), math.floor(q[2] / self.h))
    def near(self, q, rmax=12):
        k = self.k(q); best, bd = -1, 1e18
        for r in range(rmax + 1):
            for i in range(-r, r + 1):
                for j in range(-r, r + 1):
                    for l in range(-r, r + 1):
                        if max(abs(i), abs(j), abs(l)) != r: continue
                        for n in self.c.get((k[0] + i, k[1] + j, k[2] + l), ()):
                            d = (self.p[n][0] - q[0]) ** 2 + (self.p[n][1] - q[1]) ** 2 + (self.p[n][2] - q[2]) ** 2
                            if d < bd: bd, best = d, n
            if best >= 0 and math.sqrt(bd) <= r * self.h: break
        return best, math.sqrt(bd)

def sample(P, T, step):
    """points spread over a surface, about one per step x step cm"""
    out = []
    for t in T:
        a, b, c = P[t[0]], P[t[1]], P[t[2]]; area = norm(cross(sub(b, a), sub(c, a))) / 2
        n = max(1, int(round(math.sqrt(area) / step)))
        for i in range(n):
            for j in range(n - i):
                u, v = (i + 1 / 3) / n, (j + 1 / 3) / n
                out.append(addv(a, addv(mulv(sub(b, a), u), mulv(sub(c, a), v))))
    return out

# ---------------------------------------------------------------- the fit: rotation, scale, shift (Horn 1987)
def jacobi4(N):
    A = [r[:] for r in N]; V = [[1.0 if i == j else 0.0 for j in range(4)] for i in range(4)]
    for _ in range(60):
        off = max(abs(A[i][j]) for i in range(4) for j in range(4) if i != j)
        if off < 1e-14: break
        for p in range(4):
            for q in range(p + 1, 4):
                if abs(A[p][q]) < 1e-18: continue
                th = (A[q][q] - A[p][p]) / (2 * A[p][q]); t = (1 if th >= 0 else -1) / (abs(th) + math.sqrt(th * th + 1))
                c = 1 / math.sqrt(t * t + 1); s = t * c
                for k in range(4):
                    akp, akq = A[k][p], A[k][q]; A[k][p] = c * akp - s * akq; A[k][q] = s * akp + c * akq
                for k in range(4):
                    apk, aqk = A[p][k], A[q][k]; A[p][k] = c * apk - s * aqk; A[q][k] = s * apk + c * aqk
                for k in range(4):
                    vkp, vkq = V[k][p], V[k][q]; V[k][p] = c * vkp - s * vkq; V[k][q] = s * vkp + c * vkq
    i = max(range(4), key=lambda i: A[i][i]); return [V[k][i] for k in range(4)]
def similarity(A, B):
    """R, s, t minimising sum |s R a + t - b|^2"""
    n = len(A); ca = mulv([sum(a[k] for a in A) for k in range(3)], 1 / n); cb = mulv([sum(b[k] for b in B) for k in range(3)], 1 / n)
    S = [[0.0] * 3 for _ in range(3)]; ss = 0.0
    for a, b in zip(A, B):
        p, q = sub(a, ca), sub(b, cb); ss += dot(p, p)
        for i in range(3):
            for j in range(3): S[i][j] += p[i] * q[j]
    (xx, xy, xz), (yx, yy, yz), (zx, zy, zz) = S
    N = [[xx + yy + zz, yz - zy, zx - xz, xy - yx], [yz - zy, xx - yy - zz, xy + yx, zx + xz],
         [zx - xz, xy + yx, -xx + yy - zz, yz + zy], [xy - yx, zx + xz, yz + zy, -xx - yy + zz]]
    w, x, y, z = jacobi4(N)
    R = [[w * w + x * x - y * y - z * z, 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), w * w - x * x + y * y - z * z, 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), w * w - x * x - y * y + z * z]]
    s = sum(dot(mv(R, sub(a, ca)), sub(b, cb)) for a, b in zip(A, B)) / ss
    return R, s, sub(cb, mulv(mv(R, ca), s))
def apply(f, p): L, t = f[0], f[1]; return addv(mv(L, p), t)
def affine(R, s, t): return ([[R[i][j] * s for j in range(3)] for i in range(3)], t)
def long_axis(B):
    """the main axis of a point set (power iteration on its covariance)"""
    c = mulv([sum(b[k] for b in B) for k in range(3)], 1 / len(B)); C = [[0.0] * 3 for _ in range(3)]
    for b in B:
        d = sub(b, c)
        for i in range(3):
            for j in range(3): C[i][j] += d[i] * d[j]
    a = [0.3, 1.0, 0.2]
    for _ in range(100): a = mv(C, a); a = mulv(a, 1 / norm(a))
    return a
def pairs_of(f, A, B, gb):
    TA = [apply(f, a) for a in A]; ga = Grid(TA, 0.8); pairs = []
    for i, a in enumerate(TA):
        j, d = gb.near(a, rmax=40); pairs.append((d, A[i], B[j]))
    for j, b in enumerate(B):
        i, d = ga.near(b, rmax=40); pairs.append((d, A[i], b))
    pairs.sort(key=lambda p: p[0]); return pairs[: int(len(pairs) * 0.9)]
def fit(A, B, iters=50, axial=False):
    """A: their points, B: ours. Symmetric closest points, worst 10% dropped each round: first a rotation, one scale
    and a shift; then, with axial, the rotation is kept and the scale is redone along the bone's length only (girth 1)"""
    gb = Grid(B, 0.8); f = affine([[1, 0, 0], [0, 1, 0], [0, 0, 1]], 1.0, sub(mulv([sum(b[k] for b in B) for k in range(3)], 1 / len(B)), mulv([sum(a[k] for a in A) for k in range(3)], 1 / len(A))))
    R = s = None
    for it in range(iters):
        pairs = pairs_of(f, A, B, gb)
        R, s, t = similarity([p[1] for p in pairs], [p[2] for p in pairs]); f2 = affine(R, s, t)
        moved = max(norm(sub(apply(f2, a), apply(f, a))) for a in A[:: max(1, len(A) // 50)]); f = f2
        if moved < 1e-3: break
    lengthwise = s
    if axial:
        ax = long_axis(B)
        for it in range(iters):
            pairs = pairs_of(f, A, B, gb)
            # x = (I + k a a^T) R p + t: k and t by least squares over the pairs
            q = [mv(R, p[1]) for p in pairs]; r = [sub(p[2], qq) for p, qq in zip(pairs, q)]; n = len(q)
            al = [dot(ax, qq) for qq in q]; am = sum(al) / n; rm = mulv([sum(x[k] for x in r) for k in range(3)], 1 / n)
            k = sum((a - am) * dot(ax, sub(x, rm)) for a, x in zip(al, r)) / sum((a - am) ** 2 for a in al)
            t = sub(rm, mulv(ax, k * am))
            L = [[R[i][j] + k * ax[i] * sum(ax[m] * R[m][j] for m in range(3)) for j in range(3)] for i in range(3)]
            f2 = (L, t); moved = max(norm(sub(apply(f2, a), apply(f, a))) for a in A[:: max(1, len(A) // 50)]); f = f2
            lengthwise = 1 + k
            if moved < 1e-3: break
    TA = [apply(f, a) for a in A]; ga = Grid(TA, 0.8)
    d1 = sorted(gb.near(a, rmax=40)[1] for a in TA); d2 = sorted(ga.near(b, rmax=40)[1] for b in B); d = sorted(d1 + d2)
    return f, {"scale": lengthwise, "girth": 1.0 if axial else s, "rms": math.sqrt(sum(x * x for x in d) / len(d)), "p95": d[int(len(d) * 0.95)], "max": d[-1]}

# ---------------------------------------------------------------- our bones (bones.mjs), neutral
txt = open(bones_path, encoding="utf-8").read()
Q = float(re.search(r"export const Q = ([0-9.]+);", txt).group(1))
pieces = json.loads(re.sub(r",\s*\]$", "]", re.search(r"export const PIECES = (\[.*?\]);\n", txt, re.S).group(1).strip()))
raw = base64.b64decode(re.search(r'export const DATA = "([^"]+)"', txt).group(1)); o = 0; OURS = []
for part, seg, pair, corner, nv, nt in pieces:
    vals = struct.unpack_from("<%dH" % (nv * 3), raw, o); o += nv * 6
    idx = struct.unpack_from("<%dH" % (nt * 3), raw, o); o += nt * 6
    P = [[corner[k] + vals[3 * i + k] * Q for k in range(3)] for i in range(nv)]
    OURS.append((part, seg, P, [list(idx[3 * i:3 * i + 3]) for i in range(nt)]))

# ---------------------------------------------------------------- fit each bone group
FITS, REPORT, BONEMESH = {}, {}, {}
for seg, (ids, parts, _) in GROUPS.items():
    BONEMESH[seg] = [(id,) + read_obj(id) for id in ids]
FITGROUPS = [(name, segs) for name, segs in SHARED.items()] + [(seg, [seg]) for seg in GROUPS if not any(seg in v for v in SHARED.values())]
for name, segs in FITGROUPS:
    A, B = [], []
    for seg in segs:
        for id, P, T in BONEMESH[seg]: A += P[:: max(1, len(P) // 1500)]
        for part, s2, P, T in OURS:
            if s2 == seg and part in GROUPS[seg][1]: B += sample(P, T, 0.35)
    if not B: raise SystemExit("no bones.mjs pieces for " + name)
    f, rep = fit(A, B, axial=name in LONG)
    for seg in segs: FITS[seg] = f; REPORT[seg] = rep
    print("fit %-8s scale %.3f along, %.3f across  rms %.2f cm  95%% %.2f cm  max %.2f cm  (%d of theirs, %d of ours)" % (name, rep["scale"], rep["girth"], rep["rms"], rep["p95"], rep["max"], len(A), len(B)), file=sys.stderr)
P, T = read_obj(PATELLA); BONEMESH["patella"] = [(PATELLA, P, T)]; FITS["patella"] = FITS["femur"]

# every bone surface in their body, for distances: a grid of triangles per group
class TriGrid:
    def __init__(self, P, T, h=1.0):
        self.P, self.T, self.h, self.c = P, T, h, {}
        for i, t in enumerate(T):
            lo = [min(P[v][k] for v in t) for k in range(3)]; hi = [max(P[v][k] for v in t) for k in range(3)]
            for a in range(math.floor(lo[0] / h), math.floor(hi[0] / h) + 1):
                for b in range(math.floor(lo[1] / h), math.floor(hi[1] / h) + 1):
                    for c in range(math.floor(lo[2] / h), math.floor(hi[2] / h) + 1): self.c.setdefault((a, b, c), []).append(i)
    def dist(self, p, rmax=6):
        k = [math.floor(p[i] / self.h) for i in range(3)]; best = 1e18
        for r in range(rmax + 1):
            seen = False
            for a in range(-r, r + 1):
                for b in range(-r, r + 1):
                    for c in range(-r, r + 1):
                        if max(abs(a), abs(b), abs(c)) != r: continue
                        for i in self.c.get((k[0] + a, k[1] + b, k[2] + c), ()):
                            t = self.T[i]; best = min(best, tridist(p, self.P[t[0]], self.P[t[1]], self.P[t[2]])); seen = True
            if best <= r * self.h: return best
        return best
def tridist(p, a, b, c):
    ab, ac, ap = sub(b, a), sub(c, a), sub(p, a); d1, d2 = dot(ab, ap), dot(ac, ap)
    if d1 <= 0 and d2 <= 0: return norm(ap)
    bp = sub(p, b); d3, d4 = dot(ab, bp), dot(ac, bp)
    if d3 >= 0 and d4 <= d3: return norm(bp)
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0: return norm(sub(p, addv(a, mulv(ab, d1 / (d1 - d3)))))
    cp = sub(p, c); d5, d6 = dot(ab, cp), dot(ac, cp)
    if d6 >= 0 and d5 <= d6: return norm(cp)
    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0: return norm(sub(p, addv(a, mulv(ac, d2 / (d2 - d6)))))
    va = d3 * d6 - d5 * d4
    if va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0: return norm(sub(p, addv(b, mulv(sub(c, b), (d4 - d3) / ((d4 - d3) + (d5 - d6))))))
    den = 1 / (va + vb + vc); return norm(sub(p, addv(a, addv(mulv(ab, vb * den), mulv(ac, vc * den)))))
SURF, NEAR = {}, {}
for seg, meshes in BONEMESH.items():
    P, T = [], []
    for _, p, t in meshes: base = len(P); P += p; T += [[base + i for i in tt] for tt in t]
    SURF[seg] = TriGrid(P, T); NEAR[seg] = Grid(sample(P, T, 0.4), 1.0)

# ---------------------------------------------------------------- reduce (quadric error edge collapses)
def reduce(P, T, target_tris):
    P = [list(p) for p in P]; T = [list(t) for t in T]
    def normal(t):
        n = cross(sub(P[t[1]], P[t[0]]), sub(P[t[2]], P[t[0]])); l = norm(n)
        return [c / l for c in n] if l > 1e-12 else None
    Qm = [[0.0] * 10 for _ in P]
    for t in T:
        n = normal(t)
        if not n: continue
        d = -dot(n, P[t[0]]); a, b, c = n
        plane = [a * a, a * b, a * c, a * d, b * b, b * c, b * d, c * c, c * d, d * d]
        for v in t:
            for k in range(10): Qm[v][k] += plane[k]
    def err(q, p):
        x, y, z = p
        return q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9]
    alive = [True] * len(T); vf = [set() for _ in P]
    for i, t in enumerate(T):
        for v in t: vf[v].add(i)
    def nbrs(v): return {u for f in vf[v] for u in T[f] if u != v}
    stamp = [0] * len(P); heap = []
    def push(a, b):
        q = [Qm[a][k] + Qm[b][k] for k in range(10)]; ca, cb = err(q, P[a]), err(q, P[b])
        keep, gone, c = (a, b, ca) if ca <= cb else (b, a, cb)
        heapq.heappush(heap, (c, keep, gone, stamp[keep], stamp[gone]))
    for v in range(len(P)):
        for u in nbrs(v):
            if v < u: push(v, u)
    tris = len(T)
    while tris > target_tris and heap:
        c, keep, gone, sk, sg = heapq.heappop(heap)
        if stamp[keep] != sk or stamp[gone] != sg: continue
        shared = vf[keep] & vf[gone]
        if len(nbrs(keep) & nbrs(gone)) != 2 or len(shared) != 2: continue
        ok = True
        for f in vf[gone] - shared:
            t = T[f]; n0 = normal(t); t2 = [keep if v == gone else v for v in t]
            old = P[gone]; P[gone] = P[keep]; n1 = normal(t2); P[gone] = old
            if not n0 or not n1 or dot(n0, n1) < 0.3: ok = False; break
        if not ok: continue
        for f in shared:
            alive[f] = False
            for v in T[f]: vf[v].discard(f)
        for f in vf[gone]: T[f] = [keep if v == gone else v for v in T[f]]; vf[keep].add(f)
        vf[gone] = set(); Qm[keep] = [Qm[keep][k] + Qm[gone][k] for k in range(10)]
        stamp[keep] += 1; stamp[gone] += 1; tris -= 2
        for u in nbrs(keep): push(keep, u)
    keepv = sorted({v for i, t in enumerate(T) if alive[i] for v in t}); nid = {o: n for n, o in enumerate(keepv)}
    return [P[v] for v in keepv], [[nid[v] for v in t] for i, t in enumerate(T) if alive[i]]

def boundary(T):
    e = {}
    for t in T:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): k = (min(a, b), max(a, b)); e[k] = e.get(k, 0) + 1
    return sum(1 for c in e.values() if c == 1), sum(1 for c in e.values() if c > 2)
def volume(P, T): return abs(sum(dot(P[t[0]], cross(P[t[1]], P[t[2]])) for t in T) / 6)

# ---------------------------------------------------------------- muscles: reduce, footprint, carry
SEGS = list(FITS)
BOX = {s: ([min(q[k] for q in NEAR[s].p) for k in range(3)], [max(q[k] for q in NEAR[s].p) for k in range(3)]) for s in SEGS}
def boxdist(b, p): return norm([max(b[0][k] - p[k], 0, p[k] - b[1][k]) for k in range(3)])
def carry(p, segs):
    """their point -> ours: the fits of the bone groups `segs`, blended by nearness"""
    box = sorted((boxdist(BOX[s], p), s) for s in segs); d = {}; dmin = 1e18
    for bd, s in box:
        if bd > dmin + 8: break
        r = NEAR[s].near(p, rmax=min(40, math.ceil(min(dmin + 8, 40))))[1]; d[s] = r; dmin = min(dmin, r)
    d = {s: v for s, v in d.items() if v < 1e6}
    w = {s: math.exp(-(d[s] - dmin) / 1.5) for s in d if d[s] - dmin < 8}; tw = sum(w.values())
    out = [0.0, 0.0, 0.0]
    for s, ws in w.items(): out = addv(out, mulv(apply(FITS[s], p), ws / tw))
    return out
# stage 8: the muscles the skin lies on (right side), whole muscles or their parts as BodyParts3D divides them, each
# reduced to about 3,000 triangles: the shoulder, chest, back, belly, arm, forearm, hip, thigh and leg muscles that
# reach the surface, and the deep ones under them (the first surface a ray from the skin meets is the one it follows)
SKIN = ["FMA34690", "FMA79979", "FMA45874", "FMA13398", "FMA13377", "FMA13336", "FMA34680", "FMA34682", "FMA34684", "FMA33581",
        "FMA33584", "FMA33586", "FMA13408", "FMA32547", "FMA32551", "FMA13358", "FMA13381", "FMA13383", "FMA37686", "FMA37684",
        "FMA37695", "FMA37697", "FMA37699", "FMA37668", "FMA37665", "FMA38486", "FMA38560", "FMA38460", "FMA38463", "FMA38617",
        "FMA38619", "FMA38638", "FMA38495", "FMA38498", "FMA38501", "BP45", "BP47", "FMA37705", "FMA22328", "FMA22330",
        "FMA22425", "FMA22354", "FMA38928", "FMA38930", "FMA38932", "FMA22358", "FMA22448", "FMA45888", "FMA22459", "FMA22456",
        "FMA43883", "FMA22450", "FMA22544", "FMA22548", "FMA22552", "FMA45957", "FMA45960", "FMA22558"]
if SKIN_OUT:
    out = []
    for id in SKIN:
        P, T = read_obj(id); t0 = len(T)
        P, T = reduce(P, T, 3000)
        touch = set()
        for p in P:
            for s in SEGS:
                if SURF[s].dist(p, rmax=2) <= TOUCH / 10: touch.add(s)
        if "femur" in touch: touch.add("patella")
        out.append({"id": id, "name": NAMES.get(id, id), "P": [[round(c, 3) for c in carry(p, touch)] for p in P], "T": T})
        print("skin %s %-45s %6d -> %5d triangles, carried by %s" % (id, NAMES.get(id, id), t0, len(T), sorted(touch)), file=sys.stderr)
    json.dump(out, open(SKIN_OUT, "w"), separators=(",", ":"))
    sys.exit(0)

OUT_M = []
for id, key, target in MUSCLES:
    P, T = read_obj(id); nb, nm = boundary(T)
    v0, t0 = len(P), len(T); vol0 = volume(P, T)
    P, T = reduce(P, T, target); nb2, nm2 = boundary(T)
    foot, touch = {}, set()
    for i, p in enumerate(P):
        for s in SEGS:
            d = SURF[s].dist(p, rmax=2)
            if d <= FOOT / 10: foot.setdefault(s, []).append(i)
            if d <= TOUCH / 10: touch.add(s)
    if "femur" in touch: touch.add("patella")
    Pc = [carry(p, touch) for p in P]
    print("%s %-30s %-15s %6d -> %5d triangles, open edges %d -> %d, volume %.0f -> %.0f cm3 (theirs) -> %.0f (ours); footprint %s; carried by %s" % (
        id, NAMES.get(id, "?"), key, t0, len(T), nb, nb2, vol0, volume(P, T), volume(Pc, T), {s: len(v) for s, v in foot.items()}, sorted(touch)), file=sys.stderr)
    OUT_M.append({"id": id, "name": NAMES.get(id, id), "key": key, "P": Pc, "T": T, "foot": foot, "from": [v0, t0]})

OUT_B = []
for seg, meshes in BONEMESH.items():
    target = GROUPS[seg][2] if seg in GROUPS else 0
    for id, P, T in meshes:
        t0 = len(T)
        if target and len(T) > target: P, T = reduce(P, T, target)
        OUT_B.append({"id": id, "name": NAMES.get(id, id), "seg": seg, "P": [apply(FITS[seg], p) for p in P], "T": T, "from": t0})

# ---------------------------------------------------------------- write
# Packed for gzip: positions in 0.01 cm steps from the piece's corner, each coordinate as its change from the previous
# vertex's; each triangle corner as how far below the highest vertex used so far (+1) it is; both zigzag-coded (0, -1, 1,
# -2 ... to 0, 1, 2, 3 ...) into uint16. The whole array is then written low bytes first, then high bytes, which
# gzip packs far better (366 KB gzipped as plain uint16 in base64, about 258 KB this way; the numbers are the same).
words = []
zz = lambda d: ((d << 1) ^ (d >> 31)) & 0xFFFF
def pack(P, T):
    lo = [math.floor(min(p[k] for p in P) * 100) / 100 for k in range(3)]
    prev = [0, 0, 0]
    for p in P:
        for k in range(3):
            q = round((p[k] - lo[k]) / 0.01); assert 0 <= q < 65536; words.append(zz(q - prev[k])); prev[k] = q
    hw = 0
    for t in T:
        for v in t: words.append(zz(hw - v)); hw = max(hw, v + 1)
    return [round(c, 2) for c in lo]
mus, bon = [], []
for m in OUT_M: mus.append([m["id"], m["name"], m["key"], pack(m["P"], m["T"]), len(m["P"]), len(m["T"]), {s: v for s, v in sorted(m["foot"].items())}])
for b in OUT_B: bon.append([b["id"], b["name"], b["seg"], pack(b["P"], b["T"]), len(b["P"]), len(b["T"])])
blob = bytes(w & 255 for w in words) + bytes(w >> 8 for w in words)
fits = {s: {"scale": round(REPORT[s]["scale"], 4), "girth": round(REPORT[s]["girth"], 4), "rms": round(REPORT[s]["rms"], 3), "p95": round(REPORT[s]["p95"], 3), "max": round(REPORT[s]["max"], 3)} for s, f in FITS.items() if s in REPORT}
print("// GENERATED by tools/from-bodyparts3d.py from BodyParts3D release 3.0 (the archive's \"99%\" OBJ set). Do not edit: re-run the tool.")
print("// " + (CREDIT or "BodyParts3D, Copyright(C) 2010-2011 The Database Center for Life Science licensed under CC Attribution-Share Alike 2.1 Japan."))
print("// https://creativecommons.org/licenses/by-sa/2.1/jp/ . The reduced meshes in this file are a derivative of BodyParts3D and are")
print("// shared under the same licence, CC Attribution-Share Alike 2.1 Japan. (DBCLS's licence page has said CC BY 4.0 since 2025-02-27;")
print("// the files themselves say share-alike, so this file does too.)")
print("// Changes made here: repeated vertices welded; axes turned into the skeleton's (X forward, Y up, Z right, cm); each bone group")
print("// fitted to the same bones of bones.mjs by a rotation, a scale and a shift, and each muscle carried by the fits of the bones near")
print("// it; every surface reduced by quadric-error edge collapses; positions rounded to 0.1 mm. Right side; the left mirrors Z.")
print("// MUSCLES: [FMA id, name, muscles.mjs key, corner (cm), vertices, triangles, footprint: { segment: [vertex indices within %g mm of" % FOOT)
print("// that segment's bones in BodyParts3D's own body] }]. BONES: [FMA id, name, segment, corner, vertices, triangles]. DATA, base64,")
print("// muscles then bones, piece by piece: vertices (3 numbers each), then triangles (3 each), as uint16 words written low bytes")
print("// first, then high bytes. A vertex's numbers are the zigzag-coded change from the previous vertex's, in 0.01 cm steps from")
print("// the corner; a triangle corner's is the zigzag-coded distance below the highest vertex used so far, plus one (surface.mjs).")
print("// FITS: each bone group's fit to bones.mjs: its scale along and across the bone (long bones keep their girth: 1) and the")
print("// distances left between the two surfaces (cm).")
print("export const Q = 0.01;")
print("export const FITS = " + json.dumps(fits, separators=(",", ":")) + ";")
print("export const MUSCLES = [\n" + ",\n".join("  " + json.dumps(m, separators=(",", ":")) for m in mus) + "\n];")
print("export const BONES = [\n" + ",\n".join("  " + json.dumps(b, separators=(",", ":")) for b in bon) + "\n];")
print('export const DATA = "' + base64.b64encode(blob).decode() + '";')
print("%d muscle triangles, %d bone triangles, %d bytes of data" % (sum(len(m["T"]) for m in OUT_M), sum(len(b["T"]) for b in OUT_B), len(blob)), file=sys.stderr)
