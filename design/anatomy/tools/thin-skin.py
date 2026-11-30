"""The scanned man's skin (BodyParts3D FMA7163, "skin"), thinned for stage 6's wrapped body (tools/wrap-scan.mjs).

    python3 -I design/anatomy/tools/thin-skin.py design/anatomy/sources/bodyparts3d/obj/FMA7163.obj 1.1 design/anatomy/sources/bodyparts3d/thinned/skin7163.json

BodyParts3D, Copyright(C) 2010-2011 The Database Center for Life Science licensed under CC Attribution-Share Alike 2.1 Japan.
Needs numpy (the user's own site-packages, added to the path below, since -I leaves them out).
Welds repeated positions, makes the winding consistent (breadth-first across shared edges, each piece then turned so
its signed volume is positive), keeps the outer of the two closed skins the file holds (one is about 2 mm inside the
other), thins by vertex clustering on a grid of <cell> cm, and writes our axes and cm:
ours = (-y, z, -x) / 10, the same turn tools/from-bodyparts3d.py uses.
"""
import os, sys; sys.path.append(os.path.expanduser("~/Library/Python/3.14/lib/python/site-packages"))
import json, collections, numpy as np
src, cell, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
V, F = [], []
with open(src, encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("v "): V.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("f "): F.append([int(t.split("/")[0]) - 1 for t in line.split()[1:4]])
V, F = np.array(V), np.array(F)
key, inv = np.unique(np.round(V, 3), axis=0, return_inverse=True); inv = inv.reshape(-1)
V = key; F = inv[F]
F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
print("welded", len(V), "vertices", len(F), "triangles", file=sys.stderr)
E = collections.defaultdict(list)
for i, (a, b, c) in enumerate(F.tolist()):
    for x, y in ((a, b), (b, c), (c, a)): E[(min(x, y), max(x, y))].append((i, x, y))
print("boundary edges", sum(1 for v in E.values() if len(v) == 1), "over-used", sum(1 for v in E.values() if len(v) > 2), file=sys.stderr)
flip = np.zeros(len(F), bool); seen = np.zeros(len(F), bool); comp = np.full(len(F), -1); nc = 0
Fl = F.tolist()
for s in range(len(F)):
    if seen[s]: continue
    seen[s] = True; comp[s] = nc; q = collections.deque([s])
    while q:
        i = q.popleft(); a, b, c = Fl[i]
        if flip[i]: a, b, c = a, c, b
        for x, y in ((a, b), (b, c), (c, a)):
            for j, u, v in E[(min(x, y), max(x, y))]:
                if j == i or seen[j] or len(E[(min(x, y), max(x, y))]) != 2: continue
                seen[j] = True; comp[j] = nc
                flip[j] = (u == x and v == y)          # same direction as ours: j must be turned over
                q.append(j)
    nc += 1
F2 = F.copy(); F2[flip] = F2[flip][:, [0, 2, 1]]
P = V[F2]; vol = np.einsum("ij,ij->i", P[:, 0], np.cross(P[:, 1], P[:, 2])) / 6
for k in range(nc):
    m = comp == k
    if vol[m].sum() < 0: F2[m] = F2[m][:, [0, 2, 1]]
sizes = np.bincount(comp); print("pieces", nc, "largest", sorted(sizes.tolist())[-5:], file=sys.stderr)
# the file is two closed skins, one about 2 mm inside the other: keep the one with the larger volume (the outer)
P = V[F2]; vols = np.bincount(comp, np.einsum("ij,ij->i", P[:, 0], np.cross(P[:, 1], P[:, 2])) / 6)
F2 = F2[comp == int(np.argmax(np.abs(vols)))]
# ours, cm
W = np.stack([-V[:, 1], V[:, 2], -V[:, 0]], 1) / 10
c = np.floor(W / cell).astype(np.int64); ck, cid = np.unique(c, axis=0, return_inverse=True); cid = cid.reshape(-1)
cnt = np.bincount(cid); R = np.stack([np.bincount(cid, W[:, k]) / cnt for k in range(3)], 1)
T = cid[F2]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
T = np.unique(T, axis=0)
used = np.unique(T); remap = np.full(len(R), -1); remap[used] = np.arange(len(used)); T = remap[T]; R = R[used]
print("thinned", len(R), "vertices", len(T), "triangles; height", round(float(R[:, 1].max() - R[:, 1].min()), 1), "cm", file=sys.stderr)
json.dump({"pos": np.round(R, 2).reshape(-1).tolist(), "idx": T.reshape(-1).tolist()}, open(out, "w"))
