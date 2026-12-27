import sys; sys.path.insert(0,__import__('os').environ['FIG']+'/t')
from rig import *; from bp import obj,D as BD
import re,time
t0=time.time()
def at(v): return np.stack([-v[:,1],v[:,2],-v[:,0]],1)/10
PN=dict(l.rstrip('\n').split('\t')[:2] for l in open(BD+'../parts_list_e.txt') if '\t' in l); have={f[:-4].replace('nsn','') for f in os.listdir(BD)}
R=[ # key, pattern (side word removed)
('trapU','descending part of trapezius'),('trapM','transverse part of trapezius'),('trapL','ascending part of trapezius'),('scm','sternocleidomastoid'),('neck','splenius capitis|splenius cervicis|levator scapulae|semispinalis capitis|scalenus.*'),
('deltF','clavicular part of deltoid'),('deltM','acromial part of deltoid'),('deltR','spinal part of deltoid'),('pec','.* part of pectoralis major|pectoralis minor'),
('biceps','(long|short) head of biceps brachii'),('brachialis','brachialis|coracobrachialis'),('triLong','long head of triceps brachii'),('triLat','lateral head of triceps brachii'),('triMed','medial head of triceps brachii'),
('brachiorad','brachioradialis'),('foreExt','.*extensor carpi.*|extensor digitorum|extensor digiti minimi|abductor pollicis longus|extensor pollicis.*|supinator.*|anconeus'),('foreFlex','.*flexor carpi.*|palmaris longus|.*flexor digitorum superficialis|.*flexor digitorum profundus|flexor pollicis longus|.*pronator teres|pronator quadratus'),
('infra','infraspinatus muscle|teres minor|supraspinatus'),('teresMaj','teres major|subscapularis'),('rhom','rhomboid major|rhomboid minor'),('lat','latissimus dorsi'),('serratus','serratus anterior'),('erector','.*longissimus.*|.*iliocostalis.*|spinalis.*|serratus posterior.*|semispinalis thoracis|semispinalis cervicis|quadratus lumborum'),
('abs','rectus abdominis'),('oblique','external oblique|internal oblique|transversus abdominis'),
('gmax','gluteus maximus'),('gmed','gluteus medius|gluteus minimus'),('tfl','tensor fasciae latae'),('itb','iliotibial tract'),
('rf','rectus femoris'),('vl','vastus lateralis|vastus intermedius'),('vm','vastus medialis'),('sart','sartorius'),('grac','gracilis'),('addl','adductor longus|adductor brevis|pectineus'),('addm','adductor magnus|adductor minimus'),
('bf','(long|short) head of biceps femoris'),('st','semitendinosus'),('sm','semimembranosus'),
('gasM','medial head of gastrocnemius'),('gasL','lateral head of gastrocnemius'),('soleus','soleus'),('tibA','tibialis anterior'),('fib','fibularis longus|fibularis brevis|fibularis tertius'),('extDig','extensor digitorum longus|extensor hallucis longus')]
KEYS=[k for k,_ in R]; V,T,own=[],[],[]; n=0; cnt={}
side=lambda s:(re.sub(r'\b(left|right) ','',s),'L' if 'left ' in s else 'R' if 'right ' in s else '')
bones=re.compile(r'(hip bone|sacrum|scapula|clavicle|body of sternum|manubrium|tibia|fibula|patella|humerus|femur|ulna|radius)$')
for id,nm in PN.items():
    if id not in have: continue
    b,s=side(nm); k=next((i for i,(_,p) in enumerate(R) if re.fullmatch(p,b)),None)
    if k is None:
        continue
    v,f=obj(id); V.append(at(v)); T.append(f+n); n+=len(v); own+=[k]*len(f); cnt[R[k][0]]=cnt.get(R[k][0],0)+1
print('LOG missing',[k for k in KEYS if k not in cnt],'meshes',sum(cnt.values()))
V=np.concatenate(V);T=np.concatenate(T);own=np.array(own); bvh=BVHTree.FromPolygons([tuple(v) for v in V],T.tolist())
X=np.load(S+'data/reg.npy'); level(3); set_base(X); H=ours(dense())
dg=bpy.context.evaluated_depsgraph_get(); m3=man.evaluated_get(dg).to_mesh(); E3=np.empty(len(m3.edges)*2,'i4'); m3.edges.foreach_get('vertices',E3); E3=E3.reshape(-1,2); D3=np.bincount(E3.ravel(),minlength=len(H))[:,None]
m3.calc_loop_triangles(); tr=np.empty(len(m3.loop_triangles)*3,'i4'); m3.loop_triangles.foreach_get('vertices',tr); tr=tr.reshape(-1,3)
def nb(X): o=np.zeros_like(X); np.add.at(o,E3[:,0],X[E3[:,1]]); np.add.at(o,E3[:,1],X[E3[:,0]]); return o/D3
fn=np.cross(H[tr[:,1]]-H[tr[:,0]],H[tr[:,2]]-H[tr[:,0]]); nn=np.zeros_like(H)
for i in range(3): np.add.at(nn,tr[:,i],fn)
for _ in range(40): nn=nb(nn)
nn=unit(nn); ITB=KEYS.index('itb'); OB=KEYS.index('oblique'); AB=KEYS.index('abs'); lab=np.full(len(H),-1,'i2'); dep=np.zeros(len(H),'f4')
for i in range(len(H)):
    p=H[i]+nn[i]*1.0; o=0.
    ob=False
    for hop in range(5):
        c,_,t_,d=bvh.ray_cast(Vector(p),Vector(-nn[i]),6.-o)
        if c is None: break
        o+=d
        if own[t_]==ITB: p=np.array(c)-nn[i]*.05; continue
        if ob and own[t_]!=AB and own[t_]!=OB: break
        if own[t_]==OB and p is not None and abs(H[i,2])<9 and H[i,0]>12 and o<4.5:   # the flat sheath in front of the abs
            if not ob: ob=True; lab[i]=OB; dep[i]=o-1
            p=np.array(c)-nn[i]*.05; continue
        lab[i]=own[t_]; dep[i]=o-1; break
print('LOG rays',round(time.time()-t0,1),{k:int((lab==i).sum()) for i,k in enumerate(KEYS)},'none',int((lab<0).sum()),np.percentile(dep[lab>=0],[5,50,95]))
np.savez(S+'data/lab2.npz',lab=lab,dep=dep,H=H,keys=np.array(KEYS)); np.save(S+'data/E3.npy',E3)
