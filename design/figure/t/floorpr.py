# floorpr.py: the dumbbell floor press's newer hands and skin. Read at the end of moves.py. Every name of its own starts with fpn, since all the exercises share one space.
# The body lying still, the arms and the ways of the dumbbells are press.py's, which the dead bug and the triceps extension use too, so nothing there changes: its moves are run here with whole fingers shut on the handle (incline.py's ip_shut), the way triceps.py does it.
_FPN={}
def fpn_hand(s,g):      # his hand from open (0) to shut round a handle (1), each bone as turned from the wrist
    if ('op',s) not in _FPN: _FPN['op',s]={'wrist':EYE3,**{f'metacarpal{i}':EYE3 for i in range(1,5)},**{(n[:-2] if n.endswith(('.R','.L')) else n):m for n,m in easy_hand(s).items()}}
    G_,O_=ip_shut(s)[0],_FPN['op',s]; r={'wrist':EYE3,**{f'metacarpal{i}':slerp(O_[f'metacarpal{i}'],G_[f'metacarpal{i}'],g) for i in range(1,5)}}
    for i in range(1,6):
        a=b=c=EYE3
        for j in(1,2,3): n=f'finger{i}-{j}'; c=c@slerp(a.T@O_[n],b.T@G_[n],g); a,b=O_[n],G_[n]; r[n]=c
    return r
def fpn_shut(D,P,s,ax,g=1.):      # press.py's shut_on with that hand
    G_,c,a=ip_shut(s); fw=unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]]); W_=basis(ax,fw)@basis(a,HAND[s]['hd']).T
    for n,m in fpn_hand(s,g).items(): D[n+s]=W_@m
    settle(D,P,s); P=fk(D,P[IDX['root']]); return P,P[IDX['wrist'+s]]+W_@c
def fpn_run(f):      # one of press.py's moves, with these hands
    def go(u):
        global hand_shape,shut_on,_F
        floor_lie(); [fpn_hand(s,1.) for s in('.R','.L')]; was=hand_shape,shut_on,_F; hand_shape,shut_on,_F=(lambda s,g,op=None:fpn_hand(s,g)),fpn_shut,_FPN.setdefault('F',{})
        try: D,P,pr=f(u)
        finally: hand_shape,shut_on,_F=was
        D={k:v.copy() for k,v in D.items()}; D['fpn']=np.ones(1); return D,P.copy(),pr
    return go
_fpn_df=deform
def deform(D,P):      # lying, his back settles on the mat, whole fingers and a smooth armpit (the dead bug's)
    if 'fpn' not in D: return _fpn_df(D,P)
    E_=dict(D); E_['bug']=np.ones(1); return _fpn_df(E_,P)
FPN=dict(press=press_at,presslift=press_lift,presstake=press_take,presssit=press_sit,flared=flared,bounced=bounced)
MOVES.update({k:fpn_run(f) for k,f in FPN.items()})
def fpn_spots(D,P):      # places the marks need: the floor all along under each upper arm, on the side you see it from; the front of the shoulder and the backs of the arms on the skin
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; r={}
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)):
        S_,E_=P[IDX['upperarm01'+s]],P[IDX['lowerarm01'+s]]; a_,e_=(HEADS[IDX[b+s]] for b in('upperarm01','lowerarm01')); r.update({'fpnA'+n:np.array([S_[0]-3.,FL,E_[2]+sg*7.]),'fpnB'+n:np.array([E_[0]+6.,FL,E_[2]+sg*7.]),'fpnT'+n:near(a_+(e_-a_)*.55+np.array([-9.,0,0])),'fpnD'+n:near(a_+np.array([8.,0.,sg*3.])),'fpnC'+n:near(np.array([a_[0]+13.,a_[1]-8.,sg*8.]))})
    return r
