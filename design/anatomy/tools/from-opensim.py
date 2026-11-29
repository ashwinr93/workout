"""Writes gait2392.mjs: the lower-limb muscle paths and knee geometry of the OpenSim Gait 2392 model
(Delp et al. 1990; CC BY 3.0), moved into this project's coordinates and scaled to de Leva's segment lengths.

    curl -o gait2392.osim https://raw.githubusercontent.com/opensim-org/opensim-models/master/Models/Gait2392_Simbody/gait2392_thelen2003muscle.osim
    curl -o arm26.osim https://raw.githubusercontent.com/opensim-org/opensim-models/master/Models/Arm26/arm26.osim
    python3 tools/from-opensim.py gait2392.osim arm26.osim > gait2392.mjs

The arm model (Arm26, adapted by the OpenSim team from Holzbaur's upper-limb model; CC BY 3.0) gives the biceps.

Nothing here is typed by hand: every number in gait2392.mjs is read from the model file.
The model's axes are already ours (X forward, Y up, Z to the person's right), in metres.
Ours: cm, origin midway between the hip joint centres, standing in the anatomical position.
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

# ---- Arm26: biceps (and brachialis, triceps for later) ----
arm = open(sys.argv[2]).read()
GH, EJC, UPPER_ARM = [-0.5, 51.55, 18.2], [-0.5, 23.38, 18.2], 28.17     # skeleton.mjs: shoulder and elbow joint centres; de Leva upper arm
def offs(name):
    j = re.search(r'<CustomJoint name="%s">(.*?)</CustomJoint>' % name, arm, re.S).group(1)
    return [float(v) for v in re.search(r'<translation>([^<]+)<', j).group(1).split()]     # the parent's offset frame comes first
sh, el = offs('r_shoulder'), offs('r_elbow')
sa = UPPER_ARM / (100 * math.sqrt(sum(v * v for v in el)))
def arm_global(body, p):
    if body == 'base': return ['scapula'] + [r2(GH[i] + 100 * sa * (p[i] - sh[i])) for i in range(3)]
    if body == 'r_humerus': return ['humerus'] + [r2(GH[i] + 100 * sa * p[i]) for i in range(3)]
    if body == 'r_ulna_radius_hand': return ['forearm'] + [r2(EJC[i] + 100 * sa * p[i]) for i in range(3)]
    raise SystemExit('unexpected body ' + body)
print('// From the OpenSim Arm26 model (Reinbolt, Seth, Habib, Hamner, after Holzbaur 2004; CC BY 3.0), scaled x%.4f to de Leva\'s' % sa)
print('// upper arm and hung from this skeleton\'s shoulder and elbow joint centres. Its fixed "base" points sit on the scapula.')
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
