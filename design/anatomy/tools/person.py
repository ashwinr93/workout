"""Stage 7: the whole body at MakeHuman's own resolution, with its texture coordinates, and the head's pieces (hair,
eyebrows, eyes, eyelashes) fitted to it (design/anatomy/person-body.mjs, person-head.mjs).

    python3 -I design/anatomy/tools/person.py <sources/makehuman> <shape> <hair> body > design/anatomy/person-body.mjs
    python3 -I design/anatomy/tools/person.py <sources/makehuman> <shape> <hair> head > design/anatomy/person-head.mjs
    python3 -I design/anatomy/tools/person.py <sources/makehuman> builtChest50 <kind>/<name> piece > design/anatomy/person-piece-<name>.mjs
      (step 5: another of MakeHuman's pieces alone, hair/short01 or eyebrows/eyebrow003, in the head's shape, for the finish)
(two files, so a page that draws only the head's pieces on the reduced body, body.mjs, loads only those)

Reads, besides what tools/from-makehuman.py reads (base.obj, the default skeleton's weights, the macro targets):
  system-assets/hair/<hair>/<hair>.mhclo + .obj           MakeHuman system assets, every item CC0 (the asset pack's
  system-assets/eyebrows/eyebrow001/eyebrow001.mhclo + .obj  zip, makehuman_system_assets_cc0.zip; copyright Data
  system-assets/eyes/low-poly/low-poly.mhclo + .obj          Collection AB, Joel Palmius, Jonas Hauquier)
  system-assets/eyelashes/eyelashes01/eyelashes01.mhclo + .obj
The formats are read as the files show them: an .mhclo lists, for each vertex of its .obj, either one base-mesh vertex
(that vertex exactly) or three base-mesh vertices, three weights and an offset; the vertex is the weighted sum plus the
offset, the offset scaled on each axis by how far apart two named base-mesh vertices are now against `dist` then (the
x_scale / y_scale / z_scale lines). Base-mesh vertices count from the top of base.obj, helpers included, so the pieces
follow the shape's targets as the skin does.

What it writes, all in MakeHuman's rest pose, in our axes and cm (ours = (z, y, -x) * 10), unfitted (skin.mjs fits):
  body   every vertex of the "body" group, the shape's positions (no reduction); its texture coordinates, one per
         corner: where a seam runs, a vertex has two or more, so the drawing splits it there (`corners`: each one's
         vertex and coordinates); its triangles over the corners (each quad split along its shorter diagonal); each
         vertex's four strongest influences, gathered as tools/from-makehuman.py gathers them
  pieces each piece's vertices (split the same way), triangles and influences: a piece vertex takes its reference
         vertices' weights, mixed by its own weights (so the hair at the nape moves with the neck)
"""
import base64, json, math, os, re, struct, sys

src, shape_name, hair, part = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
assets = src + "/system-assets"

# ---------------------------------------------------------------- the base mesh, MakeHuman's own axes (decimetres)
V, VT, faces, group = [], [], [], None
with open(src + "/base.obj", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("v "): V.append([float(t) for t in line.split()[1:4]])
        elif line.startswith("vt "): VT.append([float(t) for t in line.split()[1:3]])
        elif line.startswith("g "): group = line.split(None, 1)[1].strip()
        elif line.startswith("f ") and group == "body":
            faces.append([(int(t.split("/")[0]) - 1, int(t.split("/")[1]) - 1) for t in line.split()[1:]])
weights = json.load(open(src + "/rigs/default_weights.mhw" if os.path.exists(src + "/rigs/default_weights.mhw") else src + "/default_weights.mhw", encoding="utf-8"))["weights"]

# ---------------------------------------------------------------- the shape (the same mixes as tools/from-makehuman.py)
ETHNIC = {f"{e}-male-young": 1 / 3 for e in ("caucasian", "asian", "african")}
REGIONS = ["torso-muscle-pectoral-incr", "torso-muscle-dorsi-incr"] + [f"{s}-{r}-muscle-incr" for s in "lr" for r in ("upperarm-shoulder", "upperarm", "lowerarm", "upperleg", "lowerleg")]
def region(level, vshape, stomach, neck):
    return {**{t: level for t in REGIONS}, "torso-vshape-incr": vshape, "stomach-tone-incr": stomach, "neck-scale-horiz-incr": neck}
def built(pectoral=1.0):
    return {**ETHNIC, "universal-male-young-maxmuscle-averageweight": 1.0, **region(1.0, 0.3, 1.0, 0.4), "torso-muscle-pectoral-incr": pectoral}
def wide(level): return {**built(0.5), "measure-shoulder-dist-incr": level}     # stage 7, round two (from-makehuman.py)
# Stage 9's shapes (tools/from-makehuman.py says how they were found)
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
MIX = SHAPES[shape_name]
def target_file(name):
    for d in (src + "/targets/", src + "/../measure-shoulder/", src + "/../measure-more/"):
        if os.path.exists(d + name + ".target"): return d + name + ".target"
    raise SystemExit("no target " + name)
S = [list(p) for p in V]
for name, w in MIX.items():
    with open(target_file(name), encoding="utf-8") as f:
        for line in f:
            t = line.split()
            if len(t) != 4 or line.startswith("#"): continue
            i = int(t[0])
            for k in range(3): S[i][k] += w * float(t[1 + k])
ours = lambda p: (p[2] * 10, p[1] * 10, -p[0] * 10)

# ---------------------------------------------------------------- influences (as tools/from-makehuman.py)
def influence(b):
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
NAMES = sorted({influence(b) for b in weights})
GI = {n: i for i, n in enumerate(NAMES)}
W = [dict() for _ in V]
for b, lst in weights.items():
    g = GI[influence(b)]
    for i, w in lst:
        if i < len(W): W[i][g] = W[i].get(g, 0.0) + w
def top4(d):
    top = sorted(d.items(), key=lambda t: -t[1])[:4]; s = sum(w for _, w in top)
    if s <= 0: top, s = [(GI["head"], 1.0)], 1.0
    q = [round(w / s * 255) for _, w in top]; q[0] += 255 - sum(q)
    top += [(0, 0.0)] * (4 - len(top)); q += [0] * (4 - len(q))
    return [g for g, _ in top], q

# ---------------------------------------------------------------- packing
b64 = lambda b: base64.b64encode(bytes(b)).decode()
def packpos(pts):
    lo = [min(p[k] for p in pts) for k in range(3)]; hi = [max(p[k] for p in pts) for k in range(3)]
    step = [max(hi[k] - lo[k], 1e-6) / 65535 for k in range(3)]
    return {"lo": [round(c, 3) for c in lo], "step": [round(s, 9) for s in step],
            "pos": b64(b"".join(struct.pack("<3H", *[round((p[k] - lo[k]) / step[k]) for k in range(3)]) for p in pts))}
def packuv(uvs):
    for u, v in uvs:
        if not (-0.005 <= u <= 1.005 and -0.005 <= v <= 1.005): raise SystemExit("uv outside 0..1")      # short04: three at 1.003, clamped
    return b64(b"".join(struct.pack("<2H", round(min(max(u, 0), 1) * 65535), round(min(max(v, 0), 1) * 65535)) for u, v in uvs))
def triangles(poly, P):
    if len(poly) == 3: return [poly]
    d2 = lambda a, b: sum((P[a][k] - P[b][k]) ** 2 for k in range(3))
    q = poly
    return [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] if d2(q[0], q[2]) <= d2(q[1], q[3]) else [[q[0], q[1], q[3]], [q[1], q[2], q[3]]]

# ---------------------------------------------------------------- the body
used = sorted({v for f in faces for v, _ in f}); vid = {o: n for n, o in enumerate(used)}
corner, corners = {}, []
def corner_of(v, t):
    key = (v, t)
    if key not in corner: corner[key] = len(corners); corners.append(key)
    return corner[key]
tris = []
for f in faces:
    cs = [corner_of(v, t) for v, t in f]
    P = {c: ours(S[corners[c][0]]) for c in cs}
    tris += triangles(cs, P)
inf, wt = bytearray(), bytearray()
for v in used:
    g, q = top4(W[v]); inf += bytes(g); wt += bytes(q)
body = {"vertices": len(used), "corners": len(corners), "triangles": len(tris), **packpos([ours(S[v]) for v in used]),
        "corner": b64(b"".join(struct.pack("<H", vid[v]) for v, _ in corners)), "uv": packuv([VT[t] for _, t in corners]),
        "idx": b64(b"".join(struct.pack("<3H", *t) for t in tris)), "inf": b64(inf), "wt": b64(wt)}

# ---------------------------------------------------------------- the pieces (MakeHuman's .mhclo)
def piece(path, texture):
    d = os.path.dirname(path); head, refs, scale, obj = True, [], {}, None
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            t = line.split()
            if not t or t[0].startswith("#"): continue
            if head:
                if t[0] == "obj_file": obj = t[1]
                elif t[0] in ("x_scale", "y_scale", "z_scale"): scale[t[0][0]] = (int(t[1]), int(t[2]), float(t[3]))
                elif t[0] == "verts": head = False
                continue
            if not t[0].isdigit(): continue          # a keyword after "verts" (short04 lists its material there)
            if len(t) == 1: refs.append(([int(t[0])], [1.0], [0.0, 0.0, 0.0]))
            elif len(t) >= 9: refs.append(([int(x) for x in t[0:3]], [float(x) for x in t[3:6]], [float(x) for x in t[6:9]]))
            else: break
    k = {a: abs(S[i][n] - S[j][n]) / dist for n, a in enumerate("xyz") for (i, j, dist) in [scale[a]]}
    pv, pt, pf = [], [], []
    with open(os.path.join(d, os.path.basename(obj)), encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("v "): pv.append(None)
            elif line.startswith("vt "): pt.append([float(x) for x in line.split()[1:3]])
            elif line.startswith("f "): pf.append([(int(x.split("/")[0]) - 1, int(x.split("/")[1]) - 1) for x in line.split()[1:]])
    if len(refs) != len(pv): raise SystemExit(f"{path}: {len(refs)} references for {len(pv)} vertices")
    pos, inf, wt = [], bytearray(), bytearray()
    for vs, ws, off in refs:
        p = [sum(w * S[v][n] for v, w in zip(vs, ws)) + off[n] * k["xyz"[n]] for n in range(3)]
        pos.append(ours(p))
        d2 = {}
        for v, w in zip(vs, ws):
            for g, x in W[v].items(): d2[g] = d2.get(g, 0.0) + w * x
        g, q = top4(d2); inf += bytes(g); wt += bytes(q)
    corner, corners, tris = {}, [], []
    for f in pf:
        cs = []
        for v, t in f:
            if (v, t) not in corner: corner[(v, t)] = len(corners); corners.append((v, t))
            cs.append(corner[(v, t)])
        tris += triangles(cs, {c: pos[corners[c][0]] for c in cs})
    return {"vertices": len(pos), "corners": len(corners), "triangles": len(tris), **packpos(pos),
            "corner": b64(b"".join(struct.pack("<H", v) for v, _ in corners)), "uv": packuv([pt[t] for _, t in corners]),
            "idx": b64(b"".join(struct.pack("<3H", *t) for t in tris)), "inf": b64(inf), "wt": b64(wt), "texture": texture}

if part == "piece":                                   # step 5: one other piece alone (hair/short01, eyebrows/eyebrow003)
    kind, name = hair.split("/")
    pieces = {"piece": piece(f"{assets}/{kind}/{name}/{name}.mhclo", f"{kind}-{name}")}
    print("// Generated by tools/person.py from MakeHuman's system asset " + hair + " (CC0; copyright Data Collection AB, Joel Palmius,")
    print("// Jonas Hauquier). Do not edit: re-run the tool. Shape: " + shape_name + ". MakeHuman's rest pose in our axes and cm, unfitted.")
else: pieces = {
    "hair": piece(f"{assets}/hair/{hair}/{hair}.mhclo", "hair"),
    "brows": piece(f"{assets}/eyebrows/eyebrow001/eyebrow001.mhclo", "brows"),
    "eyes": piece(f"{assets}/eyes/low-poly/low-poly.mhclo", "eyes"),
    "lashes": piece(f"{assets}/eyelashes/eyelashes01/eyelashes01.mhclo", "lashes"),
}
if part != "piece":
    print("// Generated by tools/person.py from MakeHuman's base mesh, default skeleton and weights, macro targets and system")
    print("// assets (hair " + hair + ", eyebrow001, low-poly eyes, eyelashes01), all CC0; copyright Data Collection AB, Joel Palmius,")
    print("// Jonas Hauquier. Do not edit: re-run the tool. Shape: " + shape_name + ". MakeHuman's rest pose in our axes and cm, unfitted.")
if part == "piece": print("export const PERSON_PIECE = " + json.dumps({"shape": shape_name, "kind": kind, "name": name, "influences": NAMES, "piece": pieces["piece"]}, separators=(",", ":")) + ";")
elif part == "body": print("export const PERSON_BODY = " + json.dumps({"shape": shape_name, "influences": NAMES, "body": body}, separators=(",", ":")) + ";")
else: print("export const PERSON_HEAD = " + json.dumps({"shape": shape_name, "hair": hair, "influences": NAMES, "pieces": pieces}, separators=(",", ":")) + ";")
if part != "piece": print(f"body {len(used)} vertices, {len(corners)} corners, {len(tris)} triangles; " + ", ".join(f"{n} {p['vertices']}v {p['triangles']}t" for n, p in pieces.items()), file=sys.stderr)
