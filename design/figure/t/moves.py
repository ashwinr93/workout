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
def lying(th,hd): up=max(0,min(1,(th+3)/35)); tx=90+.92*th+7*(1-up)+HIGH[2]*TOOHIGH; return 90+th+HIGH[0]*TOOHIGH,90+th+HIGH[1]*TOOHIGH,tx,90+.3*th+.75*hd+4*(1-up),90+hd,up
BACK=('spine03','spine02','spine01'); SEATED=('pelvis.L','pelvis.R','root','spine05','upperleg01.L','upperleg01.R')
def bridge_lie(th,hd=0.):
    D=trunk_at(*lying(th,hd)); P=fk(D,np.zeros(3)); return D,P+np.array([-P[IDX['spine01']][0]-42,FL-1.1-low(D,P,BACK),0])
def feet_at(D,P,xs,lift=(0,0)):      # both feet flat on the floor, hip-width apart
    for s,sg,x,y in(('.R',1,xs[0],lift[0]),('.L',-1,xs[1],lift[1])): leg_to(D,P,s,np.array([x,FL+AY+y,sg*11.5])); foot_flat(D,s)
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
    _B['hddown'],_B['hdup']=nod(_B['down']),nod(_B['up']); TOOHIGH=1.; _B['hdhigh']=nod(_B['up']); TOOHIGH=want; print('LOG bridge',{a:round(float(b),1) for a,b in _B.items()})
def bridge_at(u):      # the body alone, 0 lying, 1 up
    if 'up' not in _B: bridge_ends()
    D,P=bridge_lie(_B['down']+u*(_B['up']-_B['down']),_B['hddown']+u*(_B['hdup']-_B['hddown'])+TOOHIGH*(_B['hdhigh']-_B['hdup'])); return D,feet_at(D,P,(_B['ax'],)*2)
BDB=5.2; SINK=1.; LOW=4.     # a lighter dumbbell than the deadlift's; how far it presses into him; and how far above his hip joints it lies when nothing pushes it higher, cm
def weight_frame(D): return np.stack([D['root']@np.array([0,-1.,0]),D['root']@np.array([1.,0,0]),np.array([0,0,1.])],1)      # towards his feet, out from his hips, across him
def come_down(near,hi):      # the lowest place a thing can come down to from hi before near() says it has touched (points only know their own distance, so it is walked down, never jumped)
    for d in(1.,.2,.04):
        while hi>0 and not near(hi-d): hi-=d
    return hi
def laid(D,P,on=0.):      # the weight across the front of his hips, as near the fold as his thighs let it; on: what is under it (a towel), cm
    F_=weight_frame(D); o=(P[IDX['upperleg01.L']]+P[IDX['upperleg01.R']])/2; o[2]=0; X=(deform(D,P)-o)@F_; z=np.abs(X[:,2]); big=np.argmax(WB,1); r=BDB*1.06
    def skin_(*b): return X[(z<L_DB/2)&(z>L_DB/2-6.4)&np.isin(big,[i for n,i in IDX.items() if n.startswith(b)])]
    belly,thighs=skin_('root','spine','pelvis'),skin_('upperleg')
    def rest(Y,t): d=np.abs(Y[:,0]+t); return float((Y[:,1]+np.minimum(r*.866,(r-d)*1.732))[d<r].max(initial=-99))-SINK      # how far out its two heads come to rest on this skin, a flat side down
    t=next(t for t in np.arange(LOW,22,.05) if rest(thighs,t)-1.<=rest(belly,t)); _B['t']=t; return('db',o+F_@np.array([-t,rest(belly,t)+on,0]),F_[:,2],F_[:,1],BDB)
GRASP=(62.,18.)      # where his palm sits round the weight (0 straight over it, 90 on the side towards his head), and how far his fingers turn in, degrees
def grasp(s):      # one hand closed on its end of the weight, in the weight's own frame, worked out once: the palm brought down on it, then each finger joint bent until it touches
    if s in _B: return _B[s]
    sg=1. if s=='.R' else -1.; f,y=np.radians(GRASP); er=np.array([-np.sin(f),np.cos(f),0]); z=np.array([0,0,sg]); H=HAND[s]; D=rotations(stand(),None); set_hand(D,s,np.cos(y)*np.array([np.cos(f),np.sin(f),0])-np.sin(y)*z,-er); curlset(D,s,0,0,0)
    own=WB[:,[i for n,i in IDX.items() if n.endswith(s) and n.startswith(('wrist','meta','finger'))]].sum(1)>.9; big=np.argmax(WB,1); w=IDX['wrist'+s]; W_=D['wrist'+s]; ax=np.cross(H['hd'],H['pn'])
    def depth(wr,*b): P=fk(D,np.zeros(3)); m=own&np.isin(big,[IDX[n+s] for n in b]); return db_depth(skin(D,P,RESTB[m],WB[m])-P[w]+wr,np.zeros(3),np.array([0,0,1.]),np.array([0,1.,0]),BDB).min()
    to=z*(L_DB/2-4.2)-W_@H['hd']*H['len']*.86; wr=to+er*come_down(lambda d:depth(to+er*d,'wrist',*[f'metacarpal{i}' for i in range(1,5)])<-.25,18.)
    A_={}
    def bend(i,a):
        for k in range(3): D[f'finger{i}-{k+1}{s}']=W_@about(ax,sum(a[:k+1]))
    for i,by in((3,None),(4,3),(2,3),(5,4)):      # a finger past the end of the weight closes only a little further than the one beside it
        a=[0.,0.,0.]
        for j,most in enumerate((70,95,55)):
            most=most if by is None else min(most,A_[by][j]+12)
            while a[j]+3<=most:
                a[j]+=3; bend(i,a)
                if depth(wr,*[f'finger{i}-{k}' for k in(1,2,3)])<-.2: a[j]-=3; bend(i,a); break
        A_[i]=a
    print('LOG grasp',s,A_)
    _B[s]=({n:D[n+s] for n in['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING},wr); return _B[s]
def held(D,P,db,down=4.6):      # both hands on the weight, his elbows resting on the floor when they reach it, a little out from his sides
    F_=weight_frame(D)
    for s,sg in(('.R',1.),('.L',-1.)):
        G_,wr=grasp(s); wr=db[1]+F_@wr
        for n,M_ in G_.items(): D[n+s]=F_@M_
        for _ in range(3):
            H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); l1,l2=np.linalg.norm(E_-H),np.linalg.norm(A-E_); L=np.linalg.norm(wr-H); n=(wr-H)/L; c=(l1*l1+L*L-l2*l2)/(2*l1*L); r=l1*np.sqrt(max(0,1-c*c)); e1=unit(np.array([0,-1.,0])+n[1]*n); e2=unit(np.cross(n,e1)); e2=e2*np.sign(e2[2]*sg); q=np.clip((FL+down-(H+n*l1*c)[1])/min(-1e-3,r*e1[1]),.1,.94)
            arm_to(D,P,s,wr,pole=q*e1+np.sqrt(1-q*q)*e2); P=fk(D,P[IDX['root']])
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
MAT=('mat',-112,108)
def bridge(u): D,P=bridge_at(u); db=laid(D,P); return D,held(D,P,db),[db,MAT]
SIT=(34.,27.,17.,4.,-14.); LONG,FAR=47.,20.      # sat on the mat: how far each part leans back (pelvis, lower back, chest, neck, head); and how much further off than for the lift his feet are, sat and then lying
def bridge_sit(u):      # sat with the weight across his hips (0), then rolled down on to his back, lowest part first (1)
    if 'up' not in _B: bridge_ends()
    ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x))); th,hd=_B['down'],_B['hddown']; end=lying(th,hd); a=[p+(q-p)*ez((u-w)/(1-w-v)) for p,q,w,v in zip(SIT,end,(0,.06,.14,.2,.2),(.2,.12,.03,0,0))]
    D1,P1=bridge_lie(th,hd); D=trunk_at(*a,end[5]); P=fk(D,np.zeros(3)); h='upperleg01.R'; x=P1[IDX[h]][0]+9.5*np.radians(end[0]-a[0])
    P=P+np.array([x-P[IDX[h]][0],FL-1.1-low(D,P,BACK+SEATED+('spine04','head')),0]); g=[ez((u-w)/.5) for w in(.24,.42)]
    for _ in range(3): P=feet_at(D,P,[_B['ax']+LONG+(FAR-LONG)*q for q in g],[3*np.sin(np.pi*q) for q in g]); P=P+np.array([0,FL-1.1-low(D,P,BACK+SEATED+('spine04','head')),0])      # his thighs settle on the mat too
    P=feet_at(D,P,[_B['ax']+LONG+(FAR-LONG)*q for q in g],[3*np.sin(np.pi*q) for q in g]); db=laid(D,P); return D,held(D,P,db),[db,MAT]
THICK=1.9      # a towel folded in three, cm
def towel(D,P,db):      # laid over his hips where the weight goes, following his skin
    X=deform(D,P); F_=weight_frame(D); own=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n in('root','pelvis') or n.startswith(('spine','pelvis','upperleg'))]); T_=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if own[q].all()]); c=db[1]; nx,nz=29,41; gx,gz=np.linspace(-8.5,5.,nx),np.linspace(-17.,17.,nz); h=np.full((nx,nz),np.nan)
    for i,x in enumerate(gx):
        for j,z in enumerate(gz):
            hit=T_.ray_cast(Vector(c+F_@np.array([x,12.,z])),Vector(F_@np.array([0,-1.,0])),40)[0]
            if hit is not None: h[i,j]=(np.array(hit)-c)@F_[:,1]
    h=np.where(np.isnan(h),np.nanmin(h),h); h=np.maximum(h,h.max()-7.)
    for _ in range(6): q=np.pad(h,1,mode='edge'); h=np.maximum(h,(q[2:,1:-1]+q[:-2,1:-1]+q[1:-1,2:]+q[1:-1,:-2])/4)      # cloth bridges the hollows
    under=np.interp(np.abs(gz),(3.8,6.2),(-1.5,-BDB*.918)); near=np.abs(gx)<3; lay=max(0.,(h[near]+THICK-under).max()-.5); h=np.minimum(h,under+lay+.3-THICK)      # how far it lifts the weight, whose ends and bar press into it
    out=[]; n=nx*nz
    for k in range(3):
        a,b=np.minimum(1,(1-np.abs(np.linspace(-1,1,nx)))*8),np.minimum(1,(1-np.abs(np.linspace(-1,1,nz)))*14); e=np.sqrt(1-(1-np.minimum.outer(a,b))**2)*THICK/6; mid=h+THICK*(k+.5)/3; V=np.concatenate([np.stack([np.repeat(gx,nz),(mid+s_*e).ravel(),np.tile(gz,nx)],1) for s_ in(1,-1)])@F_.T+c      # each layer rounds off at its edges
        q=np.array([[i*nz+j,i*nz+j+1,(i+1)*nz+j+1,(i+1)*nz+j] for i in range(nx-1) for j in range(nz-1)]); out.append((V,np.concatenate([q,q[:,::-1]+n]).tolist()))
    return('towel',out),lay
def bridge_lift(u,cloth=False):      # lying, feet still out: the weight held up off his hips (1) and put back (0), with a folded towel under it or without
    if 'far' not in _B: _B['far']=bridge_sit(1)
    D,P,pr=_B['far']; D={k:v.copy() for k,v in D.items()}; db=laid(D,P); t,lay=towel(D,P,db) if cloth else(None,0.); up=lay+(9-lay)*u; db=(db[0],db[1]+weight_frame(D)[:,1]*up)+db[2:]; return D,held(D,P,db),[db,MAT]+([t] if cloth else [])
def bridge_towel(u): return bridge_lift(u,True)
def bridge_feet(u):      # lying: his feet walked in towards his hips, one after the other
    D,P=bridge_at(0); ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x))); g=[ez(u/.52),ez((u-.48)/.52)]
    P=feet_at(D,P,[_B['ax']+FAR*(1-q) for q in g],[2.5*np.sin(np.pi*q) for q in g]); db=laid(D,P); return D,held(D,P,db),[db,MAT]
SEAT,PADH=43.,5.
CHAIR=(-2.,-46.,80.)      # to hold on to while getting in: ahead of the front ankle, out to his left, height of its top rail
ARCH=0.      # 1: the lower back arched, the pelvis tipped forward: the mistake to show
def couch(u):
    lean,ext=-(34-31*u),-(1+11*u); R=stand(); turn(R,['pelvis'],rz(.45*lean+7*u-30*ARCH)); turn(R,['lumbar'],rz(.75*lean+3*u-9*ARCH)); turn(R,['thorax']+ARM('R')+ARM('L'),rz(lean+12*ARCH)); turn(R,['neck'],rz(.6*lean)); turn(R,['head'],rz(.35*lean))
    turn(R,['femurR'],rz(ext)); turn(R,['tibiaR'],rz(-152)); turn(R,['footR'],rz(-181)); turn(R,['femurL'],rz(88)); turn(R,['tibiaL'],rz(0)); D=rotations(R,None); P=fk(D,np.zeros(3)); kn=P[IDX['lowerleg01.R']]
    P=P+np.array([0,FL+PADH+5.6,kn[2]])-kn; X=deform(D,P); q=(np.abs(X[:,0]-P[IDX['lowerleg01.R']][0])<14)&(np.linalg.norm(X-P[IDX['lowerleg01.R']],axis=1)<14); P=P+np.array([0,FL+PADH-.8-X[q][:,1].min(),0])
    leg_to(D,P,'.L',np.array([_B.get('front',43.),FL+AY,-11.])); foot_flat(D,'.L',6); P=fk(D,P[IDX['root']])
    k=P[IDX['lowerleg01.L']]; h=P[IDX['upperleg01.L']]; t=unit(k-h)
    for s,q,z in(('.L',.80,-2.5),('.R',.62,3.5)):      # both hands flat on the front thigh
        c=h+q*(k-h)+np.array([0,8.2,z]); H=HAND[s]; hd=unit(t+np.array([0,0,-.35 if s=='.R' else .25])); set_hand(D,s,hd,(0,-1,0)); wr=c-D['wrist'+s]@(H['hd']*H['len']*.9); P=hand_on(D,P,s,wr,hd,(0,-1,0),(-.5,-.2,1.2 if s=='.R' else -1.2),(6,16,10,4,4))
    a=P[IDX['foot.R']]; X=deform(D,P); w=WB[:,IDX['foot.R']]>.6; sh=X[(np.argmax(WB,1)==IDX['lowerleg01.R'])|(np.argmax(WB,1)==IDX['lowerleg02.R'])]; seat=float(X[w][:,1].min()+.5); fr=float(sh[np.abs(sh[:,1]-seat+3)<3][:,0].min()+.5); print('LOG couch seat',round(seat-FL,1),'front',round(fr,1),'knee',P[IDX['lowerleg01.L']].round(1),'ankle',P[IDX['foot.L']].round(1)); return D,P,[('couch',fr,seat),('cushion',P[IDX['lowerleg01.R']][0],P[IDX['lowerleg01.R']][2]),('chair',P[IDX['foot.L']][0]+CHAIR[0],CHAIR[1],FL+CHAIR[2])]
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
    return X+mv
_I={}; GRIP=[.60,(74,14,8,40,2)]; SWAY=-8.; TIP={'spine05':1.,'spine04':2.,'spine03':4.,'spine02':6.,'spine01':6.,'neck01':4.,'neck02':2.}      # on one leg his weight goes over the standing foot and a little towards the chair: cm, degrees
def lean_(k): a=np.radians(TIP.get(k,0)); return np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]])
def couchin(u):      # getting into the stretch: stood with one foot up behind (0), that knee lowered onto the cushion (.55), the other foot stepped forward (1, where couch(0) starts)
    if not _I: _I['E']=couch(0)
    D1,P1,pr=_I['E']; ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x))); a,b=ez(u/.55),ez((u-.55)/.25); D={k:v.copy() for k,v in D1.items()}; rt=IDX['root']
    N=rotations(stand(),None); trunk_=['root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head','pelvis.L','pelvis.R']
    for k in trunk_: D[k]=slerp(lean_(k)@rz(-6 if k in trunk_[3:6] else 0)@N[k],D1[k],a)
    arms=[k for k in D if k.endswith(('.L','.R')) and k.startswith(('clavicle','shoulder','upperarm','lowerarm','wrist','meta','finger'))]
    for k in arms: D[k]=D[ 'spine01']@N[k]
    for k in arms:      # the free arm hangs clear of his thigh
        if k.endswith('.R') and k.startswith(('upperarm','lowerarm','wrist','meta','finger')): D[k]=np.array([[1,0,0],[0,.985,.174],[0,-.174,.985]])@D[k]
    aR,aL=P1[IDX['foot.R']],P1[IDX['foot.L']]; x0=aL[0]-19.; hip=lambda P,s:P[IDX['upperleg01'+s]]; h1=(hip(P1,'.L')+hip(P1,'.R'))/2; h0=np.array([x0-9,aL[1]+np.sqrt((.985*(SEG['.L']+SEG2['.L']))**2-81-9),SWAY])
    h=(1-a)*h0+a*h1; P=fk(D,P1[rt]); P=fk(D,P1[rt]+h-(hip(P,'.L')+hip(P,'.R'))/2); fl=aL.copy(); fl[0]=x0+19*b; fl[1]+=5*np.sin(np.pi*b)
    leg_to(D,P,'.R',aR+np.array([0,1.1*(1-a)+.9*np.sin(np.pi*a),0])); leg_to(D,P,'.L',fl); P=fk(D,P[rt]); w=ez((u-.36)/.28)
    wL=ez((u-.78)/.22); r_=pr[2]; rail=np.array([x0+13.,r_[3]+1.6,r_[2]])      # the left hand holds the chair until the front foot has stepped forward (.8)
    HL=dict(hd=unit(np.array([.25,-.12,-1.])),pn=np.array([0,-1.,0]))
    def hold(D,P): H=HAND['.L']; set_hand(D,'.L',HL['hd'],HL['pn']); wr=rail-D['wrist.L']@(H['hd']*H['len']*GRIP[0])+np.array([0,1.4,0]); _I['want']=wr; return hand_on(D,P,'.L',wr,HL['hd'],HL['pn'],(-.8,-.5,-.6),GRIP[1])
    HB=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.endswith('.L') and n.startswith(('meta','wrist'))])      # the palm rests on the rail, the fingers close over the far side
    for _ in range(3):      # settled onto the rail: neither floating nor sunk in
        P=hold(D,P); q=deform(D,P)[HB]; q=q[(np.abs(q[:,2]-r_[2])<1.7)&(np.abs(q[:,0]-r_[1])<21)]
        if len(q): rail[1]-=q[:,1].min()-r_[3]+.3
    P=hold(D,P); _I['miss']=float(np.linalg.norm(P[IDX['wrist.L']]-_I['want']))      # over 1 cm: the rail is out of his reach
    if max(w,wL)>0:      # the hands come to the front thigh, the right on the way down
        Q={k:v.copy() for k,v in D.items()}; P2=P.copy(); k=P[IDX['lowerleg01.L']]; h_=hip(P,'.L'); t=unit(k-h_); up=unit(np.cross(np.array([0,0,1.]),t)); up=up if up[1]>0 else -up
        for s,q,z in(('.L',.80,-2.5),('.R',.62,3.5)):
            c=h_+q*(k-h_)+up*8.2+np.array([0,0,z]); H=HAND[s]; hd=unit(t+np.array([0,0,-.35 if s=='.R' else .25])); set_hand(Q,s,hd,-up); wr=c-Q['wrist'+s]@(H['hd']*H['len']*.9); P2=hand_on(Q,P2,s,wr,hd,-up,(-.5,-.2,1.2 if s=='.R' else -1.2),(6,16,10,4,4))
        W0,W1=[{s:q[IDX['wrist'+s]].copy() for s in('.L','.R')} for q in(P,P2)]
        for n in arms: D[n]=slerp(D[n],Q[n],w if n.endswith('.R') else wL)
        P=fk(D,P[rt]); g=max(np.sin(np.pi*w),np.sin(np.pi*wL))      # each hand swings round in front, not across the body
        if g>.01:
            for s,z,w_ in[q for q in(('.L',-1,wL),('.R',1,w)) if q[2]>0]: arm_to(D,P,s,W0[s]+(W1[s]-W0[s])*w_+np.sin(np.pi*w_)*np.array([9.,7.,(16 if z>0 else 3)*z]),pole=np.array([-.5,-.2,1.2*z])); P=fk(D,P[rt])
    return D,P,pr
_U={}
def couchup(u):      # before that: stood on both feet with a hand on the chair (0), the back foot lifted, heel towards the seat of his trousers, and laid on the sofa, top of the foot down (1, where couchin(0) starts)
    if not _U: _U['E']=couchin(0); couchup(0)
    D1,P1,pr=_U['E']; ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x))); rt=IDX['root']; N=rotations(stand(),None); D={k:v.copy() for k,v in D1.items()}; t=ez(u); foot=P1[IDX['foot.L']]
    for k in('root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head','pelvis.L','pelvis.R'): D[k]=slerp(lean_(k)@N[k],D1[k],t)
    hip=lambda P,s:P[IDX['upperleg01'+s]]; h1=(hip(P1,'.L')+hip(P1,'.R'))/2; h0=np.array([foot[0]-3.,foot[1]+.985*(SEG['.L']+SEG2['.L']),-5.])
    P=fk(D,P1[rt]); P=fk(D,P1[rt]+(1-t)*h0+t*h1-(hip(P,'.L')+hip(P,'.R'))/2)
    # the back leg: thigh and shin turn from standing to where they end, by way of a knee lifted forward and folded, so the toes pass over the edge of the seat
    b,c=np.sin(np.pi*min(1,max(0,u))**.62)**1.5,np.sin(np.pi*min(1,max(0,u)))**1.5; k_=ez((u-.06)/.76); f_=ez((u-.45)/.5)
    for n in('upperleg01.R','upperleg02.R'): D[n]=rz(LIFT[0]*b)@slerp(N[n],D1[n],k_)
    for n in('lowerleg01.R','lowerleg02.R'): D[n]=rz(-LIFT[1]*c)@slerp(N[n],D1[n],k_)
    r0,r1=N['lowerleg02.R'].T@N['foot.R'],D1['lowerleg02.R'].T@D1['foot.R']; D['foot.R']=D['lowerleg02.R']@slerp(r0,r1,f_)
    leg_to(D,P,'.L',foot); P=fk(D,P[rt])
    g=1-ez(u/.3); n1=D['foot.R'].copy(); foot_flat(D,'.R'); D['foot.R']=slerp(n1,D['foot.R'],g)
    if not 'd' in _U: _U['d']=np.array([foot[0]-1,FL+AY,9.])-P[IDX['foot.R']] if u<=0 else np.zeros(3)
    leg_to(D,P,'.R',P[IDX['foot.R']]+g*_U['d']); P=fk(D,P[rt])
    X=deform(D,P); q=X[np.argmax(WB,1)==IDX['foot.R']]; e=ez(u/.12)*2+FL; cu=pr[1]; o_=q[(np.abs(q[:,0]-cu[1]-1)<17)]      # never into the floor or the cushion
    up=max(0,e-q[:,1].min(),FL+PADH+1.5-o_[:,1].min() if len(o_) and u>.1 else 0)
    if up>0: leg_to(D,P,'.R',P[IDX['foot.R']]+np.array([0,up,0])); P=fk(D,P[rt])
    w=P1[IDX['wrist.L']]; arm_to(D,P,'.L',w,pole=np.array([-.8,-.5,-.6])); W_=D1['wrist.L']      # the hand stays put on the chair
    for n in D:
        if n.endswith('.L') and n.startswith(('wrist','meta','finger')): D[n]=D1[n].copy()
    P=fk(D,P[rt]); settle(D,P,'.L'); return D,fk(D,P[rt]),pr
LIFT=(34.,30.)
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
def arched(u):      # the top of the stretch going wrong
    global ARCH
    ARCH=u
    try: return couch(1.)
    finally: ARCH=0.
def toohigh(u):      # the top of the bridge going wrong
    global TOOHIGH
    TOOHIGH=u
    try: return bridge(1.)
    finally: TOOHIGH=0.
MOVES={'bridge':bridge,'bridgesit':bridge_sit,'bridgefeet':bridge_feet,'bridgelift':bridge_lift,'bridgetowel':bridge_towel,'toohigh':toohigh,'couch':couch,'couchin':couchin,'couchup':couchup,'rounded':rounded,'slumped':slumped,'strayed':strayed,'arched':arched}
