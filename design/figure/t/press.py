# press.py: the dumbbell floor press. Read at the end of moves.py. The body (floor_lie) is the bridge's, lying still; his arms, the hands closing on the dumbbells and the dumbbells themselves are here.
# Arms are given by where the upper arm and the forearm point. x is towards his feet, y up, z out to his right.
WIDE_MAT=('mat',-112,108,52)      # wide enough for both elbows
PFEET=7.      # his feet a little further from his hips than in the bridge, cm
AB=(16.,25.); FLARED=82.      # how far his upper arms are from his sides, degrees: by his hips, pressing; and flared wide, the thing not to do
TOP_E=74.      # how upright the upper arm is at the top: with the forearm back over the shoulder, the elbow looks long and soft, never locked or bent backwards (measure.py)
GIRD=.22      # how much of the arm's movement his shoulder blade follows: they stay on the floor
_F={}
ease=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
def frame_of(ax,n): ax=unit(ax); n=unit(n-(n@ax)*ax); return np.stack([ax,np.cross(n,ax),n],1)
def arm_set(D,P,s,d1,d2,gird=None):      # the arm along these two directions, rolled so the elbow bends the way his does
    H,E_,W_=(HEADS[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); a,b=unit(E_-H),unit(W_-E_); n,m=np.cross(a,b),np.cross(d1,d2); R1,R2=frame_of(d1,m)@frame_of(a,n).T,frame_of(d2,m)@frame_of(b,n).T; T=D['spine01']; sw=aim(T,T@a,d1)
    D['clavicle'+s]=T.copy(); D['shoulder01'+s]=slerp(T,sw,GIRD if gird is None else gird); D['upperarm01'+s]=slerp(sw,R1,.5); D['upperarm02'+s]=R1; D['lowerarm01'+s]=R2.copy(); D['lowerarm02'+s]=R2.copy(); return fk(D,P[IDX['root']])
def arm_ik(D,P,s,wr,pole,gird=None):      # the same, the wrist put at a place and the elbow towards pole
    for _ in range(4): H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); P=arm_set(D,P,s,unit(k-H),unit(wr-k),gird)
    return P
HB_=lambda s:['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING
def hand_shape(s,g,op=(6,10,6,4)):      # each bone of the hand as turned from the wrist: g 0 open, 1 shut round a handle; every joint bends by its own share
    if ('op',s) not in _F: Q={'wrist'+s:EYE3}; curlset(Q,s,*op); _F['op',s]={n[:-2]:m for n,m in Q.items()}
    G_,O_=closed(s)[0],_F['op',s]; r={'wrist':EYE3,**{f'metacarpal{i}':slerp(EYE3,G_[f'metacarpal{i}'],g) for i in range(1,5)}}
    for i in range(1,6):
        a=b=c=EYE3
        for j in(1,2,3): n=f'finger{i}-{j}'; c=c@slerp(a.T@O_[n],b.T@G_[n],g); a,b=O_[n],G_[n]; r[n]=c
    return r
def shut_on(D,P,s,ax,g=1.):      # his hand on a handle that points along ax, thumb towards ax, the wrist as straight as that allows; gives the middle of the handle too
    sg=1. if s=='.R' else -1.; _,c,a=closed(s); h,kn=HAND[s]['hd'],HAND[s]['kn']; a=a*np.sign(a@kn); fw=unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]]); W_=basis(ax,fw)@basis(a,h).T
    for n,m in hand_shape(s,g).items(): D[n+s]=W_@m
    settle(D,P,s); P=fk(D,P[IDX['root']]); return P,P[IDX['wrist'+s]]+W_@c
def floor_lie():      # on his back, knees bent, feet flat
    if 'lie' not in _F: D,P=bridge_at(0); P=feet_at(D,P,(_B['ax']+PFEET,)*2); D['fp']=np.ones(1); _F['lie']=(D,P)
    D,P=_F['lie']; return {k:v.copy() for k,v in D.items()},P.copy()
ARMB=('upperarm01','upperarm02','lowerarm01','lowerarm02')
def arm_low(D,P,s): m=_F.setdefault(('arm',s),np.isin(np.argmax(WB,1),[IDX[b+s] for b in ARMB])&(RESTB[:,1]<HEADS[IDX['upperarm01'+s]][1]-9)); return skin(D,P,RESTB[m],WB[m])[:,1].min()
way=lambda s,ab,e:np.array([np.cos(np.radians(ab))*np.cos(np.radians(e)),np.sin(np.radians(e)),(1. if s=='.R' else -1.)*np.sin(np.radians(ab))*np.cos(np.radians(e))])
PRESSIN=.35      # how far the flesh of a resting arm gives, cm
def rest_e(ab,ps,be):      # how the upper arm slopes when it rests on the floor, the forearm raised ps degrees and pointing be degrees out
    k=(round(ab,1),round(ps,1),round(be,1))
    if ('e',)+k not in _F:
        def off(e): D,P=floor_lie(); P=arm_set(D,P,'.R',way('.R',ab,e),way('.R',be,ps)); return arm_low(D,P,'.R')>=FL-PRESSIN
        _F[('e',)+k]=halve(-40,30,11,off)
    return _F[('e',)+k]
def hold_at(D,P,s,ab,e,d2,ax,g=1.): P=arm_set(D,P,s,way(s,ab,e),d2); return shut_on(D,P,s,np.array(ax,float),g)
def db_(c,ax): return('db',c,unit(np.array(ax,float)),(0,0,1.))
def press_at(u,ab=None,sway=0.):      # the press: upper arms resting on the floor, forearms straight up (0), to long arms, the dumbbells over his shoulders (1)
    ab=AB[1] if ab is None else ab; D,P=floor_lie(); e0=rest_e(ab,90.,ab); pr=[]
    for s in('.R','.L'):
        l1,l2=(np.linalg.norm(HEADS[IDX[b+s]]-HEADS[IDX['lowerarm01'+s]]) for b in('upperarm01','wrist')); e=e0+(TOP_E-e0)*u; back=np.degrees(np.arcsin(l1*np.cos(np.radians(e))/l2*min(1.,max(0.,u))**2.2)); d2=way(s,ab,90.+back); P,c=hold_at(D,P,s,ab,e,d2,(-1.,0,0)); pr.append(db_(c,(-1.,0,0)))
    return D,P,pr+[WIDE_MAT]
def hip_grip():      # lying, both hands shut on the dumbbells that stand beside his hips: how high the forearm is, so that they stand on the floor
    if 'ps' not in _F:
        def high(ps): D,P=floor_lie(); _,c=hold_at(D,P,'.R',AB[0],rest_e(AB[0],ps,BESIDE),way('.R',BESIDE,ps),(0,1.,0)); return c[1]>=FL+L_DB/2+.05
        _F['ps']=halve(0,40,10,high); print('LOG press: forearm by his hip raised',round(_F['ps'],1),'upper arm slopes',round(rest_e(AB[0],_F['ps'],BESIDE),1),'at the bottom',round(rest_e(AB[1],90.,AB[1]),1))
    return _F['ps']
BESIDE=3.      # by his hips the forearms point a little out, so the dumbbells stand clear of him, degrees
def press_lift(u):      # the dumbbells from beside his hips (0) to his chest (1, where the press starts): his upper arms stay on the floor and his elbows bend
    D,P=floor_lie(); p0=hip_grip(); ps=p0+(90-p0)*u; ab=AB[0]+(AB[1]-AB[0])*ease(u); be=BESIDE+(AB[1]-BESIDE)*u; e=rest_e(ab,ps,be); t=np.radians(90+90*u); ax=(np.cos(t),np.sin(t),0); pr=[]
    for s in('.R','.L'): P,c=hold_at(D,P,s,ab,e,way(s,be,ps),ax); pr.append(db_(c,ax))
    return D,P,pr+[WIDE_MAT]
OUT_=8.5      # his open hands come to the handles from this far out, cm
G0=.35      # his hands come to the handles already half round, so no finger meets a head of the dumbbell
def standing():      # the dumbbells on end beside his hips, before he takes them, and his hands on them
    if 'stand' not in _F: _F['stand']=press_lift(0.)
    return _F['stand']
def press_take(u):      # his open hands beside the dumbbells (0), closed on the handles (1)
    D1,P1,pr=standing(); D,P=floor_lie(); x,g=ease(u/.55),G0+(1-G0)*ease((u-.4)/.6)
    for s,sg in(('.R',1.),('.L',-1.)):
        H,E_=(P1[IDX[b+s]] for b in('upperarm01','lowerarm01')); P=arm_ik(D,P,s,P1[IDX['wrist'+s]]+np.array([-1.5,.5,sg*OUT_])*(1-x),E_+np.array([0,-.6*(1-x),sg*2.*(1-x)])-H)
        for n,m in hand_shape(s,g).items(): D[n+s]=D1['wrist'+s]@m
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return D,P,pr
PSIT=(60.,52.,37.,19.,-8.); PWHEN=((0,.42),(.05,.30),(.18,.10),(.30,0),(.36,0))      # sat between the dumbbells: how far each part leans back; rolling down: how long each part waits, and how long before the end it is there
KNEEH=(-10.,8.3,.4,-19.); KPOLE=(-.4,-1.,1.)      # his hands on his knees: the wrists from the knee joint (towards him, up, out), cm, and how the hands slope, degrees; which way the elbows point
def press_sit(u):      # sat between the dumbbells, hands on his thighs (0); then rolled down on to his back, lowest part first, and his open hands beside the handles (1, where press_take(0) starts)
    D1,P1,pr=_F.setdefault('open',press_take(0.)); th,hd=_B['down'],_B['hddown']; end=lying(th,hd); a=[p+(q-p)*ease((u-w)/(1-w-v)) for p,q,(w,v) in zip(PSIT,end,PWHEN)]; root=P1[IDX['upperleg01.R']]
    D=trunk_at(*a,end[5]); P=fk(D,np.zeros(3)); h='upperleg01.R'; ON_=BACK+SEATED+('spine04','head'); P=P+np.array([root[0]+9.5*np.radians(end[0]-a[0])-P[IDX[h]][0],FL-1.1-low(D,P,ON_),0])
    for _ in range(3): P=feet_at(D,P,(_B['ax']+PFEET,)*2); P=P+np.array([0,FL-1.1-low(D,P,ON_),0])
    P=feet_at(D,P,(_B['ax']+PFEET,)*2); D['fp']=np.ones(1); w=ease((u-.12)/.78)
    for s,sg in(('.R',1.),('.L',-1.)):
        k=P[IDX['lowerleg01'+s]]; q=np.radians(KNEEH[3]); hd_=unit(np.array([np.cos(q),np.sin(q),-.12*sg])); W0=basis(hd_,np.array([np.sin(q),-np.cos(q),-.1*sg]))@basis(HAND[s]['hd'],HAND[s]['pn']).T; W1=D1['wrist'+s]; W_=slerp(W0,W1,ease(w*1.1))
        a_=k+np.array(KNEEH[:3])*[1,1,sg]; b_=P1[IDX['wrist'+s]]; wr=a_+(b_-a_)*w+np.sin(np.pi*w)*np.array([-ARC[2],ARC[0],ARC[1]*sg]); H=P[IDX['upperarm01'+s]]; pole=(1-w)*np.array(KPOLE)*[1,1,sg]+w*(P1[IDX['lowerarm01'+s]]-P1[IDX['upperarm01'+s]]+np.array([0,-2.*(1-w),0])); P=arm_ik(D,P,s,wr,pole)
        for n,m in hand_shape(s,G0*w).items(): D[n+s]=W_@m
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return D,P,pr
ARC=(5.,11.,7.)      # on the way from his thighs to the dumbbells his hands pass over and round them, and stay near him, cm
def flared(u): return press_at(0.,AB[1]+(FLARED-AB[1])*u)      # upper arms on the floor, from tucked in (0) to out wide (1)
FALL=.42      # of each bounced rep, dropping
def bounced(u):      # two reps bounced off the floor: dropped, and thrown back up. lesson.py eases every part in and out, so that is undone here: a bounce turns sharply
    x=.5-np.sin(np.arcsin(1-2*min(1.,max(0.,u)))/3); t=(x*2)%1 if x<1 else 1.; h=1-(t/FALL)**2 if t<FALL else 1-(1-(t-FALL)/(1-FALL))**2; return press_at(h)
MOVES.update(press=press_at,presslift=press_lift,presstake=press_take,presssit=press_sit,flared=flared,bounced=bounced)
