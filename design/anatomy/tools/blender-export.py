# Blender's Human Base Meshes bundle (sources/blender/, CC0): the realistic man, his eyes and the realistic skeleton,
# exported as plain arrays for tools/blender-man.mjs (options/blender-man.html, an assessment). Run inside Blender only:
#   Blender -b --factory-startup --disable-autoexec <bundle .blend> --python design/anatomy/tools/blender-export.py -- <out dir> <level>
# <level>: the man's Multires level evaluated (0..3; 3 is his highest sculpt level). Writes, in Blender's metres, z up,
# his front toward -y: <name>.json (counts, bounds) beside <name>.pos.f32 (vertices x,y,z), .tri.u32 (triangles over
# the corners), .corner.u32 (each corner's vertex), .uv.f32 (each corner's u,v). The skeleton is written where the
# file keeps it (beside him, not inside him) with its own bounds.
import bpy, sys, json, os
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
out, level = argv[0], int(argv[1])
os.makedirs(out, exist_ok=True)
dg = bpy.context.evaluated_depsgraph_get()

def dump(name, objs):
    P, T, C, U, n0, c0 = [], [], [], [], 0, 0
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles()
        nv, nl, nt = len(me.vertices), len(me.loops), len(me.loop_triangles)
        co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        M = np.array(o.matrix_world, np.float32); co = co @ M[:3, :3].T + M[:3, 3]
        lv = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", lv)
        uv = np.zeros(nl * 2, np.float32)
        if me.uv_layers.active: me.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        # corners: one per distinct (vertex, uv) pair
        key = np.round(uv * 65535).astype(np.int64)
        k = lv.astype(np.int64) * (1 << 34) + key[:, 0] * (1 << 17) + key[:, 1]
        uniq, first, inv = np.unique(k, return_index=True, return_inverse=True)
        lt = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("loops", lt)
        P.append(co); C.append(lv[first] + n0); U.append(uv[first]); T.append(inv[lt] + c0)
        n0 += nv; c0 += len(uniq); e.to_mesh_clear()
    P = np.concatenate(P); T = np.concatenate(T).astype(np.uint32); C = np.concatenate(C).astype(np.uint32); U = np.concatenate(U).astype(np.float32)
    for ext, a in (("pos.f32", P.astype(np.float32)), ("tri.u32", T), ("corner.u32", C), ("uv.f32", U)): a.tofile(os.path.join(out, f"{name}.{ext}"))
    info = {"vertices": int(len(P)), "corners": int(len(C)), "triangles": int(len(T) // 3), "lo": P.min(0).tolist(), "hi": P.max(0).tolist(), "objects": [o.name for o in objs]}
    json.dump(info, open(os.path.join(out, name + ".json"), "w"), indent=1); print("EXPORT", name, info["vertices"], info["triangles"], [round(x, 3) for x in info["lo"]], [round(x, 3) for x in info["hi"]])

man = bpy.data.objects["GEO-body_male_realistic"]
for m in man.modifiers:
    if m.type == "MULTIRES": m.levels = level
dg.update()
dump(f"man-l{level}", [man])
dump("eyes", [bpy.data.objects["GEO-body_male_realistic.eye.L"], bpy.data.objects["GEO-body_male_realistic.eye.R"]])
dump("skeleton", [o for o in bpy.data.collections["Skeleton - Realistic"].objects if o.type == "MESH"])
