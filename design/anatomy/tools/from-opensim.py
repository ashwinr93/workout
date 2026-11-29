"""Writes gait2392.mjs (stdout) and bones.mjs: the muscle paths, knee geometry and bone surfaces of the OpenSim
Gait 2392 model (Delp et al. 1990; CC BY 3.0) and the arm of the Arm26 model, moved into this project's coordinates
and scaled to de Leva's segment lengths.

    curl -o gait2392.osim https://raw.githubusercontent.com/opensim-org/opensim-models/master/Models/Gait2392_Simbody/gait2392_thelen2003muscle.osim
    curl -o arm26.osim https://raw.githubusercontent.com/opensim-org/opensim-models/master/Models/Arm26/arm26.osim
    mkdir Geometry; for f in $(grep -oh '<mesh_file>[^<]*' gait2392.osim arm26.osim | sed 's/.*>//' | sort -u); do
      curl -o Geometry/$f https://raw.githubusercontent.com/opensim-org/opensim-models/master/Geometry/$f; done
    python3 -I tools/from-opensim.py gait2392.osim arm26.osim Geometry bones.mjs > gait2392.mjs

The arm model (Arm26, adapted by the OpenSim team from Holzbaur's upper-limb model; CC BY 3.0) gives the biceps,
the shoulder blade, collarbone, upper arm, forearm and hand bones.

Nothing here is typed by hand: every number in gait2392.mjs and bones.mjs is read from the model files, and each
bone is moved by exactly the shift, unit and scale its body's muscle points get, so bones and paths stay registered.
The model's axes are already ours (X forward, Y up, Z to the person's right), in metres.
Ours: cm, origin midway between the hip joint centres, standing in the anatomical position.
The .vtp mesh files are read as data only (their XML text is parsed; nothing in them is run).
"""
import math, re, sys

src = open(sys.argv[1]).read()
THIGH, SHANK = 42.22, 44.03          # de Leva 1996, males: HJC-KJC and KJC-AJC, cm

def joint(name, frame):
    j = re.search(r'<CustomJoint name="%s">(.*?)</CustomJoint>' % name, src, re.S).group(1)
    f = re.search(r'<PhysicalOffsetFrame name="%s">.*?<translation>([^<]+)</translation>' % frame, j, re.S)
    return [float(v) for v in f.group(1).split()]

def table(block):
    xs = re.search(r'<x>([^<]+)</x>', block); ys = re.search(r'<y>([^<]+)</y>', block)
    return [float(v) for v in xs.group(1).split()], [float(v) for v in ys.group(1).split()]

def at(xs, ys, x):                    # linear interpolation (the model uses splines through the same points)
    if x <= xs[0]: return ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            t = (x - xs[i - 1]) / (xs[i] - xs[i - 1]); return ys[i - 1] + t * (ys[i] - ys[i - 1])
    return ys[-1]

hip = joint('hip_r', 'pelvis_offset')                 # hip joint centre in the pelvis frame (origin: midpoint of the ASISs)
ankle = joint('ankle_r', 'tibia_r_offset')
knee = re.search(r'<CustomJoint name="knee_r">(.*?)</CustomJoint>', src, re.S).group(1)
tx = table(re.search(r'<TransformAxis name="translation1">(.*?)</TransformAxis>', knee, re.S).group(1))
ty = table(re.search(r'<TransformAxis name="translation2">(.*?)</TransformAxis>', knee, re.S).group(1))
knee0 = [at(*tx, 0), at(*ty, 0)]
sf = THIGH / (100 * math.hypot(*knee0))               # femur scale
st = SHANK / (100 * abs(ankle[1]))                    # tibia scale
HJC = [0, 0, round(100 * hip[2], 2)]
KNEE0 = [100 * sf * knee0[0], 100 * sf * knee0[1], HJC[2]]
r2 = lambda v: round(v + 0.0, 2)

def to_global(body, p):
    if body == 'pelvis': return [r2(100 * (p[0] - hip[0])), r2(100 * (p[1] - hip[1])), r2(100 * p[2])]
    if body == 'femur_r': return [r2(100 * sf * p[0]), r2(100 * sf * p[1]), r2(HJC[2] + 100 * sf * p[2])]
    if body == 'tibia_r': return [r2(KNEE0[0] + 100 * st * p[0]), r2(KNEE0[1] + 100 * st * p[1]), r2(KNEE0[2] + 100 * st * p[2])]
    raise SystemExit('unexpected body ' + body)

SEG = {'pelvis': 'pelvis', 'femur_r': 'femur', 'tibia_r': 'tibia'}
MUSCLES = ['glut_max1', 'glut_max2', 'glut_max3', 'glut_med1', 'glut_med2', 'glut_med3', 'vas_lat', 'vas_med', 'vas_int',
           'rect_fem', 'add_mag1', 'add_mag2', 'add_mag3', 'bifemlh', 'semiten', 'semimem', 'sar', 'tfl']
paths, patella = {}, {}
for m in MUSCLES:
    body = re.search(r'<Thelen2003Muscle name="%s_r">(.*?)</Thelen2003Muscle>' % m, src, re.S).group(1)
    pts = []
    for kind, _, pb in re.findall(r'<(PathPoint|ConditionalPathPoint|MovingPathPoint) name="([^"]+)">(.*?)</\1>', body, re.S):
        seg = re.search(r'<socket_parent_frame>\s*([^<]+)<', pb).group(1).strip().split('/')[-1]
        if kind == 'MovingPathPoint':
            ax = [table(re.search(r'<%s>(.*?)</%s>' % (a, a), pb, re.S).group(1)) for a in ('x_location', 'y_location', 'z_location')]
            rows = []
            for rad in ax[0][0]:
                if -2.0945 <= rad <= 0.1746:
                    rows.append([r2(-math.degrees(rad)), r2(100 * st * at(*ax[0], rad)), r2(100 * st * at(*ax[1], rad)), r2(100 * st * at(*ax[2], rad))])
            patella[m] = sorted(rows)
            pts.append(['tibia', 'patella'])
            continue
        loc = [float(v) for v in re.search(r'<location>([^<]+)</location>', pb).group(1).split()]
        row = [SEG[seg]] + to_global(seg, loc)
        if kind == 'ConditionalPathPoint':
            coord = re.search(r'<socket_coordinate>\s*([^<]+)<', pb).group(1).strip().split('/')[-1]
            if coord != 'knee_angle_r': raise SystemExit('unexpected coordinate ' + coord)
            lo, hi = [float(v) for v in re.search(r'<range>([^<]+)</range>', pb).group(1).split()]
            row += [r2(-math.degrees(hi)), r2(-math.degrees(lo))]     # knee flexion, degrees, in which the point is active
        pts.append(row)
    paths[m] = pts

# The patella points move on a circle about the tibial tuberosity (the patellar ligament doesn't stretch):
# fit that circle to find the tuberosity, which the model file doesn't name.
rows = [r for r in patella['rect_fem'] if 0 <= r[0] <= 120]
n = len(rows); sx = sum(r[1] for r in rows); sy = sum(r[2] for r in rows)
sxx = sum(r[1] ** 2 for r in rows); syy = sum(r[2] ** 2 for r in rows); sxy = sum(r[1] * r[2] for r in rows)
sz = [r[1] ** 2 + r[2] ** 2 for r in rows]
bx = sum(z * r[1] for z, r in zip(sz, rows)); by = sum(z * r[2] for z, r in zip(sz, rows)); b0 = sum(sz)
# solve [sxx sxy sx; sxy syy sy; sx sy n] [A B C] = [bx by b0]
def det3(m): return (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1]) - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0]) + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))
M = [[sxx, sxy, sx], [sxy, syy, sy], [sx, sy, n]]; rhs = [bx, by, b0]; D = det3(M)
sol = [det3([[rhs[i] if j == c else M[i][j] for j in range(3)] for i in range(3)]) / D for c in range(3)]
cx, cy = sol[0] / 2, sol[1] / 2; lig = math.sqrt(sol[2] + cx * cx + cy * cy)
spread = max(abs(math.hypot(r[1] - cx, r[2] - cy) - lig) for r in rows)

knee_rows = []
for rad in sorted(set(tx[0] + ty[0])):
    if -2.0945 <= rad <= 0.1746:
        knee_rows.append([r2(-math.degrees(rad)), r2(100 * sf * (at(*tx, rad) - knee0[0])), r2(100 * sf * (at(*ty, rad) - knee0[1]))])
knee_rows.append([0, 0, 0])
knee_rows = sorted(knee_rows)

js = lambda v: str(v).replace("'", '"')
print('// GENERATED by tools/from-opensim.py from the OpenSim Gait 2392 model. Do not edit by hand.')
print('// Source: Delp SL, Loan JP, Hoy MG, Zajac FE, Topp EL, Rosen JM (1990), "An interactive graphics-based model of the')
print('// lower extremity to study orthopaedic surgical procedures", IEEE Trans Biomed Eng 37:757-767; knee after Yamaguchi &')
print('// Zajac (1989), J Biomech 21:1-10. Model file by Thelen, Seth, Anderson and Delp, licensed CC BY 3.0')
print('// (https://creativecommons.org/licenses/by/3.0/), from github.com/opensim-org/opensim-models (Gait2392_Simbody).')
print('// Changes made here: moved to an origin midway between the hip joint centres, converted to cm, and scaled to')
print('// de Leva 1996 male segment lengths (femur x%.4f, tibia x%.4f; pelvis unscaled). Right side; mirror Z for the left.' % (sf, st))
print()
print('export const SCALE = { femur: %.4f, tibia: %.4f, pelvis: 1 };' % (sf, st))
print('export const ASIS_MID = %s;   // the model\'s pelvis origin, the midpoint of the anterior superior iliac spines' % js([r2(-100 * hip[0]), r2(-100 * hip[1]), 0]))
print('export const HJC = %s;' % js(HJC))
print('export const KNEE0 = %s;   // the tibia\'s origin (knee joint centre) with the knee straight' % js([r2(v) for v in KNEE0]))
print('export const AJC = %s;' % js([r2(KNEE0[0]), r2(KNEE0[1] - SHANK), r2(KNEE0[2])]))
print('export const BACK_JOINT = %s;   // the model\'s single trunk joint (Anderson & Pandy 1999)' % js(to_global('pelvis', joint('back', 'pelvis_offset'))))
print('// Knee flexion (degrees) -> how far the tibia\'s origin moves in the femur\'s frame, [flexion, dx, dy]')
print('export const KNEE_SLIDE = %s;' % js(knee_rows))
print('// Knee flexion (degrees) -> where each quadriceps head meets the patella, in the tibia\'s frame from its origin, [flexion, x, y, z]')
print('export const PATELLA = {')
for m, rows_ in patella.items(): print('  %s: %s,' % (m, js(rows_)))
print('};')
print('// The patella points lie on a circle about the tibial tuberosity (fitted; they stay within %.2f cm of it)' % spread)
print('export const TUBEROSITY = %s;   // in the tibia\'s frame, from its origin' % js([r2(cx), r2(cy), r2(patella['rect_fem'][0][3])]))
print('export const PATELLAR_LIGAMENT = %.2f;' % lig)
print('// Muscle paths, origin first: [segment, x, y, z] in neutral global cm; a point with two more numbers is only on the')
print('// path while knee flexion is between them (degrees); [\"tibia\", \"patella\"] is that muscle\'s PATELLA point.')
print('export const PATHS = {')
for m, pts in paths.items(): print('  %s: %s,' % (m, js(pts)))
print('};')

# ---- the bone meshes, and the two models' frames tied together ----
# Arm26's fixed "base" body carries the same rib and spine meshes as Gait 2392's torso (same vertices, same faces),
# shifted. That shift ties the arm model's frame to the pelvis exactly, so the shoulder lands where the trunk's bones say.
GEO, BONES_OUT = sys.argv[3], sys.argv[4]
arm = open(sys.argv[2]).read()

def vtp(name):                       # a .vtp file's points (m) and polygons, parsed as text
    t = open('%s/%s' % (GEO, name)).read()
    pts = [float(v) for v in re.search(r'<Points>.*?<DataArray[^>]*>(.*?)</DataArray>', t, re.S).group(1).split()]
    polys = re.search(r'<Polys>(.*?)</Polys>', t, re.S).group(1)
    con = [int(v) for v in re.search(r'Name="connectivity"[^>]*>(.*?)</DataArray>', polys, re.S).group(1).split()]
    off = [int(v) for v in re.search(r'Name="offsets"[^>]*>(.*?)</DataArray>', polys, re.S).group(1).split()]
    P = [pts[k:k + 3] for k in range(0, len(pts), 3)]; T, a = [], 0
    for b in off:
        f = con[a:b]; a = b
        T += [[f[0], f[j], f[j + 1]] for j in range(1, len(f) - 1)]      # polygons as triangle fans
    return P, T

def components(P, T):                # connected pieces: each vertebra, disc and rib is its own
    par = list(range(len(P)))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for t in T:
        for v in t[1:]: par[find(v)] = find(t[0])
    out = {}
    for k in range(len(P)): out.setdefault(find(k), []).append(k)
    groups = list(out.values())
    pick = lambda g: ([P[k] for k in g], [[g.index(v) for v in t] for t in T if find(t[0]) == find(g[0])])
    return [pick(g) for g in groups]

ribsA, _ = vtp('ground_ribs.vtp'); ribsT, _ = vtp('hat_ribs.vtp')
dshift = [sum(a[k] - b[k] for a, b in zip(ribsA, ribsT)) / len(ribsA) for k in range(3)]
spread = max(abs(a[k] - b[k] - dshift[k]) for a, b in zip(ribsA, ribsT) for k in range(3))
if spread > 1e-6: raise SystemExit('the two rib meshes are not one mesh shifted')
back = joint('back', 'pelvis_offset')                                 # the torso's origin in the pelvis frame
torso = lambda p: [100 * (p[0] + back[0] - hip[0]), 100 * (p[1] + back[1] - hip[1]), 100 * p[2]]
UPPER_ARM, FOREARM = 28.17, 26.89                                     # de Leva 1996, males (skeleton.mjs BODY)
def offs(name):
    j = re.search(r'<CustomJoint name="%s">(.*?)</CustomJoint>' % name, arm, re.S).group(1)
    return [float(v) for v in re.search(r'<translation>([^<]+)<', j).group(1).split()]     # the parent's offset frame comes first
sh, el = offs('r_shoulder'), offs('r_elbow')
GH = [r2(v) for v in torso([sh[k] - dshift[k] for k in range(3)])]   # the shoulder's centre, through the shared ribs
EJC = [GH[0], r2(GH[1] - UPPER_ARM), GH[2]]
sa = UPPER_ARM / (100 * math.sqrt(sum(v * v for v in el)))

def align(v):                        # the rotation (3x3) that turns direction v to straight down, -Y
    n = math.sqrt(sum(x * x for x in v)); a = [x / n for x in v]; b = [0, -1, 0]
    ax = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    s_, c_ = math.sqrt(sum(x * x for x in ax)), sum(a[k] * b[k] for k in range(3))
    if s_ < 1e-12: return [[1, 0, 0], [0, 1, 0], [0, 0, 1]], 0.0
    k = [x / s_ for x in ax]; K = [[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]
    KK = [[sum(K[r][m] * K[m][c] for m in range(3)) for c in range(3)] for r in range(3)]
    R = [[(1 if r == c else 0) + s_ * K[r][c] + (1 - c_) * KK[r][c] for c in range(3)] for r in range(3)]
    return R, math.degrees(math.atan2(s_, c_))
mv3 = lambda R, v: [sum(R[r][c] * v[c] for c in range(3)) for r in range(3)]
# Our upper arm hangs straight down from the shoulder centre and our forearm straight down from the elbow (no carrying
# angle), so Arm26's humerus is turned to put its elbow under its shoulder, and its forearm to put the wrist under the
# elbow. Arm26 has no wrist joint: the wrist is taken as the centre of the lunate, the middle of the radiocarpal joint.
Rh, ah = align(el)
lun, _ = vtp('arm_r_lunate.vtp'); lun = [sum(p[k] for p in lun) / len(lun) for k in range(3)]
Rf, af = align(mv3(Rh, lun))
RfRh = [[sum(Rf[r][m] * Rh[m][c] for m in range(3)) for c in range(3)] for r in range(3)]
sf_ = FOREARM / (100 * math.sqrt(sum(v * v for v in lun)))
def arm_global(body, p):
    if body == 'base': return ['scapula'] + [r2(GH[k] + 100 * sa * (p[k] - sh[k])) for k in range(3)]
    if body == 'r_humerus': return ['humerus'] + [r2(GH[k] + 100 * sa * v) for k, v in enumerate(mv3(Rh, p))]
    if body == 'r_ulna_radius_hand': return ['forearm'] + [r2(EJC[k] + 100 * sf_ * v) for k, v in enumerate(mv3(RfRh, p))]
    raise SystemExit('unexpected body ' + body)

print('// From the OpenSim Arm26 model (Reinbolt, Seth, Habib, Hamner, after Holzbaur 2005; CC BY 3.0). Its base (shoulder')
print('// blade) and its trunk share Gait 2392\'s rib mesh, shifted by %s m: that ties the two models together, and puts' % js([round(v, 4) for v in dshift]))
print('// the shoulder\'s centre here. Upper arm x%.4f to de Leva\'s 28.17 and turned %.1f degrees so the elbow hangs under the' % (sa, ah))
print('// shoulder; forearm and hand x%.4f to de Leva\'s 26.89 (elbow to the centre of the lunate) and turned %.1f degrees' % (sf_, af))
print('// more so the wrist hangs under the elbow (this skeleton has no carrying angle). Its fixed "base" points sit on the scapula.')
print('export const SHOULDER = %s;' % js(GH))
print('export const ELBOW = %s;' % js(EJC))
print('export const ARM_PATHS = {')
for m in ['BIClong', 'BICshort', 'BRA', 'TRIlong', 'TRIlat', 'TRImed']:
    body = re.search(r'<\w+Muscle\w* name="%s">(.*?)</GeometryPath>' % m, arm, re.S).group(1)
    pts = []
    for _, pb in re.findall(r'<PathPoint name="([^"]+)">(.*?)</PathPoint>', body, re.S):
        loc = [float(v) for v in re.search(r'<location>([^<]+)</location>', pb).group(1).split()]
        b = re.search(r'<socket_parent_frame>\s*([^<]+)<', pb).group(1).strip().split('/')[-1]
        pts.append(arm_global(b, loc))
    print('  %s: %s,' % (m, js(pts)))
print('};')

# ---- each body's meshes, in our coordinates: exactly the transform its muscle points get ----
def chain(name):                     # a joint's offset in its parent's frame
    j = re.search(r'<CustomJoint name="%s">(.*?)</CustomJoint>' % name, src, re.S).group(1)
    return [float(v) for v in re.search(r'<translation>([^<]+)<', j).group(1).split()]
tal = ankle; cal = [tal[k] + v for k, v in enumerate(chain('subtalar_r'))]; toe = [cal[k] + v for k, v in enumerate(chain('mtp_r'))]
G = lambda body, sh_=(0, 0, 0): (lambda p: to_global(body, [p[k] + sh_[k] for k in range(3)])[0:3])
A = lambda body: (lambda p: arm_global(body, p)[1:])
HAND = ['lunate', 'scaphoid', 'pisiform', 'triquetrum', 'capitate', 'trapezium', 'trapezoid', 'hamate', '1mc', '2mc', '3mc', '4mc', '5mc',
        'thumbprox', 'thumbdist'] + ['%d%s' % (d, ph) for d in (2, 3, 4, 5) for ph in ('proxph', 'midph', 'distph')]
# [file, part, segment, pair (mirrored for the left), transform, most triangles kept]
MESHES = [['pelvis.vtp', 'hipbone', 'pelvis', 0, G('pelvis'), 0], ['l_pelvis.vtp', 'hipbone', 'pelvis', 0, G('pelvis'), 0],
          ['sacrum.vtp', 'sacrum', 'pelvis', 0, G('pelvis'), 0],
          ['femur_r.vtp', 'femur', 'femur', 1, G('femur_r'), 0], ['tibia_r.vtp', 'tibia', 'tibia', 1, G('tibia_r'), 0],
          ['fibula.vtp', 'fibula', 'tibia', 1, G('tibia_r'), 0], ['talus.vtp', 'talus', 'foot', 1, G('tibia_r', tal), 0],
          ['foot.vtp', 'foot', 'foot', 1, G('tibia_r', cal), 700], ['bofoot.vtp', 'toes', 'foot', 1, G('tibia_r', toe), 500],
          ['hat_ribs.vtp', 'ribs', 'thorax', 0, torso, 0], ['hat_spine.vtp', 'spine', None, 0, torso, 220],
          ['hat_skull.vtp', 'skull', 'head', 0, torso, 1200], ['hat_jaw.vtp', 'jaw', 'head', 0, torso, 500],
          ['ground_r_scapula.vtp', 'scapula', 'scapula', 1, A('base'), 0], ['ground_r_clavicle.vtp', 'clavicle', 'clavicle', 1, A('base'), 0],
          ['arm_r_humerus.vtp', 'humerus', 'humerus', 1, A('r_humerus'), 0], ['arm_r_ulna.vtp', 'ulna', 'forearm', 1, A('r_ulna_radius_hand'), 0],
          ['arm_r_radius.vtp', 'radius', 'forearm', 1, A('r_ulna_radius_hand'), 0]] + \
         [['arm_r_%s.vtp' % h, 'hand', 'hand', 1, A('r_ulna_radius_hand'), 90] for h in HAND]

def thin(P, T, most):                # fewer triangles: merge the vertices that share a grid cell (vertex clustering)
    if not most or len(T) <= most: return P, T
    def at_(cell):
        key, acc, idx = {}, [], []
        for p in P:
            k = tuple(int(math.floor(v / cell)) for v in p)
            if k not in key: key[k] = len(acc); acc.append([0, 0, 0, 0])
            a = acc[key[k]]; a[0] += p[0]; a[1] += p[1]; a[2] += p[2]; a[3] += 1; idx.append(key[k])
        seen, T2 = set(), []
        for t in T:
            q = [idx[v] for v in t]
            if len(set(q)) < 3 or tuple(sorted(q)) in seen: continue
            seen.add(tuple(sorted(q))); T2.append(q)
        return [[a[0] / a[3], a[1] / a[3], a[2] / a[3]] for a in acc], T2
    lo, hi = 0.0005, 30.0
    for _ in range(24):
        mid = math.sqrt(lo * hi)
        if len(at_(mid)[1]) > most: lo = mid
        else: hi = mid
    P2, T2 = at_(hi); used = sorted({v for t in T2 for v in t}); re_ = {v: k for k, v in enumerate(used)}
    return [P2[v] for v in used], [[re_[v] for v in t] for t in T2]

out, land = [], {}
cen = lambda P: [sum(p[k] for p in P) / len(P) for k in range(3)]
for f, part, seg, pair, tf, most in MESHES:
    P, T = vtp(f); P = [tf(p) for p in P]
    if f == 'hat_spine.vtp':
        # Gait 2392's trunk is one rigid body; ours bends at L5/S1, T12/L1 and C7/T1. Each vertebra is its own piece
        # of the mesh: the 24 large pieces, bottom up, are L5-L1, T12-T1, C7-C1; the small ones between are the discs.
        parts = components(P, T); big = sorted([c for c in parts if len(c[0]) >= 100], key=lambda c: cen(c[0])[1])
        if len(big) != 24: raise SystemExit('expected 24 vertebrae, found %d' % len(big))
        names = ['L%d' % k for k in range(5, 0, -1)] + ['T%d' % k for k in range(12, 0, -1)] + ['C%d' % k for k in range(7, 0, -1)]
        segof = lambda n: 'lumbar' if n[0] == 'L' else 'thorax' if n[0] == 'T' else 'neck'
        discs = sorted([c for c in parts if len(c[0]) < 100], key=lambda c: cen(c[0])[1])
        verts = []
        for n, (VP, VT) in zip(names, big):
            tip = min(VP, key=lambda p: p[0])                                     # the spinous process's tip: the vertebra's most posterior point
            front = sorted(VP, key=lambda p: -p[0])[:len(VP) // 2]                # the body: the front half of the vertebra
            land[n] = {'body': [r2(v) for v in cen(front)[:2]] + [0], 'tip': [r2(v) for v in tip]}
            verts.append((n, cen(VP)[1])); VP, VT = thin(VP, VT, most); out.append([n, segof(n), 0, VP, VT])
        for DP, DT in discs:                                                      # a disc rides with the vertebra under it
            y = cen(DP)[1]; below = [n for n, vy in verts if vy <= y] or [verts[0][0]]
            out.append(['disc', segof(below[-1]), 0, DP, DT])
        jn = lambda a, b: min(discs, key=lambda d: abs(cen(d[0])[1] - (dict(verts)[a] + dict(verts)[b]) / 2))
        land['joints'] = {'lumbar': cen(discs[0][0]), 'thorax': cen(jn('L1', 'T12')[0]), 'neck': cen(jn('T1', 'C7')[0])}
        continue
    if f == 'hat_ribs.vtp':
        # Each rib is its own piece: the right ones bottom up are ribs 12 to 1; the large middle piece is the
        # breastbone with the costal cartilages
        parts = components(P, T); ribs = [c for c in parts if abs(cen(c[0])[2]) > 3]
        for sgn, side in ((1, 'R'), (-1, 'L')):
            mine = sorted([c for c in ribs if cen(c[0])[2] * sgn > 0], key=lambda c: cen(c[0])[1])
            if len(mine) != 12: raise SystemExit('expected 12 ribs a side, found %d' % len(mine))
            for k, (RP, RT) in enumerate(mine): out.append(['rib%d%s' % (12 - k, side), 'thorax', 0, RP, RT])
        for RP, RT in [c for c in parts if abs(cen(c[0])[2]) <= 3]: out.append(['sternum', 'thorax', 0, RP, RT])
        continue
    P, T = thin(P, T, most); out.append([part, seg, pair, P, T])

print('// The spine, read from the vertebrae of the trunk mesh (bones.mjs). Joints: the centre of the disc between the two')
print('// vertebrae. body: the centre of the front half of the vertebra; tip: the tip of its spinous process.')
print('export const SPINE_JOINTS = { %s };' % ', '.join('%s: %s' % (k, js([r2(v) for v in land['joints'][k][:2]] + [0])) for k in ('lumbar', 'thorax', 'neck')))
print('export const VERTEBRAE = {')
for n in [k for k in land if k != 'joints']: print('  %s: { body: %s, tip: %s },' % (n, js(land[n]['body']), js(land[n]['tip'])))
print('};')

# ---- bones.mjs: quantised positions (0.01 cm steps from each piece's corner) and triangle indices, one string ----
import base64, struct
Q = 0.01; blob = bytearray(); rows = []; tris = 0
for part, seg, pair, P, T in out:
    o = [round(min(p[k] for p in P), 2) for k in range(3)]
    q = [[int(round((p[k] - o[k]) / Q)) for k in range(3)] for p in P]
    if max(max(v) for v in q) > 65535 or len(P) > 65535: raise SystemExit('piece too large to pack: ' + part)
    for v in q: blob += struct.pack('<3H', *v)
    for t in T: blob += struct.pack('<3H', *t)
    rows.append('["%s", "%s", %d, %s, %d, %d]' % (part, seg, pair, js(o), len(P), len(T))); tris += len(T)
with open(BONES_OUT, 'w') as fo:
    fo.write('// GENERATED by tools/from-opensim.py from the bone meshes of the OpenSim Gait 2392 and Arm26 models. Do not edit by hand.\n')
    fo.write('// Gait 2392: Delp SL, Loan JP, Hoy MG, Zajac FE, Topp EL, Rosen JM, Thelen DG, Anderson FC, Seth A (model credits);\n')
    fo.write('// Delp et al. (1990), IEEE Trans Biomed Eng 37:757-767. Arm26: the OpenSim Development Team (Reinbolt J, Seth A, Habib A,\n')
    fo.write('// Hamner S), adapted from the model by Kate Holzbaur; Holzbaur, Murray & Delp (2005), Ann Biomed Eng 33:829-840.\n')
    fo.write('// Both model files state "License: Creative Commons (CCBY 3.0)" (https://creativecommons.org/licenses/by/3.0/) in their\n')
    fo.write('// credits. The meshes are the Geometry/*.vtp files those models name, from github.com/opensim-org/opensim-models; that\n')
    fo.write('// folder and the repository carry no licence line of their own, so they are credited here as part of the models.\n')
    fo.write('// Changes made here: each bone moved by exactly the shift, unit and scale its body\'s muscle points get (gait2392.mjs);\n')
    fo.write('// the trunk split into its vertebrae, discs and ribs; the foot, skull, jaw, hand bones and vertebrae thinned by merging\n')
    fo.write('// nearby vertices (%d triangles in all); positions rounded to 0.1 mm. Right side; a piece marked 1 mirrors Z for the left.\n' % tris)
    fo.write('// Each piece: [part, segment, mirrored, corner (cm), vertices, triangles]. DATA, base64, little-endian, piece by piece:\n')
    fo.write('// its vertices (3 x uint16 each, in 0.01 cm steps from the corner), then its triangles (3 x uint16 vertex indices each).\n')
    fo.write('export const Q = %s;\n' % Q)
    fo.write('export const PIECES = [\n  %s,\n];\n' % ',\n  '.join(rows))
    fo.write('export const DATA = "%s";\n' % base64.b64encode(bytes(blob)).decode())
print('// bones.mjs: %d pieces, %d triangles' % (len(out), tris))
