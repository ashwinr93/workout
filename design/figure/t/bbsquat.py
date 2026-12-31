# bbsquat.py: the barbell back squat. Read at the end of moves.py. The legs are the squats' own (moves.py), the bar is barbell.py's, the rack is rack.py's. He faces +x, into the rack; his ankles stand at x 0 while he squats.
# The rep hangs from one number, u: 0 stood, 1 at the bottom. The bar lies in one place on his upper back, his arms and hands hold it there, and all of that is carried by his chest; his chest leans just so far that the bar's middle never leaves the line straight up from BBSQ_X.
BBSQ_X=4.4      # how far in front of his ankles the bar goes up and down: over the middle of his feet
BBSQ_ST,BBSQ_TO=19.,16.      # each ankle from the middle, about under his shoulder joints; toes turned out, degrees
BBSQ_R=17.5      # the plates' radius: smaller than the deadlift's, so that they hide less of him
BBSQ_SHELF=np.array([-6.1,12.6])      # where the bar's middle lies on his back, from the top of his chest's own bone (spine01): forward, up
BBSQ_HAND=40.      # the middle of each fist from the middle of the bar: a little wider than his shoulders
BBSQ_SHIN,BBSQ_THIGH,BBSQ_LEVEL=(6.,35.5),-2.4,.3      # how far his shins lean, stood and at the bottom; how far his thighs lean back stood; how far his hip joints are above his knee joints at the bottom
BBSQ_OPEN=dict(spine03=2.,spine02=8.,spine01=13.,neck01=15.,neck02=15.,neck03=15.,head=13.)      # his chest held open and his neck in line with it, at 40 degrees of lean
_BBSQ={}
bbsq_e=su_sez
def bbsq_trunk(le,back=1.,open_=1.):      # hips and back leaning le degrees as one; back: his shoulder blades squeezed together (0 to 1)
    R=stand(); turn(R,['pelvis','lumbar','thorax']+ARM('R')+ARM('L'),rz(-le)); turn(R,['neck'],rz(-.75*le)); turn(R,['head'],rz(-.45*le)); D=rotations(R,None)
    for b,v in BBSQ_OPEN.items(): D[b]=rz(v*le/40*open_)@D[b]
    D['bbsq']=np.array([back]); D['bbl']=np.ones(1); D['feet']=np.array([BBSQ_TO]); return D
def bbsq_shift(D,x,y,z=0.): P=fk(D,np.zeros(3)); m=(P[IDX['upperleg01.R']]+P[IDX['upperleg01.L']])/2; return fk(D,np.array([x,y,z])-m)      # the middle of his hip joints there
def bbsq_bar(D,P): return P[IDX['spine01']]+D['spine01']@np.array([*BBSQ_SHELF,0.])      # the bar's middle, on its shelf
BBSQ_IN=-18.      # his fingers point this far out from the middle, as his forearms do
BBSQ_SHUT={2:(79.6,26.7,22.8),3:(84.9,25.6,54.),4:(64.9,33.4,36.4),5:(46.5,24.5,46.5)}      # the bends of the fingers at that slant, fitted with bbl_near: each lies on the bar, no more than .1 cm in it
BBSQ_THUMB=(19.3,29.9,63.6,2.1,5.)      # and the thumb's, down over his first two fingers
def bbsq_grip(s,lean=0.):      # barbell.py's shut hand; at this lean the fingers are bent to lie on the bar as BBSQ_SHUT says
    global BBL_SHUT,BBL_THUMB
    if lean!=BBSQ_IN or ('grip',s,lean,0.) in _BBL: return bbl_grip(s,lean,0.)
    was=BBL_SHUT,BBL_THUMB; BBL_SHUT,BBL_THUMB=BBSQ_SHUT,BBSQ_THUMB
    try: return bbl_grip(s,lean,0.)
    finally: BBL_SHUT,BBL_THUMB=was
# ---- the hand on the bar with a bent arm: any lift whose elbows are under the bar (squat, bench press, overhead press)
BBSQ_WRIST=16.      # how far his wrist is bent back, degrees
def bbsq_arm(D,P,s,d1,d2,gird,blade):      # press.py's arm_set, with the shoulder blade turned back by blade degrees first
    sg=1. if s=='.R' else -1.; H,E_,W_=(HEADS[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); a,b=unit(E_-H),unit(W_-E_); n,m=np.cross(a,b),np.cross(d1,d2); R1,R2=frame_of(d1,m)@frame_of(a,n).T,frame_of(d2,m)@frame_of(b,n).T; T=D['spine01']; T=T@ry(-sg*blade); sw=aim(T,T@a,d1)
    D['clavicle'+s]=T.copy(); D['shoulder01'+s]=slerp(T,sw,gird); D['upperarm01'+s]=slerp(sw,R1,.5); D['upperarm02'+s]=R1; D['lowerarm01'+s]=R2.copy(); D['lowerarm02'+s]=R2.copy(); return fk(D,P[IDX['root']])
def bbsq_fist(D,P,s,c,z,pole,back=None,lean=0.,gird=.2,blade=0.,g=1.,up=None):      # one hand shut on a level bar whose middle is at c, z cm along it, the elbow towards pole. The palm turns round the bar to follow the forearm, so that the wrist is bent back by back degrees, whatever the arm does (up: give the hand's own turn instead, degrees back from fingers straight up). lean: how far his fingers point in towards the middle. g: 0 an open hand, 1 shut
    sg=1. if s=='.R' else -1.; back=BBSQ_WRIST if back is None else back; G_,wr=bbsq_grip(s,lean); a=0. if up is None else up; h=bbl_open(s,g,lean,0.) if g<1 else None
    l1,l2=(np.linalg.norm(HEADS[IDX[b+s]]-HEADS[IDX['lowerarm01'+s]]) for b in('upperarm01','wrist')); at=lambda a:np.array(c,float)+[0,0,sg*z]+su_frame(180.+a)@wr
    def bent(a): H,w=P[IDX['upperarm01'+s]],at(a); return np.degrees(np.arcsin(np.clip(unit(w-ik2(H,w,l1,l2,pole))@(su_frame(180.+a)@G_['wrist']@HAND[s]['pn']),-1,1)))      # how far back his wrist is bent, the palm turned a degrees back round the bar
    for _ in range(9):
        if up is None: a=halve(-60,120,13,lambda q:bent(q)>=back)
        F_=su_frame(180.+a); w=at(a); H=P[IDX['upperarm01'+s]]; k=ik2(H,w,l1,l2,pole); P=bbsq_arm(D,P,s,unit(k-H),unit(w-k),gird,blade)
    W_=F_@G_['wrist']
    for n in['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING: D[n+s]=F_@G_[n] if h is None else W_@h[n] if n in h else W_
    if g<1:
        for j in(1,2,3): D[f'finger1-{j}'+s]=rz(-BBSQ_DOWN*(1-g))@D[f'finger1-{j}'+s]
    settle(D,P,s); return fk(D,P[IDX['root']]),a
BBSQ_DOWN=32.      # an open hand's thumb hangs this much lower, to come in under the bar
BBSQ_BLADE=(-8.,17.)      # how far his shoulder blades are turned back, loose and squeezed, degrees
BBSQ_POLE=np.array([-.30,-1.,1.2])      # which way his elbows point, as his chest sees it: down, and a little back
BBSQ_ARMB=('clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02','wrist',*[f'metacarpal{i}' for i in range(1,5)],*FING)
def bbsq_arms(D,P):      # both arms holding the bar on its shelf: fitted once, then carried by his chest
    if 'arms' not in _BBSQ:
        E=bbsq_trunk(0.); Q=bbsq_shift(E,0,FL+90.); c=bbsq_bar(E,Q); T=E['spine01']; r={}
        for s,sg in(('.R',1.),('.L',-1.)): Q,a=bbsq_fist(E,Q,s,c,BBSQ_HAND,T@(BBSQ_POLE*[1,1,sg]),lean=BBSQ_IN,blade=BBSQ_BLADE[1]); r.update({b+s:T.T@E[b+s] for b in BBSQ_ARMB}); print('LOG back squat',s,'palm back from upright',round(a,1),'elbow bends',round(180-np.degrees(np.arccos(np.clip(unit(Q[IDX['upperarm01'+s]]-Q[IDX['lowerarm01'+s]])@unit(Q[IDX['wrist'+s]]-Q[IDX['lowerarm01'+s]]),-1,1))),1))
        _BBSQ['arms']=r
    for b,m in _BBSQ['arms'].items(): D[b]=D['spine01']@m
    return fk(D,P[IDX['root']])
def bbsq_hip(shin,thigh,out=0.,st=None):      # where his hips are when his shins lean forward and his thighs back by so much; out: how far his knees have opened over his toes, 0 to 1
    a,b=np.radians(shin),np.radians(thigh); wd=((BBSQ_ST if st is None else st)-17.5)/2*(1-out)*1.04; l1,l2=np.sqrt(SEG['.R']**2-(3.3+wd+6.7*out)**2),np.sqrt(SEG2['.R']**2-(3.4+wd+.6*out)**2); return l2*np.sin(a)-l1*np.sin(b),FL+AY+l2*np.cos(a)+l1*np.cos(b)
def bbsq_lean(shin,thigh,out,x=None):      # how far his chest leans for the bar to be over the middle of his feet
    x=BBSQ_X if x is None else x; h=bbsq_hip(shin,thigh,out)
    def bar(le): D=bbsq_trunk(le); return bbsq_bar(D,bbsq_shift(D,*h))[0]
    return halve(-10,100,18,lambda l:bar(l)>=x)
def bbsq_feet(D,P,g={},toes=None):
    for s,sg in(('.R',1.),('.L',-1.)): plant(D,P,s,np.array([0,FL+AY,sg*BBSQ_ST]),BBSQ_TO if toes is None else toes)
    return fk(D,P[IDX['root']])
def bbsq_body(shin,thigh,out,le=None): le=bbsq_lean(shin,thigh,out) if le is None else le; D=bbsq_trunk(le); P=bbsq_shift(D,*bbsq_hip(shin,thigh,out)); P=bbsq_feet(D,P); return D,bbsq_arms(D,P),le
def bbsq_bottom():      # how far his thighs lean back when they are level at the bottom
    if 'low' not in _BBSQ: _BBSQ['low']=halve(60,125,14,lambda a:(lambda P:P[IDX['upperleg01.R']][1]-P[IDX['lowerleg01.R']][1])((lambda D:bbsq_feet(D,bbsq_shift(D,*bbsq_hip(BBSQ_SHIN[1],a,1.))))(bbsq_trunk(30.)))<=BBSQ_LEVEL)
    return _BBSQ['low']
def bbsq_way(u): s0,s1=BBSQ_SHIN; return s0+(s1-s0)*u*(1+.45*(1-u)),BBSQ_THIGH+(bbsq_bottom()-BBSQ_THIGH)*u,u      # shins and thighs, u of the way down: the shins run a little ahead
def bbsq_kit(D,P,rack=True): c=bbsq_bar(D,P); D['bbsqc']=c; return[bbl_bar(c,(0,0,1.),BBSQ_R)]+([bbsq_rack()] if rack else [])
BBSQ_BACK=48.      # how far he steps back from the hooks
BBSQ_GAP=5.      # how far under the bar at its lowest the safety arms are
BBSQ_DROP=7.5      # how far below its place on his back when he stands tall the hooks hold the bar
def bbsq_heights():      # the hooks and the arms, over the floor: from where the bar is stood and at the bottom
    if 'h' not in _BBSQ:
        y=[(lambda q:bbsq_bar(q[0],q[1])[1]-FL)(bbsq_body(*bbsq_way(v))) for v in(0.,1.)]; _BBSQ['h']=(y[0]-BBSQ_DROP,y[1]-BBL_SHAFT-BBSQ_GAP); print('LOG back squat: bar stood',round(y[0],1),'at the bottom',round(y[1],1),'hooks',round(_BBSQ['h'][0],1),'arms',round(_BBSQ['h'][1],1))
    return _BBSQ['h']
BBSQ_TALL=150.      # a squat stand's height: lower than rack.py's own, so that it leaves the corner where the words are
def bbsq_rack(): return rck_at(BBSQ_X+BBSQ_BACK,*bbsq_heights(),tall=BBSQ_TALL)
def bbsqrep(u): D,P,_=bbsq_body(*bbsq_way(u)); return D,P,bbsq_kit(D,P)      # a rep: stood (0), thighs level (1)
# ---- before and after the reps: under the bar, off the hooks, two steps back, feet set
BBSQ_ST0,BBSQ_TO0=13.5,7.      # his feet under the bar, before he sets them
def bbsq_low():      # how far down he is when the bar on his back is where the hooks hold it
    if 'v0' not in _BBSQ: h=bbsq_heights()[0]; _BBSQ['v0']=halve(0,.6,16,lambda v:(lambda q:bbsq_bar(q,bbsq_shift(q,*bbsq_hip(*bbsq_way(v),BBSQ_ST0)))[1]-FL)(bbsq_trunk(bbsq_lean(*bbsq_way(v))))<=h)
    return _BBSQ['v0']
def bbsq_stand(feet,le,hip,sway=0.,back=1.,sag=0.):      # stood on two feet wherever they are: each an ankle, its toes, its heel's lift; his hips over the middle of them, lower as they part (and by sag: his knees give a little before a foot leaves the floor), never higher than his legs reach
    f=[feet[s][0] for s in('.R','.L')]; m=(f[0]+f[1])/2; x,z=m[0]+hip[0],m[2]+sway
    far=lambda y:max(np.linalg.norm(np.array([x,y,z+sg*10.8])-np.array([*feet[s][0]]))/(SEG[s]+SEG2[s]) for s,sg in(('.R',1.),('.L',-1.)))
    y=min(hip[1]-sag-(f[0]-f[1])[0]**2/4/150.,halve(FL+60,FL+110,18,lambda y:far(y)>=.9998)); D=bbsq_trunk(le,back); P=bbsq_shift(D,x,y,z)
    for s in('.R','.L'): plant(D,P,s,np.array(feet[s][0]),feet[s][1],0.,feet[s][2])
    return D,fk(D,P[IDX['root']])
def bbsq_soft(u): return 1.5*bbsq_e(u/.18)*(1-bbsq_e((u-.82)/.18))
def bbsq_tall():
    if 'tall' not in _BBSQ: _BBSQ['tall']=(bbsq_lean(*bbsq_way(0.)),bbsq_hip(*bbsq_way(0.)[:2],0.,BBSQ_ST0))
    return _BBSQ['tall']
BBSQ_UP=.30      # how much of 'off' is standing up out of the hooks
def bbsqoff(u):      # under the bar with it on his back, still in the hooks (0); stood up with it (.3); one step back, then the other foot beside it (1)
    if u<=BBSQ_UP:
        v=bbsq_low()*(1-bbsq_e(u/BBSQ_UP)); sh,th,o=bbsq_way(v); le=bbsq_lean(sh,th,o); D=bbsq_trunk(le); P=bbsq_shift(D,*(np.array(bbsq_hip(sh,th,o,BBSQ_ST0))+[BBSQ_BACK,0]))
        for s,sg in(('.R',1.),('.L',-1.)): plant(D,P,s,np.array([BBSQ_BACK,FL+AY,sg*BBSQ_ST0]),BBSQ_TO0)
        P=fk(D,P[IDX['root']])
    else:
        w=(u-BBSQ_UP)/(1-BBSQ_UP); a,b=bbsq_e((w-.03)/.42),bbsq_e((w-.52)/.42); F_={s:(np.array([BBSQ_BACK*(1-t),FL+AY+4.5*np.sin(np.pi*t)**2,sg*BBSQ_ST0]),BBSQ_TO0,12.*np.sin(np.pi*t)**2*(1-t)) for s,sg,t in(('.R',1.,a),('.L',-1.,b))}
        le,h=bbsq_tall(); D,P=bbsq_stand(F_,le,h,-4.*np.sin(np.pi*bbsq_e(w/.48))+4.*np.sin(np.pi*bbsq_e((w-.49)/.5)),1.,bbsq_soft(w))
    P=bbsq_arms(D,P); return D,P,bbsq_kit(D,P)
def bbsqset(u): D,P,pr=bbsq_setting(u); D['feet']=np.array([BBSQ_TO0+(BBSQ_TO-BBSQ_TO0)*u]); return D,P,pr
def bbsq_setting(u):      # his feet set: one steps out, then the other, toes turning out as they go
    a,b=bbsq_e((u-.03)/.40),bbsq_e((u-.55)/.40); F_={s:(np.array([0.,FL+AY+3.4*np.sin(np.pi*t)**1.5,sg*(BBSQ_ST0+(BBSQ_ST-BBSQ_ST0)*t)]),BBSQ_TO0+(BBSQ_TO-BBSQ_TO0)*t,7.*np.sin(np.pi*t)**1.5) for s,sg,t in(('.R',1.,a),('.L',-1.,b))}
    le,h=bbsq_tall(); h=np.array(h)+(np.array(bbsq_hip(*bbsq_way(0.)))-h)*(a+b)/2; D,P=bbsq_stand(F_,le,h,-2.6*np.sin(np.pi*bbsq_e(u/.5))+2.6*np.sin(np.pi*bbsq_e((u-.5)/.5)),1.,bbsq_soft(u)); P=bbsq_arms(D,P); return D,P,bbsq_kit(D,P)
# ---- facing the rack, before he is under the bar
BBSQ_FRONT=17.      # where his feet are then
BBSQ_FREE=(2.,(3.,-1.))      # how his chest, shins and thighs lean while he stands there
BBSQ_FACE=np.array([-.12,-1.,.30])      # which way his elbows point then
def bbsq_hooked(): return np.array([BBSQ_X+BBSQ_BACK,FL+bbsq_heights()[0],0.])      # the bar's middle in the hooks
def bbsq_kitup(D): c=bbsq_hooked(); D['bbsqc']=c; return[bbl_bar(c,(0,0,1.),BBSQ_R),bbsq_rack()]
def bbsq_before(back=0.):
    h=bbsq_hip(*BBSQ_FREE[1],0.,BBSQ_ST0); return bbsq_stand({s:(np.array([BBSQ_FRONT,FL+AY,sg*BBSQ_ST0]),BBSQ_TO0,0.) for s,sg in(('.R',1.),('.L',-1.))},BBSQ_FREE[0],h,0.,back)
def bbsq_reach(D,P,g=1.,k=0.,squeeze=0.):      # both hands on the bar in the hooks; k: 0 his elbows as he stands before it, 1 as they are once it is on his back
    c=bbsq_hooked(); T=D['spine01']; bl=BBSQ_BLADE[0]+(BBSQ_BLADE[1]-BBSQ_BLADE[0])*squeeze
    for s,sg in(('.R',1.),('.L',-1.)): p=(BBSQ_FACE*(1-k)+T@(BBSQ_POLE*[1,1,1])*k)*[1,1,sg]; P,_=bbsq_fist(D,P,s,c,BBSQ_HAND,p,lean=BBSQ_IN,blade=bl,g=g)
    return P
BBSQ_ARC=(-6.,15.,3.)      # how far each hand swings back, up and out on its way to the bar
def bbsqgrip(u):      # his hands come up from his sides to the bar (.62) and shut round it (1)
    D,P=bbsq_before(); r=bbsq_e(u/.62); g=bbsq_e((u-.62)/.38); E={k:v.copy() for k,v in D.items()}; Q=su_hang(E,P,15.) if r<1 else P; D0={k:v.copy() for k,v in D.items()}; Q1=bbsq_reach(D,P,g)
    if r<1:
        for s,sg in(('.R',1.),('.L',-1.)):
            w0,w1=Q[IDX['wrist'+s]],Q1[IDX['wrist'+s]]; W_=slerp(E['wrist'+s],D['wrist'+s],bbsq_e(r*1.1)); h={n:slerp(E['wrist'+s].T@E[n+s],D['wrist'+s].T@D[n+s],r) for n in SUHA}; w=w0+(w1-w0)*r+np.sin(np.pi*r)*np.array(BBSQ_ARC)*[1,1,sg]
            for b in SU_ARMB: D[b+s]=slerp(E[b+s],D[b+s],r)
            P=fk(D,P[IDX['root']]); e0,e1=(unit(q[IDX['lowerarm01'+s]]-q[IDX['upperarm01'+s]]) for q in(Q,Q1)); p=(1-r)*np.array([-1.,-.2,.25*sg])+r*BBSQ_FACE*[1,1,sg]
            for n in SUHA: D[n+s]=W_@h[n]
            for _ in range(4): arm_to(D,P,s,w,pole=p); P=fk(D,P[IDX['root']])
            settle(D,P,s); P=fk(D,P[IDX['root']])
    else: P=Q1
    return D,P,bbsq_kitup(D)
def bbsqsqueeze(u):      # hands on the bar, his shoulder blades squeezed together (1)
    s=bbsq_e(u); D,P=bbsq_before(s); P=bbsq_reach(D,P,1.,0.,s); return D,P,bbsq_kitup(D)
BBSQ_DUCK=dict(le=((0.,None),(.14,22.),(.24,44.),(.34,60.),(.54,58.),(.78,27.),(1.,None)),x=((0.,None),(.14,-2.),(.24,-8.),(.34,-6.),(.54,16.),(.78,38.),(1.,None)),y=((0.,None),(.14,81.),(.24,70.),(.34,67.),(.54,66.),(.78,76.),(1.,None)),bow=((0.,0.),(.2,18.),(.45,24.),(.62,18.),(.85,2.),(1.,0.)))      # u, and how far his chest leans, where his hips are (forward, over the floor), how far he bows his head
def bbsqduck(u):      # from there under the bar: his head goes down and under it, his feet follow one at a time, and he comes up till it lies on the shelf (1)
    if 'duck' not in _BBSQ:
        v=bbsq_low(); sh,th,o=bbsq_way(v); h1=np.array(bbsq_hip(sh,th,o,BBSQ_ST0))+[BBSQ_BACK,-FL]; h0=np.array(bbsq_hip(*BBSQ_FREE[1],0.,BBSQ_ST0))+[BBSQ_FRONT,-FL]; ends=dict(le=(BBSQ_FREE[0],bbsq_lean(sh,th,o)),x=(h0[0],h1[0]),y=(h0[1],h1[1]),bow=(0.,0.)); _BBSQ['duck']={}
        for n,q in BBSQ_DUCK.items(): t,y=map(list,zip(*q)); y[0],y[-1]=ends[n]; _BBSQ['duck'][n]=bbsq_spline(t,y)
    le,x,y,bow=(_BBSQ['duck'][n](u) for n in('le','x','y','bow')); a,b=bbsq_e((u-.30)/.30),bbsq_e((u-.62)/.30); D=bbsq_trunk(le,1.)
    for n,k in(('neck01',.3),('neck02',.55),('neck03',.8),('head',1.)): D[n]=rz(-bow*k)@D[n]
    P=bbsq_shift(D,x,FL+y)
    for s,sg,t in(('.R',1.,a),('.L',-1.,b)): plant(D,P,s,np.array([BBSQ_FRONT+(BBSQ_BACK-BBSQ_FRONT)*t,FL+AY+4.*np.sin(np.pi*t)**2,sg*BBSQ_ST0]),BBSQ_TO0,0.,10.*np.sin(np.pi*t)**2*(1-t))
    P=fk(D,P[IDX['root']])
    P=bbsq_reach(D,P,1.,bbsq_e(u/.9),1.); return D,P,bbsq_kitup(D)
def bbsq_spline(x,y):      # a smooth way through the knots, at rest at both ends
    x,y=np.array(x,float),np.array(y,float); h=np.diff(x); d=np.diff(y)/h; m=np.zeros(len(x))
    for i in range(1,len(x)-1):
        if d[i-1]*d[i]>0: a,b=2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i]=(a+b)/(a/d[i-1]+b/d[i])
    def at_(u): i=int(np.clip(np.searchsorted(x,u)-1,0,len(h)-1)); t=(u-x[i])/h[i]; return float(y[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+y[i+1]*t*t*(3-2*t)+m[i+1]*h[i]*t*t*(t-1))
    return lambda u:sum(w*at_(u+k*min(.045,u,1-u)) for k,w in((-1,.1),(-.6,.2),(0,.4),(.6,.2),(1,.1)))      # its corners taken off
# ---- the rack being set, the bar being loaded
def bbsqhooks(u):      # stood before the empty rack: the hooks slide up to just under his shoulders
    D,P=bbsq_before(); P=su_hang(D,P,15.); h,a=bbsq_heights(); D['bbsqc']=bbsq_hooked(); return D,P,[rck_at(BBSQ_X+BBSQ_BACK,h-32.*(1-bbsq_e(u)),a,tall=BBSQ_TALL)]
def bbsqarms(u):      # at the bottom of a squat: the safety arms slide up to just under the bar
    D,P,pr=bbsqrep(1.); h,a=bbsq_heights(); return D,P,[pr[0],rck_at(BBSQ_X+BBSQ_BACK,h,a-26.*(1-bbsq_e(u)),tall=BBSQ_TALL)]
def bbsqload(u):      # the bar in the hooks: a plate slides on at each end at once, then a collar
    D,P=bbsq_before(); P=su_hang(D,P,15.); c=bbsq_hooked(); D['bbsqc']=c; return D,P,[rck_load(c,(0,0,1.),BBSQ_R,29.*(1-bbsq_e(u/.62)),36.5*(1-bbsq_e((u-.45)/.55))),bbsq_rack()]
# ---- the mistake
BBSQ_WRONG=(9.,57.)      # how far his shins, and his thighs, lean by then: his hips have shot up and back, the bar has hardly risen
BBSQ_DRIFT=5.      # and how far forward the bar has gone, his chest tipping
def bbsqfault(u): e=bbsq_e(u); a,b,_=bbsq_way(1.); a,b,o=a+(BBSQ_WRONG[0]-a)*e,b+(BBSQ_WRONG[1]-b)*e,1-.55*e; D,P,_=bbsq_body(a,b,o,bbsq_lean(a,b,o,BBSQ_X+BBSQ_DRIFT*e)); return D,P,bbsq_kit(D,P)
# ---- his skin: the bar's bed in the muscle, the edges of his shoulder blades, hips, armpits
def bbsq_dent(D,P,X):      # where the bar would be in him the muscle gives way forward, softly, and lies against it
    c=D['bbsqc']; T=D['spine01']; Y=(X-c)@T; own=WB[:,[i for n,i in IDX.items() if n.startswith(('wrist','meta','finger','lowerarm'))]].sum(1)<.3; m=own&(np.abs(Y[:,0])<6)&(np.abs(Y[:,1])<BBL_SHAFT)&(np.abs(Y[:,2])<BBSQ_HAND)
    s=np.zeros(len(X)); s[m]=np.maximum(0,np.sqrt(BBL_SHAFT**2-Y[m,1]**2)+.02-Y[m,0]); s[s>4]=0; q=s.copy()
    for _ in range(8): q=np.maximum(.45*q+.55*nbr(q[:,None])[:,0],s)
    return X+np.outer(q,T[:,0])
_bbsq_df=deform
def deform(D,P):
    X=_bbsq_df(D,P)
    if 'bbsq' not in D: return X
    X=su_thin(D,P,su_hips(D,P,X)); X=armpit(D,P,ws_blades(D,P,X)); return bbsq_dent(D,P,X) if 'bbsqc' in D else X
def bbsq_spots(D,P):      # places the lesson points at
    X=POSED['X']; q=X[np.isin(np.argmax(WB,1),[IDX['root'],IDX['pelvis.R'],IDX['upperleg01.R']])&(X[:,2]>4)&(X[:,2]<14)]; r={'bqglute':q[q[:,0]<q[:,0].min()+1.5].mean(0)}; c=D['bbsqc']; T=D['spine01']; hk,ar=bbsq_heights(); xr=BBSQ_X+BBSQ_BACK
    h,k=P[IDX['upperleg01.R']],P[IDX['lowerleg01.R']]; r['bqquad']=h+(k-h)*.6+D['upperleg02.R']@np.array([7.,0,1.]); r.update({'inner'+n:(lambda h,k:h+(k-h)*.5+D['upperleg02'+s]@np.array([0.,0,-6.*sg]))(P[IDX['upperleg01'+s]],P[IDX['lowerleg01'+s]]) for s,n,sg in(('.R','',1.),('.L','L',-1.))})
    for s,n,sg in(('.R','',1.),('.L','L',-1.)):
        S_=P[IDX['upperarm01'+s]]; J=IDX['shoulder01'+s]; b=(np.array([-7.,52.,sg*6.])-HEADS[J])@D['shoulder01'+s].T+P[J]      # the inner edge of the shoulder blade, half way up
        r.update({'bqknee'+n:P[IDX['lowerleg01'+s]]+np.array([4.,0,0]),'hipj'+n:P[IDX['upperleg01'+s]],'shoj'+n:S_,'ank'+n:P[IDX['foot'+s]],'fist'+n:P[IDX['finger3-1'+s]],'grip'+n:c+np.array([0,0,sg*BBSQ_HAND]),'shoT'+n:S_+np.array([0,7.,0]),'shoO'+n:S_+np.array([0,2.,sg*5.]),'shoB'+n:np.array([c[0],c[1],sg*22.]),'edge'+n:b,'hook'+n:np.array([xr,FL+hk,sg*RCK_Z]),'armT'+n:np.array([c[0],FL+ar,sg*(RCK_Z-7.)]),'armB'+n:np.array([c[0],c[1]-BBL_SHAFT,sg*(RCK_Z-7.)]),'plate'+n:c+np.array([0,0,sg*(BBL_IN+6.)]),'end'+n:c+np.array([0,0,sg*BBL_LONG/2])})
    r.update({'bar':c,'barF':np.array([c[0],FL+1.,0]),'shelf':c+T@np.array([0,1.5,0]),'chestF':P[IDX['spine01']]+T@np.array([13.,2.,0])}); return r
BBSQ_ALL=('bbsqrep','bbsqoff','bbsqset','bbsqgrip','bbsqsqueeze','bbsqduck','bbsqhooks','bbsqarms','bbsqload','bbsqfault')
MOVES.update({k:globals()[k] for k in BBSQ_ALL})
