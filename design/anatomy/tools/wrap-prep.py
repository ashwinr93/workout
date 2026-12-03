"""Route B, stage 1 (design/muscle-visuals.md, "Blender's man, route B"): MakeHuman's data for the wrap, as one JSON file
that tools/wrap-man.py (run inside Blender, for numpy and its BVH tree) reads. Pure Python, run with -I:

    python3 -I design/anatomy/tools/wrap-prep.py design/anatomy/sources/makehuman <shape> <out.json>

Writes, in our axes and cm (ours = (z, y, -x) * 10, as tools/from-makehuman.py): "base" (base.obj's vertices), "shaped"
(the same with <shape>'s targets added, the mix tools/from-makehuman.py's SHAPES gives that name), "group" (each vertex's
OBJ group name index into "groups"), "quads" (the body group's faces, vertex indices), "joints" (each .mhskel joint's
vertex list), "bones" (head, tail, parent per bone), "weights" (default_weights.mhw as it is: bone -> [[vertex, w], ...]).
Its SHAPES are read from tools/from-makehuman.py itself (the part that defines them), so a mix never has two copies.
"""
import json, os, sys

src, shape, out = sys.argv[1], sys.argv[2], sys.argv[3]
here = os.path.dirname(os.path.abspath(__file__))
code = open(os.path.join(here, "from-makehuman.py"), encoding="utf-8").read()
ns = {}
exec(code[code.index("ETHNIC = "):code.index("TARGET_DIRS = [")], ns)
mix = ns["SHAPES"][shape]
dirs = [src + "/targets/", src + "/../measure-shoulder/", src + "/../measure-more/"]

V, quads, groups, group, gi = [], [], [], [], None
with open(src + "/base.obj", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("v "):
            x, y, z = (float(t) for t in line.split()[1:4]); V.append([z * 10, y * 10, -x * 10]); group.append(-1)
        elif line.startswith("g "):
            name = line.split(None, 1)[1].strip()
            if name not in groups: groups.append(name)
            gi = groups.index(name)
        elif line.startswith("f "):
            f_ = [int(t.split("/")[0]) - 1 for t in line.split()[1:]]
            for i in f_:
                if group[i] < 0 or groups[group[i]] != "body": group[i] = gi
            if groups[gi] == "body": quads.append(f_)
S = [list(p) for p in V]
for name, w in mix.items():
    path = next((d + name + ".target" for d in dirs if os.path.exists(d + name + ".target")), None)
    if not path: raise SystemExit("missing target " + name)
    with open(path, encoding="utf-8") as f:
        for line in f:
            t = line.split()
            if len(t) != 4 or line.startswith("#"): continue
            i, dx, dy, dz = int(t[0]), float(t[1]), float(t[2]), float(t[3])
            S[i][0] += w * dz * 10; S[i][1] += w * dy * 10; S[i][2] -= w * dx * 10
skel = json.load(open(src + "/default.mhskel", encoding="utf-8"))
weights = json.load(open(src + "/default_weights.mhw", encoding="utf-8"))["weights"]
bones = {b: {"head": d["head"], "tail": d["tail"], "parent": d["parent"]} for b, d in skel["bones"].items()}
json.dump({"shape": shape, "mix": mix, "base": V, "shaped": S, "groups": groups, "group": group, "quads": quads,
           "joints": skel["joints"], "bones": bones, "weights": weights}, open(out, "w"))
print("wrote", out, len(V), "vertices,", len(quads), "body quads,", len(mix), "targets")
