# triceps.py: the floor triceps extension. Read at the end of moves.py. The body lying still, the dumbbells beside his hips and the way he takes them are the floor press's (press.py), with whole fingers; everything after that is here. x is towards his feet, y up, z out to his right. Every name of its own starts with tr.
# The whole lesson is an upper arm that doesn't move: its direction is worked out once (tr_tip), and a rep only turns the forearm about the elbow's own hinge.
TR_LONG=36.      # the elbow joint's bend with the arm long: it looks straight and is never locked (measure.py)
TR_BEND=122.      # and at the bottom, a little past a right angle to the eye (it looks some 35 less than the joint's)
TR_OUT=2.      # how far his upper arms lean out to the sides, so his elbows are a shoulder's width apart, degrees
TR_SPLAY=7.      # how far out the hinge turns the forearms as they fold, so the weights come down either side of his head and not on his ears, degrees
TR_CHEST=5.      # pressed up over his chest: this far to his feet's side of his shoulder joints, cm
TR_EYE=1.5      # tipped back: how far beyond his eyes the weights are, cm
TR_DRIFT,TR_DBEND=34.,71.      # the mistake: how much further back his upper arms go, and the elbow joint's bend there, degrees
TR_DB=(5.,23.,5.8)      # the dumbbells: how thick, how long, and how long each head is, cm: lighter than the press's
TR_TIPS=(2.,2.3)      # how far a bent elbow's point stands out, and how broad it is, cm
_TR={}
tr_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
def tr_hand(s,g):      # his hand from open (0) to shut round a handle (1), each bone as turned from the wrist
    if ('op',s) not in _TR: _TR['op',s]={'wrist':EYE3,**{f'metacarpal{i}':EYE3 for i in range(1,5)},**{(n[:-2] if n.endswith(('.R','.L')) else n):m for n,m in easy_hand(s).items()}}
    G_,O_=ip_shut(s)[0],_TR['op',s]; r={'wrist':EYE3,**{f'metacarpal{i}':slerp(O_[f'metacarpal{i}'],G_[f'metacarpal{i}'],g) for i in range(1,5)}}
    for i in range(1,6):
        a=b=c=EYE3
        for j in(1,2,3): n=f'finger{i}-{j}'; c=c@slerp(a.T@O_[n],b.T@G_[n],g); a,b=O_[n],G_[n]; r[n]=c
    return r
def tr_shut(D,P,s,ax,g=1.):      # press.py's shut_on with that hand
    G_,c,a=ip_shut(s); fw=unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]]); W_=basis(ax,fw)@basis(a,HAND[s]['hd']).T
    for n,m in tr_hand(s,g).items(): D[n+s]=W_@m
    settle(D,P,s); P=fk(D,P[IDX['root']]); return P,P[IDX['wrist'+s]]+W_@c
def tr_press(f,*a):      # one of press.py's moves, with these hands
    global hand_shape,shut_on,_F,L_DB
    tr_body(); [tr_hand(s,1.) for s in('.R','.L')]; was=hand_shape,shut_on,_F,L_DB; hand_shape,shut_on,_F,L_DB=(lambda s,g,op=None:tr_hand(s,g)),tr_shut,_TR.setdefault('F',{}),TR_DB[1]
    try: D,P,pr=f(*a)
    finally: hand_shape,shut_on,_F,L_DB=was
    D={k:v.copy() for k,v in D.items()}; D.pop('fp',None); D['tr']=np.array([0.,0.]); return D,P.copy(),[p+TR_DB if p[0]=='db' else p for p in pr]
def tr_body(): D,P=floor_lie(); D.pop('fp',None); D['tr']=np.array([0.,0.]); return D,P
def tr_dirs(tip,bend):      # the right arm: which way the upper arm, the forearm and the handle (thumb's end) point, for an upper arm tipped back so far from upright and an elbow joint bent so far
    t,o,f=np.radians(tip),np.radians(TR_OUT),np.radians(TR_SPLAY); d1=np.array([-np.sin(t)*np.cos(o),np.cos(t)*np.cos(o),np.sin(o)]); n=np.array([np.cos(t)*np.sin(f),np.sin(t)*np.sin(f),np.cos(f)]); n=unit(n-(n@d1)*d1); d2=about(n,bend)@d1; return d1,d2,np.cross(n,d2)
def tr_arms(D,P,d1,d2,ax):
    pr=[]
    for s,sg in(('.R',1.),('.L',-1.)): m=np.array([1,1,sg]); P=arm_set(D,P,s,d1*m,d2*m); P,db=ip_hold(D,P,s,ax*m); pr.append(db+TR_DB)
    return D,P,pr+[WIDE_MAT]
def tr_eye(D,P): return P[IDX['head']]+D['head']@(np.mean([v.mean(0) for _,v in EY],0)-HEADS[IDX['head']])      # between his eyes
def tr_tip():      # how far back his arms are tipped, degrees: over his chest, and with the weights over his eyes
    if 'tip' not in _TR:
        def at(tip): D,P=tr_body(); D,P,pr=tr_arms(D,P,*tr_dirs(tip,TR_LONG)); return pr[0][1][0],P[IDX['upperarm01.R']][0],tr_eye(D,P)[0]
        a=halve(-30,30,11,lambda t:(lambda w,s,e:w<s+TR_CHEST)(*at(t))); b=halve(-10,60,11,lambda t:(lambda w,s,e:w<e-TR_EYE)(*at(t))); _TR['tip']=(a,b); print('LOG triceps: arms tipped back',round(a,1),'then',round(b,1))
    return _TR['tip']
def tr_pose(tip,bend): D,P=tr_body(); D['tr']=np.array([tip-tr_tip()[1],bend]); return tr_arms(D,P,*tr_dirs(tip,bend))
def tr_ext(u): return tr_pose(tr_tip()[1],TR_LONG+(TR_BEND-TR_LONG)*u)      # the rep: long arms (0) to a little past a right angle (1); his upper arms never move
def tr_back(u): a,b=tr_tip(); return tr_pose(a+(b-a)*u,TR_LONG)      # long arms tipped back, from over his chest (0) to over his eyes (1)
def tr_drift(u): return tr_pose(tr_tip()[1]+TR_DRIFT*u,TR_LONG+(TR_DBEND-TR_LONG)*u)      # the mistake: the upper arms go back with the weights
def tr_up(u):      # from his chest, upper arms on the floor (0: where the press's lift ends), to long arms over his chest (1)
    if 'low' not in _TR: _TR['low']=way('.R',AB[1],rest_e(AB[1],90.,AB[1]))
    e1,e2,ax=tr_dirs(tr_tip()[0],TR_LONG); s1,s2=_TR['low'],np.array([0,1.,0]); a=np.degrees(np.arccos(np.clip(s1@e1,-1,1))); d1=about(unit(np.cross(s1,e1)),a*u)@s1; d2=unit(s2+(e2-s2)*u); D,P=tr_body(); D,P,pr=tr_arms(D,P,d1,d2,unit(np.array([-1.,0,0])*(1-u)+ax*u)); return D,P,pr
def tr_lift(u): return tr_press(press_lift,u)      # the dumbbells from beside his hips to his chest
def tr_take(u): return tr_press(press_take,u)      # his open hands closing on them
def tr_sit(u): return tr_press(press_sit,u)      # sat between them, rolled down on to his back
_tr_df=deform
def deform(D,P):      # lying, his back settles on the mat, whole fingers and a smooth armpit (the dead bug's); and a bent elbow has a point: the bone's end, which the skin alone rounds off
    if 'tr' not in D: return _tr_df(D,P)
    E_=dict(D); E_['bug']=np.ones(1); X=_tr_df(E_,P)
    for s in('.R','.L'):
        H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); u,f=unit(E_-H),unit(A-E_); k=tr_ez((np.degrees(np.arccos(np.clip(u@f,-1,1)))-60)/70)
        if k: t=unit(.55*u-f); v=X-E_; g=v@t; m=np.exp(-(np.linalg.norm(v-g[:,None]*t,axis=1)/TR_TIPS[1])**2)*np.clip(g/2,0,1)*(np.linalg.norm(v,axis=1)<14); X=X+(TR_TIPS[0]*k*m)[:,None]*t
    return X
MOVES.update(trext=tr_ext,trback=tr_back,trdrift=tr_drift,trup=tr_up,trlift=tr_lift,trtake=tr_take,trsit=tr_sit)
TR_ALL=('trext','trback','trdrift','trup','trlift','trtake','trsit')
def tr_spots(D,P):      # places the marks need: each shoulder, elbow, wrist, hand and dumbbell; the red on his skin; his eyes; the mat under each foot
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; r={'eyes':tr_eye(D,P),'crown':P[IDX['head']]+D['head']@np.array([0,20.,0])}
    for s,m,sg in(('.R','R',1.),('.L','L',-1.)):
        S_,E_,W_,F_=(P[IDX[q+s]] for q in('upperarm01','lowerarm01','wrist','foot')); a_,e_=(HEADS[IDX[q+s]] for q in('upperarm01','lowerarm01'))
        r.update({'sho'+m:S_,'elb'+m:E_,'wri'+m:W_,'hand'+m:P[IDX['finger3-1'+s]],'w'+m:np.array(PROPS['w' if m=='R' else 'w2']),'tri'+m:near(a_+(e_-a_)*.5+np.array([-9.,0,0])),'sole'+m:np.array([F_[0]+8.,FL,F_[2]]),'tip'+m:E_+unit(E_-S_)*5.})
    return r
