# needle.py: thread the needle. Read at the end of moves.py, after catcow.py, whose all fours it is: the flat back (cc_spine, CC_FLAT), the hips over the knees (cc_hips) and one arm to a wrist (cc_arm); the knees, feet and flat hands are the bird dog's (bd_places, bd_flat). Every name of its own starts with tn.
# He faces +x. His right arm works; his left hand, both knees and his hips never move. His trunk is given by how far each joint of his spine turns: + chest turned under, his right shoulder down; - chest opened, his right shoulder up. Hardly any of it is in the lower back.
TN_UNDER=(0.,1.,3.,9.,14.,15.,5.,5.,4.,4.)      # threaded: the turn at each joint of CC_CHAIN, degrees; his chest 42, his head 60
TN_OPEN=(0.,-1.,-3.,-11.,-17.,-18.,-16.,-16.,-16.,-16.)      # opened: his chest 50, his head 114, so that he looks up past his elbow
TN_SHARE=np.array([0.,.1,.2,.25,.25,.2,0.,0.,0.,0.])      # his supporting arm never changes length, so as he turns, his back rounds or straightens a little to let that shoulder stay over its hand: how each joint shares that
TN_BLADE=15.      # how far the supporting shoulder goes round his ribs at the end of each turn, degrees
TN_SOFT=(1.6,-1.7)      # how much more that elbow gives, threaded and opened, cm; opened it is a little straighter than on all fours: his chest then faces the side, and from there any bow in that arm looks like an elbow bent the wrong way
TN_OUT=24.      # and how much further out to the side that elbow points, opened, degrees: for the same reason
TN_THRU=(-15.,3.7,-46.)      # the wrist, threaded: from the supporting wrist along him, above the mat, and from his middle, cm
_TN={}
tn_mix=lambda a,b,u:np.array(a,float)*(1-u)+np.array(b,float)*u
def tn_trunk(tw,f,b):      # his trunk on all fours, each joint turned by tw, his back bent f further, degrees
    D=cc_spine(np.array(CC_FLAT)+f*TN_SHARE,b)
    for n,t in zip(CC_CHAIN,np.cumsum(tw)): D[n]=about(unit(D[n]@np.array([0,1.,0])),t)@D[n]
    return D
def tn_prop(D,P,t,out=None):      # the supporting arm: its hand flat where it always is; t: how far his chest has turned
    s='.L'; g=bd_places(); F,W0,_=bd_flat(s); W0=ry(-BD_YAW)@W0; T=D['spine01']; a=np.radians(BD_ELB+TN_OUT*bd_e(-t/50) if out is None else out); pole=about(unit(T@np.array([0,1.,0])),-t)@T@np.array([0,-np.cos(a),-np.sin(a)]); P=cc_arm(D,P,s,g['wrist'][s],pole,TN_BLADE*t/45.)
    for n,m in F.items(): D[n+s]=W0@m
    settle(D,P,s); return fk(D,P[IDX['root']])
def tn_body(tw,soft=0.,dx=None):      # trunk, legs and the supporting arm; dx: his hips ahead of his knees
    g=bd_places(); b,dx0=cc_lean(CC_FLAT,0.); dx=dx0 if dx is None else dx0+dx; t=float(np.sum(tw[:6])); w=g['wrist']['.L']; k=(tuple(np.round(tw,3)),round(soft,3),round(dx,3))
    if 'L' not in _TN: D,P=cc(0.); _TN['L']=float(np.linalg.norm(P[IDX['upperarm01.L']]-w))
    def off(f): D=tn_trunk(tw,f,b); P=cc_hips(D,dx); P=tn_prop(D,P,t); return D,P,float(np.linalg.norm(P[IDX['upperarm01.L']]-w))-(_TN['L']-soft)
    if k not in _TN:
        f0,f1=0.,6.; e0,e1=off(f0)[2],off(f1)[2]
        for _ in range(7):
            if abs(e1)<.01 or abs(e1-e0)<1e-6: break
            f0,f1,e0=f1,float(np.clip(f1-e1*(f1-f0)/(e1-e0),-60,60)),e1; e1=off(f1)[2]
        _TN[k]=f1
    D,P,_=off(_TN[k]); D['bd']=np.ones(1); D['cc']=np.ones(1); D['tn']=np.array([bd_e((-t/50-.25)/.6)])
    for s in('.R','.L'): P=bd_leg_at(D,P,s,g['knee'][s],g['ankle'][s],g['ft'])
    return D,P
# ---- the working arm
TN_HEAD=dict(az=62.,up=-3.,rise=25.,roll=0.,along=.98,soft=(8.,16.,10.))      # his hand behind his head: how far round from the back of it towards his right ear the knuckles lie, degrees; how high, cm from the middle of the skull; how much the fingers point up; and how his fingers bend at the start of the search
def tn_onhead():      # his right hand resting on the back of his head, worked out once: brought in until the balls of the fingers touch, then each finger bent until it lies along the skull. Each bone's turn and where the wrist is, as his head sees them
    if 'head' in _TN: return _TN['head']
    s='.R'; q=TN_HEAD; H=HAND[s]; w=IDX['wrist'+s]; big=np.argmax(WB,1); sk=np.isin(big,[i for n,i in IDX.items() if n.startswith(('head','neck'))]); bvh=BVHTree.FromPolygons([tuple(x) for x in RESTB],[f for f in quadsB.tolist() if sk[f].all()]); hv=RESTB[big==IDX['head']]; top=hv[:,1].max(); band=hv[(hv[:,1]<top-6)&(hv[:,1]>top-14)]; c=np.array([(band[:,0].min()+band[:,0].max())/2,top-10.,0.]); a=np.radians(q['az']); n=np.array([-np.cos(a),0,np.sin(a)]); r=np.radians(q['rise']); left=np.array([-np.sin(a),0,-np.cos(a)]); hd=left*np.cos(r)+np.array([0,np.sin(r),0]); W_=basis(hd,-n)@basis(H['hd'],H['pn']).T; ax=np.cross(H['hd'],H['pn'])
    D={k:EYE3.copy() for k in KEEP}; D['wrist'+s]=W_
    for i in range(1,5): D[f'metacarpal{i}{s}']=W_.copy()
    E_=easy_hand(s,.35,1.3); f=su_spread(s); tr=lambda d:min((about(H['pn'],d),about(H['pn'],-d)),key=lambda x:abs(np.degrees(np.arctan2((x@H['hd'])@ax,(x@H['hd'])@H['hd']))+d)); t={i:np.array(q['soft'],float) for i in range(2,6)}
    for k in(1,2,3): D[f'finger1-{k}{s}']=W_@E_[f'finger1-{k}']
    def bend(i):
        for k,x in enumerate(np.cumsum(t[i])): D[f'finger{i}-{k+1}{s}']=W_@about(ax,x)@tr(.8*f[i])
    for i in t: bend(i)
    def gap(Y):
        r=[]
        for y in Y: p,m,_,d=bvh.find_nearest(Vector(y)); r.append(d if np.linalg.norm((y-c)*[1,.8,1])>=np.linalg.norm((np.array(p)-c)*[1,.8,1]) else -d)
        return np.array(r)
    F=su_skin(s); own=F['W'].argmax(1); L=F['L']; seg={i:[F['v'][(own==j)&(L[:,0]>lo)&(L[:,0]<=hi)] for lo,hi in((lambda k,e:((k+1.5,k+(e-k)*SU_BONES[0]),(k+(e-k)*SU_BONES[0],k+(e-k)*SU_BONES[1]),(k+(e-k)*SU_BONES[1],99.)))(F['f'][i]['k'][0],F['f'][i]['tip']))] for j,i in enumerate(range(2,6))}; pal=(big>=0)&np.isin(big,[IDX[f'metacarpal{i}{s}'] for i in range(1,5)]+[w])
    knuckle=c+n*9.+np.array([0,q['up'],0]); base=knuckle-W_@H['hd']*H['len']*q['along']
    def hand_(wr): P=fk(D,np.zeros(3)); X=su_fingers(D,P,skin(D,P)); return X-P[w]+wr
    X=hand_(base); d=halve(-6.,8.,12,lambda d:gap(X[pal]-n*(d-2.))[:].min()<.15); wr=base-n*(d-2.)
    def cost(i): X=hand_(wr); g=np.array([gap(X[v]).min() for v in seg[i]]); return np.abs(g-.05).sum()+6*np.maximum(0,-.2-g).sum()+.01*np.abs(t[i]-np.array(q['soft'])).sum(),g
    log={}
    for i in t:
        b=cost(i)
        for step in(8.,4.,2.):
            for k in range(3):
                for e in(step,-step):
                    o=t[i].copy(); t[i][k]+=e; bend(i); v=cost(i)
                    if v[0]<b[0] and t[i][1:].min()>=0 and -18<=t[i][0]: b=v
                    else: t[i]=o
                    bend(i)
        log[i]=(t[i].round().tolist(),b[1].round(1).tolist())
    th=np.isin(big,[IDX[f'finger1-{k}{s}'] for k in(1,2,3)]); T0={k:D[f'finger1-{k}{s}'].copy() for k in(1,2,3)}      # his thumb, turned out until it lies along his head and not in it
    for d in sorted([(e,k) for e in range(-60,61,4) for k in(0,1)],key=lambda z:abs(z[0])):
        for k in T0: D[f'finger1-{k}{s}']=about(W_@(H['hd'],ax)[d[1]],d[0])@T0[k]
        log['thumb']=(d,round(float(gap(hand_(wr)[th]).min()),2))
        if log['thumb'][1]>-.1: break
    wr=wr-n*.45      # and the whole hand settled against him
    print('LOG needle: hand on head, fingers and gaps',log,'palm',round(float(gap(hand_(wr)[pal]).min()),2)); _TN['head']=({n_:D[n_+s].copy() for n_ in SUHA},wr-HEADS[IDX['head']]); return _TN['head']
TN_KEYS=((25.,-11.,1.),(20.,0.,20.),(-8.,26.,23.),(-25.,26.,4.))      # on the way from under him to his head the wrist passes these places: ahead of his shoulder; out to the side; up beside his head, a forearm's length clear of it, the hand held up; and behind his head, from where it comes in to rest on it. So it never crosses his face, which turns towards that side as he opens. From his shoulder joint as his chest sees it, before the shoulder has gone with the arm (forward of him, up, out), cm
TN_AT=(0.,.36,.56,.76,.9,1.)      # and when
TN_ELB=((-.5,-.8,.3),(.07,-.74,.67),(-.15,-.42,.9),(-.42,-.08,.9),(-.46,.33,.82),(-.46,.51,.73))      # which way his elbow points at each: threaded as the room sees it, then as his chest sees it. All but the first are where the elbow itself then is, so it moves evenly
TN_HANDS=(((-.12,-.05,-1.),(.1,1.,0.)),((.45,.05,-.9),(-.85,.1,-.42)),((.75,.6,-.15),(-.35,.2,-.9)),((.3,.92,-.25),(.3,-.25,-.9)),((.05,.42,-.9),(1.,-.1,0.)))      # which way his hand points and his palm faces at all but the last: the room's, then his chest's
def tn_spline(x,ks=TN_AT):      # how much of each place there is at x: a smooth curve through them all
    n=len(ks); j=int(np.clip(np.searchsorted(ks,x)-1,0,n-2)); h=ks[j+1]-ks[j]; t=(x-ks[j])/h; E_=np.eye(n); m=lambda i:np.zeros(n) if i in(0,n-1) else (E_[i+1]-E_[i-1])/(ks[i+1]-ks[i-1])
    return (2*t**3-3*t*t+1)*E_[j]+(t**3-2*t*t+t)*h*m(j)+(3*t*t-2*t**3)*E_[j+1]+(t**3-t*t)*h*m(j+1)
TN_EASE=3.      # over how many cm his arm comes to its full stretch, so that it leaves it without a jolt; none while that hand is still on the mat
tn_less=lambda r,L,e:L-e*np.logaddexp(0,(L-r)/e)      # the shorter of two lengths, rounded where they meet
def tn_far(P,s,wr,low=0.,ease=TN_EASE,least=.6):      # never further than a soft arm reaches: straight back towards his shoulder, or (low) back along the mat
    S_=P[IDX['upperarm01'+s]]; d=wr-S_; r=np.linalg.norm(d); L=long_arm(P,s)-least; h=np.hypot(d[0],d[2]); g=tn_less(h,np.sqrt(max(1.,L*L-d[1]**2)),ease)/h; return S_+(1-low)*d*tn_less(r,L,ease)/r+low*d*np.array([g,1,g])
def tn_under_at(): g=bd_places(); w=g['wrist']['.L']; return np.array([w[0]+TN_THRU[0],FL+TN_THRU[1],TN_THRU[2]])
def tn_hold(D,P,to,pole,W_,shape,gird,coll,low=0.,ease=TN_EASE):      # his right arm: the wrist at wr, the elbow towards pole, the hand turned W_, its bones as shape says
    s='.R'; T=D['spine01']; a=unit(HEADS[IDX['lowerarm01'+s]]-HEADS[IDX['upperarm01'+s]])
    for _ in range(6): H_,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); wr=tn_far(P,s,to,low,ease); k=ik2(H_,wr,np.linalg.norm(E_-H_),np.linalg.norm(A-E_),pole); P=arm_set(D,P,s,unit(k-H_),unit(wr-k),gird); D['clavicle'+s]=slerp(T,aim(T,T@a,unit(k-H_)),coll); P=fk(D,P[IDX['root']])
    for n in SUHA: D[n+s]=W_@shape[n]
    settle(D,P,s); return fk(D,P[IDX['root']])
tn_facing=lambda hd,pn:basis(hd,pn)@basis(HAND['.R']['hd'],HAND['.R']['pn']).T
def tn_easy(): return bd_long('.R')
def tn_turn(u):      # threaded (0) to opened, his hand behind his head and his elbow up (1)
    s='.R'; tw=tn_mix(TN_UNDER,TN_OPEN,u); soft=TN_SOFT[0]*max(0,1-2*u)+TN_SOFT[1]*max(0,2*u-1); D,P=tn_body(tw,soft); return D,tn_arm(D,P,u),[BD_MAT]
def tn_arm(D,P,u):
    s='.R'; T=D['spine01']; S_=P[IDX['upperarm01'+s]]; G_,hw=tn_onhead(); Hd=D['head']; k3=P[IDX['head']]+Hd@hw; w=tn_spline(u); K=np.stack([tn_under_at(),*(S_+T@np.array(k) for k in TN_KEYS),k3]); wr=w@K; wr[0]-=4.*np.sin(np.pi*np.clip((u-.08)/.3,0,1))**2      # his fingers clear the other arm on the way out
    po=np.stack([np.array(TN_ELB[0])]+[T@np.array(e) for e in TN_ELB[1:]]); pole=unit(w@po); R=[tn_facing(*TN_HANDS[0])]+[T@tn_facing(*h) for h in TN_HANDS[1:]]+[Hd@G_['wrist']]; j=int(np.clip(np.searchsorted(TN_AT,u)-1,0,len(R)-2)); x=(u-TN_AT[j])/(TN_AT[j+1]-TN_AT[j]); W_=slerp(R[j],R[j+1],bd_e(x))
    y=bd_e((u-.7)/.3); E_=tn_easy(); W1=G_['wrist'].T; sh={n:slerp(E_[n],W1@G_[n],y) for n in SUHA}; g=bd_e(u/.8); return tn_hold(D,P,wr,pole,W_,sh,.35+.13*g,.12+.10*g,1-bd_e(u/.3))
TN_LIFT=5.      # threading: how high the hand is lifted on the way, cm
def tn_thread(u):      # on all fours (0); his right hand lifted and slid through under his other arm, palm turning up (1, where tn_turn(0) starts)
    s='.R'; g=bd_places(); tw=np.array(TN_UNDER)*bd_e((u-.12)/.88); D,P=tn_body(tw,TN_SOFT[0]*u); F,W0,_=bd_flat(s); W0=ry(BD_YAW)@W0; w0=g['wrist'][s]
    if u<=0: return D,tn_hold(D,P,w0,bd_pole(D,s,BD_ELB),W0,F,BD_GIRD,0.,ease=.01),[BD_MAT]
    w1=tn_under_at(); x=bd_e(u); y=bd_e(u/.42); wr=np.array([w0[0]+(w1[0]-w0[0])*y,w0[1]+(w1[1]-w0[1])*x+TN_LIFT*np.sin(np.pi*min(1.,u*1.05))**1.2,w0[2]+(w1[2]-w0[2])*x]); Wm=tn_facing((.25,-.25,-.95),(-.7,.0,-.2)); W1=tn_facing(*TN_HANDS[0]); W_=slerp(W0,Wm,bd_e(u/.42)) if u<.42 else slerp(Wm,W1,bd_e((u-.42)/.5))
    E_=tn_easy(); q=bd_e(u/.3); p0=unit(bd_pole(D,s,BD_ELB)); pole=unit(p0*(1-x)+unit(np.array(TN_ELB[0]))*x); return D,tn_hold(D,P,wr,pole,W_,{n:slerp(F[n],E_[n],q) for n in SUHA},BD_GIRD+(.35-BD_GIRD)*x,.12*x,1.,max(.01,TN_EASE*x)),[BD_MAT]
TN_DRIFT=24.      # the mistake: how far his hips drift ahead of his knees, cm
def tn_drift(u):      # opened, his hips over his knees (0); drifted forward toward a plank (1)
    D,P=tn_body(np.array(TN_OPEN),TN_SOFT[1],TN_DRIFT*u); return D,tn_arm(D,P,1.),[BD_MAT]
def tn_drift0(u): D,P=tn_body(np.array(TN_UNDER),TN_SOFT[0],TN_DRIFT*u); return D,tn_arm(D,P,0.),[BD_MAT]      # the same, threaded
def tn_spots(D,P):      # places the marks need beside the bird dog's: his right elbow and fingertips; the middle of his back, where most of the turn is; and his upper back on both sides of the spine, on the skin
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; h=lambda b:HEADS[IDX[b]]; return {'tnelb':P[IDX['lowerarm01.R']],'tntip':P[IDX['finger3-3.R']],'tnmid':near(h('spine02')+np.array([-14.,-2.,1.])),**{'tnup'+n:near(h('spine01')+np.array([-14.,1.,sg*7.])) for n,sg in(('R',1),('L',-1))}}
MOVES.update(tnthread=tn_thread,tnturn=tn_turn,tndrift=tn_drift,tndriftu=tn_drift0)
TN_CHEST=(9.,-7.,5.,15.,60)      # opened, the chest on the side of his supporting arm bunches up under that shoulder and hangs like a breast from the side: from that shoulder joint, where it is (forward, up, in, cm), how far round it the skin is eased, and how many times
_tn_df=deform
def deform(D,P):
    X=_tn_df(D,P); w=_TN['open']=float(D['tn'][0]) if 'tn' in D else 0.      # how far opened, for the paint too (joints.py)
    if w<=0 or not TN_CHEST[4]: return X
    if TN_CHEST not in _TN: f,u,i,r,_=TN_CHEST; q=np.clip(1.5-1.5*np.linalg.norm(RESTB-HEADS[IDX['upperarm01.L']]-[f,u,i],axis=1)/r,0,1); _TN[TN_CHEST]=(q*q*(3-2*q))[:,None]
    q=_TN[TN_CHEST]*w
    for _ in range(TN_CHEST[4]): X=X+.6*q*(nbr(X)-X)
    return X
