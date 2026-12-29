# plank.py: the kneeling side plank, a hold on the floor. Read at the end of moves.py, after pigeon.py. Every name of its own starts with kp.
# He lies on his left side, his chest towards +x, his head towards -z, and is seen from in front: his head on the right of the picture, the words' corner clear.
# Fixed on the mat: the lower knee, shin and foot, and, once he is propped up, the elbow and the forearm. A part of his trunk is given by how much it slopes up to his head (tau), which way it points seen from above (psi) and how far it is rolled forward, on to his chest (roll).
KP_MAT=('mat',-76,72,88)
KP_GIVE=.5      # how far the lower knee, shin, foot, elbow and hand press into the mat, cm
KP_FLESH=1.8      # and his hip, when it lies on it
KP_EZ=-32.      # where his elbow stands along the mat
KP_FORE=30.      # which way the forearm points: straight ahead and this much in towards his feet, degrees
KP_CLAV=((-11.,6.),(9.,5.),(4.,36.))      # the lower collarbone: how far that shoulder is away from his ear, and how far forward, degrees: propped up, in the hold (pressed away), lying on it
KP_LEAN=(-1.,-1.5)      # propped up, hips still down: how far his shoulder is from over his elbow, back and towards his feet, cm
KP_KNEES,KP_ANKS=(12.,0.),8.7      # the top knee over the lower one, and the top ankle over the lower one, cm
KP_FOOT=((34.,0.),(34.,0.))      # how far each foot points and how far its sole turns in, degrees: the lower one, the top one
KP_REST=(9.,.55,.8)      # hips down: his pelvis slopes this much; and how much of the chest's slope his lower back and his neck have
KP_PILLOW=(11.,84.,0.)      # lying: how far down his upper arm slopes, which way it points (0 ahead, 90 towards his head) and which way the forearm points, so that his head rests on that hand
KP_DOWN=(-41.,-55.)      # lying: how his neck and head slope down to that hand, degrees
_KP={}
kp_e=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
GRP['kpobl']=['oblique']
kp_len=lambda s:(float(np.linalg.norm(HEADS[IDX['lowerarm01'+s]]-HEADS[IDX['upperarm01'+s]])),float(np.linalg.norm(HEADS[IDX['wrist'+s]]-HEADS[IDX['lowerarm01'+s]])))
kp_flat=lambda th,ph:np.array([np.cos(np.radians(th))*np.cos(np.radians(ph)),-np.sin(np.radians(th)),-np.cos(np.radians(th))*np.sin(np.radians(ph))])      # a direction: th degrees down, ph from straight ahead round to his head
def kp_ey():      # how high the elbow joint is when the back of the elbow lies on the mat; the wrist, with the hand flat
    return FL+KP_EY,FL+bd_flat('.L')[2]-BD_HGIVE
KP_EY=3.6
def kp_trunk(tau,psi=0.,roll=(0.,)*5):      # his trunk: five slopes (pelvis, lower back, chest, neck, head)
    R=stand(); psi=(psi,)*5 if np.isscalar(psi) else psi; g=[ry(-p)@rx(-(90.-t))@ry(r) for t,p,r in zip(tau,psi,roll)]
    turn(R,['pelvis'],g[0]); turn(R,['lumbar'],g[1]); turn(R,['thorax']+ARM('R')+ARM('L'),g[2]); turn(R,['neck'],g[3]); turn(R,['head'],g[4]); D=rotations(R,None); D['kp']=np.ones(1); return D
def kp_down(D,s,d1,d2,clav):      # the arm that bears him, by the way its two parts point; the shoulder blade and the collarbone with it
    sg=1. if s=='.R' else -1.; P=arm_set(D,np.zeros_like(HEADS),s,unit(d1),unit(d2),KP_GIRD); D['clavicle'+s]=D['spine01']@rx(sg*clav[0])@ry(sg*clav[1]); return fk(D,np.zeros(3))
KP_GIRD=.3
def kp_hand(D,P,s,ph):      # and its hand, flat on the mat, the fingers pointing where the forearm does
    F,W0,_=bd_flat(s); W0=ry(ph)@W0
    for n,m in F.items(): D[n+s]=W0@m
    settle(D,P,s); return fk(D,P[IDX['root']])
def kp_fore(ph): e,w=kp_ey(); l=kp_len('.L')[1]; t=np.degrees(np.arcsin((e-w)/l)); return kp_flat(t,ph)
KJ=lambda P,b:P[IDX[b]]
def kp_body(tau,psi,d1,ph,clav,at,roll=(0.,)*5,by='elbow'):      # trunk and bearing arm; at: where the elbow is (by 'elbow') or the lower hip joint (by 'hip')
    D=kp_trunk(tau,psi,roll); P=kp_down(D,'.L',d1,kp_fore(ph),clav); P=fk(D,np.array(at,float)-KJ(P,'lowerarm01.L' if by=='elbow' else 'upperleg01.L')); return D,P
def kp_elbow(): return np.array([0.,kp_ey()[0],KP_EZ])
# ---- the legs
def kp_leg(D,P,s,K,A,rel): return pg_leg(D,P,s,A,K-P[IDX['upperleg01'+s]],lambda ti:ti@rel)
def kp_ankle(s,K,y): return np.array([K[0]-np.sqrt(SEG2[s]**2-(K[1]-y)**2),y,K[2]])
def kp_topknee(P,up=0.):      # the top knee, lying on the lower one: at its height, as far towards it as the thigh is long
    k=_KP['K']; H=KJ(P,'upperleg01.R'); hl=KJ(P,'upperleg01.L'); y=k[1]+KP_KNEES[0]/np.sqrt(1-((hl[1]-k[1])/SEG['.L'])**2)+up; v=(k-H)*[1,0,1]; r=np.sqrt(SEG['.R']**2-(H[1]-y)**2); K=H+unit(v)*r; K[1]=y; return K
def kp_legs(D,P,up=0.):      # both legs on the mat, one on the other; up: the top one lifted off, cm. The lower knee and foot are let down until their own skin rests on the mat, however the leg is rolled
    K,A=_KP['K'].copy(),_KP['A'].copy(); f=pg_ft('.L',*KP_FOOT[0])(EYE3); H=KJ(P,'upperleg01.L')
    for _ in range(3): Q=kp_leg(D,P,'.L',K,A,f); K[1]-=pg_low(D,Q,PG_KN['.L'])+KP_GIVE; A[1]-=pg_low(D,Q,PG_FT['.L'])+KP_GIVE
    P=kp_leg(D,P,'.L',K,A,f); K=kp_topknee(P,up); A=kp_ankle('.R',K,_KP['A'][1]+KP_ANKS+up*1.25); return kp_leg(D,P,'.R',K,A,pg_ft('.R',*KP_FOOT[1])(EYE3))
def kp_hold():      # the hold, worked out once: how much he slopes for knees, hips, shoulders and head to be one line, and where his knee, shin and foot lie
    if 'tau' in _KP: return _KP['tau']
    lu=kp_len('.L')[0]; ky,ay=5.6,4.6; down=np.array([0,-1.,0]); E=kp_elbow()
    for _ in range(4):
        def at(t): D,P=kp_body((t,)*5,0.,down,-KP_FORE,KP_CLAV[1],E); H=KJ(P,'upperleg01.L'); y=FL+ky; K=np.array([H[0],y,H[2]+np.sqrt(SEG['.L']**2-(H[1]-y)**2)]); return D,P,K
        def off(t):
            D,P,K=at(t); _KP['K']=K; Kr=kp_topknee(P); m=(K+Kr)/2; h=(KJ(P,'upperleg01.L')+KJ(P,'upperleg01.R'))/2; return np.degrees(np.arctan2(h[1]-m[1],m[2]-h[2]))-t
        a,b=8.,45.
        for _i in range(22): t=(a+b)/2; a,b=(t,b) if (off(t)>0)==(off(8.)>0) else (a,t)
        D,P,K=at(t); _KP.update(K=K,A=kp_ankle('.L',K,FL+ay)); Q=kp_leg(D,P,'.L',K,_KP['A'],pg_ft('.L',*KP_FOOT[0])(EYE3)); ky-=pg_low(D,Q,PG_KN['.L'])+KP_GIVE; ay-=pg_low(D,Q,PG_FT['.L'])+KP_GIVE
    _KP['tau']=t; print('LOG side plank: he slopes',round(t,1),'knee',(K-[0,FL,0]).round(1),'ankle',(_KP['A']-[0,FL,0]).round(1),'knee found at',(KJ(Q,'lowerleg01.L')-K).round(2)); return t
def kp_short(tau,p,d1,ph,clav,roll=(0.,)*5): return float(np.linalg.norm(KJ(kp_body(tau,p,d1,ph,clav,kp_elbow(),roll)[1],'upperleg01.L')-_KP['K'])-SEG['.L'])      # how much too far his lower hip is from the knee, which stays where it is, cm
def kp_root(f,lo,hi,n=22):      # where f goes from below nothing to above it
    for _ in range(n): m=(lo+hi)/2; lo,hi=(m,hi) if f(m)<0 else (lo,m)
    return (lo+hi)/2
kp_arm=lambda x,z:unit(np.array([-x,-np.sqrt(kp_len('.L')[0]**2-x*x-z*z),-z]))      # the bearing upper arm's way down, for a shoulder that far back from over the elbow and that far towards his feet
KP_SEAT=(pg_own('.L','upperleg01','pelvis')|np.isin(pg_big,[IDX['root'],IDX['spine05']]))&(RESTB[:,1]>HEADS[IDX['upperleg01.L']][1]-16)      # the skin round his lower hip
def kp_prop():      # propped up, hips down: his spine bent sideways just as much as lays the lower hip on the mat, and his hips as far back as the thigh needs with the knee where it will stay: from there they go up and forward
    if 'prop' in _KP: return _KP['prop']
    kp_hold(); d1=kp_arm(*KP_LEAN); m=KP_SEAT; t0,a,b=KP_REST
    def at(q): tau=(t0,t0+(q-t0)*a,q,q*b,q*b*.9); p=kp_root(lambda p:kp_short(tau,p,d1,-KP_FORE,KP_CLAV[0]),0.,60.); D,P=kp_body(tau,p,d1,-KP_FORE,KP_CLAV[0],kp_elbow()); P=kp_legs(D,P); return tau,p,D,P
    lo,hi=5.,50.
    for _ in range(12): q=(lo+hi)/2; tau,p,D,P=at(q); lo,hi=(q,hi) if pg_low(D,P,m)>-KP_FLESH else (lo,q)
    _KP['prop']=(tau,p,d1,KJ(P,'upperleg01.L').copy()); print('LOG side plank, hips down: slopes',np.round(tau,1),'points',round(p,1),'hip joint',(KJ(P,'upperleg01.L')-[0,FL,0]).round(1)); return _KP['prop']
# ---- the top arm: along his side, or its hand on his hip
KP_TOP={0:dict(at=(2.,11.,19.),h=(.75,-.65,-.2),n=(0,.2,-1.),pole=(-1.,.1,.55),hand=dict(curl={2:(6.,8.,6.),3:(8.,9.,7.),4:(9.,9.,7.),5:(9.,9.,7.)},thumb=(36.,-22.,4.),fan={2:13.,3:0.,4:-9.,5:-26.})),1:dict(at=(-6.,9.,20.),h=None,n=None,pole=SS_ELBOW,hand=None)}      # as the pelvis sees it, from the middle of his hip joints: the wrist, which way the hand points and the palm faces, the elbow, the fingers (none: the split squat's hand on the hip)
KP_PRESS=.35      # how far that hand presses into him, cm
KP_ROUND=(1.,0.,5.)
def kp_set(D,q):      # that hand, set on a copy of him
    s='.R'; R=D['root']; T=KP_TOP[q]; h,n=(np.array(T['h']),np.array(T['n'])) if T['h'] else ss_turn(s,1.); E={k:v.copy() for k,v in D.items()}; set_hand(E,s,R@unit(h),R@unit(n)); ss_shape(E,s,T['hand']); return E
def kp_gap(D,P):      # how far the top hand is off him, seen square on to his side: the least height of its skin over the skin under it
    X=(skin(D,P)-ss_mid(P,'upperleg01'))@D['root']; hr=pg_own('.R','finger','metacarpal','wrist'); b=(pg_own('','spine','root')|pg_own('.R','pelvis','upperleg'))&(X[:,2]>4); B=X[b]; g=[]
    for q in X[hr]:
        d=np.hypot(B[:,0]-q[0],B[:,1]-q[1]); w=np.exp(-(d/1.1)**2)
        if d.min()<2.2: g.append(q[2]-(w@B[:,2])/w.sum())
    return min(g)
def kp_top(D,P,r,w=1.,up=0.,prop=1.):      # r: 0 the hand resting over the top of his thigh, 1 on his hip; w: how far his hips are up, which changes how full his waist is under the hand; up: the top leg lifted, the hand riding on it; prop: how far he is propped up, which folds his waist up under the hand
    s='.R'; c,R=ss_mid(P,'upperleg01'),D['root']; t=kp_e(r); E=[kp_set(D,q) for q in(0,1)]; at=[np.array(KP_TOP[q]['at'])+[0,0,_KP.get(('dz',q),0.)] for q in(0,1)]; at[1][2]+=_KP.get(('dz',2),0.)*(1-w); at[0][2]+=_KP.get(('dz',3),0.)*prop+_KP.get(('dz',4),0.)*up/KP_LIFTED; pl=[unit(np.array(KP_TOP[q]['pole'])) for q in(0,1)]; G=rx(-np.degrees(np.arcsin(up/SEG[s]))); h=R.T@(KJ(P,'upperleg01'+s)-c); at[0]=h+G@(at[0]-h); W=[R@G@R.T@E[0]['wrist'+s],E[1]['wrist'+s]]; W_=slerp(W[0],W[1],t)
    for n in SUHA: D[n+s]=W_@slerp(E[0]['wrist'+s].T@E[0][n+s],W[1].T@E[1][n+s],t)
    return arm_place(D,P,s,c+R@(at[0]*(1-t)+at[1]*t+np.array(KP_ROUND)*np.sin(np.pi*t)),R@(pl[0]*(1-t)+pl[1]*t))
def kp_hands():      # how far out from his side each place is, found once: on the thigh as he lies, on the hip as he holds, and there again with his hips still down; on the thigh again propped up, and with the top leg lifted
    if ('dz',0) in _KP: return
    for q in range(5): _KP[('dz',q)]=0.
    for q,f in((0,lambda:kpprop(0.)),(1,lambda:kphold(0.)),(2,lambda:kphand(1.)),(3,lambda:kphand(0.)),(4,lambda:kplie(0.))):
        for _ in range(2): D,P,_k=f(); _KP[('dz',q)]-=kp_gap(D,P)+KP_PRESS
    print('LOG side plank: his top hand is',[round(_KP[('dz',q)],1) for q in range(5)],'further out than its number')
# ---- the moves
def kp_up(u,hand=1.,breath=0.,roll=0.,top=0.):      # hips down (0) to the hold (1). The knee and the elbow stay; the shoulder goes along the mat over the elbow by the little the thigh needs
    t=kp_hold(); tau0,p0,d0,_=kp_prop(); kp_hands(); w=kp_e(u); tau=tuple((1-w)*np.array(tau0)+w*t); c=tuple((1-w)*np.array(KP_CLAV[0])+w*np.array(KP_CLAV[1])); rl=tuple(np.array(KP_ROLLS)*roll); p=p0*(1-w); x=KP_LEAN[0]*(1-w)
    d1=kp_arm(x,kp_root(lambda z:-kp_short(tau,p,kp_arm(x,z),-KP_FORE,c,rl),-9.,9.)) if (u<1 or roll) and u>0 else d0 if u<=0 else np.array([0,-1.,0])
    D,P=kp_body(tau,p,d1,-KP_FORE,c,kp_elbow(),rl); P=kp_legs(D,P,top); P=kp_hand(D,P,'.L',-KP_FORE); P=kp_top(D,P,hand,w,top)
    if breath: D['breath']=np.array(float(breath))
    return D,P,[KP_MAT]
KP_ROLLS=(.7,.85,1.,1.,1.)
def kp_prone(v,top=0.):      # lying on his side, head on his hand (0), to propped up on the forearm (1): the elbow slides in under the shoulder, which rises as it does
    tau1,p,d1,H=kp_prop(); kp_hands(); lu=kp_len('.L')[0]; w=kp_e(v); th0,ph0,be0=KP_PILLOW; th1=np.degrees(np.arcsin(-d1[1])); ph1=np.degrees(np.arctan2(-d1[2],d1[0])); th=th0+(th1-th0)*w; ph=ph0+(ph1-ph0)*w; be=be0+(-KP_FORE-be0)*kp_e(v*1.05); d=kp_flat(th,ph); c=tuple((1-w)*np.array(KP_CLAV[2])+w*np.array(KP_CLAV[0])); t0,a,b=KP_REST; y=kp_ey()[0]+lu*np.sin(np.radians(th)); g=kp_e(v*1.4)
    def at(q): tau=(t0,t0+(q-t0)*a,q,q*b*g+(q+KP_DOWN[0])*(1-g),q*b*.9*g+(q+KP_DOWN[1])*(1-g)); return kp_body(tau,p,d,be,c,H,by='hip')
    lo,hi=-25.,60.
    for _ in range(18): q=(lo+hi)/2; lo,hi=(q,hi) if KJ(at(q)[1],'upperarm01.L')[1]<y else (lo,q)
    _KP['q']=q; D,P=at(q); P=kp_legs(D,P,top); P=kp_hand(D,P,'.L',be); return D,kp_top(D,P,0.,0.,top,w),[KP_MAT]
KP_LIFTED=7.      # how far off the lower one the top leg starts, cm
def kplie(u): return kp_prone(0.,KP_LIFTED*(1-kp_e(u)))      # lying, the top leg lowered on to the other
def kpprop(u): return kp_prone(u)
def kphand(u): return kp_up(0.,u)
def kplift(u): return kp_up(u)
def kphold(u): return kp_up(1.,breath=.8*u)      # the hold: breathed out (0) to breathed in (1)
def kproll(u): return kp_up(1.,roll=(36. if u<.5 else 27.)*np.sin(2*np.pi*u))      # the mistake: rolled forward (.25), then back (.75)
KP_CLOCK=((kplie,0.,1.5),(kpprop,2.2,4.9),(kphand,4.9,6.3),(kplift,6.3,8.8),(None,8.8,9.))      # getting in, one clock in seconds. A change of sides shows only its last 8 s, with a second of the hold: from 2 s on, lying still
def kpin(u):
    t=u*KP_CLOCK[-1][2]; f,a,b=[c for c in KP_CLOCK if c[0] and t>=c[1]][-1]; return f(min(1.,(t-a)/(b-a)))
KP_ALL=('kplie','kpprop','kphand','kplift','kphold','kproll','kpin')
MOVES.update(kplie=kplie,kpprop=kpprop,kphand=kphand,kplift=kplift,kphold=kphold,kproll=kproll,kpin=kpin)
_kp_df=deform
def deform(D,P):
    X=_kp_df(D,P)
    if 'kp' not in D: return X
    X=su_fingers(D,P,X); return np.stack([X[:,0],np.maximum(X[:,1],FL+.12),X[:,2]],1)
def kp_spots(D,P):      # places the marks need: a line from between his knees through hips and shoulders to his neck; behind his seat and in front of his hips; the bearing shoulder and elbow and the mat under them; his shoulders and hips one above the other; the lower side of his waist, his stomach and the top hand, on the skin; under his lower hip
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; j=lambda b:P[IDX[b]]; mid=lambda b:(j(b+'.R')+j(b+'.L'))/2; on=lambda x:np.array([x[0],FL,x[2]]); hl=HEADS[IDX['upperleg01.L']]; sr,sl,hr,h_=j('upperarm01.R'),j('upperarm01.L'),j('upperleg01.R'),j('upperleg01.L'); a=unit(sr-sl); b=unit(hr-h_)
    r={'kpKnee':mid('lowerleg01'),'kpHip':mid('upperleg01'),'kpSho':mid('upperarm01'),'kpNeck':j('head')+D['head']@np.array([0,-10.,0]),'kpSeat':mid('upperleg01')+np.array([-19.,0,0]),'kpFront':mid('upperleg01')+np.array([21.,4.,0]),'kpShoL':sl,'kpElb':j('lowerarm01.L'),'kpElbF':on(j('lowerarm01.L')),'kpShoUp':sr+a*6,'kpShoLow':sl-a*3,'kpHipUp':hr+b*13,'kpHipLow':h_-b*11,'kpWaist':near(hl+np.array([9.,17.,-4.])),'kpFlank':near(hl+np.array([2.,15.,-8.])),'kpRib':near(hl+np.array([6.,28.,-6.])),'kpHipS':near(hl+np.array([9.,3.,-6.])),'kpAbs':near(np.array([12.,hl[1]+16.,2.])),'kpHand':j('finger3-1.R'),'kpHandL':j('finger3-1.L'),'kpWristL':j('wrist.L'),'kpKneeL':j('lowerleg01.L'),'kpUnder':on(h_)}
    return {k:np.asarray(v,float) for k,v in r.items()}
