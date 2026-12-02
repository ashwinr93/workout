"""Reduce MakeHuman's base mesh to a small skinned body for stage 3's whole-body figure (design/anatomy/body.mjs).

    python3 -I design/anatomy/tools/from-makehuman.py <dir with base.obj, default.mhskel, default_weights.mhw> <vertices> \
        design/anatomy/body-women.mjs > design/anatomy/body.mjs

The woman's shapes (her builds, "woman..." below) go to the third argument's file, not body.mjs: the man's pages and the
app's player (player.mjs) then never load them (2026-12-02, the woman parked); women.mjs adds them to skin.mjs for a page
or tool that draws her.

Reads three data files from github.com/makehumancommunity/makehuman (master), makehuman/data/:
  3dobjs/base.obj              the base mesh; its header: "was explicitly released as CC0 in september 2020"
  rigs/default.mhskel          the default skeleton, "license": "CC0"
  rigs/default_weights.mhw     its skinning weights, "license": "CC0"
Copyright Data Collection AB, Joel Palmius, Jonas Hauquier. Nothing here comes from MakeHuman's program code (AGPL):
the formats are read as their files show them (an OBJ; JSON with joints as lists of vertex indices and weights as
[vertex, weight] pairs per bone).

What it does:
  1. keeps only the "body" group (no helper, joint, clothes or hair geometry), split into triangles
  2. turns MakeHuman's axes (Y up, facing +Z, the person's left at +X, decimetres) into ours (X forward, Y up, Z to the
     person's right, cm): ours = (z, y, -x) * 10. Nothing is scaled or fitted to our skeleton here: body.mjs's reader
     (figure.mjs) does that, so this tool never needs re-running when the skeleton changes
  3. gathers the weights of MakeHuman's bones into the influences our skeleton can drive (GROUP below) and keeps each
     vertex's four largest, summing to 255
  4. reduces the mesh by edge collapses ordered by quadric error (Garland & Heckbert 1997, "Surface simplification using
     quadric error metrics"), each vertex kept where one end of its edge was, so its weights stay its own. A collapse
     that would fold a triangle over, or join two sheets, is skipped
  5. writes the bones' heads and tails (each the mean of its joint's vertices, as the .mhskel defines them) for the fit
"""
import base64, heapq, json, math, re, struct, sys

src, target, women_file = sys.argv[1], int(sys.argv[2]), sys.argv[3]

# ---------------------------------------------------------------- read
V, faces, group = [], [], None
with open(src + "/base.obj", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("v "):
            x, y, z = (float(t) for t in line.split()[1:4]); V.append((z * 10, y * 10, -x * 10))
        elif line.startswith("g "): group = line.split(None, 1)[1].strip()
        elif line.startswith("f ") and group == "body": faces.append([int(t.split("/")[0]) - 1 for t in line.split()[1:]])
skel = json.load(open(src + "/default.mhskel", encoding="utf-8"))
weights = json.load(open(src + "/default_weights.mhw", encoding="utf-8"))["weights"]

# ---------------------------------------------------------------- body shapes (stage 6): MakeHuman's macro targets
# A target file lists "vertex dx dy dz" (base.obj's numbering and axes, decimetres); a shape is the base plus a weighted
# sum of targets, as MakeHuman's own sliders mix them: a young man is its three "<ethnic>-male-young" targets at a third
# each (MakeHuman's default ethnic mix), and its muscle slider past average (0.5) adds
# "universal-male-young-maxmuscle-averageweight" at (muscle - 0.5) * 2, so 1 at the slider's top.
ETHNIC = {f"{e}-male-young": 1 / 3 for e in ("caucasian", "asian", "african")}
# Stage 6, second round: MakeHuman's per-region muscle shapes, the targets its own sliders for the shoulders, arms, chest,
# back and legs use (each "-incr" target is its slider at the top), plus its V-shape, buttocks, stomach-tone and neck-width
# shapes. (A third option blended in its heavier whole-body muscle shape, "maxmuscle-maxweight", its weight slider at
# three-quarters: it only made him thicker, an upper arm 9 cm over ANSUR II's mean, so it was dropped; so were the
# buttocks shape and half the V-shape, below.)
REGIONS = ["torso-muscle-pectoral-incr", "torso-muscle-dorsi-incr"] + [f"{s}-{r}-muscle-incr" for s in "lr" for r in ("upperarm-shoulder", "upperarm", "lowerarm", "upperleg", "lowerleg")]
def region(level, vshape, stomach, neck):
    return {**{t: level for t in REGIONS}, "torso-vshape-incr": vshape, "stomach-tone-incr": stomach, "neck-scale-horiz-incr": neck}
# Round two built A, "regular" (the muscle slider halfway from round one's man to the top, 0.75 of the whole muscle shape,
# the region shapes at half) and B, "built" (the slider at the top, the region shapes all the way), beside round one's
# "athletic" man (0.5, no region shapes). The V-shape stays at 0.3 and the buttocks shape is left out: at 0.6 the V-shape
# put the right shoulder blade's joint centre outside the skin in the row, and the buttocks shape squashed a groin edge to
# 0.02x in the squat (check.mjs); A at 0.5 stretched one armpit edge 10.6x in the row, 0.75 kept it at 7.6x.
# Round three: the owner picked B with the chest eased ("B, ease the chest", 2026-12-01), so only B is built, with its
# pectoral shape at three-quarters and at half beside it; round one's man and A are no longer built (their levels above).
def built(pectoral=1.0):
    return {**ETHNIC, "universal-male-young-maxmuscle-averageweight": 1.0, **region(1.0, 0.3, 1.0, 0.4), "torso-muscle-pectoral-incr": pectoral}
# Stage 7, second round: B at half chest with MakeHuman's shoulder-width shape ("measure-shoulder-dist-incr", its
# shoulder-distance slider; fetched alone into sources/measure-shoulder/, CC0) at two levels, set from trials at 0.5 and
# 1.0 (bideltoid breadth 51.9 and 54.2 cm, linear in the level, with the broader frame skin.mjs gives them): "builtWide"
# at ANSUR II's mean, 50.9 cm, and "builtWider" about 1.5 cm over it
def wide(level): return {**built(0.5), "measure-shoulder-dist-incr": level}
# Stage 9: the whole body brought to ANSUR II's men of our stature (design/anatomy/audit.mjs: the measures, their bands and
# how each is cut on the mesh). The weights below are the result of a search over the targets on disk, each 0 to 1, for
# the fewest and smallest measures out of band, each miss in deviations of the survey's spread (scratch descent, written
# up in design/muscle-visuals.md, Stage 9); none is set by eye. What it found: MakeHuman's heavier whole-body shape
# ("maxmuscle-maxweight") is the one target that fills the waist, hips, thighs, wrists and ankles toward the survey's men,
# who weigh 83.9 kg at this height; with it, the region muscle shapes of the arms, calves and back come off (they had put
# the calf 2 deviations and the chest's width 4.6 over), the buttocks shape goes in (the buttocks were 1.4 under), and
# the shoulders keep the deltoid shape. That left the wrist, waist and thigh under, so (with the owner's yes) six of
# MakeHuman's own girth targets were fetched into sources/measure-more/ (waist, hips, thigh, wrist, ankle, and the belly's
# "stomach-pregnant" shape) and the search run again with them: they do the filling, so the heavier shape drops. "fitted"
# takes it at 0.33 with the girth shapes for the waist, thighs, wrists and ankles and a little belly (every soft measure
# in band but the hand's round, which no target moves, and three within 0.07 deviations); "fittedLean" holds it to 0.2
# and keeps more of the region muscle shapes, so more muscle and less fat (the hips 0.3 deviations wide, the thigh and
# knee 0.2 under). The hips' girth target came out unused in both. Both keep MakeHuman's buttocks shape at 1.0: B's search
# first took it to 0.65, where the buttocks' cleft closed to 0.05 mm (two skin points meeting), so it is held at 1.0.
def whole(weight, pectoral, delt, upperarm, lowerarm, upperleg, lowerleg, neck, shoulder, buttocks=1.0, tone=0.0, waist=0.0, thigh=0.0, wrist=0.0, ankle=0.0, belly=0.0):
    limbs = {f"{s}-{r}-muscle-incr": w for s in "lr" for r, w in (("upperarm-shoulder", delt), ("upperarm", upperarm), ("lowerarm", lowerarm), ("upperleg", upperleg), ("lowerleg", lowerleg))}
    # the measure shapes (MakeHuman's own girth sliders, sources/measure-more/, CC0): each only where it is used
    more = {k: w for k, w in (("measure-waist-circ-incr", waist), ("measure-thigh-circ-incr", thigh), ("measure-wrist-circ-incr", wrist), ("measure-ankle-circ-incr", ankle), ("stomach-pregnant-incr", belly)) if w}
    return {**ETHNIC, "universal-male-young-maxmuscle-averageweight": 1 - weight, "universal-male-young-maxmuscle-maxweight": weight,
            "torso-muscle-pectoral-incr": pectoral, "torso-muscle-dorsi-incr": 0.0, **limbs, "torso-vshape-incr": 0.0,
            "stomach-tone-incr": tone, "neck-scale-horiz-incr": neck, "measure-shoulder-dist-incr": shoulder, "buttocks-volume-incr": buttocks, **more}
SHAPES = {"built": built(), "builtChest75": built(0.75), "builtChest50": built(0.5), "builtWide": wide(0.28), "builtWider": wide(0.61),
          "fitted": whole(0.33, 0.75, 1, 0, 0.3, 0, 0.1, 0, 0.1, tone=1, waist=0.2, thigh=0.6, wrist=0.4, ankle=0.15, belly=0.2),
          "fittedLean": whole(0.2, 0.4, 1, 0.35, 0.75, 0.4, 0.3, 0.15, 0.15, tone=0.4, waist=0.2, thigh=0.55, wrist=0.5, ankle=0.25, belly=0.2)}
# The woman (2026-12-02, a first look): MakeHuman's young woman, its three "<ethnic>-female-young" targets at a third
# each, with the same sliders as the man: the muscle slider past average adds "universal-female-young-maxmuscle-*" at
# (muscle - 0.5) * 2, split between its average and heavier weight as `weight` says; the region muscle shapes (not
# gendered) where named. Three builds, each set as a woman who trains, none exaggerated (no survey of women on disk to
# fit her to, as stage 9 fitted him: ANSUR II's women would be): "womanToned" the muscle slider at 0.7 and no region
# shapes (slim, trained); "womanAthletic" at the top, the shoulders and legs a little fuller and the stomach toned;
# "womanStrong" at the top with 45% of the heavier shape, fuller shoulders, arms, back, thighs and glutes (a lifter's build)
def woman(muscle, weight=0.0, delt=0.0, upperarm=0.0, dorsi=0.0, upperleg=0.0, lowerleg=0.0, tone=0.0, buttocks=0.0):
    m = (muscle - 0.5) * 2
    limbs = {f"{s}-{r}-muscle-incr": w for s in "lr" for r, w in (("upperarm-shoulder", delt), ("upperarm", upperarm), ("upperleg", upperleg), ("lowerleg", lowerleg)) if w}
    out = {**{f"{e}-female-young": 1 / 3 for e in ("caucasian", "asian", "african")}, "universal-female-young-maxmuscle-averageweight": m * (1 - weight), **limbs}
    for k, w in (("universal-female-young-maxmuscle-maxweight", m * weight), ("torso-muscle-dorsi-incr", dorsi), ("stomach-tone-incr", tone), ("buttocks-volume-incr", buttocks)):
        if w: out[k] = w
    return out
SHAPES.update({"womanToned": woman(0.7, tone=0.4), "womanAthletic": woman(1.0, delt=0.4, upperleg=0.35, lowerleg=0.25, tone=0.6, buttocks=0.3),
               "womanStrong": woman(1.0, weight=0.45, delt=0.8, upperarm=0.5, dorsi=0.4, upperleg=0.75, lowerleg=0.45, tone=0.4, buttocks=0.7)})
TARGET_DIRS = [src + "/targets/", src + "/../measure-shoulder/", src + "/../measure-more/"]
def target_file(name):
    for d in TARGET_DIRS:
        if __import__("os").path.exists(d + name + ".target"): return d + name + ".target"
    return TARGET_DIRS[0] + name + ".target"
def shaped(mix):
    out = [list(p) for p in V]
    for name, w in mix.items():
        with open(target_file(name), encoding="utf-8") as f:
            for line in f:
                t = line.split()
                if len(t) != 4 or line.startswith("#"): continue
                i, dx, dy, dz = int(t[0]), float(t[1]), float(t[2]), float(t[3])
                out[i][0] += w * dz * 10; out[i][1] += w * dy * 10; out[i][2] -= w * dx * 10
    return out
SHAPED = {n: shaped(m) for n, m in SHAPES.items()} if all(
    __import__("os").path.exists(target_file(t)) for m in SHAPES.values() for t in m) else {}

def joint(name, VV=V):
    idx = skel["joints"][name]; return tuple(sum(VV[i][k] for i in idx) / len(idx) for k in range(3))
def bones_of(VV): return {b: [joint(d["head"], VV), joint(d["tail"], VV)] for b, d in skel["bones"].items()}
BONES = bones_of(V)

# ---------------------------------------------------------------- MakeHuman's bones -> our influences
# Ours: pelvis, lumbar, thorax, neck, head; per side clavicle, scapula, humerus, forearm (elbow end), forearm2 (wrist
# end, which takes half the forearm's twist), hand, each finger bone (f<finger><bone>, 1 thumb to 5 little; for a grip),
# femur, tibia, foot. Spine: MakeHuman's spine05/04 lie below our L5/S1 joint, spine03 between it and T12/L1, spine02/01
# above (body.mjs's reader prints how far each pair of joints is apart).
def ours(b):
    m = re.match(r"^(.*)\.([LR])$", b); base, side = (m.group(1), m.group(2)) if m else (b, "")
    if base in ("root", "spine05", "spine04", "pelvis"): return "pelvis"
    if base == "spine03": return "lumbar"
    if base in ("spine02", "spine01", "breast"): return "thorax"
    if base.startswith("neck"): return "neck"
    if base in ("clavicle",): return "clavicle" + side
    if base == "shoulder01": return "scapula" + side
    if base.startswith("upperarm"): return "humerus" + side
    if base == "lowerarm01": return "forearm" + side
    if base == "lowerarm02": return "forearm2" + side
    if base in ("wrist",) or base.startswith("metacarpal"): return "hand" + side
    m2 = re.match(r"^finger(\d)-(\d)$", base)
    if m2: return "f" + m2.group(1) + m2.group(2) + side
    if base.startswith("upperleg"): return "femur" + side
    if base.startswith("lowerleg"): return "tibia" + side
    if base == "foot" or base.startswith("toe"): return "foot" + side
    if base in ("head", "jaw", "eye", "tongue00") or re.match(r"^(levator|oculi|orbicularis|oris|risorius|special|tongue)", base): return "head"
    raise SystemExit("no influence for bone " + b)
NAMES = sorted({ours(b) for b in weights})
GI = {n: i for i, n in enumerate(NAMES)}
W = [dict() for _ in V]
for b, lst in weights.items():
    g = GI[ours(b)]
    for i, w in lst:
        if i < len(W): W[i][g] = W[i].get(g, 0.0) + w

# ---------------------------------------------------------------- the body group alone, as triangles
used = sorted({i for f in faces for i in f}); remap = {o: n for n, o in enumerate(used)}
# the reduction runs on MakeHuman's whole muscle shape (round one's "more muscular" man), so the muscled forms keep the
# vertices they need; every shape then keeps the same vertices and triangles. Reducing on "built" instead moved today's
# body's vertices enough to fail two of its checks (a joint centre, the knee at the set-up), so the round-one choice stays
REDUCE_ON = shaped({**ETHNIC, "universal-male-young-maxmuscle-averageweight": 1.0}) if SHAPED else V
P = [list(REDUCE_ON[i]) for i in used]; WV = [W[i] for i in used]
def d2(a, b): return sum((P[a][k] - P[b][k]) ** 2 for k in range(3))
T = []
for f in faces:
    q = [remap[i] for i in f]
    if len(q) == 3: T.append(q)
    elif d2(q[0], q[2]) <= d2(q[1], q[3]): T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    else: T += [[q[0], q[1], q[3]], [q[1], q[2], q[3]]]

# ---------------------------------------------------------------- reduce
def sub(a, b): return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def normal(t):
    n = cross(sub(P[t[1]], P[t[0]]), sub(P[t[2]], P[t[0]])); l = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
    return [c / l for c in n] if l > 1e-12 else None
Q = [[0.0] * 10 for _ in P]
for t in T:
    n = normal(t)
    if not n: continue
    d = -sum(n[k] * P[t[0]][k] for k in range(3)); a, b, c = n
    plane = [a * a, a * b, a * c, a * d, b * b, b * c, b * d, c * c, c * d, d * d]
    for v in t:
        for k in range(10): Q[v][k] += plane[k]
def err(q, p):
    x, y, z = p
    return q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9]
alive = [True] * len(T); vf = [set() for _ in P]
for i, t in enumerate(T):
    for v in t: vf[v].add(i)
def nbrs(v): return {u for f in vf[v] for u in T[f] if u != v}
stamp = [0] * len(P); heap = []
def push(a, b):
    q = [Q[a][k] + Q[b][k] for k in range(10)]
    ca, cb = err(q, P[a]), err(q, P[b])
    keep, gone, c = (a, b, ca) if ca <= cb else (b, a, cb)
    heapq.heappush(heap, (c, keep, gone, stamp[keep], stamp[gone]))
for v in range(len(P)):
    for u in nbrs(v):
        if v < u: push(v, u)
count = len(P)
while count > target and heap:
    c, keep, gone, sk, sg = heapq.heappop(heap)
    if stamp[keep] != sk or stamp[gone] != sg: continue
    shared = vf[keep] & vf[gone]
    if len(nbrs(keep) & nbrs(gone)) != 2 or len(shared) != 2: continue      # the link condition: stays one closed sheet
    ok = True
    for f in vf[gone] - shared:                                              # no triangle may fold over or go flat
        t = T[f]; n0 = normal(t); t2 = [keep if v == gone else v for v in t]
        old = P[gone]; P[gone] = P[keep]; n1 = normal(t2); P[gone] = old
        if not n0 or not n1 or n0[0] * n1[0] + n0[1] * n1[1] + n0[2] * n1[2] < 0.3: ok = False; break
    if not ok: continue
    for f in shared: alive[f] = False; [vf[v].discard(f) for v in T[f]]
    for f in vf[gone]: T[f] = [keep if v == gone else v for v in T[f]]; vf[keep].add(f)
    vf[gone] = set(); Q[keep] = [Q[keep][k] + Q[gone][k] for k in range(10)]
    stamp[keep] += 1; stamp[gone] += 1; count -= 1
    for u in nbrs(keep): push(keep, u)

# ---------------------------------------------------------------- write
keepv = sorted({v for i, t in enumerate(T) if alive[i] for v in t}); nid = {o: n for n, o in enumerate(keepv)}
tris = [[nid[v] for v in t] for i, t in enumerate(T) if alive[i]]
def packed(VV):                                                              # one shape's positions, quantised
    pts = [VV[used[v]] for v in keepv]
    lo = [min(p[k] for p in pts) for k in range(3)]; hi = [max(p[k] for p in pts) for k in range(3)]
    step = [(hi[k] - lo[k]) / 65535 for k in range(3)]
    return lo, step, b"".join(struct.pack("<3H", *[round((p[k] - lo[k]) / step[k]) for k in range(3)]) for p in pts)
lo, step, pos = packed(V)
inf, wt = bytearray(), bytearray()
for v in keepv:
    top = sorted(WV[v].items(), key=lambda t: -t[1])[:4]; s = sum(w for _, w in top)
    q = [round(w / s * 255) for _, w in top]; q[0] += 255 - sum(q)
    top += [(0, 0.0)] * (4 - len(top)); q += [0] * (4 - len(q))
    inf += bytes(g for g, _ in top); wt += bytes(q)
idx = b"".join(struct.pack("<3H", *t) for t in tris)
b64 = lambda b: base64.b64encode(bytes(b)).decode()
r2 = lambda p: [round(c, 2) for c in p]
def needed(BB): return {b: [r2(BB[b][0]), r2(BB[b][1])] for b in sorted(BB) if not re.match(r"^(levator|oculi|orbicularis|oris|risorius|special|tongue|temporalis|eye|jaw|toe)", b)}
need = needed(BONES)
shapes = {}
for n, VV in SHAPED.items():
    slo, sstep, spos = packed(VV)
    shapes[n] = {"mix": {k: round(w, 4) for k, w in SHAPES[n].items()}, "lo": r2(slo), "step": [round(s, 8) for s in sstep], "pos": b64(spos), "bones": needed(bones_of(VV))}
women = {n: shapes.pop(n) for n in [n for n in shapes if n.startswith("woman")]}
with open(women_file, "w") as f:
    f.write("// Generated by tools/from-makehuman.py with body.mjs (see there). Do not edit: re-run the tool.\n")
    f.write("// The woman's shapes (2026-12-02, a first look, parked), body.mjs's vertices moved by MakeHuman's targets; women.mjs adds them.\n")
    f.write("export const WOMAN_SHAPES = " + json.dumps(women, separators=(",", ":")) + ";\n")
print("// Generated by tools/from-makehuman.py from MakeHuman's base mesh, default skeleton and its weights (all CC0;")
print("// copyright Data Collection AB, Joel Palmius, Jonas Hauquier). Do not edit: re-run the tool.")
print(f"// The body group only, reduced from {len(P)} vertices and {len(T)} triangles to {len(keepv)} and {len(tris)}.")
print("// Positions are MakeHuman's rest pose in our axes and cm, unfitted: figure.mjs fits them to our skeleton.")
if shapes: print("// shapes: the same vertices moved by MakeHuman's macro targets (sources/makehuman/targets/, CC0), each with its own bones.")
print("export const BODY_MESH = " + json.dumps({
    "vertices": len(keepv), "triangles": len(tris), "lo": r2(lo), "step": [round(s, 8) for s in step],
    "pos": b64(pos), "idx": b64(idx), "inf": b64(inf), "wt": b64(wt), "influences": NAMES, "bones": need, "shapes": shapes,
}, separators=(",", ":")) + ";")
print(f"{len(P)} -> {len(keepv)} vertices, {len(tris)} triangles", file=sys.stderr)
