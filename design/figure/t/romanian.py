# romanian.py: the Romanian deadlift, a dumbbell in each hand. Read at the end of moves.py. Every name of its own starts with rn; legs and feet are the sumo's and the barbell deadlift's (su_plant, dlb_hip, dlb_shift), the hand shut round a handle is the incline press's (ip_hold).
# Everything hangs from one number, d: 0 stood tall, 1 as low as his hamstrings let him. 'rdl' runs the other way, 1 stood, as flex.py and lengths.mjs count its steps.
RN_ST,RN_TO=11.5,9.      # each ankle from the middle, cm (his hip joints are 10.8); toes turned out, degrees
RN_KNOTS=((0.,1.,2.,4.),(.25,24.4,2.,11.),(.5,48.5,1.6,17.3),(.75,69.5,.9,22.6),(1.,89.,-.1,27.))      # d, then degrees: how far his back leans, how far his shins lean forward (hardly: they stay upright), how far his thighs lean back
RN_Z,RN_YAW=17.,9.      # the middle of each dumbbell from the middle of him, cm; how far its inner end points forward, degrees
RN_GAP=.5      # how close the dumbbells come to his legs, cm
RN_LONG=((0.,-.35),(24.4,-.1),(48.5,.4),(70.,.8),(89.,1.2))      # how much longer than long_arm each arm is at each lean, cm: so that the arm you see is straight and never bends backwards (measure.py)
RN_NECK,RN_HEAD=1.05,1.06      # how much of his back's lean his neck and head share: all of it, so the head stays in line
RN_SOFT=60      # how far the red's edges are softened
_RN={}
rn_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
def rn_trunk(le,sag=0.,bent=0.):      # back and hips leaning le as one; sag: shoulders hanging, before he sets them; bent: the back rounded (pose.py's BENT), the mistake
    R=stand(); turn(R,['pelvis','lumbar','thorax']+ARM('R')+ARM('L'),rz(-le)); turn(R,['neck'],rz(-RN_NECK*le)); turn(R,['head'],rz(-RN_HEAD*le)); D=rotations(R,None); g=min(1.3,le/45)*(1-bent); o=SU_OPEN['spine01']*g+LOOSE['spine01']*sag+BENT['spine01']*bent
    for b,v in SU_OPEN.items(): D[b]=rz(v*g)@D[b]
    for b,v in LOOSE.items(): D[b]=rz(v*sag)@D[b]
    for b,v in BENT.items(): D[b]=rz(v*bent)@D[b]
    for s,sg in(('.R',1.),('.L',-1.)):
        for b in('clavicle','shoulder01'): D[b+s]=rz(o)@ry(-sg*(7.-24.*sag-14.*bent))@D[b+s]
    D['rn']=np.array([le,sag,bent]); return D
def rn_way(d):
    if 'way' not in _RN: u,*v=zip(*RN_KNOTS); _RN['way']=[dlb_curve(u,x) for x in v]
    return [f(d) for f in _RN['way']]
def rn_body(d,sag=0.,bent=0.):
    le,sh,th=rn_way(d); D=rn_trunk(le,sag,bent); P=dlb_shift(D,fk(D,np.zeros(3)),*dlb_hip(sh,th))
    for s,sg in(('.R',1.),('.L',-1.)): su_plant(D,P,s,(0,FL+AY,sg*RN_ST),RN_TO)
    return D,fk(D,P[IDX['root']]),le
def rn_arms(D,P,le,x):      # both arms hanging long, the middle of each dumbbell x in front of his ankles
    if 'long' not in _RN: _RN['long']=dlb_curve(*zip(*RN_LONG))
    pr=[]; t=np.radians(RN_YAW)
    for s,sg in(('.R',1.),('.L',-1.)):
        sh=P[IDX['upperarm01'+s]]; L=long_arm(P,s)+_RN['long'](le); off=np.zeros(3)
        for _ in range(4):      # the wrist where that puts the dumbbell
            wx,wz=x-off[0],sg*RN_Z-off[2]; wy=sh[1]-np.sqrt(max(1.,L*L-(wx-sh[0])**2-(wz-sh[2])**2)); P=arm_place(D,P,s,np.array([wx,wy,wz]),np.array([-1.,0,.25*sg])); P,db=ip_hold(D,P,s,np.array([np.sin(t),0,-sg*np.cos(t)])); off=db[1]-P[IDX['wrist'+s]]
        pr.append(db)
    return P,pr
def rn_x(d):      # how far in front of his ankles the dumbbells are, just clear of his legs: worked out once for the whole rep
    if 'x' not in _RN:
        us=np.linspace(0,1,9); v=[]
        for u in us:
            D,P,le=rn_body(u); G_=leg_skin(D,P); x=11.
            for _ in range(5): _,pr=rn_arms(D,P,le,x); x-=min(db_gap(G_,*w[1:3]) for w in pr)-RN_GAP
            v.append(x)
        _RN['x']=dlb_curve(us,v); print('LOG Romanian deadlift: dumbbells in front of his ankles',np.round(v,1))
    return _RN['x'](d)
def rn_at(d,sag=0.,bent=0.,stray=0.): D,P,le=rn_body(d,sag,bent); P,pr=rn_arms(D,P,le,rn_x(d)+stray); return D,P,pr
def rdl(u): return rn_at(1-u)      # a rep: the bottom (0), stood tall (1)
def rounded(u): return rn_at(1.,bent=RN_BENT*u,stray=RN_CLEAR*u*u)      # the bottom going wrong: his back rounds to reach lower
def slumped(u): return rn_at(0.,sag=1.-1.1*u)      # standing ready: shoulders hanging forward (0), then drawn back and down (1), a touch past how he stands
RN_BENT,RN_CLEAR=1.,2.5      # how much of BENT; how much further forward the dumbbells are then, clear of his feet, cm
RN_STRAY=(.68,22.)      # how far down he is, and how far the dumbbells drift from his legs, cm
def strayed(u): return rn_at(RN_STRAY[0],stray=RN_STRAY[1]*u)
MOVES.update(rdl=rdl,rounded=rounded,slumped=slumped,strayed=strayed)
_rn_df=deform
def deform(D,P): X=_rn_df(D,P); return su_fingers(D,P,su_thin(D,P,su_hips(D,P,X))) if 'rn' in D else X
def rn_red(o):      # joints.py's paint: no hairline of tendon behind the knees, the scrap between his thighs filled in, and every edge soft: on the scan the glutes' red ended at his hip in a straight, hard cut
    if 'red' not in _RN:
        st=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); y,z=_H[:,1],np.abs(_H[:,2]); rest=bulk(['gmax','hams'])*st((y-41.)/7.); gap=((lab<0)&(y>66)&(y<77)&(_H[:,0]<6.)&(z<8)|(lab==KEYS.index('addm'))&(y>66)&(z<2)).astype('f8')
        b=np.maximum(rest,gap)
        for _ in range(RN_SOFT): b=.35*b+.65*nbf(b)
        _RN['red']=st((b-.12)/.8)
    for n in('main','bulk'): o.data.attributes[n].data.foreach_set('value',_RN['red'].astype('f4'))
    v=np.empty(NV,'f4'); q=o.data.attributes['tendon'].data; q.foreach_get('value',v); q.foreach_set('value',np.zeros(NV,'f4'))
def rn_spots(D,P):      # places the lesson points at, for each side: hip joint, ankle, the middle of the dumbbell and the floor under it; his stomach, the backs of his shoulder and buttock, his chest
    r={}; X=POSED['X']; T=D['spine01']
    for s,n in(('.R',''),('.L','L')):
        A=P[IDX['foot'+s]]; w=np.array(PROPS['w' if n=='' else 'w2']); r.update({'rnhip'+n:P[IDX['upperleg01'+s]],'rnank'+n:A,'rndb'+n:w,'rndbF'+n:np.array([w[0],FL,w[2]]),'rnsho'+n:P[IDX['upperarm01'+s]],'rnelb'+n:P[IDX['lowerarm01'+s]],'rnham'+n:P[IDX['upperleg01'+s]]+D['upperleg02'+s]@np.array([-7.,-22.,2. if n=='' else -2.]),'rnglu'+n:P[IDX['upperleg01'+s]]+D['root']@np.array([-11.,-4.,4. if n=='' else -4.])})
    r['rnbelly']=P[IDX['spine04']]+D['spine04']@np.array([12.,2.,0]); r['rnchest']=P[IDX['spine01']]+T@np.array([13.,-4.,0]); r['rnloin']=P[IDX['spine04']]+D['spine04']@np.array([-9.,3.,0]); return r
