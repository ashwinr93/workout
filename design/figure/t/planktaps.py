# planktaps.py: the plank with shoulder taps. Read at the end of moves.py. It uses the incline push-up's feet up on their toes (iu_foot), the bird dog's flat hand and mat (bd_flat), and cat-cow's flat back and arms (CC_FLAT, cc_arm). Every name of its own starts with pk.
# He faces +x. The balls of his feet stay at x=0, his hands where they lie on the mat. His body is one straight piece from heels to head; it slides a little to the side to bring his weight over one hand, and the other hand goes to that shoulder and back.
PK_MAT=('mat',-24,186,46)      # long enough for the whole of him
PK_FEET=18.5      # each foot from the middle, cm: a little wider than his hips (their joints are 10.8 from it)
PK_NARROW=10.5      # and right under his hips, before he sets them wider
PK_HAND=(-3.,0.)      # each wrist from under its shoulder joint, cm: how far ahead, how far out
PK_PITCH=64.      # how far his heels are up, degrees
PK_BLADE=7.      # his shoulder blades a little apart, as they are when he presses the floor away: how far his shoulders go forward round his ribs, degrees
PK_FLAT=1.25      # how much of his standing back's hollow is taken out (CC_FLAT)
PK_NECK=(-9.,-15.)      # neck and head against the line of his back, degrees up: he looks at the floor
PK_HIP=2.5      # his hip joints this far above the line from ankles to shoulders, cm: the seat is thicker than the belly, and it is his outline that has to look straight
PK_SOFT=.1      # how much further than an arm that looks straight his elbows are from locked, cm
PK_ELB=45.      # how far out his elbows point, degrees from straight back: at 30 a straight arm still looked bowed from the side, since the elbow's joint lies well behind the line from shoulder to wrist
_PK={}
pk_mid=lambda P,b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2
pk_L=lambda s:(SEG[s]+SEG2[s])*.9985      # his leg, straight but not locked
def pk_foot(D,s,at,up,pitch,yaw):      # one foot up on its toes, its ball at (x,z), up cm off the floor; gives where the ankle is
    o=iu_foot(D,s,pitch,yaw*(-1 if s=='.R' else 1)); return np.array([at[0],iu_ball(s)[1]+up,at[1]])+o
def pk_legs(D,P,feet=None):      # both legs straight, to feet that stay: the heels go up or down a little as his body swings
    for s,sg in(('.R',1.),('.L',-1.)):
        x,z,up=(0.,PK_FEET,0.) if feet is None else feet[s]; H=P[IDX['upperleg01'+s]]; at=(x,sg*z); yaw=-2.
        pitch=halve(25.,95.,16,lambda p:np.linalg.norm(pk_foot(D,s,at,up,p,yaw)-H)<=pk_L(s)); D['pkpit'+s]=np.array([pitch]); leg_to(D,P,s,pk_foot(D,s,at,up,pitch,yaw)); P=fk(D,P[IDX['root']])
    return P
def pk_trunk(b,bend=None):      # his trunk leaned b degrees forward (90 lies level, face down), the hollow of his standing back taken out; bend: more, joint by joint from the pelvis up
    D=bd_trunk(b,ne=PK_NECK[0],he=PK_NECK[1]); a=np.cumsum(np.array(CC_FLAT)*PK_FLAT+(0 if bend is None else np.array(bend,float)))
    for n,x in zip(CC_CHAIN,a): D[n]=rz(-x)@D[n]
    for s in('.R','.L'): D['pelvis'+s]=rz(-a[0])@D['pelvis'+s]
    return D
def pk_slope(P): v=pk_mid(P,'upperarm01')-pk_mid(P,'upperleg01'); return float(np.degrees(np.arctan2(v[1],v[0])))
def pk_line(th,hip=PK_HIP,bend=None,z=PK_FEET):      # his body in one straight line, th degrees from the floor: ankles, hips and shoulders; hip: how far his hips are above that line, cm; bend: his spine bent; z: how wide his feet are
    k=('b',None if bend is None else tuple(np.round(bend,3)))
    if k not in _PK: _PK[k]=halve(-60.,40.,18,lambda e:pk_slope(fk(pk_trunk(90.+e,bend),np.zeros(3)))<=0.)      # how far past level his trunk leans when hips and shoulders are level
    lg,tr=th+np.degrees(np.arcsin(hip/84.)),th-np.degrees(np.arcsin(hip/47.)); D=pk_trunk(90.-tr+_PK[k],bend); P=fk(D,np.zeros(3)); a=pk_foot(D,'.R',(0.,z),0.,PK_PITCH,-2.); h=pk_mid(P,'upperleg01'); L=np.sqrt(pk_L('.R')**2-(a[2]-P[IDX['upperleg01.R']][2]+h[2])**2); at=a*[1,1,0]+L*np.array([np.cos(np.radians(lg)),np.sin(np.radians(lg)),0]); return D,fk(D,P[IDX['root']]+at-h)
def pk_pole(D,s): return bd_pole(D,s,PK_ELB)
def pk_places():      # how steep the line is and where his hands go, worked out once: arms long, hands under his shoulders
    if 'at' in _PK: return _PK['at']
    s='.R'; wy=FL+bd_flat(s)[2]-BD_HGIVE
    def at(th):
        D,P=pk_line(th); w=None
        for _ in range(3): S_=P[IDX['upperarm01'+s]]; w=np.array([S_[0]+PK_HAND[0],wy,S_[2]+PK_HAND[1]]); P=cc_arm(D,P,s,w,pk_pole(D,s),PK_BLADE)
        return np.linalg.norm(P[IDX['upperarm01'+s]]-w),w,D,P
    th=halve(5.,40.,13,lambda t:at(t)[0]>=long_arm(HEADS,s)-PK_SOFT); r,w,D,P=at(th); g=dict(th=th,wrist={'.R':w,'.L':w*[1,1,-1]},sho=pk_mid(P,'upperarm01'))
    print('LOG plank: slopes',round(th,1),'trunk past level',round(_PK['b',None],1),'hips up',round(float(P[IDX['upperleg01.R']][1]-FL),1),'shoulders up',round(float(P[IDX['upperarm01.R']][1]-FL),1),'and',round(float(P[IDX['upperarm01.R']][2]),1),'from the middle; wrist',(w-[0,FL,0]).round(1).tolist()); _PK['at']=g; return g
def pk_flat(D,P,s,wr=None):      # one hand flat on the mat, its arm long
    F,W0,_=bd_flat(s); W0=ry(BD_YAW*(1. if s=='.R' else -1.))@W0; wr=pk_places()['wrist'][s] if wr is None else wr
    at=np.array(wr,float)
    for _ in range(3):      # sharing the forearm's twist shifts the wrist by half a millimetre: aimed that much past its place, so that a hand on the mat never creeps
        for _ in range(2): P=cc_arm(D,P,s,at,pk_pole(D,s),PK_BLADE)
        for n,m in F.items(): D[n+s]=W0@m
        settle(D,P,s); P=fk(D,P[IDX['root']]); at=at+wr-P[IDX['wrist'+s]]
    return P
PK_SWING=5.9      # how far his shoulders and hips go to the side together to bring his weight over one hand, cm: he slides over and never turns, so his hips stay square
def pk_swing(D,P,sh): return fk(D,P[IDX['root']]+np.array([0.,0.,PK_SWING*sh])) if sh else P      # sh: + to his right
def pk_body(sh=0.,feet=None,hip=PK_HIP,bend=None,z=PK_FEET):
    g=pk_places(); k=('th',round(hip,3),None if bend is None else tuple(np.round(bend,3)),round(z,3)); s='.R'
    if k not in _PK: _PK[k]=g['th'] if hip==PK_HIP and z==PK_FEET else halve(g['th']-10,g['th']+10,12,lambda t:(lambda D,P:np.linalg.norm(cc_arm(D,P,s,g['wrist'][s],pk_pole(D,s),PK_BLADE)[IDX['upperarm01'+s]]-g['wrist'][s]))(*pk_line(t,hip,bend,z))>=long_arm(HEADS,s)-PK_SOFT)      # his arms stay as long as they were
    D,P=pk_line(_PK[k],hip,bend,z); P=pk_swing(D,P,sh); P=pk_legs(D,P,feet); D['pk']=np.ones(1); return D,P
def pk(sh=0.,tap=None,u=0.,**k):      # the plank; tap: which hand goes to the other shoulder, u how far it has gone
    D,P=pk_body(sh,**k)
    for s in('.R','.L'): P=pk_tap(D,P,s,u) if s==tap and u>0 else pk_flat(D,P,s)
    return D,P
PK_AT=(5.5,1.,4.5)      # where his fingers meet the other shoulder: the front of it, from its joint at rest (forward, up, out), cm
PK_LIE=(4.,14.,0.)      # how the hand lies there: how far its fingers rise toward the outside, how far they lean toward his head, how far the palm is rolled off his skin, degrees
PK_CURL=(.35,1.3)      # its fingers' bend and closeness (easy_hand)
PK_TOUCH=.15      # how far the pads press in, cm
def pk_other(s): return '.L' if s=='.R' else '.R'
def pk_grip(s):      # the hand that taps, laid on the front of the other shoulder, worked out once with his weight over there: how it is turned, and where its wrist is
    if ('grip',s) in _PK: return _PK['grip',s]
    o=pk_other(s); sg=1. if s=='.R' else -1.; D,P=pk_body(-sg); P=pk_flat(D,P,o); P=pk_flat(D,P,s); X=deform(D,P); big=np.argmax(WB,1); mine=np.isin(big,[i for n,i in IDX.items() if n.endswith(s) and n.startswith(('upperarm','lowerarm','wrist','meta','finger'))])
    T=BVHTree.FromPolygons([tuple(x) for x in X],[f for f in quadsB.tolist() if not mine[f].any()]); q0=HEADS[IDX['upperarm01'+o]]+np.array(PK_AT)*[1,1,-sg]; k=np.argsort(((RESTB-q0)**2).sum(1))[:14]; Q=X[k].mean(0); n=np.mean([np.array(T.find_nearest(Vector(x))[1]) for x in X[k]],0); n=unit(n)      # the place, and which way his skin faces there
    H=HAND[s]; w=IDX['wrist'+s]; up,ahead,roll=PK_LIE; hd=xb_flat(np.array([np.sin(np.radians(ahead)),np.sin(np.radians(up)),-sg*np.cos(np.radians(ahead))]),n); pn=about(hd,roll)@-n; E_=pk_easy(s); seg=xb_seg(s); m=np.where(pk_hand(s))[0]; fi={i:np.isin(m,np.concatenate(seg[i])) for i in seg}; pads=np.isin(m,np.concatenate([seg[i][2] for i in(2,3,4)])); tips=np.isin(m,np.concatenate([np.concatenate(seg[i][1:]) for i in seg]))
    def lay(dip):      # the palm held off his chest, the fingers sloping dip degrees in to his skin, moved in until they touch it
        d=np.radians(dip); W_=basis(np.cos(d)*hd+np.sin(d)*pn,np.cos(d)*pn-np.sin(d)*hd)@basis(H['hd'],H['pn']).T; R=rotations(stand(),None)
        for k_,v in E_.items(): R[k_+s]=W_@v
        P0=fk(R,np.zeros(3)); Y=(su_fingers(R,P0,skin(R,P0))-P0[w])[m]; c=Y[pads].mean(0); x=halve(0.,24.,13,lambda x:xb_near(T,Y[tips]+Q-c-pn*(12.-x)).min()<=-PK_TOUCH); wr=Q-c-pn*(12.-x); return W_,wr,Y+wr
    dip=halve(0.,50.,7,lambda q:(lambda Z:xb_near(T,Z[~tips]).min())(lay(q)[2])>=PK_OFF); W_,wr,Z=lay(dip)
    print('LOG plank tap',s,'skin there faces',n.round(2).tolist(),'at',(Q-[0,FL,0]).round(1).tolist(),'wrist',(wr-[0,FL,0]).round(1).tolist(),'fingers slope in',round(dip,1),'each finger off it',{i:round(float(xb_near(T,Z[fi[i]]).min()),1) for i in seg},'the rest of the hand',round(float(xb_near(T,Z[~tips]).min()),1)); _PK['grip',s]=(W_,wr,pn); return _PK['grip',s]
PK_OFF=.5      # and how far the palm and the thumb stay off his chest, cm
def pk_hand(s): return _PK.setdefault(('hand',s),np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.endswith(s) and n.startswith(('wrist','meta','finger'))]))
def pk_easy(s): L=bd_long(s); return{n:(L[n] if n.startswith('finger1') else m) for n,m in easy_hand(s,*PK_CURL).items()}      # softly bent fingers, the thumb along them
PK_POLE=(-.15,-.8,.45)      # where the elbow of the arm that taps points at the shoulder: down, and a little out
PK_DROP=((.15,-1.,-.25),(-1.,-.15,-.1))      # half way: fingers hanging, palm toward his feet
def pk_tap(D,P,s,u):      # one hand from the mat (0) to the front of the other shoulder (1): the heel of the hand comes up first, the fingers hang, then it turns up under his chest
    sg=1. if s=='.R' else -1.; F,W0,_=bd_flat(s); W0=ry(BD_YAW*sg)@W0; w0=pk_places()['wrist'][s]; W1,w1,pn=pk_grip(s); H=HAND[s]; Wm=basis(np.array(PK_DROP[0])*[1,1,sg],np.array(PK_DROP[1])*[1,1,sg])@basis(H['hd'],H['pn']).T; E_=pk_easy(s); k=bd_e(u); y=bd_e(u/.45)
    W_=slerp(slerp(W0,Wm,k),slerp(Wm,W1,k),k); Q=rotations(stand(),None)
    for n in F: D[n+s]=Q[n+s]=W_@slerp(F[n],E_[n],y)
    m=pk_hand(s); P0=fk(Q,np.zeros(3)); low_=float((quick(Q,P0,m)[:,1]-P0[IDX['wrist'+s]][1]).min()); need=FL-low_+PK_CLEAR*bd_e(u/.45)-.3*(1-y)      # never through the mat: the fingers leave it last
    m1=w1-pn*PK_NEAR; wr=w0+(m1-w0)*k+(w1-m1)*bd_e((u-.6)/.4)+np.array(PK_VIA)*[1,1,sg]*np.sin(np.pi*k); a_,b_=wr[1],need; wr[1]=(a_+b_+np.sqrt((a_-b_)**2+(4.*y)**2))/2
    pole=unit(unit(pk_pole(D,s))*(1-k)+unit(np.array(PK_POLE)*[1,1,sg])*k); keep={n:D[n+s].copy() for n in F}; P=cc_arm(D,P,s,wr,pole,PK_BLADE)
    for n in F: D[n+s]=keep[n]
    settle(D,P,s); return fk(D,P[IDX['root']])
PK_NEAR=6.      # it comes to the shoulder the last bit straight on, from this far off, cm
PK_CLEAR=2.5; PK_VIA=(4.,0.,0.)      # how clear of the mat its fingertips pass, and how far out of the straight way the wrist goes, cm
pk_lift=lambda u:min(1.,max(0.,(u-.25)/.75)); pk_over=lambda u:bd_e(u/.4)      # his weight goes over first, then the hand leaves the mat
pk_tapa=lambda u:pk(pk_over(u),'.L',pk_lift(u))+([PK_MAT],); pk_tapb=lambda u:pk(-pk_over(u),'.R',pk_lift(u))+([PK_MAT],)
PK_DEEP=(-13.5,(14.,-13.,-13.,-9.,-5.,0.,6.,6.,5.,3.))      # the mistake at its worst: his hips under the line, cm, and how his spine gives with them, joint by joint, degrees
def pk_sag(u): k=bd_e(u); return pk(hip=PK_HIP+(PK_DEEP[0]-PK_HIP)*k,bend=np.array(PK_DEEP[1])*k if k>0 else None)+([PK_MAT],)      # both hands down, his body straight (0), his hips sunk toward the floor (1)
def pk_feet(u):      # his feet right under his hips (0), then each set a little wider (1)
    f={}
    for s,v in(('.R',u/.48),('.L',(u-.52)/.48)): v=min(1.,max(0.,v)); f[s]=(0.,PK_NARROW+(PK_FEET-PK_NARROW)*bd_e(v),2.4*np.sin(np.pi*v)**1.5)
    k=bd_e(u); return pk(feet=f,z=PK_NARROW+(PK_FEET-PK_NARROW)*k)+([PK_MAT],)
# ---- getting there: on hands and knees, his hands where they will stay; one leg straightened back on to its toes, then the other
PK_FOURS=(9.5,77.,2.)      # on hands and knees: each knee from the middle, how far his hips are from where his toes will be, how far his hips sit back of his knees, cm
PK_TUCK=76.      # his toes tucked under there: how far his heels are up, degrees
PK_LEGS=((.06,.47),(.45,.88))      # when each leg goes back, as a part of the whole
def pk_knees():      # on hands and knees with his toes tucked: how his trunk lies, where hips, knees and feet are
    if 'fours' in _PK: return _PK['fours']
    g=pk_places(); z,hx,_=PK_FOURS; ky=bd_places()['ky']; S_=g['sho']; r=47.; D=pk_trunk(90.); P=fk(D,np.zeros(3)); r=np.linalg.norm((pk_mid(P,'upperarm01')-pk_mid(P,'upperleg01'))[:2]); L1=SEG['.R']; hz=abs(P[IDX['upperleg01.R']][2]); hy=ky+np.sqrt(L1*L1-(hz-z)**2-PK_FOURS[2]**2)-.3
    hx=S_[0]-np.sqrt(r*r-(S_[1]-hy)**2); kx=hx+PK_FOURS[2]; o=iu_foot(D,'.R',PK_TUCK); ay=iu_ball('.R')[1]+o[1]; ax=kx-np.sqrt(SEG2['.R']**2-(ay-ky)**2); _PK['fours']=dict(hip=np.array([hx,hy,0]),knee=(kx,ky,z),ball=ax-o[0],ank=(ax,ay))
    print('LOG plank from all fours: hips',(hx-0).round(1),(hy-FL).round(1),'knees',round(float(kx),1),round(float(ky-FL),1),'toes',round(float(ax-o[0]),1),'ankle up',round(float(ay-FL),1)); return _PK['fours']
def pk_into(u,z=PK_FEET):
    if u>=1: return pk(z=z,feet={s:(0.,z,0.) for s in('.R','.L')})+([PK_MAT],)
    f=pk_knees(); g=pk_places(); D1,P1=pk_body(z=z,feet={s:(0.,z,0.) for s in('.R','.L')}); h1=pk_mid(P1,'upperleg01'); S1=pk_mid(P1,'upperarm01'); w=bd_e((u-.05)/.9); v=[bd_e((u-a)/(b-a)) for a,b in PK_LEGS]; side=PK_LEAN*(np.sin(np.pi*min(1.,max(0.,(u-PK_LEGS[0][0]+.04)/(PK_LEGS[0][1]-PK_LEGS[0][0]+.04))))**2*-1+np.sin(np.pi*min(1.,max(0.,(u-PK_LEGS[1][0])/(PK_LEGS[1][1]-PK_LEGS[1][0]+.04))))**2)
    h=f['hip']+(h1-f['hip'])*w+np.array([0,0,side]); S_=g['sho']+(S1-g['sho'])*w; d=S_-h; sl=float(np.degrees(np.arctan2(d[1],np.hypot(d[0],0.)))); k=('b',None); pk_line(g['th']); D=pk_trunk(90.-sl+_PK[k]); P=fk(D,np.zeros(3)); P=fk(D,P[IDX['root']]+h-pk_mid(P,'upperleg01'))
    for s,sg,q in(('.R',1.,v[0]),('.L',-1.,v[1])):      # a leg goes back by its knee opening and the whole of it swinging, each at an even pace, so that the knee never snaps straight; it ends pointing the way it does in the plank
        H=P[IDX['upperleg01'+s]]; l1,l2=SEG[s],SEG2[s]; b0=(f['ball'],sg*f['knee'][2]); b1=(0.,sg*z); A0=pk_foot(D,s,b0,0.,PK_TUCK,-2.); pt=PK_TUCK; ank=A0
        if q>0:
            p1=halve(25.,95.,16,lambda p:np.linalg.norm(pk_foot(D,s,b1,0.,p,-2.)-H)<=pk_L(s)); A1=pk_foot(D,s,b1,0.,p1,-2.); open_=lambda A:np.arccos(np.clip((l1*l1+l2*l2-((A-H)@(A-H)))/(2*l1*l2),-1,1)); dip=lambda A:np.arctan2(H[1]-A[1],H[0]-A[0])
            o_,d_=(g_(A0)+(g_(A1)-g_(A0))*q for g_ in(open_,dip)); d_-=np.radians(PK_UP)*np.sin(np.pi*q); r=np.sqrt(l1*l1+l2*l2-2*l1*l2*np.cos(o_)); zz=A0[2]+(A1[2]-A0[2])*q-H[2]; r=np.sqrt(r*r-zz*zz); ank=np.array([H[0]-r*np.cos(d_),H[1]-r*np.sin(d_),H[2]+zz]); pt=PK_TUCK+(p1-PK_TUCK)*q
        h_,k_,a_=(P1[IDX[b+s]] for b in('upperleg01','lowerleg01','foot')); w_=unit(a_-h_); w_=unit(k_-h_-w_*((k_-h_)@w_)); kn=ik2(H,ank,l1,l2,unit(np.array([.35,-1.,0.]))*(1-q**3)+w_*q**3); D['pkpit'+s]=np.array([pt]); P=bd_leg_at(D,P,s,kn,ank,0.); pk_foot(D,s,b0,0.,pt,-2.); P=fk(D,P[IDX['root']])
    D['pk']=np.ones(1)
    for s in('.R','.L'): P=pk_flat(D,P,s)
    return D,P,[PK_MAT]
PK_LEAN=1.5; PK_UP=9.      # how far his hips go over the knee that stays while a leg goes back, cm, and how much higher that leg swings on the way, degrees: its toes clear the mat
PK_EVEN=('pkin','pkon')      # these keep their own clock
PK_ALL=('pktapa','pktapb','pksag','pkfeet','pkin','pkon')
MOVES.update(pktapa=pk_tapa,pktapb=pk_tapb,pksag=pk_sag,pkfeet=pk_feet,pkin=pk_into,pkon=lambda u:pk_into(u,PK_NARROW))
_pk_df=deform
def deform(D,P):      # whole fingers, his stomach smooth, and hands that lie flat on the mat
    X=_pk_df(D,P)
    if 'pk' not in D: return X
    X=armpit(D,P,su_fingers(D,P,cc_belly(X))); return np.stack([X[:,0],np.maximum(X[:,1],FL+.12-BD_SINK*(1-np.exp(-np.maximum(0,FL-X[:,1])/2))),X[:,2]],1)
def pk_spots(D,P):      # places the marks need: shoulders, elbows, wrists, hips and feet; his line from head to heels; the ends of a line laid across the back of his hips; what his feet stand on; and the middles of the muscles on the skin
    X=POSED['X']; big=np.argmax(WB,1); near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; r={}; T=D['root']; c=pk_mid(P,'upperleg01'); root=HEADS[IDX['root']]
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)):
        f=big==IDX['foot'+s]; h=HEADS[IDX['upperleg01'+s]]; a=HEADS[IDX['upperarm01'+s]]; b=P[IDX['foot'+s]]+D['foot'+s]@(iu_ball(s)-HEADS[IDX['foot'+s]]); w=P[IDX['wrist'+s]]; hand=X[pk_hand(s)]
        r.update({'sho'+n:P[IDX['upperarm01'+s]],'elb'+n:P[IDX['lowerarm01'+s]],'wri'+n:w,'hand'+n:P[IDX['finger3-1'+s]],'palm'+n:(w+P[IDX['finger3-1'+s]])/2,'tip'+n:P[IDX['finger3-3'+s]],'hip'+n:P[IDX['upperleg01'+s]],'ank'+n:P[IDX['foot'+s]],'heel'+n:X[f][np.argmin(RESTB[f][:,0])],'ball'+n:np.array([b[0],FL,b[2]]),'under'+n:np.array([hand[:,0].mean(),FL,hand[:,2].mean()]),'lev'+n:c+T@np.array([-10.,-7.,sg*22.]),'glu'+n:near(h+np.array([-12.,-3.,sg*2.])),'delt'+n:near(a+np.array([3.,1.,sg*7.])),'dback'+n:near(a+np.array([-4.,2.,sg*5.])),'obl'+n:near(np.array([root[0]+7.,HEADS[IDX['spine04']][1]+3.,sg*13.]))})
    a_,b_=(HEADS[IDX[b]] for b in('spine05','spine01')); r.update({'abs':near(np.array([a_[0]+14.,(a_[1]+b_[1])/2-2.,1.5])),'absf':near(np.array([a_[0]+13.,(a_[1]+b_[1])/2-2.,-6.])),'brace':near(np.array([a_[0]+8.,a_[1]+12.,12.])),'glute':near(HEADS[IDX['upperleg01.R']]+np.array([-7.,-3.,7.])),'belly':near(np.array([a_[0]+13.,a_[1]+3.,1.])),'seat':near(root+np.array([-15.,-3.,5.])),'pkhead':P[IDX['head']]+D['head']@np.array([1.,7.,0]),'pksho':pk_mid(P,'upperarm01'),'pkhip':c,'pkank':pk_mid(P,'foot'),'pkheel':(r['heelR']+r['heelL'])/2,'pktop':near(HEADS[IDX['spine01']]+np.array([-14.,4.,1.]))}); return r
