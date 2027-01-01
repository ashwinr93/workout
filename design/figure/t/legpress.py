# legpress.py: the seated leg press on a machine. Read at the end of moves.py, after legext.py and chestpress.py. The machine is put together from gym.py's parts; one leg is the sumo deadlift's (su_plant), done in the platform's own directions. Every name of its own starts with lgp.
# He sits facing +x, the crease between the seat and the back pad at x=0 once the seat is where it should be. The platform slides away from him along a rail; everything hangs from how far along it is, and his legs follow it: his feet stay flat on it, his hips stay where they are.
LGP_SEAT=(45.,12.,19.)      # the seat's face at the crease: how high off the floor; how much its front is tipped up, degrees; half its width
LGP_LONG=27.      # how far forward the seat goes: short, so that the backs of his thighs stay in sight
LGP_BACK=60.      # how steep the back pad is, degrees from flat
LGP_GIVE=.7      # how far he settles into the pads, cm
LGP_TIP=12.      # how far the top of the platform leans away from him, degrees: his ankles bend that much less
LGP_BEND=(90.,30.)      # his knees' bend at the start of a rep, the weights just apart, and at the end, plainly not straight, degrees
LGP_APART=2.2      # how far the weights are up at the start of a rep, cm
LGP_FOOT=(9.,14.5,10.)      # where his feet belong: how far the ankles are above his hip joints, how far each is from the middle (his hip joints are 10.8), toes out, degrees
LGP_FIRST=(5.5,8.5,1.)      # and before he sets them: low and close together
LGP_HEAD=(20.,13.)      # how far his neck and head lean back, degrees: a pad behind his head holds it up, so that he sees his feet
_LGP={}
lgp_e=lambda x,a=0.,b=1.:(lambda x:x*x*(3-2*x))(min(1.,max(0.,(x-a)/(b-a))))
lgp_mix=lambda a,b,t:np.asarray(a,float)+(np.asarray(b,float)-np.asarray(a,float))*t
lgp_seat=lambda:(lambda t:(np.array([0.,FL+LGP_SEAT[0],0.]),np.array([np.cos(t),np.sin(t),0.]),np.array([-np.sin(t),np.cos(t),0.])))(np.radians(LGP_SEAT[1]))      # its crease, forward along it, straight out of it
# ---- his body
LGP_SIT=(0.,0.,-8.,-14.,-9.)      # before he presses back into the pad: how much further forward (-) each part of him is, degrees
def lgp_lean(back=1.): return tuple(a+b*(1-back) for a,b in zip((*ip_lie(LGP_BACK)[:3],*LGP_HEAD),LGP_SIT))
def lgp_body(shift=0.,back=1.):      # sat down, his back on the pad and his seat on the seat; shift: how far the whole seat is from its place, forward +; back: 0 before he presses his back and head into the pad
    if 'body' not in _LGP:
        D=ip_trunk(lgp_lean()); b,n=ip_dir(LGP_BACK); c,e,m=lgp_seat()
        for s in('.R','.L'): D['upperleg01'+s]=rz(100.)@D['upperleg01'+s]
        P=fk(D,np.zeros(3)); X=quick(D,P,LX_PTS); Y=quick(D,P,LX_BUM); Y=Y[Y[:,0]<P[IDX['upperleg01.R']][0]+2]; A=np.stack([n[:2],m[:2]]); g=np.array([c@n-1.3-(X@n).min(),c@m-1.6-(Y@m).min()]); v=np.linalg.solve(A,g); _LGP['body']=fk(D,np.array([*v,0.]))[IDX['root']]
    D=ip_trunk(lgp_lean(back)); D['lgp']=np.zeros(1); return D,fk(D,_LGP['body']+np.array([shift,0,0]))
def lgp_hip(): D,P=lgp_body(); return (P[IDX['upperleg01.R']]*[1,1,0]).copy()
# ---- the platform: its own directions as a floor has them (up along it for ahead, straight out of it towards him for up)
LGP_M=rz(90.-LGP_TIP)
def lgp_ankle(x,s,f):      # where the ankle is. x: how far the platform's middle line at hip height is ahead of his hips' place; f=(above his hips, from the middle, off the platform, toes out, heel up)
    h,z,off,toe,heel=f; sg=1. if s=='.R' else -1.; o=lgp_hip()+np.array([x,0,0]); a=o+LGP_M[:,0]*h+np.array([0,0,sg*z]); return a+LGP_M[:,1]*(AY+off)
def lgp_leg(D,P,s,x,f):      # one leg: the foot on the platform, or off it; with the heel up, the foot turns round the line its toes bend at and the toes stay
    M=LGP_M; h,z,off,toe,heel=f; sg=1. if s=='.R' else -1.; E={k:M.T@v if np.shape(v)==(3,3) else v for k,v in D.items()}; Q=P@M; A=M.T@lgp_ankle(x,s,f)
    if heel>.05:
        yaw=-sg*(toe-SS_AXIS); flat=iu_foot(E,s,0.,yaw).copy(); A=A-flat+iu_foot(E,s,heel,yaw); F_,T_=E['foot'+s].copy(),E['toes'+s].copy()
    su_plant(E,Q,s,A,toe,0.)
    if heel>.05: E['foot'+s]=F_; D['lgptoes'+s]=T_
    for b in('upperleg01','upperleg02','lowerleg01','lowerleg02','foot'): D[b+s]=M@E[b+s]
    return fk(D,P[IDX['root']])
def lgp_bend(P,s='.R'): return float(180-np.degrees(np.arccos(np.clip(unit(P[IDX['upperleg01'+s]]-P[IDX['lowerleg01'+s]])@unit(P[IDX['foot'+s]]-P[IDX['lowerleg01'+s]]),-1,1))))
def lgp_x():      # how far the platform is: resting, the weights down; at the start of a rep; at the end
    if 'x' not in _LGP:
        f=(LGP_FOOT[0],LGP_FOOT[1],0.,LGP_FOOT[2],0.); D,P=lgp_body(); at=lambda x:lgp_bend(lgp_leg(D,P,'.R',x,f)); a,b=(halve(35.,100.,16,lambda x:at(x)<=g) for g in LGP_BEND); _LGP['x']=(a-LGP_APART,a,b); print('LOG leg press: the platform rests, starts and ends at',[round(q,1) for q in _LGP['x']],'cm; his knees bent',[round(at(q),1) for q in _LGP['x']],'hips off the floor',round(lgp_hip()[1]-FL,1),'ahead of the crease',round(lgp_hip()[0],1))
    return _LGP['x']
def lgp_feet(w=1.,off=0.,heel=0.): h,z,t=lgp_mix(LGP_FIRST,LGP_FOOT,w); return(float(h),float(z),off,float(t),heel)
# ---- the machine
LGP_TOWER=-86.      # the middle of the weight stack's tower, behind the seat
LGP_TALL=100.
LGP_RAIL=22.      # how high the rail's middle is, off the floor
LGP_PLATE=(64.,52.,-14.)      # the platform: how wide, how tall, and where its lower edge is from his hips' height
LGP_GRIP=((3.,-1.,27.5),20.)      # where a hand holds its handle: ahead of the crease, above the seat, from the middle; and how much its front is tipped up, degrees
LGP_PIN=2      # how many plates are picked under the top one: a light weight
def lgp_grip(s,shift=0.): (x,y,z),t=LGP_GRIP; t=np.radians(t); return np.array([x+shift,FL+LGP_SEAT[0]+y,z if s=='.R' else -z]),np.array([np.cos(t),np.sin(t),0.])
def lgp_wheels(): r=GYM_RUN; a=LGP_TOWER+38.; return[(np.array([a,FL+11.+r,0.]),-1),(np.array([a-2*r,FL+LGP_TALL+12.,0.]),1),(np.array([LGP_TOWER+r,FL+LGP_TALL+12.,0.]),1)]
def lgp_lug(x): o=lgp_hip(); return np.array([o[0]+x-3.,FL+11.,0.])      # where the cable is tied to the platform's carriage, under the rail
def lgp_rise(x): return max(0.,x-lgp_x()[0])
def lgp_machine(x,shift=0.,pin=0.):      # the platform so far away, the seat so far from its place; pin: how far out it is drawn
    c,e,m=lgp_seat(); c=c+np.array([shift,0,0]); b,n=ip_dir(LGP_BACK); z=np.array([0,0,1.]); y=np.array([0,1.,0]); pt=lambda x,h,q=0.: np.array([x,FL+h,q]); o=[]; H=lgp_hip(); end=H[0]+lgp_x()[2]+28.
    o+=gym_pad(c-e*13.,e,m,LGP_LONG+13.,2*LGP_SEAT[2],6.5)+gym_pad(c+b*4.,b,n,60.,32.,7.5)
    # the head's own pad, thicker, on the same board
    o+=lgp_headpad(c,b,n)
    # the seat's carriage: a sleeve on the rail, a post up to the seat, a beam up behind the pad
    q=c+b*26.-n*10.6; x0=c[0]+2.; o+=gym_beam(c-e*9.-m*8.6,c+e*(LGP_LONG-8.)-m*8.6,8.,3.,up=m)+gym_beam(pt(x0,LGP_RAIL+3.),c+e*2.-m*9.,8.,10.,up=(1.,0,0))+gym_slide(pt(x0,LGP_RAIL),(1.,0,0),z,(17.,10.,9.6))+gym_beam(c-e*8.-m*9.4,q,7.,4.,up=n)+gym_beam(q,c+b*72.-n*10.6,7.,4.,up=n)
    # the frame: a beam along the floor to the tower with a foot at the front, two posts, the rail between them
    a=LGP_TOWER+20.; k=LGP_TOWER+46.; o+=gym_beam(pt(a,3.),pt(end,3.),8.,6.)+gym_beam(pt(end,2.8,-30.),pt(end,2.8,30.),8.,5.6,bev=1.4)+gym_beam(pt(end-1.,4.),pt(end-1.,LGP_RAIL+3.),7.,7.,up=(1.,0,0))+gym_beam(pt(k,LGP_RAIL),pt(end+2.5,LGP_RAIL),6.,6.)
    for s in(-1,1): o+=gym_beam(pt(k+3.,4.,s*5.4),pt(k+3.,LGP_RAIL+3.,s*5.4),4.,6.,up=(1.,0,0))
    # the platform: a plate on two arms from a sleeve on the rail
    w,t,l=LGP_PLATE; M=LGP_M; g=H+np.array([x,0,0]); u,f=M[:,0],-M[:,1]; pc=g+u*(l+t/2); R=np.stack([u,f,np.cross(u,f)],1); xs=g[0]+13.
    o+=[('box',pc+f*.5,np.array([t/2-2.2,.5,w/2-2.2]),R,'gymframe',.3),('box',pc+f*1.1,np.array([t/2,.7,w/2]),R,'gymsteel',.6),('box',pc+f*2.6,np.array([t/2-1.5,1.1,w/2-1.5]),R,'gymframe',.8)]      # a dark face for his feet to show on, in a pale rim
    o+=gym_slide(pt(xs,LGP_RAIL),(1.,0,0),z,(22.,10.,9.6))
    for s in(-1,1): o+=gym_beam(pt(xs+4.,LGP_RAIL+3.,s*3.4),g+u*(l+t*.62)+f*5.6+z*s*3.4,4.4,6.,up=(1.,0,0))
    o+=gym_beam(g+u*(l+t*.3)+f*5.2-z*w*.36,g+u*(l+t*.3)+f*5.2+z*w*.36,5.,3.6,up=u)
    # the cable: from under the platform's carriage back along the rail, up in front of the tower, over it and down to the weights
    G=lgp_lug(x); o+=gym_beam(G+[3.,-2.,0],G+[3.,8.,0],3.,4.,up=(1.,0,0)); W=lgp_wheels(); rise=lgp_rise(x); C,_=gym_reeve(G,W,gym_top(pt(LGP_TOWER,0.),rise)); o+=gym_line(C)
    o+=gym_pulley(W[0][0],(1.,0,0),11.)+gym_pulley(W[1][0],(0,-1.,0),9.5)+gym_pulley(W[2][0],(0,-1.,0),9.5)+gym_beam(pt(LGP_TOWER+18.,LGP_TALL),pt(W[1][0][0]+4.,LGP_TALL),6.,5.)
    # the side handles
    for s in('.R','.L'): h,t_=lgp_grip(s,shift); v=h-t_*9.-[0,7.,0]; o+=gym_handle(h,t_)+gym_tube([h+t_*5.,h-t_*9.,v,np.array([v[0],v[1]-1.,0.])],1.2,'gymframe',4.)
    o+=gym_pin(gym_stack(pt(LGP_TOWER,0.),rise,LGP_PIN,tall=LGP_TALL,cable=False),pin); return('gym',o)
LGP_CUSH=(75.,9.,13.)      # the head's pad: how far up the back pad its middle is, half its height and width
def lgp_headpad(c,b,n):      # as thick as it takes to reach the back of his head
    if 'head' not in _LGP: D,P=lgp_body(); X=quick(D,P,np.isin(np.argmax(WB,1),[i for n_,i in IDX.items() if n_.startswith(('head','neck'))]))-lgp_seat()[0]; u=X@b; k=(np.abs(u-LGP_CUSH[0])<LGP_CUSH[1]-3)&(np.abs(X[:,2])<9); _LGP['head']=float((X@n)[k].min())+LGP_GIVE; print('LOG leg press: the pad behind his head stands out',round(_LGP['head'],1),'cm; his head is',round(float(u.min()),1),'to',round(float(u.max()),1),'up the pad')
    u,h,w=LGP_CUSH; t=_LGP['head']; q=(t+7.5)/2; return[('box',c+b*u+n*(t-q),np.array([h,q,w]),np.stack([b,n,np.array([0,0,1.])],1),'gympad',3.)]
# ---- his hands
LGP_POLE=(-1.,-.1,.5)
def lgp_arm(D,P,s,wr,W_,shut,pole=LGP_POLE):
    sg=1. if s=='.R' else -1.
    for _ in range(4): H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),np.array(pole)*[1,1,sg]); P=arm_set(D,P,s,unit(k-H),unit(wr-k),.12); P=yt_girdle(D,P,s,2.,-2.)
    for n,q in tr_hand(s,shut).items(): D[n+s]=W_@q
    settle(D,P,s); return fk(D,P[IDX['root']])
def lgp_shut(D,P,s,shift):      # where the wrist is and how the hand is turned when it is shut round its handle, the wrist as straight as that allows
    if ('shut',s) not in _LGP:
        D,P=lgp_body(); c,ax=lgp_grip(s); G_,m,a_=ip_shut(s); fw=np.array([.2,-1.,0])
        for _ in range(8): W_=basis(ax,fw)@basis(a_,HAND[s]['hd']).T; wr=c-W_@m; P=lgp_arm(D,P,s,wr,W_,1.); fw=unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]])
        _LGP['shut',s]=(wr,W_)
    w,W_=_LGP['shut',s]; return w+np.array([shift,0,0]),W_
LGP_LAP=(33.,0.,-14.,30.,35.)      # his hands before he takes the handles, resting on the outsides of his thighs: how far from the hip joint the middle of the palm is, how far off the line, how far the fingers point in, how far down, and how far round to the outside of the thigh, degrees
LGP_LAPPOLE=(-.8,-.8,.5)
def lgp_lap(D,P,s):      # a hand lying on its thigh, given from the hip joint and along the thigh, so that it goes with it
    def on(P): t=unit(P[IDX['lowerleg01'+s]]-P[IDX['upperleg01'+s]]); y=unit(np.array([0,1.,0])-t*t[1]); return np.stack([t,y,np.cross(t,y)],1)@rx(LGP_LAP[4]*(1. if s=='.R' else -1.))
    if ('lap',s) not in _LGP:
        sg=1. if s=='.R' else -1.; D0,P0=lgp_body(0.,0.)
        for q in('.R','.L'): P0=lgp_leg(D0,P0,q,lgp_x()[0],lgp_feet(0.))
        H=P0[IDX['upperleg01'+s]]; F_=on(P0); x,o,i,dn,_=LGP_LAP; y=np.array([0,1.,0]); hd=rz(-dn)@about(y,sg*i)@np.array([1.,0,0]); W_=basis(hd,rz(-dn)@np.array([0,-1.,-.1*sg]))@basis(HAND[s]['hd'],HAND[s]['pn']).T; T=quick(D0,P0,np.isin(np.argmax(WB,1),[IDX[b+s] for b in('upperleg01','upperleg02','lowerleg01')])); T=(T-H)@F_; T=T[T[:,1]>0]
        w=np.array([x,14.,sg*o])-W_@HAND[s]['hd']*HAND[s]['len']*.8; P0=lgp_arm(D0,P0,s,H+F_@w,F_@W_,0.,LGP_LAPPOLE); h=(quick(D0,P0,np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.endswith(s) and n.startswith(('wrist','meta','finger'))]))[::3]-H)@F_
        d=np.hypot(h[:,None,0]-T[None,:,0],h[:,None,2]-T[None,:,2]); near=d.argmin(1); gap=h[:,1]-T[near,1]; gap=gap[d.min(1)<1.5]; _LGP['lap',s]=(w-[0,float(gap.min())-1.05,0],W_)
    w,W_=_LGP['lap',s]; F_=on(P); return F_@w+P[IDX['upperleg01'+s]],F_@W_
def lgp_hand(D,P,s,g,shift=0.):      # from his thigh (0) out, down and shut round the handle (1)
    if g>=1: return lgp_arm(D,P,s,*lgp_shut(D,P,s,shift),1.)
    if g<=0: return lgp_arm(D,P,s,*lgp_lap(D,P,s),0.,LGP_LAPPOLE)
    sg=1. if s=='.R' else -1.; w1,W1=lgp_shut(D,P,s,shift); w0,W0=lgp_lap(D,P,s); go=lgp_e(g,0.,.8); a,h=np.sin(np.pi*go**1.2),np.sin(np.pi*go**.7); return lgp_arm(D,P,s,w0+(w1-w0)*go+np.array([-2.*a,2.*h,sg*9.*a]),slerp(W0,W1,lgp_e(g,.05,.8)),lgp_e(g,.76,1.),lgp_mix(LGP_LAPPOLE,LGP_POLE,go))
def lgp_at(x,feet=None,shift=0.,hands=1.,back=1.,pin=0.):
    D,P=lgp_body(shift,back); f=lgp_feet() if feet is None else feet; f=f if isinstance(f,dict) else {'.R':f,'.L':f}; h=hands if isinstance(hands,dict) else {'.R':hands,'.L':hands}
    for s in('.R','.L'): P=lgp_leg(D,P,s,x,f[s])
    for s in('.R','.L'): P=lgp_hand(D,P,s,h[s],shift)
    D['lgp']=np.array([x,shift,back,lgp_bend(P),pin,min(h.values())]); return D,P,[lgp_machine(x,shift,pin)]
# ---- what he does
LGP_NEAR=8.      # before he moves the seat: how far too near the platform it is, cm
lgp_go=lambda u:float(lgp_mix(lgp_x()[1],lgp_x()[2],u))
def lgp_rep(u): return lgp_at(lgp_go(u))      # his knees at a right angle, the weights just apart (0); pressed out, his knees still bent (1)
def lgp_first(u): return lgp_at(float(lgp_mix(lgp_x()[0],lgp_x()[2],u)))      # the first one: from the weights resting
def lgp_fit(u): return lgp_at(lgp_x()[0],lgp_feet(0.),LGP_NEAR*(1-lgp_e(u)),0.,0.)      # the seat goes back and he with it, until his knees are at a right angle
def lgp_pinned(u): return lgp_at(lgp_x()[0],lgp_feet(0.),0.,0.,0.,LGP_OUT*(1-lgp_e(u)))      # the pin goes all the way in
LGP_OUT=11.
def lgp_place(u):      # his feet, one after the other, up to the middle of the platform and apart
    f=lambda a,b:(lambda g:lgp_feet(g,4.*np.sin(np.pi*g)))(lgp_e(u,a,b)); return lgp_at(lgp_x()[0],{'.R':f(0.,.5),'.L':f(.5,1.)},0.,0.,0.)
def lgp_grab(u): return lgp_at(lgp_x()[0],hands={'.R':min(1.,max(0.,(u-.1)/.82)),'.L':min(1.,max(0.,(u-.18)/.82))},back=lgp_e(u,0.,.5))      # his back and head into the pad, his hands round the handles
LGP_LOW=(-1.,14.5,10.)      # the mistake: his feet too low on the platform
LGP_HEEL=40.      # and how far his heels lift, degrees
def lgp_lowfeet(heel,w=0.,off=0.): h,z,t=lgp_mix(LGP_LOW,LGP_HIGH,w); return(float(h),float(z),off,float(t),heel)
LGP_HIGH=(11.,14.5,10.)      # and where he puts them right: a little higher
def lgp_fault(u): g=lgp_e(u); return lgp_at(lgp_go(.55*(1-g)),lgp_lowfeet(LGP_HEEL*lgp_e(u,.15,1.)))      # as his knees bend, his heels come off
def lgp_fix(u):      # one foot after the other goes up, flat
    f=lambda a,b:(lambda g:lgp_lowfeet(LGP_HEEL*(1-g),g,3.*np.sin(np.pi*g)))(lgp_e(u,a,b)); return lgp_at(lgp_go(0.),{'.R':f(0.,.55),'.L':f(.45,1.)})
def lgp_flat(u): return lgp_at(lgp_go(u),lgp_lowfeet(0.,1.))      # and stay flat as he presses
LGP_ALL=('lgprep','lgpfirst','lgpfit','lgppin','lgpplace','lgpgrab','lgpfault','lgpfix','lgpflat')
MOVES.update(lgprep=lgp_rep,lgpfirst=lgp_first,lgpfit=lgp_fit,lgppin=lgp_pinned,lgpplace=lgp_place,lgpgrab=lgp_grab,lgpfault=lgp_fault,lgpfix=lgp_fix,lgpflat=lgp_flat)
_lgp_df=deform
def lgp_toes(D,X):      # up on his toes against the platform: what lies ahead of the joints his toes bend at stays flat on it (pushup.py's way, in the platform's directions)
    Y=X@LGP_M; done=False
    for s in('.R','.L'):
        if 'lgptoes'+s not in D: continue
        T=D['lgptoes'+s]; F0,c,ax,tip=T[:3],T[3],T[4],T[5][0]; done=True; k=IDX['foot'+s]; q=np.where(WB[:,k]>.3)[0]; fw=np.cross(ax,[0,1.,0]); fw=fw*np.sign(fw[0]); v=(RESTB[q]-c)@F0.T; d=v@fw; t=np.clip((d+IU_BEND[0])/IU_BEND[1],0,1); t=t*t*(3-2*t); B=np.array([about(ax,-tip*(1-x)) for x in np.linspace(0,1,41)]); y=np.einsum('nij,nj->ni',B[np.round(t*40).astype(int)],v); Y[q]+=(y-v@B[0].T)*WB[q,k][:,None]
    return Y@LGP_M.T if done else X
LGP_BIG=np.argmax(WB,1); LGP_OWN=lambda s,*b:np.isin(LGP_BIG,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)])
LGP_BELLY=LGP_OWN('','spine','breast')&(RESTB[:,0]>0)&(RESTB[:,1]<HEADS[IDX['spine02']][1]+6); LGP_TOPS={s:LGP_OWN(s,'upperleg02','lowerleg01')&(RESTB[:,0]>HEADS[IDX['upperleg01'+s]][0]) for s in('.R','.L')}
def lgp_fold(X):      # his knees up, the tops of his thighs meet the bottom of his belly: each gives way by half, so that they press together and never pass through each other
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    F=lambda m:[g for g in quadsB.tolist() if m[g].all()]
    if 'fold' not in _LGP: _LGP['fold']=(F(LGP_OWN('','spine','breast')),{s:F(LGP_OWN(s,'upperleg','lowerleg01')) for s in('.R','.L')})
    def into(X,f,q):      # how far these points are inside that skin, and which way is out
        T=BVHTree.FromPolygons([tuple(x) for x in X],f); i=np.where(q)[0]; r=np.zeros_like(X)
        for k in i:
            h,n,_,d=T.find_nearest(Vector(X[k]))
            if d<8: n=np.array(n); v=X[k]-np.array(h); r[k]=n*(d+.1)*(v@n<-.7*d)
        return r
    for _ in range(4):
        mv=np.zeros_like(X); top=0.
        for s in('.R','.L'): a,b=into(X,_LGP['fold'][0],LGP_TOPS[s]),into(X,_LGP['fold'][1][s],LGP_BELLY); mv+=.6*(a+b); top=max(top,np.abs(a).max(),np.abs(b).max())
        if top==0: break
        w=mv.copy()
        for _ in range(3): w=np.where(np.abs(mv)>0,mv,.9*nbr(w))
        X=X+w
    return X
def deform(D,P):      # his seat, his thighs, his back and his head pressed flat on the pads, his soles flat on the platform, the deep fold at his hips smooth, his fingers mended
    X=_lgp_df(D,P)
    if 'lgp' not in D or len(D['lgp'])<6: return X
    x,sh=float(D['lgp'][0]),float(D['lgp'][1]); X=su_thin(D,P,su_hips(D,P,X)); X=lgp_fold(X); X=lgp_toes(D,X); X=su_fingers(D,P,X); b,n=ip_dir(LGP_BACK); c,e,m=lgp_seat(); s_=np.array([sh,0,0])
    q=X-c-s_; d=q@n; k=~HANDSB&(np.abs(X[:,2])<16)&(q@b>4)&(q@b<64)&(d<-LGP_GIVE)&(d>-9); X=X+np.where(k,-LGP_GIVE-d,0.)[:,None]*n
    q=X-c-s_; d=q@m; k=~HANDSB&(np.abs(X[:,2])<LGP_SEAT[2])&(q@e>-13)&(q@e<LGP_LONG)&(d<-LGP_GIVE)&(d>-9); X=X+np.where(k,-LGP_GIVE-d,0.)[:,None]*m
    o=lgp_hip()+np.array([x,0,0]); p=LGP_M[:,1]; d=(X-o)@p; k=(WB[:,IDX['foot.R']]+WB[:,IDX['foot.L']]>.3)&(d<0)&(d>-4.); return X+np.where(k,-d,0.)[:,None]*p
# ---- for the pictures
def lgp_spots(D,P):      # places the lesson points at: each hip, knee, ankle, heel and toe, on their near sides; the backs of his heels on the platform; the pin; the gap in the stack; the handles and his hands; the line of the back pad, his seat and his lower back; the platform's middle
    X=POSED['X']; x,sh,bk,bend,pin,h=(float(v) for v in D['lgp']); c,e,m=lgp_seat(); c=c+np.array([sh,0,0]); b,n=ip_dir(LGP_BACK); z=np.array([0,0,1.]); M=LGP_M; g=GYM_ST; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; o=lgp_hip()+np.array([x,0,0]); y=FL+g['shelf']+(g['n']-LGP_PIN-.5)*(g['thick']+g['gap']); up=lgp_rise(x)
    R={'lgppin':np.array([LGP_TOWER,y+up,g['half'][1]+4.+pin]),'lgppinin':np.array([LGP_TOWER,y+up,g['half'][1]+16.]),'lgpplate':o+M[:,0]*(LGP_PLATE[2]+LGP_PLATE[1]/2),'lgpplateA':o+M[:,0]*LGP_PLATE[2]+z*LGP_PLATE[0]/2,'lgpplateB':o+M[:,0]*(LGP_PLATE[2]+LGP_PLATE[1])+z*LGP_PLATE[0]/2,'lgpbackA':c+b*3.+z*16.,'lgpbackB':c+b*34.+z*16.,'lgpseat':c+e*LGP_LONG*.5+z*LGP_SEAT[2]-m*4.,'lgpunder':c+np.array([2.,-LGP_SEAT[0]+LGP_RAIL,6.]),'lgphead':P[IDX['head']]+D['head']@np.array([-8.,8.,0.]),'lgpeye':P[IDX['head']]+D['head']@np.array([9.,8.,0.])}
    U,Q,W=(X-c)@b,(X-c)@n,X[:,2]; f=o+z*LGP_FOOT[1]+M[:,1]*9.; R.update({'lgptoeA':f+M[:,0]*(LGP_FOOT[0]+19.),'lgptoeB':f+M[:,0]*(LGP_FOOT[0]+31.)}); f=(Q<2.5)&LGP_OWN('','root','pelvis','spine')&(W>0); t=np.linspace(7.,30.,8); w=np.polyval(np.polyfit(t,[W[f&(np.abs(U-v)<2.5)].max() for v in t],2),t); R.update({f'lgplow{i}':c+b*t[i]+n*1.+z*w[i] for i in range(8)})      # up the platform from over his toes; and the edge of his lower back where it lies on the pad
    q=y+up/2-(g['thick']+g['gap'])/2; R.update({'lgpgap':np.array([LGP_TOWER,q,g['half'][1]]),'lgpgapA':np.array([LGP_TOWER+g['half'][0],q,g['half'][1]]),'lgpgapB':np.array([LGP_TOWER-g['half'][0],q,g['half'][1]])})
    for s,k,sg in(('.R','',1.),('.L','L',-1.)):
        H,K_,A=(P[IDX[q+s]] for q in('upperleg01','lowerleg01','foot')); h0,k0=HEADS[IDX['upperleg01'+s]],HEADS[IDX['lowerleg01'+s]]; F=D['foot'+s]; t=about(np.array([0,1.,0]),-sg*17.)@np.array([1.,0,0]); w=lgp_grip(s,sh); foot=A-(((A-o)@M[:,1])*M[:,1])
        R.update({'lgphip'+k:H+z*sg*9.,'lgpknee'+k:K_+z*sg*6.,'lgpkneeC'+k:K_,'lgpank'+k:A,'lgpheel'+k:A+F@(-t*5.5-[0,6.5,0]),'lgptoe'+k:A+F@(t*17.-[0,5.,0]),'lgpfoot'+k:foot,'lgphand'+k:P[IDX['finger3-1'+s]],'lgphandle'+k:w[0],'lgpquad'+k:near(h0+(k0-h0)*.55+np.array([9.,0,sg*2.])),'lgpquadO'+k:near(h0+(k0-h0)*.55+np.array([3.,0,sg*9.])),'lgpglute'+k:near(h0+np.array([-9.,-3.,sg*7.])),'lgpcap'+k:near(k0+np.array([8.,0,0])),'lgpcapn'+k:near(k0+np.array([8.,0,0]))+unit((D['upperleg02'+s]+D['lowerleg01'+s])@np.array([1.,0,0]))*20.,'lgpwideA'+k:o+M[:,0]*(LGP_FOOT[0]+4.)+z*sg*1.2,'lgpwideB'+k:o+M[:,0]*(LGP_FOOT[0]+4.)+z*sg*9.})
        a=np.linspace(0,2*np.pi,25); q=foot+M[:,0]*6.; R.update({f'lgpring{k}{i}':q+M[:,0]*18.*np.cos(g_)+z*9.5*np.sin(g_) for i,g_ in enumerate(a)})      # a ring on the platform round each foot
    return R
