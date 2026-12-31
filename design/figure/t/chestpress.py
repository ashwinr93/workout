# chestpress.py: the machine chest press. Read at the end of moves.py, after legcurl.py. The machine is put together from gym.py's parts, the way his hand shuts on a level bar is the squat's (bbsquat.py), his trunk against the pad the seated press's. Every name of its own starts with chp.
# He sits facing +x, the crease between the seat and the back pad at x=0 once the seat is at its height. Each press arm turns about a pivot low down beside his shins and carries a handle at its top; everything hangs from how far the arms have turned, and his hands follow the handles round their arc.
CHP_SEAT=(47.,3.,17.)      # the seat's face at the crease: how high off the floor; how much its front is tipped up, degrees; half its width
CHP_LONG=36.      # how far forward the seat goes
CHP_BACK=80.      # how steep the back pad is, degrees from flat
CHP_GIVE=.6      # how far he settles into the pads, cm
CHP_FEET=(52.,17.,0.,12.,0.)      # his ankles: ahead of the crease, from the middle, off the floor, toes out, heel up
CHP_PIV=(46.,20.,50.)      # where the press arms turn: ahead of the crease, off the floor, from the middle (outside his elbows, so that no arm of the machine crosses them)
CHP_Z=37.      # the middle of each handle, and so of each fist, from the middle, the weights down
CHP_IN=17.      # the pivots are set at an angle, as on many of these machines, so the handles come this much towards each other as they go forward, degrees: his elbows can then really close in
CHP_ARM=(8.4,15.)      # from the middle of a handle outwards: where the tube that carries it begins, and its corner
CHP_X=(25.5,30.,56.5)      # how far ahead of the crease the handles are: resting, the weights down; at the start of a rep, the weights just apart; pressed out
CHP_MID=14.5      # the middle of his chest: this far down from the line of his shoulder joints, on his body
CHP_CAM=33.      # it lifts the stack this much for each radian the arms turn, cm
CHP_TOWER=-82.      # the middle of the weight stack's tower, behind him
CHP_PIN=3      # how many plates are picked under the top one: a light weight
CHP_LOW=-12.      # before he sets it: how far too low the seat is, cm
CHP_BENT=10.      # how far his wrists are bent back, degrees
CHP_BLADE=(10.,5.)      # how far his collarbones are drawn back, at the start of a press and at its end, degrees
CHP_DOWN=-4.      # and how far down
CHP_POLE=((-.6,-.7,1.25),(-.2,-1.,.35))      # which way his right elbow points from the line between shoulder and hand, at the start and pressed out
CHP_SIT=(-6.,-9.,-10.,-5.,-4.)      # sat up off the back pad, before he sits back: how far each part leans back, degrees
CHP_SHRUG=(36.,24.)      # the mistake: how far his collarbones lift and how far his head sinks between them, degrees
_CHP={}
chp_e=lambda x,a=0.,b=1.:(lambda x:x*x*(3-2*x))(min(1.,max(0.,(x-a)/(b-a))))
chp_mix=lambda a,b,t:np.asarray(a,float)+(np.asarray(b,float)-np.asarray(a,float))*t
def chp_seat(dy=0.): t=np.radians(CHP_SEAT[1]); return np.array([0.,FL+CHP_SEAT[0]+dy,0.]),np.array([np.cos(t),np.sin(t),0.]),np.array([-np.sin(t),np.cos(t),0.])      # its crease, forward along it, straight out of it
# ---- his body
def chp_body(dy=0.,back=1.,feet=None):      # sat down, his back on the pad and his seat on the seat; dy: how far the seat is from its height; back: 0 sat up, 1 against the pad
    if 'body' not in _CHP:
        D=ip_trunk(so_lean(1.)); b,n=ip_dir(CHP_BACK); c,e,m=chp_seat()
        for s in('.R','.L'): D['upperleg01'+s]=rz(90.)@D['upperleg01'+s]
        P=fk(D,np.zeros(3)); X=quick(D,P,LX_PTS); Y=quick(D,P,LX_BUM); Y=Y[Y[:,0]<P[IDX['upperleg01.R']][0]+2]; A=np.stack([n[:2],m[:2]]); g=np.array([c@n-1.2-(X@n).min(),c@m-1.5-(Y@m).min()]); v=np.linalg.solve(A,g); _CHP['body']=fk(D,np.array([*v,0.]))[IDX['root']]
    b,_=ip_dir(CHP_BACK); r=_CHP['body']+b*(dy/b[1]); D=ip_trunk(tuple(p+(q-p)*back for p,q in zip(CHP_SIT,so_lean(1.)))); P=fk(D,r)
    for s in('.R','.L'): P=ip_leg(D,P,s,feet or CHP_FEET)
    D['bbl']=np.ones(1); D['chp']=np.array([0.,dy,back,0.]); return D,P
def chp_level():      # how high the middle of his chest is when the seat is right, from the room's zero: the handles are made level with it
    if 'level' not in _CHP: D,P=chp_body(); T=D['spine01']; _CHP['level']=float(((P[IDX['upperarm01.R']]+P[IDX['upperarm01.L']])/2-T[:,1]*CHP_MID+T[:,0]*12.)[1]); print('LOG chest press: middle of his chest off the floor',round(_CHP['level']-FL,1),'shoulders',(P[IDX['upperarm01.R']]-[0,FL,0]).round(1),'hip',(P[IDX['upperleg01.R']]-[0,FL,0]).round(1),'knee',(P[IDX['lowerleg01.R']]-[0,FL,0]).round(1))
    return _CHP['level']
# ---- the machine
def chp_pivot(): return np.array([CHP_PIV[0],FL+CHP_PIV[1],0.])
def chp_swing(a,s):      # one press arm turned a degrees from its rest: its pivot, and its turn. It is one stiff piece, so the handle turns with it
    if ('swing',s,a) not in _CHP: sg=1. if s=='.R' else -1.; t=np.radians(CHP_IN); _CHP['swing',s,a]=(chp_pivot()+[0,0,sg*CHP_PIV[2]],about(np.array([sg*np.sin(t),0.,np.cos(t)]),-a))
    return _CHP['swing',s,a]
def chp_on(a,s,out=0.):      # a place on it: along the handle, out from its middle
    p,Q=chp_swing(a,s); sg=1. if s=='.R' else -1.; return p+Q@(np.array([CHP_X[0],chp_level(),sg*(CHP_Z+out)])-p)
chp_handle=lambda a,s='.R':chp_on(a,s)
def chp_turn(x):      # how far the arms have turned when the handles are this far ahead of the crease, degrees
    if ('turn',x) not in _CHP: _CHP['turn',x]=0. if abs(x-CHP_X[0])<1e-9 else halve(0.,45.,26,lambda a:chp_handle(a)[0]>=x)
    return _CHP['turn',x]
chp_rise=lambda a:np.radians(max(0.,a))*CHP_CAM
def chp_machine(a,dy=0.,pin=0.,tower=True):      # the press arms turned so far, the seat so far from its height; pin: how far out it is drawn; tower: False leaves the weights out, for the view from in front, where their post stood up behind him as if it grew out of his head
    c,e,m=chp_seat(); q=c+[0,dy,0]; b,n=ip_dir(CHP_BACK); z=np.array([0,0,1.]); pt=lambda x,h,w=0.: np.array([x,FL+h,w]); o=[]; px,ph,pz=CHP_PIV
    o+=gym_pad(q+e*.8,e,m,CHP_LONG-.8,2*CHP_SEAT[2],6.5)+gym_pad(c-b*10.,b,n,81.,31.,7.)
    # the seat's post: a wide tube from the floor, a narrower one that slides in it, the sleeve and knob that hold it
    x=17.; o+=gym_beam(pt(x,4.),pt(x,24.),7.,7.,up=(1.,0,0))+gym_beam(pt(x,20.),q+e*x-m*7.,5.,5.,up=(1.,0,0))+gym_beam(q+e*4.-m*8.4,q+e*(CHP_LONG-6.)-m*8.4,8.,2.6,up=m)+gym_slide(pt(x,23.),(0,1.,0),z,(6.,9.,9.))
    # the frame: a beam along the floor from the tower, a post up behind the back pad, a cross beam behind his heels and an arm forward to each pivot
    k=c+b*62.-n*9.6; f=c+b*2.-n*9.6; o+=gym_beam(pt(CHP_TOWER+18.,3.),pt(x+3.5,3.),7.,6.)+gym_beam(pt(-24.,4.),pt(-24.,58.),6.,6.,up=(1.,0,0))+gym_beam(pt(-26.,56.),c+b*26.-n*9.,5.,6.)+gym_beam(f,k,6.,4.,up=n)
    w=pz+6.; o+=gym_beam(pt(x,3.,-w-2.5),pt(x,3.,w+2.5),6.,5.6)
    for sg in(1.,-1.):
        s='.R' if sg>0 else '.L'; k0,Q=chp_swing(a,s); ax=unit(np.array([sg*np.sin(np.radians(CHP_IN)),0.,np.cos(np.radians(CHP_IN))]))*sg; h,u=chp_on(a,s),unit(chp_on(a,s,1.)-chp_on(a,s))
        o+=gym_beam(pt(x+2.,3.,sg*w),pt(px+13.,3.,sg*w),5.,5.6,bev=1.4)+gym_beam(pt(px,4.,sg*w),pt(px,ph+3.,sg*w),4.4,6.,up=(1.,0,0))+gym_hub(k0+ax*7.6,ax,3.4,2.2)+gym_cyl(k0-ax*3.2,k0+ax*5.,2.9,'gymsteel',.4)
        o+=gym_tube([k0,chp_on(a,s,CHP_ARM[1]),chp_on(a,s,CHP_ARM[0])],2.1,bend=8.)+gym_cyl(h-u*8.6,h+u*9.,1.1,'gymframe',.3)+gym_handle(h,u,17.,1.4)
    if tower: o+=gym_pin(gym_stack(pt(CHP_TOWER,0.),chp_rise(a),CHP_PIN),pin)+gym_cable(pt(CHP_TOWER+18,8.),pt(x-3.,8.))
    return('gym',o)
CHP_OUT=11.      # how far out the pin is before, cm
# ---- his arms and hands
def chp_arm(D,P,s,d1,d2,back,up,gird=.2):      # bbsquat.py's arm, the collarbone and the blade turned back and up first
    sg=1. if s=='.R' else -1.; H,E_,W_=(HEADS[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); a,b=unit(E_-H),unit(W_-E_); n,m=np.cross(a,b),np.cross(d1,d2); R1,R2=frame_of(d1,m)@frame_of(a,n).T,frame_of(d2,m)@frame_of(b,n).T; T=D['spine01']@ry(-sg*back)@rx(-sg*up); sw=aim(T,T@a,d1)
    D['clavicle'+s]=T.copy(); D['shoulder01'+s]=slerp(T,sw,gird); D['upperarm01'+s]=slerp(sw,R1,.5); D['upperarm02'+s]=R1; D['lowerarm01'+s]=R2.copy(); D['lowerarm02'+s]=R2.copy(); return fk(D,P[IDX['root']])
def chp_reach(D,P,s,wr,pole,back,up):      # the wrist at a place, the elbow towards pole
    l1,l2=(np.linalg.norm(HEADS[IDX[b+s]]-HEADS[IDX['lowerarm01'+s]]) for b in('upperarm01','wrist'))
    for _ in range(4): H=P[IDX['upperarm01'+s]]; k=ik2(H,wr,l1,l2,pole); P=chp_arm(D,P,s,unit(k-H),unit(wr-k),back,up)
    return P
def chp_put(D,P,s,W_,g):      # the hand turned so, this far shut (0 open, 1 round the handle)
    G_=bbsq_grip(s,0.)[0]; h=None if g>=1 else bbl_open(s,g,0.,0.); w=G_['wrist'].T
    for n in['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING: D[n+s]=W_@w@G_[n] if h is None else W_@h[n] if n in h else W_
    settle(D,P,s); return fk(D,P[IDX['root']])
def chp_grip(D,P,s,a0,pole,back,up):      # where the wrist is and how the hand is turned when it is shut on its handle: the palm turns round it to follow the forearm, so that the wrist is bent back only CHP_BENT degrees
    G_,wr=bbsq_grip(s,0.); l1,l2=(np.linalg.norm(HEADS[IDX[b+s]]-HEADS[IDX['lowerarm01'+s]]) for b in('upperarm01','wrist')); c=chp_handle(a0,s); u=unit(chp_on(a0,s,1.)-c); N=aim(EYE3,np.array([0,0,1. if s=='.R' else -1.]),u); F_=lambda a:N@su_frame(180.+a); at=lambda a:c+F_(a)@wr
    def bent(a): H,w=P[IDX['upperarm01'+s]],at(a); return np.degrees(np.arcsin(np.clip(unit(w-ik2(H,w,l1,l2,pole))@(F_(a)@G_['wrist']@HAND[s]['pn']),-1,1)))
    for _ in range(7): a=halve(-150.,60.,14,lambda q:bent(q)>=CHP_BENT); P=chp_reach(D,P,s,at(a),pole,back,up)
    return at(a),F_(a)@G_['wrist'],P
def chp_poles(u,s): p=unit(chp_mix(*map(unit,map(np.array,CHP_POLE)),u)); return p*[1,1,1. if s=='.R' else -1.]
CHP_LAP=(24.,1.,16.)      # his hands before he takes the handles, resting on his thighs: how far from the hip joint the middle of the palm is, how far out, and how far the fingers point in, degrees
CHP_LAPPOLE=np.array([-1.,-.3,.6])
def chp_lap(D,P,s):      # a hand lying on its thigh, given from the hip joint and along the thigh, so that it tips up with it when the seat is low
    def on(P): t=unit(P[IDX['lowerleg01'+s]]-P[IDX['upperleg01'+s]]); y=unit(np.array([0,1.,0])-t*t[1]); return np.stack([t,y,np.cross(t,y)],1)
    if ('lap',s) not in _CHP:
        sg=1. if s=='.R' else -1.; D0,P0=chp_body(); H,K=P0[IDX['upperleg01'+s]],P0[IDX['lowerleg01'+s]]; t=unit(K-H); y=np.array([0,1.,0]); x,o,i=CHP_LAP; hd=unit(about(y,sg*i)@t-.12*y); W_=basis(hd,np.array([0,-1.,-.12*sg]))@basis(HAND[s]['hd'],HAND[s]['pn']).T
        T=quick(D0,P0,np.isin(np.argmax(WB,1),[IDX[b+s] for b in('upperleg01','upperleg02','lowerleg01')])); T=T[T[:,1]>H[1]]; wr=H+t*x-W_@HAND[s]['hd']*HAND[s]['len']*.8+np.array([0,12.,sg*o]); P0=chp_reach(D0,P0,s,wr,CHP_LAPPOLE*[1,1,sg],0.,0.); P0=chp_put(D0,P0,s,W_,0.); h=quick(D0,P0,np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.endswith(s) and n.startswith(('wrist','meta','finger'))]))[::3]
        d=np.hypot(h[:,None,0]-T[None,:,0],h[:,None,2]-T[None,:,2]); near=d.argmin(1); gap=h[:,1]-T[near,1]; gap=gap[d.min(1)<1.5]; F_=on(P0); _CHP['lap',s]=(F_.T@(wr-H-np.array([0,float(gap.min())-.35,0])),F_.T@W_)
    w,W_=_CHP['lap',s]; F_=on(P); return F_@w+P[IDX['upperleg01'+s]],F_@W_
def chp_hand(D,P,s,a,u,g=1.,shrug=0.,back=None):      # one hand; g: 0 on his thigh, 1 shut round its handle
    sg=1. if s=='.R' else -1.; bk=float(chp_mix(*CHP_BLADE,u)) if back is None else back; up=CHP_DOWN+(CHP_SHRUG[0]-CHP_DOWN)*shrug; pole=chp_poles(u,s)
    if g<=0: wr,W_=chp_lap(D,P,s); P=chp_reach(D,P,s,wr,CHP_LAPPOLE*[1,1,sg],0.,0.); return chp_put(D,P,s,W_,0.)
    if g>=1: wr,W_,P=chp_grip(D,P,s,a,pole,bk,up); return chp_put(D,P,s,W_,1.)
    w1,W1,_=chp_grip({k:v.copy() for k,v in D.items()},P.copy(),s,a,pole,bk,up); w0,W0=chp_lap(D,P,s); q=chp_e(g,0.,.6); r=chp_e(g,.58,.8); lag=np.array([-2.5,0.,0.])-W1@HAND[s]['pn']*5.; k=np.array([q,chp_e(g,0.,.42),chp_e(g,.12,.6)]); h=np.sin(np.pi*q)      # up between his legs and the handle, out over it, and down onto it: the open fingers never pass through it
    wr=w0+(w1+lag-w0)*k-lag*r+np.array([-4.*h,2.*h,0.]); P=chp_reach(D,P,s,wr,unit(chp_mix(CHP_LAPPOLE*[1,1,sg],pole,q)),bk*q,up*q); return chp_put(D,P,s,slerp(W0,W1,q),chp_e(g,.74,1.))
def chp_neck(D,shrug):      # his head sinks between his shoulders, as the shrugs of the arm circles and the W do
    for n,w in(('neck01',4.),('neck02',7.),('neck03',4.)): D[n]=rz(-w*CHP_SHRUG[1]/5*shrug)@D[n]
def chp_at(x,dy=0.,g=1.,shrug=0.,back=1.,pin=0.,blades=None):      # the handles x ahead of the crease
    D,P=chp_body(dy,back); a=chp_turn(x); u=(x-CHP_X[1])/(CHP_X[2]-CHP_X[1])
    if shrug: chp_neck(D,shrug); P=fk(D,P[IDX['root']])
    for s in('.R','.L'): P=chp_hand(D,P,s,a,min(1.,max(0.,u)),g if not isinstance(g,dict) else g[s],shrug,blades)
    D['chp']=np.array([a,dy,back,shrug,0. if isinstance(g,dict) else g]); return D,P,[chp_machine(a,dy,pin)]
# ---- what he does
chp_x=lambda u:float(chp_mix(CHP_X[1],CHP_X[2],u))
def chp_rep(u): return chp_at(chp_x(u))      # the weights just apart (0), pressed out (1)
def chp_fore(u): D,P,_=chp_rep(u); return D,P,[chp_machine(D['chp'][0],tower=False)]      # the same, seen from in front: the weights left out
def chp_first(u): return chp_at(float(chp_mix(CHP_X[0],CHP_X[2],u)))      # the first one: from the weights resting
def chp_fit(u): return chp_at(CHP_X[0],CHP_LOW*(1-chp_e(u)),0.)      # the seat goes up and he with it, until the handles are level with the middle of his chest
def chp_pinned(u): return chp_at(CHP_X[0],0.,0.,pin=CHP_OUT*(1-chp_e(u)))      # the pin goes all the way in
def chp_back(u): return chp_at(CHP_X[0],0.,0.,back=chp_e(u))      # he sits back against the pad
def chp_grab(u): return chp_at(CHP_X[0],0.,{'.R':min(1.,max(0.,u/.92)),'.L':min(1.,max(0.,(u-.08)/.92))})      # and takes the handles
CHP_UP,CHP_MIDWAY=.82,.4      # how far through the press he is with his shoulders up (they reach further, so his elbows would lock before the end), and while he draws them back
def chp_shrugged(u): return chp_at(chp_x(CHP_UP*chp_e(u)),shrug=chp_e(u,.1,1.))      # the mistake: his shoulders climb toward his ears as he presses
def chp_drop(u): return chp_at(chp_x(CHP_UP),shrug=1-chp_e(u))      # and come down again, back on the pad
CHP_FWD=(-24.,.5)      # before he draws his shoulders back: how far forward his collarbones are, degrees, and how much of the way back against the pad he is
def chp_set(u): return chp_at(chp_x(CHP_MIDWAY),back=float(chp_mix(CHP_FWD[1],1.,chp_e(u))),blades=float(chp_mix(CHP_FWD[0],chp_mix(*CHP_BLADE,CHP_MIDWAY),chp_e(u))))      # his shoulders go back against the pad
CHP_ALL=('chprep','chpfore','chpfirst','chpfit','chppin','chpback','chpgrab','chpshrug','chpdrop','chpset')
MOVES.update(chprep=chp_rep,chpfore=chp_fore,chpfirst=chp_first,chpfit=chp_fit,chppin=chp_pinned,chpback=chp_back,chpgrab=chp_grab,chpshrug=chp_shrugged,chpdrop=chp_drop,chpset=chp_set)
_chp_df=deform
def deform(D,P):      # his seat, his thighs and his back pressed flat on the pads; shrugged, the muscle beside his neck heaps up
    X=_chp_df(D,P)
    if 'chp' not in D: return X
    dy,sh=float(D['chp'][1]),float(D['chp'][3]); b,n=ip_dir(CHP_BACK); c,e,m=chp_seat()
    if sh: T=D['spine01']; X=ac_trap({'ac':[sh]},P@T,X@T)@T.T
    q=X-c; d=q@n; k=~HANDSB&(np.abs(X[:,2])<15.5)&(q@b>-9)&(q@b<71)&(d<-CHP_GIVE)&(d>-9); X=X+np.where(k,-CHP_GIVE-d,0.)[:,None]*n
    q=X-c-[0,dy,0]; d=q@m; k=~HANDSB&(np.abs(X[:,2])<CHP_SEAT[2])&(q@e>.8)&(q@e<CHP_LONG)&(d<-CHP_GIVE)&(d>-9); return X+np.where(k,-CHP_GIVE-d,0.)[:,None]*m
# ---- for the pictures
def chp_spots(D,P,X=None):      # places the lesson points at
    X=POSED['X'] if X is None else X; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; a,dy=D['chp'][:2]; z=np.array([0,0,1.]); T=D['spine01']; b,n=ip_dir(CHP_BACK); c,e,m=chp_seat(dy); g=GYM_ST; A=HEADS[IDX['upperarm01.R']]; ph=FL+g['shelf']+(g['n']-CHP_PIN-.5)*(g['thick']+g['gap'])
    R={'chpmid':near(np.array([A[0]+14.,A[1]-CHP_MID,0.])),'chpseat':c+e*CHP_LONG-m*3.,'chppin':np.array([CHP_TOWER,ph+chp_rise(a),g['half'][1]+4.]),'chppinin':np.array([CHP_TOWER,ph,g['half'][1]+16.]),'chpgap':np.array([CHP_TOWER,ph-g['thick']/2+chp_rise(a)/2,g['half'][1]]),'chpgapA':np.array([CHP_TOWER+g['half'][0],ph-g['thick']/2+chp_rise(a)/2,g['half'][1]]),'chppadtop':c-[0,dy,0]+b*71.}
    for s,k,sg in(('.R','R',1.),('.L','L',-1.)):
        S_,E_,W_,F_=(P[IDX[q+s]] for q in('upperarm01','lowerarm01','wrist','foot')); h=HEADS[IDX['upperarm01'+s]]; H=chp_handle(a,s); R.update({'chpsho'+k:S_,'chpelb'+k:E_,'chpwri'+k:W_,'chphand'+k:H,'chphandin'+k:chp_on(a,s,-8.6),'chptop'+k:near(h+np.array([0,8.,-sg*2.])),'chpfront'+k:near(h+np.array([8.,-1.,0])),'chpear'+k:P[IDX['head']]+D['head']@np.array([0.,6.,sg*8.]),'chpchest'+k:near(np.array([h[0]+12.,h[1]-9.,sg*9.])),'chptri'+k:near((h+HEADS[IDX['lowerarm01'+s]])/2+np.array([-6.,0,sg*1.])),'chpank'+k:F_,'chpsole'+k:np.array([F_[0]+6.,FL,F_[2]+sg*1.]),'chpside'+k:np.array([S_[0]+12.,chp_level()+dy,sg*17.]),'chpout'+k:S_+z*sg*22.})
        q=np.radians(12.)*sg; o=np.array([F_[0]+6.*np.cos(q),FL,F_[2]+6.*np.sin(q)]); f=np.array([np.cos(q),0,np.sin(q)]); w=np.array([-np.sin(q),0,np.cos(q)]); R.update({f'chpring{k}{i}':o+f*18.*np.cos(g_)+w*10.*np.sin(g_) for i,g_ in enumerate(np.linspace(0,2*np.pi,25))})      # a ring on the floor round each foot
    return R
