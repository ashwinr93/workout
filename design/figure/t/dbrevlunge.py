# dbrevlunge.py: the reverse lunge holding dumbbells. Read at the end of moves.py. Its step back and the way its knees fold are the twist lunge's (lunge.py) with numbers of its own (DL_AS); the hands shut on the dumbbells are the incline press's (ip_hold). Every name of its own starts with dl.
# He faces +x. His front foot never moves: its ankle stays over x=0. dldown: the left foot steps back, the right leg is in front (the lesson's leg); dlother: the same with the legs changed over, his mirror image, seen from the same place.
DL_AS=dict(RL_TOG=11.,RL_WIDE=12.,RL_SHIN=(6.,13.,11.),RL_BALL=-82.,RL_HEEL=(46.,62.),RL_LIFT=6.)      # feet hip-width apart, stood and stepped back; the front shin leans forward a little more than in the twist lunge, which brings his hips and his weight towards the front foot
DL_CLEAR=7.5      # the back knee stops this far above the floor, cm
DL_LEAN=(1.,6.,7.)      # how far his chest leans forward: stood, at the bottom, and how much more while the foot is in the air, degrees
DL_SIDE=(3.8,1.5)      # how far his hips go over to the front leg while the other foot is in the air, and at the bottom, cm
DL_OUT,DL_LONG=11.5,.5      # each wrist hangs this far outside its shoulder joint, so that the weight passes clear of hip and thigh; and this much short of long_arm, so the elbows aren't locked, cm
DL_CAVE,DL_DEEP=15.,.9375      # the mistake: how far the front knee falls in, cm; and how far down he is while it is shown
_DL={'rl':{}}; DL_M=np.array([1.,1.,-1.])
dl_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
def dl_as(f,*a):      # one of lunge.py's functions with this exercise's numbers
    g=globals(); new={**DL_AS,'_RL':_DL['rl']}; was={n:g[n] for n in new}; g.update(new)
    try: return f(*a)
    finally: g.update(was)
def dl_ends():      # how level the front thigh gets: until the back knee is just off the floor
    r=_DL['rl']
    if 't1' not in r:
        m=(np.argmax(WB,1)==IDX['lowerleg01.L'])|(np.argmax(WB,1)==IDX['upperleg02.L'])
        def knee(t): r['t1']=t; D,P=ss_body((*dl_as(rl_hip,1.),DL_SIDE[1]),dl_as(rl_feet,1.),SS_TIP[1],DL_LEAN[1]); return deform(D,P)[m][:,1].min()-FL
        r['t1']=halve(60.,100.,11,lambda t:knee(t)<=DL_CLEAR); x0,y0=dl_as(rl_hip,0.); r['room']=max(0.,y0-ss_heights(dl_as(rl_feet,0.),x0,{'.R':1.,'.L':.994})); print('LOG dumbbell lunge: front thigh at the bottom, degrees from hanging',round(r['t1'],1),'hips along and above the floor',(np.array(dl_as(rl_hip,1.))-[0,FL]).round(1))
def dl_body(u,cave=0.):      # stood tall, feet hip-width apart (0); one foot back and both knees bent (1)
    dl_ends(); f=dl_as(rl_feet,u); x,y=dl_as(rl_hip,.6*u+.4*dl_ez(u)); up=dl_ez(u/.16)*(1-dl_ez((u-.48)/.3)); most=ss_heights(f,x,{'.R':1.,'.L':.994})
    if u>0: most+=_DL['rl']['room']*(1-dl_ez(u/.1)); e=max(1e-6,.4*dl_ez(u/.12)); y=y-e*np.logaddexp(0,(y-most)/e)      # as lunge.py: the limit comes in little by little, or his knees jump
    k=dl_ez((u-.45)/.45); D,P=ss_body((x,y,DL_SIDE[0]*up*(1-k)+DL_SIDE[1]*k),f,SS_TIP[1]*u,DL_LEAN[0]+(DL_LEAN[1]-DL_LEAN[0])*dl_ez(u)+DL_LEAN[2]*up,cave=cave); del D['ss']; D['dl']=np.array([1.,u]); return D,P
def dl_arms(D,P):      # both arms hanging straight down from the shoulders, however his chest leans, a dumbbell in each hand, palms in
    pr=[]
    for s,sg in(('.R',1.),('.L',-1.)):
        L=long_arm(P,s)-DL_LONG; P=arm_place(D,P,s,P[IDX['upperarm01'+s]]+np.array([0,-np.sqrt(L*L-DL_OUT**2),sg*DL_OUT]),np.array([-1.,0,.15*sg])); P,db=ip_hold(D,P,s,np.array([1.,0,0])); pr.append(db)
    return P,pr
def dl_flip(D,P,pr=()):      # his mirror image: what the right side does, the left does
    o=lambda n:n[:-1]+'RL'[n[-1]=='R'] if n[-2:] in('.R','.L') else n; M=np.diag(DL_M); toe=lambda v:np.vstack([M@v[:3]@M,v[3]*DL_M,-v[4]*DL_M,v[5]]); E={n:toe(D[o(n)]) if n.startswith('toes') else M@D[o(n)]@M if np.ndim(D[n])==2 else D[n].copy() for n in D}; return E,np.array([P[IDX[o(n)]]*DL_M for n in sorted(IDX,key=IDX.get)]),[(q[0],*(np.array(v)*DL_M for v in q[1:])) for q in pr]
def dldown(u): D,P=dl_body(u); P,pr=dl_arms(D,P); return D,P,pr
def dlother(u): D,P,pr=dl_flip(*dldown(u)); D['dl']=np.array([-1.,u]); return D,P,pr
def dlcave(u):      # near the bottom: the front knee falls in (.5), then is pushed back out over his toes (1)
    D,P=dl_body(DL_DEEP,DL_CAVE*dl_ez(u/.42)*(1-dl_ez((u-.6)/.34))); P,pr=dl_arms(D,P); return D,P,pr
_dl_df=deform
def deform(D,P):      # the skin of his fingers, swept along their own middle lines (sumo.py)
    X=_dl_df(D,P); return su_fingers(D,P,X) if 'dl' in D else X
DL_ALL=('dldown','dlother','dlcave')
MOVES.update(dldown=dldown,dlother=dlother,dlcave=dlcave)
def dl_swell(o,D,P,key):      # the front leg's working muscles as they shorten, by the split squat's rule and lines (joints.py's swell_split), for whichever leg is in front
    if D['dl'][0]<0: D,P,_=dl_flip(D,P)
    def lens(D,P):
        R=D['root']; H,K,A=(P[IDX[b+'.R']] for b in('upperleg01','lowerleg01','foot')); return np.array([np.linalg.norm(H+R@np.array([-10.,6,-7])-(H+D['upperleg02.R']@np.array([-2,-10,3.]))),34+4.5*np.arccos(np.clip(unit(K-H)@unit(A-K),-1,1))])
    if 'len' not in _DL: _DL['len']=(lens(*dldown(0.)[:2])+lens(*dldown(1.)[:2]))/2
    side=SET[key][2]['side']; L=lens(D,P)/_DL['len']; g=np.zeros(NV); w=np.zeros(NV)
    for n,l,d in(('gmax',L[0],2.2),('quads',L[1],2.4)): x=mask([n],side); g+=x*3*(l**-.5-1)*d; w+=x
    for _ in range(40): g=.35*g+.65*nbf(g); w=.35*w+.65*nbf(w)
    b=np.clip(bulk(SET[key][1][0],side),0,1); push=np.clip(g/np.maximum(w,1e-3),-.8,.8)*b*b*(3-2*b); attr(o,'push',push); print('LOG dumbbell lunge muscles, length against the middle of the rep',L.round(2),'thicker by cm',push.min().round(2),push.max().round(2))
def dl_spots(D,P):      # places the lesson points at, f the front leg and b the back one: ankles and knees; the floor under the front foot and further along the way its toes point; where the front knee belongs, over the toes; each foot's outline on the floor where he stood; the ball of the back foot; the middle of each thigh and buttock on the skin; each dumbbell
    sd=float(D['dl'][0]); f,b=('.R','.L') if sd>0 else('.L','.R'); X=POSED['X']; big=np.argmax(WB,1); t=np.radians(SS_OUT); r={}
    A_,K_=P[IDX['foot'+f]],P[IDX['lowerleg01'+f]]; d=np.array([np.cos(t),0,sd*np.sin(t)]); g=np.array([A_[0],FL,A_[2]]); q=P[IDX['foot'+b]]+D['foot'+b]@(iu_ball(b)-HEADS[IDX['foot'+b]]); k=X[(big==IDX['lowerleg01'+b])|(big==IDX['upperleg02'+b])]; k=k[k[:,1]<k[:,1].min()+1.5].mean(0)
    r.update(dlankle=A_,dlknee=K_,dlhip=P[IDX['upperleg01'+f]],dlankleB=P[IDX['foot'+b]],dlkneeB=P[IDX['lowerleg01'+b]],dlhipB=P[IDX['upperleg01'+b]],dltoe=g+d*19,dlway=g+d*36,dlsole=g+d*7,dlkneeT=np.array([K_[0],K_[1],A_[2]+(K_[0]-A_[0])*np.tan(t)*sd]),dlball=np.array([q[0],FL,q[2]]),dlkneeL=k,dlkneeF=np.array([k[0],FL,k[2]]),dlbelow=np.array([A_[0]+2.,FL,A_[2]]),dlplumb=np.array([A_[0]+2.,FL+50,A_[2]]))
    for n,z in(('f',sd*DL_AS['RL_TOG']),('b',-sd*DL_AS['RL_TOG'])):      # a footprint: heel, sides, toes, round again
        for i in range(12): a=2*np.pi*i/12; x_,z_=np.cos(a)*14.5+7.5,np.sin(a)*(5.6+.8*np.cos(a)); u=np.sign(z)*t; r[f'dlprint{n}{i}']=np.array([x_*np.cos(u)-z_*np.sin(u),FL,z+x_*np.sin(u)+z_*np.cos(u)])
    for i in range(9): r[f'dltrack{i}']=np.array([-8.-(68.)*i/8,FL,-sd*(DL_AS['RL_TOG']+(DL_AS['RL_WIDE']-DL_AS['RL_TOG'])*i/8)])      # the way the back foot goes, along the floor
    r['dlpress']=np.array([17.5,FL+4,A_[2]+sd*2.]); r['dlheelB']=P[IDX['foot'+b]]+D['foot'+b]@np.array([-6.,-3.,0]); r['dlwideA'],r['dlwideB']=(np.array([37.,FL,z]) for z in(DL_AS['RL_TOG'],-DL_AS['RL_TOG']))      # the top of the front foot; the back heel; the floor in front of his toes, ahead of the middle of each foot
    near=lambda v:X[np.argmin(((RESTB-v)**2).sum(1))]; h,n=HEADS[IDX['upperleg01'+f]],HEADS[IDX['lowerleg01'+f]]; r['dlquad']=near(h+(n-h)*.55+np.array([9.,0,sd*2.])); r['dlglute']=near(h+np.array([-11.,-2.,sd*4.]))
    for s,n_ in((f,'F'),(b,'B')): r['dlsho'+n_]=P[IDX['upperarm01'+s]]
    r['dlwF'],r['dlwB']=np.array(PROPS['w']),np.array(PROPS['w2']); r['dlbackA'],r['dlbackB']=(P[IDX[n_]]+D[n_]@np.array([-17.,0,0]) for n_ in('spine01','root')); return r
