# The bodyweight squat. Read at the end of moves.py. Every name of its own starts with bq, since all the exercises share one space.
# He faces +x. The legs and trunk are the squats' own (moves.py squat_at) with a line of their own in SQ; what is new is his empty arms, which hang by his sides and reach forward as he sinks.
SQ['bq']=dict(st=19.,toes=15.,shin=34.,level=.3,lean=39.,lead=.5,knees=.6,back=2.,open=dict(spine03=3.,spine02=10.,spine01=17.,neck01=17.,neck02=16.,neck03=15.,head=12.))      # feet about as wide as his shoulder joints (18.5 cm from the middle); thighs level at the bottom
BQ_HANG,BQ_REACH=(-14.,28.),(66.,106.)      # which way the upper arm and the forearm point, degrees forward from straight down: hanging, and reached forward to shoulder height
BQ_OUT=(9.,1.)      # how far each arm points away from the middle: hanging, clear of his hips; reached, so the hands stay about a shoulder's width apart
BQ_PALM=(8.,38.)      # how far the palms turn from facing each other towards the floor: hanging, reached
BQ_HAND=11.      # reached, how far the hands dip from the line of the forearm, so that their backs carry it on, degrees
BQ_WIDE=1.      # and how much further the hands swing out half way, to pass his thighs
BQ_G=(.18,.34)      # how much of the arm's turn the shoulder blade shares, hanging and reached
def bq_arm(D,P,s,r):      # one arm: 0 hanging, 1 reached forward
    sg=1. if s=='.R' else -1.; mix=lambda q:q[0]+(q[1]-q[0])*r; o=np.radians(mix(BQ_OUT)+BQ_WIDE*np.sin(np.pi*r)); a1,a2=(BQ_HANG[i]+(BQ_REACH[i]-BQ_HANG[i])*r for i in(0,1))
    to=lambda a:np.array([np.sin(np.radians(a))*np.cos(o),-np.cos(np.radians(a))*np.cos(o),sg*np.sin(o)]); d1,d2=to(a1),to(a2); P=arm_set(D,P,s,d1,d2,mix(BQ_G))
    T=D['spine01']; a=unit(HEADS[IDX['lowerarm01'+s]]-HEADS[IDX['upperarm01'+s]]); D['clavicle'+s]=slerp(T,aim(T,T@a,d1),.05+.14*r)
    p=np.radians(mix(BQ_PALM)); dn=to(a2-90.); W_=basis(to(a2-BQ_HAND*r),np.cos(p)*np.array([0,0,-sg])+np.sin(p)*dn)@basis(HAND[s]['hd'],HAND[s]['pn']).T
    for n,m in bd_long(s).items(): D[n+s]=W_@m
    P=fk(D,P[IDX['root']]); settle(D,P,s); return fk(D,P[IDX['root']])
def bq_arms(D,P,r):
    D['bq']=np.array([r])
    for s in('.R','.L'): P=bq_arm(D,P,s,r)
    return P
def bqsquat(u): D,P=squat_at('bq',u); return D,bq_arms(D,P,1-(1-u)**1.6),[]      # the rep: stood tall, arms by his sides (0); thighs level, arms reached forward (1). The arms lead a little on the way down
BQ_CAVE,BQ_CAVEAT=13.,1.      # the mistake: how far each knee falls in, cm, and how far down he is: at the bottom
def bqcave(u):      # at the bottom, his knees over his toes (0) and fallen in (1)
    global CAVE
    CAVE=BQ_CAVE*u
    try: return bqsquat(BQ_CAVEAT)
    finally: CAVE=0.
BQ_NARROW=(10.,8.)      # before he has set his feet: each ankle from the middle, cm, and how far the toes point out
def bqset(u):      # stood with his feet together-ish (0), one foot steps out and then the other, toes turning out as they go (1)
    q=SQ['bq']; g={'.R':ez_((u-.02)/.44),'.L':ez_((u-.54)/.44)}; st={s:BQ_NARROW[0]+(q['st']-BQ_NARROW[0])*g[s] for s in g}; was=q['st']; q['st']=(st['.R']+st['.L'])/2
    try: D,P=squat_at('bq',0.)
    finally: q['st']=was
    up=lambda s:np.sin(np.pi*g[s])**1.5; P=P+np.array([0,-.35*(up('.R')+up('.L')),(st['.R']-st['.L'])/2-1.6*up('.R')+1.6*up('.L')])
    for s,sg in(('.R',1.),('.L',-1.)): plant(D,P,s,np.array([0,FL+AY+4.2*up(s),sg*st[s]]),BQ_NARROW[1]+(q['toes']-BQ_NARROW[1])*g[s],0.,8.*up(s))
    P=fk(D,P[IDX['root']]); return D,bq_arms(D,P,0.),[]
_bq_df=deform
def deform(D,P):
    X=_bq_df(D,P); return armpit(D,P,su_fingers(D,P,X)) if 'bq' in D else X
_BQ={}
GRP['bqquads']=GRP['quads']
def bq_red():      # the red without the hairline its tendon draws round each kneecap: it ends, softly, where the flesh does
    return (lambda x:x*x*(3-2*x))(np.clip((_H[:,1]-BQ_CAP[0])/BQ_CAP[1],0,1))
BQ_CAP=(38.,9.5)      # up the scan's leg, whose kneecap is at 36 or so: where the red has gone, and how much further up it is whole
def bq_swell(o,D,P,key):      # both legs' working muscles as they shorten, by the split squat's rule and lines (joints.py's swell_split)
    def lens(D,P):
        R=D['root']; H,K,A=(P[IDX[b+'.R']] for b in('upperleg01','lowerleg01','foot')); return np.array([np.linalg.norm(H+R@np.array([-10.,6,-7])-(H+D['upperleg02.R']@np.array([-2,-10,3.]))),34+4.5*np.arccos(np.clip(unit(K-H)@unit(A-K),-1,1))])
    if 'len' not in _BQ: _BQ['len']=(lens(*bqsquat(0.)[:2])+lens(*bqsquat(1.)[:2]))/2
    L=lens(D,P)/_BQ['len']; g=np.zeros(NV); w=np.zeros(NV)
    for n,l,d in(('gmax',L[0],2.2),('quads',L[1],2.4)): x=mask([n],0); g+=x*3*(l**-.5-1)*d; w+=x
    for _ in range(40): g=.35*g+.65*nbf(g); w=.35*w+.65*nbf(w)
    b=np.clip(bulk(SET[key][1][0],0),0,1); push=np.clip(g/np.maximum(w,1e-3),-.8,.8)*b*b*(3-2*b); attr(o,'push',push); print('LOG bodyweight squat muscles, length against the middle of the rep',L.round(2),'thicker by cm',push.min().round(2),push.max().round(2))
BQ_SKIN=(((19.98,95.77,-.23),2.2),((10.5,71.,0.),6.))      # places on the scan, and how far round each, cm: his navel, his groin
def bq_smooth(o):      # from the front at the bottom his navel sits at his groin and is taken for something else, and with his knees fallen in the skin there folds: both are drawn as a plain sheet held at its edge
    co=np.empty(3*len(o.data.vertices),'f4'); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    for c,r in BQ_SKIN:
        k=np.linalg.norm(_H-np.array(c),axis=1)<r; e=E3[k[E3].any(1)]; j=np.unique(e); m=np.full(NV,-1); m[j]=np.arange(len(j)); e=m[e]; f=k[j]; x=co[j].astype('f8'); n=np.bincount(e.ravel(),minlength=len(j))
        for _ in range(6000): x[f]=np.stack([(np.bincount(e[:,0],x[e[:,1],q],len(j))+np.bincount(e[:,1],x[e[:,0],q],len(j)))/n for q in range(3)],1)[f]
        print('LOG skin drawn straight, vertices',int(k.sum()),'moved at most',np.abs(x-co[j]).max().round(4)); co[j]=x
    o.data.vertices.foreach_set('co',co.ravel()); o.data.update()
def bq_spots(D,P):      # places the lesson points at: each arm's elbow and fingertips; the front of the far thigh, near the knee; the back of his near buttock, on the skin
    r={}; X=POSED['X']; q=X[np.isin(np.argmax(WB,1),[IDX['root'],IDX['pelvis.R'],IDX['upperleg01.R']])&(X[:,2]>4)&(X[:,2]<14)]; r['bqglute']=q[q[:,0]<q[:,0].min()+1.5].mean(0)
    for s,n in(('.R',''),('.L','L')): r['bqtip'+n]=P[IDX['finger3-3'+s]]; r['bqelb'+n]=P[IDX['lowerarm01'+s]]
    h,k=P[IDX['upperleg01.L']],P[IDX['lowerleg01.L']]; r['bqquad']=h+(k-h)*.72+D['upperleg02.L']@np.array([6.,0,0]); return r
BQ_ALL=('bqsquat','bqcave','bqset')
MOVES.update(bqsquat=bqsquat,bqcave=bqcave,bqset=bqset)
