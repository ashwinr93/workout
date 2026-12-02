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

# --trunk-drop=CM (options for the owner, 2026-12-03; off by default, and then every output is as before): the shoulder
# girdle and ribcage lowered by CM at the shoulder's centre, the skull left where it is. Gait 2392's trunk (its "torso",
# ribs and spine) is squeezed in height between the lumbosacral joint (kept) and the shoulder's centre (lowered by CM),
# moved down CM whole from there to the neck's C7/T1 joint, and the neck stretched from there to the skull's joint
# (skeleton.mjs head, NECK_TOP), so the cervical spine takes the difference; the skull and jaw keep their places. The arm
# model rides on the shoulder's centre, so it moves down CM whole. Why: ANSUR II's men have the shoulder's tip at 0.820 of
# their stature (142.7 of 174.0), this skeleton at 0.835 (148.4 of 177.7), and MakeHuman's own shoulder joint, which the
# skin's arm is fitted from, sits 3.3 cm under this skeleton's
TRUNK_DROP = 0.0
for a in list(sys.argv[1:]):
    if a.startswith('--trunk-drop='): TRUNK_DROP = float(a.split('=', 1)[1]); sys.argv.remove(a)
NECK_JOINT, NECK_TOP = 56.85, 71.49     # cm over the hip joints: the C7/T1 joint (SPINE_JOINTS.neck) and the skull's (skeleton.mjs)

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
torso0 = lambda p: [100 * (p[0] + back[0] - hip[0]), 100 * (p[1] + back[1] - hip[1]), 100 * p[2]]
GH0_Y = None                         # the shoulder's centre before any drop (set below)
def trunk_y(y):                      # --trunk-drop: how far a trunk point at height y (cm) moves down
    if not TRUNK_DROP: return 0.0
    y0 = 100 * (back[1] - hip[1])
    if y <= y0: return 0.0
    if y <= GH0_Y: return TRUNK_DROP * (y - y0) / (GH0_Y - y0)
    if y <= NECK_JOINT: return TRUNK_DROP
    if y <= NECK_TOP: return TRUNK_DROP * (NECK_TOP - y) / (NECK_TOP - NECK_JOINT)
    return 0.0
def torso(p):
    q = torso0(p); return [q[0], q[1] - trunk_y(q[1]), q[2]]
UPPER_ARM, FOREARM = 28.17, 26.89                                     # de Leva 1996, males (skeleton.mjs BODY)
def offs(name):
    j = re.search(r'<CustomJoint name="%s">(.*?)</CustomJoint>' % name, arm, re.S).group(1)
    return [float(v) for v in re.search(r'<translation>([^<]+)<', j).group(1).split()]     # the parent's offset frame comes first
sh, el = offs('r_shoulder'), offs('r_elbow')
GH0_Y = torso0([sh[k] - dshift[k] for k in range(3)])[1]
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
# Arm26's wrapping surfaces on the triceps' paths (batch 1, the floor press): read from the file and moved exactly as its
# points are (arm_global: the same shift, unit, scale and turn). An ellipsoid as TSM_WRAPS writes one; a cylinder (radius
# and an axis) as an ellipsoid of that radius across and CYL_LONG cm along its axis (engine.mjs wraps ellipsoids only):
# across the few centimetres a path crosses it, its section is the cylinder's to within 1% (Arm26 gives the cylinder a
# length of 5 cm for drawing). Its quadrant must be "all" (no sidedness), as the TSM's: so only TRI, at the elbow, which all
# three heads wrap; the long head's two at the shoulder (TRIlonghh, TRIlongglen) are one-sided (quadrants z and x) and are
# left out, as the biceps' one-sided BIClonghh is.
CYL_LONG = 20.0
def euler_xyz(a):                    # OpenSim's xyz_body_rotation: body-fixed X, then Y, then Z
    cx, sx, cy, sy, cz, sz = math.cos(a[0]), math.sin(a[0]), math.cos(a[1]), math.sin(a[1]), math.cos(a[2]), math.sin(a[2])
    X = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]; Y = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]; Z = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    mm = lambda A, B: [[sum(A[r][k] * B[k][c] for k in range(3)) for c in range(3)] for r in range(3)]
    return mm(mm(X, Y), Z)
ARM_TURN = {'base': ([[1, 0, 0], [0, 1, 0], [0, 0, 1]], 100 * sa), 'r_humerus': (Rh, 100 * sa)}
print('// Arm26\'s wrapping surfaces on the triceps, moved as its points are; a cylinder as an ellipsoid %g cm along its axis' % CYL_LONG)
print('export const ARM_WRAPS = {')
for kind, name in [('WrapCylinder', 'TRI')]:
    for bname in ['base', 'r_humerus']:
        bb = re.search(r'<Body name="%s">(.*?)</Body>' % bname, arm, re.S).group(1)
        w = re.search(r'<%s name="%s">(.*?)</%s>' % (kind, name, kind), bb, re.S)
        if w: break
    w = w.group(1)
    if re.search(r'<quadrant>([^<]+)<', w).group(1).strip() != 'all': raise SystemExit('only unconstrained wraps are read')
    t = [float(v) for v in re.search(r'<translation>([^<]+)<', w).group(1).split()]
    R = euler_xyz([float(v) for v in re.search(r'<xyz_body_rotation>([^<]+)<', w).group(1).split()])
    turn, k = ARM_TURN[bname]
    axes = [[round(v, 5) for v in mv3(turn, [R[0][i], R[1][i], R[2][i]])] for i in range(3)]
    if kind == 'WrapCylinder': r = [k * float(re.search(r'<radius>([^<]+)<', w).group(1))] * 2 + [CYL_LONG]
    else: r = [k * float(v) for v in re.search(r'<dimensions>([^<]+)<', w).group(1).split()]
    c = arm_global(bname, t)
    print('  %s: {seg: "%s", c: %s, r: %s, axes: %s},' % (name, c[0], js(c[1:]), js([round(v, 2) for v in r]), js(axes)))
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
          ['hat_skull.vtp', 'skull', 'head', 0, torso0, 1200], ['hat_jaw.vtp', 'jaw', 'head', 0, torso0, 500],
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

# ---- tsm.mjs: the thoracoscapular shoulder model's back-of-shoulder paths and wraps (only when its file is given) ----
# python3 -I tools/from-opensim.py gait2392.osim arm26.osim Geometry bones.mjs TSM.osim TSM-Geometry tsm.mjs > gait2392.mjs
#   curl -o TSM.osim https://raw.githubusercontent.com/ComputationalBiomechanicsLab/rmr-solver-py/main/Input/shoulder_model/TSM_Ajay2019_noWeight.osim
#   mkdir TSM-Geometry; for f in thorax scapula humerus; do
#     curl -o TSM-Geometry/$f.vtp https://raw.githubusercontent.com/ComputationalBiomechanicsLab/rmr-solver-py/main/Input/shoulder_model/Geometry/$f.vtp; done
# No landmark fit is needed to put the TSM on this skeleton: its bones ARE the two OpenSim models' bones. Its thorax mesh is
# Gait 2392's rib mesh shifted, its humerus mesh is Arm26's humerus vertex for vertex, and its scapula mesh is Arm26's
# scapula turned and moved (found below by a closest-point fit, then checked vertex by vertex). So each TSM body's frame
# is tied to a frame this skeleton already uses, through the mesh both are drawn with, and its points take exactly the
# transform those bones take. The file is a subject-scaled copy (OpenSim's Scale tool, per-axis factors on every body,
# recorded as the meshes' scale_factors); dividing them back out gives the generic model, whose points were placed on
# these very meshes. OpenSim scales a point and a wrap centre per axis, and an ellipsoid's radius i by |axis_i * factors|
# (opensim-core WrapObject.cpp, WrapEllipsoid.cpp extendScale); both are undone exactly.
if len(sys.argv) > 7:
    tsm = open(sys.argv[5]).read(); TG = sys.argv[6]
    def tvtp(name):
        t = open('%s/%s' % (TG, name)).read()
        pts = [float(v) for v in re.search(r'<Points>.*?<DataArray[^>]*>(.*?)</DataArray>', t, re.S).group(1).split()]
        return [pts[k:k + 3] for k in range(0, len(pts), 3)]
    vsub = lambda a, b: [a[k] - b[k] for k in range(3)]; vdot = lambda a, b: sum(a[k] * b[k] for k in range(3))
    vlen = lambda a: math.sqrt(vdot(a, a)); col = lambda R, j: [R[0][j], R[1][j], R[2][j]]
    mm3 = lambda A, B: [[sum(A[r][m] * B[m][c] for m in range(3)) for c in range(3)] for r in range(3)]
    def body(name): return re.search(r'<Body name="%s">(.*?)</Body>' % name, tsm, re.S).group(1)
    def scale_of(name):              # the subject's scale factors on this body, read from its meshes (all must agree)
        ks = {tuple(float(v) for v in re.search(r'<scale_factors>([^<]+)<', m).group(1).split()) for m in re.findall(r'<Mesh name="[^"]*">(.*?)</Mesh>', body(name), re.S)}
        if len(ks) != 1: raise SystemExit('%s: meshes scaled differently' % name)
        return list(ks.pop())
    K = {b: scale_of(b) for b in ('thorax', 'scapula', 'humerus')}
    unscale = lambda b, p: [p[k] / K[b][k] for k in range(3)]
    def nearest_pairs(X, Y, cell):   # for each x, the nearest y (a grid of cells `cell` wide; None if no y within one cell)
        grid = {}
        for i, p in enumerate(Y): grid.setdefault(tuple(int(math.floor(v / cell)) for v in p), []).append(i)
        out = []
        for p in X:
            g = tuple(int(math.floor(v / cell)) for v in p); best = (cell * cell, None)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        for i in grid.get((g[0] + dx, g[1] + dy, g[2] + dz), []):
                            d = sum((Y[i][k] - p[k]) ** 2 for k in range(3))
                            if d < best[0]: best = (d, i)
            out.append(best[1])
        return out
    def jacobi(A):                   # eigenvalues and eigenvectors (columns) of a small symmetric matrix
        n = len(A); A = [r[:] for r in A]; V = [[float(i == j) for j in range(n)] for i in range(n)]
        for _ in range(100):
            if sum(A[i][j] ** 2 for i in range(n) for j in range(n) if i != j) < 1e-30: break
            for p in range(n):
                for q in range(p + 1, n):
                    if abs(A[p][q]) < 1e-300: continue
                    th = (A[q][q] - A[p][p]) / (2 * A[p][q]); t = (1 if th >= 0 else -1) / (abs(th) + math.sqrt(th * th + 1)); c = 1 / math.sqrt(t * t + 1); s_ = t * c
                    for k in range(n): A[k][p], A[k][q] = c * A[k][p] - s_ * A[k][q], s_ * A[k][p] + c * A[k][q]
                    for k in range(n): A[p][k], A[q][k] = c * A[p][k] - s_ * A[q][k], s_ * A[p][k] + c * A[q][k]
                    for k in range(n): V[k][p], V[k][q] = c * V[k][p] - s_ * V[k][q], s_ * V[k][p] + c * V[k][q]
        return [A[i][i] for i in range(n)], V
    def horn(X, Y):                  # the rotation R and shift t that best take points X onto Y (Horn 1987, unit quaternions)
        n = len(X); cx = [sum(p[k] for p in X) / n for k in range(3)]; cy = [sum(p[k] for p in Y) / n for k in range(3)]
        S = [[sum((a[i] - cx[i]) * (b[j] - cy[j]) for a, b in zip(X, Y)) for j in range(3)] for i in range(3)]
        (xx, xy, xz), (yx, yy, yz), (zx, zy, zz) = S
        N4 = [[xx + yy + zz, yz - zy, zx - xz, xy - yx], [yz - zy, xx - yy - zz, xy + yx, zx + xz],
              [zx - xz, xy + yx, -xx + yy - zz, yz + zy], [xy - yx, zx + xz, yz + zy, -xx - yy + zz]]
        vals, V = jacobi(N4); i = max(range(4), key=lambda k: vals[k]); w, x, y, z = [V[r][i] for r in range(4)]
        R = [[w*w + x*x - y*y - z*z, 2 * (x*y - w*z), 2 * (x*z + w*y)], [2 * (y*x + w*z), w*w - x*x + y*y - z*z, 2 * (y*z - w*x)],
             [2 * (z*x - w*y), 2 * (z*y + w*x), w*w - x*x - y*y + z*z]]
        return R, [cy[k] - sum(R[k][c] * cx[c] for c in range(3)) for k in range(3)]
    def pca_frame(P):                # centre and principal axes (rows, largest spread first, right-handed)
        n = len(P); c = [sum(p[k] for p in P) / n for k in range(3)]
        vals, V = jacobi([[sum((p[i] - c[i]) * (p[j] - c[j]) for p in P) / n for j in range(3)] for i in range(3)])
        o = sorted(range(3), key=lambda k: -vals[k]); e = [[V[r][k] for r in range(3)] for k in o[:2]]
        e.append([e[0][1] * e[1][2] - e[0][2] * e[1][1], e[0][2] * e[1][0] - e[0][0] * e[1][2], e[0][0] * e[1][1] - e[0][1] * e[1][0]])
        return c, e

    # thorax: the TSM thorax mesh against Gait 2392's ribs (hat_ribs.vtp); the shift is the mean over the vertices that match
    TT, HR = tvtp('thorax.vtp'), vtp('hat_ribs.vtp')[0]
    sh_t = [sum(p[k] for p in HR) / len(HR) - sum(p[k] for p in TT) / len(TT) for k in range(3)]
    for tol in (2e-3, 1e-4, 1e-5):
        nn = nearest_pairs([[p[k] + sh_t[k] for k in range(3)] for p in TT], HR, 0.004)
        pairs = [(p, HR[i]) for p, i in zip(TT, nn) if i is not None and vlen(vsub(HR[i], [p[k] + sh_t[k] for k in range(3)])) < tol]
        sh_t = [sum(b[k] - a[k] for a, b in pairs) / len(pairs) for k in range(3)]
    res_t = max(vlen(vsub(b, [a[k] + sh_t[k] for k in range(3)])) for a, b in pairs)
    REG = {'thorax': 'the TSM thorax mesh is Gait 2392\'s rib mesh shifted by %s m: %d of its %d vertices match one within %.4f mm' % (js([round(v, 5) for v in sh_t]), len(pairs), len(TT), 1000 * res_t)}
    thorax_to = lambda g: [r2(v) for v in torso([g[k] + sh_t[k] for k in range(3)])]

    # humerus: the same mesh file, vertex for vertex
    TH, AH = tvtp('humerus.vtp'), vtp('arm_r_humerus.vtp')[0]
    res_h = max(vlen(vsub(a, b)) for a, b in zip(TH, AH)) if len(TH) == len(AH) else 1
    if res_h > 1e-5: raise SystemExit('the TSM humerus mesh is not Arm26\'s')
    REG['humerus'] = 'the TSM humerus mesh is Arm26\'s, all %d vertices within %.4f mm' % (len(TH), 1000 * res_h)
    hum_to = lambda g: arm_global('r_humerus', g)[1:]

    # scapula: Arm26's mesh, turned and moved. Start from the principal axes (four ways round), refine by closest points
    # (ICP, Besl & McKay 1992), then fit the rotation to the vertices that coincide
    TS, AS_ = tvtp('scapula.vtp'), vtp('ground_r_scapula.vtp')[0]
    ca, ea = pca_frame(AS_); ct, et = pca_frame(TS); best = None
    for s1, s2 in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        e = [[v * s1 for v in et[0]], [v * s2 for v in et[1]], [v * s1 * s2 for v in et[2]]]
        R = [[sum(ea[k][i] * e[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
        t = [ca[i] - sum(R[i][j] * ct[j] for j in range(3)) for i in range(3)]
        for it in range(30):
            X = [mv3(R, p) for p in TS]; X = [[x[k] + t[k] for k in range(3)] for x in X]
            nn = [min(range(len(AS_)), key=lambda i: sum((AS_[i][k] - x[k]) ** 2 for k in range(3))) for x in X[::5]] if it < 20 else nearest_pairs(X, AS_, 0.003)
            src = TS[::5] if it < 20 else TS
            pr = [(a, AS_[i]) for a, i in zip(src, nn) if i is not None]
            R, t = horn([a for a, _ in pr], [b for _, b in pr])
        X = [[sum(R[k][c] * p[c] for c in range(3)) + t[k] for k in range(3)] for p in TS]
        d = sorted(min(sum((q[k] - x[k]) ** 2 for k in range(3)) for q in AS_) for x in X)
        if best is None or d[len(d) // 2] < best[0]: best = (d[len(d) // 2], R, t)
    _, R, t = best
    nn = nearest_pairs([[sum(R[k][c] * p[c] for c in range(3)) + t[k] for k in range(3)] for p in TS], AS_, 0.003)
    pairs = [(p, AS_[i]) for p, i in zip(TS, nn) if i is not None and vlen(vsub(AS_[i], [sum(R[k][c] * p[c] for c in range(3)) + t[k] for k in range(3)])) < 2e-5]
    Rs, ts_ = horn([a for a, _ in pairs], [b for _, b in pairs])
    on = lambda p: [sum(Rs[k][c] * p[c] for c in range(3)) + ts_[k] for k in range(3)]
    res_s = sorted(vlen(vsub(on(a), b)) for a, b in pairs); far = sorted(min(vlen(vsub(on(p), q)) for q in AS_) for p in TS)
    REG['scapula'] = 'the TSM scapula mesh is Arm26\'s turned %.1f degrees and moved: %d of its %d vertices land on one within %.4f mm, the rest within %.2f mm' % (
        math.degrees(math.acos(max(-1, min(1, (Rs[0][0] + Rs[1][1] + Rs[2][2] - 1) / 2)))), len(pairs), len(TS), 1000 * res_s[-1], 1000 * far[-1])
    scap_to = lambda g: arm_global('base', on(g))[1:]
    TO = {'thorax': thorax_to, 'scapula': scap_to, 'humerus': hum_to}
    TURN = {'thorax': [[1, 0, 0], [0, 1, 0], [0, 0, 1]], 'scapula': Rs, 'humerus': Rh}       # how each frame's directions turn
    SIZE = {'thorax': 100, 'scapula': 100 * sa, 'humerus': 100 * sa}                           # m -> cm, and this skeleton's scale

    def fixedXYZ(a):                  # OpenSim's xyz_body_rotation: body-fixed X, then Y, then Z
        c_, s_ = [math.cos(v) for v in a], [math.sin(v) for v in a]
        Rx = [[1, 0, 0], [0, c_[0], -s_[0]], [0, s_[0], c_[0]]]; Ry = [[c_[1], 0, s_[1]], [0, 1, 0], [-s_[1], 0, c_[1]]]; Rz = [[c_[2], -s_[2], 0], [s_[2], c_[2], 0], [0, 0, 1]]
        return mm3(mm3(Rx, Ry), Rz)
    def wrap(bname, name):
        w = re.search(r'<WrapEllipsoid name="%s">(.*?)</WrapEllipsoid>' % name, body(bname), re.S).group(1)
        if re.search(r'<quadrant>([^<]+)<', w).group(1).strip() != 'all': raise SystemExit('only unconstrained wraps are read')
        Rw = fixedXYZ([float(v) for v in re.search(r'<xyz_body_rotation>([^<]+)<', w).group(1).split()])
        c = unscale(bname, [float(v) for v in re.search(r'<translation>([^<]+)<', w).group(1).split()])
        dims = [float(v) for v in re.search(r'<dimensions>([^<]+)<', w).group(1).split()]
        r = [dims[i] / vlen([col(Rw, i)[k] * K[bname][k] for k in range(3)]) for i in range(3)]
        axes = [mv3(TURN[bname], col(Rw, i)) for i in range(3)]
        return {'seg': bname, 'c': TO[bname](c), 'r': [r2(SIZE[bname] * v) for v in r], 'axes': [[round(v, 5) for v in a] for a in axes]}
    WRAPS = {'thorax': wrap('thorax', 'Thorax'), 'deltsca': wrap('scapula', 'deltsca')}

    # the glenohumeral joint: where the TSM puts its centre in the scapula, and its elevation angle (shoulder_elv). The joint
    # turns plane_elv about the scapula's Y, then shoulder_elv about -X, then axial_rot about an axis `a` fixed in the
    # humerus; so (humerus->scapula rotation . a)_y = a_y cos(elv) + a_z sin(elv), whatever the other two angles are.
    gh = re.search(r'<CustomJoint name="GlenoHumeral">(.*?)</CustomJoint>', tsm, re.S).group(1)
    gh_at = unscale('scapula', [float(v) for v in re.search(r'<PhysicalOffsetFrame name="[^"]*">.*?<socket_parent>/bodyset/scapula</socket_parent>.*?<translation>([^<]+)<', gh, re.S).group(1).split()])
    axs = {re.search(r'<coordinates>([^<]*)<', ta).group(1).strip(): [float(v) for v in re.search(r'<axis>([^<]+)<', ta).group(1).split()] for ta in re.findall(r'<TransformAxis name="rotation\d">(.*?)</TransformAxis>', gh, re.S)}
    if axs['plane_elv'] != [0, 1, 0] or axs['shoulder_elv'] != [-1, 0, 0]: raise SystemExit('unexpected glenohumeral axes')
    a = axs['axial_rot']; a = [v / vlen(a) for v in a]
    ELV = {'scapulaY': [round(v, 5) for v in mv3(Rs, [0, 1, 0])], 'axis': [round(v, 5) for v in mv3(Rh, a)], 'ay': round(a[1], 5), 'az': round(a[2], 5)}

    # the paths. A moving point (MovingPathPoint, driven by shoulder_elv) is linear in the angle here (a two-knot spline,
    # which OpenSim also extrapolates linearly): written [segment, x, y, z, { elv: [dx, dy, dz] }], its place at elv = 0
    # and how far it moves per radian.
    def path(mname):
        b = re.search(r'<Millard2012EquilibriumMuscle name="%s">(.*?)</Millard2012EquilibriumMuscle>' % mname, tsm, re.S).group(1)
        pts = []
        for kind, _, pb in re.findall(r'<(PathPoint|ConditionalPathPoint|MovingPathPoint) name="([^"]+)">(.*?)</\1>', b, re.S):
            bn = re.search(r'<socket_parent_frame>([^<]+)<', pb).group(1).split('/')[-1]
            if kind == 'PathPoint':
                pts.append([bn] + TO[bn](unscale(bn, [float(v) for v in re.search(r'<location>([^<]+)<', pb).group(1).split()]))); continue
            if kind != 'MovingPathPoint': raise SystemExit('unexpected point in ' + mname)
            p0, rate = [], []
            for k, ax_ in enumerate('xyz'):
                q = re.search(r'<%s_location>(.*?)</%s_location>' % (ax_, ax_), pb, re.S).group(1)
                if not re.search(r'<socket_%s_coordinate>[^<]*shoulder_elv<' % ax_, pb): raise SystemExit('moving point not on shoulder_elv')
                xs = [float(v) for v in re.search(r'<x>([^<]+)<', q).group(1).split()]; ys = [float(v) for v in re.search(r'<y>([^<]+)<', q).group(1).split()]
                if len(xs) != 2 or abs(float(re.search(r'<scale>([^<]+)<', q).group(1)) - K[bn][k]) > 1e-4: raise SystemExit('moving point not as expected')
                rate.append((ys[1] - ys[0]) / (xs[1] - xs[0])); p0.append(ys[0] - xs[0] * rate[-1])
            pts.append([bn] + TO[bn](p0) + [{'elv': [r2(SIZE[bn] * v) for v in mv3(TURN[bn], rate)]}])
        prm = {k: float(re.search(r'<%s>([^<]+)<' % k, b).group(1)) for k in ('optimal_fiber_length', 'tendon_slack_length')}
        return pts, prm
    NAMES = ['DeltoideusScapula_P', 'LatissimusDorsi_S', 'LatissimusDorsi_M', 'LatissimusDorsi_I', 'Rhomboideus_S', 'Rhomboideus_I',
             'TrapeziusScapula_S', 'TrapeziusScapula_M', 'TrapeziusScapula_I']
    P_ = {m: path(m) for m in NAMES}
    marks = {}
    for name, mb in re.findall(r'<Marker name="([^"]+)">(.*?)</Marker>', tsm, re.S):
        bn = re.search(r'<socket_parent_frame>([^<]+)<', mb).group(1).split('/')[-1]
        if bn in TO and name in ('ij', 'px', 'c7', 't8', 'ac', 'aa', 'ts', 'ai', 'EpL', 'EpM'):
            marks[name] = [bn] + TO[bn](unscale(bn, [float(v) for v in re.search(r'<location>([^<]+)<', mb).group(1).split()]))
    jsd = lambda v: js(v).replace('"elv"', 'elv').replace('True', 'true')
    with open(sys.argv[7], 'w') as fo:
        w_ = fo.write
        w_('// GENERATED by tools/from-opensim.py from the thoracoscapular shoulder model (TSM). Do not edit by hand.\n')
        w_('// Model: Seth A, Dong M, Matias R, Delp S (2019), "Muscle contributions to upper-extremity movement and work from a\n')
        w_('// musculoskeletal model of the human shoulder", Front Neurorobot 13:90 (credits in the file: Ajay Seth, Meilin Dong,\n')
        w_('// Ricardo Matias, Scott Delp; parameters from van der Helm and Klein Breteler). File: TSM_Ajay2019_noWeight.osim from\n')
        w_('// github.com/ComputationalBiomechanicsLab/rmr-solver-py, byte-identical to TSM_subject_noWeight.osim in\n')
        w_('// github.com/ComputationalBiomechanicsLab/rmr-solver (Belli I et al. 2023, PLOS ONE 18(11):e0295003), whose LICENSE_data\n')
        w_('// puts its models under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes made here: the subject\'s\n')
        w_('// scale factors divided back out (thorax %s, scapula %s, humerus %s), then each body moved onto\n' % (js([round(v, 4) for v in K['thorax']]), js([round(v, 4) for v in K['scapula']]), js([round(v, 4) for v in K['humerus']])))
        w_('// this skeleton by the bone mesh it shares with Gait 2392 or Arm26 (TSM_REGISTRATION), converted to cm and scaled as\n')
        w_('// those bones are (scapula and humerus x%.4f). Right side; mirror Z for the left.\n' % sa)
        w_('export const TSM_REGISTRATION = {\n%s\n};\n' % '\n'.join('  %s: "%s",' % (k, v) for k, v in REG.items()))
        w_('// The TSM\'s glenohumeral centre, in the scapula; this skeleton turns the arm about Arm26\'s (gait2392.mjs SHOULDER)\n')
        w_('export const TSM_GH = %s;\n' % js(['scapula'] + scap_to(gh_at)))
        w_('// The TSM\'s own landmarks (ISB names), placed on this skeleton the same way, for the check to compare with ours\n')
        w_('export const TSM_LANDMARKS = { %s };\n' % ', '.join('%s: %s' % (k, js(v)) for k, v in marks.items()))
        w_('// Ellipsoid wrapping surfaces: centre, radii (cm) and the ellipsoid\'s own x, y, z axes, in neutral coordinates\n')
        w_('export const TSM_WRAPS = {\n%s\n};\n' % '\n'.join('  %s: %s,' % (k, js(v).replace('"seg"', 'seg').replace('"c"', 'c').replace('"r"', 'r').replace('"axes"', 'axes')) for k, v in WRAPS.items()))
        w_('// The elevation angle the moving points follow: the scapula\'s Y axis and the humerus\'s axial-rotation axis, neutral\n')
        w_('export const TSM_ELEVATION = { scapulaY: %s, axis: %s, ay: %s, az: %s };\n' % (js(ELV['scapulaY']), js(ELV['axis']), ELV['ay'], ELV['az']))
        w_('// Each muscle\'s path, origin first, as engine.mjs reads it; [optimal fibre length, tendon slack length] in m (subject)\n')
        w_('export const TSM_PATHS = {\n%s\n};\n' % '\n'.join('  %s: %s,' % (m, jsd(P_[m][0])) for m in NAMES))
        w_('export const TSM_LENGTHS = { %s };\n' % ', '.join('%s: [%s, %s]' % (m, round(P_[m][1]['optimal_fiber_length'], 4), round(P_[m][1]['tendon_slack_length'], 4)) for m in NAMES))
    print('// tsm.mjs: %s' % '; '.join(REG.values()), file=sys.stderr)

# ---- allmuscles.mjs: every muscle of the three models, for the whole-body figure (only when its path is given) ----
# python3 -I tools/from-opensim.py gait2392.osim arm26.osim Geometry bones.mjs TSM.osim TSM-Geometry tsm.mjs allmuscles.mjs > gait2392.mjs
# Each path is read as the model writes it and moved exactly as above; nothing is placed by hand. Wrapping surfaces are
# not read here (the figure draws straight lines between the points; the page says so). Each muscle also carries its
# maximum isometric force (N), optimal fibre length and tendon slack length (cm, as in the model file, unscaled): the
# figure sizes each muscle from them. Gait 2392's left side and the TSM's TRIlong, BIC_long and BIC_brevis are left out
# (the left mirrors the right; Arm26 already gives the triceps and biceps). The TSM's clavicle is registered like its
# scapula, by the clavicle mesh it shares with Arm26.
if len(sys.argv) > 8:
    gsub = dict(SEG); gsub.update({'calcn_r': 'foot', 'toes_r': 'foot', 'torso': 'torso'})
    def g_point(bn, loc):
        if bn == 'calcn_r': return ['foot'] + to_global('tibia_r', [loc[k] + cal[k] for k in range(3)])
        if bn == 'toes_r': return ['foot'] + to_global('tibia_r', [loc[k] + toe[k] for k in range(3)])
        if bn == 'torso': return ['torso'] + [r2(v) for v in torso(loc)]       # the figure puts it on the lumbar or thorax by height
        return [SEG[bn]] + to_global(bn, loc)
    def prm(b, keys=('max_isometric_force', 'optimal_fiber_length', 'tendon_slack_length')):
        v = [float(re.search(r'<%s>([^<]+)<' % k, b).group(1)) for k in keys]
        return [round(v[0], 1), round(100 * v[1], 2), round(100 * v[2], 2)]
    ALL, gsrc = [], open(sys.argv[1]).read()
    for mname, b in re.findall(r'<Thelen2003Muscle name="([^"]+)_r">(.*?)</Thelen2003Muscle>', gsrc, re.S):
        pts = []
        for kind, _, pb in re.findall(r'<(PathPoint|ConditionalPathPoint|MovingPathPoint) name="([^"]+)">(.*?)</\1>', b, re.S):
            bn = re.search(r'<socket_parent_frame>\s*([^<]+)<', pb).group(1).strip().split('/')[-1]
            if kind == 'MovingPathPoint':
                if mname not in patella: raise SystemExit('unexpected moving point in ' + mname)
                pts.append(['tibia', 'patella']); continue
            row = g_point(bn, [float(v) for v in re.search(r'<location>([^<]+)</location>', pb).group(1).split()])
            if kind == 'ConditionalPathPoint':
                coord = re.search(r'<socket_coordinate>\s*([^<]+)<', pb).group(1).strip().split('/')[-1]
                lo, hi = [float(v) for v in re.search(r'<range>([^<]+)</range>', pb).group(1).split()]
                if coord == 'knee_angle_r': row += [r2(-math.degrees(hi)), r2(-math.degrees(lo))]
                elif coord == 'hip_flexion_r': row.append({'hip': [r2(math.degrees(lo)), r2(math.degrees(hi))]})
                else: raise SystemExit('unexpected coordinate ' + coord)
            pts.append(row)
        ALL.append(['D', mname, prm(b), pts])
    for mname in ['BIClong', 'BICshort', 'BRA', 'TRIlong', 'TRIlat', 'TRImed']:
        b = re.search(r'<(\w+Muscle\w*) name="%s">(.*?)</\1>' % mname, arm, re.S).group(2)
        pts = []
        for _, pb in re.findall(r'<PathPoint name="([^"]+)">(.*?)</PathPoint>', b, re.S):
            loc = [float(v) for v in re.search(r'<location>([^<]+)</location>', pb).group(1).split()]
            pts.append(arm_global(re.search(r'<socket_parent_frame>\s*([^<]+)<', pb).group(1).strip().split('/')[-1], loc))
        ALL.append(['H', mname, prm(b), pts])
    # the TSM's clavicle: the same mesh as Arm26's, vertex for vertex, turned and moved
    K['clavicle'] = scale_of('clavicle')
    TC, AC = tvtp('clavicle.vtp'), vtp('ground_r_clavicle.vtp')[0]
    if len(TC) != len(AC): raise SystemExit('the TSM clavicle mesh is not Arm26\'s')
    Rc, tc = horn(TC, AC)
    onc = lambda p: [sum(Rc[k][c] * p[c] for c in range(3)) + tc[k] for k in range(3)]
    res_c = max(vlen(vsub(onc(a), b)) for a, b in zip(TC, AC))
    if res_c > 1e-4: raise SystemExit('the TSM clavicle mesh does not fit Arm26\'s: %.4f mm' % (1000 * res_c))
    TO['clavicle'] = lambda g: arm_global('base', onc(g))[1:]
    SKIP = {'TRIlong', 'BIC_long', 'BIC_brevis'}
    for mname, b in re.findall(r'<Millard2012EquilibriumMuscle name="([^"]+)">(.*?)</Millard2012EquilibriumMuscle>', tsm, re.S):
        if mname in SKIP: continue
        pts = []
        for kind, _, pb in re.findall(r'<(PathPoint|ConditionalPathPoint|MovingPathPoint) name="([^"]+)">(.*?)</\1>', b, re.S):
            bn = re.search(r'<socket_parent_frame>([^<]+)<', pb).group(1).split('/')[-1]
            if kind == 'PathPoint':
                pts.append([bn] + TO[bn](unscale(bn, [float(v) for v in re.search(r'<location>([^<]+)<', pb).group(1).split()]))); continue
            pts.append(P_[mname][0][len(pts)] if mname in P_ else None)       # the lat's moving points, read above
            if pts[-1] is None: raise SystemExit('unexpected moving point in ' + mname)
        ALL.append(['T', mname, prm(b), pts])
    with open(sys.argv[8], 'w') as fo:
        w_ = fo.write
        w_('// GENERATED by tools/from-opensim.py: every muscle path of the three models, for the whole-body figure. Do not edit by hand.\n')
        w_('// D: Gait 2392 (Delp et al. 1990; CC BY 3.0), right side. H: Arm26 (after Holzbaur et al. 2005; CC BY 3.0). T: the\n')
        w_('// thoracoscapular shoulder model (Seth et al. 2019; CC BY 4.0). Credits and the moves applied are as in gait2392.mjs,\n')
        w_('// bones.mjs and tsm.mjs; the TSM clavicle is Arm26\'s clavicle mesh turned and moved, all %d vertices within %.4f mm.\n' % (len(TC), 1000 * res_c))
        w_('// Points are [segment, x, y, z] in neutral global cm, as engine.mjs reads them ("torso" is Gait 2392\'s one trunk body);\n')
        w_('// two more numbers: only on the path between those knee flexions; { hip: [lo, hi] }: only between those hip flexions;\n')
        w_('// { elv }: a moving point (tsm.mjs). Wrapping surfaces are not included.\n')
        w_('// Each: [model, name, [max isometric force N, optimal fibre length cm, tendon slack length cm], path]\n')
        w_('export const ALL_MUSCLES = [\n%s\n];\n' % '\n'.join('  %s,' % jsd(a).replace('"hip"', 'hip') for a in ALL))
    print('// allmuscles.mjs: %d muscles' % len(ALL), file=sys.stderr)
