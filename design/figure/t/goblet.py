# goblet.py: the goblet squat's newer skin, red and swelling. Read at the end of moves.py. Every name of its own starts with gsq, since all the exercises share one space.
# The squat itself, the cupped hands and the lift are moves.py's (squat_at, cupping, gobletup), which the box squat shares, so nothing there changes. Here his hands are drawn whole and his armpits smooth, and the red is the bodyweight squat's (bwsquat.py): soft at its edge, thicker as the muscles shorten, the same way box and barbell squats of that kind are.
GSQ_LIFT={('.R','4'):((1,6),(2,-15),(3,-25)),('.R','5'):((1,6),(2,-15),(3,-25))}      # degrees his right hand's last two fingers open, joint by joint, to lie as the left's do: the shared cup bends them into the steel
def gsq_cup(s):      # moves.py's cupped hand, those fingers opened until they lie on the steel
    if ('gsq',s) not in _B:
        G_,wr=cup(s); G_={k:v.copy() for k,v in G_.items()}; H=HAND[s]; ax=np.cross(H['hd'],H['pn']); W_=G_['wrist']
        for (z,i),q in GSQ_LIFT.items():
            for k,d in q:
                if z==s: G_[f'finger{i}-{k}']=W_@about(ax,d)@W_.T@G_[f'finger{i}-{k}']
        _B['gsq',s]=(G_,wr)
    return _B['gsq',s]
def gsq_run(f):
    def go(u):
        was={s:cup(s) for s in('.R','.L')}; new={s:gsq_cup(s) for s in was}
        try:
            for s in was: _B['cup',s]=new[s]
            D,P,pr=f(u)
        finally:
            for s in was: _B['cup',s]=was[s]
        D={k:v.copy() for k,v in D.items()}; D['gsq']=np.ones(1); return D,P,pr
    return go
def gsq_up(u):      # moves.py's gobletup with his elbows ending just where the squat has them, so nothing shifts between the two, and the second hand given longer to come up: the dumbbell in one hand by his side (0), curled up on its end against his chest, the other hand cupped under its head, and then the first hand let go of the handle to cup it too, its thumb first, so it slips in under the head (1, where the squat starts)
    D,P=squat_at('goblet',0.); c1,F1=at_chest(D,P); D0,P0={k:v.copy() for k,v in D.items()},P.copy(); P0,pr=arms_hung(D0,P0,11.5,3.,True); c0=pr[0][1]; F0=basis((0,-1.,0),(1.,0,0)); a,b,c=ez_(u/.44),ez_((u-.12)/.5),(u-.64)/.36; low,up=np.array([-1.,-.4,.2]),D['spine01']@np.array([.1,-1.,-.2]); fl=lambda v,sg:v*np.array([1,1,sg])
    # the hand with the dumbbell in it
    f=c0+(c1-c0)*a+np.array([13.,0,7.])*np.sin(np.pi*a)*(1-.3*a); F_=slerp(F0,F1,a)
    Q,R={k:v.copy() for k,v in D0.items()},P0.copy(); wr=f+np.array([0,8.,2.]); po=unit(low*(1-a)+up*a)
    for _ in range(6): arm_to(Q,R,'.R',wr,pole=po); R=fk(Q,R[IDX['root']]); R,db=holding(Q,R,'.R',F_[:,1],-1.); wr=wr+f-db[1]
    WH,GH=hand_now(Q,'.R'); wH=R[IDX['wrist.R']].copy(); P=P0
    for k in D: D[k]=D0[k]
    G_,w_=cup('.R'); W1=F1@G_['wrist']; GC={n:G_['wrist'].T@m for n,m in G_.items()}; out=-W1@HAND['.R']['pn']; w1=c1+F1@w_; o=opened('.R')
    rel=mixed(GH,o,ez_(c/.28)) if c<.28 else {**mixed(o,GC,ez_((c-.76)/.24)),**mixed({n:o[n] for n in o if n.startswith('finger1')},GC,ez_((c-.32)/.36))}; W_=slerp(WH,W1,ez_((c-.2)/.68)); at=bez([wH,wH+np.array([1.,-1.,12.]),w1+out*11+np.array([0,-3.,0]),w1],ez_((c-.16)/.72)) if c>0 else wH
    P=hand_to(D,P,'.R',W_,rel,at,po)
    # the other, up from his side; the same hand at rest as in the box squat, since it holds nothing yet
    E_,S_={k:v.copy() for k,v in D.items()},P.copy(); S_,_=arms_hung(E_,S_,9.,3.); W0,G0_=hand_now(E_,'.L'); w0=S_[IDX['wrist.L']].copy(); G_,w_=cup('.L'); W1=F1@G_['wrist']; GC={n:G_['wrist'].T@m for n,m in G_.items()}; out=-W1@HAND['.L']['pn']; w1=c1+F1@w_; o=opened('.L')
    rel=mixed(G0_,o,ez_(b/.6)) if b<.7 else mixed(o,GC,ez_((b-.7)/.3)); at=bez([w0,w0+np.array([16.,6.,-3.]),w1+out*11+np.array([0,-6.,0]),w1],min(1.,b/.93)); x=ez_(b/.9); H=HAND['.L']; WM=basis(np.array([.93,.35,.1]),np.array([0,0,1.]))@basis(H['hd'],H['pn']).T      # half way: fingers forward, palm in
    P=hand_to(D,P,'.L',slerp(slerp(W0,WM,x),slerp(WM,W1,x),x),rel,at,fl(unit(low*(1-b)+up*b),-1))
    return D,P,[('db',f,F_[:,1],F_[:,2])]
_gsq_df=deform
def deform(D,P):
    X=_gsq_df(D,P); return armpit(D,P,su_fingers(D,P,X)) if 'gsq' in D else X
MOVES.update({k:gsq_run(f) for k,f in dict(gobletsquat=gobletsq,gobletup=gsq_up,gobletcave=gobletcave).items()})
def gsq_spots(D,P):      # places the marks need: the front of the far thigh and the back of the near buttock (the bodyweight squat's); each hand; the dumbbell's top; the front of his stomach on the skin; between his shoulder blades
    r=bq_spots(D,P); X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; c,ax=np.array(PROPS['w']),D['spine01']@_B['gob'][1][:,1]
    r.update({'gsqtop':c+ax*L_DB/2,'gsqbelly':near(HEADS[IDX['spine04']]+np.array([14.,2.,0])),'gsqback':near(HEADS[IDX['spine01']]+np.array([-14.,-4.,3.])),'gsqR':P[IDX['finger3-1.R']],'gsqL':P[IDX['finger3-1.L']]}); return r
