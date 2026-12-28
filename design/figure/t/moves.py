# moves.py: exercises posed here, not in the app's old data. Each takes u, 0 to 1 (start to end of the rep), and gives joint turns, joint places and kit.
# A bone's turn is rz(d) from standing: a leg bone points (sin d, -cos d), so 0 hangs down, 90 points forward; the trunk's up is (-sin d, cos d).
EYE3=np.eye(3)
def stand(): return {k:np.array(v,float) for k,v in FR['neutral']['R'].items()}
def turn(R,names,M):
    for n in names: R[n]=M@R[n]
ARM=lambda c:[n+c for n in('clavicle','scapula','humerus','forearm','ulna','hand')]
def low(D,P,bones):      # the lowest point of the skin that moves with these bones
    X=deform(D,P); return X[np.isin(np.argmax(WB,1),[IDX[b] for b in bones])][:,1].min()
def foot_flat(D,s,out=8): D['foot'+s]=ry(-out if s=='.R' else out)@EYE3
def hand_on(D,P,s,wr,hd,pn,pole,curlv=(8,14,8,0,4)):
    set_hand(D,s,hd,pn); arm_to(D,P,s,np.array(wr,float),pole=np.array(pole,float)); P=fk(D,P[IDX['root']]); settle(D,P,s); curlset(D,s,*curlv); return fk(D,P[IDX['root']])
# ---- the bridge: the body (bridge_at), the weight on his hips (laid) and his hands on it (held) are kept apart, so the same body can do it without a weight
_B={}; TOOHIGH=0.      # TOOHIGH 1: the bridge pushed past the straight line, the lower back arched to get there: the mistake to show
HIGH=(-13.,5.,14.)      # degrees at its worst: pelvis tipped forward, lower back, chest rolled up steeper
SHIN=14.     # how far his shins lean at the top: his feet a little beyond his knees, or his thighs crowd the weight up his belly when he lies down
def trunk_at(pe,lu,tx,ne,he,up):      # the lean of each part, 90 lying flat; up: how much of his upper back has left the floor
    R=stand(); turn(R,['pelvis'],rz(pe)); turn(R,['lumbar'],rz(lu)); turn(R,['thorax']+ARM('R')+ARM('L'),rz(tx)); turn(R,['neck'],rz(ne)); turn(R,['head'],rz(he)); turn(R,['femurR','femurL'],rz(138)); turn(R,['tibiaR','tibiaL'],rz(2)); D=rotations(R,None); D['spine01']=rz(tx-9*up+7*(1-up)); return D
TUCK=12.     # lying, his lower back is flat on the mat: how far his pelvis is rolled back for it, degrees; gone by the time his hips are up
def lying(th,hd): up=max(0,min(1,(th+3)/35)); tk=TUCK*(1-up)**2; tx=90+.92*th+7*(1-up)+HIGH[2]*TOOHIGH; return 90+th+tk+HIGH[0]*TOOHIGH,90+th+.6*tk+HIGH[1]*TOOHIGH,tx,90+.3*th+.75*hd+4*(1-up),90+hd,up
BACK=('spine03','spine02','spine01'); SEATED=('pelvis.L','pelvis.R','root','spine05','upperleg01.L','upperleg01.R')
def bridge_lie(th,hd=0.):
    D=trunk_at(*lying(th,hd)); P=fk(D,np.zeros(3)); return D,P+np.array([-P[IDX['spine01']][0]-42,FL-1.1-low(D,P,BACK),0])
STANCE=9.5      # each ankle from the middle, cm: his hip joints are 10.8
def feet_at(D,P,xs,lift=(0,0)):      # both feet flat on the floor, hip-width apart, toes turned out about 7 degrees (his feet rest 9 out)
    for s,sg,x,y in(('.R',1,xs[0],lift[0]),('.L',-1,xs[1],lift[1])): leg_to(D,P,s,np.array([x,FL+AY+y,sg*STANCE])); foot_flat(D,s,-2)
    return fk(D,P[IDX['root']])
def halve(lo,hi,n,above):      # the place between lo and hi where above() turns true
    for _ in range(n): m=(lo+hi)/2; lo,hi=(lo,m) if above(m) else (m,hi)
    return m
def bridge_ends():      # how he lies, and how high he goes: worked out once
    global TOOHIGH
    want,TOOHIGH=TOOHIGH,0.
    _B['down']=halve(-14,14,9,lambda m:low(*bridge_lie(m),SEATED)>=FL-.6)      # the hips just touch the floor
    def knee(m): D,P=bridge_lie(m); h=P[IDX['upperleg01.R']]; d=h-P[IDX['upperarm01.R']]; d[2]=0; return h+unit(d)*SEG['.R']
    _B['up']=halve(10,40,12,lambda m:knee(m)[1]>=FL+AY+SEG2['.R']*np.cos(np.radians(SHIN))); _B['ax']=knee(_B['up'])[0]+SEG2['.R']*np.sin(np.radians(SHIN))      # shoulders, hips and knees in one line
    nod=lambda th:halve(-40,40,9,lambda m:low(*bridge_lie(th,m),('head',))<FL-.3)
    _B['hddown'],_B['hdmid'],_B['hdup']=(nod(_B['down']+f*(_B['up']-_B['down'])) for f in(0,.35,1)); TOOHIGH=1.; _B['hdhigh']=nod(_B['up']); TOOHIGH=want; print('LOG bridge',{a:round(float(b),1) for a,b in _B.items()})
def bridge_at(u):      # the body alone, 0 lying, 1 up
    if 'up' not in _B: bridge_ends()
    D,P=bridge_lie(_B['down']+u*(_B['up']-_B['down']),_B['hddown']+u*(_B['hdup']-_B['hddown'])+(_B['hdmid']-_B['hddown']-.35*(_B['hdup']-_B['hddown']))*u*(1-u)/.2275+TOOHIGH*(_B['hdhigh']-_B['hdup'])); return D,feet_at(D,P,(_B['ax'],)*2)
BDB,BL,BH=5.2,31.,5.2; SINK=1.5; LOW=4.     # a lighter dumbbell than the deadlift's, its handle long enough for both hands: half its height, its length, how thick each end is; how far it presses into him; and how far above his hip joints it lies when nothing pushes it higher, cm
def weight_frame(D): return np.stack([D['root']@np.array([0,-1.,0]),D['root']@np.array([1.,0,0]),np.array([0,0,1.])],1)      # towards his feet, out from his hips, across him
def come_down(near,hi):      # the lowest place a thing can come down to from hi before near() says it has touched (points only know their own distance, so it is walked down, never jumped)
    for d in(1.,.2,.04):
        while hi>0 and not near(hi-d): hi-=d
    return hi
def laid(D,P,on=0.):      # the weight across the front of his hips, as near the fold as his thighs let it; on: what is under it (a towel), cm. Where it lies he gives way (pressed)
    D.pop('press',None); F_=weight_frame(D); o=(P[IDX['upperleg01.L']]+P[IDX['upperleg01.R']])/2; o[2]=0; X=(deform(D,P)-o)@F_; z=np.abs(X[:,2]); big=np.argmax(WB,1); r=BDB*1.06
    def skin_(*b): return X[(z<BL/2)&(z>BL/2-BH)&np.isin(big,[i for n,i in IDX.items() if n.startswith(b)])]
    belly,thighs=skin_('root','spine','pelvis'),skin_('upperleg')
    def rest(Y,t): d=np.abs(Y[:,0]+t); return float((Y[:,1]+np.minimum(r*.866,(r-d)*1.732))[d<r].max(initial=-99))-SINK      # how far out its two ends come to rest on this skin, a flat side down
    t=next(t for t in np.arange(LOW,22,.05) if rest(thighs,t)-2.<=rest(belly,t)); _B['t']=t; c=o+F_@np.array([-t,rest(belly,t)+on,0]); D['press']=np.vstack([c,F_]); return('db',c,F_[:,2],F_[:,1],BDB,BL,BH)
def pressed(D,P,X):      # soft where the weight lies on him: his skin goes round its ends, his belly flattens under the handle to leave room for his fingers, and his sides give under his forearms
    c,F_=D['press'][0],D['press'][1:4]; Y=(X-c)@F_; z=np.abs(Y[:,2]); big=np.argmax(WB,1); own=~np.isin(big,[i for n,i in IDX.items() if n.startswith(('clav','shoulder','upperarm','lowerarm','wrist','meta','finger'))]); leg=np.isin(big,[i for n,i in IDX.items() if n.startswith('upperleg')])
    ap=BDB*1.06*.866; N=np.array([[0,-1.],[.866,-.5],[.866,.5]]); q=ap-Y[:,:2]@N.T; other=ap-np.abs(Y[:,:2]@np.array([[.866,-.5],[-.866,-.5],[0,1.]]).T).min(1); inside=own&(z>BL/2-BH-.2)&(z<BL/2+.2)&(np.abs(Y[:,0])<BDB*1.06)&(np.abs(Y[:,1])<ap)&(q.min(1)>0)&(np.abs(Y[:,:2]@np.array([.866,-.5]))<ap)&(np.abs(Y[:,:2]@np.array([-.866,-.5]))<ap)
    M=np.zeros((len(X),2)); k=np.where(leg,1+np.argmin(q[:,1:],1),0); i=np.where(inside)[0]; M[i]=N[k[i]]*q[i,k[i]][:,None]
    x=Y[:,0]; lim=-3.6+np.where(x>0,.10*np.maximum(0,x-3.5)**2,.025*np.maximum(0,-x-6.)**2)+.12*np.maximum(0,z-10.)**2; g=own&((z<=BL/2-BH-.2)|(x<-7.))&(x<8)&(x>-17)&(Y[:,1]>lim)&(Y[:,1]<9)&~leg; M[g,1]-=(Y[g,1]-lim[g]); M=np.pad(M,((0,0),(0,1)))
    for s in('.R','.L'):
        a,b=((P[IDX[n+s]]-c)@F_ for n in('lowerarm01','wrist')); d=b-a; t=np.clip((Y-a)@d/(d@d),0,1); ax=a+t[:,None]*d; w=unit((P[IDX['spine04']]-c)@F_*[0,1,1]-(a+b)/2*[0,1,1]); o=Y-ax; o-=np.outer(o@unit(d),unit(d)); h=o@w; side=np.linalg.norm(o-np.outer(h,w),axis=1); R_=4.7-1.7*t; into=np.sqrt(np.maximum(0,R_**2-side**2))-h; g=own&~leg&(side<R_)&(into>0)&(h>-R_-1.5)&(t<1); M[g]+=np.outer(into[g],w)
    S_=M.copy()
    for _ in range(20): S_=.4*S_+.6*nbr(S_); S_[~own]=0; b=np.linalg.norm(S_,axis=1)<np.linalg.norm(M,axis=1); S_[b]=M[b]
    return X+S_@F_.T
GRASP=(33.,25.,5.3)      # how far round the handle his palm sits (0 straight over it, 90 on the side towards his head); how far his fingers turn in, degrees; and how far from the middle each hand is, cm
def grasp(s):      # one hand closed round the handle, in the weight's own frame, worked out once: the palm brought down on it, then each finger joint bent until it touches, and the thumb round the other way
    if s in _B: return _B[s]
    sg=1. if s=='.R' else -1.; f,y=np.radians(GRASP[:2]); er=np.array([-np.sin(f),np.cos(f),0]); z=np.array([0,0,sg]); H=HAND[s]; D=rotations(stand(),None); set_hand(D,s,np.cos(y)*np.array([np.cos(f),np.sin(f),0])-np.sin(y)*z,-er); curlset(D,s,0,0,0)
    own=WB[:,[i for n,i in IDX.items() if n.endswith(s) and n.startswith(('wrist','meta','finger'))]].sum(1)>.6; big=np.argmax(WB,1); w=IDX['wrist'+s]; W_=D['wrist'+s]; ax=np.cross(H['hd'],H['pn'])
    def depth(wr,*b): P=fk(D,np.zeros(3)); m=own&np.isin(big,[IDX[n+s] for n in b]); return db_depth(skin(D,P,RESTB[m],WB[m])-P[w]+wr,np.zeros(3),np.array([0,0,1.]),np.array([0,1.,0]),BDB,BL,BH).min(initial=9.)
    to=z*GRASP[2]-W_@H['hd']*H['len']*.94; wr=to+er*come_down(lambda d:depth(to+er*d,*[f'metacarpal{i}' for i in range(1,4)])<-.3,12.)
    fan={}      # how far each finger spreads from the middle one at rest: closed on a handle they lie side by side
    for i in range(2,6): d=HEADS[IDX[f'finger{i}-3{s}']]-HEADS[IDX[f'finger{i}-1{s}']]; fan[i]=np.degrees(np.arctan2(d@ax,d@H['hd']))
    print('LOG fan',s,{i:round(float(a)) for i,a in fan.items()})
    def bend(i,a):
        q=about(H['pn'],CLOSE*(fan[i]-fan[3])); q=q if abs(np.degrees(np.arctan2((q@H['hd'])@ax,(q@H['hd'])@H['hd']))+CLOSE*(fan[i]-fan[3]))<1 else q.T
        for k in range(3): D[f'finger{i}-{k+1}{s}']=W_@about(ax,sum(a[:k+1]))@q
    best=None; down=wr      # his last three fingers bend together (his skin has no little finger of its own: it goes with the one beside it) and the first by itself, whichever way lays them closest round the handle without going into it
    def lie(fs,all_,near):
        b=None
        for a in all_:
            for i in fs: bend(i,a)
            e=np.array([[depth(wr,f'finger{i}-{k}') for k in(1,2,3)] for i in fs if i<5]); v=np.abs(e).sum()+15*np.maximum(0,-.3-e).sum()+.015*sum(abs(x-y) for x,y in zip(a,near))
            if b is None or v<b[0]: b=(v,a,e.round(1).tolist())
        for i in fs: bend(i,b[1])
        return b
    grid=[(p,q,r_) for p in range(54,91,6) for q in range(62,111,6) for r_ in range(20,71,10)]      # never straighter than a closed hand
    for up in(.25,.5,.75,1.,1.25) if s=='.R' else ():
        wr=down+er*up; a=lie((3,4,5),grid,(65,88,52)); b=lie((2,),[(p,q,a[1][2]) for p in range(30,61,5) for q in range(60,111,5)],a[1]); v=a[0]+b[0]+1.5*up
        if best is None or v<best[0]: best=(v,a[1:],b[1:],up)
    if s=='.L': grasp('.R'); best=_B['close']      # both hands close alike
    _B['close']=best; A_=best[1:]; wr=down+er*best[3]
    for i in range(2,6): bend(i,best[2 if i==2 else 1][0])
    best=None      # the thumb: swung across the palm, then folded, whichever way brings its last two joints closest round the handle without going into it
    for sw in range(0,75,8):
        for fl in range(0,65,8):
            Q=W_@about(H['hd'],-sg*THUMB*sw)
            for k,m_ in((1,.35),(2,1.),(3,1.6)): D[f'finger1-{k}{s}']=Q@about(ax,fl*m_)
            e=[depth(wr,f'finger1-{k}') for k in(1,2,3)]; bad=sum(max(0,-.25-x) for x in e); v=abs(e[1])+abs(e[2])*1.5+20*bad
            if best is None or v<best[0]: best=(v,sw,fl,{f'finger1-{k}':D[f'finger1-{k}{s}'].copy() for k in(1,2,3)},[round(float(x),1) for x in e])
    for n,M_ in best[3].items(): D[n+s]=M_
    print('LOG grasp',s,A_,'thumb',best[1:3],best[4])
    _B[s]=({n:D[n+s] for n in['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING},wr); return _B[s]
THUMB=1.; CLOSE=.9
def held(D,P,db,down=4.6,elb=.6):      # both hands on the weight, his elbows resting on the floor when they reach it, a little out from his sides
    F_=weight_frame(D)
    for s,sg in(('.R',1.),('.L',-1.)):
        G_,wr=grasp(s); wr=db[1]+F_@wr
        for n,M_ in G_.items(): D[n+s]=F_@M_
        for _ in range(3):
            H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); l1,l2=np.linalg.norm(E_-H),np.linalg.norm(A-E_); L=np.linalg.norm(wr-H); n=(wr-H)/L; c=(l1*l1+L*L-l2*l2)/(2*l1*L); r=l1*np.sqrt(max(0,1-c*c)); e1=unit(np.array([0,-1.,0])+n[1]*n); e2=unit(np.cross(n,e1)); e2=e2*np.sign(e2[2]*sg); q=np.clip((FL+down-(H+n*l1*c)[1])/min(-1e-3,r*e1[1]),.1,elb)
            arm_to(D,P,s,wr,pole=q*e1+np.sqrt(1-q*q)*e2); P=fk(D,P[IDX['root']])
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
MAT=('mat',-112,108)
def bridge(u): D,P=bridge_at(u); db=laid(D,P); return D,held(D,P,db),[db,MAT]
SIT=(50.,35.,12.,0.,-18.); FAR=34.      # sat on the mat: how far each part leans back (pelvis, lower back, chest, neck, head); and how much further off than for the lift his feet are planted, sat and then lying
WHEN=((0,.42),(.06,.30),(.20,.10),(.34,0),(.40,0))      # rolling down: how long each part waits, and how long before the end it is there
def sat_at(u):      # the body alone: sat on the mat, knees bent (0), then rolled down on to his back, lowest part first (1); his feet never move
    if 'up' not in _B: bridge_ends()
    ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x))); th,hd=_B['down'],_B['hddown']; end=lying(th,hd); a=[p+(q-p)*ez((u-w)/(1-w-v)) for p,q,(w,v) in zip(SIT,end,WHEN)]
    D1,P1=bridge_lie(th,hd); D=trunk_at(*a,end[5]); P=fk(D,np.zeros(3)); h='upperleg01.R'; x=P1[IDX[h]][0]+9.5*np.radians(end[0]-a[0]); ON_=BACK+SEATED+('spine04','head')
    P=P+np.array([x-P[IDX[h]][0],FL-1.1-low(D,P,ON_),0])
    for _ in range(3): P=feet_at(D,P,(_B['ax']+FAR,)*2); P=P+np.array([0,FL-1.1-low(D,P,ON_),0])      # his thighs settle on the mat too
    return D,feet_at(D,P,(_B['ax']+FAR,)*2)
def bridge_sit(u): D,P=sat_at(u); db=laid(D,P); return D,held(D,P,db,elb=.94-.34*u),[db,MAT]      # with the weight across his hips
PLY,FOLDS=1.15,4      # a bath towel folded over and over: how thick each layer is, cm, and how many
def towel(D,P,db):      # laid over his hips where the weight goes: one long strip folded back on itself, following his skin, squashed where the weight rests
    D.pop('press',None); X=deform(D,P); F_=weight_frame(D); own=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n in('root','pelvis') or n.startswith(('spine','pelvis','upperleg'))]); T_=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if own[q].all()]); c=db[1]; nx,nz=31,53; x0,x1,zz=-9.,6.,20.; gx,gz=np.linspace(x0,x1,nx),np.linspace(-zz,zz,nz); h=np.full((nx,nz),np.nan)
    for i,x in enumerate(gx):
        for j,z in enumerate(gz):
            hit=T_.ray_cast(Vector(c+F_@np.array([x,12.,z])),Vector(F_@np.array([0,-1.,0])),40)[0]
            if hit is not None: h[i,j]=(np.array(hit)-c)@F_[:,1]
    h=np.where(np.isnan(h),np.nanmin(h),h); h=np.maximum(h,h.max()-8.)
    for _ in range(10): q=np.pad(h,1,mode='edge'); h=np.maximum(h,(q[2:,1:-1]+q[:-2,1:-1]+q[1:-1,2:]+q[1:-1,:-2])/4)      # cloth bridges the hollows
    T=PLY*FOLDS; G_,Z_=np.meshgrid(gx,np.abs(gz),indexing='ij'); ends=np.clip((Z_-(BL/2-BH-1.))/1.,0,1)*np.clip((BL/2+1.5-Z_)/1.5,0,1); under=-3.4+(3.4-BDB*.918)*ends+np.maximum(0,np.abs(G_)-3.2)**2*.35      # the underside of the weight and of his hands
    lay=max(0.,float((h+T*.5-under)[np.abs(gx)<2.6].max())); room=np.clip((under+lay-h)/T,.3,1.)      # how far it lifts the weight, and how much of its thickness is left under it
    for _ in range(5): q=np.pad(room,1,mode='edge'); room=np.minimum(room,(q[2:,1:-1]+q[:-2,1:-1]+q[1:-1,2:]+q[1:-1,:-2])/4)
    r=PLY/2; w=x1-x0; path=[]      # the strip's middle line, from the side: across, round the fold, back, ...
    for k in range(FOLDS):
        a,b=(x0+r*2+.5*(k%2),x1-r*2-.35*((k+1)%3)) if k%2==0 else (x1-r*2-.35*(k%3),x0+r*2+.5*((k+1)%2)); y=r+PLY*k; path+=[(x_,y) for x_ in np.linspace(a,b,18)]
        if k<FOLDS-1: s_=1 if k%2==0 else -1; path+=[(b+s_*r*1.25*np.sin(t_),y+r-r*np.cos(t_)) for t_ in np.linspace(0,np.pi,9)[1:-1]]
    C_=np.array(path); tn=np.gradient(C_,axis=0); tn/=np.linalg.norm(tn,axis=1,keepdims=True); nn=np.stack([-tn[:,1],tn[:,0]],1); hw=r*.93*np.sqrt(np.clip(1-np.maximum(0,1-np.minimum(np.arange(len(C_)),len(C_)-1-np.arange(len(C_)))/2.5)**2,.05,1)); ring=np.concatenate([C_+nn*hw[:,None],(C_-nn*hw[:,None])[::-1]]); m_=len(ring)
    rng=np.random.default_rng(3); wob=np.cumsum(rng.normal(0,.10,(FOLDS+1,nz)),1); wob-=wob.mean(1,keepdims=True); V=[]
    for j,z in enumerate(gz):
        e=np.sqrt(np.clip(1-max(0.,1-min(j,nz-1-j)/1.6)**2,.02,1)); x_=ring[:,0]+np.interp(ring[:,1],np.linspace(0,T,FOLDS+1),wob[:,j]); mid=(np.floor(ring[:,1]/PLY).clip(0,FOLDS-1)+.5)*PLY; y_=mid+(ring[:,1]-mid)*e; hh,rr=np.interp(x_,gx,h[:,j]),np.interp(x_,gx,room[:,j]); V.append(np.stack([x_,hh+y_*rr,np.full(m_,z+.25*np.sin(3*mid[0]+1))],1))
    V=np.concatenate(V)@F_.T+c; Q=[[j*m_+i,j*m_+(i+1)%m_,(j+1)*m_+(i+1)%m_,(j+1)*m_+i] for j in range(nz-1) for i in range(m_)]; half=m_//2
    for j in(0,nz-1): Q+=[[j*m_+i,j*m_+i+1,j*m_+m_-2-i,j*m_+m_-1-i][::1 if j else -1] for i in range(half-1)]
    return('towel',[(V,Q)]),lay
def bridge_lift(u,cloth=False):      # lying, feet still out: the weight held up off his hips (1) and put back (0), with a folded towel under it or without
    if 'far' not in _B: _B['far']=bridge_sit(1)
    D,P,pr=_B['far']; D={k:v.copy() for k,v in D.items()}; db=laid(D,P); t,lay=towel(D,P,db) if cloth else(None,0.); up=lay+(12-lay)*u; db=(db[0],db[1]+weight_frame(D)[:,1]*up)+db[2:]; D['press']=np.vstack([db[1],weight_frame(D)]); D={k:v for k,v in D.items() if k!='press' or not cloth}; return D,held(D,P,db),[db,MAT]+([t] if cloth else [])
def bridge_towel(u): return bridge_lift(u,True)
def bridge_feet(u):      # lying: his feet walked in towards his hips, one after the other, the far one first
    D,P=bridge_at(0); ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x))); g=[ez((u-.48)/.52),ez(u/.52)]
    P=feet_at(D,P,[_B['ax']+FAR*(1-q) for q in g],[1.8*np.sin(np.pi*q) for q in g]); db=laid(D,P); return D,held(D,P,db),[db,MAT]
# ---- the bridge without a weight: the same body, his arms on the floor by his sides, palms down
PALMZ,ARMBEND=25.5,37.     # how far each wrist is from the middle, cm; and the bend of the elbow joint, which looks straight (measure.py)
def part_of(s,*b): return np.isin(np.argmax(WB,1),[IDX[n+s] for n in b])
def quick(D,P,m): return skin(D,P,RESTB[m],WB[m])      # just these points of the skin
def loose(s,yaw=6.):      # one hand lying palm down on the floor, fingers towards his feet and a little out: each bone's turn, and how high the wrist is
    H=HAND[s]; G_,a,y=palm_down(s); a=np.radians(a); W_=ry(-yaw if s=='.R' else yaw)@basis((np.cos(a),-np.sin(a),0),(-np.sin(a),-np.cos(a),0))@basis(H['hd'],H['pn']).T; return{n:W_@m for n,m in G_.items()},y
def arm_place(D,P,s,wr,pole):      # his arm to a place, the upper arm rolled so the elbow bends the way an elbow does
    arm_to(D,P,s,np.array(wr,float),pole=np.array(pole,float)); P=fk(D,P[IDX['root']]); A_,E_,W_=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); a=unit(E_-A_); flat_=lambda v:unit(v-(v@a)*a); f0=unit(head('wrist'+s)-head('lowerarm01'+s)); x,y=flat_(D['upperarm02'+s]@f0),flat_(W_-E_); g=np.degrees(np.arctan2(np.cross(x,y)@a,x@y))
    for b,q in(('shoulder01',.25),('upperarm01',.65),('upperarm02',1.)): D[b+s]=about(a,g*q)@D[b+s]
    P=fk(D,P[IDX['root']]); arm_to(D,P,s,np.array(wr,float),pole=np.array(pole,float)); P=fk(D,P[IDX['root']]); settle(D,P,s); return fk(D,P[IDX['root']])
def long_arm(P,s): a,b=(np.linalg.norm(HEADS[IDX[x+s]]-HEADS[IDX['lowerarm01'+s]]) for x in('upperarm01','wrist')); return np.sqrt(a*a+b*b+2*a*b*np.cos(np.radians(ARMBEND)))
def arms_down(D,P):      # both arms on the floor; the hands stay where they were laid when he lay down, whatever his shoulders do
    if ('palm','.R') not in _B:
        P0=bridge_lie(_B['down'],_B['hddown'])[1]
        for s,sg in(('.R',1),('.L',-1)): A=P0[IDX['upperarm01'+s]]; y,z=FL-.3+loose(s)[1],sg*PALMZ; _B['palm',s]=np.array([A[0]+np.sqrt(long_arm(P0,s)**2-(y-A[1])**2-(z-A[2])**2),y,z])
    for s,sg in(('.R',1),('.L',-1)):
        for n,M_ in loose(s)[0].items(): D[n+s]=M_
        m=part_of(s,'lowerarm01','lowerarm02','upperarm02'); keep={n+s:D[n+s].copy() for n in UPPER}; P0=P
        def at_(g):      # g: how far the elbow is turned from straight out (0) to straight down (90)
            D.update({n:v.copy() for n,v in keep.items()}); g=np.radians(g); return arm_place(D,P0,s,_B['palm',s],(0,-np.sin(g),sg*np.cos(g)))
        g=halve(-30,85,8,lambda g:(lambda Q:quick(D,Q,m)[:,1].min()<FL-.5)(at_(g))); P=at_(g); _B['elb',s]=g
    return P
def arms_ahead(D,P):      # rolling down: both arms held out in front of him past the outsides of his knees, hands loose, touching nothing
    for s,sg in(('.R',1),('.L',-1)):
        A,k=P[IDX['upperarm01'+s]],P[IDX['lowerleg01'+s]]; d=unit(np.array([k[0],k[1]+3.,sg*(PALMZ+4.)])-A); H=HAND[s]; G_=palm_down(s)[0]; e=unit(d*[1,.6,1]); set_hand(D,s,e,(0,-1.,-.25*sg)); curlset(D,s,8,16,10)
        for j in(1,2,3): D[f'finger1-{j}{s}']=D['wrist'+s]@G_[f'finger1-{j}']      # the thumb beside his palm
        P=arm_place(D,P,s,A+d*long_arm(P,s),(0,-.7,.7*sg))
    return P
def gb(u): D,P=bridge_at(u); return D,arms_down(D,P),[MAT]
def gb_high(u):      # pushed past the straight line, the lower back arched
    global TOOHIGH
    TOOHIGH=u
    try: return gb(1.)
    finally: TOOHIGH=0.
def gb_sit(u): D,P=sat_at(u); return D,arms_ahead(D,P),[MAT]
def gb_arms(u):      # lying, feet still out: his arms go down to the floor beside him
    if 'laid' not in _B: D0,P0=sat_at(1); D1={k:v.copy() for k,v in D0.items()}; D2={k:v.copy() for k,v in D0.items()}; P1=arms_ahead(D1,P0); P2=arms_down(D2,P0); _B['laid']=(D1,P1,D2,P2)
    D1,P1,D2,P2=_B['laid']; t=u*u*(3-2*u); D={k:v.copy() for k,v in D1.items()}; w=lambda P,s:P[IDX['wrist'+s]]
    if u in(0,1): return ({k:v.copy() for k,v in (D1,D2)[int(u)].items()},(P1,P2)[int(u)],[MAT])
    P=P1
    for s,sg in(('.R',1),('.L',-1)):
        for n in UPPER: D[n+s]=slerp(D1[n+s],D2[n+s],t)
        P=fk(D,P[IDX['root']]); a,e,b=(P[IDX[x+s]] for x in('upperarm01','lowerarm01','wrist')); go=w(P1,s)+(w(P2,s)-w(P1,s))*t+np.sin(np.pi*t)*np.array([0,0,2.*sg]); arm_to(D,P,s,go,pole=e-(a+b)/2); P=fk(D,P[IDX['root']]); settle(D,P,s); P=fk(D,P[IDX['root']])
    return D,P,[MAT]
def gb_feet(u,far=None):      # lying, arms down: his feet walked in towards his hips, one after the other, the far one first
    D,P=bridge_at(0); far=FAR if far is None else far; ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x))); g=[ez((u-.48)/.52),ez(u/.52)]
    P=feet_at(D,P,[_B['ax']+far*(1-q) for q in g],[1.8*np.sin(np.pi*q) for q in g]); return D,arms_down(D,P),[MAT]
FEETOUT=22.     # the mistake: feet this much too far from his hips, cm
def gb_far(u):      # the bridge with his feet too far away, up to the same straight line
    def body(v): D,P=bridge_at(v); return D,feet_at(D,P,(_B['ax']+FEETOUT,)*2)
    def past(v): D,P=body(v); a,h,k=(P[IDX[n+'.R']] for n in('upperarm01','upperleg01','lowerleg01')); return (h[1]-a[1])/(h[0]-a[0])>(k[1]-h[1])/(k[0]-h[0])
    if 'farup' not in _B: _B['farup']=halve(.2,1.1,9,past); print('LOG far up',_B['farup'])
    D,P=body(u*_B['farup']); return D,arms_down(D,P),[MAT]
def gb_walk(u): return gb_feet(u,FEETOUT)
# ---- the couch stretch: stood by the couch, a hand on the chair (couch_stand), the back foot up (couchup), knee down, other foot forward, hands to the front thigh (couchin), the tailbone tucked (couch_tuck), up as far as it stays tucked (couch), the hold, breathing (couch_hold), and the mistake (arched)
PADH,CUSH=4.6,8.     # the cushion: how high its top is under his knee, and where nothing rests on it
CHAIR=(0.,-46.,80.)      # to hold on to while getting in: ahead of the front ankle, out to his left, height of its top rail
# how far each part leans, degrees, + back: pelvis, lower back, chest, neck, head, back thigh
CLOW=(-15.,-22.,-27.,-13.,-4.,-2.); CTUCK=(4.,-9.,-23.,-11.,-3.,-3.); CHOLD=(6.,-2.,-12.,-6.,-1.,-8.); CARCH=(-25.,-9.,8.,5.,1.,-12.)
SHINB,FOOTB=-148.,-162.      # the back shin against the couch, and the foot on the seat, top down
_C={}
def couch_trunk(v):
    pe,lu,tx,ne,he,th=v; R=stand(); turn(R,['pelvis'],rz(pe)); turn(R,['lumbar'],rz(lu)); turn(R,['thorax']+ARM('R')+ARM('L'),rz(tx)); turn(R,['neck'],rz(ne)); turn(R,['head'],rz(he))
    turn(R,['femurR'],rz(th)); turn(R,['tibiaR'],rz(SHINB)); turn(R,['footR'],rz(FOOTB)); turn(R,['femurL'],rz(88)); turn(R,['tibiaL'],rz(0)); return rotations(R,None)
def skin_of_foot(X,s='.R'): return X[WB[:,IDX['foot'+s]]>.6]
def couch_legs(v):      # his body down on the back knee, the front foot planted; the knee, the couch and the front foot stay where they are whatever the trunk does
    kj='lowerleg01.R'; D=couch_trunk(v); P=fk(D,np.zeros(3))
    if 'knee' not in _C:      # worked out once, in the hold
        D_=couch_trunk(CHOLD); P_=fk(D_,np.zeros(3)); X=deform(D_,P_); k=P_[IDX[kj]]; low_=X[np.linalg.norm(X-k,axis=1)<14][:,1].min(); _C['knee']=np.array([0,FL+PADH-low_+k[1],k[2]]); X=X-k+_C['knee']; P_=P_-k+_C['knee']
        f=skin_of_foot(X); _C['seat']=float(f[:,1].min()+.7); s_=X[np.isin(np.argmax(WB,1),[IDX['lowerleg01.R'],IDX['lowerleg02.R']])]; _C['edge']=float(s_[np.abs(s_[:,1]-_C['seat']+3)<3][:,0].min()+.6)
        hx=lambda th:SEG['.R']*np.sin(np.radians(th)); _C['front']=float(P_[IDX['upperleg01.L']][0]+np.sqrt(SEG['.L']**2-(P_[IDX['upperleg01.L']][1]-FL-AY-SEG2['.L'])**2)-2.2)
        print('LOG couch seat',round(_C['seat']-FL,1),'edge',round(_C['edge'],1),'front ankle',round(_C['front'],1),'back knee bent',round(180-abs(180+SHINB-CHOLD[5]),1))
    P=P+_C['knee']-P[IDX[kj]]; leg_to(D,P,'.L',np.array([_C['front'],FL+AY,-11.])); foot_flat(D,'.L',6); return D,fk(D,P[IDX['root']])
def couch_kit(): k=_C['knee']; return[('couch',_C['edge'],_C['seat']),('cushion',k[0],k[2]),('chair',_C['front']+CHAIR[0],CHAIR[1],FL+CHAIR[2])]
PALMS={'.R':(.79,2.4,-.55),'.L':(.61,-3.4,.35)}      # each hand on the front thigh: how far along it from the hip, how far across (+ his right), which way the fingers turn
def thigh_frame(P): h,k=P[IDX['upperleg01.L']],P[IDX['lowerleg01.L']]; t=unit(k-h); up=unit(np.cross(np.array([0,0,1.]),t)); return h,k,t,up if up[1]>0 else -up
def laid_hand(D,P,s):      # that hand laid flat there: which way it faces, where its wrist is and how its fingers bend to the leg under them, in the thigh's own frame; worked out once, in the hold
    if s in _C: return _C[s]
    h,k,t,up=thigh_frame(P); T_=np.stack([t,up,np.array([0,0,1.])],1); q,z,yw=PALMS[s]; X=deform(D,P); legv=np.isin(np.argmax(WB,1),[IDX[n+'.L'] for n in('upperleg01','upperleg02','lowerleg01','lowerleg02')]); bvh=BVHTree.FromPolygons([tuple(x) for x in X],[f for f in quadsB.tolist() if legv[f].all()])
    Q={k_:v.copy() for k_,v in D.items()}; set_hand(Q,s,unit(t+np.array([0,0,yw])),-up); H=HAND[s]; own=WB[:,[i for n,i in IDX.items() if n.endswith(s) and n.startswith(('wrist','meta','finger'))]].sum(1)>.6; big=np.argmax(WB,1); w=IDX['wrist'+s]; ax=np.cross(H['hd'],H['pn'])
    def gap(wr,*b):      # how far clear of the leg each point of these bones' skin is, on its palm side
        P_=fk(Q,np.zeros(3)); m=own&np.isin(big,[IDX[n+s] for n in b]); Y=skin(Q,P_,RESTB[m],WB[m])-P_[w]+wr; r=[]
        for y in Y:
            c,n,_,d=bvh.find_nearest(Vector(y)); r.append(d*np.sign((y-np.array(c))@np.array(n) or 1.))
        return np.array(r)
    m_=[f'metacarpal{i}' for i in range(1,5)]; ro=[f'finger{i}-1' for i in range(2,6)]; c=h+q*(k-h)+np.array([0,0,z]); best=None
    def lay(roll,tip): n=about(t,roll)@up; d=unit(t+np.array([0,0,yw])); d=unit(d-(d@n)*n); d=about(np.cross(n,d),tip)@d; n=unit(n-(n@d)*d); Q.update({k_:v.copy() for k_,v in D.items()}); set_hand(Q,s,d,-n); curlset(Q,s,4,8,4,0); W=Q['wrist'+s]; b=c-W@(H['hd']*H['len']*.75); return W,b+up*come_down(lambda x:gap(b+up*x,*m_,'wrist').min()<-.5,16.)
    for roll in range(-42,43,7):      # the palm tipped to the leg's own slope: where all its bones and the finger roots come closest
        for tip in(-24,-18,-12,-6,0,6,12,18):
            W,wr=lay(roll,tip); e=[gap(wr,b).min() for b in m_+ro]; v=sum(abs(x+.2) for x in e)+3*max(0,-.6-min(e))+.02*abs(roll)+.03*abs(tip)
            if best is None or v<best[0]: best=(v,roll,tip)
    tilt_=best[1:]; W_,wr=lay(*tilt_)
    said_={}; import itertools
    near=10
    for i in(4,3,2):      # each finger bent, all three joints together, until its whole length lies along the leg
        best=None; own_i=[f'finger{i}-{j}' for j in(1,2,3)]
        for a in itertools.product(range(-18,47,8),range(4,45,8),range(2,27,8)):
            for k_ in range(3): Q[f'finger{i}-{k_+1}{s}']=W_@about(ax,sum(a[:k_+1]))
            e=[gap(wr,b).min() for b in own_i]; v=sum(abs(x+.1) for x in e)+4*max(0,-.4-min(e))+.012*abs(a[0]-near)+.03*max(0,abs(a[0]-near)-16)+.004*(abs(a[1]-16)+abs(a[2]-10))
            if best is None or v<best[0]: best=(v,a,np.round(e,1).tolist())
        said_[i]=best[1:]; near=best[1][0]
        for k_ in range(3): Q[f'finger{i}-{k_+1}{s}']=W_@about(ax,sum(best[1][:k_+1]))
    for k_ in range(3): Q[f'finger5-{k_+1}{s}']=Q[f'finger4-{k_+1}{s}'].copy()      # the little finger beside the ring finger: its own skin is too few points to feel with
    best=None
    for x in range(-24,13,4):
        for j in(1,2,3): Q[f'finger1-{j}{s}']=W_@about(ax,x*j/2)
        e=gap(wr,'finger1-2','finger1-3'); v=abs(e.min()+.15)+4*max(0,-.45-e.min())
        if best is None or v<best[0]: best=(v,x)
    for j in(1,2,3): Q[f'finger1-{j}{s}']=W_@about(ax,best[1]*j/2)
    print('LOG hand on thigh',s,'tipped',tilt_,'palm',round(float(gap(wr,*m_).min()),1),said_,'thumb',best[1]); own_=['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING; _C[s]=({n:T_.T@Q[n+s] for n in own_},T_.T@(wr-k)); return _C[s]
ELBOW={'.R':np.array([-.35,-.4,.95]),'.L':np.array([-.55,-.4,-.85])}
def hands_on_thigh(D,P,which=('.L','.R')):
    if '.L' not in _C: D_,P_=couch_legs(CHOLD); [laid_hand(D_,P_,s) for s in('.L','.R')]
    h,k,t,up=thigh_frame(P); T_=np.stack([t,up,np.array([0,0,1.])],1)
    for s in which:
        G_,wr=_C[s]
        for n,M_ in G_.items(): D[n+s]=T_@M_
        for _ in range(4): arm_to(D,P,s,k+T_@wr,pole=ELBOW[s]); P=fk(D,P[IDX['root']]); settle(D,P,s); P=fk(D,P[IDX['root']])      # one go leaves the wrist up to 3 cm short
    return P
def couch_at(v): D,P=couch_legs(v); return D,hands_on_thigh(D,P),couch_kit()
def between(a,b,u): return tuple(p+(q-p)*u for p,q in zip(a,b))
def couch(u): return couch_at(between(CTUCK,CHOLD,u))      # rising with the tailbone tucked, to the hold
def couch_tuck(u): return couch_at(between(CLOW,CTUCK,u))
def arched(u): return couch_at(between(CHOLD,CARCH,u))      # the mistake: sitting right up by arching the lower back
def lowered(u): return couch_at(between(CARCH,CTUCK,u))      # and out of it: down again, as far as the tailbone stays tucked
BREATH=(3.4,2.6,1.2)      # a breath in, drawn a little deeper than life so it can be seen: how far the belly, the chest and the ribs' sides move out, cm
def couch_hold(u):      # the hold: breath out (0) to breath in (1)
    D,P=couch_legs(between(CHOLD,tuple(np.add(CHOLD,(0,0,2.4,1.2,.3,0))),u)); T0=D['spine01']
    for s,sg in(('.R',1),('.L',-1)): D['clavicle'+s]=rx(-4.5*sg*u)@D['clavicle'+s]
    D['breath']=np.array(float(u)); return D,hands_on_thigh(D,P),couch_kit()
def breathed(D,X):
    if 'v' not in _C:
        n=np.zeros_like(RESTB); fn=np.cross(RESTB[quadsB[:,2]]-RESTB[quadsB[:,0]],RESTB[quadsB[:,3]]-RESTB[quadsB[:,1]])
        for i in range(4): np.add.at(n,quadsB[:,i],fn)
        n=unit(n); n=n*np.sign((n*(RESTB-RESTB.mean(0))).sum()); y=RESTB[:,1]; hp,sh=head('upperleg01.R')[1],head('upperarm01.R')[1]; q=(y-hp)/(sh-hp); own=sum(WB[:,IDX[b]] for b in('root','spine05','spine04','spine03','spine02','spine01'))
        bell=lambda c,w:np.exp(-((q-c)/w)**2); fr=np.clip(n[:,0],0,1); a=own*fr*(BREATH[0]*bell(.36,.20)+BREATH[1]*bell(.78,.24)); b=own*np.abs(n[:,2])*BREATH[2]*bell(.62,.22); d=np.stack([a,.25*a*bell(.8,.25),np.sign(RESTB[:,2])*b],1)
        for _ in range(14): d=.4*d+.6*nbr(d)
        _C['v']=d
    w=WB[:,[IDX[b] for b in KEEP]]; R_=np.einsum('vb,bij->vij',w,np.array([D[b] for b in KEEP])); return X+D['breath']*np.einsum('vij,vj->vi',R_,_C['v'])
# what he kneels and rests his foot on: soft, giving under him
def softbox(lo,hi,mat,r=4.,puff=0.,press=False,n=26):
    lo,hi=np.array(lo,float),np.array(hi,float); c,h=(lo+hi)/2,(hi-lo)/2; r=min(r,h.min()*.98); ax=[np.unique(np.r_[-h[i]+r*(1-np.cos(np.linspace(0,np.pi/2,6))),np.linspace(-h[i]+r,h[i]-r,n if i!=1 else 5),h[i]-r*(1-np.cos(np.linspace(0,np.pi/2,6)))].round(4)) for i in range(3)]; V,Q,seen=[],[],{}
    def at_(p):
        k=tuple(np.round(p,3)); 
        if k not in seen: seen[k]=len(V); V.append(p)
        return seen[k]
    for i in range(3):
        a,b=[j for j in range(3) if j!=i]
        for sg in(-1,1):
            g=[[at_(np.array([{i:sg*h[i],a:x,b:y}[j] for j in range(3)])) for y in ax[b]] for x in ax[a]]; fl_=(sg>0)==(i!=1)
            for p in range(len(ax[a])-1):
                for q in range(len(ax[b])-1): f=[g[p][q],g[p+1][q],g[p+1][q+1],g[p][q+1]]; Q.append(f if fl_ else f[::-1])
    V=np.array(V); inn=np.clip(V,-(h-r),h-r); d=V-inn; V=inn+r*unit(d); m=1-np.clip(np.abs(V)/h,0,1)**2.6; V[:,1]+=puff*np.where(V[:,1]>0,1,.0)*(m[:,0]*m[:,2])**.8; V+=c
    if press and 'X' in _C:
        X=_C['X']; bvh=BVHTree.FromPolygons([tuple(x) for x in X],quadsB.tolist()); d0=np.zeros(len(V)); top=V[:,1]>c[1]
        for i in np.where(top)[0]:
            hit=bvh.ray_cast(Vector((V[i,0],lo[1]-.5,V[i,2])),Vector((0,1,0)),hi[1]-lo[1]+puff+2)[0]
            if hit is not None: d0[i]=max(0,V[i,1]-hit[1]+.12)
        E_=np.array([(f[a],f[(a+1)%4]) for f in Q for a in range(4)]); dg=np.bincount(E_.ravel(),minlength=len(V)); d_=d0.copy()
        for _ in range(26): a_=(np.bincount(E_[:,0],d_[E_[:,1]],len(V))+np.bincount(E_[:,1],d_[E_[:,0]],len(V)))/dg; d_=np.maximum(d0,a_*.985)
        if press is not True and d0.max()>.05:      # a wide hollow: the filling gives this many cm round what rests on it, and swells a little beyond
            h_=d0>.02; g=np.linalg.norm(V[:,None,[0,2]]-V[h_][:,[0,2]],axis=2); q=(d0[h_]*np.exp(-(g/press)**2)).max(1); d_=np.maximum(d0,q)
            for _ in range(8): d_=np.maximum(d0,.4*d_+.6*(np.bincount(E_[:,0],d_[E_[:,1]],len(V))+np.bincount(E_[:,1],d_[E_[:,0]],len(V)))/dg)
        V[:,1]-=np.where(top,np.minimum(d_,V[:,1]-lo[1]-.8),0)
    me_=bpy.data.meshes.new('soft'); me_.from_pydata(theirs(V).tolist(),[],Q); me_.shade_smooth(); o=bpy.data.objects.new('soft',me_); sc.collection.objects.link(o); me_.materials.append(mat); return[o]
def couch_make(fr,seat,pad):      # a two-seat couch with an arm at the far end; the near end is left open, or it would hide his foot
    z0,z1,zm=-64.,42.,-11.; o=[]
    for a,b in((z0,zm-.3),(zm+.3,z1)): o+=softbox((fr-56,seat-15,a),(fr,seat,b),pad,4.2,.6,True)+softbox((fr-66,seat-1,a),(fr-46,seat+33,b),pad,6,0)
    o+=softbox((fr-72,FL+6,z0-1),(fr-1.5,seat-13.5,z1-.5),pad,2.)+softbox((fr-73,seat-16,z0-1),(fr-60,seat+28,z1-1.5),pad,4.)+softbox((fr-72,FL+6,z0-15),(fr+1,seat+17,z0-.5),pad,5.)
    for x in(fr-66,fr-7):
        for z in(z0-9,z1-7): o+=softbox((x-2.5,FL,z-2.5),(x+2.5,FL+7,z+2.5),pad,1.)
    return o
def cushion_make(x,z,mat): return softbox((x-15,FL,z-15),(x+14,FL+CUSH-1.5,z+15),mat,3.1,1.5,6.5,44)
_I={}; GRIP=[.60,(74,14,8,40,2)]; SWAY=-8.; TIP={'spine05':1.,'spine04':2.,'spine03':4.,'spine02':6.,'spine01':6.,'neck01':4.,'neck02':2.}      # on one leg his weight goes over the standing foot and a little towards the chair: cm, degrees
STEPF=19.; POINT=48.      # how far his front foot steps forward; and as far as his back foot points, degrees
def lean_(k,f=1.): a=np.radians(TIP.get(k,0)*f); return np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]])
TRUNK_=['root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head','pelvis.L','pelvis.R']; EZ=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
def arms_of(D): return [k for k in D if k.endswith(('.L','.R')) and k.startswith(('clavicle','shoulder','upperarm','lowerarm','wrist','meta','finger'))]
def hang_arm(D,N,s):      # an arm hanging clear of the thigh
    sg=1 if s=='.R' else -1; A_=np.array([[1,0,0],[0,.985,.174*sg],[0,-.174*sg,.985]])
    for k in arms_of(D):
        if k.endswith(s): D[k]=(A_ if not k.startswith(('clavicle','shoulder')) else EYE3)@D['spine01']@N[k]
    curlset(D,s,10,16,8,8)
def foot_on_seat(D,P,a,lift=0.):      # the back foot on the seat, toes where they end up, the instep down as far as his ankle points: with the shin level only his toes and knuckles touch, and the foot lies flat as the knee comes down
    fj=IDX['foot.R']; m=WB[:,fj]>.5; toe=tail('foot.R')-HEADS[fj]; F0=rz(FOOTB)@rotations(stand(),None)['foot.R']; shin0=P[fj]*0; end_=_I['foot']; T=end_+F0@toe; ank=end_.copy()
    for _ in range(4):
        leg_to(D,P,'.R',ank); P=fk(D,P[IDX['root']]); d=P[fj]-P[IDX['lowerleg01.R']]; sh=-(np.degrees(np.arctan2(d[1],-d[0]))+90)      # the shin's turn from standing
        x=sh-POINT; f=FOOTB if x<FOOTB-12 else FOOTB+(x-FOOTB+12)**2/48 if x<FOOTB+12 else x; F=rz(f)@rotations(stand(),None)['foot.R']; D['foot.R']=F; Y=skin(D,fk(D,P[IDX['root']]),RESTB[m],WB[m]); y=ank[1]+(_C['seat']-.7+lift-Y[:,1].min()); ank=np.array([(T-F@toe)[0],y,end_[2]])
    leg_to(D,P,'.R',ank); return fk(D,P[IDX['root']])
def couchin(u):      # getting into the stretch: stood with one foot up behind (0), that knee lowered onto the cushion (.55), the other foot stepped forward (.8), both hands on the front thigh (1, where couch_tuck(0) starts)
    if not _I: _I['E']=couch_tuck(0); _I['foot']=_I['E'][1][IDX['foot.R']].copy()
    D1,P1,pr=_I['E']; a,b=EZ(u/.55),EZ((u-.55)/.25); D={k:v.copy() for k,v in D1.items()}; rt=IDX['root']; N=rotations(stand(),None)
    for k in TRUNK_: D[k]=slerp(lean_(k)@rz(-6 if k in TRUNK_[3:6] else 0)@N[k],D1[k],a)
    arms=arms_of(D)
    for k in arms: D[k]=D['spine01']@N[k]
    hang_arm(D,N,'.R'); aL=P1[IDX['foot.L']]; x0=aL[0]-STEPF; hip=lambda P,s:P[IDX['upperleg01'+s]]; h1=(hip(P1,'.L')+hip(P1,'.R'))/2; h0=np.array([x0-9,aL[1]+np.sqrt((.985*(SEG['.L']+SEG2['.L']))**2-81-9),SWAY])
    h=(1-a)*h0+a*h1; P=fk(D,P1[rt]); P=fk(D,P1[rt]+h-(hip(P,'.L')+hip(P,'.R'))/2); fl=aL.copy(); fl[0]=x0+STEPF*b; fl[1]+=5*np.sin(np.pi*b)
    leg_to(D,P,'.L',fl); P=fk(D,P[rt]); P=foot_on_seat(D,P,a); w=EZ((u-.14)/.40)      # his free hand is on the front thigh by the time the knee is down, to lower himself with
    wL=EZ((u-.80)/.18); r_=pr[2]; rail=np.array([x0+13.,r_[3]+1.6,r_[2]])      # the left hand holds the chair until the front foot has stepped forward (.8)
    HL=dict(hd=unit(np.array([.25,-.12,-1.])),pn=np.array([0,-1.,0]))
    def hold(D,P): H=HAND['.L']; set_hand(D,'.L',HL['hd'],HL['pn']); wr=rail-D['wrist.L']@(H['hd']*H['len']*GRIP[0])+np.array([0,1.4,0]); _I['want']=wr; return hand_on(D,P,'.L',wr,HL['hd'],HL['pn'],(-.8,-.5,-.6),GRIP[1])
    HB=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.endswith('.L') and n.startswith(('meta','wrist'))])      # the palm rests on the rail, the fingers close over the far side
    for _ in range(3):      # settled onto the rail: neither floating nor sunk in
        P=hold(D,P); q=deform(D,P)[HB]; q=q[(np.abs(q[:,2]-r_[2])<1.7)&(np.abs(q[:,0]-r_[1])<21)]
        if len(q): rail[1]-=q[:,1].min()-r_[3]+.3
    P=hold(D,P); _I['miss']=float(np.linalg.norm(P[IDX['wrist.L']]-_I['want']))      # over 1 cm: the rail is out of his reach
    if max(w,wL)>0:
        Q={k:v.copy() for k,v in D.items()}; P2=hands_on_thigh(Q,P.copy()); W0,W1=[{s:q[IDX['wrist'+s]].copy() for s in('.L','.R')} for q in(P,P2)]
        for n in arms: D[n]=slerp(D[n],Q[n],w if n.endswith('.R') else wL)
        P=fk(D,P[rt]); g=max(np.sin(np.pi*w),np.sin(np.pi*wL))      # each hand swings round in front, not across the body, and comes down on the thigh from above
        if g>.001:
            for s,w_,o,i,q in(('.L',wL,(7,12,-4),(0,12,-4),(-.8,-.5,-.6)),('.R',w,(20,10,8),(0,17,17),(-.9,-.2,.45))):      # out by o, in to the thigh by i
                if w_>0: v=1-w_; arm_to(D,P,s,v**3*W0[s]+3*v*v*w_*(W0[s]+o)+3*v*w_*w_*(W1[s]+i)+w_**3*W1[s],pole=unit(np.array(ELBOW[s])*w_+np.array(q)*v)); P=fk(D,P[rt])
        for n in arms: v=(w if n.endswith('.R') else wL)**6; D[n]=slerp(D[n],Q[n],v)
        P=fk(D,P[rt])
    if u>.8:      # ends exactly on the pose the next part starts with
        z=EZ((u-.8)/.2); g=P[rt]+(P1[rt]-P[rt])*z
        for n in D: D[n]=slerp(D[n],D1[n],z**6 if n in arms else z)
        P=fk(D,g)
    return D,P,pr
_U={}
def couchup(u):      # before that: stood on both feet with a hand on the chair (0), the back foot lifted, heel towards the seat of his trousers, and laid on the couch, top of the foot down (1, where couchin(0) starts)
    if not _U: _U['E']=couchin(0); couchup(0)
    D1,P1,pr=_U['E']; rt=IDX['root']; N=rotations(stand(),None); D={k:v.copy() for k,v in D1.items()}; t=EZ(u); foot=P1[IDX['foot.L']]
    for k in TRUNK_: D[k]=slerp(lean_(k)@N[k],D1[k],t)
    hip=lambda P,s:P[IDX['upperleg01'+s]]; h1=(hip(P1,'.L')+hip(P1,'.R'))/2; h0=np.array([foot[0]-1.,foot[1]+.985*(SEG['.L']+SEG2['.L']),-5.])
    P=fk(D,P1[rt]); P=fk(D,P1[rt]+(1-t)*h0+t*h1-(hip(P,'.L')+hip(P,'.R'))/2)
    # the back leg: thigh and shin turn from standing to where they end, by way of a knee lifted forward and folded, so the toes pass over the edge of the seat
    b,c=np.sin(np.pi*min(1,max(0,u))**.62)**1.5,np.sin(np.pi*min(1,max(0,u)))**1.5; k_=EZ((u-.06)/.76); f_=EZ((u-.45)/.5)
    for n in('upperleg01.R','upperleg02.R'): D[n]=rz(LIFT[0]*b)@slerp(N[n],D1[n],k_)
    for n in('lowerleg01.R','lowerleg02.R'): D[n]=rz(-LIFT[1]*c)@slerp(N[n],D1[n],k_)
    r0,r1=N['lowerleg02.R'].T@N['foot.R'],D1['lowerleg02.R'].T@D1['foot.R']; D['foot.R']=D['lowerleg02.R']@slerp(r0,r1,f_)
    leg_to(D,P,'.L',foot); P=fk(D,P[rt])
    g=1-EZ(u/.3); n1=D['foot.R'].copy(); foot_flat(D,'.R'); D['foot.R']=slerp(n1,D['foot.R'],g)
    if not 'd' in _U: _U['d']=np.array([foot[0]-1,FL+AY,9.])-P[IDX['foot.R']] if u<=0 else np.zeros(3)
    leg_to(D,P,'.R',P[IDX['foot.R']]+g*_U['d']); P=fk(D,P[rt])
    X=deform(D,P); q=X[np.argmax(WB,1)==IDX['foot.R']]; e=EZ(u/.12)*2+FL; cu=pr[1]; o_=q[(np.abs(q[:,0]-cu[1])<16)]      # never into the floor or the cushion
    up=max(0,e-q[:,1].min(),FL+CUSH+1.5-o_[:,1].min() if len(o_) and u>.1 else 0)
    if up>0: leg_to(D,P,'.R',P[IDX['foot.R']]+np.array([0,up,0])); P=fk(D,P[rt])
    w=P1[IDX['wrist.L']]; arm_to(D,P,'.L',w,pole=np.array([-.8,-.5,-.6])); W_=D1['wrist.L']      # the hand stays put on the chair
    for n in D:
        if n.endswith('.L') and n.startswith(('wrist','meta','finger')): D[n]=D1[n].copy()
    P=fk(D,P[rt]); settle(D,P,'.L'); return D,fk(D,P[rt]),pr
LIFT=(34.,30.)
def couch_stand(u):      # first of all: stood in front of the couch on both feet, hands free (0), then a hand on the chair (1, where couchup(0) starts)
    if 'S' not in _U: _U['S']=couchup(0)
    D1,P1,pr=_U['S']; D={k:v.copy() for k,v in D1.items()}; t,w=EZ(u),EZ((u-.05)/.95); N=rotations(stand(),None); rt=IDX['root']
    for k in TRUNK_: D[k]=lean_(k,t)@N[k]
    for s in('.L','.R'): hang_arm(D,N,s)
    hip=lambda P:(P[IDX['upperleg01.L']]+P[IDX['upperleg01.R']])/2; h=hip(P1); h=np.array([h[0],h[1],h[2]*t-.5*(1-t)]); P=fk(D,P1[rt]); P=fk(D,P1[rt]+h-hip(P))
    for s in('.L','.R'): leg_to(D,P,s,P1[IDX['foot'+s]])
    P=fk(D,P[rt]); W0,W1=P[IDX['wrist.L']].copy(),P1[IDX['wrist.L']]
    for n in arms_of(D):
        if n.endswith('.L'): D[n]=slerp(D[n],D1[n],w)
    P=fk(D,P[rt]); arm_to(D,P,'.L',W0+(W1-W0)*w+np.sin(np.pi*w)*np.array([5.,9.,2.]),pole=np.array([-.8,-.5,-.6]))
    for n in D: D[n]=slerp(D[n],D1[n],t**(6 if n in arms_of(D) and n.endswith('.L') else 2))      # ends exactly on the pose the foot goes up from
    return D,fk(D,P[rt]),pr
_df=deform
def deform(D,P):      # a bent knee keeps its size: plain skinning drags the front of it in behind the joint, so that skin is turned round the joint instead
    X=_df(D,P); mv=np.zeros_like(X)
    for s in('.L','.R'):
        k=IDX['lowerleg01'+s]; F,T=D['upperleg02'+s],D['lowerleg01'+s]; bend=np.degrees(np.arccos(np.clip((np.trace(F.T@T)-1)/2,-1,1)))
        if bend<20: continue
        v0=RESTB-HEADS[k]; r0=np.linalg.norm(v0,axis=1); q=np.where((r0<15)&(v0[:,0]>-1))[0]; lo_=WB[q][:,[IDX['lowerleg01'+s],IDX['lowerleg02'+s]]].sum(1); hi_=WB[q][:,[IDX['upperleg01'+s],IDX['upperleg02'+s]]].sum(1); t=lo_/np.maximum(lo_+hi_,1e-6)
        B=np.array([slerp(F,T,x) for x in np.linspace(0,1,21)]); g=t*20; i=np.minimum(g.astype(int),19); f=(g-i)[:,None]; y=(1-f)*np.einsum('nij,nj->ni',B[i],v0[q])+f*np.einsum('nij,nj->ni',B[i+1],v0[q])+P[k]
        w=np.clip((v0[q,0]+1)/4,0,1)*np.clip((15-r0[q])/6,0,1)*min(1,(bend-20)/40); mv[q]=(y-X[q])*w[:,None]
    for _ in range(4): mv=.4*mv+.6*nbr(mv)
    X=X+mv
    if 'breath' in D: X=breathed(D,X)
    X=pressed(D,P,X) if 'press' in D else X; _C['X']=X; return X
# ---- the one-arm row: one knee and hand on a flat bench (his left), the other foot on the floor, one arm working (his right, the near one). The body (perch), the arm (row_arm) and the hand on the weight (closed) are kept apart
BENCH=(43.,-43.,75.,-28.5,-.5)      # how high its pad is, and where: along him, across him, cm
PITCH=7.     # how much his back slopes up to his shoulders beyond the app's old 6 degrees: his arm is longer than thigh and knee pad together, so level would mean a bent elbow
TWIST=0.     # 1: the chest twisted open to get the weight higher, the mistake to show
TURNS={'root':4.,'pelvis.L':4.,'pelvis.R':4.,'spine05':10.,'spine04':18.,'spine03':25.,'spine02':32.,'spine01':36.,'neck01':34.,'neck02':28.,'neck03':22.,'head':16.}      # how far each part turns when it goes wrong, degrees
UPPER=['clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02','wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING
def closed(s):      # his hand shut round a handle, thumb the other way, as the bridge's (grasp) but with one hand in the middle: each bone's turn from the wrist, and the handle's middle and direction as the hand sees them
    global BDB,BL,BH,GRASP
    if ('shut',s) in _B: return _B['shut',s]
    was,keep=(BDB,BL,BH,GRASP),{k:_B.pop(k) for k in('.R','.L','close') if k in _B}; BDB,BL,BH,GRASP=DB,L_DB,6.4,(0.,10.,0.)
    G_,wr=grasp(s); W_=G_['wrist']; BDB,BL,BH,GRASP=was; [_B.pop(k,None) for k in('.R','.L','close')]; _B.update(keep)
    _B['shut',s]=({n:W_.T@m for n,m in G_.items()},-W_.T@wr,W_.T@np.array([0,0,1.])); return _B['shut',s]
def holding(D,P,s,ax):      # his hand shut on a dumbbell that points along ax, the wrist as straight as that allows
    G_,c,a=closed(s); a=a*np.sign((D['wrist'+s]@a)@ax or 1.); h=HAND[s]['hd']; fw=unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]]); W_=basis(ax,fw)@basis(a,h).T
    for n,m in G_.items(): D[n+s]=W_@m
    settle(D,P,s); P=fk(D,P[IDX['root']]); return P,('db',P[IDX['wrist'+s]]+W_@c,W_@a,(0,1,0))
def row_frame(u):
    f=FR['sarow']['f']; x=max(0.,min(1.,u))*40; i=min(39,int(x)); return {q:slerp(np.array(f[i]['R'][q]),np.array(f[i+1]['R'][q]),x-i) for q in f[0]['R']}
def perch(u):      # the body on the bench, his arms still as they come
    D=rotations(row_frame(u),None)
    for k in D:
        if not k.startswith(('upperleg','lowerleg','foot')): D[k]=rz(PITCH*(.2 if k=='head' else .6 if k.startswith('neck') else 1.))@D[k]
    if TWIST:
        ax=unit(D['spine03']@np.array([0,1.,0]))
        for k in D:
            b=k if k in TURNS else 'spine01' if k[:-2] in UPPER else None
            if b: D[k]=about(ax,-TURNS[b]*TWIST)@D[k]
    P=fk(D,np.zeros(3)); k_='lowerleg01.L'; hip=P[IDX['upperleg01.L']]; leg_to(D,P,'.L',hip+np.array([-SEG2['.L'],-SEG['.L']+.6,0])); D['foot.L']=rz(-118)@ry(4)@EYE3; P=fk(D,np.zeros(3)); P=P+np.array([0,FL+BENCH[0]+5.6,0])-P[IDX[k_]]*np.array([1,1,0])-np.array([0,0,(P[IDX['upperleg01.R']][2]+P[IDX['upperleg01.L']][2])/2])
    for _ in range(2):
        X=skin(D,P); q=np.isin(np.argmax(WB,1),[IDX[b+'.L'] for b in('lowerleg01','lowerleg02')])&(X[:,0]>BENCH[1]+1); P=P+np.array([0,FL+BENCH[0]-.7-X[q][:,1].min(),0])      # knee and shin settle into the pad
    return D,P
ARMS=((-23.,12.),(-101.,-1.))      # the working arm at the bottom and at the top: how far the upper arm and the forearm lean from hanging, degrees, + forward
LEVEL=.3     # how much the weight tips with the forearm
STEP=(-10.,22.)      # where the standing foot goes: along him and out to the side, cm
def reach_out(D,P,s,up,fo,out,fout=0.,T=EYE3):      # an arm by the lean of its upper part and its forearm, degrees from hanging, + forward, and how far each points out to the side
    sg=1. if s=='.R' else -1.; d=lambda a,o:unit(np.array([np.sin(np.radians(a))*np.cos(np.radians(o)),-np.cos(np.radians(a))*np.cos(np.radians(o)),sg*np.sin(np.radians(o))])); d1,d2=T@d(up,out),d(fo,fout)
    for _ in range(4):
        H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); l1,l2=np.linalg.norm(E_-H),np.linalg.norm(A-E_); arm_to(D,P,s,H+l1*d1+l2*d2,pole=d1); P=fk(D,P[IDX['root']])
    return P
def row_arm(D,P,u):      # the working arm: the elbow goes up and back past his side, the forearm hanging from it; at the bottom 35 degrees at the joint, which looks straight
    e=max(0.,min(1.,u)); up,fo=(a+(b-a)*e for a,b in zip(*ARMS)); T=about(unit(D['spine03']@np.array([0,1.,0])),-TURNS['spine01']*TWIST*.8) if TWIST else EYE3
    return reach_out(D,P,'.R',up,fo,3.+9.*np.sin(np.pi*.6*e),6.*e+13.*TWIST,T),rz(fo*LEVEL)@np.array([1.,0,0])
def palm_down(s):      # his hand laid flat, worked out once: the palm tipped until its heel and the balls of the fingers both touch, then each finger and the thumb bent until it lies along the surface. Each bone's turn from the wrist, how far the hand points down, and how high the wrist is
    if ('flat',s) in _B: return _B['flat',s]
    H=HAND[s]; D=rotations(stand(),None); W0=D['wrist'+s]; w=IDX['wrist'+s]; big=np.argmax(WB,1); own=np.isin(big,[i for n,i in IDX.items() if n.endswith(s) and n.startswith(('wrist','meta','finger'))]); al=(RESTB-HEADS[w])@H['hd']/H['len']; tb=np.isin(big,[IDX[f'finger1-{k}{s}'] for k in(1,2,3)]+[IDX['metacarpal1'+s]])
    def low_(m): P=fk(D,np.zeros(3)); return float((skin(D,P,RESTB[m],WB[m])[:,1]-P[w][1]).min())
    def tip(a): set_hand(D,s,(np.cos(np.radians(a)),-np.sin(np.radians(a)),0),(-np.sin(np.radians(a)),-np.cos(np.radians(a)),0)); curlset(D,s,0,0,0); return low_(own&~tb&(al<.55)&(al>-.1))-low_(own&~tb&(al>.8)&(al<1.05))
    a=halve(-15,40,12,lambda a:tip(a)>=0); tip(a); y=min(low_(own&~tb&(al<.55)&(al>-.1)),low_(own&~tb&(al>.8)&(al<1.05))); W_=D['wrist'+s]; ax=np.cross(H['hd'],H['pn']); seg=lambda i:[own&(big==IDX[f'finger{i}-{k}{s}']) for k in(1,2,3)]
    def lie(m,sets):      # sets: (its bones' turns, how far that is from how a hand rests); the one that lies closest without going in
        best=None
        for T_,far in sets:
            for n,M_ in T_.items(): D[n]=M_
            e=[low_(q)-y+.1 for q in m if q.any()]; v=sum(map(abs,e))+12*sum(max(0,-.25-x) for x in e)+far
            if best is None or v<best[0]: best=(v,T_,[round(x,1) for x in e])
        for n,M_ in best[1].items(): D[n]=M_
        return best[2]
    r=[]
    for i in(2,3,4): r.append(lie(seg(i),(({f'finger{j}-{k+1}{s}':W_@about(ax,(p,p+q,p+q+d)[k]) for j in((4,5) if i==4 else (i,)) for k in range(3)},.006*(abs(p)+abs(q-4)+abs(d-3))) for p in range(-30,31,5) for q in range(-25,26,5) for d in range(-15,21,5))))
    V=D['wrist'+s]@unit(tail('finger1-3'+s)-head('finger1-1'+s)); kn=W_@H['kn']; kn=unit(kn*[1,0,1]); to=lambda az,dn:unit(np.cos(np.radians(dn))*(np.cos(np.radians(az))*np.array([1.,0,0])+np.sin(np.radians(az))*kn)-np.sin(np.radians(dn))*np.array([0,1.,0]))
    def thumb(az,dn,f,ro): d=to(az,dn); Q=about(d,ro)@aim(W_,V,d); k_=np.cross(d,np.array([0,-1.,0])); return{f'finger1-{k}{s}':about(unit(k_),f*(k-2))@Q for k in(1,2,3)}      # out to the side of the palm, along the surface
    r.append(lie(seg(1),((thumb(az,dn,f,ro),.004*(abs(az-45)+abs(ro)+abs(f))) for az in(30,45,60) for dn in range(-10,41,5) for f in range(-20,21,10) for ro in(-40,-20,0,20,40))))
    print('LOG flat hand tipped',round(a,1),'wrist up',round(-y,1),'gaps',r); _B['flat',s]=({n:W_.T@D[n+s] for n in['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING},a,-y); return _B['flat',s]
def row_hand(D,P,at=None,turn_=5.):      # his other hand flat on the pad under its own shoulder, fingers forward and a little out, the elbow soft and pointing back; at: where the middle of the palm goes
    s='.L'; H=HAND[s]; G_,a,y=palm_down(s); W0=basis((np.cos(np.radians(a)),-np.sin(np.radians(a)),0),(-np.sin(np.radians(a)),-np.cos(np.radians(a)),0))@basis(H['hd'],H['pn']).T; W_=ry(turn_)@W0
    for n,m in G_.items(): D[n+s]=W_@m
    if at is None: at=P[IDX['upperarm01'+s]].copy()
    wr=np.array([at[0],0,at[2]])-ry(turn_)@np.array([H['len']*.4,0,0]); wr[1]=FL+BENCH[0]+y-.3
    for _ in range(4): arm_to(D,P,s,wr,pole=np.array([-1.,0,-.3])); P=fk(D,P[IDX['root']])
    settle(D,P,s); return fk(D,P[IDX['root']])
def foot_down(D,P,s,x,z,heel=0.,up=0.,out=2):      # a foot on the floor, or up cm above it; heel: how far the heel is off it, degrees
    foot_flat(D,s,out); D['foot'+s]=rz(-heel)@D['foot'+s]; y=FL+AY
    for _ in range(3): leg_to(D,P,s,np.array([x,y,z])); P=fk(D,P[IDX['root']]); y+=FL+up-low(D,P,('foot'+s,))
    leg_to(D,P,s,np.array([x,y,z])); return fk(D,P[IDX['root']])
def row(u,foot=1.):
    D,P=perch(u); g=foot*foot*(3-2*foot); x,z=(a+(b-a)*g for a,b in zip(WIDE,STEP)); P=foot_down(D,P,'.R',x,z,HEEL*(1-g),2.5*np.sin(np.pi*foot) if 0<foot<1 else 0.); P,ax=row_arm(D,P,u); P,db=holding(D,P,'.R',ax); return D,row_hand(D,P),[db,('bench',)+BENCH[1:]]
WIDE,HEEL=(-14.,27.),16.      # the standing foot before it is placed: a little further out, on its toes
def row_foot(u): return row(0.,u)
def row_on(u):      # getting on, the dumbbell already in his hand: stood beside the bench (0), bent over with a hand on it, then that side's knee (1, where row_foot(0) starts)
    if 'on' not in _B: _B['on']=row(0.,0.)
    D1,P1,pr=_B['on']; ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x))); a=ez(u/.45); rt=IDX['root']; N=rotations(stand(),None); E_,_=perch(0.); D={k:v.copy() for k,v in D1.items()}
    for k in D:
        if not k.startswith(('upperleg','lowerleg','foot')): D[k]=slerp(N[k],E_[k],a)
    hips=lambda P:(P[IDX['upperleg01.L']]+P[IDX['upperleg01.R']])/2; h1=hips(P1); h0=np.array([WIDE[0]+3.,FL+AY+.992*(SEG['.R']+SEG2['.R']),WIDE[1]-SIDE_]); h=h0+(h1-h0)*np.array([a,a,.42*a+.58*ez((u-.62)/.26)]); P=fk(D,P1[rt]); P=fk(D,P1[rt]+h-hips(P))
    P=foot_down(D,P,'.R',*WIDE,HEEL*ez((u-.6)/.4))
    # the other leg: planted until the hand is down, then the knee comes up and folds behind him, over the edge of the pad, and settles on it
    f0=np.array([WIDE[0]+1.,WIDE[1]-2*SIDE_+1.])
    Q={k:v.copy() for k,v in D.items()}; foot_flat(Q,'.L',-2); leg_to(Q,P,'.L',np.array([f0[0],FL+AY,f0[1]])); w1=ez((u-.46)/.20); w2=ez((u-.46)/.3); lift=ez((u-.46)/.2)*(1-ez((u-.84)/.16))      # up beside the bench first, then across, then down
    out_=about(np.array([1.,0,0]),-15.*ez((u-.42)/.1)*(1-ez((u-.62)/.2))); up_=out_@rz(-14*min(1.,2.2*lift))      # his foot held higher than his knee until it is past the end of the pad
    for n in('upperleg01.L','upperleg02.L'): D[n]=out_@rz(KNEE*lift)@slerp(Q[n],D1[n],w2)
    for n in('lowerleg01.L','lowerleg02.L'): D[n]=up_@slerp(Q[n],D1[n],w1)
    D['foot.L']=up_@slerp(Q['foot.L'],D1['foot.L'],w1); P=fk(D,P[rt])
    P=reach_out(D,P,'.R',-17.5+(ARMS[0][0]+17.5)*a,17.5+(ARMS[0][1]-17.5)*a,13.-10.*a+6*np.sin(np.pi*a),6.-6*a+3*np.sin(np.pi*a)); P,db=holding(D,P,'.R',rz(LEVEL*(17.5+(ARMS[0][1]-17.5)*a))@np.array([1.,0,0]))
    # the free hand: from his side to the pad, there before the foot leaves the floor
    w=ez((u-.08)/.38); G_={k:D[k].copy() for k in D}; P0=reach_out(G_,P.copy(),'.L',-17.5,17.5,10.,4.); fw=unit(P0[IDX['wrist.L']]-P0[IDX['lowerarm01.L']]); set_hand(G_,'.L',fw,np.array([.25,0,1.])); curlset(G_,'.L',10,16,10,6); W1=P1[IDX['wrist.L']]; W0=P0[IDX['wrist.L']]
    for n in[q+'.L' for q in['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING]: D[n]=slerp(G_[n],D1[n],ez(w*1.15))
    far=.912*(np.linalg.norm(P[IDX['lowerarm01.L']]-P[IDX['upperarm01.L']])+np.linalg.norm(P[IDX['wrist.L']]-P[IDX['lowerarm01.L']])); sh=P[IDX['upperarm01.L']]; to=W0+(W1-W0)*w+np.sin(np.pi*w)*np.array([4.,3.,-2.])-sh; to=sh+to*min(1.,far/np.linalg.norm(to))      # never further than a soft arm reaches
    for _ in range(4): arm_to(D,P,'.L',to,pole=np.array([-1.,0,-.3])); P=fk(D,P[rt])
    settle(D,P,'.L'); return D,fk(D,P[rt]),[db,pr[1]]
SIDE_,KNEE=7.8,36.      # stood: each foot from the middle, cm; and how far the knee comes forward on its way up over the pad, degrees
def twisted(u):      # the top of the row going wrong
    global TWIST
    TWIST=u
    try: return row(1.)
    finally: TWIST=0.
def rounded(u):      # the bottom of the deadlift going wrong
    global ROUND
    ROUND=u
    try: return pose('rdl',mixF('rdl',1))
    finally: ROUND=0.
def slumped(u):      # standing ready: shoulders hanging forward (0), then drawn back and down (1), a touch past how he stands
    global SLUMP
    if 'off' not in _R: pose('rdl',mixF('rdl',40))
    SLUMP=1.-1.1*u
    try: return pose('rdl',mixF('rdl',40))
    finally: SLUMP=0.
STRAY=(12,22.)      # where on the way down (step), and how far (cm)
def strayed(u):      # half way down, the weights drifting away from his legs
    global DRIFT
    if 'off' not in _R: pose('rdl',mixF('rdl',40))
    DRIFT=STRAY[1]*u
    try: return pose('rdl',mixF('rdl',STRAY[0]))
    finally: DRIFT=0.
def toohigh(u):      # the top of the bridge going wrong
    global TOOHIGH
    TOOHIGH=u
    try: return bridge(1.)
    finally: TOOHIGH=0.
MOVES={'sarow':row,'rowon':row_on,'rowfoot':row_foot,'twisted':twisted,'bridge':bridge,'bridgesit':bridge_sit,'bridgefeet':bridge_feet,'bridgelift':bridge_lift,'bridgetowel':bridge_towel,'toohigh':toohigh,'couch':couch,'couchtuck':couch_tuck,'lowered':lowered,'couchhold':couch_hold,'couchin':couchin,'couchup':couchup,'couchstand':couch_stand,'rounded':rounded,'slumped':slumped,'strayed':strayed,'arched':arched}
exec(open(S+'t/press.py').read())
MOVES.update({'gb':gb,'gbhigh':gb_high,'gbsit':gb_sit,'gbarms':gb_arms,'gbfeet':gb_feet,'gbfar':gb_far,'gbwalk':gb_walk})
