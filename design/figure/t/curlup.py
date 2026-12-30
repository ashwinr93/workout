# curlup.py: the McGill curl-up. Read at the end of moves.py, after lying.py (his body lying on the mat, a heel that slides), birddog.py (bd_flat, the hand flat on the mat) and press.py (arm_ik). Every name of its own starts with cq.
# On his back, head toward -x, feet toward +x, the right side toward the camera. Only his head, his shoulders and his chest move; his hips, his lower back, his hands and his feet never do.
CQ_TUCK=1.      # his pelvis is hardly rolled back at all, so that the lower back keeps the hollow his hands fill, degrees
CQ_MAT=('mat',-122,112,50)
CQ_WHERE=(('spine03',.30),('spine02',.72),('spine01',1.))      # how much of the curl each part of his back above the lower back has done; neck and head go with the chest
CQ_FACE=-1.      # lying, his face looks at the ceiling: how far it is tipped back from that, degrees
CQ_NECK=(15.,-7.); CQ_LONG=9.      # curled up, his neck leans this much further back than his chest; his face is tipped this much toward his chest, or he seems to look back over his head: head, neck and chest then make one line; reached in the first degrees of the curl
CQ_UP=2.4      # at the top the lowest place of his shoulder blades is this far off the mat, cm: they only just leave it
CQ_HAND=dict(z=18.7,turn=55.)      # under his back: each wrist from the middle, cm, and how far his fingers point in from straight down the mat, degrees
CQ_SIDE=dict(z=30.,turn=-6.,x=20.)      # beside him, palms down: the same, and how much nearer his feet
CQ_BENT=84.      # the bent knee, its foot flat on the mat, degrees
CQ_BAD=44.      # the mistake: pushed up on the elbows, his chest is turned up this far, degrees
_CQ={}
cq_e=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
cq_mix=lambda a,b,u:a+(b-a)*u
cq_low=low
cq_copy=lambda D:{k:v.copy() for k,v in D.items()}
def cq_trunk(th,hd,c=0.):      # his trunk by the lean of the pelvis, how far back his neck leans to lay his head down, and how far he has curled up, degrees
    tk=CQ_TUCK; tx=90+.92*th+5; k=cq_e(c/CQ_LONG); D=trunk_at(90+th+tk,90+th+.6*tk,tx,90+hd,90.,0.); nk,he=cq_mix(90+hd,tx+CQ_NECK[0],k),cq_mix(90+CQ_FACE,tx+CQ_NECK[1],k)
    for b,q in CQ_WHERE: D[b]=rz(-c*q)@D[b]
    for b in D:
        if b.startswith(('clavicle','shoulder','upperarm','lowerarm','wrist','meta','finger')): D[b]=rz(-c)@D[b]
    t=cq_ang(D['spine01'])+c; D['neck01'],D['neck02'],D['neck03'],D['head']=(rz(x-c) for x in(cq_mix(t,nk,.6),nk,cq_mix(nk,he,.5),he)); return D
cq_ang=lambda R:float(np.degrees(np.arctan2(-R[0,1],R[1,1])))
def cq_lain():      # how he lies: the seat just touching the mat, his upper back and the back of his head too, both legs straight out with their heels on it
    if 'lain' not in _CQ:
        def at(m,h): D=cq_trunk(m,h); P=fk(D,np.zeros(3)); return D,P+np.array([-P[IDX['spine01']][0]-42,FL-1.1-cq_low(D,P,BACK),0])
        th=halve(-14,14,10,lambda m:cq_low(*at(m,0.),SEATED)>=FL-.8); hd=halve(-25,45,11,lambda h:cq_low(*at(th,h),('head',))<=FL-.4); D,P=at(th,hd)
        def leg(a): lh_bones(D,'.L',a,a-LH_SOFT,90-LH_FOOT-4.,LH_OUT); return cq_low(D,fk(D,P[IDX['root']]),('foot.L',))
        a=halve(70,100,11,lambda a:leg(a)>FL-.3); _CQ['lain']=(th,hd,P[IDX['root']].copy(),a); print('LOG curl-up lies: seat',round(th,1),'head',round(hd,1),'leg',round(a,1))
    return _CQ['lain']
def cq_body(c=0.): th,hd,r,a=cq_lain(); D=cq_trunk(th,hd,c); return D,fk(D,r)
def cq_blades(D,P):      # how far the lowest place of his shoulder blades is off the mat, cm
    if 'bl' not in _CQ: s=HEADS[IDX['upperarm01.R']]; _CQ['bl']=np.where((RESTB[:,0]<s[0]-2)&(RESTB[:,1]<s[1]+2)&(RESTB[:,1]>s[1]-15)&(np.abs(RESTB[:,2])>3)&(np.abs(RESTB[:,2])<14)&(WB[:,[IDX[n] for n in KEEP if n.startswith(('upperarm','lowerarm'))]].sum(1)<.3))[0]
    return float(quick(D,P,_CQ['bl'])[:,1].min()-FL)
def cq_top():      # how far he curls: until his shoulder blades have just left the mat
    if 'top' not in _CQ: _CQ['top']=halve(5,60,12,lambda c:cq_blades(*cq_body(c))>CQ_UP); print('LOG curl-up: chest turned up by',round(_CQ['top'],1),'degrees')
    return _CQ['top']
def cq_leg(D,P,s,k):      # one leg: straight on the mat (0), its heel slid in until the knee is bent and the foot flat (1)
    a=cq_lain()[3]; r=P[IDX['root']]
    if k<=0: lh_bones(D,s,a,a-LH_SOFT,90-LH_FOOT-4.,LH_OUT); return fk(D,r)
    key=(s,round(k,5))
    if key not in _CQ:
        H_=P[IDX['upperleg01'+s]]; lh_bones(D,s,a,a-LH_SOFT,90-LH_FOOT-4.,LH_OUT); y=fk(D,r)[IDX['foot'+s]][1]; ft=cq_mix(90-LH_FOOT-4.,0.,cq_e(k/.85)); out=LH_OUT*(1-cq_e(k/.7))
        for _ in range(7): th,sh=lh_heel(H_,cq_mix(LH_SOFT,CQ_BENT,cq_e(k)),y,s); lh_bones(D,s,th,sh,ft,out); y+=FL-.3-cq_low(D,fk(D,r),('foot'+s,))
        _CQ[key]=(th,sh,ft,out)
    lh_bones(D,s,*_CQ[key]); return fk(D,r)
def cq_palm(s,k):      # where one hand lies, flat on the mat, palm down: under the hollow of his back (1) or beside him (0). Its wrist's turn and place
    sg=1. if s=='.R' else -1.; G_,W0,y=bd_flat(s); a,b=CQ_SIDE,CQ_HAND; x=cq_body()[1][IDX['spine04']][0]+CQ_AT
    i=cq_e((k-.3)/.7); f=lambda n:cq_mix(a[n],b[n],i); return G_,ry(sg*f('turn'))@W0,np.array([x+a['x']*(1-cq_e(k/.75)),FL+y+.05,sg*f('z')])      # drawn up beside his waist first, then in under it
CQ_AT=-10.6      # under his back: how far each wrist is from his lower back's own joint, toward his head, cm
def cq_arms(D,P,k=1.):      # both arms resting on the mat: the hands stay where they are laid, whatever his shoulders do; each elbow turned until the arm just rests
    for s,sg in(('.R',1.),('.L',-1.)):
        G_,W_,w=cq_palm(s,k); m=_CQ.setdefault(('arm',s),np.where(part_of(s,'lowerarm01','lowerarm02','upperarm02'))[0]); keep={n+s:D[n+s].copy() for n in UPPER}; P0=P
        def at_(g,tries=1):      # g: the elbow straight out (0) to straight down (90); the wrist put right to the millimetre by another try
            t=w; pole=np.array([0,-np.sin(np.radians(g)),sg*np.cos(np.radians(g))])
            for _ in range(tries):
                D.update({n:v.copy() for n,v in keep.items()}); Q=arm_ik(D,P0,s,t,pole,.1)
                for n,M_ in G_.items(): D[n+s]=W_@M_
                settle(D,Q,s); Q=fk(D,Q[IDX['root']]); t=t+w-Q[IDX['wrist'+s]]
            return Q
        key=('g',s,round(cq_ang(D['spine01']),3),round(k,5))      # the arms know only how far he has curled up and where his hands are: worked out once for each
        if key not in _CQ: _CQ[key]=halve(-60,85,13,lambda g:quick(D,at_(g),m)[:,1].min()<FL-.4)
        P=at_(_CQ[key],3)
    return P
def cq_at(c=0.,kR=0.,kL=1.,hands=1.,breath=None):      # the whole pose. c: how far he has curled up, 0 to 1 the exercise's own height; k: how far each knee is bent; hands: beside him (0), under his back (1)
    D,P=cq_body(c*cq_top())
    for s,k in(('.R',kR),('.L',kL)): P=cq_leg(D,P,s,k)
    P=cq_arms(D,P,hands); D['cq']=np.array([c,hands])
    if breath is not None: D['breath']=np.array(float(breath))
    return D,P,[CQ_MAT]
def cqrise(u): return cq_at(u)      # lying, hands under his back, the far knee bent (0); curled up (1)
def cqriseb(u): return cq_at(u,1.,0.)      # the same with the near knee bent
def cqhold(u): return cq_at(1.,breath=.8*u)      # held, breathed out (0) and in (1)
def cqholdb(u): return cq_at(1.,1.,0.,breath=.8*u)
def cqrest(u): return cq_at(0.,breath=.8*u)      # lying between two reps, a breath in
def cqrestb(u): return cq_at(0.,1.,0.,breath=.8*u)
def cqknee(u): return cq_at(0.,0.,u,0.)      # lying, both legs straight, his hands beside him (0); the far foot slid in until that knee is bent (1)
def cqhands(u): return cq_at(hands=u)      # his hands slid in under his lower back, palms down
def cqswap(u): return cq_at(0.,cq_e((u-.38)/.62),1.-cq_e(u/.62))      # the far leg slid out straight as the near knee bends
def cqpush(u): return cq_at(u*CQ_BAD/cq_top())      # the mistake: propped up on his elbows
CQ_ALL=('cqrise','cqriseb','cqhold','cqholdb','cqrest','cqrestb','cqknee','cqhands','cqswap','cqpush')
MOVES.update({n:globals()[n] for n in CQ_ALL})
_cq_df=deform
def deform(D,P):
    X=_cq_df(D,P)
    if 'cq' not in D: return X
    X=su_fingers(D,P,X); hand=_CQ.setdefault('hand',np.clip(sum(WB[:,IDX[n]] for n in KEEP if n.startswith(('foot','wrist','meta','finger')))*2,0,1)); X[:,1]+=(1-hand)*np.maximum(0,FL-MATGIVE-X[:,1]); return X
CQ_FLESH=((0.,113.5),(3.8,113.),(6.8,110.3),(8.2,106.),(7.9,101.),(6.7,95.5),(4.6,90.5),(2.,87.5),(0.,87.))      # the muscle down the front of his stomach, half of it: how far from the middle and how high as he stands, cm; drawn whole, with round ends, since the atlas's own edge there is square
CQ_EDGE=1.1      # how soft its edge is, cm
def cq_red(o):      # joints.py's paint
    if 'red' not in _CQ:
        h=np.array(CQ_FLESH); q=np.concatenate([h,(h*[-1,1])[-2:0:-1]]); n=len(q); t=np.linspace(0,n,n*24,endpoint=False); i=t.astype(int); f=(t-i)[:,None]; p=[q[(i+k)%n] for k in(-1,0,1,2)]; q=.5*(2*p[1]+(p[2]-p[0])*f+(2*p[0]-5*p[1]+4*p[2]-p[3])*f**2+(3*p[1]-p[0]-3*p[2]+p[3])*f**3)      # a smooth line through them
        on=np.where((_H[:,0]>14)&(_H[:,1]>84)&(_H[:,1]<126)&(np.abs(_H[:,2])<13))[0]; v=_H[on][:,[2,1]]; far=np.array([np.sqrt(((q-x)**2).sum(1).min()) for x in v]); a,b=q,np.roll(q,-1,0); inside=np.array([(((a[:,1]>y)!=(b[:,1]>y))&(x<(b[:,0]-a[:,0])*(y-a[:,1])/(b[:,1]-a[:,1]+1e-12)+a[:,0])).sum()%2 for x,y in v])
        r=np.zeros(NV); r[on]=np.clip(.5+far*np.where(inside,1,-1)*.5/CQ_EDGE,0,1)
        for _ in range(4): r=.35*r+.65*nbf(r)
        _CQ['red']=r.astype('f4')
    for n in('main','bulk'): o.data.attributes[n].data.foreach_set('value',_CQ['red'])
    v=np.empty(NV,'f4'); q=o.data.attributes['tendon'].data; q.foreach_get('value',v); q.foreach_set('value',np.where(_CQ['red']>0,.35*v,v).astype('f4'))
def cq_spots(D,P):      # places the lesson points at
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; a_,b_=(HEADS[IDX[b]] for b in('spine05','spine01')); r={}
    r['abs']=near(np.array([a_[0]+14.,(a_[1]+b_[1])/2,1.5]))
    for s,n in(('.R','R'),('.L','L')): r.update({'cqsho'+n:P[IDX['upperarm01'+s]],'cqelb'+n:P[IDX['lowerarm01'+s]],'cqwri'+n:P[IDX['wrist'+s]],'cqknee'+n:P[IDX['lowerleg01'+s]],'cqank'+n:P[IDX['foot'+s]],'cqhip'+n:P[IDX['upperleg01'+s]]})
    r['cqhead']=P[IDX['head']]+D['head']@np.array([1.,7.,0]); r['cqcrown']=P[IDX['head']]+D['head']@np.array([0,20.,0])
    x=P[IDX['neck01']][0]+1.; b=X[(np.abs(X[:,0]-x)<1.2)&(np.abs(X[:,2])<7)]; r['cqgap']=np.array([x,b[:,1].min(),4.]); r['cqmat']=np.array([x,FL,4.])      # the back of his shoulders where it shows past the arm, and the mat under it
    m=(P[IDX['upperarm01.R']]+P[IDX['upperarm01.L']])/2; T=D['spine01']; r['cqshoM']=m; r['cqear']=P[IDX['head']]+D['head']@np.array([1.5,6.,0]); e=r['cqear']; r['cqribs']=m+(m-e)/np.linalg.norm(m-e)*17.; return r
