# boxsq.py: the box squat to a bench. Read at the end of moves.py. Every name of its own starts with bxs, since all the exercises share one space.
# The legs and trunk are the squats' own (moves.py squat_at) with a line of their own in SQ: a taller chest than moves.py's boxsquat, which stays as it was and no film uses now. The red, its swelling and the plain skin are the bodyweight squat's (bwsquat.py).
SQ['bxs']=dict(st=17.5,toes=14.,shin=32.5,level=.8,lean=45.,lead=.55,knees=.8,back=7.,open=dict(spine03=3.,spine02=10.,spine01=17.,neck01=17.,neck02=16.,neck03=15.,head=12.))      # as moves.py's SQ says
BXS_OUT=(8.5,16.)      # how far outside the shoulder each hand hangs, cm: stood, and on the seat, where his knees are wide
BXS_FWD=(1.,3.)      # and how far in front of it: on the seat the hands hang beside his shins, clear of the bench behind them
BXS_SOFT=1.2      # his arms look straight but are never locked: this much short of long_arm, cm
BXS_HAND=(.4,1.7)      # an empty hand hanging: how bent its fingers are, and how close together (easy_hand); its thumb lies along them, as the bird dog's does (bd_long)
BXS_TURN=14.      # how far its palm faces back, as a relaxed arm hangs, degrees
def bxs_seat():
    if 'bxseat' not in _B: _B['bxseat']=seat_top(*squat_at('bxs',1.))
    return _B['bxseat']
def bxs_bench(y=None): return ('seat',SEATD[0]-SEATD[1],SEATD[0],-SEATD[2],SEATD[2],bxs_seat() if y is None else y)
def bxs_arms(D,P,r,grip=False,wide=0.):      # both arms hanging from the shoulders, however his chest leans; r: 0 stood, 1 on the seat; wide: a little further out while he steps, cm
    pr=[]; r=ez_(r); o=BXS_OUT[0]+(BXS_OUT[1]-BXS_OUT[0])*r+wide+(3. if grip else 0.); x=BXS_FWD[0]+(BXS_FWD[1]-BXS_FWD[0])*r
    for s,sg in(('.R',1.),('.L',-1.)):
        L=long_arm(P,s)-BXS_SOFT; P=arm_place(D,P,s,P[IDX['upperarm01'+s]]+np.array([x,-np.sqrt(L*L-o*o-x*x),sg*o]),np.array([-1.,0,.15*sg]))
        if grip: P,db=ip_hold(D,P,s,np.array([1.,0,0])); pr.append(db); continue
        t=np.radians(BXS_TURN); W_=basis(unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]]),np.array([-np.sin(t),0,-sg*np.cos(t)]))@basis(HAND[s]['hd'],HAND[s]['pn']).T
        for n,m in {**easy_hand(s,*BXS_HAND),**{q:m for q,m in bd_long(s).items() if q.startswith('finger1')}}.items(): D[n+s]=W_@m
        P=fk(D,P[IDX['root']]); settle(D,P,s); P=fk(D,P[IDX['root']])
    return P,pr
def bxs_at(u,grip=False,level=None):
    D,P=squat_at('bxs',u,level); y=bxs_seat() if level is None else seat_top(D,P); D['bxs']=np.array([u]); D['seat']=np.array([y,SEATD[0],SEATD[0]-SEATD[1]]); P,pr=bxs_arms(D,P,u,grip); return D,P,pr+[bxs_bench(y)]
def bxsrep(u): return bxs_at(u)      # stood in front of the bench (0), his seat just touching it (1)
def bxsdb(u): return bxs_at(u,True)
def bxsseat(u): return bxs_at(1.,level=SQ['bxs']['level']+9.*(2*u-1))      # sat back on a seat that rises and sinks with him: lower (0), thighs level (.5), higher (1)
def bxsstep(u,grip=False):      # stood a step in front of the bench (0), one foot back and then the other, looking ahead, to just in front of it (1, where the rep starts)
    D,P=squat_at('bxs',0.); D['bxs']=np.zeros(1); g={'.R':ez_((u-.03)/.45),'.L':ez_((u-.50)/.45)}; q=SQ['bxs']; f=lambda s:np.sin(np.pi*min(1,max(0,g[s])))**1.5
    P=P+np.array([STEPB*(1-.5*(ez_(u/.62)+ez_((u-.38)/.62))),-1.9*(np.sin(np.pi*u)**2)**.6,-3.*f('.R')+3.*f('.L')])
    for s,sg in(('.R',1.),('.L',-1.)): plant(D,P,s,np.array([STEPB*(1-g[s]),FL+AY+3.2*f(s),sg*q['st']]),q['toes'],0.,9.*f(s))
    P=fk(D,P[IDX['root']]); P,pr=bxs_arms(D,P,0.,grip,3.*np.sin(np.pi*u)**2); return D,P,pr+[bxs_bench()]
def bxsstepdb(u): return bxsstep(u,True)
BXS_CAVE,BXS_CAVEAT=16.,.8      # the mistake: how far each knee falls in, cm; and how far down he is
def bxscave(u):      # on the way up from the seat, his knees falling in (1) from over his toes (0)
    global CAVE
    CAVE=BXS_CAVE*u
    try: return bxs_at(BXS_CAVEAT)
    finally: CAVE=0.
_bxs_df=deform
def deform(D,P):      # whole fingers, and a smooth armpit
    X=_bxs_df(D,P); return armpit(D,P,su_fingers(D,P,X)) if 'bxs' in D else X
def bxs_spots(D,P):      # places the marks need: the bodyweight squat's; the middle of each foot's heel on the floor; where his seat meets the bench, on the near side
    r=bq_spots(D,P); X=POSED['X']; y=D['seat'][0] if 'seat' in D else bxs_seat(); q=X[np.isin(np.argmax(WB,1),[IDX['root'],IDX['pelvis.R'],IDX['upperleg01.R'],IDX['upperleg02.R']])&(X[:,2]>4)&(X[:,0]<SEATD[0])]
    low=q[q[:,1]<q[:,1].min()+.8].mean(0) if len(q) else np.array([SEATD[0]-4.,y,8.]); r.update({'bxsmeet':np.array([low[0],y,low[2]]),'bxsedge':np.array([SEATD[0]-SEATD[1],y-4,SEATD[2]])}); return r
BXS_ALL=('bxsrep','bxsdb','bxsseat','bxsstep','bxsstepdb','bxscave')
MOVES.update(bxsrep=bxsrep,bxsdb=bxsdb,bxsseat=bxsseat,bxsstep=bxsstep,bxsstepdb=bxsstepdb,bxscave=bxscave)
