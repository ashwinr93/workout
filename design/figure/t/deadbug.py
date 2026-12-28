# deadbug.py: the dead bug. Read at the end of moves.py, after press.py, whose arms (arm_set) and hands (hand_shape) it uses. His trunk is the bridge's, lying still with the lower back flat on the mat; only his arms and legs move.
# Each arm and leg is given by how far it has gone, 0 (arm straight up over the shoulder, knee over the hip at a right angle) to 1 (reached out, hovering).
HOVER=10.      # the lowest of his hand and of his heel above the floor at the end of the reach, cm: "a few inches"
SOFT_=34.      # how far the elbow joint is bent: his base mesh's arm looks straight at that (measure.py)
ARM_OUT=(1.,7.)      # how far each arm points out to the side, straight up and reached back: beside the ear, clear of it
OVER_G=(.22,.42); OVER_C=(0.,.20)      # how much of the arm's movement the shoulder blade and the collarbone follow, straight up and reached back
KNEE_=3.      # the straight leg's knee stays this soft, degrees
TOES=(66.,70.)      # how the foot points, degrees from standing, knee over hip and leg out: an easy foot, toes towards the ceiling
_D={}
SOFTH,SIDEBY,THUMBIN=.5,1.2,.55      # an open hand: how much of a hanging hand's bend its fingers keep, how far their spread is closed, how far the thumb comes in
def easy_hand(s,soft=None,by=None):      # fingers long and side by side, softly bent (the sumo deadlift's empty hand, opened): each bone's turn from the wrist
    k_=('hand',s,soft,by); soft=SOFTH if soft is None else soft; by=SIDEBY if by is None else by
    if k_ not in _D:
        H=HAND[s]; Q={'wrist'+s:EYE3,**{f'metacarpal{i}{s}':EYE3 for i in range(1,5)}}; ax=np.cross(H['hd'],H['pn']); f=su_spread(s); lean=su_skin(s)['sg']*su_skin(s)['f'][3]['fan']*.6; R=SU_REST; t=lambda q:np.degrees(np.arctan2((q@H['hd'])@ax,(q@H['hd'])@H['hd'])); turn=lambda d:min((about(H['pn'],d),about(H['pn'],-d)),key=lambda q:abs(t(q)+d))
        for i in range(2,6):
            for k in(1,2,3): Q[f'finger{i}-{k}{s}']=about(ax,soft*sum(R['curl'][i][:k]))@turn(by*f[i]+lean)
        a,o,b=R['thumb']; sg=np.sign(f[1])
        for k,m in((1,.45),(2,1.),(3,1.5)): Q[f'finger1-{k}{s}']=about(ax,soft*(o*min(1,m)+b*max(0,m-1)*2))@turn(sg*a*THUMBIN*min(1.,.4+.6*m))
        _D[k_]={n[:-2]:m for n,m in Q.items()}
    return _D[k_]
def bug_arm(D,P,s,u,th=None):      # one arm at u; th: how far it has swung back past straight up, degrees, instead
    sg=1. if s=='.R' else -1.; th=(_D['arm'] if 'arm' in _D else 88.)*u if th is None else th; k=min(1.,max(0.,th/88.)); o=np.radians(ARM_OUT[0]+(ARM_OUT[1]-ARM_OUT[0])*k)
    to=lambda a:np.array([-np.sin(np.radians(a))*np.cos(o),np.cos(np.radians(a))*np.cos(o),sg*np.sin(o)]); f=.47; d1,d2=to(th-SOFT_*f),to(th+SOFT_*(1-f)); P=arm_set(D,P,s,d1,d2,OVER_G[0]+(OVER_G[1]-OVER_G[0])*k)
    T=D['spine01']; a=unit(HEADS[IDX['lowerarm01'+s]]-HEADS[IDX['upperarm01'+s]]); D['clavicle'+s]=slerp(T,aim(T,T@a,d1),OVER_C[0]+(OVER_C[1]-OVER_C[0])*k); W_=basis(to(th+SOFT_*(1-f)*.75),(0,0,-sg))@basis(HAND[s]['hd'],HAND[s]['pn']).T
    for n,m in easy_hand(s).items(): D[n+s]=W_@m
    P=fk(D,P[IDX['root']]); settle(D,P,s); return fk(D,P[IDX['root']])
def bug_leg(D,P,s,u):      # one leg at u: the thigh goes from upright to nearly level, the shin stays nearly level
    e=_D.get('leg',92.); th,sh,ft=180+(e-180)*u,90+(e-KNEE_-90)*u,TOES[0]+(TOES[1]-TOES[0])*u; c=s[1]; R=stand(); turn(R,['pelvis'],D['root']@stand()['pelvis'].T); turn(R,['femur'+c],rz(th)); turn(R,['tibia'+c],rz(sh)); turn(R,['foot'+c],rz(ft)); Q=rotations(R,None)
    for b in('upperleg01','upperleg02','lowerleg01','lowerleg02','foot'): D[b+s]=Q[b+s]
    return fk(D,P[IDX['root']])
def lowest(D,P,s,*b): X=skin(D,P); return X[np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.endswith(s) and n.startswith(b)])][:,1].min()
def bug(aR=0.,aL=0.,lR=0.,lL=0.):
    if 'arm' not in _D:      # how far each reaches so that it hovers: worked out once
        D,P=floor_lie(); D.pop('fp',None)
        def hand(m): d={k:v.copy() for k,v in D.items()}; return lowest(d,bug_arm(d,P.copy(),'.R',1.,m),'.R','wrist','meta','finger')<FL+HOVER
        def heel(m): d={k:v.copy() for k,v in D.items()}; _D['leg']=m; return lowest(d,bug_leg(d,P.copy(),'.R',1.),'.R','foot')>FL+HOVER
        _D['arm']=halve(60,110,11,hand); _D['leg']=halve(75,110,11,heel); print('LOG dead bug: arm back',round(_D['arm'],1),'leg',round(_D['leg'],1))
    D,P=floor_lie(); D.pop('fp',None); D['bug']=np.ones(1)
    for s,a,l in(('.R',aR,lR),('.L',aL,lL)): P=bug_arm(D,P,s,a); P=bug_leg(D,P,s,l)
    return D,P
BMAT=('mat',-142,112,46)      # long enough for the reach
def bug_a(u): return bug(aR=u,lL=u)+([BMAT],)      # one arm and the opposite leg
def bug_b(u): return bug(aL=u,lR=u)+([BMAT],)      # the other two
def bug_feet(u):      # lying, arms up: his feet lifted from the floor one after the other (1, where bug_a(0) starts)
    D1,P1=bug(); D0,_=floor_lie()
    for s,w in(('.L',ease(u/.52)),('.R',ease((u-.48)/.52))):
        for b in('upperleg01','upperleg02','lowerleg01','lowerleg02','foot'): D1[b+s]=slerp(D0[b+s],D1[b+s],w)
    return D1,fk(D1,P1[IDX['root']]),[BMAT]
def bug_sit(u):      # sat, hands on his thighs (0); rolled down on to his back, lowest part first, his arms coming to point straight up (1, where bug_feet(0) starts)
    D1,P1,_=_D.setdefault('lain',bug_feet(0.)); th,hd=_B['down'],_B['hddown']; end=lying(th,hd); a=[p+(q-p)*ease((u-w)/(1-w-v)) for p,q,(w,v) in zip(PSIT,end,PWHEN)]; root=P1[IDX['upperleg01.R']]
    D=trunk_at(*a,end[5]); P=fk(D,np.zeros(3)); h='upperleg01.R'; ON_=BACK+SEATED+('spine04','head'); P=P+np.array([root[0]+9.5*np.radians(end[0]-a[0])-P[IDX[h]][0],FL-1.1-low(D,P,ON_),0])
    for _ in range(3): P=feet_at(D,P,(_B['ax']+PFEET,)*2); P=P+np.array([0,FL-1.1-low(D,P,ON_),0])
    P=feet_at(D,P,(_B['ax']+PFEET,)*2); D['bug']=np.ones(1); w=ease((u-.10)/.85)
    for s,sg in(('.R',1.),('.L',-1.)):
        k=P[IDX['lowerleg01'+s]]; q=np.radians(KNEEH[3]); hd_=unit(np.array([np.cos(q),np.sin(q),-.12*sg])); W0=basis(hd_,np.array([np.sin(q),-np.cos(q),-.1*sg]))@basis(HAND[s]['hd'],HAND[s]['pn']).T; W1=D1['wrist'+s]; W_=slerp(W0,W1,w)
        a_=k+np.array(KNEEH[:3])*[1,1,sg]; b_=P1[IDX['wrist'+s]]; H=P[IDX['upperarm01'+s]]; wr=a_+(b_-a_)*w+np.sin(np.pi*w)*np.array([3.,9.,1.*sg]); pole=(1-w)*np.array(KPOLE)*[1,1,sg]+w*(P1[IDX['lowerarm01'+s]]-(P1[IDX['upperarm01'+s]]+P1[IDX['wrist'+s]])/2)/4.
        far=np.linalg.norm(P1[IDX['wrist'+s]]-P1[IDX['upperarm01'+s]]); d=wr-H; wr=H+d*min(1.,far/np.linalg.norm(d)); P=arm_ik(D,P,s,wr,pole)      # never further than a soft arm reaches
        for n,m in easy_hand(s).items(): D[n+s]=W_@m
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return D,P,[BMAT]
def armpit(D,P,X):      # the fold under a hanging arm opens as the arm goes overhead: the skin there is drawn smooth between ribs and arm instead of carrying the fold up with it
    for s,sg in(('.R',1.),('.L',-1.)):
        a=unit(P[IDX['lowerarm01'+s]]-P[IDX['upperarm01'+s]]); up=np.degrees(np.arccos(np.clip(a@-unit(P[IDX['neck01']]-P[IDX['spine03']]),-1,1))); g=np.clip((up-75)/60,0,1)
        if g<=0: continue
        if ('pit',s) not in _D:
            c=HEADS[IDX['upperarm01'+s]]+np.array([0,-8.,-2.*sg]); r=np.linalg.norm((RESTB-c)*[1,.8,1],axis=1); q=np.clip((17-r)/8,0,1); q=q*q*(3-2*q)
            for _ in range(3): q=.5*q+.5*nbr(q[:,None])[:,0]
            _D['pit',s]=q[:,None]
        q=_D['pit',s]*g
        for _ in range(PIT_N): X=X+.6*q*(nbr(X)-X); X=X-PIT_M*q*(nbr(X)-X)      # in and back out again, so the arm and the chest keep their size
    return X
PIT_N,PIT_M=40,.57
_df2=deform
MATGIVE=.5      # how far he sinks into the mat, cm
def deform(D,P):      # lying still, his back rests on the mat all along, lower back too: his skin there settles on to it, and what would sink in is pressed flat, as flesh is
    X=_df2(D,P)
    if 'bug' not in D or D['bug'][0]<=0: return X
    X=armpit(D,P,su_fingers(D,P,X)); w=float(D['bug'][0]); m=_D.setdefault('trunk',WB[:,[i for n,i in IDX.items() if n in('root','spine05','spine04','spine03','spine02','spine01') or n.startswith(('pelvis','shoulder','clavicle'))]].sum(1)); a,b=P[IDX['spine01']][0]-14,P[IDX['root']][0]+3; g=np.linspace(a,b,28); q=(m>.55)&(np.abs(X[:,2])<13); Y=X[q]
    e=np.array([Y[np.abs(Y[:,0]-x)<2.2][:,1].min(initial=FL+9)-FL+MATGIVE for x in g]); e=running(np.clip(e,0,4.5),2)*np.clip(np.minimum(g-a,b-g)/6,0,1); d=np.interp(X[:,0],g,e,0,0)*np.clip(1-(X[:,1]-FL-2.)/11,0,1)*np.clip(m*1.6-.3,0,1); X=X.copy(); X[:,1]-=w*d
    all_=np.clip(1-sum(WB[:,IDX[n]] for n in KEEP if n.startswith(('foot','wrist','meta','finger')))*2,0,1); under=np.maximum(0,FL-MATGIVE-X[:,1]); X[:,1]+=w*all_*under; return X
def running(r,b): k=np.exp(-.5*(np.arange(-3*b,3*b+1)/b)**2); return np.convolve(np.pad(r,3*b,mode='edge'),k/k.sum(),'valid')
MOVES.update(buga=bug_a,bugb=bug_b,bugfeet=bug_feet,bugsit=bug_sit)
