# Route B, stage 1 (design/muscle-visuals.md, "Blender's man, route B"): our MakeHuman mesh moved onto the surface of
# Blender's scan-based man, written as one MakeHuman target, so the build (options/build-frame.sh) carries the rest over:
# the same vertices in the same order, so the skin picture, the bone weights, hair, brows, lashes, eyes, shorts and
# shoes stay ours; MakeHuman's joints (means of helper vertices) move with the wrap, so they sit inside his limbs.
# Run inside Blender only (its Python has numpy and a BVH tree); no .blend is opened:
#   Blender -b --factory-startup --disable-autoexec --python design/anatomy/tools/wrap-man.py -- \
#       <mh json from tools/wrap-prep.py> <blender export dir> <out dir> [level=3] [kept parts: "feet", "hands,feet" or ""]
#       [options, comma-separated: "hishead" (stage 2's head (a): the head wrapped too, onto his skull and face, our face's
#       parts held to his by landmarks: the fronts of the eyes, nose tip, chin, brow, crown, back and sides of the head),
#       "flatgroin" (stage 2: the groin's bulge and the creases beside it smoothed into one even surface, as the shorts,
#       painted on the skin, would span it), "groinlift=<cm>" (stage 3a, the previews: the crotch raised that much in the
#       rest pose, after the joints are placed, so they stay where they are; options/scan-previews.html), "shoulderlift=<cm>"
#       (stage 3a: the shoulder corners and the arms raised that much, fading to nothing at the neck, the armpit and the
#       chest; the arm's joints rise with them; options/scan-shoulders.html), "shoulderneck=<share>" (with shoulderlift: the share
#       of the lift kept next to the neck, rising to all of it at the shoulder joint; 1, F, by default; options/scan-neck.html),
#       "backstraight=<blades>/<neck>/<head>" (his upper back straightened: the skin over the shoulder blades eased forward,
#       the neck's base and the head back, by those cm; option B of options/scan-back.html)]
# Stage 1 was built with level 3 and "feet": wrapped, the toes caught on his neighbouring toes and folded (his toes and
# ours lie differently and nearest points cross from one to the next); his hands wrap cleanly
# Writes <out dir>/blenderman-wrap.target (MakeHuman's axes, decimetres: "vertex dx dy dz") and wrap-*.f32 / wrap.json
# (the posed, wrapped and rest meshes and the numbers) for the record.
#
# How (each step from data; nothing placed by hand):
#  1. ours: base.obj with the present body's mix (tools/wrap-prep.py), our axes, cm
#  2. him: his sculpt at <level>, in our axes, standing on our ground, his middle on ours from side to side and front to
#     back, scaled so that with our head on his neck he is as tall as ours (the neck's narrowest height matched)
#  3. our arms and legs posed to his with MakeHuman's own skeleton and weights: each limb part turned about its joint to
#     fit his surface (rigid, parent before child)
#  4. landmarks found by shape on both (navel, nipples, kneecaps, fingertips; heels and toes when the feet are wrapped)
#     and held together; at the end each is set exactly on its own
#  5. the rest slides onto his surface: our points move by a smooth field (each point's move close to its neighbours'),
#     pulled toward his nearest surface both ways (ours to his and his to ours, so hollows fill and nothing bridges),
#     stiff first and looser each round; then each point is set on his surface
#  6. our head kept: above MakeHuman's neck joint the move fades to one rigid shift (the head's own weight and height
#     decide how much), so the head and face are ours, carried on his neck
#  7. the pose undone with the same skinning; every helper vertex (the joints, the tights, hair, eyes) follows the body
#     around it by a local affine fit, so the joints keep their place inside the limb
import bpy, sys, json, os, time
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
prep_path, exp, out = argv[0], argv[1], argv[2]
level = int(argv[3]) if len(argv) > 3 else 3
KEEP = set(argv[4].split(",")) if len(argv) > 4 and argv[4] else set()  # parts kept as ours: hands, feet (the head always)
FLAGS = set(argv[5].split(",")) if len(argv) > 5 and argv[5] else set()
HISHEAD, FLATGROIN = "hishead" in FLAGS, "flatgroin" in FLAGS
GROINLIFT = next((float(f.split("=")[1]) for f in FLAGS if f.startswith("groinlift=")), 0.0)
SHOULDERLIFT = next((float(f.split("=")[1]) for f in FLAGS if f.startswith("shoulderlift=")), 0.0)
SHOULDERNECK = next((float(f.split("=")[1]) for f in FLAGS if f.startswith("shoulderneck=")), 1.0)
BACKSTRAIGHT = next((tuple(float(v) for v in f.split("=")[1].split("/")) for f in FLAGS if f.startswith("backstraight=")), None)
os.makedirs(out, exist_ok=True)
T0 = time.time()
def log(*a): print("WRAP %6.1fs" % (time.time() - T0), *a, flush=True)
REC = {"level": level, "kept": sorted(KEEP | (set() if HISHEAD else {"head"})), "options": sorted(FLAGS)}

# ---------------------------------------------------------------- ours
mh = json.load(open(prep_path))
S0 = np.array(mh["shaped"], np.float64); NV = len(S0)
group = np.array(mh["group"]); groups = mh["groups"]
quads = mh["quads"]
tris = np.array([t for q in quads for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))] if len(quads[0]) == 4 else quads, np.int64)
body = np.unique(tris); isbody = np.zeros(NV, bool); isbody[body] = True
jpos = {n: S0[idx].mean(0) for n, idx in mh["joints"].items()}
bones = mh["bones"]
def bhead(b): return jpos[bones[b]["head"]]
lo_y, hi_y = S0[body, 1].min(), S0[body, 1].max(); H0 = hi_y - lo_y
log("ours: %d vertices, body %d, %d triangles, height %.2f" % (NV, len(body), len(tris), H0))

# bones -> fit groups (rigid parts) and head weight
import re
def fitgroup(b):
    m = re.match(r"^(.*)\.([LR])$", b); base, s = (m.group(1), m.group(2)) if m else (b, "")
    if base.startswith("upperarm"): return "uarm" + s
    if base.startswith("lowerarm"): return "larm" + s
    if base == "wrist" or base.startswith("metacarpal"): return "hand" + s
    m2 = re.match(r"^finger(\d)-(\d)$", base)
    if m2: return "f" + m2.group(1) + m2.group(2) + s
    if base.startswith("upperleg"): return "uleg" + s
    if base.startswith("lowerleg"): return "lleg" + s
    if base == "foot" or base.startswith("toe"): return "foot" + s
    return "root"
HEADB = re.compile(r"^(head|jaw|eye|tongue|levator|oculi|orbicularis|oris|risorius|special)")
GN = ["root"]; PIV = {}; PAR = {}
for s in "LR":
    chain = [("uarm", "upperarm01", "root"), ("larm", "lowerarm01", "uarm"), ("hand", "wrist", "larm")]
    chain += [(f"f{n}1", f"finger{n}-1", "hand") for n in range(1, 6)] + [(f"f{n}{k}", f"finger{n}-{k}", f"f{n}{k-1}") for n in range(1, 6) for k in (2, 3)]
    chain += [("uleg", "upperleg01", "root"), ("lleg", "lowerleg01", "uleg"), ("foot", "foot", "lleg")]
    for g, b, p in chain:
        GN.append(g + s); PIV[g + s] = bhead(b + "." + s); PAR[g + s] = p + s if p != "root" else "root"
GI = {g: i for i, g in enumerate(GN)}
Wg = np.zeros((NV, len(GN))); headw = np.zeros(NV); toew = np.zeros(NV)
for b, lst in mh["weights"].items():
    gi = GI[fitgroup(b)]
    for i, w in lst:
        if i < NV:
            Wg[i, gi] += w
            if HEADB.match(b): headw[i] += w
            if b.startswith("toe"): toew[i] += w
sw = Wg.sum(1); Wg[sw == 0, 0] = 1; Wg /= Wg.sum(1, keepdims=True)

def vnormals(X):
    a, b, c = X[tris[:, 0]], X[tris[:, 1]], X[tris[:, 2]]
    fn = np.cross(b - a, c - a); N = np.zeros_like(X)
    for k in range(3): np.add.at(N, tris[:, k], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)

# ---------------------------------------------------------------- him, in our axes
info = json.load(open(os.path.join(exp, f"man-l{level}.json")))
P = np.fromfile(os.path.join(exp, f"man-l{level}.pos.f32"), np.float32).reshape(-1, 3).astype(np.float64)
C = np.fromfile(os.path.join(exp, f"man-l{level}.corner.u32"), np.uint32)
TT = C[np.fromfile(os.path.join(exp, f"man-l{level}.tri.u32"), np.uint32).astype(np.int64)].reshape(-1, 3).astype(np.int64)
cx = (P[:, 0].min() + P[:, 0].max()) / 2
Hm = np.stack([-P[:, 1], P[:, 2], -(P[:, 0] - cx)], 1) * 100
h_lo = Hm[:, 1].min(); h1 = Hm[:, 1].max() - h_lo
log("him: level %d, %d vertices, %d triangles, height %.2f cm" % (level, len(Hm), len(TT), h1))

def neck_min(X, F, lo, H, zmax=9.0):
    # the neck's narrowest height: the mesh cut by level planes (edges crossing each plane) between 78% and 93% of
    # stature, each cut's width side to side within zmax of the middle; the narrowest cut
    E_ = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
    ya, yb = X[E_[:, 0], 1], X[E_[:, 1], 1]
    keep = (np.maximum(ya, yb) > lo + 0.77 * H) & (np.minimum(ya, yb) < lo + 0.94 * H); E_ = E_[keep]; ya, yb = ya[keep], yb[keep]
    best = None
    for f in np.arange(0.78, 0.93, 0.001):
        y = lo + f * H; c = (ya - y) * (yb - y) < 0
        if c.sum() < 8: continue
        t = (y - ya[c]) / (yb[c] - ya[c]); z = X[E_[c, 0], 2] + t * (X[E_[c, 1], 2] - X[E_[c, 0], 2])
        z = z[np.abs(z) < zmax]
        if len(z) < 4: continue
        w = z.max() - z.min()
        if best is None or w < best[1]: best = (y, w)
    return best
yn_o, wn_o = neck_min(S0, tris, lo_y, H0)
yn_h, wn_h = neck_min(Hm, TT, h_lo, h1)
s = H0 / h1  # his height made ours; our head then rides on his neck (step 6)
Hm = (Hm - [0, h_lo, 0]) * s + [0, lo_y, 0]
def torso_x(X, lo, H):
    m = (X[:, 1] > lo + 0.45 * H) & (X[:, 1] < lo + 0.72 * H) & (np.abs(X[:, 2]) < 11); return X[m, 0].mean()
hx_shift = torso_x(S0[body], lo_y, H0) - torso_x(Hm, lo_y, H0); Hm[:, 0] += hx_shift
hz_shift = Hm[:, 2].mean() - S0[body, 2].mean() * 0; Hm[:, 2] -= hz_shift  # his middle on ours side to side (ours is symmetric about 0)
REC.update(his_height_raw=h1, scale=s, his_height_scaled=h1 * s, our_height=H0, neck_ours=yn_o - lo_y, neck_his=(yn_h - h_lo) * s,
           neck_width_ours=wn_o, neck_width_his=wn_h * s, height_scale_plain=H0 / h1)
log("scale %.4f (plain height scale would be %.4f); his neck narrowest at %.1f (ours %.1f), %.1f wide (ours %.1f)" %
    (s, H0 / h1, (yn_h - h_lo) * s, yn_o - lo_y, wn_h * s, wn_o))
Hn = np.zeros_like(Hm); fn = np.cross(Hm[TT[:, 1]] - Hm[TT[:, 0]], Hm[TT[:, 2]] - Hm[TT[:, 0]])
for k in range(3): np.add.at(Hn, TT[:, k], fn)
Hn /= np.maximum(np.linalg.norm(Hn, axis=1, keepdims=True), 1e-12)
Hm.astype(np.float32).tofile(os.path.join(out, "wrap-him.f32")); TT.astype(np.uint32).tofile(os.path.join(out, "wrap-him.tri.u32"))
bvh = BVHTree.FromPolygons(Hm.tolist(), TT.tolist(), all_triangles=True)
log("his BVH built")

def nearest(X, N=None, tau=1e9, ndot=0.3):
    Q = np.zeros_like(X); ok = np.zeros(len(X), bool); QN = np.zeros_like(X)
    for i, x in enumerate(X):
        r = bvh.find_nearest(Vector(x), tau)
        if r[0] is None: continue
        q, n = np.array(r[0]), np.array(r[1])
        if N is not None and np.dot(n, N[i]) < ndot: continue
        Q[i] = q; QN[i] = n; ok[i] = True
    return Q, QN, ok

# ---------------------------------------------------------------- 3. pose ours to him, part by part
G = {g: np.eye(4) for g in GN}
def tr(t): M = np.eye(4); M[:3, 3] = t; return M
def apply(M, X): return X @ M[:3, :3].T + M[:3, 3]
def posed(X=S0):
    out = np.zeros_like(X)
    for g, gi in GI.items():
        w = Wg[:, gi]; m = w > 0
        if m.any(): out[m] += w[m, None] * apply(G[g], X[m])
    return out
order = [g for g in GN if g != "root"]
order.sort(key=lambda g: (g[-1], ["uarm", "larm", "hand", "f", "uleg", "lleg", "foot"].index(g[:-1] if not re.match(r"^f\d\d", g) else "f"), g))
fitlog = {}
for g in order:
    Gp = G[PAR[g]]; piv = apply(Gp, PIV[g][None])[0]
    m = (Wg[:, GI[g]] > 0.85) & isbody
    if m.sum() < 6 or re.match(r"^f\d\d", g):
        G[g] = G[PAR[g]]; continue
    A0 = apply(Gp, S0[m]) - piv; NA0 = vnormals(posed())[m]
    fingers = re.match(r"^f\d\d", g); tau = 2.0 if fingers else 5.0
    child = {"uarm": "larm", "larm": "hand", "uleg": "lleg", "lleg": "foot"}.get(g[:-1])
    axis = None
    if child:
        axis = apply(Gp, PIV[child + g[-1]][None])[0] - piv; axis /= np.linalg.norm(axis)
    def rot(v, a):
        v = np.asarray(v, float); n = np.linalg.norm(v)
        if n < 1e-12 or a == 0: return np.eye(3)
        k = v / n; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
    # coarse: turn about the forward and the side axes (and up, for the hand and feet) in 3 degree steps, most points
    # landing within tau of his surface wins
    span = np.radians(np.arange(-45, 46, 3)) if not fingers else np.radians(np.arange(-24, 25, 4))
    best = (-1, np.eye(3)); sub = np.arange(0, len(A0), max(1, len(A0) // 60))
    for ax_ in span:
        for az_ in span:
            Rc = rot([1, 0, 0], ax_) @ rot([0, 0, 1], az_)
            _, _, okc = nearest(A0[sub] @ Rc.T + piv, NA0[sub] @ Rc.T, tau, 0.4)
            if okc.sum() > best[0]: best = (okc.sum(), Rc)
    R = best[1]
    for it in range(30):
        X = A0 @ R.T + piv
        Q, _, ok = nearest(X, NA0 @ R.T, tau, 0.4)
        if ok.sum() < 6: break
        a, b = A0[ok], Q[ok] - piv
        U, _, Vt = np.linalg.svd(a.T @ b)
        d = np.sign(np.linalg.det(Vt.T @ U.T)); R = Vt.T @ np.diag([1, 1, d]) @ U.T
        if axis is not None:
            # keep the swing, drop the twist about the bone (a limb is round: nearest points leave its twist loose)
            ra = R @ axis; c_ = np.cross(axis, ra); sn = np.linalg.norm(c_)
            R = rot(c_, np.arctan2(sn, float(axis @ ra))) if sn > 1e-9 else np.eye(3)
    ang = np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))
    G[g] = tr(piv) @ np.block([[R, np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]]) @ tr(-piv) @ Gp
    res = np.linalg.norm((A0 @ R.T + piv)[ok] - Q[ok], axis=1).mean() if ok.any() else -1
    fitlog[g] = (round(float(ang), 1), round(float(res), 2), int(ok.sum()), int(m.sum()))
log("posed:", fitlog)
REC["pose_fit"] = fitlog
X0 = posed(); N0 = vnormals(X0)
yA_neck = jpos[bones["neck01"]["head"]][1]
X0.astype(np.float32).tofile(os.path.join(out, "wrap-posed.f32"))

# ---------------------------------------------------------------- 4. landmarks from shape
from mathutils.kdtree import KDTree
def kd(X):
    t = KDTree(len(X))
    for i, x in enumerate(X): t.insert(x, i)
    t.balance(); return t
kdo = kd(X0[body])
LM = {}
def addlm(name, mo, ko, mh_, kh):
    if len(mo) and len(mh_): LM[name] = (int(mo[ko(mo)]), np.array(Hm[mh_[kh(mh_)]]))
    else: REC.setdefault("landmarks_missing", []).append(name)
torsoX = torso_x(X0[body], lo_y, H0)
# navel (a pit) and nipples (bumps) on the trunk's front, on both
def region(X, ylo, yhi, zlo, zhi, front=True):
    m = (X[:, 1] > lo_y + ylo * H0) & (X[:, 1] < lo_y + yhi * H0) & (X[:, 2] > zlo) & (X[:, 2] < zhi)
    if front: m &= X[:, 0] > torsoX
    return np.nonzero(m)[0]
hsub = np.nonzero((Hm[:, 1] > lo_y + 0.5 * H0) & (Hm[:, 1] < lo_y + 0.8 * H0) & (np.abs(Hm[:, 2]) < 17) & (Hm[:, 0] > torsoX))[0]
kdh = kd(Hm[hsub])
def his_bumps(cand_global, r=2.5):
    out = []
    for i in cand_global:
        nb = [hsub[j] for (_, j, _) in kdh.find_range(Hm[i], r)]
        out.append(np.dot(Hm[i] - Hm[nb].mean(0), Hn[i]))
    return np.array(out)
for name, ylo, yhi, zlo, zhi, sign in (("navel", 0.54, 0.65, -2.5, 2.5, -1), ("nipple.R", 0.68, 0.78, 5, 15, 1), ("nipple.L", 0.68, 0.78, -15, -5, 1)):
    co = body[region(X0[body], ylo, yhi, zlo, zhi)]
    # ours: bump score over our own neighbourhood
    sc = []
    for i in co:
        nb = body[[j for (_, j, _) in kdo.find_range(X0[i], 2.5)]]
        sc.append(np.dot(X0[i] - X0[nb].mean(0), N0[i]))
    io = co[int(np.argmax(sign * np.array(sc)))]
    ch = region(Hm, ylo, yhi, zlo, zhi)
    sh = his_bumps(ch)
    ih = ch[int(np.argmax(sign * sh))]
    LM[name] = (int(io), np.array(Hm[ih]))
    REC.setdefault("landmark_scores", {})[name] = [float(max(sign * np.array(sc))), float(max(sign * sh))]
# kneecaps, heels, toes, fingertips: extremes near our posed joints, on both (the elbow's back, tried, paired different
# places on the two arms, 5 cm apart)
def near_h(c, r):
    return np.nonzero(np.linalg.norm(Hm - c, axis=1) < r)[0]
for sd in "LR":
    kj = apply(G["uleg" + sd], PIV["lleg" + sd][None])[0]
    mo = body[(np.abs(X0[body, 1] - kj[1]) < 4) & (np.linalg.norm(X0[body][:, [0, 2]] - kj[[0, 2]], axis=1) < 10)]
    mh_ = near_h(kj, 10); mh_ = mh_[np.abs(Hm[mh_, 1] - kj[1]) < 4]
    addlm("kneecap." + sd, mo, lambda m: np.argmax(X0[m, 0]), mh_, lambda m: np.argmax(Hm[m, 0]))
    aj = apply(G["lleg" + sd], PIV["foot" + sd][None])[0]
    mo = body[(np.linalg.norm(X0[body] - aj, axis=1) < 30) & (X0[body, 1] < aj[1])]; mh_ = near_h(aj, 30); mh_ = mh_[Hm[mh_, 1] < aj[1]]
    if "feet" not in KEEP: addlm("heel." + sd, mo, lambda m: np.argmin(X0[m, 0]), mh_, lambda m: np.argmin(Hm[m, 0]))
    if "feet" not in KEEP: addlm("toe." + sd, mo, lambda m: np.argmax(X0[m, 0]), mh_, lambda m: np.argmax(Hm[m, 0]))
    for n in range(1, 6) if "hands" not in KEEP else ():
        g3 = f"f{n}3{sd}"; p1 = apply(G[f"f{n}1{sd}"], PIV[f"f{n}1{sd}"][None])[0]; p3 = apply(G[f"f{n}2{sd}"], PIV[g3][None])[0]
        dirn = (p3 - p1) / np.linalg.norm(p3 - p1)
        mo = body[Wg[body, GI[g3]] > 0.5]
        io = mo[np.argmax((X0[mo] - p1) @ dirn)]
        mh_ = near_h(X0[io], 2.5)
        addlm(f"finger{n}.{sd}", np.array([io]), lambda m: 0, mh_, lambda m: np.argmax((Hm[m] - p1) @ dirn))
if HISHEAD:
    # the face: his eyeballs (eyes.pos.f32, turned and scaled as his body was) and our eye helpers give each eye's centre;
    # the rest is read off each head's own surface, the same rule on both
    ep = np.fromfile(os.path.join(exp, "eyes.pos.f32"), np.float32).reshape(-1, 3).astype(np.float64)
    Eh = (np.stack([-ep[:, 1], ep[:, 2], -(ep[:, 0] - cx)], 1) * 100 - [0, h_lo, 0]) * s + [0, lo_y, 0] + [hx_shift, 0, -hz_shift]
    eyes_h = {sd: Eh[(Eh[:, 2] > 0) == (sd == "R")].mean(0) for sd in "LR"}
    eyes_o = {sd: X0[group == groups.index("helper-%s-eye" % sd.lower())].mean(0) for sd in "LR"}
    hb = body[X0[body, 1] > yA_neck]; hh = np.nonzero(Hm[:, 1] > yA_neck)[0]   # head points, ours and his
    def face_points(X, idx, eyes):
        P_ = X[idx]; ey = (eyes["L"][1] + eyes["R"][1]) / 2; ex = (eyes["L"][0] + eyes["R"][0]) / 2; out_ = {}
        mid = idx[(np.abs(P_[:, 2]) < 0.8) & (P_[:, 0] > ex)]
        for sd in "LR":                    # the front of each eye: the most forward point within 0.6 cm of the line ahead of its centre
            e = eyes[sd]; rr = np.hypot(X[idx, 1] - e[1], X[idx, 2] - e[2]); m = idx[(rr < 0.6) & (X[idx, 0] > e[0])]
            if not len(m): m = idx[(rr < 1.2) & (X[idx, 0] > e[0])]
            out_["eye." + sd] = m[np.argmax(X[m, 0])]
        m = mid[(X[mid, 1] > ey - 6) & (X[mid, 1] < ey - 1)]; nose = m[np.argmax(X[m, 0])]; out_["nose"] = nose
        m = mid[(X[mid, 1] < X[nose, 1] - 4) & (X[mid, 0] > X[nose, 0] - 3.5)]; out_["chin"] = m[np.argmin(X[m, 1])]
        m = mid[np.abs(X[mid, 1] - (ey + 6)) < 0.5]; out_["brow"] = m[np.argmax(X[m, 0])]
        m = idx[np.abs(P_[:, 2]) < 1.5]; out_["crown"] = m[np.argmax(X[m, 1])]
        m = idx[(np.abs(P_[:, 2]) < 1.5) & (np.abs(P_[:, 1] - ey) < 1.5)]; out_["back"] = m[np.argmin(X[m, 0])]
        for sd, sg in (("L", -1), ("R", 1)):
            m = idx[np.abs(P_[:, 1] - (ey + 4)) < 1.0]; out_["side." + sd] = m[np.argmax(sg * X[m, 2])]
        return out_
    fo, fh = face_points(X0, hb, eyes_o), face_points(Hm, hh, eyes_h)
    for k in fo: LM["face." + k] = (int(fo[k]), np.array(Hm[fh[k]]))
    REC["eyes"] = {"ours": {k: [round(float(c), 2) for c in v] for k, v in eyes_o.items()}, "his": {k: [round(float(c), 2) for c in v] for k, v in eyes_h.items()}}
lmerr = {k: round(float(np.linalg.norm(X0[i] - p)), 2) for k, (i, p) in LM.items()}
log("landmarks, gap before the wrap (cm):", lmerr)
REC["landmark_gap_before"] = lmerr
LM = {k: v for k, v in LM.items() if lmerr[k] < 6 or k.startswith("face.")}  # a pair further apart than that is not the same place (the face's are held whatever the gap)

# ---------------------------------------------------------------- 5/6. the smooth field onto his surface, head kept
bi = {int(v): k for k, v in enumerate(body)}; nb_ = len(body)
E = np.unique(np.sort(np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]), 1), axis=0)
e0 = np.array([bi[i] for i in E[:, 0]]); e1 = np.array([bi[i] for i in E[:, 1]])
deg = np.bincount(e0, minlength=nb_) + np.bincount(e1, minlength=nb_)
toe = np.clip(toew[body], 0, 1)  # for the record of where triangles turn over
ew = np.ones(len(e0))
wdeg = np.bincount(e0, ew, nb_) + np.bincount(e1, ew, nb_)
def lap(D):
    out = wdeg[:, None] * D
    for k in range(3):
        out[:, k] -= np.bincount(e0, ew * D[e1, k], nb_) + np.bincount(e1, ew * D[e0, k], nb_)
    return out
tb = np.array([[bi[i] for i in t] for t in tris])
Xb0 = X0[body]
yA, yB = jpos[bones["neck01"]["head"]][1], jpos[bones["head"]["head"]][1]
ramp = np.clip((Xb0[:, 1] - yA) / (yB - yA), 0, 1)
rig = np.maximum(ramp, np.clip(headw[body], 0, 1)); part = np.where(rig > 0, 0, -1); PARTS = ["head"]
carry = np.zeros(nb_)
if HISHEAD:
    rig = np.zeros(nb_); part = np.full(nb_, -1)   # the head is wrapped as the rest
    # but our ears and eyelids are carried, not pulled onto his: their folds do not pair with his (pulled, they crumple),
    # so they take no pull of their own and move as their surroundings move (the smooth field alone), keeping our shape
    sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    for sd in "LR":
        carry = np.maximum(carry, sm((2.7 - np.linalg.norm(Xb0 - eyes_o[sd], axis=1)) / 0.8))
        e = eyes_o[sd]; sg = 1 if sd == "R" else -1
        band = (Xb0[:, 1] > e[1] - 5) & (Xb0[:, 1] < e[1] + 1.5) & (Xb0[:, 0] < e[0] - 5) & (Xb0[:, 1] > yA)
        zs = sg * Xb0[:, 2]; top = band & (zs > np.percentile(zs[band], 95))
        ec = Xb0[top].mean(0); REC.setdefault("ears", {})[sd] = [round(float(c), 2) for c in ec]
        carry = np.maximum(carry, sm((3.8 - np.linalg.norm(Xb0 - ec - [0, 0.6, 0], axis=1)) / 1.6))
    REC["carried"] = int((carry > 0.5).sum())
# hands and feet kept as ours when asked: each rides as one piece on the wrapped wrist or ankle, the same way
for name, inpart in (("hands", lambda g: g[:-1] == "hand" or re.match(r"^f\d\d$", g[:-1])), ("feet", lambda g: g[:-1] == "foot")):
    if name not in KEEP: continue
    for sd in "LR":
        r = sum(Wg[body, GI[g]] for g in GN if g.endswith(sd) and inpart(g))
        PARTS.append(name + "." + sd); m = r > rig; rig = np.where(m, r, rig); part = np.where(m & (r > 0), len(PARTS) - 1, part)
rig = np.clip(rig, 0, 1)
for _ in range(12):  # spread each join over a few rings of the mesh (MakeHuman's weights step from one vertex to the next)
    acc = np.bincount(e0, rig[e1], nb_) + np.bincount(e1, rig[e0], nb_); rig = 0.5 * rig + 0.5 * acc / np.maximum(deg, 1)
rig = np.clip(rig, 0, 1); rig = rig * rig * (3 - 2 * rig)
REC["neck_join"] = {"neck_joint_y": float(yA - lo_y), "head_joint_y": float(yB - lo_y)}
lmi = np.array([bi[i] for i, _ in LM.values()]); lmp = np.array([p for _, p in LM.values()])
# his points for the his-to-ours pull (every 6th vertex, the head left out: the head is ours)
hs = np.arange(0, len(Hm), 6); hs = hs if HISHEAD else hs[Hm[hs, 1] < yA]
D = np.zeros((nb_, 3)); t_part = np.zeros((len(PARTS) + 1, 3)); pidx = np.where(part >= 0, part, len(PARTS))
sched = [(20, 6, 1.0), (10, 5, 1.0), (5, 4, 1.0), (2.5, 3, 1.0), (1.2, 2.5, 1.0), (0.6, 2, 1.0), (0.3, 2, 1.0), (0.15, 1.5, 1.0)]
for rnd, (alpha, tau, lam) in enumerate(sched):
    X = Xb0 + D
    Xall = X0.copy(); Xall[body] = X; Nall = vnormals(Xall); Nx = Nall[body]
    Q, _, ok = nearest(X, Nx, tau, 0.3)
    wv = ok * (1 - rig) * (1 - carry)
    # his to ours: nearest point on our current surface
    ob = BVHTree.FromPolygons(X.tolist(), tb.tolist(), all_triangles=True)
    Bi, Bw, Bh, Bc = [], [], [], []
    for k in hs:
        r = ob.find_nearest(Vector(Hm[k]), tau)
        if r[0] is None or np.dot(np.array(r[1]), Hn[k]) < 0.3: continue
        f = tb[r[2]]; a, b_, c = X[f[0]], X[f[1]], X[f[2]]; p = np.array(r[0])
        v0, v1, v2 = b_ - a, c - a, p - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
        den = d00 * d11 - d01 * d01
        if den <= 1e-12: continue
        bv = (d11 * d20 - d01 * d21) / den; bw = (d00 * d21 - d01 * d20) / den
        wts = np.array([1 - bv - bw, bv, bw]) * (1 - rig[f].mean())
        Bi.append(f); Bw.append(wts); Bh.append(Hm[k]); Bc.append(1 - carry[f].mean())
    Bi, Bw, Bh, Bc = np.array(Bi), np.array(Bw), np.array(Bh), np.array(Bc)
    # (a carried triangle's pull is weighted down as a whole, Bc; scaling its barycentric weights instead would also pull
    # the point they interpolate toward the origin)
    # the head's shift: only front to back, from the neck's own move (up and down a round neck nothing holds it, so the
    # head stays at our height; side to side both are symmetric). Kept hands and feet stay where the pose put them
    bw_ = rig * (1 - rig); m = part == 0
    t_part[0] = [(D[m, 0] * bw_[m]).sum() / max(bw_[m].sum(), 1e-9), 0, 0]
    t_head = t_part[pidx]
    beta, kap = 30.0, 200.0
    def Aop(Y):
        out = wv[:, None] * Y + alpha * lap(Y) + kap * (rig ** 2)[:, None] * Y
        g = (Bw[:, :, None] * Y[Bi]).sum(1)
        for k in range(3): out += lam * np.stack([np.bincount(Bi[:, k], Bc * Bw[:, k] * g[:, j], nb_) for j in range(3)], 1)
        out[lmi] += beta * Y[lmi]
        return out
    rhs = wv[:, None] * (Q - Xb0) + kap * (rig ** 2)[:, None] * t_head
    r_ = Bh - (Bw[:, :, None] * Xb0[Bi]).sum(1)
    for k in range(3): rhs += lam * np.stack([np.bincount(Bi[:, k], Bc * Bw[:, k] * r_[:, j], nb_) for j in range(3)], 1)
    np.add.at(rhs, lmi, beta * (lmp - Xb0[lmi]))
    # conjugate gradients, Jacobi preconditioned, warm start
    dg = wv + alpha * wdeg + kap * rig ** 2 + 1e-6
    for k in range(3): dg += lam * np.bincount(Bi[:, k], Bc * Bw[:, k] ** 2, nb_)
    dg[lmi] += beta
    Y = D.copy(); R_ = rhs - Aop(Y); Z = R_ / dg[:, None]; Pp = Z.copy(); rz = (R_ * Z).sum(0)
    for it in range(400):
        AP = Aop(Pp); a_ = rz / np.maximum((Pp * AP).sum(0), 1e-20)
        Y += a_ * Pp; R_ -= a_ * AP
        if np.abs(R_).max() < 1e-4: break
        Z = R_ / dg[:, None]; rz2 = (R_ * Z).sum(0); Pp = Z + (rz2 / np.maximum(rz, 1e-30)) * Pp; rz = rz2
    D = Y
    REC["landmark_gap_solve"] = {k: round(float(np.linalg.norm(Xb0[bi[i]] + D[bi[i]] - p)), 2) for k, (i, p) in LM.items()}
    dist = np.linalg.norm(Q[ok] - (Xb0 + D)[ok], axis=1)
    log("round %d: alpha %.2f tau %.1f, ours->his %d (%.2f cm mean), his->ours %d, cg %d, head shift %s" %
        (rnd, alpha, tau, ok.sum(), dist.mean(), len(Bi), it, np.round(t_part[:-1], 2).tolist()))
# set each point on his surface (the head and the neck's top as they are)
X = Xb0 + D; Xall = X0.copy(); Xall[body] = X; Nx = vnormals(Xall)[body]
Q, _, ok = nearest(X, Nx, 2.0, 0.3)
def turned(Xb):
    Xa = X0.copy(); Xa[body] = Xb
    fb = np.cross(Xa[tris[:, 1]] - Xa[tris[:, 0]], Xa[tris[:, 2]] - Xa[tris[:, 0]])
    return (fA * fb).sum(1) / np.maximum(np.linalg.norm(fA, axis=1) * np.linalg.norm(fb, axis=1), 1e-12) < 0.5
fA = np.cross(X0[tris[:, 1]] - X0[tris[:, 0]], X0[tris[:, 2]] - X0[tris[:, 0]])
REC["turned_before_snap"] = int(turned(X).sum())
X[ok] += ((1 - rig[ok]) * (1 - carry[ok]))[:, None] * (Q[ok] - X[ok])
X[lmi] += (1 - rig[lmi])[:, None] * (lmp - X[lmi])
REC["turned_after_snap"] = int(turned(X).sum())
# untangle: where a triangle has turned over, its points (and their neighbours) go to their neighbours' average and back
# onto his surface, a few times
nbr_sum = lambda Y: np.stack([np.bincount(e0, Y[e1, k], nb_) + np.bincount(e1, Y[e0, k], nb_) for k in range(3)], 1)
for it in range(30):
    bad = turned(X)
    if not bad.any(): break
    vb = np.zeros(nb_, bool); vb[tb[bad].ravel()] = True
    for _ in range(2): vb = vb | (np.bincount(e0, vb[e1], nb_) + np.bincount(e1, vb[e0], nb_) > 0)
    vb[lmi] = False; vb &= carry < 0.5
    Xn = X.copy(); Xn[vb] = (nbr_sum(X) / np.maximum(deg, 1)[:, None])[vb]
    Xa = X0.copy(); Xa[body] = Xn; Nn = vnormals(Xa)[body]
    idx = np.nonzero(vb)[0]; Qn, _, okn = nearest(Xn[idx], Nn[idx], 2.0, 0.3)
    Xn[idx[okn]] += ((1 - rig[idx[okn]]) * (1 - carry[idx[okn]]))[:, None] * (Qn[okn] - Xn[idx[okn]])
    X = Xn
REC["untangle_rounds"] = it; REC["turned_after_untangle"] = int(turned(X).sum())
dom = np.array(GN)[Wg[body].argmax(1)]; dom = np.where(toe > 0.5, "toes", np.where(np.char.startswith(dom, "f") & (np.char.str_len(dom) == 4), "fingers", dom))
bad = turned(X); where = {}
for t in np.nonzero(bad)[0]:
    k = str(dom[tb[t, 0]]); where[k] = where.get(k, 0) + 1
REC["turned_where"] = dict(sorted(where.items(), key=lambda kv: -kv[1]))
if HISHEAD:   # on the head: inside the mouth (behind the lips' front), about the eyes (within 2 cm of an eye's centre), or elsewhere
    tv = X[tb[bad]].mean(1); lipx = Xb0[bi[LM["face.nose"][0]], 0] - 2.5
    near_eye = np.min([np.linalg.norm(tv - (eyes_o[sd] + (X[bi[LM["face.eye." + sd][0]]] - Xb0[bi[LM["face.eye." + sd][0]]])), axis=1) for sd in "LR"], 0) < 2.0
    onhead = tv[:, 1] > yA_neck
    REC["turned_head"] = {"eyes": int((onhead & near_eye).sum()), "mouth_inside": int((onhead & ~near_eye & (tv[:, 0] < lipx) & (np.abs(tv[:, 2]) < 3) & (tv[:, 1] < eyes_o["L"][1] - 3)).sum()), "head_all": int(onhead.sum())}
    log("turned on the head:", REC["turned_head"])
log("turned over, where:", REC["turned_where"]); log("landmarks after the solve:", REC["landmark_gap_solve"])
log("turned over: before snap %d, after %d, after untangling (%d rounds) %d" % (REC["turned_before_snap"], REC["turned_after_snap"], it, REC["turned_after_untangle"]))
if FLATGROIN:
    # the groin, flattened: the shorts are painted on the skin, so the skin's shape is the shorts' shape there. In a patch
    # on the front between the crotch and the lower belly (an ellipse across, fading out at its rim and where the surface
    # turns away from the front), the forward coordinate is relaxed toward its neighbours' mean until it settles: a
    # membrane spanning the patch from its rim, so the bulge and the creases beside it go, and nothing outside moves
    Xa = X0.copy(); Xa[body] = X; Nb = vnormals(Xa)[body]
    mid = np.abs(X[:, 2]) < 1.0; trunk = X[:, 1] > lo_y + 0.4 * H0
    crotch_y = float(X[mid & trunk, 1].min()); navel_y = float(X[bi[LM["navel"][0]], 1])
    g = {"crotch_y": crotch_y - lo_y, "cy": crotch_y + 0.35 * (navel_y - crotch_y) - lo_y, "ry": 0.45 * (navel_y - crotch_y), "rz": 9.0, "lo_y": float(lo_y)}
    r = np.hypot((X[:, 1] - lo_y - g["cy"]) / g["ry"], X[:, 2] / g["rz"])
    m = np.clip(1 - r, 0, 1) / 0.35; m = np.clip(m, 0, 1); m = m * m * (3 - 2 * m)
    f = np.clip((Nb[:, 0] - 0.1) / 0.3, 0, 1); m *= f * f * (3 - 2 * f)
    x0_ = X[:, 0].copy(); xs = x0_.copy()
    for _ in range(400):
        avg = (np.bincount(e0, xs[e1], nb_) + np.bincount(e1, xs[e0], nb_)) / np.maximum(deg, 1)
        xs = xs + m * (avg - xs)
    dxg = xs - x0_; X[:, 0] = xs
    g.update(moved=int((np.abs(dxg) > 0.05).sum()), back_max=round(float(-dxg.min()), 2), out_max=round(float(dxg.max()), 2))
    REC["groin"] = g
    log("groin flattened:", g)
Xall[body] = X
# record: how far from his surface, folds and stretch against our posed mesh
Q, _, okall = nearest(X, None, 1e9)
far = np.linalg.norm(Q - X, axis=1)
fA = np.cross(X0[tris[:, 1]] - X0[tris[:, 0]], X0[tris[:, 2]] - X0[tris[:, 0]])
fB = np.cross(Xall[tris[:, 1]] - Xall[tris[:, 0]], Xall[tris[:, 2]] - Xall[tris[:, 0]])
cosf = (fA * fB).sum(1) / np.maximum(np.linalg.norm(fA, axis=1) * np.linalg.norm(fB, axis=1), 1e-12)
area = np.linalg.norm(fB, axis=1) / np.maximum(np.linalg.norm(fA, axis=1), 1e-12)
body_free = (rig < 0.05) & (carry < 0.05)
REC.update(off_surface_mean=float(far[body_free].mean()), off_surface_p99=float(np.percentile(far[body_free], 99)), off_surface_max=float(far[body_free].max()),
           folded=int((cosf < 0).sum()), turned_over_60=int((cosf < 0.5).sum()), area_ratio_min=float(area.min()), area_ratio_max=float(area.max()),
           area_ratio_p1=float(np.percentile(area, 1)), area_ratio_p99=float(np.percentile(area, 99)),
           landmark_gap_after={k: round(float(np.linalg.norm(Xall[i] - p)), 2) for k, (i, p) in LM.items()})
log("result:", {k: REC[k] for k in ("off_surface_mean", "off_surface_p99", "off_surface_max", "folded", "turned_over_60", "area_ratio_p1", "area_ratio_p99")})
Xall.astype(np.float32).tofile(os.path.join(out, "wrap-wrapped.f32"))

# ---------------------------------------------------------------- 7. undo the pose; helpers follow by local affine fits
Mv = np.zeros((NV, 4, 4))
for g, gi in GI.items(): Mv += Wg[:, gi, None, None] * G[g][None]
Rest = S0.copy()
Xh = np.concatenate([Xall, np.ones((NV, 1))], 1)
Rest[body] = np.einsum("nij,nj->ni", np.linalg.inv(Mv[body]), Xh[body])[:, :3]
helpers = np.nonzero(~isbody)[0]
kdb = kd(S0[body])
for i in helpers:
    nn = kdb.find_n(S0[i], 40)
    idx = body[[j for (_, j, _) in nn]]; dd = np.array([d for (_, _, d) in nn])
    sg = max(dd[min(9, len(dd) - 1)], 0.3); w = np.exp(-(dd / sg) ** 2)
    A = np.concatenate([S0[idx] - S0[i], np.ones((len(idx), 1))], 1) * np.sqrt(w)[:, None]
    B = (Rest[idx] - S0[idx]) * np.sqrt(w)[:, None]
    reg = 0.5 * w.sum()  # pulls the fit toward a plain shift where the neighbours say little
    M = np.linalg.solve(A.T @ A + np.diag([reg, reg, reg, 1e-9]), A.T @ B)
    Rest[i] = S0[i] + M[3]
if GROINLIFT:
    # the crotch raised (stage 3a, the previews; options/scan-previews.html): his sculpt's crotch hangs 13.4 cm under his
    # hip joints against our 8.5, so over our skeleton's high knee little thigh shows. In the rest pose, after every
    # helper has followed the body (so the joints, and with them the hips and knees, stay where the wrap put them), each
    # point of the body and the non-joint helpers rises GROINLIFT x along x across: along, full at the crotch's height and
    # fading smoothly to nothing at the hip joints' height above and at mid-thigh below; across, full within Z_IN cm of
    # the middle and nothing past Z_OUT, so the outer hips and thighs stay. The whole underside rises (front and back);
    # the waist, being above the hip joints, does not move. Nothing folds: the lift changes by less than 1 cm per cm.
    Z_IN, Z_OUT = 3.0, 12.0
    joint_v = np.zeros(NV, bool); joint_v[np.concatenate([np.asarray(ix) for ix in mh["joints"].values()])] = True
    jr = lambda b: Rest[mh["joints"][bones[b]["head"]]].mean(0)
    ylo_r = Rest[body, 1].min(); Hr = Rest[body, 1].max() - ylo_r
    hipy = (jr("upperleg01.L")[1] + jr("upperleg01.R")[1]) / 2; kneey = (jr("lowerleg01.L")[1] + jr("lowerleg01.R")[1]) / 2
    # the crotch: the midline section's lowest point (the inner thighs lie 0.75 cm or more out from it)
    Rb = Rest[body]; mid = (np.abs(Rb[:, 2]) < 0.3) & (Rb[:, 1] > ylo_r + 0.35 * Hr); crot = float(Rb[mid, 1].min())
    ss = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip(t, 0, 1))
    thigh = (hipy + kneey) / 2
    y, az = Rest[:, 1], np.abs(Rest[:, 2])
    along = np.where(y <= crot, ss((y - thigh) / (crot - thigh)), ss((hipy - y) / (hipy - crot)))
    lift = GROINLIFT * along * (1 - ss((az - Z_IN) / (Z_OUT - Z_IN)))
    lift[joint_v] = 0
    Rest[:, 1] += lift
    Rb = Rest[body]; crot2 = float(Rb[mid, 1].min())
    REC["groinlift"] = {"cm": GROINLIFT, "z_in": Z_IN, "z_out": Z_OUT, "crotch_before": round(crot - ylo_r, 2), "crotch_after": round(crot2 - ylo_r, 2),
                        "height": round(float(Hr), 2), "hip": round(float(hipy - ylo_r), 2), "mid_thigh": round(float(thigh - ylo_r), 2),
                        "share_before": round(100 * (crot - ylo_r) / Hr, 2), "share_after": round(100 * (crot2 - ylo_r) / Hr, 2), "moved": int((lift > 0.05).sum())}
    log("groin lifted:", REC["groinlift"])
if SHOULDERLIFT:
    # the shoulders squared (stage 3a, options/scan-shoulders.html): his sculpt's shoulders slope (the line falls 4.4 cm
    # from 10 to 20 cm out, the default's 1.2), so his corner is about 4 cm lower. In the rest pose, after the helpers have
    # followed the body, each side is raised by SHOULDERLIFT x f, f the larger of (a) how much the point belongs to the arm
    # (MakeHuman's weights on the upper arm, forearm, hand and fingers: the arm rises whole, as one piece, so its own
    # shape and its fit to our arm bones are unchanged) and (b) the corner: full from the shoulder joint outward and from
    # its height up, fading smoothly to nothing at the neck's side (S_IN cm from the middle), S_DOWN cm below the joint
    # (the armpit, the chest and the back under the shoulder blade's spine) and above the neck's base. The arm's joints
    # (the helpers fitInfluences reads) rise with it; every other joint stays. Our skeleton's shoulder then needs that much
    # less trunk drop (options/build-scan.sh DROP), so our bones sit where the raised skin is.
    S_IN, S_DOWN, S_TOP = 6.5, 8.0, 4.0
    joint_v = np.zeros(NV, bool); joint_v[np.concatenate([np.asarray(ix) for ix in mh["joints"].values()])] = True
    ss = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip(t, 0, 1))
    necky = Rest[mh["joints"][bones["neck01"]["head"]]].mean(0)[1]
    y, az = Rest[:, 1], np.abs(Rest[:, 2])
    rec = {"cm": SHOULDERLIFT, "s_in": S_IN, "s_down": S_DOWN, "s_top": S_TOP, "neck_share": SHOULDERNECK, "neck_base": round(float(necky - lo_y), 2)}
    for sd in "LR":
        j = Rest[mh["joints"][bones["upperarm01." + sd]["head"]]].mean(0); sgn = 1 if j[2] > 0 else -1
        arm = sum(Wg[:, GI[g]] for g in GN if g.endswith(sd) and re.match(r"^(uarm|larm|hand|f\d\d)", g))
        corner = ss((az - S_IN) / (abs(j[2]) - S_IN)) * ss((y - (j[1] - S_DOWN)) / S_DOWN) * (1 - ss((y - necky) / S_TOP))
        # the neck's share (stage 3a, options/scan-neck.html): between the neck's side and the shoulder joint the corner's
        # lift is scaled from SHOULDERNECK at the neck to all of it at the joint (1 = the picked F; 0 = nothing next to the
        # neck: the lift there falls as the square of F's fade), so the corner and everything outward of the joint keep F's lift
        if SHOULDERNECK != 1.0:
            corner = corner * (SHOULDERNECK + (1 - SHOULDERNECK) * ss((az - S_IN) / (abs(j[2]) - S_IN)))
        side = (Rest[:, 2] * sgn > 0)
        f = np.where(side, np.maximum(arm, corner), 0.0)
        armj = np.zeros(NV, bool)
        for b in bones:
            if b.endswith("." + sd) and fitgroup(b)[:-1] in ("uarm", "larm", "hand") or re.match(r"^finger\d-\d\." + sd + "$", b): armj[mh["joints"][bones[b]["head"]]] = True; armj[mh["joints"][bones[b]["tail"]]] = True
        f[joint_v] = 0; f[armj] = 1
        before = Rest[mh["joints"][bones["upperarm01." + sd]["head"]]].mean(0)[1]
        Rest[:, 1] += SHOULDERLIFT * f
        rec[sd] = {"joint_before": round(float(before - lo_y), 2), "joint_after": round(float(Rest[mh["joints"][bones["upperarm01." + sd]["head"]]].mean(0)[1] - lo_y), 2),
                   "moved_body": int(((SHOULDERLIFT * f > 0.05) & isbody).sum()), "full_body": int(((f > 0.99) & isbody).sum())}
    REC["shoulderlift"] = rec
    log("shoulders lifted:", rec)
if BACKSTRAIGHT:
    # his upper back straightened (options/scan-back.html, option B): his sculpt carries a rounded upper back and his head
    # forward of it, so at the deadlift's bottom his back's outline humped 4.9 cm off the line from the sacrum to the base of
    # the neck and the back of his head hung 11.6 cm below his shoulders (the default body: 3.2 and 8.4). In the rest pose,
    # after the helpers have followed the body, each point moves front to back only, by the sum of:
    #  (a) the blades: points behind the spine's line (MakeHuman's spine01 to neck01 joints) forward by up to <blades> cm,
    #      the most at the back's surface (none at the spine's line, all of it DEPTH cm behind it); along the back from
    #      nothing 10 cm below spine01 to all of it at spine01, held HOLD cm, then back to nothing at the neck's base
    #      (neck01); across, all of it within B_IN cm of the middle, nothing past B_IN + B_W (the shoulder corner stays)
    #  (b) the neck and head: back by <neck> cm at the neck's base, rising from nothing N_RISE cm below it, and by <head>
    #      cm from the skull's joint up, the head moving whole; across, all within N_IN cm of the middle, nothing past
    #      N_IN + N_W at the neck's base (the trapezius' slope to the shoulder stays), the whole width at the head
    # Both are scaled by how little the point belongs to the arm (MakeHuman's weights), so the arm and the shoulder joint stay;
    # the joints' helpers stay, so the skeleton fitted inside him does not move. The skin's own points that MakeHuman also
    # places joints by (the face's: oris, oculi, levator...; the neck's three rings of 24) move with the skin: held still
    # they stood 2.5 cm out of the face and the neck as spikes (the first build). Smooth throughout; nothing folds (the
    # moves change by well under 1 cm per cm).
    BL, NK, HD = BACKSTRAIGHT
    DEPTH, HOLD, B_IN, B_W, N_RISE, N_IN, N_W = 4.0, 6.0, 12.0, 5.0, 8.0, 6.0, 4.0
    joint_v = np.zeros(NV, bool); joint_v[np.concatenate([np.asarray(ix) for ix in mh["joints"].values()])] = True
    ss = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip(t, 0, 1))
    jr = lambda b: Rest[mh["joints"][bones[b]["head"]]].mean(0)
    sp1, nk1, hd = jr("spine01"), jr("neck01"), jr("head")
    x, y, az = Rest[:, 0], Rest[:, 1], np.abs(Rest[:, 2])
    Y0, Y1, Y2 = sp1[1] - 10, sp1[1], nk1[1]
    xs = np.interp(y, [sp1[1], nk1[1]], [sp1[0], nk1[0]])
    fb = BL * ss((xs - x) / DEPTH) * ss((y - Y0) / (Y1 - Y0)) * (1 - ss((y - Y1 - HOLD) / (Y2 - Y1 - HOLD))) * (1 - ss((az - B_IN) / B_W))
    alongh = ss((y - Y2) / (hd[1] - Y2))
    fn = (NK + (HD - NK) * alongh) * ss((y - (Y2 - N_RISE)) / N_RISE) * np.maximum(1 - ss((az - N_IN) / N_W), alongh)
    arm = np.clip(sum(Wg[:, GI[g]] for g in GN if re.match(r"^(uarm|larm|hand|f\d\d)", g)), 0, 1)
    d = (fb - fn) * (1 - arm); d[joint_v & ~isbody] = 0
    Rest[:, 0] += d
    REC["backstraight"] = {"blades": BL, "neck": NK, "head": HD, "spine01": round(float(sp1[1] - lo_y), 2), "neck01": round(float(nk1[1] - lo_y), 2),
                           "head_joint": round(float(hd[1] - lo_y), 2), "forward_max": round(float(d.max()), 2), "back_max": round(float(-d.min()), 2),
                           "moved_body": int(((np.abs(d) > 0.05) & isbody).sum())}
    log("upper back straightened:", REC["backstraight"])
Rest.astype(np.float32).tofile(os.path.join(out, "wrap-rest.f32"))
off = Rest - S0
with open(os.path.join(out, "blenderman-wrap.target"), "w") as f:
    f.write("# Route B, stage 1: MakeHuman's base mesh, shaped as %s, moved onto Blender's scan-based man (CC0, Human Base Meshes\n" % mh["shape"])
    f.write("# bundle 1.4.1, his sculpt at level %d), head kept; made by design/anatomy/tools/wrap-man.py. Decimetres, base.obj's axes.\n" % level)
    for i in range(NV):
        dx, dy, dz = -off[i, 2] / 10, off[i, 1] / 10, off[i, 0] / 10
        if abs(dx) + abs(dy) + abs(dz) > 1e-6: f.write("%d %.6f %.6f %.6f\n" % (i, dx, dy, dz))
REC["landmarks"] = {k: [int(i), [round(float(c), 2) for c in p]] for k, (i, p) in LM.items()}
REC["shoulder_joint"] = {sd: [round(float(c), 2) for c in Rest[mh["joints"][bones["upperarm01." + sd]["head"]]].mean(0) - [0, lo_y, 0]] for sd in "LR"}
REC["shoulder_joint_before"] = {sd: [round(float(c), 2) for c in jpos[bones["upperarm01." + sd]["head"]] - [0, lo_y, 0]] for sd in "LR"}
json.dump(REC, open(os.path.join(out, "wrap.json"), "w"), indent=1)
log("wrote target; shoulder joint before/after:", REC["shoulder_joint_before"], REC["shoulder_joint"])
