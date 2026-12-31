# ohp.py: the barbell overhead press, standing. Read at the end of moves.py. The bar is barbell.py's, the rack rack.py's, the steps and the shut hand bbsquat.py's. Every name of its own starts with obp.
# He faces +x, into the rack; his ankles stand at x 0 while he presses, a step back from it.
OBP_ST,OBP_TO=16.,12.      # each ankle from the middle, so that his feet are about shoulder-width apart; toes turned out, degrees
OBP_R=17.5      # the plates' radius
OBP_Z=29.      # the middle of each fist from the middle of the bar: just outside his shoulders (their outsides are 24 out)
OBP_HIP=(2.6,(2.,.8))      # his hips ahead of his ankles, cm; how far his shins and thighs lean, stood
_OBP={}
obp_e=su_sez
obp_mix=lambda v,t:np.array(v[0],float)+(np.array(v[1],float)-np.array(v[0],float))*t
# ---- his body
def obp_trunk(le=0.,nk=0.,hd=0.,arch=0.):      # le: how far his trunk leans forward from the hips; nk: how far his neck goes back, his face staying level; hd: his face turned up; arch: his lower back bent back, degrees
    R=stand(); turn(R,['pelvis','lumbar','thorax']+ARM('R')+ARM('L'),rz(-le)); turn(R,['lumbar'],rz(.6*arch)); turn(R,['thorax']+ARM('R')+ARM('L'),rz(arch)); D=rotations(R,None)
    for n,w in(('neck01',.55),('neck02',1.),('neck03',1.),('head',0.)): D[n]=rz(nk*w+hd*(1 if n=='head' else .3))@D[n]
    D['obp']=np.array([nk]); D['bbl']=np.ones(1); D['feet']=np.array([OBP_TO]); return D
def obp_stand(feet,le=0.,hip=None,sway=0.,sag=0.,**k):      # stood on two feet wherever they are, as bbsquat.py's bbsq_stand
    f=[feet[s][0] for s in('.R','.L')]; m=(f[0]+f[1])/2; x,z=m[0]+(OBP_HIP[0] if hip is None else hip),m[2]+sway
    far=lambda y:max(np.linalg.norm(np.array([x,y,z+sg*10.8])-np.array([*feet[s][0]]))/(SEG[s]+SEG2[s]) for s,sg in(('.R',1.),('.L',-1.)))
    y=halve(FL+50,FL+110,20,lambda y:far(y)>=.9992)-sag-(f[0]-f[1])[0]**2/4/150.; D=obp_trunk(le,**k); P=bbsq_shift(D,x,y,z)
    for s in('.R','.L'): plant(D,P,s,np.array(feet[s][0]),feet[s][1],0.,feet[s][2])
    return D,fk(D,P[IDX['root']])
def obp_feet(x=0.,st=None,to=None): return {s:(np.array([x,FL+AY,sg*(OBP_ST if st is None else st)]),OBP_TO if to is None else to,0.) for s,sg in(('.R',1.),('.L',-1.))}
# ---- his arms: bbsquat.py's shut hand, with the shoulder girdle rising as an arm goes overhead
def obp_arm(D,P,s,d1,d2,gird,blade,up): P=bbsq_arm(D,P,s,d1,d2,gird,0.); return yt_girdle(D,P,s,blade,up)
OBP_L=lambda s:[np.linalg.norm(HEADS[IDX[b+s]]-HEADS[IDX['lowerarm01'+s]]) for b in('upperarm01','wrist')]
def obp_fist(D,P,s,c,z,a,pole,gird,blade,up,g=1.,at=None):      # one hand shut on a level bar at c, z along it. a: how far the palm is turned back round the bar from fingers straight up, degrees; pole: which way his elbow points, or at: the place it is nearest to
    sg=1. if s=='.R' else -1.; G_,wr=bbsq_grip(s,0.); h=bbl_open(s,g,0.,0.) if g<1 else None; l1,l2=OBP_L(s); F_=su_frame(180.+a); w=np.array(c,float)+[0,0,sg*z]+F_@wr-np.array([.8*(1-g),0,0])
    for _ in range(9): H=P[IDX['upperarm01'+s]]; k=ik2(H,w,l1,l2,pole if at is None else np.array(at)-H); P=obp_arm(D,P,s,unit(k-H),unit(w-k),gird,blade,up)
    W_=F_@G_['wrist']
    for n in['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING: D[n+s]=F_@G_[n] if h is None else W_@h[n] if n in h else W_
    if g<1:
        for j in(1,2,3): D[f'finger1-{j}'+s]=rz(-BBSQ_DOWN*(1-g))@D[f'finger1-{j}'+s]
    settle(D,P,s); return fk(D,P[IDX['root']])
def obp_under(D,P,c,z,dx,ez,gird,blade,up):      # the palm's turn and the way his elbow points that put his right elbow dx ahead of the bar and ez from the middle
    s='.R'; _,wr=bbsq_grip(s,0.); l1,l2=OBP_L(s)
    for _ in range(6):
        H=P[IDX['upperarm01.R']]; E_=np.array([c[0]+dx,0,ez]); E_[1]=H[1]-np.sqrt(l1*l1-(E_[0]-H[0])**2-(ez-H[2])**2); w=lambda a:np.array(c)+[0,0,z]+su_frame(180.+a)@wr; a=halve(0,140,18,lambda a:np.linalg.norm(w(a)-E_)>=l2); P=obp_arm(D,P,s,unit(E_-H),unit(w(a)-E_),gird,blade,up)
    H=P[IDX['upperarm01.R']]; n=unit(w(a)-H); p=E_-H; return a,unit(p-(p@n)*n)
def obp_both(D,P,c,a,pole,gird,blade,up,g=1.,at=None):
    for s,m in(('.R',np.ones(3)),('.L',np.array([1,1,-1.]))): P=obp_fist(D,P,s,c,OBP_Z,a,None if pole is None else np.array(pole)*m,gird,blade,up,g,None if at is None else np.array(at)*m)
    return P
# ---- the press
OBP_H=6.      # at the bottom the bar is this far above his shoulder joints as he stands: at his collarbones, resting on his upper chest and the fronts of his shoulders
OBP_ELB=(0.,22.)      # his right elbow then: ahead of the bar, and from the middle
OBP_GIRD=((.2,-6.,-12.),(.5,6.,20.))      # bottom and top: how much of the arm's movement his shoulder blade follows, how far his collarbones are back, and up
OBP_BODY=((0.,-3.2,7.,0.),(.10,-4.4,18.,0.),(.21,-6.,32.,2.),(.38,-6.,33.,7.),(.54,-4.6,26.,7.),(.72,-1.8,9.,2.),(.88,.3,1.,0.),(1.,.8,-1.,0.))      # how far through the press (obprep's u); how far his trunk leans forward; how far his neck is back; his face turned up: back out of the bar's way before it gets there, then through under it
OBP_LAG=1.3      # the bar starts a little after his head
OBP_BOW=2.4      # how far forward the bar goes round his face, cm
OBP_X=5.      # at the top it is this far ahead of his ankles: over the middle of his feet
OBP_LONG=1.4      # his arms look straight but are never locked
OBP_UPPOLE=np.array([.62,-.5,.5])      # which way his elbows point with his arms up
OBP_BACK=8.      # how far his wrists are bent back overhead
OBP_ON=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('spine','shoulder','clavicle','upperarm01','neck'))])&(np.abs(RESTB[:,2])<24)
def obp_stood(v,**k):      # his body, v of the way through the press
    if 'body' not in _OBP: q=np.array(OBP_BODY); _OBP['body']=[bbsq_spline(q[:,0],q[:,i]) for i in(1,2,3)]
    le,nk,hd=(f(v) for f in _OBP['body']); return obp_stand(obp_feet(),le,nk=nk,hd=hd,**k)
def obp_low():      # where the bar's middle is when it rests on him, how far his palms are turned back, where his right elbow points
    if 'low' not in _OBP:
        x=OBP_X+6.
        for _ in range(4):
            D,P=obp_stood(0.); c=np.array([x,P[IDX['upperarm01.R']][1]+OBP_H,0]); a,p=obp_under(D,P,c,OBP_Z,*OBP_ELB,*OBP_GIRD[0]); P=obp_both(D,P,c,a,p,*OBP_GIRD[0]); X=deform(D,P); x-=float(bbl_near(X[OBP_ON],c,np.array([0,0,1.]),OBP_R).min())
        _OBP['low']=(c,a,p); print('LOG press: bar at the bottom',c.round(1),'over the floor',round(c[1]-FL,1),'palm back',round(a,1),'elbow points',p.round(2))
    return _OBP['low']
def obp_high():      # how high it is with his arms straight, and how far his palms are turned back
    if 'high' not in _OBP:
        y=obp_low()[0][1]+55.; L=long_arm(HEADS,'.R')-OBP_LONG; s='.R'; G_,wr=bbsq_grip(s,0.); a=10.
        for _ in range(6):
            D,P=obp_stood(1.); P=obp_both(D,P,np.array([OBP_X,y,0]),a,OBP_UPPOLE,*OBP_GIRD[1]); H,W_,E_=(P[IDX[b+s]] for b in('upperarm01','wrist','lowerarm01')); d=W_-H; y+=np.sqrt(L*L-d[0]**2-d[2]**2)-d[1]; a+=OBP_BACK-np.degrees(np.arcsin(np.clip(unit(W_-E_)@(D['wrist'+s]@HAND[s]['pn']),-1,1)))
        _OBP['high']=(y,a); print('LOG press: overhead',round(y-FL,1),'over the floor, palm back',round(a,1))
    return _OBP['high']
def obp_way(v): c=obp_low()[0]; return np.array([c[0]+(OBP_X-c[0])*obp_e((v-.25)/.75)+OBP_BOW*np.sin(np.pi*min(1.,v/.62))**2,c[1]+(obp_high()[0]-c[1])*v,0])      # the bar's middle, v of the way up
def obp_lift(D,P,c,v,g=1.):      # both hands on the bar at c, his arms as they are v of the way up
    _,a0,p0=obp_low(); a1=obp_high()[1]; w=(1-v)**2.2; k=obp_e((v-.15)/.85); p=unit(p0*(1-v)**1.5+OBP_UPPOLE*(1-(1-v)**1.5)); return obp_both(D,P,c,a1+(a0-a1)*w,p,*obp_mix(OBP_GIRD,k),g)
def obp_kit(D,c,rack=False): D['obpc']=np.array(c,float); return[bbl_bar(c,(0,0,1.),OBP_R)]+([obp_rack()] if rack else [])
def obprep(u): v=u**OBP_LAG; D,P=obp_stood(u); c=obp_way(v); P=obp_lift(D,P,c,v); return D,P,obp_kit(D,c)
# ---- the mistake
OBP_LINE=7.5      # the line the bar should keep to, seen from the side
OBP_WRONG,OBP_OUT=.56,17.      # how far through the press he is by then; how far in front of its line the bar has gone
def obpdrift(u):      # from his chest (0) up and forward, his head left behind (1)
    w=OBP_WRONG*u; v=w**OBP_LAG; D,P=obp_stood(min(w,.40)); c=obp_way(v)+np.array([OBP_OUT*obp_e(u)-1.*u,0,0]); P=obp_lift(D,P,c,v); return D,P,obp_kit(D,c)
# ---- the Focus and the brace: the bar at his chest
OBP_SLACK=(-2.,14.,8.)      # before he squeezes: his trunk leans this much further back, his lower back is this hollow, his hips are this far ahead
def obp_held(a,le=0.,arch=0.,hip=0.):      # the bar carried on his upper chest while the rest of him moves; a: his feet
    q=OBP_BODY[0]; D,P=obp_stand(a,q[1]+le,hip=OBP_HIP[0]+hip,nk=q[2]-.6*le,arch=arch); return D,P
def obp_carry(D,P):      # where the bar's middle is on him, wherever his chest is
    if 'on' not in _OBP: E,Q=obp_stood(0.); _OBP['on']=E['spine01'].T@(obp_low()[0]-Q[IDX['spine01']])
    return P[IDX['spine01']]+D['spine01']@_OBP['on']
def obpsqueeze(u): k=1-obp_e(u); D,P=obp_held(obp_feet(),OBP_SLACK[0]*k,OBP_SLACK[1]*k,OBP_SLACK[2]*k); c=obp_carry(D,P)-np.array([.5*k,0,0]); P=obp_lift(D,P,c,0.); return D,P,obp_kit(D,c)
# ---- the rack
OBP_AWAY=48.      # how far he steps back from it
OBP_DROP=6.6      # how far the hooks hold the bar below its place on him when he stands tall: his knees must bend to get under it, and standing up takes it clear of their lips
OBP_FAR=23.5      # how much further from it he stands before he steps in
OBP_ST0,OBP_TO0=10.5,8.      # his feet before he sets them
def obp_hung():      # the bar's middle in the hooks: where it lies on him when he stands under it with his knees bent
    if 'hung' not in _OBP: q=OBP_BODY[0]; D,P=obp_stand(obp_feet(OBP_AWAY,OBP_ST0,OBP_TO0),q[1],sag=OBP_DROP,nk=q[2]); _OBP['hung']=obp_carry(D,P); print('LOG press: hooks hold the bar',round(_OBP['hung'][1]-FL,1),'over the floor')
    return _OBP['hung'].copy()
def obp_rack(drop=0.): c=obp_hung(); return rck_at(c[0],c[1]-FL-drop,None)
def obp_reach():      # the turn of his hands on the bar in the hooks, at arm's length
    if 'reach' not in _OBP: D,P=obp_before(); _OBP['reach']=bbsq_fist(D,P,'.R',obp_hung(),OBP_Z,OBP_FACE,gird=.2,blade=OBP_GIRD[0][1])[1]; print('LOG press: palm back at arm\'s length',round(_OBP['reach'],1))
    return _OBP['reach']
OBP_FACE=np.array([-.12,-1.,.30])      # which way his right elbow points then
def obp_before(): return obp_stand(obp_feet(OBP_AWAY-OBP_FAR,OBP_ST0,OBP_TO0))
def obp_hold(D,P,k,g=1.):      # both hands on the bar in the hooks; k: 0 at arm's length, 1 with it on his chest. In between his elbows go from the one place to the other
    _,a,p=obp_low(); q=OBP_GIRD[0]; h=obp_hung()
    if 'el' not in _OBP:
        E,Q=obp_before(); Q=obp_both(E,Q,h,obp_reach(),unit(OBP_FACE),q[0],q[1],0.); e0=Q[IDX['lowerarm01.R']]; b=OBP_BODY[0]; E,Q=obp_stand(obp_feet(OBP_AWAY,OBP_ST0,OBP_TO0),b[1],sag=OBP_DROP,nk=b[2]); Q=obp_both(E,Q,h,a,p,*q); _OBP['el']=(e0,Q[IDX['lowerarm01.R']])
    e0,e1=_OBP['el']; return obp_both(D,P,h,obp_reach()*(1-k)+a*k,None if 0<k<1 else p if k else unit(OBP_FACE),q[0],q[1],q[2]*k,g,at=e0+(e1-e0)*k+np.array([0,-6.*np.sin(np.pi*k),0]) if 0<k<1 else None)
def obphooks(u): D,P=obp_before(); P=su_hang(D,P,15.); D['obpc']=obp_hung(); return D,P,[obp_rack(34.*(1-obp_e(u)))]      # stood before the empty rack: its hooks slide up to his upper chest
OBP_ARC=(-5.,10.,3.)      # how far each hand swings back, up and out on its way to the bar
def obpgrip(u):      # his hands come up from his sides to the bar (.62) and shut round it (1)
    D,P=obp_before(); r=obp_e(u/.62); g=obp_e((u-.62)/.38); E={k:v.copy() for k,v in D.items()}; Q=su_hang(E,P,15.) if r<1 else P; Q1=obp_hold(D,P,0.,g); P=Q1
    if r<1:
        for s,sg in(('.R',1.),('.L',-1.)):
            w0,w1=Q[IDX['wrist'+s]],Q1[IDX['wrist'+s]]; W_=slerp(E['wrist'+s],D['wrist'+s],obp_e(r*1.1)); h={n:slerp(E['wrist'+s].T@E[n+s],D['wrist'+s].T@D[n+s],r) for n in SUHA}; w=w0+(w1-w0)*r+np.sin(np.pi*r)*np.array(OBP_ARC)*[1,1,sg]
            for b in SU_ARMB: D[b+s]=slerp(E[b+s],D[b+s],r)
            P=fk(D,P[IDX['root']]); n_,v_=unit(w0-Q[IDX['upperarm01'+s]]),Q[IDX['lowerarm01'+s]]-Q[IDX['upperarm01'+s]]; p=(1-r)*unit(v_-(v_@n_)*n_)+r*OBP_FACE*[1,1,sg]
            for n in SUHA: D[n+s]=W_@h[n]
            for _ in range(4): arm_to(D,P,s,w,pole=p); P=fk(D,P[IDX['root']])
            settle(D,P,s); P=fk(D,P[IDX['root']])
    return D,P,obp_kit(D,obp_hung(),True)
def obpin(u):      # his hands on the bar: he steps in under it, one foot and then the other, and his knees bend until it lies on his upper chest (1)
    a,b=obp_e((u-.02)/.40),obp_e((u-.36)/.40); k=obp_e((u-.10)/.86); x=lambda t:OBP_AWAY-OBP_FAR*(1-t); F_={s:(np.array([x(t),FL+AY+3.*np.sin(np.pi*t)**2,sg*OBP_ST0]),OBP_TO0,8.*np.sin(np.pi*t)**2*(1-t)) for s,sg,t in(('.R',1.,a),('.L',-1.,b))}
    q=OBP_BODY[0]; D,P=obp_stand(F_,q[1]*obp_e(u/.72),sway=-2.*np.sin(np.pi*obp_e(u/.42))+2.*np.sin(np.pi*obp_e((u-.36)/.42)),sag=OBP_DROP*k,nk=q[2]*k); P=obp_hold(D,P,k); return D,P,obp_kit(D,obp_hung(),True)
OBP_RISE=.30      # how much of 'off' is standing up out of the hooks
def obpoff(u):      # under the bar, his knees bent (0); stood up with it (.3); one step back, then the other foot beside it (1)
    w=(u-OBP_RISE)/(1-OBP_RISE); a,b=obp_e((w-.03)/.42),obp_e((w-.52)/.42); F_={s:(np.array([OBP_AWAY*(1-t),FL+AY+4.5*np.sin(np.pi*t)**2,sg*OBP_ST0]),OBP_TO0,12.*np.sin(np.pi*t)**2*(1-t)) for s,sg,t in(('.R',1.,a),('.L',-1.,b))}
    q=OBP_BODY[0]; D,P=obp_stand(F_,q[1],sway=-4.*np.sin(np.pi*obp_e(w/.48))+4.*np.sin(np.pi*obp_e((w-.49)/.5)),sag=OBP_DROP*(1-obp_e(u/OBP_RISE))+(bbsq_soft(w) if w>0 else 0.),nk=q[2]); c=obp_carry(D,P); P=obp_lift(D,P,c,0.); return D,P,obp_kit(D,c,True)
def obpset(u):      # his feet set, about shoulder-width apart: one steps out, then the other
    a,b=obp_e((u-.03)/.40),obp_e((u-.55)/.40); F_={s:(np.array([0.,FL+AY+3.4*np.sin(np.pi*t)**1.5,sg*(OBP_ST0+(OBP_ST-OBP_ST0)*t)]),OBP_TO0+(OBP_TO-OBP_TO0)*t,7.*np.sin(np.pi*t)**1.5) for s,sg,t in(('.R',1.,a),('.L',-1.,b))}
    q=OBP_BODY[0]; D,P=obp_stand(F_,q[1],sway=-2.6*np.sin(np.pi*obp_e(u/.5))+2.6*np.sin(np.pi*obp_e((u-.5)/.5)),sag=bbsq_soft(u),nk=q[2]); D['feet']=np.array([OBP_TO0+(OBP_TO-OBP_TO0)*u]); c=obp_carry(D,P); P=obp_lift(D,P,c,0.); return D,P,obp_kit(D,c)
_obp_df=deform
def deform(D,P):
    X=_obp_df(D,P)
    if 'obp' not in D: return X
    return armpit(D,P,ws_blades(D,P,X))
def obp_spots(D,P):      # places the lesson points at
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; c=np.array(D['obpc']); h=obp_hung(); q=X[np.isin(np.argmax(WB,1),[IDX['root'],IDX['pelvis.R'],IDX['upperleg01.R']])&(X[:,2]>4)&(X[:,2]<14)]; e=sum(((v-HEADS[IDX['head']])@D['head'].T+P[IDX['head']]).mean(0) for _,v in EY)/2
    m=lambda b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2; f=np.array([OBP_X,FL,0]); r={'bar':c,'hung':h,'head':P[IDX['head']]+D['head']@np.array([1.,6.,0]),'eyes':e,'glute':q[q[:,0]<q[:,0].min()+1.5].mean(0),'footM':f,'footB':np.array([(P[IDX['foot.R']][0]+P[IDX['foot.L']][0])/2-20.,FL+7.,16.]),'lineT':np.array([OBP_X,FL+216.,0]),'ankM':m('foot'),'hipM':m('upperleg01'),'shoM':m('upperarm01'),'low':obp_low()[0],'high':obp_way(1.),'chestF':near(np.array([HEADS[IDX['upperarm01.R']][0]+10.,HEADS[IDX['upperarm01.R']][1]+2.,0])),'ribF':near(np.array([HEADS[IDX['upperarm01.R']][0]+13.,HEADS[IDX['upperarm01.R']][1]-26.,4.])),'back':near(np.array([-9.,HEADS[IDX['upperarm01.R']][1]-30.,3.])),'crown':P[IDX['head']]+D['head']@np.array([1.,14.,0]),'nape':P[IDX['head']]+D['head']@np.array([-10.,7.,0]),'waist':np.array([m('upperleg01')[0],FL+112.,0])}
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)):
        S_,E_,W_,F_=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist','foot')); a_=HEADS[IDX['upperarm01'+s]]; e_=HEADS[IDX['lowerarm01'+s]]
        r.update({'sho'+n:S_,'elb'+n:E_,'wri'+n:W_,'fist'+n:c+[0,0,sg*OBP_Z],'edge'+n:near(a_+np.array([0.,1.,sg*6.])),'grip'+n:np.array([h[0],h[1],sg*24.]),'ank'+n:F_,'sole'+n:np.array([F_[0]+8.,FL,F_[2]]),'toe'+n:np.array([F_[0]+20.,FL,F_[2]+sg*4.]),'knee'+n:P[IDX['lowerleg01'+s]],'kneeF'+n:P[IDX['lowerleg01'+s]]+np.array([5.,0,0]),'plate'+n:c+[0,0,sg*(BBL_IN+6.)],'end'+n:c+[0,0,sg*BBL_LONG/2],
            'hook'+n:np.array([h[0]-3.,h[1]-3.,sg*RCK_Z]),'post'+n:np.array([h[0]+RCK_OUT,FL+RCK_TALL,sg*RCK_Z]),'low'+n:np.array([h[0]+RCK_OUT,FL+70.,sg*RCK_Z]),'delt'+n:near(a_+np.array([1.,2.,sg*5.])),'deltF'+n:near(a_+np.array([6.,0.,sg*2.])),'tri'+n:near((a_+e_)/2+np.array([-6.,0,0])),'bic'+n:near((a_+e_)/2+np.array([6.,0,0])),'ear'+n:P[IDX['head']]+D['head']@np.array([0.,6.,sg*7.5]),'hub'+n:c+[0,0,sg*(BBL_IN+9.)],'line0'+n:np.array([OBP_LINE,FL+128.,sg*(BBL_IN+9.)]),'line1'+n:np.array([OBP_LINE,FL+222.,sg*(BBL_IN+9.)])})
    return r
OBP_ALL=('obprep','obpdrift','obpsqueeze','obphooks','obpgrip','obpin','obpoff','obpset')
MOVES.update({k:globals()[k] for k in OBP_ALL})
