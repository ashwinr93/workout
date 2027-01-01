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
FPN_TRI=((8.,6.2,-40.,14.6),(23.4,2.6,45.))      # the triceps' red along the upper arm, cm down from the shoulder joint: where it begins (least, more round the arm from this angle, most), and where it ends over the elbow
def fpn_red(o,chest=True):      # chest: False where the chest isn't red (the floor triceps extension). the chest and the triceps with calm edges. With his arms up the scan's triceps sends a torn flap down his side from the armpit, and its pale tendon cuts a notch into the red over the elbow: here it is one shape, rounded at both ends; the chest's lower corner is rounded too
    if 'fpnred' not in _co:
        st=lambda x,a,b:(lambda x:x*x*(3-2*x))(np.clip((x-a)/(b-a),0,1)); course('lats'); X=_co['rest']; t=bulk(['triceps']); k=np.zeros(NV); (lo,up,mid,most),(end,dn,at_)=FPN_TRI
        for s in('.R','.L'):
            a,e=head('upperarm01'+s),head('lowerarm01'+s); u=unit(e-a); d=np.array([0,0,-1. if s=='.R' else 1.]); d=unit(d-(d@u)*u); b=unit(np.cross(u,d)); b=b*np.sign(b[0]); v=X-a; g=v@u; r=np.degrees(np.arctan2(v@d,-(v@b)))      # r: round the arm, from its back towards his side
            k=np.maximum(k,(X[:,2]*a[2]>0)*st(g-np.minimum(lo+up*((r-mid)/80)**2,most),-.3,2.2)*(1-st(g-(end-dn*((r-at_)/90)**2),-2.2,.3)))
        x=0.
        for m,n in(*(((bulk(['chest']),FPN_ROUND),) if chest else ()),(t*k,FPN_ROUND//2)):
            c=st(m,.36,.62)
            for _ in range(n): c=.35*c+.65*nbf(c)
            x=np.maximum(x,m*st(c,.3,.52))
        for _ in range(6): x=.35*x+.65*nbf(x)
        _co['fpnred']=x,1-st(t,.1,.3)
    x,q_=_co['fpnred']
    for n in('main','bulk'): o.data.attributes[n].data.foreach_set('value',x.astype('f4'))
    v=np.empty(NV,'f4'); q=o.data.attributes['tendon'].data; q.foreach_get('value',v); q.foreach_set('value',(v*q_).astype('f4'))
FPN_ROUND=90      # how far the chest's corners are rounded, passes over the skin; the triceps' half as far
