# slbridge.py: the single-leg glute bridge. Read at the end of moves.py, after birddog.py (bd_flat, the hand flat on the mat), deadbug.py (easy_hand, a back lying on the mat) and press.py (arm_ik). Every name of its own starts with sb.
# On his back, head toward -x, feet toward +x. The right leg, the near one from the side, does the lifting; the left knee is drawn up toward his chest and stays there. His body is the plain bridge's (bridge_lie), with the foot nearer his hips.
SB_LOW=low      # kept for measure.py, where an earlier exercise's part uses the name for a number
SB_SHIN=6.      # how far his shin leans at the top, the foot a little beyond the knee, degrees: the plain bridge's is 14, which leaves the foot further from his hips
SB_Z=8.5      # the foot on the floor, from the middle, cm: just inside its own hip joint, since it carries him alone
SB_FAR=24.      # how much further off his feet are as he sits and lies down, against the plain bridge's place, cm
SB_LEG=(199.,103.,84.)      # the drawn-up leg as he lies: the lean of its thigh (180 straight up, more is toward his chest), shin and foot, degrees
SB_HANG=.5      # as his hips rise, how much of their tilt that shin leaves behind
SB_IN=3.      # and how far that knee comes in toward the middle of his chest, degrees
SB_PALM,SB_YAW=27.,8.      # each wrist from the middle, cm; how far his fingers point out, degrees
SB_MAT=('mat',-118,104,46)
_SB={}
sb_e=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
sb_copy=lambda D:{k:v.copy() for k,v in D.items()}
SB_CHIN=20.      # his chin drawn in as he lies, so that he looks at the ceiling and not behind him, degrees; gone by the top
def sb_lie(th,hd):      # the bridge's trunk with that chin
    D,P=bridge_lie(th,hd); g=SB_CHIN*(1-max(0.,min(1.,(th+11.3)/46.7))); D['neck03']=rz(-.5*g)@D['neck03']; D['head']=rz(-g)@D['head']; return D,fk(D,P[IDX['root']])
def sb_ends():      # how he lies, how high he goes (shoulder, hip and knee in one line, seen from his side) and where that puts his foot; how his head lies at the bottom, on the way and at the top: worked out once
    if 'up' in _SB: return
    if 'up' not in _B: bridge_ends()
    y=FL+AY+SEG2['.R']*np.cos(np.radians(SB_SHIN))
    def knee(m): D,P=bridge_lie(m); h=P[IDX['upperleg01.R']]; d=h-P[IDX['upperarm01.R']]; d[2]=0; return h+unit(d)*SEG['.R']
    dn=_B['down']; up=halve(10,45,14,lambda m:knee(m)[1]>=y); nod=lambda th:halve(-40,40,12,lambda m:low(*sb_lie(th,m),('head',))<FL-.3)
    _SB.update(down=dn,ax=knee(up)[0]+SEG2['.R']*np.sin(np.radians(SB_SHIN)),far=_B['ax']+SB_FAR,nod=[nod(dn+f*(up-dn)) for f in(0.,.25,.5,.75,1.)],up=up); print('LOG single-leg bridge: lies at',round(dn,1),'up to',round(up,1),'foot at',round(float(_SB['ax']),1),'far',round(float(_SB['far']),1),'head',np.round(_SB['nod'],1))
def sb_nod(u):      # smooth through the five places
    n=_SB['nod']; return float(sum(n[i]*np.prod([(u*4-j)/(i-j) for j in range(5) if j!=i]) for i in range(5)))
def sb_trunk(u,arch=0.):      # his trunk alone; arch: pushed past the straight line, the lower back hollow, the ribs flared
    global TOOHIGH,HIGH
    sb_ends(); was,HIGH,TOOHIGH=HIGH,SB_HIGH,arch
    try:
        th=_SB['down']+u*(_SB['up']-_SB['down'])
        if arch and 'hdhigh' not in _SB: TOOHIGH=1.; _SB['hdhigh']=halve(-60,40,12,lambda m:low(*sb_lie(_SB['up'],m),('head',))<FL-.3); TOOHIGH=arch
        return sb_lie(th,sb_nod(u)+(arch*(_SB['hdhigh']-_SB['nod'][-1]) if arch else 0.))
    finally: TOOHIGH,HIGH=0.,was
SB_HIGH=(-40.,-3.,17.)      # the mistake at its worst, for the bridge's HIGH: the pelvis tipped three times as far, so that the hollow of his lower back shows, degrees
SB_LEGB=('upperleg01','upperleg02','lowerleg01','lowerleg02','foot')
def sb_drawn(D,P,s,k,lift=0.):      # that leg from where it stands (0) to drawn up (1), kept as his pelvis and chest carry it
    if k<=0: return P
    if 'leg' not in _SB:
        E,_=sb_trunk(0.); sg=1.; _SB['leg']={}
        for q,sg in(('.R',1.),('.L',-1.)):
            c=q[1]; R=stand(); turn(R,['pelvis'],E['root']@stand()['pelvis'].T); M=rx(-sg*SB_IN)
            for n,a in zip(('femur','tibia','foot'),SB_LEG): turn(R,[n+c],M@rz(a))
            Q=rotations(R,None); _SB['leg'].update({b+q:Q[b+q].copy() for b in SB_LEGB})
        _SB['pel'],_SB['chest']=E['root'].copy(),E['spine01'].copy()
    M=slerp(D['root']@_SB['pel'].T,D['spine01']@_SB['chest'].T,.5)
    for b in SB_LEGB: D[b+s]=slerp(D[b+s],(M if b.startswith('upper') else slerp(M,np.eye(3),SB_HANG))@_SB['leg'][b+s],k)      # the shin follows only half as much: it hangs easy from a knee that stays
    return fk(D,P[IDX['root']])
def sb_stand(D,P,s,x,lift=0.):      # that foot flat on the mat
    leg_to(D,P,s,np.array([x,FL+AY+lift,SB_Z*(1. if s=='.R' else -1.)])); foot_flat(D,s,-2); return fk(D,P[IDX['root']])
def sb_hand(s):      # his hand flat on the mat, and how high its wrist is
    G_,W0,y=bd_flat(s); return G_,ry(-SB_YAW if s=='.R' else SB_YAW)@W0,y
def sb_arms(D,P):      # both arms on the mat by his sides: the hands stay where they were laid, whatever his shoulders do; each elbow turned until the arm just rests
    if ('palm','.R') not in _SB:
        P0=sb_trunk(0.)[1]
        for s,sg in(('.R',1.),('.L',-1.)): A=P0[IDX['upperarm01'+s]]; y,z=FL+sb_hand(s)[2]+.1,sg*SB_PALM; _SB['palm',s]=np.array([A[0]+np.sqrt((long_arm(P0,s)-2.2)**2-(y-A[1])**2-(z-A[2])**2),y,z])
    for s,sg in(('.R',1.),('.L',-1.)):
        G_,W_,_=sb_hand(s); m=_SB.setdefault(('arm',s),np.where(part_of(s,'lowerarm01','lowerarm02','upperarm02'))[0]); keep={n+s:D[n+s].copy() for n in UPPER}; P0=P
        def at_(g):      # g: the elbow straight out (0) to straight down (90)
            D.update({n:v.copy() for n,v in keep.items()}); g=np.radians(g); P=arm_ik(D,P0,s,_SB['palm',s],np.array([0,-np.sin(g),sg*np.cos(g)]),.1)
            for n,M_ in G_.items(): D[n+s]=W_@M_
            settle(D,P,s); return fk(D,P[IDX['root']])
        P=at_(halve(-30,85,13,lambda g:quick(D,at_(g),m)[:,1].min()<FL-.4))
    return P
def sb_ahead(D,P):      # rolling down: both arms held out in front of him past the outsides of his knees, hands easy, touching nothing
    for s,sg in(('.R',1.),('.L',-1.)):
        A,k=P[IDX['upperarm01'+s]],P[IDX['lowerleg01'+s]]; d=unit(np.array([k[0],k[1]+3.,sg*(PALMZ+4.)])-A); W_=basis(unit(d*[1,.6,1]),(0,-1.,-.25*sg))@basis(HAND[s]['hd'],HAND[s]['pn']).T; P=arm_ik(D,P,s,A+d*(long_arm(P,s)-.6),np.array([0,-.7,.7*sg]),.1)
        for n,m in easy_hand(s).items(): D[n+s]=W_@m
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
def sb_done(D,P,flat): D['sb']=np.ones(1); D['bug']=np.array([float(flat)]); return D,P,[SB_MAT]      # flat: how much of him lies still on the mat, his skin settled on to it
def sb_at(u=0.,kR=0.,kL=1.,xR=0.,xL=0.,arch=0.,arms=True,liftR=0.):      # the whole pose. u: how high his hips are; k: how far each knee is drawn up; x: how much further than its place each foot is, 0 to 1
    D,P=sb_trunk(u,arch)
    for s,k,x,l in(('.R',kR,xR,liftR),('.L',kL,xL,0.)): P=sb_stand(D,P,s,_SB['ax']+x*(_SB['far']-_SB['ax']),l); P=sb_drawn(D,P,s,k)
    if arms: P=sb_arms(D,P)
    return sb_done(D,P,(1-min(1.,u/.3))**2)
def sblift(u): return sb_at(u)      # hips on the mat (0) to the straight line (1)
def sbother(u): return sb_at(u,kR=1.,kL=0.)      # the same on the other leg
def sbhigh(u): return sb_at(1.,arch=u)      # the mistake
def sbdraw(u): return sb_at(0.,kL=sb_e(u),xR=1.,xL=1.)      # both feet on the mat, far out (0); the far knee drawn up (1)
def sbslide(u): return sb_at(0.,xR=1.-sb_e(u),liftR=1.6*np.sin(np.pi*sb_e(u)))      # the other foot brought close (1, where sblift(0) starts)
def sbswap(u): return sb_at(0.,kL=1.-sb_e(u/.46),kR=sb_e((u-.54)/.46))      # hips down: that foot put down, the other knee drawn up (1, where sbother(0) starts)
def sb_seat(u):      # the body alone, sat (0) and rolled down on to his back (1): the bridge's, his feet nearer
    global FAR
    sb_ends(); was,FAR=FAR,SB_FAR
    try: D,P=sat_at(u)
    finally: FAR=was
    w=sb_e((u-.6)/.4)
    if w>0:      # his chin drawn in as his head comes down, so that he ends as he lies in every other part
        E=sb_trunk(0.)[0]
        for b in('neck01','neck02','neck03','head'): D[b]=slerp(D[b],E[b],w)
        P=fk(D,P[IDX['root']])
    return D,P
def sbsit(u):
    D,P=sb_seat(u)
    for s in('.R','.L'): P=sb_stand(D,P,s,_SB['far'])
    P=sb_ahead(D,P); return sb_done(D,P,0. if u<1 else 1.)
def sbarms(u):      # lying: his arms let down to the mat beside him
    if 'laid' not in _SB:
        D0,P0=sb_seat(1.)
        for s in('.R','.L'): P0=sb_stand(D0,P0,s,_SB['far'])
        D1,D2=sb_copy(D0),sb_copy(D0); _SB['laid']=(D1,sb_ahead(D1,P0),D2,sb_arms(D2,P0))
    D1,P1,D2,P2=_SB['laid']; t=sb_e(u); D=sb_copy(D1 if u<1 else D2); P=(P1 if u<1 else P2).copy()
    if 0<u<1:
        for s,sg in(('.R',1.),('.L',-1.)):
            for n in UPPER: D[n+s]=slerp(D1[n+s],D2[n+s],t)
            P=fk(D,P[IDX['root']]); a,e,b=(P[IDX[x+s]] for x in('upperarm01','lowerarm01','wrist')); w=lambda Q:Q[IDX['wrist'+s]]; arm_to(D,P,s,w(P1)+(w(P2)-w(P1))*t+np.sin(np.pi*t)*np.array([0,0,2.5*sg]),pole=e-(a+b)/2); P=fk(D,P[IDX['root']]); settle(D,P,s); P=fk(D,P[IDX['root']])
    return sb_done(D,P,1.)
SB_ALL=('sblift','sbother','sbhigh','sbdraw','sbslide','sbswap','sbsit','sbarms')
MOVES.update({n:globals()[n] for n in SB_ALL})
SB_DIMPLE=(2.,3.,7.,11.,45)      # as the lying hamstring stretch's: beside a hip whose knee is drawn up the skin folds to a dimple, drawn smooth here
_sb_df=deform
def deform(D,P):
    X=_sb_df(D,P)
    if 'sb' not in D: return X
    if D['bug'][0]<=0: X=su_fingers(D,P,X)
    f,u,o,r,n=SB_DIMPLE
    for s,sg in(('.R',1.),('.L',-1.)):
        t=D['upperleg02'+s]@np.array([0,-1.,0]); g=sb_e((float(t@(D['root']@np.array([1.,0,0])))+.1)/.8)      # how far that thigh is folded up in front of him
        if g<=0: continue
        if ('dim',s) not in _SB: q=np.clip(1.5-1.5*np.linalg.norm(RESTB-HEADS[IDX['upperleg01'+s]]-[f,u,o*sg],axis=1)/r,0,1); _SB['dim',s]=(q*q*(3-2*q))[:,None]
        for _ in range(n): d=.6*g*_SB['dim',s]*(nbr(X)-X); X=X+d; X=X-.55*g*_SB['dim',s]*(nbr(X)-X)
    return X
def sb_swell(o,D,P,key):      # the lifting leg's glute as it shortens, by the step-up's rule and line, against the middle of the lift
    s='.L' if SET[key][2]['side']<0 else '.R'; sg=1. if s=='.R' else -1.
    def lens(D,P): H=P[IDX['upperleg01'+s]]; return np.linalg.norm(H+D['root']@np.array([-10.,6,-7*sg])-(H+D['upperleg02'+s]@np.array([-2,-10,3.*sg])))
    if ('len',s) not in _SB: a=dict(kR=0.,kL=1.) if s=='.R' else dict(kR=1.,kL=0.); _SB['len',s]=(lens(*sb_at(0.,**a)[:2])+lens(*sb_at(1.,**a)[:2]))/2
    l=lens(D,P)/_SB['len',s]; w=mask(['gmax'],SET[key][2]['side']); g=w*3*(l**-.5-1)*2.2
    for _ in range(40): g=.35*g+.65*nbf(g); w=.35*w+.65*nbf(w)
    b=np.clip(bulk(SET[key][1][0],SET[key][2]['side']),0,1); push=np.clip(g/np.maximum(w,1e-3),-.8,.8)*b*b*(3-2*b); attr(o,'push',push); print('LOG single-leg bridge glute, length against the middle of the lift',round(float(l),2),'thicker by cm',push.min().round(2),push.max().round(2))
def sb_spots(D,P):      # places the lesson points at, R the near side: shoulders, hips, knees, ankles, wrists; each heel, ball and toe on the sole; the top of each knee and foot; the near buttock and the small of his back on the skin; the floor under his hips and under his foot
    X=POSED['X']; r={}; near=lambda v:X[np.argmin(((RESTB-v)**2).sum(1))]
    for s,sg in(('R',1.),('L',-1.)):
        q='.'+s; A_=P[IDX['foot'+q]]; F=D['foot'+q]; at=lambda x,y:A_+F@np.array([x,y,0.]); K=P[IDX['lowerleg01'+q]]
        r.update({'sbsho'+s:P[IDX['upperarm01'+q]],'sbhip'+s:P[IDX['upperleg01'+q]],'sbknee'+s:K,'sbank'+s:A_,'sbheel'+s:at(-5.5,-AY),'sbball'+s:at(12.4,-AY),'sbtoe'+s:at(19.,-AY),'sbinst'+s:at(8.,1.),'sbwri'+s:P[IDX['wrist'+q]],'sbtip'+s:P[IDX['finger3-3'+q]],'sbcap'+s:near(HEADS[IDX['lowerleg01'+q]]+np.array([6.,2.,0])),'sbseat'+s:near(HEADS[IDX['upperleg01'+q]]+np.array([-11.,-2.,4.*sg])),'sbfront'+s:near(HEADS[IDX['upperleg01'+q]]+np.array([9.,6.,1.*sg]))})
    h=P[IDX['upperleg01.R']]; a=P[IDX['foot.R']]; big=np.argmax(WB,1); low_=X[np.isin(big,[i for n,i in IDX.items() if n.startswith(('spine04','spine03'))])]; r['sbsmall']=low_[np.argmin(low_[:,1]+.1*np.abs(low_[:,2]))]
    for n,b in(('sblS','upperarm01.R'),('sblH','upperleg01.R'),('sblK','lowerleg01.R')): r[n]=P[IDX[b]]*[1,1,0]+[0,0,h[2]]      # the line through him, straight away from us: all three as far out as his hip
    r['sbbelly']=near(HEADS[IDX['spine04']]+np.array([14.,3.,5.]))
    r.update(sbundr=np.array([h[0],FL,h[2]]),sbmid=(P[IDX['upperleg01.R']]+P[IDX['upperleg01.L']])/2,sbfoot=np.array([a[0]+6,FL,a[2]]),sbnear=np.array([-118,FL,46.]),sbnearF=np.array([104,FL,46.]),sbhead=P[IDX['head']]); return r
