# copenhagen.py: the Copenhagen plank with the knee on a bench, a hold on each side. Read at the end of moves.py, after suitcase.py. Every name of its own starts with cg.
# He lies on his left side as in the kneeling side plank (plank.py, whose trunk, bearing arm and hand these are): chest towards +x, head towards -z. The bench runs across him, along x, past his knees: the top (right) knee and shin lie along the front half of its pad, the lower leg goes underneath it.
# Fixed: the elbow and forearm, the bench, and the top knee and shin once they are on it.
CG_MAT=('mat',-84,76,92)
CG_H,CG_T,CG_W=41.5,7.5,30.      # the bench: how high its top is, how thick its pad, how wide, cm
CG_X=(-82.,19.)      # where it starts and ends along x
CG_ON=7.      # how far on to the pad, from the edge nearest his hips, the middle of his top knee lies
CG_TW=dict(x=(-15.,14.),z=(1.6,24.),t=.62,n=3)      # the folded towel under that knee: along x from the knee, along z from the pad's edge, how thick each fold is and how many
CG_GIVE=.5      # how far knee, shin and foot press into what they lie on, cm
CG_FORE=30.; CG_CLAV=((-9.,6.),(9.,5.),(4.,36.))      # the forearm and the lower collarbone, as KP_FORE and KP_CLAV
CG_BEND=(84.,84.)      # how far the top and the bottom knee are bent once they are in place, degrees
CG_FOOT=((30.,4.),(30.,0.))      # how far each foot points, and its sole turns in: top, bottom
CG_REST=(9.,.55,1.)      # hips down: his pelvis' slope, and how much of the chest's slope his lower back and his neck have (KP_REST)
CG_SAG=(1.7,1.7)      # rolled forward, how far the lower knee and foot come down from the bench, cm
CG_HIP=.8      # hips down: how far his lower hip presses into the mat, cm; it touches rather than bears him
CG_REACH=8.      # hips down: how far forward the lower knee is of straight under him, cm
CG_EL,CG_EZ=3.6,-32.
_CG={}
cg_e=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
CJ=lambda P,b:P[IDX[b]]
cg_elbow=lambda:np.array([0.,FL+CG_EL,CG_EZ])
cg_dir=lambda el,az:np.array([np.cos(np.radians(el))*np.cos(np.radians(az)),np.sin(np.radians(el)),np.cos(np.radians(el))*np.sin(np.radians(az))])      # a direction: el degrees up, az from straight ahead round to his feet
def cg_body(tau,p,x,z,clav,roll=(0.,)*5):      # his trunk on the bearing arm; x, z: how far his shoulder is from over his elbow, ahead and towards his feet
    return kp_body(tau,p,kp_arm(x,z),-CG_FORE,clav,cg_elbow(),roll)
# ---- the two legs. Each is given by where its knee is and which way its shin points; heights come from its own skin on what it lies on
CG_LEG={s:pg_own(s,'lowerleg','upperleg02') for s in('.R','.L')}
def cg_leg(D,P,s,K,sh): f=pg_ft(s,*CG_FOOT[0 if s=='.R' else 1])(EYE3); return pg_leg(D,P,s,K+unit(sh)*(SEG2[s]-.05),K-CJ(P,'upperleg01'+s),lambda ti:ti@f)
def cg_shin(K,ay,az): dy=ay-K[1]; h=np.sqrt(SEG2['.R']**2-dy*dy); return np.array([h*np.cos(np.radians(az)),dy,h*np.sin(np.radians(az))])      # a shin whose ankle is at the height ay
CG_RISE=2.6      # hips down, the thigh slopes down over the pad's edge: how much higher the middle of the top knee is then, cm
cg_knee=lambda w:_CG['K']+np.array([0,CG_RISE*(1-w),0])
def cg_topleg(D,P,w=1.,ro=0.): K=cg_knee(w); A=_CG['A']; A=A+(1-w)*(_CG.get('A0',A)-A)+4*w*(1-w)*_CG.get('Am',0.)+ro*(_CG.get('Ar',A)-A); return cg_leg(D,P,'.R',K,cg_shin(K,A,90.+CG_BEND[0]))      # w: how far the hips are up; ro: how far they are rolled
def cg_kneeat(P,y,dx):      # the lower knee, at a height, dx ahead of the hip, as far along as the thigh is long
    H=CJ(P,'upperleg01.L'); v=SEG['.L']**2-(H[1]-y)**2-dx*dx; return np.array([H[0]+dx,y,H[2]+np.sqrt(max(v,1.))])
def cg_lowleg(D,P,w,dx=0.,up=1.,ro=0.):      # the lower leg from lying on the mat (0) to its inner side against the underside of the bench (1); up: how far his hips are up, which turns the leg a little on the mat
    (k0,a0),(k1,a1)=_CG['low'],np.array(_CG['up'])-ro*np.array(CG_SAG); kd,ad=_CG.get('low0',(k0,a0)); k0,a0=k0+(kd-k0)*(1-up),a0+(ad-a0)*(1-up); ky,ay=k0+(k1-k0)*w,a0+(a1-a0)*w; K=cg_kneeat(P,FL+ky,dx); return cg_leg(D,P,'.L',K,cg_shin(K,FL+ay,90.+CG_BEND[1]))
def cg_over(X,m=None):      # points of him above or below the pad (its rounded edge left out)
    z0=_CG['z0']; q=(X[:,2]>z0+.8)&(X[:,2]<z0+CG_W-.8)&(X[:,0]<CG_X[1]-.8); return q if m is None else q&m
def cg_hold():      # the hold, worked out once: the slope at which the top knee, resting on the towel, the top hip and his shoulders are one line; where the bench stands for it; and the heights of both legs
    if 'tau' in _CG: return _CG['tau']
    c=CG_CLAV[1]; top=FL+CG_H; ky,ay=6.8,5.; _CG.update(low=(5.5,4.6),up=(29.,30.))
    for _ in range(5):
        def off(t): P=cg_body((t,)*5,0.,0.,0.,c)[1]; return CJ(P,'upperleg01.R')[1]-SEG['.R']*np.sin(np.radians(t))-(top+ky)
        t=kp_root(lambda t:-off(t),-10.,30.); D,P=cg_body((t,)*5,0.,0.,0.,c); H=CJ(P,'upperleg01.R'); _CG['K']=K=H+SEG['.R']*np.array([0,-np.sin(np.radians(t)),np.cos(np.radians(t))]); _CG['A']=top+ay; _CG['z0']=K[2]-CG_ON; Q=cg_topleg(D,P); X=skin(D,Q)
        kn,ft=(X[cg_over(X,m)] for m in(PG_KN['.R'],PG_FT['.R'])); ky-=kn[:,1].min()-top-CG_TW['t']*CG_TW['n']+CG_GIVE+.5; ay-=ft[:,1].min()-top+CG_GIVE
    _CG['tau']=t
    for w in(0.,1.):
        k,a=_CG['up' if w else 'low']
        for _ in range(6):
            Q=cg_lowleg(D,P,w); X=skin(D,Q)
            if w: m=X[cg_over(X,CG_LEG['.L'])]; f=X[cg_over(X,PG_FT['.L'])]; u=top-CG_T; k+=u-m[:,1].max()+CG_GIVE; a+=u-f[:,1].max()+CG_GIVE; a=min(a,k+4.)
            else: k-=pg_low(D,Q,PG_KN['.L'])+CG_GIVE; a-=pg_low(D,Q,PG_FT['.L'])+CG_GIVE
            _CG['up' if w else 'low']=(k,a)
    print('LOG copenhagen: he slopes',round(t,1),'top knee',(K-[0,FL,0]).round(1),'its ankle up',round(_CG['A']-FL,1),'bench from z',round(_CG['z0'],1),'lower knee and ankle, on the mat',np.round(_CG['low'],1),'against the bench',np.round(_CG['up'],1),'lower hip up',round(CJ(P,'upperleg01.L')[1]-FL,1)); return t
def cg_short(tau,p,x,z,c,roll=(0.,)*5,w=1.): return float(np.linalg.norm(CJ(cg_body(tau,p,x,z,c,roll)[1],'upperleg01.R')-cg_knee(w))-SEG['.R'])      # how much too far the top hip is from its knee, which stays on the bench
def cg_reachz(tau,p,x,c,roll=(0.,)*5,w=1.): return kp_root(lambda z:-cg_short(tau,p,x,z,c,roll,w),-12.,16.)
def cg_prop():      # propped up, hips down: his spine bent sideways as much as lays the lower hip on the mat, his shoulder as far towards his feet as the top thigh needs
    if 'prop' in _CG: return _CG['prop']
    cg_hold(); t0,a,b=CG_REST; c=CG_CLAV[0]; lo,hi=5.,55.
    def at(q): tau=(t0,t0+(q-t0)*a,q,q*b,q*b); z=cg_reachz(tau,0.,-1.,c,w=0.); return (tau,z)+cg_body(tau,0.,-1.,z,c)
    for n in range(3):      # his lower leg and his foot on the bench first, since they pull at the skin round the hip
        for _ in range(12): q=(lo+hi)/2; tau,z,D,P=at(q); lo,hi=(q,hi) if pg_low(D,cg_lowleg(D,P,0.,CG_REACH,0.),KP_SEAT)>-CG_HIP else (lo,q)
        k,a_=_CG.get('low0',_CG['low']); _CG['A0']=_CG.get('A0',_CG['A']+CG_RISE); lo,hi=q-6.,q+6.
        for _ in range(5): _CG['low0']=(k,a_); Q=cg_lowleg(D,P,0.,CG_REACH,0.); k-=pg_low(D,Q,PG_KN['.L'])+CG_GIVE; a_-=pg_low(D,Q,PG_FT['.L'])+CG_GIVE; X=skin(D,cg_topleg(D,P,0.)); _CG['A0']-=X[cg_over(X,PG_FT['.R'])][:,1].min()-FL-CG_H+CG_GIVE
    _CG['prop']=(tau,z,CJ(P,'upperleg01.L').copy()); print('LOG copenhagen, hips down: slopes',np.round(tau,1),'shoulder towards his feet',round(z,1),'lower hip',(CJ(P,'upperleg01.L')-[0,FL,0]).round(1))
    D,P,_k=cg_up(.5); w=.5; _CG['Am']=0.
    for _ in range(4): X=skin(D,cg_topleg(D,P,w)); _CG['Am']-=X[cg_over(X,PG_FT['.R'])][:,1].min()-FL-CG_H+CG_GIVE
    D,P,_k=cg_up(1.,1.,roll=CG_ROLL); _CG['Ar']=_CG['A']
    for _ in range(4): X=skin(D,cg_topleg(D,P,1.,1.)); _CG['Ar']-=X[cg_over(X,PG_FT['.R'])][:,1].min()-FL-CG_H+CG_GIVE
    return _CG['prop']
# ---- the top arm along his body, its hand on the side of his hip (kp_set, kp_gap), which lifts it a little when the thigh comes up under it; how far out it lies is measured along each way and joined up smoothly
CG_TOP=dict(at=((-1.,16.,19.),(0.,-3.8,19.)),h=(KP_TOP[0]['h'],(.22,-.97,-.06)),pole=(-1.,.1,.55))      # where that wrist is as his pelvis sees it, hips down and hips up: with the hips up his side is long enough for the arm to lie along it; h: which way the hand points, down his thigh once they are up
CG_WAIST=4.      # while the top leg is lifted, how much nearer his waist that hand is, out of the thigh's way, cm
CG_HANDS=dict(lie=(0.,.5,1.),leg=(0.,.2,.3,.36,.42,.5,.6,.7,.8,1.),press=(0.,.15,.3,.45,.6,.75,.88,1.),roll=(0.,.5,1.))
def cg_arm(D,P,way,q):      # way, q: which move he is in and how far
    s='.R'; c,R=ss_mid(P,'upperleg01'),D['root']; E=kp_set(D,0); w=dict(lie=0.,leg=0.,press=cg_e((q-.25)/.75),roll=1.)[way]; both=lambda k:np.array(CG_TOP[k][0])*(1-w)+np.array(CG_TOP[k][1])*w; set_hand(E,s,R@unit(both('h')),R@unit(np.array(KP_TOP[0]['n'])))
    for n in SUHA: D[n+s]=E[n+s].copy()
    d=_CG.get(('dz',way)); d=0. if d is None else float(np.interp(q+min(.08,q,1-q)*np.linspace(-1,1,9) if way in('leg','press') else q,CG_HANDS[way],d).mean()); return arm_place(D,P,s,c+R@(both('at')+[0,CG_WAIST*cg_e(q/.3)*cg_e((1-q)/.35) if way=='leg' else 0,d]),R@unit(np.array(CG_TOP['pole'])))
def cg_hands():
    if ('dz','lie') in _CG: return
    for w,f in dict(lie=lambda q:cg_prone(q),leg=lambda q:cg_prone(1.,q),press=lambda q:cg_up(q),roll=lambda q:cg_up(1.,1.,roll=CG_ROLL*q)).items():
        n=len(CG_HANDS[w]); _CG[('dz',w)]=d=np.zeros(n)
        for _ in range(3): d-=[kp_gap(*f(q)[:2])+KP_PRESS for q in CG_HANDS[w]]
        print('LOG copenhagen,',w+': his top hand is',d.round(1),'further out than its number')
    e=_CG[('dz','lie')]; g=_CG[('dz','leg')]; p=_CG[('dz','press')]; o=_CG[('dz','roll')]; g[0]=e[-1]; g[-1]=p[0]; o[0]=p[-1]
cg_kit=lambda:[CG_MAT,('cgbench',_CG['z0'])]
# ---- the moves
CG_ROLLS=(1.,.9,.7,.5,.4)      # the mistake: how much of the roll each part of his trunk has
def cg_up(u,low=0.,breath=0.,roll=0.):      # hips down (0) to up (1), the lower knee on the mat; low: that leg lifted to the bench (1)
    t=cg_hold(); tau0,z0,_=_CG.get('prop') or cg_prop(); cg_hands() if 'Ar' in _CG else None; w=cg_e(u); tau=tuple((1-w)*np.array(tau0)+w*t); c=tuple((1-w)*np.array(CG_CLAV[0])+w*np.array(CG_CLAV[1])); rl=tuple(np.array(CG_ROLLS)*roll); x=-1.*(1-w); z=cg_reachz(tau,0.,x,c,rl,w) if u<1 or roll else 0.
    D,P=cg_body(tau,0.,x,z,c,rl); P=cg_topleg(D,P,w,roll/CG_ROLL); P=cg_lowleg(D,P,cg_e(low),CG_REACH*(1-w),w,roll/CG_ROLL); P=kp_hand(D,P,'.L',-CG_FORE); P=cg_arm(D,P,*(('roll',roll/CG_ROLL) if roll else ('press',w))); D['cg']=np.ones(1)
    if breath: D['breath']=np.array(float(breath))
    return D,P,cg_kit()
CG_WAY=((-30.,14.,90.),(31.,22.,116.),(37.,57.,150.))      # the top leg before it is on the bench: drawn up on the mat in front of him; lifted; coming round over the pad. Its thigh up from level, its thigh and its shin round from straight ahead, degrees
def cg_prone(v,leg=0.):      # lying on his side, head on his hand (0), to propped up on the forearm (1), as kp_prone; leg: the top leg from the mat in front of him (0) on to the bench (1)
    cg_hold(); tau1,z1,H=cg_prop(); cg_hands(); lu=kp_len('.L')[0]; w=cg_e(v); d1=kp_arm(-1.,z1); th0,ph0,be0=KP_PILLOW; th1=np.degrees(np.arcsin(-d1[1])); ph1=np.degrees(np.arctan2(-d1[2],d1[0])); th=th0+(th1-th0)*w; ph=ph0+(ph1-ph0)*w; be=be0+(-CG_FORE-be0)*cg_e(v*1.05); d=kp_flat(th,ph); c=tuple((1-w)*np.array(CG_CLAV[2])+w*np.array(CG_CLAV[0])); t0,a,b=CG_REST; y=FL+CG_EL+lu*np.sin(np.radians(th)); g=cg_e(v*1.4)
    def at(q): tau=(t0,t0+(q-t0)*a,q,q*b*g+(q+KP_DOWN[0])*(1-g),q*b*.9*g+(q+KP_DOWN[1])*(1-g)); return kp_body(tau,0.,d,be,c,H,by='hip')
    if v>=1: D,P=kp_body(tau1,0.,d1,-CG_FORE,c,H,by='hip')
    else:
        lo,hi=-25.,60.
        for _ in range(18): q=(lo+hi)/2; lo,hi=(q,hi) if CJ(at(q)[1],'upperarm01.L')[1]<y else (lo,q)
        D,P=at(q)
    P=cg_swing(D,P,leg); P=cg_lowleg(D,P,0.,CG_REACH,0.); P=kp_hand(D,P,'.L',be); P=cg_arm(D,P,*(('leg',leg) if leg else ('lie',w))); D['cg']=np.ones(1); return D,P,cg_kit()
def cg_swing(D,P,q):      # the top leg on its way: a smooth road through CG_WAY to the bench, the first and last of it from and on to its own skin
    if q>=1: return cg_topleg(D,P,0.)
    H=CJ(P,'upperleg01.R'); K=cg_knee(0.); v=unit(K-H); sh=cg_shin(K,_CG['A0'],90.+CG_BEND[0]); end=(np.degrees(np.arcsin(v[1])),np.degrees(np.arctan2(v[2],v[0])),90.+CG_BEND[0]); s1=np.degrees(np.arcsin(sh[1]/SEG2['.R']))
    if 'sw' not in _CG:      # on the mat in front of him: the knee and the foot let down on to it
        e,s0=CG_WAY[0][0],-2.
        for _ in range(6): k=H+SEG['.R']*cg_dir(e,CG_WAY[0][1]); Q=cg_leg(D,P,'.R',k,cg_dir(s0,CG_WAY[0][2])*SEG2['.R']); de=pg_low(D,Q,PG_KN['.R'])+CG_GIVE; e-=np.degrees(de/SEG['.R']); s0-=np.degrees((pg_low(D,Q,PG_FT['.R'])+CG_GIVE-de)/SEG2['.R'])
        _CG['sw']=(e,s0)
    e,s0=_CG['sw']; pts=np.array([(e,*CG_WAY[0][1:],s0),(*CG_WAY[1],2.),(*CG_WAY[2],5.),(*end,s1)]); r=cg_road(pts,cg_e(q)); return cg_leg(D,P,'.R',H+SEG['.R']*cg_dir(r[0],r[1]),cg_dir(r[3],r[2])*SEG2['.R'])
def cg_road(p,t):      # through the points one after the other, no corner at any of them (Catmull-Rom)
    n=len(p)-1; x=min(max(t,0.),1.)*n; i=min(int(x),n-1); f=x-i; a,b=p[max(i-1,0)],p[min(i+2,n)]; m0,m1=(p[i+1]-a)/2,(b-p[i])/2; m0=m0*(i>0); m1=m1*(i<n-1); return (2*f**3-3*f*f+1)*p[i]+(f**3-2*f*f+f)*m0+(-2*f**3+3*f*f)*p[i+1]+(f**3-f*f)*m1
def cglie(u): return cg_prone(u)      # lying to propped up, the top knee still on the mat in front of him
def cgleg(u): return cg_prone(1.,u)      # that knee lifted on to the bench
def cgpress(u): return cg_up(u)      # the top knee pressed down, the hips up, the lower knee still on the mat
def cglow(u): return cg_up(1.,u)      # and the lower leg lifted to meet the bench
def cghold(u): return cg_up(1.,1.,.8*u)      # the hold: breathed out (0) to breathed in (1)
CG_ROLL=50.
def cgroll(u): return cg_up(1.,1.,roll=CG_ROLL*cg_e(u))      # the mistake: his hips rolled forward
def cgdown(u): return cg_up(1.-u,1.-min(1.,u*1.6))      # the end: the lower leg, then the hips, down
CG_CLOCK=((cglie,.6,3.4),(cgleg,3.8,6.8),(cgpress,7.3,9.3),(cglow,9.3,10.8),(None,10.8,11.))
def cgin(u):
    t=u*CG_CLOCK[-1][2]; q=[c for c in CG_CLOCK if c[0] and t>=c[1]] or [CG_CLOCK[0]]; f,a,b=q[-1]; return f(min(1.,max(0.,(t-a)/(b-a))))
CG_ALL=('cglie','cgleg','cgpress','cglow','cghold','cgroll','cgdown','cgin')
MOVES.update(cglie=cglie,cgleg=cgleg,cgpress=cgpress,cglow=cglow,cghold=cghold,cgroll=cgroll,cgdown=cgdown,cgin=cgin)
# ---- skin on what it lies on, and the bench
_cg_df=deform
def deform(D,P):      # the top leg flat on the pad, the lower one flat against its underside; nothing of him under the mat
    X=_cg_df(D,P)
    if 'cg' not in D: return X
    X=su_fingers(D,P,X); z0=_CG['z0']; top=FL+CG_H; e=np.minimum(np.minimum(X[:,2]-z0,z0+CG_W-X[:,2]),CG_X[1]-X[:,0]); r=2.4; dn=np.where(e<r,r-np.sqrt(np.clip(r*r-(r-np.clip(e,0,r))**2,0,None)),0.); m=(e>0); Y=X[:,1].copy(); a=m&pg_own('.R','upperleg','lowerleg','foot','toe')&(Y>top-CG_T+1.5); Y[a]=np.maximum(Y[a],top-dn[a]+.05); b=m&pg_own('.L','upperleg','lowerleg','foot','toe'); Y[b]=np.minimum(Y[b],top-CG_T+dn[b]-.05); return np.stack([X[:,0],np.maximum(Y,FL+.17),X[:,2]],1)
def cg_towel():      # folded in three on the pad, pressed down where his knee and shin lie on it
    X=_C['X']; w=CG_TW; k=_CG['K']; nx,nz=59,47; gx=np.linspace(*w['x'],nx)+k[0]; gz=np.linspace(*w['z'],nz)+_CG['z0']; GX,GZ=np.meshgrid(gx,gz,indexing='ij'); leg=pg_own('.R','upperleg','lowerleg'); q=quadsB; ta=BVHTree.FromPolygons([tuple(x) for x in X],q[leg[q].all(1)].tolist()); T=w['t']*w['n']; B=FL+CG_H; C=np.full((nx,nz),99.)
    for i in range(nx):
        for j in range(nz): h=ta.ray_cast(Vector((GX[i,j],B-3.,GZ[i,j])),Vector((0,1,0)),30)[0]; C[i,j]=h[1] if h is not None else 99.
    sink=np.clip(B+T-C+.1,0,T-.35); k0=sink.copy()
    for _ in range(14): p=np.pad(sink,1,mode='edge'); sink=np.maximum(k0,.97*(p[2:,1:-1]+p[:-2,1:-1]+p[1:-1,2:]+p[1:-1,:-2])/4)
    H=T-sink; V,Q=[],[]; ed=np.minimum(np.minimum(gx-gx[0],gx[-1]-gx)[:,None],np.minimum(gz-gz[0],gz[-1]-gz)[None])
    for l in range(w['n']):
        r=H/w['n']/2; o=np.array([.25,-.15,.1])[l]; m=B+r*(2*l+1); th=r*np.sqrt(np.clip(1-(1-np.clip(ed/.4,0,1))**2,0,1))*1.02; n0=sum(len(v) for v in V); G=np.stack([GX+o,m,GZ+o],2); V+=[(G+[0,1,0]*th[:,:,None]).reshape(-1,3),(G-[0,1,0]*th[:,:,None]).reshape(-1,3)]
        I=n0+np.arange(nx*nz).reshape(nx,nz); J=I+nx*nz; f=lambda I:(I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]); Q+=np.stack(f(I),-1).reshape(-1,4).tolist(); a,b,c,d=f(J); Q+=np.stack([a,d,c,b],-1).reshape(-1,4).tolist()
    return np.concatenate(V),Q
_cg_mk=make
def make(props,iron,chrome,pad):      # ('cgbench', where its near edge is): a padded top on a flat plate, a post and a foot at each end, nothing between them for his lower leg to meet; and the towel on it
    out=_cg_mk([p for p in props if p[0]!='cgbench'],iron,chrome,pad)
    for p in props:
        if p[0]!='cgbench': continue
        z0=p[1]; z1=z0+CG_W; z=(z0+z1)/2; x0,x1=CG_X; y=FL+CG_H-CG_T; out+=box((x0,y+.9,z0),(x1,FL+CG_H,z1),pad,2.4)+box((x0+3,y,z0+2.5),(x1-3,y+1.6,z1-2.5),iron,.4)
        for x in(x0+6,x1-6): out+=box((x-2.4,FL+3,z-2.6),(x+2.4,y+.6,z+2.6),iron,.6)+box((x-2.6,FL,z0+4),(x+2.6,FL+4.4,z1-1),iron,1.)
        out+=_cg_mk([('towel',[cg_towel()])],iron,chrome,pad)
    return out
CG_GROIN=(73.,80.5)      # his red fades out between these heights on the standing figure, on the thigh, before it gets to the groin; sooner towards the middle of him
def cg_keep(): y=_H[:,1]+.9*np.clip(4.5-_H[:,2],0,5); x=np.clip((y-CG_GROIN[0])/(CG_GROIN[1]-CG_GROIN[0]),0,1); return np.where(_H[:,1]>CG_GROIN[0]-4,1-x*x*(3-2*x),1.)      # joints.py's paint
def cg_spots(D,P):      # places the marks need
    j=lambda b:P[IDX[b]]; mid=lambda b:(j(b+'.R')+j(b+'.L'))/2; on=lambda x:np.array([x[0],FL,x[2]]); sr,sl,hr,hl=j('upperarm01.R'),j('upperarm01.L'),j('upperleg01.R'),j('upperleg01.L'); b=unit(hr-hl); a=unit(sr-sl)
    r={'cgKnee':j('lowerleg01.R'),'cgHip':hr,'cgSho':sr,'cgKneeL':j('lowerleg01.L'),'cgHipL':hl,'cgShoL':sl,'cgElb':j('lowerarm01.L'),'cgElbF':on(j('lowerarm01.L')),'cgHipMid':mid('upperleg01'),'cgShoMid':mid('upperarm01'),'cgHipUp':hr+b*13,'cgHipLow':hl-b*9,'cgShoUp':sr+a*6,'cgHead':j('head')+D['head']@np.array([0,19.,0]),'cgUnder':on(hl),'cgHand':j('finger3-1.R'),'cgElbR':j('lowerarm01.R'),'cgWristL':j('wrist.L'),'cgPad':_CG['K']+np.array([0,FL+CG_H+2-_CG['K'][1],6.]),'cgKneeIn':j('lowerleg01.R')+np.array([5.,-4.5,-1.]),'cgTowel':np.array([_CG['K'][0]+9,FL+CG_H+2,_CG['z0']+17]),'cgKneeUp':j('lowerleg01.R')*.78+hr*.22+np.array([0,7.,0]),'cgLegLow':j('lowerleg01.L')*.7+j('foot.L')*.3-np.array([0,6.,0]),'cgAdd':hr*.70+j('lowerleg01.R')*.30+D['upperleg02.R']@np.array([3.,0,-8.5])}
    return {k:np.asarray(v,float) for k,v in r.items()}
