# extrot.py: the side-lying external rotation. Read at the end of moves.py, after plank.py (the way he lies) and incline.py (the hand on the dumbbell). Every name of its own starts with xr.
# He lies on his left side, his chest towards +x, his head towards -z, his feet towards +z; the working arm is the right one, on top. Lying there is worked out once (xr_lie): in a rep nothing moves but the right arm.
# The working arm is given by four numbers: how far the upper arm is lifted off the towel, how far the elbow is bent, how far the forearm is turned up from level (its hinge is the upper arm's own length), and how far his shoulder is shrugged.
XR_MAT=('mat',-62,72,196)
XR_DB=(4.2,19.,3.9)      # a light dumbbell: how thick, how long, how long each head is, cm
XR_LOW,XR_TOP=-42.,20.      # the forearm at the bottom, in front of his stomach, and at the top, a little above level, degrees from level
XR_BEND=102.      # how far the elbow is bent: the flesh of the two parts of his arm then stands at a right angle, give or take ten degrees (measure.py), and looks it from in front
XR_GAP=2.3      # how much of the towel is left under his arm, cm
XR_FWD=.10      # how far the upper arm points forward of along his side
XR_FLEX,XR_KNEE=62.,110.      # how far his hips and his knees are bent, degrees
XR_SINK=(1.8,1.6)      # how far his hip, and his lower shoulder and ribs, press into the mat, cm
XR_HEAD=1.6      # how far his head sinks into the cushion, cm
XR_ARM=(6.,118.)      # the lower arm on the mat in front of him: which way its upper part and its forearm point, 0 straight ahead, 90 to his head
XR_CLAV=(2.,24.)      # that shoulder's collarbone: away from his ear, and forward, degrees
XR_SHRUG,XR_SLIDE=62.,3.4      # the mistake: how far the working collarbone lifts, and how much steeper that leaves the upper arm, its elbow still on the towel, degrees
XR_LAID,XR_LIFT,XR_DOWN=(2.,30.,-22.),(11.,34.,-39.),(0.,30.,-17.)      # before: the arm long, the dumbbell by his thigh; the elbow lifted for the towel; the elbow down on it: upper arm off the towel, elbow's bend, forearm from level
_XR={}
xr_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
def xr_legs(D,P):      # both legs, knees bent in front of him, one on the other, the lower one on the mat
    H=KJ(P,'upperleg01.L'); f,b=np.radians(XR_FLEX),np.radians(XR_KNEE-XR_FLEX); sh=np.array([-np.sin(b),0,np.cos(b)]); ky,ay=5.6,4.6; ft=pg_ft('.L',22.,0.)(EYE3)
    kn=lambda H,s,y,az:H*[1,0,1]+np.array([0,y,0])+np.sqrt(SEG[s]**2-(H[1]-y)**2)*np.array([np.sin(az),0,np.cos(az)]); an=lambda K,s,y:K*[1,0,1]+np.array([0,y,0])+np.sqrt(SEG2[s]**2-(K[1]-y)**2)*sh
    for _ in range(4): K=kn(H,'.L',FL+ky,f); A=an(K,'.L',FL+ay); Q=kp_leg(D,P,'.L',K,A,ft); ky-=pg_low(D,Q,PG_KN['.L'])+KP_GIVE; ay-=pg_low(D,Q,PG_FT['.L'])+KP_GIVE
    P=Q; H2=KJ(P,'upperleg01.R'); K2=kn(H2,'.R',K[1]+KP_KNEES[0],f); A2=an(K2,'.R',A[1]+KP_ANKS); return kp_leg(D,P,'.R',K2,A2,pg_ft('.R',22.,0.)(EYE3))
def xr_lie():      # hip and shoulder down on the mat, the lower arm in front, the head level with his spine: the slope of his trunk is whatever lays both down
    if 'lie' not in _XR:
        th=8.; hy=11.; q=0.; m=pg_own('','spine01','spine02','spine03')|pg_own('.L','shoulder','clavicle','upperarm'); lu=kp_len('.L')[0]
        def at(q,hy,th): tau=(q*.4,q*.7,q,q*.4,-1.); D=kp_trunk(tau); P=kp_down(D,'.L',kp_flat(th,XR_ARM[0]),kp_fore(XR_ARM[1]),XR_CLAV); return D,xr_legs(D,fk(D,np.array([0,FL+hy,0])-KJ(P,'upperleg01.L')))
        for _ in range(14):
            D,P=at(q,hy,th); hy-=pg_low(D,P,KP_SEAT)+XR_SINK[0]; D,P=at(q,hy,th); q-=1.1*(pg_low(D,P,m)+XR_SINK[1]); D,P=at(q,hy,th); th=np.degrees(np.arcsin(np.clip((KJ(P,'upperarm01.L')[1]-kp_ey()[0])/lu,-.5,.6)))
        P=kp_hand(D,P,'.L',XR_ARM[1]); P=xr_legs(D,P); hd=pg_own('','head')&(RESTB[:,1]>HEADS[IDX['head']][1]+3); _XR['pil']=(KJ(P,'head').copy(),pg_low(D,P,hd)+XR_HEAD); D['xr']=np.zeros(5); _XR['lie']=(D,P); print('LOG lying on his side: slope',round(q,1),'hip',round(hy,1),'lower arm down',round(float(th),1),'cushion',round(_XR['pil'][1],1),'shoulders',(KJ(P,'upperarm01.L')-[0,FL,0]).round(1),(KJ(P,'upperarm01.R')-[0,FL,0]).round(1),'lower seat, chest',round(pg_low(D,P,KP_SEAT),2),round(pg_low(D,P,m),2))
    D,P=_XR['lie']; return {k:v.copy() for k,v in D.items()},P.copy()
def xr_arm(up,bend,th,shrug=0.,towel=True):      # up: degrees the upper arm is above where it lies on the towel
    D,P=xr_lie(); s='.R'; a=np.radians(xr_rest()+up+XR_SLIDE*shrug); d1=unit(np.array([XR_FWD,np.sin(a),np.cos(a)])); ex=np.array([1.,0,0]); ex=unit(ex-(ex@d1)*d1); ey=np.cross(d1,ex); b,t=np.radians(bend),np.radians(th); d2=np.cos(b)*d1+np.sin(b)*(np.cos(t)*ex+np.sin(t)*ey)
    P=arm_set(D,P,s,d1,d2,.12)
    if shrug: P=yt_girdle(D,P,s,0.,XR_SHRUG*shrug)
    P,db=ip_hold(D,P,s,unit(-d1+(d1@d2)*d2)); D['xr']=np.array([shrug,up,bend,th,float(towel)]); return D,P,[XR_MAT,('xrcushion',*_XR['pil']),db+XR_DB]+([('xrtowel',)] if towel else [])
def xr_rest():      # how far above level his upper arm points when the towel is under his elbow, found once
    if 'rest' not in _XR:
        def gap(a): _XR['rest']=a; D,P,_=xr_arm(0.,XR_BEND,0.); X=skin(D,P); return xr_gap(X)
        _XR['rest']=halve(-25.,35.,13,lambda a:gap(a)>=XR_GAP); print('LOG the upper arm on the towel: above level',round(_XR['rest'],1),'gap',round(gap(_XR['rest']),2))
    return _XR['rest']
XR_ARMS=pg_own('.R','upperarm','lowerarm','wrist','meta','finger'); XR_BODY=~(XR_ARMS|pg_own('','clavicle','shoulder','head','neck')|pg_own('.L','upperarm','lowerarm','wrist','meta','finger'))
def xr_gap(X):      # how far the lower half of his upper arm and his elbow are above his side, straight down, cm
    B=X[XR_BODY]; q=X[pg_own('.R','upperarm02','lowerarm01')&(np.linalg.norm(RESTB-HEADS[IDX['lowerarm01.R']],axis=1)<8)]; c=q[:,[0,2]].mean(0); B=B[(np.abs(B[:,[0,2]]-c)<16).all(1)]; g=99.
    for x in q[::2]:
        d=np.hypot(B[:,0]-x[0],B[:,2]-x[2]); n=d<2.5
        if n.any(): g=min(g,x[1]-B[n][:,1].max())
    return float(g)
def xr_elb():      # where that elbow lies all through the rep
    if 'elb' not in _XR: _XR['elb']=xr_arm(0.,XR_BEND,XR_LOW)[1][IDX['lowerarm01.R']].copy()
    return _XR['elb']
# ---- the towel, folded in three, and the cushion
XR_TOWEL=dict(x=(-9.,7.),z=(-11.,6.5),t=1.15,n=3)      # how far it reaches round his elbow, along x and along him; how thick each fold is, and how many, cm
def xr_towel(X,P):      # lies on his side as cloth does and is pressed down where the arm lies on it; shrugged, the elbow drags it most of the way along
    w=XR_TOWEL; nx,nz=43,47; e=xr_elb(); e=e+[0,0,.45*min(0.,P[IDX['lowerarm01.R']][2]-e[2]+.3)]; gx=np.linspace(*w['x'],nx)+e[0]; gz=np.linspace(*w['z'],nz)+e[2]; GX,GZ=np.meshgrid(gx,gz,indexing='ij'); c=2.; vx,vz=(np.sign(G-(g[0]+g[-1])/2)*np.maximum(np.abs(G-(g[0]+g[-1])/2)-(g[-1]-g[0])/2+c,0) for G,g in((GX,gx),(GZ,gz))); f=np.maximum(np.abs(vx),np.abs(vz))/np.maximum(np.hypot(vx,vz),1e-6); f=np.where((vx!=0)&(vz!=0),1-f,0); GX,GZ=GX-vx*f,GZ-vz*f; q=quadsB; tb=BVHTree.FromPolygons([tuple(x) for x in X],q[XR_BODY[q].any(1)].tolist()); ta=BVHTree.FromPolygons([tuple(x) for x in X],q[XR_ARMS[q].all(1)].tolist()); B=np.full((nx,nz),np.nan); C=np.full((nx,nz),99.)
    for i in range(nx):
        for k in range(nz):
            x,z=GX[i,k],GZ[i,k]; h=tb.ray_cast(Vector((x,FL+80,z)),Vector((0,-1,0)),120)[0]; B[i,k]=h[1] if h is not None else np.nan
            h=ta.ray_cast(Vector((x,B[i,k] if h is not None else FL,z)),Vector((0,1,0)),60)[0]; C[i,k]=h[1] if h is not None else 99.
    B=np.where(np.isnan(B),FL,B); S0=B.copy()
    for _ in range(160): p=np.pad(S0,1,mode='edge'); S0=np.maximum(B+.12,(p[2:,1:-1]+p[:-2,1:-1]+p[1:-1,2:]+p[1:-1,:-2])/4)      # it spans his hollows
    T=w['t']*w['n']; sink=np.clip(S0+T-C+.25,0,T-.5); k0=sink.copy()
    for _ in range(14): p=np.pad(sink,1,mode='edge'); sink=np.maximum(k0,.97*(p[2:,1:-1]+p[:-2,1:-1]+p[1:-1,2:]+p[1:-1,:-2])/4)
    H=T-sink; V,Q=[],[]; dx=np.minimum(gx-gx[0],gx[-1]-gx)[:,None]; dz=np.minimum(gz-gz[0],gz[-1]-gz)[None]; ed=np.minimum(dx,dz)
    for l in range(w['n']):
        r=H/w['n']/2; o=np.array([.2,-.1,.1])[l]; m=S0+r*(2*l+1); th=r*np.sqrt(np.clip(1-(1-np.clip(ed/.62,0,1))**2,0,1))*1.02; n0=sum(len(v) for v in V); G=np.stack([GX+o,m,GZ+o],2); V+=[(G+[0,1,0]*th[:,:,None]).reshape(-1,3),(G-[0,1,0]*th[:,:,None]).reshape(-1,3)]
        I=n0+np.arange(nx*nz).reshape(nx,nz); J=I+nx*nz; a,b,c,d=(lambda I:(I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]))(I); Q+=np.stack([a,b,c,d],-1).reshape(-1,4).tolist(); a,b,c,d=(lambda I:(I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]))(J); Q+=np.stack([a,b,c,d],-1).reshape(-1,4).tolist()
    return np.concatenate(V),Q
XR_PIL=dict(x=(-23.,13.),z=(-19.,8.),r=8.)      # the cushion round his head joint
_xr_mk=make
def make(props,iron,chrome,pad):
    out=_xr_mk([p for p in props if not p[0].startswith('xr')],iron,chrome,pad)
    for p in props:
        if p[0]=='xrcushion':      # only his head and neck press into it
            h,top=p[1],p[2]; w=XR_PIL; X=_C['X']; _C['X']=np.where(pg_own('','head','neck')[:,None],X,X+[0,500.,0]); out+=softbox((h[0]+w['x'][0],FL,h[2]+w['z'][0]),(h[0]+w['x'][1],FL+top-1.6,h[2]+w['z'][1]),iron,w['r'],2.2,6.,44); _C['X']=X
        if p[0]=='xrtowel': V,F=xr_towel(_C['X'],_C['P']); out+=_xr_mk([('wstowel',V,F)],iron,chrome,pad)
    return out
# ---- the moves
XR_AT=lambda u:XR_LOW+(XR_TOP-XR_LOW)*float(u)
def xrturn(u): return xr_arm(0.,XR_BEND,XR_AT(u))      # the rep: the forearm in front of his stomach (0), a little above level (1)
def xrshrug(u): return xr_arm(0.,XR_BEND,XR_AT(1.),float(u))      # at the top, his shoulder down (0), and drawn up to his ear (1)
def xrlie(u): return xr_arm(*XR_LAID,0.,False)      # lying ready, his arm along him, no towel yet
xr_mix=lambda a,b,w:tuple(x+(y-x)*w for x,y in zip(a,b))
def xrtuck(u): return xr_arm(*xr_mix(XR_LIFT,XR_DOWN,xr_ez(u)))      # the towel is on his side; his elbow comes down on it
def xrbend(u): a,b=xr_ez(u),xr_ez((u-.35)/.65); return xr_arm(0.,XR_DOWN[1]+(XR_BEND-XR_DOWN[1])*a,XR_DOWN[2]+(XR_LOW-XR_DOWN[2])*b)      # and bends to a right angle, the dumbbell in front of his stomach
MOVES.update(xrturn=xrturn,xrshrug=xrshrug,xrlie=xrlie,xrtuck=xrtuck,xrbend=xrbend)
_xr_df=deform
def deform(D,P):
    X=_xr_df(D,P)
    if 'xr' not in D: return X
    X=armpit(D,P,X); k=float(D['xr'][0])
    H,E_,A=(P[IDX[b+'.R']] for b in('upperarm01','lowerarm01','wrist')); u,f=unit(E_-H),unit(A-E_); g=xr_ez((np.degrees(np.arccos(np.clip(u@f,-1,1)))-60)/60)      # the point of a bent elbow (the triceps extension's)
    if g: t=unit(.55*u-f); v=X-E_; q=v@t; m=np.exp(-(np.linalg.norm(v-q[:,None]*t,axis=1)/TR_TIPS[1])**2)*np.clip(q/2,0,1)*(np.linalg.norm(v,axis=1)<14); X=X+(TR_TIPS[0]*g*m)[:,None]*t
    if k:
        q=yt_neck()*k*(RESTB[:,2:]>0)
        for _ in range(60): X=X+.6*q*(nbr(X)-X)
    X=np.stack([X[:,0],np.maximum(X[:,1],FL+.12),X[:,2]],1); _C['X']=X; _C['P']=P; return X
def xr_spots(D,P):      # places the marks need: the working shoulder, elbow, wrist, dumbbell; his ear and the top of that shoulder; the hinge's line; the back of the shoulder and the upper back, on the skin
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; j=lambda b:P[IDX[b+'.R']]; e=j('lowerarm01'); r={'xrSho':j('upperarm01'),'xrElb':e,'xrWri':j('wrist'),'xrDb':np.array(PROPS['w']),'xrEar':P[IDX['head']]+D['head']@np.array([0,6.,8.5]),'xrTop':near(HEADS[IDX['upperarm01.R']]+np.array([0,5.,2.])),'xrOut':near(HEADS[IDX['upperarm01.R']]+np.array([1.,1.,6.])),'xrDelt':near(HEADS[IDX['upperarm01.R']]+np.array([-6.,0,3.])),'xrBlade':near(np.array([HEADS[IDX['spine01']][0]-12.,HEADS[IDX['upperarm01.R']][1]-6.,7.])),'xrHip':j('upperleg01'),'xrHead':P[IDX['head']],'xrPil':np.array([_XR['pil'][0][0]+XR_PIL['x'][1],FL+6.,_XR['pil'][0][2]+4.]),'xrTow':xr_elb()+np.array([XR_TOWEL['x'][1]-3.,-7.,XR_TOWEL['z'][1]-2.]),'xrElbS':near(HEADS[IDX['lowerarm01.R']]+np.array([-2.,0,4.])),'xrNck':near(HEADS[IDX['upperarm01.R']]+np.array([1.,5.5,-2.]))}
    e0=xr_elb(); l=float(np.linalg.norm(j('wrist')-e))+17.
    for n in range(13): a=np.radians(XR_LOW+(XR_TOP-XR_LOW)*n/12); r[f'xrarc{n}']=e0+l*np.array([np.cos(a),np.sin(a),0.])
    return {k:np.asarray(v,float) for k,v in r.items()}
