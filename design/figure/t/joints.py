# joints.py: the real bones (BodyParts3D, the same person as the muscles) inside his body, moving with it: spine, pelvis and the near leg.
# b.sh joints.py <view:step,...> -> out/bone-<view><step>.png (bones alone, same camera; laid over the body by reveal.py)
exec(open(__import__('os').environ['FIG']+'/t/tissue.py').read().split("\nif __name__=='__main__'")[0])
from bp import obj
def at(v): return np.stack([-v[:,1],v[:,2],-v[:,0]],1)/10
B_=lambda id: at(obj(id)[0])
def ends(id,frac=.06): v=B_(id); o=np.argsort(v[:,1]); n=max(8,int(len(v)*frac)); return v[o[-n:]].mean(0),v[o[:n]].mean(0)
HU,UL,RA,FE,TI,TA='FMA23130','FMA23467','FMA23464','FMA24474','FMA24477','FMA24482'; FEL='FMA24475'
def ball(id): f=B_(id); top=f[f[:,1]>f[:,1].max()-5]; return top[np.abs(top[:,2])<np.abs(top[:,2]).min()+4.6].mean(0)
def shoulder(id): h=B_(id); return h[h[:,1]>h[:,1].max()-4.5].mean(0)
hR,hL=ball(FE),ball(FEL); kE=(ends(FE)[1]+ends(TI)[0])/2; aE=B_(TA).mean(0); hE=(hR+hL)/2; sE=(shoulder(HU)+shoulder('FMA23131'))/2
hc=(head('upperleg01.L')+head('upperleg01.R'))/2; sc_=(head('upperarm01.L')+head('upperarm01.R'))/2; ky=(sc_[1]-hc[1])/(sE[1]-hE[1]); kz=(head('upperleg01.R')-head('upperleg01.L'))[2]/(hR-hL)[2]; kx=ky
def trunk(v):      # atlas to his standing body: exact at the hips, easing to the shoulders' own line higher up
    t=np.clip((v[:,1]-hE[1])/(sE[1]-hE[1]),0,1)[:,None]; k=np.array([kx,ky,kz]); return (1-t)*(hc+(v-hE)*k)+t*(sc_+(v-sE)*k)
def limb(v,a,b,A,B): R=aim(EYE3,b-a,B-A); return (v-a)@R.T*(np.linalg.norm(B-A)/np.linalg.norm(b-a))+A
PN={l.split('\t')[0]:l.rstrip('\n').split('\t')[1] for l in open(os.path.dirname(os.path.dirname(__import__('bp').D))+'/parts_list_e.txt') if '\t' in l}
ID={v:k for k,v in PN.items()}; ORD=['first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth']
BONES=[]      # name, points at rest, faces, part
def add(n,part,f): v,t=obj(ID[n]); BONES.append((n,f(at(v)),t,part))
for i in range(5): add(ORD[i]+' lumbar vertebra','spine',trunk)
for i in range(12): add(ORD[i]+' thoracic vertebra','spine',trunk)
for i in range(2,7): add(ORD[i]+' cervical vertebra','spine',trunk)
for r_,(k_,c_) in {'lumbar':(5,0),'thoracic':(12,0),'cervical':(7,2)}.items():
    for i in range(c_,k_): add(f'intervertebral disk of {ORD[i]} {r_} vertebra','disc',trunk)
for n in('sacrum','right hip bone','left hip bone'): add(n,'pelvis',trunk)
hp,kn,an=(head(b+'.R') for b in('upperleg01','lowerleg01','foot'))
add('right femur','femur',lambda v:limb(v,hR,kE,hp,kn))
for n in('right tibia','right fibula'): add(n,'tibia',lambda v:limb(v,kE,aE,kn,an))
add('right patella','patella',lambda v:limb(v,hR,kE,hp,kn))
CH=['root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head']; CY=[HEADS[IDX[b]][1] for b in CH]
def bone_mat(col): m=mat_principled('bone',hexc(col),.5,0,.35); return m
BM={'bone':bone_mat('#d9ccb0'),'disc':bone_mat('#8fa3b8')}; OBJ=[]
for n,v,t,part in BONES:
    m=bpy.data.meshes.new(n); m.from_pydata(theirs(v).tolist(),[],t.tolist()); m.shade_smooth(); o=bpy.data.objects.new(n,m); sc.collection.objects.link(o); m.materials.append(BM['disc' if part=='disc' else 'bone']); o.hide_render=True; OBJ.append(o)
def pose_bones(D,P):
    go=lambda b,v:(v-HEADS[IDX[b]])@D[b].T+P[IDX[b]]; F,T=D['upperleg02.R'],D['lowerleg01.R']
    for o,(n,v,t,part) in zip(OBJ,BONES):
        if part in('spine','disc'):
            c=v.mean(0); i=int(np.clip(np.searchsorted(CY,c[1])-1,0,len(CH)-2)); f=np.clip((c[1]-CY[i])/(CY[i+1]-CY[i]),0,1); a,b=CH[i],CH[i+1]
            lo_,hi_=(CH[max(0,i-1)],a) if f<.5 else (a,b); w=f+.5 if f<.5 else f-.5; R=slerp(D[lo_],D[hi_],w); x=(v-c)@R.T+(1-w)*go(lo_,c[None])+w*go(hi_,c[None])
        elif part=='pelvis': x=go('root',v)
        elif part=='femur': x=go('upperleg02.R',v)
        elif part=='tibia': x=go('lowerleg01.R',v)
        else:      # the kneecap slides round the end of the thigh bone and stays under the skin
            k=IDX['lowerleg01.R']; x=(v-HEADS[k])@slerp(F,T,.6).T+P[k]; bvh=BVHTree.FromPolygons([tuple(q) for q in POSED['X']],quadsB.tolist()); n=unit(x.mean(0)-P[k]); hit=bvh.ray_cast(Vector(P[k]),Vector(n),20)[0]
            if hit is not None: x=x+n*min(0,np.linalg.norm(np.array(hit)-P[k])-.9-((x-P[k])@n).max())
        o.data.vertices.foreach_set('co',theirs(x).astype('f4').ravel()); o.data.update()
POSED={}
_dp=deform
def deform(D,P): POSED.update(D={k:v.copy() for k,v in D.items()},P=P.copy()); POSED['X']=_dp(D,P); return POSED['X']
def bones_shot(path,others):
    hid=[q for q in others if not q.hide_render]
    for q in hid: q.hide_render=True
    for q in OBJ: q.hide_render=False
    shot(path)
    for q in hid: q.hide_render=False
    for q in OBJ: q.hide_render=True
def spots(D,P):      # places worth naming, in the picture
    from bpy_extras.object_utils import world_to_camera_view as wtc
    sc.view_layers[0].update()
    def mid(n): o=next(o for o in OBJ if o.name.startswith(n)); v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); return ours(v.reshape(-1,3).astype('f8')).mean(0)
    r={'hip':P[IDX['upperleg01.R']],'knee':P[IDX['lowerleg01.R']],'back':mid('first lumbar vertebra'),'tail':mid('sacrum')}
    return {n:[round(q.x,4),round(1-q.y,4)] for n,x in r.items() for q in[wtc(sc,CAM,vec(x))]}
def three(key,k,path,looks=('plain','real','bone')):      # one moment, three ways: plain, with its muscles, its bones alone; and where the names go
    global PLAIN
    PLAIN=False; o,ob,slot=stage(key,k); D,P=POSED['D'],POSED['P']; pose_bones(D,P); a=anchors(key,o); a.update(spots(D,P)); main=np.empty(NV,'f4'); q=o.data.attributes['main'].data; q.foreach_get('value',main)
    for l in looks:
        if l=='bone': sc.cycles.samples=24; bones_shot(path(l),[o]+ob+[e for e,_ in EY]); sc.cycles.samples=SPP; continue
        q.foreach_set('value',main if l=='real' else main*0); o.data.update(); put(MT[l],o,slot,rims); shot(path(l))
    for q in[o]+ob: bpy.data.meshes.remove(q.data)
    return a
SPP=int(os.environ.get('SPP',48)); MT={n:tmats(n) for n in('plain','real')} if __name__=='__main__' else {}; rims=RIMS()
if __name__=='__main__' and sys.argv[-2]=='film':      # joints.py film <view,from,to,steps>; LOOKS= (empty) only works out where the names go
    key,lo,hi,c=sys.argv[-1].split(','); d=f'{S}out/film-{BODY[0]}-{key}-'; A=[]
    for l in('plain','real','bone'): os.makedirs(d+l,exist_ok=True)
    for i in range(int(c)): A.append(three(key,float(lo)+(float(hi)-float(lo))*i/(int(c)-1),lambda l:f'{d}{l}/{i:03d}.png',[l for l in os.environ.get('LOOKS','plain,real,bone').split(',') if l])); json.dump({n:[x[n] for x in A] for n in A[0]},open(f'{S}out/anchors-{key}.json','w'))
elif __name__=='__main__':
    for x in sys.argv[-1].split(','): key,k=x.split(':'); a=three(key,k,lambda l:f'{S}out/'+(f'bone-{key}{k}.png' if l=='bone' else f'tis-{key}{k}-{l}.png')); print('LOG',key,k,a)
