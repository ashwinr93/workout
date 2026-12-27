# The scan-based man, unwarped, with a rig of his own: MakeHuman's hand-made weights read off the mesh that already lies
# on his surface, posed by joint rotations from the app's own exercise data.
import bpy, json, numpy as np, os
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=__import__('os').environ['FIG']+'/'; E='/Users/ashwinraghavan/Projects/Workout/design/anatomy/sources/blender/export/'
K=102.385476; T0=np.array([-0.541132373,-81.2894736,-231.831992])
def ours(m): return np.stack([-K*m[:,1],K*m[:,2],-K*m[:,0]],1)+T0
def theirs(o): o=(o-T0)/K; return np.stack([-o[:,2],-o[:,0],o[:,1]],1)
def unit(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def rx(d): c,s=np.cos(np.radians(d)),np.sin(np.radians(d)); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(d): c,s=np.cos(np.radians(d)),np.sin(np.radians(d)); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(d): c,s=np.cos(np.radians(d)),np.sin(np.radians(d)); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def q_of(R):
    t=np.trace(R); 
    if t>0: s=2*np.sqrt(t+1); q=[s/4,(R[2,1]-R[1,2])/s,(R[0,2]-R[2,0])/s,(R[1,0]-R[0,1])/s]
    else:
        i=int(np.argmax(np.diag(R))); j,k=(i+1)%3,(i+2)%3; s=2*np.sqrt(max(1e-12,1+R[i,i]-R[j,j]-R[k,k])); q=[0]*4; q[0]=(R[k,j]-R[j,k])/s; q[i+1]=s/4; q[j+1]=(R[j,i]+R[i,j])/s; q[k+1]=(R[k,i]+R[i,k])/s
    return np.array(q)/np.linalg.norm(q)
def R_of(q): w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def slerp(A,B,t):
    a,b=q_of(A),q_of(B); d=a@b
    if d<0: b,d=-b,-d
    if d>.9995: q=a+t*(b-a)
    else: th=np.arccos(d); q=(np.sin((1-t)*th)*a+np.sin(t*th)*b)/np.sin(th)
    return R_of(q/np.linalg.norm(q))

man=bpy.data.objects["GEO-body_male_realistic"]; me=man.data; NB=len(me.vertices)
co=np.empty(NB*3,'f4'); me.vertices.foreach_get('co',co); W=np.array(man.matrix_world); BASE=ours(co.reshape(-1,3).astype('f8')@W[:3,:3].T+W[:3,3])
mh=json.load(open(E+'mh-fittedLean.json')); WR=np.fromfile(E+'wrap-a/wrap-wrapped.f32','f4').reshape(-1,3).astype('f8')
J={n:WR[i].mean(0) for n,i in mh['joints'].items()}
head=lambda b:J[mh['bones'][b]['head']]; tail=lambda b:J[mh['bones'][b]['tail']]
FING=[f'finger{i}-{j}' for i in range(1,6) for j in(1,2,3)]
KEEP=['root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head']+[b+s for s in('.L','.R') for b in['pelvis','upperleg01','upperleg02','lowerleg01','lowerleg02','foot','clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02','wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING]
IDX={b:i for i,b in enumerate(KEEP)}
def fold(b):
    while b not in IDX: b=mh['bones'][b]['parent']
    return IDX[b]
w0=np.zeros((13380,len(KEEP)))
for b,l in mh['weights'].items():
    k=fold(b); a=np.array(l); v=a[:,0].astype(int); m=v<13380; np.add.at(w0,(v[m],k),a[m,1])
w0/=np.maximum(w0.sum(1,keepdims=True),1e-9)
q=np.array(mh['quads']); TR=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); 
def onto(P,V,TR,W):          # weights of the nearest place on (V,TR)
    bvh=BVHTree.FromPolygons([tuple(v) for v in V],TR.tolist()); out=np.zeros((len(P),W.shape[1])); 
    for i,p in enumerate(P):
        c,n,t,d=bvh.find_nearest(Vector(p)); a,b,g=V[TR[t]]; c=np.array(c); v0,v1,v2=b-a,g-a,c-a
        d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1; de=d00*d11-d01*d01 or 1e-9; v=(d11*d20-d01*d21)/de; u=(d00*d21-d01*d20)/de
        out[i]=(1-v-u)*W[TR[t,0]]+v*W[TR[t,1]]+u*W[TR[t,2]]
    return out
WB=onto(BASE,WR[:13380],TR,w0)
BODY=os.environ.get('BODY','man'); MANB=BASE.copy()
if BODY=='woman':       # the same mesh, point for point: his joints go where the same skin around them went
    man=bpy.data.objects['GEO-body_female_realistic']; me=man.data; co=np.empty(NB*3,'f4'); me.vertices.foreach_get('co',co); W=np.array(man.matrix_world); T0=np.array([T0[0],T0[1],K*W[0,3]]); BASE=ours(co.reshape(-1,3).astype('f8')@W[:3,:3].T+W[:3,3])
    for n_ in list(J):
        d_=np.linalg.norm(MANB-J[n_],axis=1); r_=max(np.sort(d_)[40]*1.25,3.); i_=np.where(d_<r_)[0]; w_=np.exp(-(d_[i_]/r_)**2*2); a_,b_=MANB[i_],BASE[i_]; ca,cb=(w_@a_)/w_.sum(),(w_@b_)/w_.sum(); k_=np.sqrt((w_@((b_-cb)**2).sum(1))/(w_@((a_-ca)**2).sum(1))); J[n_]=cb+k_*(J[n_]-ca)
ed=np.empty(len(me.edges)*2,'i4'); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2)
deg=np.bincount(ed.ravel(),minlength=NB)[:,None]
def nbr(X): o=np.zeros_like(X); np.add.at(o,ed[:,0],X[ed[:,1]]); np.add.at(o,ed[:,1],X[ed[:,0]]); return o/deg
hand=BASE[:,1]<-1e9
for _ in range(4): WB=.5*WB+.5*nbr(WB)     # the borrowed weights eased over his own mesh
WB/=WB.sum(1,keepdims=True)
# the groin eased flat on the base mesh, as a dressmaker's form
crotch=(J['upperleg01.L____head']+J['upperleg01.R____head'])/2
g=np.exp(-(((BASE[:,0]-crotch[0]-10)/9)**2+((BASE[:,1]-crotch[1]+5)/8)**2+(BASE[:,2]/6)**2)); g=np.clip(g*1.8,0,1)[:,None]
RESTB=BASE.copy()
for _ in range(25): RESTB=RESTB+g*(nbr(RESTB)-RESTB)
# ---- frames: his A-pose limbs against the app's neutral stance (x forward, y up, z right)
def frame(Y,X): Y=unit(Y); X=unit(X-(X@Y)*Y); return np.stack([X,Y,np.cross(X,Y)])   # rows: maps rest to neutral
A0={}
for s,sg in(('.R',1),('.L',-1)):
    sh,el,wr=head('upperarm01'+s),head('lowerarm01'+s),head('wrist'+s); ua,fa=unit(el-sh),unit(wr-el)
    bend=np.degrees(np.arccos(ua@fa)); X=fa-(fa@ua)*ua; print('RIG elbow',s,round(bend,1),X.round(2))
    A0['hum'+s]=frame(-ua,X); Z=np.cross(unit(X),-ua); Xf=np.cross(-fa,Z); A0['ulna'+s]=frame(-fa,Xf)
    i,l=head('finger2-1'+s),head('finger5-1'+s); m=head('finger3-1'+s); Zp=(i-l)*sg; hd=unit(m-wr); Xp=np.cross(-hd,Zp); A0['hand'+s]=frame(-hd,Xp); A0['fore'+s]=frame(-fa,Xp)
    hp,kn,an=head('upperleg01'+s),head('lowerleg01'+s),head('foot'+s); ft=tail('foot'+s)-an; ft[1]=0; ft=unit(ft); kx=unit(unit(ft)+np.array([.6,0,0])); print('RIG toe-out',s,np.degrees(np.arctan2(ft[2]*sg,ft[0])).round(1))
    A0['fem'+s]=frame(hp-kn,kx); A0['tib'+s]=frame(kn-an,kx); A0['foot'+s]=frame(np.array([0,1.,0]),ft)
SEG={s:np.linalg.norm(head('lowerleg01'+s)-head('upperleg01'+s)) for s in('.L','.R')}; SEG2={s:np.linalg.norm(head('foot'+s)-head('lowerleg01'+s)) for s in('.L','.R')}
HEADS=np.array([head(b) for b in KEEP]); PAR=[fold(mh['bones'][b]['parent']) if mh['bones'][b]['parent'] else -1 for b in KEEP]
order=sorted(range(len(KEEP)),key=lambda i:(lambda n:n)(sum(1 for _ in iter(lambda c=[i]:(c.__setitem__(0,PAR[c[0]]),c[0])[1],-1))))
def curl(b,s):      # a finger's bending axis (his own hand's knuckle line)
    return unit(head('finger2-1'+s)-head('finger5-1'+s))
def ik2(H,A,l1,l2,pole):
    d=A-H; L=min(np.linalg.norm(d),l1+l2-1e-3); n=unit(d); c=(l1*l1+L*L-l2*l2)/(2*l1*L); s=np.sqrt(max(0,1-c*c)); m=unit(pole-(pole@n)*n); return H+l1*(c*n+s*m)
def aim(R,old,new):  # turn R so that the direction old goes to new, by the shortest way
    a,b=unit(old),unit(new); v=np.cross(a,b); c=a@b; K_=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return (np.eye(3)+K_+K_@K_/(1+c))@R
def rotations(FR,fist=None,girdle=.5):
    r={k:np.array(v) for k,v in FR.items()}; D={}
    pe,lu,th,ne,he=(r[k] for k in('pelvis','lumbar','thorax','neck','head'))
    D['root']=pe; D['spine05']=slerp(pe,lu,.7); D['spine04']=slerp(lu,th,.3); D['spine03']=slerp(lu,th,.7); D['spine02']=D['spine01']=th
    D['neck01']=slerp(th,ne,.5); D['neck02']=ne; D['neck03']=slerp(ne,he,.5); D['head']=he
    for s in('.L','.R'):
        c=s[1]; D['pelvis'+s]=pe
        fe,ti,fo=r['femur'+c]@A0['fem'+s],r['tibia'+c]@A0['tib'+s],r['foot'+c]@A0['foot'+s]
        hipdir=pe@unit(HEADS[IDX['upperleg02'+s]]-HEADS[IDX['upperleg01'+s]]) 
        sw=aim(pe,pe@unit(head('lowerleg01'+s)-head('upperleg01'+s)),fe@unit(head('lowerleg01'+s)-head('upperleg01'+s)))
        D['upperleg01'+s]=slerp(sw,fe,.5); D['upperleg02'+s]=fe; D['lowerleg01'+s]=ti; D['lowerleg02'+s]=ti; D['foot'+s]=fo
        cl,sc,hu,ul,fr,ha=r['clavicle'+c],r['scapula'+c],r['humerus'+c]@A0['hum'+s],r['ulna'+c]@A0['ulna'+s],r['forearm'+c]@A0['fore'+s],r['hand'+c]@A0['hand'+s]
        a=unit(head('lowerarm01'+s)-head('upperarm01'+s)); D['clavicle'+s]=cl; sg=slerp(th,sc,.6)
        sw=aim(sg,sg@a,hu@a); D['shoulder01'+s]=slerp(sg,sw,girdle); D['upperarm01'+s]=slerp(sw,hu,.5); D['upperarm02'+s]=hu
        D['lowerarm01'+s]=slerp(ul,fr,.33); D['lowerarm02'+s]=slerp(ul,fr,.75); D['wrist'+s]=ha
        for i in range(1,5): D[f'metacarpal{i}{s}']=ha
        f=(fist or {}).get(c,(12,18,10,0)); ax=curl('',s)*(1 if c=='R' else -1)
        def rot(d,ax):
            x,y,z=ax; K_=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); t=np.radians(d); return np.eye(3)+np.sin(t)*K_+(1-np.cos(t))*K_@K_
        for i in range(2,6):
            a1,a2,a3=f[0],f[0]+f[1],f[0]+f[1]+f[2]
            for j,a_ in((1,a1),(2,a2),(3,a3)): D[f'finger{i}-{j}{s}']=ha@rot(a_,ax)
        for j in(1,2,3): D[f'finger1-{j}{s}']=ha@rot(f[3]*j/2,ax)
    return D
def fk(D,P0):
    P=np.zeros_like(HEADS)
    for i in order: P[i]=P0 if PAR[i]<0 else P[PAR[i]]+D[KEEP[PAR[i]]]@(HEADS[i]-HEADS[PAR[i]])
    return P
def leg_to(D,P,s,ankle):    # the hip where it is, the ankle where it must be, the knee over the same side as before
    H,Kn=P[IDX['upperleg01'+s]],P[IDX['lowerleg01'+s]]; k=ik2(H,ankle,SEG[s],SEG2[s],Kn-H if np.linalg.norm(np.cross(unit(Kn-H),unit(ankle-H)))>.02 else np.array([1.,0,0]))
    A=P[IDX['foot'+s]]; f,t=aim(np.eye(3),Kn-H,k-H),aim(np.eye(3),A-Kn,ankle-k)
    for b in('upperleg01','upperleg02'): D[b+s]=f@D[b+s]
    for b in('lowerleg01','lowerleg02'): D[b+s]=t@D[b+s]
def arm_to(D,P,s,wrist,pole=None):
    H,Kn,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); l1,l2=np.linalg.norm(Kn-H),np.linalg.norm(A-Kn); k=ik2(H,wrist,l1,l2,(Kn-H) if pole is None else pole)
    f,t=aim(np.eye(3),Kn-H,k-H),aim(np.eye(3),A-Kn,wrist-k)
    for b in('upperarm01','upperarm02'): D[b+s]=f@D[b+s]
    D['shoulder01'+s]=slerp(np.eye(3),f,.5)@D['shoulder01'+s]
    for b in('lowerarm01','lowerarm02'): D[b+s]=t@D[b+s]
# ---- skinning on his base mesh: linear and dual-quaternion halves, then delta mush; his sculpt rides on top (multires)
Qk=None
def skin(D,P,X=None,W=None,mix=.6):
    X=RESTB if X is None else X; W=WB if W is None else W
    Rm=np.array([D[b] for b in KEEP]); t=P-np.einsum('bij,bj->bi',Rm,HEADS)
    M=np.einsum('vb,bij->vij',W,Rm); L=np.einsum('vij,vj->vi',M,X)+W@t
    Q=np.array([q_of(R) for R in Rm]); ref=Q[np.argmax(W,1)]; sgn=np.sign(np.einsum('vq,bq->vb',ref,Q)); sgn[sgn==0]=1; ws=W*sgn; b0=ws@Q
    tq=np.c_[np.zeros(len(t)),t]; w1,v1=tq[:,:1],tq[:,1:]; w2,v2=Q[:,:1],Q[:,1:]; dq=.5*np.c_[-(v1*v2).sum(1,keepdims=True),w2*v1+np.cross(v1,v2)]
    be=ws@dq; n=np.linalg.norm(b0,axis=1,keepdims=True); b0/=n; be/=n; w,v=b0[:,:1],b0[:,1:]; we,ve=be[:,:1],be[:,1:]
    DQ=X+2*np.cross(v,np.cross(v,X)+w*X)+2*(w*ve-we*v+np.cross(v,ve)); return (1-mix)*L+mix*DQ
quadsB=np.array([p.vertices[:] if len(p.vertices)==4 else list(p.vertices)+[p.vertices[2]] for p in me.polygons])
def tang(X):
    n=np.zeros_like(X); fn=np.cross(X[quadsB[:,2]]-X[quadsB[:,0]],X[quadsB[:,3]]-X[quadsB[:,1]])
    for i in range(4): np.add.at(n,quadsB[:,i],fn)
    n=unit(n); e=X[NB0]-X; t=unit(e-(e*n).sum(1,keepdims=True)*n); return np.stack([t,np.cross(n,t),n],2)
NB0=np.zeros(NB,int); NB0[ed[:,0]]=ed[:,1]; NB0[ed[:,1]]=ed[:,0]
def smooth(X,n=14,lam=.6):
    for _ in range(n): X=X+lam*(nbr(X)-X)
    return X
_s=smooth(RESTB); DELTA=np.einsum('vji,vj->vi',tang(_s),RESTB-_s)
def mush(X): s=smooth(X); return s+np.einsum('vij,vj->vi',tang(s),DELTA)
def deform(D,P): 
    X=skin(D,P); m=mush(X); hd=np.clip(sum(WB[:,IDX[b]] for b in KEEP if b.startswith(('finger','metac','wrist','head','foot'))),0,1)[:,None]; return m*(1-hd)+X*hd
def set_base(X):
    t=(theirs(X)-W[:3,3])@np.linalg.inv(W[:3,:3]).T; me.vertices.foreach_set('co',t.astype('f4').ravel()); me.update()
def level(n):
    for m in man.modifiers: m.levels=m.render_levels=n; m.show_viewport=True
def dense():
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=man.evaluated_get(dg); m=e.to_mesh(); c=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',c); return c.reshape(-1,3).astype('f8')@W[:3,:3].T+W[:3,3]
FR=json.load(open(S+'data/frames.json'))
