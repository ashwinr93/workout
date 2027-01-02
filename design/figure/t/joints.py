# joints.py: the real bones (BodyParts3D, the same person as the muscles) inside his body, moving with it: spine, ribs, pelvis, the near leg and the near arm to the wrist.
# b.sh joints.py <view:step,...> -> out/bone-<view><step>.png (bones alone, same camera; laid over the body by reveal.py)
exec(open(__import__('os').environ['FIG']+'/t/tissue.py').read().split("\nif __name__=='__main__'")[0])
from bp import obj; from shots import *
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
# ribs and breastbone with the trunk; the shoulder blade and collarbone moved out to his own shoulder; the arm laid on his arm
sR=shoulder(HU); eE=ends(HU)[1]+np.array([0,1.1,0]); wE=(ends(UL)[1]+ends(RA)[1])/2; sp,ep,wp=(head(b+'.R') for b in('upperarm01','lowerarm01','wrist')); off=sp-trunk(sR[None])[0]
for i in range(12):
    for sd in('right','left'): add(f'{sd} {ORD[i]} rib',f'rib{i}',trunk)
for n in('manubrium','body of sternum','right costal cartilage','left costal cartilage'): add(n,'front',trunk)
def girdle(v): return trunk(v)+off*np.clip((v[:,2:]-2)/(sR[2]-4),0,1)
add('right clavicle','clavicle',girdle); add('right scapula','scapula',lambda v:trunk(v)+off)
add('right humerus','humerus',lambda v:limb(v,sR,eE,sp,ep)); add('right ulna','ulna',lambda v:limb(v,eE,wE,ep,wp)); add('right radius','radius',lambda v:limb(v,eE,wE,ep,wp))
RB={n:v for n,v,t,p in BONES}; TV=[RB[ORD[i]+' thoracic vertebra'].mean(0) for i in range(12)]
_top=lambda v,f=.08:v[v[:,1]>np.percentile(v[:,1],100-100*f)].mean(0); _bot=lambda v,f=.08:v[v[:,1]<np.percentile(v[:,1],100*f)].mean(0)
RAx=(_top(RB['right radius']),_bot(RB['right radius']),_bot(RB['right ulna']))      # radius head, its wrist end, the ulna's wrist end
_t=RB['right tibia']; _t=_t[(_t[:,1]<_t[:,1].max()-3)&(_t[:,1]>_t[:,1].max()-7)]; TUB=_t[np.argmax(_t[:,0])]; _p=RB['right patella']; APEX=_p[np.argmin(_p[:,1])]; PC=_p.mean(0); LT=np.linalg.norm(APEX-TUB)      # the tendon below the kneecap keeps this length
CH=['root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head']; CY=[HEADS[IDX[b]][1] for b in CH]
def bone_mat(col): m=mat_principled('bone',hexc(col),.5,0,.35); return m
BM={'bone':bone_mat('#d9ccb0'),'disc':bone_mat('#8fa3b8'),'gristle':bone_mat('#a9b4bd'),'dim':bone_mat('#4f5a68')}; OBJ=[]
for n,v,t,part in BONES:
    m=bpy.data.meshes.new(n); m.from_pydata(theirs(v).tolist(),[],t.tolist()); m.shade_smooth(); o=bpy.data.objects.new(n,m); sc.collection.objects.link(o); m.materials.append(BM['disc' if part=='disc' else 'gristle' if 'cartilage' in n else 'bone']); o.hide_render=True; OBJ.append(o)
RC=np.mean([RB[f'right {ORD[i]} rib'].mean(0)*np.array([1,1,.35]) for i in range(1,7)],0)      # about the middle of the ribs under the blade
def SCAP(D,u):      # the shoulder blade slides round the ribs to wherever the shoulder has gone
    T=D['spine01']; c=T@(RC-HEADS[IDX['spine01']])+POSED['P'][IDX['spine01']]; return aim(T,T@(sp-RC),u-c)
def pose_bones(D,P):
    go=lambda b,v:(v-HEADS[IDX[b]])@D[b].T+P[IDX[b]]; F,T=D['upperleg02.R'],D['lowerleg01.R']
    def back(v,c):      # moves with the spine at the height of c
        i=int(np.clip(np.searchsorted(CY,c[1])-1,0,len(CH)-2)); f=np.clip((c[1]-CY[i])/(CY[i+1]-CY[i]),0,1); a,b=CH[i],CH[i+1]
        lo_,hi_=(CH[max(0,i-1)],a) if f<.5 else (a,b); w=f+.5 if f<.5 else f-.5; R=slerp(D[lo_],D[hi_],w); return (v-c)@R.T+(1-w)*go(lo_,c[None])+w*go(hi_,c[None])
    u,el,wr=P[IDX['upperarm01.R']],P[IDX['lowerarm01.R']],P[IDX['wrist.R']]; H_=D['upperarm02.R']; U_=aim(H_,H_@(wp-ep),wr-el)
    for o,(n,v,t,part) in zip(OBJ,BONES):
        if part in('spine','disc'): x=back(v,v.mean(0))
        elif part.startswith('rib'): x=back(v,TV[int(part[3:])])
        elif part=='front': x=back(v,TV[4])
        elif part=='pelvis': x=go('root',v)
        elif part=='femur': x=go('upperleg02.R',v)
        elif part=='tibia': x=go('lowerleg01.R',v)
        elif part=='clavicle':      # from the breastbone to the shoulder, wherever that has gone
            m=v[v[:,2]<np.percentile(v[:,2],6)].mean(0); m2=back(m[None],TV[1])[0]; x=(v-m)@aim(D['spine01'],D['spine01']@(sp-m),u-m2).T+m2
        elif part=='scapula': x=(v-sp)@SCAP(D,u).T+u
        elif part=='humerus': x=(v-sp)@H_.T+u
        elif part=='ulna': x=(v-ep)@U_.T+el
        elif part=='radius':      # rolls round the ulna until its wrist end is on the thumb's side of the hand
            rh,rw,uw=[(q-ep)@U_.T+el for q in RAx]; ax=unit(uw-rh); th=D['wrist.R']@HAND['.R']['kn']; f1,f2=[unit(q-(q@ax)*ax) for q in(rw-uw,th)]; an_=np.arctan2(np.cross(f1,f2)@ax,f1@f2); x,y,z=ax; K_=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); R=np.eye(3)+np.sin(an_)*K_+(1-np.cos(an_))*K_@K_; x=((v-ep)@U_.T+el-rh)@R.T+rh
        else:      # the kneecap turns two thirds as far as the knee bends (published ratio), as far round the joint as the tendon below it allows, and stays under the skin
            k=IDX['lowerleg01.R']; R=slerp(F,T,2/3); c0=PC-HEADS[k]; ax_=APEX-PC; tub=(TUB-HEADS[k])@T.T+P[k]; bvh=BVHTree.FromPolygons([tuple(q) for q in POSED['X']],quadsB.tolist()); best=None
            for g in np.linspace(0,1,41):
                d=slerp(F,T,g)@c0; c=P[k]+d; hit=bvh.ray_cast(Vector(P[k]),Vector(unit(d)),20)[0]
                if hit is not None: c=c+unit(d)*min(0,np.linalg.norm(np.array(hit)-P[k])-.9-(((v-PC)@R.T)@unit(d)).max()-np.linalg.norm(d))
                e=abs(np.linalg.norm(c+R@ax_-tub)-LT)
                if best is None or e<best[0]: best=(e,c,g)
            x=(v-PC)@R.T+best[1]; POSED['cap']=best
        o.data.vertices.foreach_set('co',theirs(x).astype('f4').ravel()); o.data.update()
POSED={}; PROPS={}
_make=make
def make(pr,*a): w=[q[1] for q in pr if q[0]=='db']; PROPS['w']=w[0] if w else None; PROPS['w2']=w[1] if len(w)>1 else None; PROPS['kinds']=[q[0] for q in pr]; PROPS['couch']=next((q for q in pr if q[0]=='couch'),None); PROPS['cushion']=next((q for q in pr if q[0]=='cushion'),None); PROPS['rail']=next((np.array([q[1]-2,q[3],q[2]]) for q in pr if q[0]=='chair'),None); PROPS['edge']=next((np.array([q[1],q[5],q[4]]) for q in pr if q[0]=='seat'),None); return _make(pr,*a)
_dp=deform
def deform(D,P): POSED.update(D={k:v.copy() for k,v in D.items()},P=P.copy()); POSED['X']=_dp(D,P); return POSED['X']
def bones_shot(path,others,key):
    hid=[q for q in others if not q.hide_render]
    for q in hid: q.hide_render=True
    for q,b in zip(OBJ,BONES):
        q.hide_render=not b[3].startswith(BONESET[key])
        if key=='s': q.data.materials[0]=BM['bone' if b[3] in('clavicle','scapula','humerus','ulna','radius') else 'dim']      # the ribs stay quiet behind the shoulder blade and arm
    shot(path)
    for q in hid: q.hide_render=False
    for q in OBJ: q.hide_render=True
_pb=pose_bones; _bs=bones_shot; _q=next(o for o in OBJ if o.name=='right scapula'); BL2=_q.copy(); BL2.data=_q.data.copy(); BL2.data.flip_normals(); BL2.hide_render=True; sc.collection.objects.link(BL2)
def pose_bones(D,P):      # the incline press shows both shoulder blades: the left one is the right one's mirror image, since both sides of him do the same there
    _pb(D,P)
    if 'ip' in D or 'bnp' in D:
        o=next(o for o in OBJ if o.name=='right scapula'); v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); BL2.data.vertices.foreach_set('co',theirs(ours(v.reshape(-1,3).astype('f8'))*[1,1,-1.]).astype('f4').ravel()); BL2.data.update()
def bones_shot(path,others,key): BL2.hide_render=not key.startswith(('ip','bnp')); _bs(path,others,key); BL2.hide_render=True
WALL=-20.6      # just behind him: his hips reach it part way down (step 22), when the coach says to tap it
_co={}
def skin_of(o): v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); return v.reshape(-1,3)
def course(n):      # five places on his skin along a working muscle of the near side: the lats from the low back up to the armpit, the upper back from the shoulder blade in to the spine
    if 'rest' not in _co: set_base(RESTB); q=build(); _co['rest']=ours(skin_of(q).astype('f8')); bpy.data.meshes.remove(q.data); set_base(POSED['X'])
    if n not in _co:
        X=_co['rest']; m=np.where((mask([n],1)>.6)&(SIDE>0)&(X[:,0]<HEADS[IDX['upperarm01.R']][0]))[0]; q=X[m]; t=q@(unit(np.array([0,1.,.55])) if n=='lats' else np.array([0,0,-1.])); lo,hi=np.percentile(t,[8,92]); _co[n]=[]
        for x in np.linspace(lo,hi,5): b=np.abs(t-x)<(hi-lo)*.09; c=q[b].mean(0); _co[n].append(m[np.argmin(np.linalg.norm(q-c,axis=1))])
    return _co[n]
def courses(o):      # and where they are now, in the picture
    from bpy_extras.object_utils import world_to_camera_view as wtc
    v=skin_of(o); return {f'{n}{i}':[round(q.x,4),round(1-q.y,4)] for n in('lats','upperback') for i,j in enumerate(course(n)) for q in[wtc(sc,CAM,Vector(v[j]))]}
def swell_row(o,D,P,key,ex='sarow',side=1,ms=('lats','upperback')):      # the row's muscles as they shorten: thicker by what keeps their volume the same, drawn 3 times true like the others (flex.py). Lengths: the lats from the middle of their line on the spine to the upper arm bone, the upper back from the spine to the shoulder blade's inner edge
    def lens(D,P):
        pose_bones(D,P); mid=lambda n:ours(np.array([v.co[:] for v in next(o for o in OBJ if o.name==n).data.vertices])); sp_=mid('twelfth thoracic vertebra').mean(0); hu=P[IDX['upperarm01.R']]+D['upperarm01.R']@(unit(ep-sp)*5); b=mid('right scapula'); t4=mid('fourth thoracic vertebra').mean(0); e=b[np.argsort(np.linalg.norm(b-t4,axis=1))[:40]].mean(0); return np.array([np.linalg.norm(hu-sp_),np.linalg.norm(e-t4)])
    k='swell'+ex
    if k not in _co: _co[k]=(lens(*pose(ex,0.)[:2])+lens(*pose(ex,1.)[:2]))/2
    L=lens(D,P)/_co[k]; g=np.zeros(NV); w=np.zeros(NV)
    for n,l,d in(('lats',L[0],1.3),('upperback',L[1],1.6)): x=mask([n],side)*(n in ms); g+=x*3*(l**-.5-1)*d; w+=x
    for _ in range(40): g=.35*g+.65*nbf(g); w=.35*w+.65*nbf(w)
    b=np.clip(bulk(SET[key][1][0],side),0,1); push=np.minimum(g/np.maximum(w,1e-3),.7 if ms==('upperback',) else 9.)*b*b*(3-2*b); attr(o,'push',push); print('LOG row muscles, length against the middle of the rep',L.round(2),'thicker by cm',push.min().round(2),push.max().round(2))
def lh_keep():      # the lying stretch's red without the scrap that sits on the other thigh: found once with the legs apart, where only that leg lies on the mat
    if 'lhred' not in _co:
        old={k:v.copy() if hasattr(v,'copy') else v for k,v in POSED.items()}; set_base(deform(*pose('lhhold',0.)[:2])); q=build(); X=ours(skin_of(q).astype('f8')); bpy.data.meshes.remove(q.data); POSED.update(old); set_base(POSED['X']); x=1.-((X[:,1]<FL+24)&(X[:,0]>4.)&(_H[:,2]<4.))
        for _ in range(3): x=.35*x+.65*nbf(x)
        _co['lhred']=x
    return _co['lhred']
_ptj=paint
def whole_red(mains):      # the chest-supported row shows both sides of his back: the hairline the lats' long tendon leaves round his lower back, and the scraps at the backs of his arms, are left out; the broad red stays as it is
    if 'whole' not in _co:
        st=lambda x,a,b:(lambda x:x*x*(3-2*x))(np.clip((x-a)/(b-a),0,1)); x=st(bulk(mains),.36,.62)*(1-st(_f['tendon'],.15,.95))
        for _ in range(45): x=.35*x+.65*nbf(x)
        course('lats'); X=_co['rest']; arm=0.
        for s in('.R','.L'): a,e=head('upperarm01'+s),head('lowerarm01'+s); v=X-a; u=unit(e-a); g=v@u; arm=np.maximum(arm,st(g,3.,5.)*(1-st(np.linalg.norm(v-g[:,None]*u,axis=1),6.,7.)))
        _co['whole']=st(x,.22,.36)*(1-arm)
    return _co['whole']
def so_keep():      # the seated press's red without the thin point the triceps' inner head sends down his side from the armpit
    if 'sored' not in _co:
        st=lambda x,a,b:(lambda x:x*x*(3-2*x))(np.clip((x-a)/(b-a),0,1)); course('lats'); X=_co['rest']; cut=0.
        for s in('.R','.L'): a,e=head('upperarm01'+s),head('lowerarm01'+s); u=unit(e-a); d=np.array([0,0,-1. if s=='.R' else 1.]); d=unit(d-(d@u)*u); v=X-a; cut=np.maximum(cut,st(v@u,6.,9.)*st(v@d,2.6,4.2))
        _co['sored']=1-cut
    return _co['sored']
def paint(o,mains,*a,**k):      # cat-cow's red runs up both sides of his spine: the small patch on the back of his pelvis, cut off from the rest, is left out (cc: the muscles of render.py's SET)
    _ptj(o,mains,*a,**k)
    keep=np.clip((_H[:,1]-92.)/2,0,1) if mains==['lowerback','upperback'] else 1-_TN['open']*(SIDE<0)*np.clip((np.abs(_H[:,2])-2.)/3,0,1) if mains==['upperback'] and _TN.get('open') else np.clip((_H[:,1]-20.5)/2.5,0,1) if mains==['wcgas'] else lh_keep() if mains==['lhhams'] else cg_keep() if mains==['adductors'] else None      # thread the needle, opened: the far half of the red is behind him but for a scrap that would hang below his ear like an earring, so that half fades. The calf's red ends where its flesh does, not in a thin line round its tendon
    if mains in(['lats','upperback'],['lats']) and not k.get('side',0): keep=whole_red(mains)
    if mains==['shoulders','triceps']: keep=so_keep()
    if mains==['scobl','forearms']: sc_red(o)
    if mains==['bqquads','gmax']: keep=bq_red()
    if mains==['lxquads']: keep=bq_red()
    if mains==['lchams']: keep=lc_red()
    if mains==['gmax','hams','lowerback']: PLAIN or dlb_red(o)
    if keep is not None:
        for n in('main','bulk'): v=np.empty(NV,'f4'); q=o.data.attributes[n].data; q.foreach_get('value',v); q.foreach_set('value',v*keep)
def swell_press(o,D,P,key,ex='press'):      # the press's muscles as they shorten, by the same rule: the chest from the breastbone to the upper arm bone, the triceps from the top of the arm round the back of the elbow. Straight lines on this figure, not a published model's
    def lens(D,P):
        T=D['spine01']; a,e,w=(P[IDX[b+'.R']] for b in('upperarm01','lowerarm01','wrist')); f=unit(w-e); u=unit(e-a); back=unit(-(f-(f@u)*u)); hu=a+u*6; br=P[IDX['spine01']]+T@(np.array([HEADS[IDX['spine01']][0]+13.,HEADS[IDX['upperarm01.R']][1]-9.,1.5])-HEADS[IDX['spine01']]); return np.array([np.linalg.norm(hu-br),np.linalg.norm(e-a-u*4)+2.3*np.arccos(np.clip(u@f,-1,1))])
    if ex not in _co: _co[ex]=(lens(*pose(ex,0.)[:2])+lens(*pose(ex,1.)[:2]))/2
    L=lens(D,P)/_co[ex]; g=np.zeros(NV); w=np.zeros(NV)
    for n,l,d in(('chest',L[0],1.8),('triceps',L[1],2.2)): x=mask([n],0); g+=x*3*(l**-.5-1)*d; w+=x
    for _ in range(40): g=.35*g+.65*nbf(g); w=.35*w+.65*nbf(w)
    b=np.clip(bulk(SET[key][1][0],0),0,1); push=g/np.maximum(w,1e-3)*b*b*(3-2*b); attr(o,'push',push); print('LOG press muscles, length against the middle of the rep',L.round(2),'thicker by cm',push.min().round(2),push.max().round(2))
def swell_sumo(o,D,P,key):      # the sumo deadlift's muscles as they shorten, by the same rule, on straight lines on this figure: the glutes from the back of the pelvis to the top of the thigh bone, the hamstrings from the seat bone to below the knee, the adductors from the pubic bone to the middle of the thigh bone
    def lens(D,P):
        R=D['root']; H,K=P[IDX['upperleg01.R']],P[IDX['lowerleg01.R']]; F,T=D['upperleg02.R'],D['lowerleg01.R']; p=lambda *v:H+R@np.array(v,float); return np.array([np.linalg.norm(p(-10,6,-7)-(H+F@np.array([-2,-10,3.]))),np.linalg.norm(p(-4,-8,-5)-(K+T@np.array([-3,-4,0.]))),np.linalg.norm(p(4,-5,-9)-(H+F@np.array([0,-24,0.])))])
    if 'swells' not in _co: _co['swells']=(lens(*pose('sumodl',0.)[:2])+lens(*pose('sumodl',1.)[:2]))/2
    L=lens(D,P)/_co['swells']; g=np.zeros(NV); w=np.zeros(NV)
    for n,l,d in(('gmax',L[0],2.2),('hams',L[1],1.8),('adductors',L[2],1.6)): x=mask([n],0); g+=x*3*(l**-.5-1)*d; w+=x
    for _ in range(40): g=.35*g+.65*nbf(g); w=.35*w+.65*nbf(w)
    b=np.clip(bulk(SET[key][1][0],0),0,1); push=np.clip(g/np.maximum(w,1e-3),-.8,.8)*b*b*(3-2*b); attr(o,'push',push); print('LOG sumo muscles, length against the middle of the rep',L.round(2),'thicker by cm',push.min().round(2),push.max().round(2))
def swell_split(o,D,P,key):      # the split squat's, on the front leg, by the same rule and lines: the glutes as above, the quads down the front of the thigh and round the knee
    def lens(D,P):
        R=D['root']; H,K,A=(P[IDX[b+'.R']] for b in('upperleg01','lowerleg01','foot')); return np.array([np.linalg.norm(H+R@np.array([-10.,6,-7])-(H+D['upperleg02.R']@np.array([-2,-10,3.]))),34+4.5*np.arccos(np.clip(unit(K-H)@unit(A-K),-1,1))])
    if 'swellp' not in _co: _co['swellp']=(lens(*pose('splitsquat',0.)[:2])+lens(*pose('splitsquat',1.)[:2]))/2
    L=lens(D,P)/_co['swellp']; g=np.zeros(NV); w=np.zeros(NV)
    for n,l,d in(('gmax',L[0],2.2),('quads',L[1],2.4)): x=mask([n],1); g+=x*3*(l**-.5-1)*d; w+=x
    for _ in range(40): g=.35*g+.65*nbf(g); w=.35*w+.65*nbf(w)
    b=np.clip(bulk(SET[key][1][0],1),0,1); push=np.clip(g/np.maximum(w,1e-3),-.8,.8)*b*b*(3-2*b); attr(o,'push',push); print('LOG split squat muscles, length against the middle of the rep',L.round(2),'thicker by cm',push.min().round(2),push.max().round(2))
def spots(D,P):      # places worth naming, in the picture
    from bpy_extras.object_utils import world_to_camera_view as wtc
    sc.view_layers[0].update()
    def mid(n): o=next(o for o in OBJ if o.name.startswith(n)); v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); return ours(v.reshape(-1,3).astype('f8')).mean(0)
    r={'ankleL':P[IDX['foot.L']],'kneeL':P[IDX['lowerleg01.L']],'shoulder':P[IDX['upperarm01.R']],'elbow':P[IDX['lowerarm01.R']],'ankle':P[IDX['foot.R']],'blade':mid('right scapula'),'weight':np.array(PROPS['w']) if PROPS.get('w') is not None else P[IDX['wrist.R']],'hip':P[IDX['upperleg01.R']],'knee':P[IDX['lowerleg01.R']],'glute':P[IDX['upperleg01.R']]+D['root']@np.array([-11.,-8.,5.]),'back':mid('third lumbar vertebra'),'tail':mid('sacrum'),'neck':mid('first thoracic vertebra'),'bend':mid('eighth thoracic vertebra'),'handL':P[IDX['wrist.L']],'rail':PROPS.get('rail')}
    T=D['root']@rz(-5.7); c=(P[IDX['upperleg01.R']]+P[IDX['upperleg01.L']])/2; r.update({'beltB':c+T@np.array([-19.,8.,0]),'beltF':c+T@np.array([19.,8.,0])})      # the line of his hips, sloping 5.7 degrees down to the front when he stands, as a pelvis does: level once he has tucked
    F_=D['upperleg01.R']; r.update({'thighT':r['hip']+F_@np.array([23.,-2.,0]),'thighB':r['knee']+F_@np.array([23.,8.,0])})      # in front of the back thigh
    e_=P[IDX['head']]+D['head']@np.array([9.,8.,0]); g_=D['head']@np.array([1.,0,0]); r.update({'hipL':P[IDX['upperleg01.L']],'eye':e_,'gaze':e_+g_*min(400.,(e_[1]-FL)/max(1e-3,-g_[1])),'crown':P[IDX['head']]+D['head']@np.array([0,20.,0]),'belly':P[IDX['spine04']]+D['spine04']@np.array([11.,0,0])})      # gaze: where his eyes meet the floor
    r.update({'wallT':np.array([WALL,FL+118,0.]),'wallB':np.array([WALL,FL+1,0.])}); w_=r['weight']; r.update({'pathT':np.array([w_[0],FL+98,w_[2]]),'pathB':np.array([w_[0],FL+3,w_[2]])})      # the wall the coach speaks of; the line the weights hang on when they stay close
    s_=POSED['X'][np.argmax(WB,1)==IDX['upperleg01.R']]; s_=s_[np.argmin(s_[:,1])]; on=lambda x:np.array([x[0],FL,x[2]]); r.update({'seat':s_,'seatF':on(s_),'sole':on(r['ankle']),'soleL':on(r['ankleL']),'stomach':P[IDX['spine02']]+D['spine02']@np.array([11.5,3.,-4.]),'fistR':P[IDX['finger3-1.R']],'fistL':P[IDX['finger3-1.L']]})      # the lowest of his near buttock, and the floor under it and under each ankle
    if any(q=='bench' for q in PROPS.get('kinds',())):      # the row: his supporting arm and thigh; a line laid across his shoulders, a little above his back; and where his muscles lie on the skin
        s1,s2=P[IDX['upperarm01.R']],P[IDX['upperarm01.L']]; n_=D['spine01']@np.array([-1.,0,0]); m_=(s1+s2)/2*np.array([1,0,1])+np.array([0,s2[1]+2.,0])+n_*21; z_=D['spine01']@np.array([0,0,27.]); r.update({'shoulderL':s2,'palmL':(P[IDX['wrist.L']]+P[IDX['finger3-1.L']])/2,'levR':m_+z_,'levL':m_-z_,'flank':P[IDX['spine03']]+D['spine03']@np.array([5.,-3.,11.])})
    if 'couch' in PROPS['kinds']:      # the couch stretch: the cushion's near front corner, the middle of the foot on the couch, his hands on his thigh
        cu=PROPS['cushion']; f_=POSED['X'][WB[:,IDX['foot.R']]>.6]; r.update({'pad':np.array([cu[1]+11.,FL+7.,cu[2]+11.]),'footTop':f_.mean(0),'palms':(P[IDX['finger3-1.R']]+P[IDX['finger3-1.L']])/2})
        q_=PROPS['couch']; h_=HEADS[IDX['upperleg01.R']]; k_=HEADS[IDX['lowerleg01.R']]; near=lambda q:POSED['X'][np.argmin(((RESTB-q)**2).sum(1))]; r.update({'seatM':np.array([q_[1]-24.,q_[2]+4.,8.]),'thighM':near(h_*.45+k_*.55+np.array([9.,0,1.])),'flexor':near(h_+np.array([9.,3.,2.]))})      # the middle of the couch's seat; the middle of his back thigh's front, and the front of that hip
    if 'fp' in D:      # the floor press: his other arm, the floor under each elbow, the line down each side of him, the front of the near shoulder
        T=D['spine01']; on=lambda x:np.array([x[0],FL,x[2]])
        for s,n,sg in(('.R','R',1.),('.L','L',-1.)): S_,E_=P[IDX['upperarm01'+s]],P[IDX['lowerarm01'+s]]; r.update({'sho'+n:S_,'elb'+n:E_,'elbF'+n:on(E_),'side'+n:np.array([P[IDX['upperleg01'+s]][0],E_[1],S_[2]]),'hand'+n:P[IDX['finger3-1'+s]],'w'+n:np.array(PROPS['w' if n=='R' else 'w2'])})
        a_,e_=(HEADS[IDX[b+'.R']] for b in('upperarm01','lowerarm01')); near=lambda q:POSED['X'][np.argmin(((RESTB-q)**2).sum(1))]; r.update({'chest':near(np.array([a_[0]+13.,a_[1]-8.,2.])),'deltR':near(a_+np.array([8.,0.,3.])),'triR':near(a_+(e_-a_)*.5+np.array([-9.,0,0]))})
    if 'bug' in D and 'sb' not in D and 'hmd' not in D:      # the dead bug: each shoulder, hand, hip, knee, ankle; the lowest of each hand and heel and the floor under it; the middle of his abs on the skin; the floor along the near side of his lower back
        X=POSED['X']; big=np.argmax(WB,1); on=lambda x:np.array([x[0],FL,x[2]]); low_=lambda s,*b:(lambda q:q[np.argmin(q[:,1])])(X[np.isin(big,[i for n,i in IDX.items() if n.endswith(s) and n.startswith(b)])])
        for s,n in(('.R','R'),('.L','L')): h_,f_=low_(s,'meta','finger'),low_(s,'foot'); r.update({'sho'+n:P[IDX['upperarm01'+s]],'hand'+n:P[IDX['finger3-1'+s]],'wr'+n:P[IDX['wrist'+s]],'hip'+n:P[IDX['upperleg01'+s]],'knee'+n:P[IDX['lowerleg01'+s]],'ank'+n:P[IDX['foot'+s]],'low'+n:h_,'lowF'+n:on(h_),'heel'+n:f_,'heelF'+n:on(f_)})
        a_,b_=(HEADS[IDX[b]] for b in('spine05','spine01')); near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; r['abs']=near(np.array([a_[0]+14.,(a_[1]+b_[1])/2,1.5]))
        for n,b in(('loinA','spine05'),('loinB','spine03')): x_=P[IDX[b]][0]; q=X[(np.abs(X[:,0]-x_)<2)&(X[:,1]<FL+7)&~np.isin(big,[i for m,i in IDX.items() if m.startswith(('upperarm','lowerarm','wrist','meta','finger'))])]; r[n]=np.array([x_,FL,q[:,2].max()])
    if 'feet' in D:      # a squat: the floor at the back of each heel and under the toes, along the way they point, and further along it
        for s,sg,n_ in(('.R',1.,''),('.L',-1.,'L')): t_=np.radians(D['feet'][0]); d_=np.array([np.cos(t_),0,sg*np.sin(t_)]); f_=on(P[IDX['foot'+s]]); r.update({'heel'+n_:f_-d_*4.6,'toe'+n_:f_+d_*20.,'way'+n_:f_+d_*36.})
        for s,sg,n_ in(('.R',1.,''),('.L',-1.,'L')): h_=P[IDX['upperleg01'+s]]+np.array([0,-14.,sg*9.]); r.update({'side'+n_:h_,'sideF'+n_:np.array([P[IDX['foot'+s]][0]+8.,FL,h_[2]])})      # the outside of his hips, and the floor under it
        r.update({'elbowL':P[IDX['lowerarm01.L']],'shoulderL':P[IDX['upperarm01.L']],'chest':P[IDX['spine01']]+D['spine01']@np.array([13.,4.,0]),'flank':P[IDX['spine03']]+D['spine03']@np.array([5.,-3.,11.]),'quad':(r['hip']+r['knee'])/2+D['upperleg02.R']@np.array([5.,0,3.]),'edge':PROPS.get('edge'),'lands':None if PROPS.get('edge') is None else np.array([-17.,PROPS['edge'][1],13.])})      # edge: the seat's back corner on the near side; lands: where his near buttock comes down on it
    if 'sumo' in D: r.update(su_spots(D,P))
    if 'ss' in D: r.update(ss_spots(D,P))
    if 'press' in D: c_,F_=D['press'][0],D['press'][1:4]; r['lap']=c_+F_@np.array([3.,-5.,15.])      # the fold of his hip on the near side, just under the weight
    if 'iu' in D: r.update(iu_spots(D,P))
    if 'wpu' in D: r.update(wpu_spots(D,P))
    if 'fpu' in D: r.update(fpu_spots(D,P))
    if 'bd' in D: r.update(bd_spots(D,P))
    if 'ip' in D: r.update(ip_spots(D,P))
    if 'tn' in D: r.update(tn_spots(D,P))
    if 'hn' in D: r.update(hn_spots(D,P))
    if 'ac' in D: r.update(ac_spots(D,P))
    if 'rl' in D: r.update(rl_spots(D,P))
    if 'xb' in D: r.update(xb_spots(D,P))
    if 'wc' in D: r.update(wc_spots(D,P))
    if 'lh' in D: r.update(lh_spots(D,P))
    if 'pg' in D: r.update(pg_spots(D,P))
    if 'cr' in D: r.update(cr_spots(D,P))
    if 'kp' in D: r.update(kp_spots(D,P))
    if 'yt' in D: r.update(yt_spots(D,P))
    if 'hc' in D: r.update(hc_spots(D,P))
    if 'so' in D: r.update(so_spots(D,P))
    if 'tr' in D: r.update(tr_spots(D,P))
    if 'ws' in D: r.update(ws_spots(D,P))
    if 'cz' in D: r.update(cz_spots(D,P))
    if 'fq' in D: r.update(fq_spots(D,P))
    if 'pk' in D: r.update(pk_spots(D,P))
    if 'xr' in D: r.update(xr_spots(D,P))
    if 'dl' in D: r.update(dl_spots(D,P))
    if 'rn' in D: r.update(rn_spots(D,P))
    if 'dg' in D or 'pn' in D: r.update(dg_spots(D,P))
    if 'ep' in D: r.update(ep_spots(D,P))
    if 'sb' in D: r.update(sb_spots(D,P))
    if 'sc' in D: r.update(sc_spots(D,P))
    if 'tb' in D: r.update(tb_spots(D,P))
    if 'cg' in D: r.update(cg_spots(D,P))
    if 'bq' in D: r.update(bq_spots(D,P))
    if 'bp' in D: r.update(bp_spots(D,P))
    if 'dlb' in D: r.update(dlb_spots(D,P))
    if 'bbrw' in D: r.update(bbrw_spots(D,P))
    if 'bbsq' in D: r.update(bbsq_spots(D,P))
    if 'bnp' in D: r.update(bnp_spots(D,P))
    if 'obp' in D: r.update(obp_spots(D,P))
    if 'lj' in D: r.update(lj_spots(D,P))
    if 'br' in D: r.update(br_spots(D,P))
    if 'bap' in D: r.update(bap_spots(D,P))
    if 'cq' in D: r.update(cq_spots(D,P))
    if 'dw' in D: r.update(dw_spots(D,P))
    if 'tw' in D: r.update(tw_spots(D,P))
    if 'lx' in D: r.update(lx_spots(D,P))
    if 'lc' in D: r.update(lc_spots(D,P))
    if 'lpd' in D: r.update(lpd_spots(D,P))
    if 'chp' in D: r.update(chp_spots(D,P))
    if 'cwr' in D: r.update(cwr_spots(D,P))
    if 'lgp' in D: r.update(lgp_spots(D,P))
    if 'oa' in D: r.update(oa_spots(D,P))
    if 'fpn' in D: r.update(fpn_spots(D,P))
    if 'gsq' in D: r.update(gsq_spots(D,P))
    if 'bxs' in D: r.update(bxs_spots(D,P))
    if 'pul' in D: r.update(pul_spots(D,P))
    if 'hmd' in D: r.update(hmd_spots(D,P))
    if 'tcs' in D: r.update(tcs_spots(D,P))
    if 'nrd' in D: r.update(nrd_spots(D,P))
    r={n:x for n,x in r.items() if x is not None}
    return {n:[round(q.x,4),round(1-q.y,4)] for n,x in r.items() for q in[wtc(sc,CAM,vec(x))]}
def flat(c): m=bpy.data.materials.new('flat'); m.cycles.emission_sampling='NONE'; m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); t.links.new(e.outputs[0],o.inputs[0]); return m
def mask_shot(path,o,slot):      # him in red, the kit in green, what he lies on in black. The flat colour glows but lights nothing ('NONE'): otherwise every triangle of him is sorted as a lamp, 1.1 s a picture and not .3
    if 'mask' not in MT: him,kit=flat((1,0,0)),flat((0,1,0)); MT['mask']=dict(body=him,eye=him,iron=kit,chrome=kit,frame=kit,cloth=kit,wstowel=kit,pad=flat((0,0,0)),wall=flat((0,0,0)),scfloor=flat((0,0,0)),bpband=kit,bpstrap=kit,bpstop=kit,**{n:kit for n in(*BBL_KINDS,*RCK_KINDS)},**{n:flat((0,0,0)) if n=='gympad' else kit for n in GYM_KINDS},**{n:flat((0,0,0)) for n in('bpwall','bpdoor','bpframe','bpknob','dwwall','hmdwallnear','hmdwallfar','hmdleaf','hmdknob')},rim=0)
    put(MT['mask'],o,slot,rims); sc.cycles.samples=1; sc.cycles.use_denoising=False; shot(path); sc.cycles.samples=SPP; sc.cycles.use_denoising=True
def three(key,k,path,looks=('plain','real','bone')):      # one moment, three ways: plain, with its muscles, its bones alone; and where the names go
    global PLAIN
    PLAIN=False; o,ob,slot=stage(key,k); D,P=POSED['D'],POSED['P']; pose_bones(D,P); a=anchors(key,o); a.update(spots(D,P))
    if any(q=='bench' for q in PROPS['kinds']): a.update(courses(o)); 'real' in looks and swell_row(o,D,P,key)
    if 'cr' in D: a.update(courses(o)); 'real' in looks and swell_row(o,D,P,key,*(('ytt',0,('upperback',)) if 'yt' in D else('crrow',0)))
    if 'fp' in D and 'real' in looks: swell_press(o,D,P,key)
    if ('fpn' in D or 'bnp' in D or 'iu' in D and key!='iufront') and 'real' in looks: fpn_red(o)
    if 'iu' in D and 'real' in looks: swell_press(o,D,P,key,'iupush')
    if 'pbd' in D: pbd_smooth(o)
    if 'wpu' in D and 'real' in looks: key=='wpufront' or pbd_red(o); swell_press(o,D,P,key,'wpurep')
    if 'fpu' in D and 'real' in looks: key=='fpufront' or pbd_red(o); swell_press(o,D,P,key,'fpurep')
    if 'ip' in D and 'real' in looks: swell_press(o,D,P,key,'ippress')
    if 'bnp' in D and 'real' in looks: swell_press(o,D,P,key,'bnprep')
    if 'chp' in D and 'real' in looks: swell_press(o,D,P,key,'chprep')
    if 'lgp' in D: bq_smooth(o)
    if 'lgp' in D and 'real' in looks: bq_swell(o,D,P,key)
    if 'hc' in D and 'real' in looks: hc_swell(o,D,P,key)
    if 'tr' in D and 'real' in looks: swell_press(o,D,P,key,'trext')
    if 'tr' in D and 'real' in looks: fpn_red(o,False)
    if 'tcs' in D and 'real' in looks: tcs_red(o,D,P)
    if 'cz' in D and 'real' in looks: cz_swell(o,D,P,key)
    if 'fq' in D and 'real' in looks: swell_row(o,D,P,key,'fqpull',0,('upperback',))
    if 'xr' in D and 'real' in looks: swell_row(o,D,P,key,'xrturn',1,('upperback',))
    if 'ep' in D and 'real' in looks: ep_swell(o,D,P,key)
    if 'sb' in D and 'real' in looks: sb_swell(o,D,P,key)
    if 'tb' in D and 'real' in looks: tb_swell(o,D,P,key)
    if 'bq' in D or 'bbsq' in D or 'gsq' in D or 'bxs' in D: bq_smooth(o)
    if('bq' in D or 'bbsq' in D or 'gsq' in D or 'bxs' in D) and 'real' in looks: bq_swell(o,D,P,key)
    if 'lx' in D: bq_smooth(o)
    if 'lx' in D and 'real' in looks: lx_swell(o,D,P,key)
    if 'lc' in D: bq_smooth(o)
    if 'lc' in D and 'real' in looks: lc_swell(o,D,P,key)
    if 'lpd' in D: bq_smooth(o)
    if 'cwr' in D: bq_smooth(o); cwr_red(o)
    if 'oa' in D: oa_red(o)
    if 'cwr' in D and 'real' in looks: swell_row(o,D,P,key,'cwrrep',0)
    if 'lpd' in D and 'real' in looks: swell_row(o,D,P,key,'lpdrep',0,('lats',))
    if 'bp' in D and 'real' in looks: swell_row(o,D,P,key,'bppull',0,('lats',))
    if 'lj' in D: bq_smooth(o); lj_red(o)
    if 'br' in D and 'real' in looks: swell_row(o,D,P,key,'brrow',0)
    if 'bap' in D and 'real' in looks: swell_row(o,D,P,key,'baprep',0,('upperback',))
    if 'cq' in D: cq_red(o)
    if 'tw' in D: tw_under(); tw_red(o); 'real' in looks and swell_row(o,D,P,key,'twrow',0)
    if 'sumo' in D and 'real' in looks: swell_sumo(o,D,P,key)
    if 'sumo' in D and 'real' in looks: su_red(o,SET[key][1][0])
    if key in('kh','kg') and 'real' in looks: co_red(o,SET[key][1][0][0])
    if 'dlb' in D and 'real' in looks: dlb_swell(o,D,P,key)
    if 'rn' in D: bq_smooth(o); rn_red(o)
    if 'nrd' in D: bq_smooth(o); nrd_red(o)
    if 'dg' in D or 'pn' in D: bq_smooth(o); dg_red(o,SET[key][1][0])
    if 'bbrw' in D and key!='bbrwarm': bbrw_red(o)
    if 'bbrw' in D and key!='bbrwarm' and 'real' in looks: swell_row(o,D,P,key,'bbrwrow',0)
    if 'dl' in D and 'real' in looks: dl_swell(o,D,P,key)
    if 'ss' in D and 'real' in looks: swell_split(o,D,P,key)
    if 'pul' in D and 'real' in looks: pul_swell(o,D,P,key); pul_red(o)
    main=np.empty(NV,'f4'); q=o.data.attributes['bulk'].data; q.foreach_get('value',main)
    for l in looks:      # 'real' is the red in use; 'muted' and 'deep' are the others in tissue.py's LOOKS
        if l=='bone': sc.cycles.samples=24; bones_shot(path(l),[o]+ob+[e for e,_ in EY],key); sc.cycles.samples=SPP; continue
        if l=='mask': mask_shot(path(l),o,slot); continue
        q.foreach_set('value',main*0 if l=='plain' else main); o.data.update(); put(MT[l],o,slot,rims); shot(path(l))
    for q in[o]+ob: bpy.data.meshes.remove(q.data)
    return a
if __name__=='__main__' and sys.argv[-1].startswith('couch'): ALONG=(.30,.26); LOOKS['real']=_red('#7c2420','#cc5548')      # the deadlift lesson's red (flex.py)
SPP=int(os.environ.get('SPP',24)); MT={n:tmats(n) for n in('plain','real','muted','deep')} if __name__=='__main__' else {}; rims=RIMS()
if __name__=='__main__' and sys.argv[-2]=='film':      # joints.py film <film[/part],...> (shots.py), carrying on where it stopped (resume.py); LOOKS= (empty) only works out where the names go
    from resume import Resume
    for x in sys.argv[-1].split(','):
        film,_,only=x.partition('/')
        for name,key,lo,hi,n,c0,c1,looks in PARTS[film]:
            if only and name!=only or film in FLEX and name=='work': continue
            d=f'{S}out/{film}-{name}-'; A=[]; looks=[l for l in os.environ.get('LOOKS',looks).split(',') if l]
            n=min(n,int(os.environ.get('STEPS',n)))      # STEPS=5: a quick draft of a few steps a part
            for l in looks:
                os.makedirs(d+l,exist_ok=True)
                for q in os.listdir(d+l):
                    if int(q[:3])>=n: os.remove(f'{d}{l}/{q}')
            had=Resume(S,f'{film}-{name}',n,looks,key,lo,hi,c0,c1)
            for i in range(n): CAMS[key]=cam(c0,c1,i/(n-1)); at=lambda l:f'{d}{l}/{i:03d}.png'; A.append(had(i,[at(l) for l in looks],lambda:three(key,lo+(hi-lo)*i/(n-1),at,looks)))
            had.say()
            json.dump({n_:[x_[n_] for x_ in A] for n_ in A[0]},open(f'{S}out/anchors-{film}-{name}.json','w'))
elif __name__=='__main__':      # joints.py <film/part:step[:look+look],...>: stills with that part's camera
    for x in sys.argv[-1].split(','):
        n_,k,*l_=x.split(':'); film,_,part_=n_.partition('/'); _,key,lo,hi,n,c0,c1,looks=next(q for q in PARTS[film] if q[0]==part_); u=(float(k)-lo)/((hi-lo) or 1); CAMS[key]=cam(c0,c1,u)
        a=three(key,k,lambda l:f'{S}out/st-{film}-{part_}-{k}-{l}.png',l_[0].split('+') if l_ else ('plain','real','bone')); json.dump(a,open(f'{S}out/st-{film}-{part_}-{k}.json','w'))
