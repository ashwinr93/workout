# Route B: the scan man's hands kept as ours (tools/wrap-man.py's "hands" kept part), and nothing else of the wrap moved.
# His hands do not wrap cleanly: on the wrap without kept hands, our ring and little fingertips find no place on his
# curled, closed fingers (wrap.json landmarks_missing finger4/finger5, both sides; 517 triangles turned over in the
# fingers), so our ring finger is pulled across his ring and little fingers and our little finger is squeezed to a
# sliver along its bone: a hand of three fingers and a thumb, which reads as a claw when it is laid flat (the row's
# supporting hand on the bench). A wrap with the hands kept ("hands,feet") rides each of our hands whole on his wrapped
# wrist; but the wrap is one smooth field solved over the whole body, so that run also moves his lower legs and feet by
# up to 1.9 cm (more than 0.1 cm at 591 points away from the hands). So this takes the hands from the hands-kept wrap and
# everything else from the wrap as it was, joined over wrap-man.py's own blend for a kept part (the hand's and fingers'
# weights, spread 12 rounds over the mesh and eased): where that blend is 0 every line of the target is the first
# wrap's, byte for byte.
#   python3 design/anatomy/tools/keep-hands.py <mh json> <wrap dir, hands wrapped> <wrap dir, hands kept> <out dir>
# e.g. sources/blender/export/mh-fittedLean.json, wrap-sb (feet kept), wrap-sbh (hands,feet kept) -> wrap-sbk.
# Writes the out dir as wrap-man.py would: blenderman-wrap.target, wrap-rest/-wrapped/-posed.f32, wrap-him.f32 and
# wrap-him.tri.u32 (links to the first's), wrap.json (the first's, "hands" added to kept, the join recorded), and
# wrap-kept.f32 (the blend, one float per MakeHuman vertex: tools/bake-normals.py fades his definition out there, as it
# does on our kept head and feet).
import sys, os, json, re
import numpy as np

mh_path, a_dir, b_dir, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
mh = json.load(open(mh_path))
S0 = np.array(mh["shaped"], np.float64); NV = len(S0)
quads = mh["quads"]
tris = np.array([t for q in quads for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))] if len(quads[0]) == 4 else quads, np.int64)
body = np.unique(tris); isbody = np.zeros(NV, bool); isbody[body] = True
A_json, B_json = json.load(open(os.path.join(a_dir, "wrap.json"))), json.load(open(os.path.join(b_dir, "wrap.json")))
if "hands" in A_json["kept"] or "hands" not in B_json["kept"]: raise SystemExit("want the first wrap with the hands wrapped, the second with them kept")
if sorted(set(A_json["kept"]) | {"hands"}) != sorted(B_json["kept"]) or A_json["options"] != B_json["options"] or A_json["level"] != B_json["level"]:
    raise SystemExit("the two wraps differ in more than the kept hands")

# the blend: wrap-man.py's for a kept part (the sum of the hand's and fingers' weights, spread over 12 rounds, eased)
r = np.zeros(NV)
for b, lst in mh["weights"].items():
    m = re.match(r"^(.*)\.([LR])$", b); base = m.group(1) if m else b
    if base == "wrist" or base.startswith("metacarpal") or re.match(r"^finger\d-\d$", base):
        for i, w in lst:
            if i < NV: r[i] += w
bi = {int(v): k for k, v in enumerate(body)}; nb_ = len(body)
E = np.unique(np.sort(np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]), 1), axis=0)
e0 = np.array([bi[i] for i in E[:, 0]]); e1 = np.array([bi[i] for i in E[:, 1]])
deg = np.bincount(e0, minlength=nb_) + np.bincount(e1, minlength=nb_)
rig = np.clip(r[body], 0, 1)
for _ in range(12):
    acc = np.bincount(e0, rig[e1], nb_) + np.bincount(e1, rig[e0], nb_); rig = 0.5 * rig + 0.5 * acc / np.maximum(deg, 1)
rig = np.clip(rig, 0, 1); rig = rig * rig * (3 - 2 * rig)
s = np.zeros(NV); s[body] = rig
# the helper vertices (the joints inside, the tights, hair, eyes): the blend of the nearest body point
helpers = np.nonzero(~isbody)[0]; Sb = S0[body]
for k in range(0, len(helpers), 512):
    h = helpers[k:k + 512]; d = ((S0[h, None, :] - Sb[None]) ** 2).sum(2); s[h] = rig[d.argmin(1)]
s[s < 1e-9] = 0
# the joints (helper points whose mean places a bone's end): only the hand's own (fingers, metacarpals) follow the kept
# hand; the wrist and every joint above it stay the first wrap's. skin.mjs fits the arm's segments from them (the
# elbow's hinge is the cross of upper arm and forearm, nearly straight at rest), so the wrist's 0.3 cm in the kept-hands
# wrap turned his upper arm's skin about its bone, up to 1.4 cm, in every pose
hand_j, other_j = set(), set()
for b, bn in mh["bones"].items():
    for end in ("head", "tail"):
        (hand_j if re.match(r"^(finger\d-\d|metacarpal\d)\.[LR]$", b) else other_j).update(mh["joints"][bn[end]])
for i in hand_j | other_j:
    if not isbody[i]: s[i] = 1.0 if i in hand_j and i not in other_j else 0.0

# the target: each line the first wrap's where the blend is 0, else the two joined
def read_target(p):
    head, off = [], {}
    for line in open(p):
        if line.startswith("#"): head.append(line); continue
        i, *d = line.split(); off[int(i)] = (line, np.array([float(x) for x in d]))
    return head, off
ha, ta = read_target(os.path.join(a_dir, "blenderman-wrap.target")); _, tb_ = read_target(os.path.join(b_dir, "blenderman-wrap.target"))
z = (None, np.zeros(3)); joined = 0
with open(os.path.join(out, "blenderman-wrap.target"), "w") as f:
    for line in ha: f.write(line)
    for i in range(NV):
        la, da = ta.get(i, z); _, db = tb_.get(i, z)
        if s[i] == 0:
            if la: f.write(la)
            continue
        d = da + s[i] * (db - da); joined += 1
        if np.abs(d).sum() > 1e-6: f.write("%d %.6f %.6f %.6f\n" % (i, d[0], d[1], d[2]))
for name in ("wrap-rest.f32", "wrap-wrapped.f32", "wrap-posed.f32"):
    Xa = np.fromfile(os.path.join(a_dir, name), np.float32).reshape(-1, 3).astype(np.float64)
    Xb = np.fromfile(os.path.join(b_dir, name), np.float32).reshape(-1, 3).astype(np.float64)
    (Xa + s[:, None] * (Xb - Xa)).astype(np.float32).tofile(os.path.join(out, name))
for name in ("wrap-him.f32", "wrap-him.tri.u32"):
    p = os.path.join(out, name)
    if os.path.lexists(p): os.remove(p)
    os.symlink(os.path.relpath(os.path.join(a_dir, name), out), p)
s.astype(np.float32).tofile(os.path.join(out, "wrap-kept.f32"))
REC = dict(A_json); REC["kept"] = B_json["kept"]
REC["hands_kept_from"] = {"hands_wrapped": os.path.basename(os.path.normpath(a_dir)), "hands_kept": os.path.basename(os.path.normpath(b_dir)),
                          "joined": joined, "whole_hand": int((s > 0.999).sum()), "blend_reaches": int((s > 0).sum()),
                          "landmarks_missing_before": A_json.get("landmarks_missing"),
                          "note": "the other numbers here are the hands-wrapped wrap's (its fingers' turned triangles included)"}
REC.pop("landmarks_missing", None)
json.dump(REC, open(os.path.join(out, "wrap.json"), "w"), indent=1)
print("keep-hands: %d points joined (%d wholly the kept hands'), the rest of the target the first wrap's" % (joined, (s > 0.999).sum()))
