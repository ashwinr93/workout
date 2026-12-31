# latpulldown.py: the lat pulldown on a machine. Read at the end of moves.py. The machine is put together from gym.py's parts: this one brought the wheels, the cable over them and the wide bar. Every name of its own starts with lpd.
# He sits facing the machine, +x, his hip joints over x=0. Everything hangs from where the middle of the bar is: his arms reach for it, the cable runs from it over the two wheels, and the weights are up by exactly what the bar has pulled out.
LPD_SEAT=(44.,-15.,15.,13.)      # the seat's face: how high off the floor; from and to, along x; half its width
LPD_GIVE=.8      # how far he settles into the seat and the thigh rollers, cm
LPD_LEAN=((3.,1.,0.,0.,0.),(15.,14.,13.,5.,1.))      # how far each part of him leans back: pelvis, lower back, chest, neck, head: sat up tall, and as he pulls, degrees
LPD_OPEN=0.      # his chest open (trunk_at's last number)
LPD_FEET=(22.,17.,0.,12.,0.)      # his ankles: ahead of his hips, from the middle, off the floor, toes out, heel up. Under his knees or a little behind them
LPD_TOP=(8.,.2)      # the bar at the top of a rep: how far ahead of his hips; how much nearer than his arms can reach (they look straight, never locked), cm
LPD_LOW=(7.6,1.9)      # at the bottom: how far the bar's middle is above his shoulder joints, and its gap to the skin of his upper chest, cm
LPD_BOW=7.      # half way down the bar passes his face: how much further forward it is there than on a straight line, cm
LPD_WIDE=25.      # how far from the middle each hand holds it: his forearms are then upright at the bottom, seen from behind
LPD_WX=9.      # where the cable comes down from the front wheel
LPD_TOWER=90.      # the middle of the weight stack's tower
LPD_BLADE=((-5.,13.),(13.,-12.))      # his collarbones: how far back round his ribs and up, at the top and at the bottom, degrees
LPD_GIRD=(.44,.20)      # how much of the arm's turn his shoulder blade takes, at the top and at the bottom
LPD_POLE=((.6,-.6,.42),(0.,-1.,.35),(.1,-1.,1.05))      # which way his right elbow goes, as his chest sees it: at the top, half way and at the bottom
LPD_BACK=3.      # how far his wrists are bent back, degrees
_LPD={}
lpd_e=lambda x,a=0.,b=1.:(lambda x:x*x*(3-2*x))(min(1.,max(0.,(x-a)/(b-a))))
lpd_mix=lambda v,t:np.asarray(v[0],float)+(np.asarray(v[1],float)-np.asarray(v[0],float))*t
lpd_curve=lambda v,t:np.asarray(v[0])*(1-t)*(1-2*t)+np.asarray(v[1])*4*t*(1-t)+np.asarray(v[2])*t*(2*t-1)      # through three values, at 0, a half and 1
lpd_at=lambda x,h,z=0.:np.array([x,FL+h,z])
# ---- his body
LPD_BUM=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('root','pelvis','upperleg01','spine05'))])
lpd_mid=lambda P,b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2
def lpd_hip():      # how high his hip joints are when he sits: his seat pressed a little into the pad
    if 'hip' not in _LPD:
        D,P=lpd_body(1.,(0.,100.))
        for s in('.R','.L'): P=lx_leg(D,P,s,0.,90.)
        Y=quick(D,P,LPD_BUM); Y=Y[Y[:,0]<4]; _LPD['hip']=float(100.-Y[:,1].min()+FL+LPD_SEAT[0]-2*LPD_GIVE); print('LOG lat pulldown: hip joints off the floor',round(_LPD['hip'],1))
    return _LPD['hip']
def lpd_body(lean=1.,hip=None,feet=None,l=None):      # lean: sat up tall (0), leaning back a little (1); hip: his hip joints, ahead and off the floor; l: the lean of each part given instead
    l=tuple(lpd_mix(LPD_LEAN,lean)) if l is None else tuple(l); D=trunk_at(*l,LPD_OPEN); P=fk(D,np.zeros(3)); h=(0.,lpd_hip()) if hip is None else hip; P=fk(D,lpd_at(*h)-lpd_mid(P,'upperleg01'))
    f=LPD_FEET if feet is None else feet; f=f if isinstance(f,dict) else {'.R':f,'.L':f}
    if hip is None or hip[1]!=100.:
        for s in('.R','.L'): P=ip_leg(D,P,s,f[s])
    return D,P
# ---- his arms
def lpd_arm(D,P,s,d1,d2,gird,bk,up): P=arm_set(D,P,s,d1,d2,gird); return yt_girdle(D,P,s,bk,up)
def lpd_fist(D,P,s,c,z,pole,gird,bk,up,g=1.,back=None,low=-60.):      # bbsquat.py's fist on a level bar, with a shoulder blade that also goes up and down: one hand over the bar whose middle is at c, z cm along it, the elbow towards pole; the palm turns round the bar with the forearm. g: 0 an open hand, 1 shut; low: how far forward the palm may turn
    sg=1. if s=='.R' else -1.; back=LPD_BACK if back is None else back; G_,wr=bbsq_grip(s,0.); h=bbl_open(s,g,0.,0.) if g<1 else None
    l1,l2=(np.linalg.norm(HEADS[IDX[b+s]]-HEADS[IDX['lowerarm01'+s]]) for b in('upperarm01','wrist')); at=lambda a:np.array(c,float)+[0,0,sg*z]+su_frame(180.+a)@wr
    def bent(a): H,w=P[IDX['upperarm01'+s]],at(a); return np.degrees(np.arcsin(np.clip(unit(w-ik2(H,w,l1,l2,pole))@(su_frame(180.+a)@G_['wrist']@HAND[s]['pn']),-1,1)))
    for _ in range(12): a=halve(low,150,13,lambda q:bent(q)>=back); F_=su_frame(180.+a); w=at(a); H=P[IDX['upperarm01'+s]]; k=ik2(H,w,l1,l2,pole); P=lpd_arm(D,P,s,unit(k-H),unit(w-k),gird,bk,up)
    W_=F_@G_['wrist']
    for n in['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING: D[n+s]=F_@G_[n] if h is None else W_@h[n] if n in h else W_
    if g<1:
        for j in(1,2,3): D[f'finger1-{j}'+s]=rz(-BBSQ_DOWN*(1-g))@D[f'finger1-{j}'+s]
    settle(D,P,s); return fk(D,P[IDX['root']])
def lpd_hands(D,P,c,u,g=1.,pole=None):      # both hands on the bar. u: how far the arms are pulled down, 0 to 1
    T=D['spine01']; q=unit(lpd_curve([unit(np.array(v)) for v in LPD_POLE],u)) if pole is None else unit(np.array(pole,float)); b,p=lpd_mix(LPD_BLADE,u); gi=float(lpd_mix(LPD_GIRD,u))
    for s,m in(('.R',np.ones(3)),('.L',np.array([1,1,-1.]))): P=lpd_fist(D,P,s,c,LPD_WIDE,T@(q*m),gi,float(b),float(p),g)
    return P
LPD_CHEST=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('spine','clavicle','shoulder','neck','breast'))])
def lpd_low(D,P):      # the bar at the bottom of a rep: at his upper chest, just off the skin
    if 'low' not in _LPD:
        E={k:v.copy() for k,v in D.items()}; c=lpd_mid(P,'upperarm01')+[14.,LPD_LOW[0],0]; r=GYM_BAR[0]+LPD_LOW[1]
        for _ in range(3): Q=lpd_hands(E,P,c,1.,pole=LPD_POLE[2]); y=lpd_mid(Q,'upperarm01')[1]+LPD_LOW[0]; X=quick(E,Q,LPD_CHEST); X=X[np.abs(X[:,2])<22]; d=np.abs(X[:,1]-y); m=d<r; c=np.array([float((X[m,0]+np.sqrt(r*r-d[m]**2)).max()),y,0.])
        _LPD['low']=c
    return _LPD['low'].copy()
def lpd_high(D,P,u=0.,x=None):      # the bar as high as his straight arms hold it
    x=LPD_TOP[0] if x is None else x; E={k:v.copy() for k,v in D.items()}; y=lpd_mid(P,'upperarm01')[1]+62.
    for _ in range(5): Q=lpd_hands(E,P,np.array([x,y,0.]),u); S_,W_=Q[IDX['upperarm01.R']],Q[IDX['wrist.R']]; L=long_arm(P,'.R')-LPD_TOP[1]; h=S_[1]+np.sqrt(L*L-(W_-S_)[0]**2-(W_-S_)[2]**2); y+=h-W_[1]
    return np.array([x,y,0.])
def lpd_ends():
    if 'ends' not in _LPD: D,P=lpd_body(); _LPD['ends']=(lpd_high(D,P),lpd_low(D,P)); print('LOG lat pulldown: bar at the top and at the bottom, off the floor',*[(e-[0,FL,0]).round(1) for e in _LPD['ends']])
    return _LPD['ends']
# ---- the machine
LPD_REST=5.      # how much higher than at the top of a rep the bar hangs when the weights rest, cm
LPD_PAD=(31.,5.5,19.,15.)      # the thigh rollers: how far ahead of his hips, their radius, how long each is, how far from the middle each one's middle is
LPD_SET=(4.,11.)      # the little bar he moves them by: ahead of the rollers and above them, cm
def lpd_rest(): return np.array([LPD_WX,lpd_ends()[0][1]+LPD_REST,0.])
def lpd_wheels(): y=lpd_rest()[1]+GYM_EYE+11.; return[(np.array([LPD_WX+GYM_RUN,y,0.]),-1),(np.array([LPD_TOWER-GYM_RUN,y,0.]),-1)]
def lpd_cable(c):      # the cable with the bar at c: its line, which way it leaves the bar, how far the weights are up
    b=gym_top(lpd_at(LPD_TOWER,0.),0.); C,L=gym_reeve(c,lpd_wheels(),b); L0=gym_reeve(lpd_rest(),lpd_wheels(),b)[1]; rise=max(0.,L-L0); u=unit(C[1]-C[0]); C,_=gym_reeve(c,lpd_wheels(),b+[0,rise,0]); C=C.copy(); C[0]=c+u*GYM_EYE; return C,u,rise
LPD_THIGH=np.isin(np.argmax(WB,1),[IDX[b+s] for b in('upperleg01','upperleg02','lowerleg01') for s in('.R','.L')])
def lpd_roll(lift=0.):      # the rollers' middle, snug on top of his thighs (0) or so far above them
    if 'roll' not in _LPD:
        D,P=lpd_body(); X=quick(D,P,LPD_THIGH); x,r,l,z=LPD_PAD; X=X[(np.abs(np.abs(X[:,2])-z)<l/2)&(np.abs(X[:,0]-x)<r)]; _LPD['roll']=np.array([x,float((X[:,1]+np.sqrt(r*r-(X[:,0]-x)**2)).max())-LPD_GIVE,0.]); print('LOG lat pulldown: the rollers off the floor',round(_LPD['roll'][1]-FL,1))
    return _LPD['roll']+[0,lift,0]
def lpd_machine(c,lift=0.,pin=0.):      # the bar at c, the rollers so far above his thighs
    h,x0,x1,w=LPD_SEAT; z=np.array([0,0,1.]); y=np.array([0,1.,0]); x=np.array([1.,0,0]); p=lpd_at; o=[]; W=lpd_wheels(); H=W[0][0][1]-FL+13.; T=LPD_TOWER; C,u,rise=lpd_cable(c); q=lpd_roll(lift); _,r,l,zr=LPD_PAD
    o+=gym_pad(p(x0,h),x,y,x1-x0,2*w,6.5)+gym_beam(p(x0+3,h-8.7),p(x1-3,h-8.7),7.,3.)+gym_beam(p(0,4.),p(0,h-8.),7.,7.,up=x)
    o+=gym_beam(p(-22.,3.),p(T-18.,3.),7.,6.)+gym_beam(p(-20.,2.8,-24.),p(-20.,2.8,24.),7.,5.6,bev=1.4)      # along the floor, with a foot at the back
    o+=gym_beam(p(q[0],4.),p(q[0],lpd_roll()[1]-FL+24.),5.,5.,up=x)+gym_slide(q,y,x,(8.,7.4,7.4))+gym_cyl(q-z*(zr+l/2+1.),q+z*(zr+l/2+1.),1.3)      # the post the rollers slide on
    for s in(-1,1): o+=gym_roller(q+z*s*zr,z,l,r)
    k=q+x*LPD_SET[0]+y*LPD_SET[1]; o+=gym_beam(q+x*LPD_SET[0]+y*2.,k,2.6,2.6,up=x)+gym_cyl(k-z*24.,k+z*24.,GYM_BAR[0],'gymsteel',.4)
    o+=gym_beam(p(T-20.,H),p(-6.,H),7.,8.,bev=1.6)+gym_beam(p(T-20.,H-34.),p(T-46.,H-3.),5.,5.)      # the arm over his head, and its brace
    for a,_ in W: o+=gym_pulley(a,y,9.5)
    o+=gym_pin(gym_stack(p(T,0.),rise,LPD_PIN,tall=H,cable=False),pin)+gym_line(C)+gym_bar(c,u); return('gym',o)
LPD_PIN=5      # how many plates are picked under the top one
# ---- what he does
def lpd_way(u): a,b=lpd_ends(); return a+(b-a)*u+np.array([LPD_BOW*np.sin(np.pi*u**2)**2,0,0])      # the bar's way: down past his face to his chest
def lpd_pull(u,lean=1.): D,P=lpd_body(lean); c=lpd_way(u); P=lpd_hands(D,P,c,u); return lpd_held(D,P,c,u)
def lpd_rep(u): return lpd_pull(u)      # arms straight (0), the bar at his chest (1)
def lpd_held(D,P,c,u,lift=0.,g=1.,pin=0.): D['lpd']=np.array([*c,lift,u,g]); return D,P,[lpd_machine(c,lift,pin)]
def lpd_reach(D,P,x):      # the bar in his straight arms, or where it hangs when they are not yet straight; and his hands on it
    c=lpd_high(D,P,0.,x); c[1]=min(c[1],lpd_rest()[1]); return c,lpd_hands(D,P,c,0.)
def lpd_lean(u): D,P=lpd_body(lpd_e(u)); c,P=lpd_reach(D,P,LPD_WX+(LPD_TOP[0]-LPD_WX)*lpd_e(u)); return lpd_held(D,P,c,0.)      # sat up tall, arms straight (0); leaning back a little, and there he stays (1)
LPD_HIGH=11.      # how high over his thighs the rollers wait before they are lowered, cm
def lpd_set(u):      # sat up tall, both hands on the little bar: the rollers come down onto his thighs
    lift=LPD_HIGH*(1-lpd_e(u)); D,P=lpd_body(0.); k=lpd_roll(lift)+[*LPD_SET,0.]; T=D['spine01']
    for s,m in(('.R',np.ones(3)),('.L',np.array([1,1,-1.]))): P=lpd_fist(D,P,s,k,18.5,T@(unit(np.array([-.5,-1.,.3]))*m),.12,-6.,0.,low=-150.)
    return lpd_held(D,P,lpd_rest(),0.,lift)
LPD_STAND=((2.,85.5),(1.,25.,0.,14.,0.),(1.,0.,-1.,6.,8.))      # stood over the seat to take the bar: his hip joints, his feet, the lean of each part
LPD_IN=(.05,.6)      # when they come in from ahead of the bar
LPD_NEAR=1.2      # how far behind the bar his open palm stays until it shuts, cm
LPD_FROM=(17.,-34.)      # where his hands come from, seen from the bar, cm
def lpd_grip(u):      # stood up, his open hands rise to the bar (0) and close round it (1)
    h,f,l=LPD_STAND; D,P=lpd_body(0.,h,f,l); c=lpd_rest(); a=1-lpd_e(u,0.,.66); w=1-lpd_e(u,*LPD_IN); g=lpd_e(u,.62,1.); at=c+np.array([LPD_FROM[0]*w-LPD_NEAR*(1-g),LPD_FROM[1]*a,0.])
    P=lpd_hands(D,P,at,.12,g,pole=(.3,-1.,.2)); return lpd_held(D,P,c,.12,0.,g)
LPD_DOWN=((-9.,76.),(-10.,-12.,-13.,-4.,2.))      # on his way down to the seat: his hip joints, the lean of each part
def lpd_sit(u):      # holding the bar he lowers himself onto the seat, his thighs going in under the rollers; the bar comes with him once his arms are straight
    q=lpd_e(u); (x,y),l=LPD_DOWN; D,P=lpd_body(0.,(x*(1-lpd_e(u,.1,1.)),y+(lpd_hip()-y)*q),None,lpd_mix((l,LPD_LEAN[0]),lpd_e(u,.15,1.))); c,P=lpd_reach(D,P,LPD_WX); return lpd_held(D,P,c,0.)
LPD_SWING=30.      # the mistake: how much further back his whole body swings, degrees
def lpd_swing(u):      # from the top of a rep (0) he throws himself back to get the bar down (1)
    w=lpd_e(u,0.,.86); a,b=lpd_ends(); l=np.array(LPD_LEAN[1])+LPD_SWING*w*np.array([.94,1.,1.06,.72,.5]); D,P=lpd_body(1.,None,None,l); h=lpd_at(0.,lpd_hip()); e=h+rz(LPD_SWING)@(b-h); t=lpd_e(u,.10,1.); c=a+(e-a)*t+[LPD_BOW*np.sin(np.pi*t**2)**2,0,0]; P=lpd_hands(D,P,c,t); return lpd_held(D,P,c,t)
LPD_ALL=('lpdrep','lpdlean','lpdset','lpdgrip','lpdsit','lpdswing')
MOVES.update(lpdrep=lpd_rep,lpdlean=lpd_lean,lpdset=lpd_set,lpdgrip=lpd_grip,lpdsit=lpd_sit,lpdswing=lpd_swing)
_lpd_df=deform
def deform(D,P):      # his fingers mended, his armpits smooth, his shoulder blades under the skin; his seat and thighs flat where they press on the pads
    X=_lpd_df(D,P)
    if 'lpd' not in D: return X
    X=ws_blades(D,P,armpit(D,P,su_fingers(D,P,X))); h,x0,x1,w=LPD_SEAT; d=X[:,1]-FL-h; k=~HANDSB&(np.abs(X[:,2])<w)&(X[:,0]>x0)&(X[:,0]<x1)&(d<-LPD_GIVE)&(d>-7); X=X+np.where(k,-LPD_GIVE-d,0.)[:,None]*[0,1.,0]
    q=X-lpd_roll(float(D['lpd'][3])); q[:,2]=0; d=np.linalg.norm(q,axis=1); r=LPD_PAD[1]; k=LPD_THIGH&(d<r)&(d>r-4)&(np.abs(np.abs(X[:,2])-LPD_PAD[3])<LPD_PAD[2]/2); return X+np.where(k,(r-d)/np.maximum(d,.1),0.)[:,None]*q
# ---- for the pictures
def lpd_spots(D,P):      # places the marks need: the middle of the bar; each hand on it, wrist, elbow and shoulder; the lats; his hip, his ear, his upper chest and the back of his neck; the line up his back; the roller, its little bar; his far and near soles; the weights
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; H=HEADS; c=D['lpd'][:3]; lift=float(D['lpd'][3]); q=lpd_roll(lift); rise=lpd_cable(c)[2]; g=GYM_ST; r={'lpdbar':c,'lpdear':P[IDX['head']]+D['head']@np.array([0,5.,8.]),'lpdhip':lpd_mid(P,'upperleg01')+[0,0,14.],'lpdchest':near(H[IDX['spine01']]+np.array([14.,2.,0])),'lpdnape':near(H[IDX['neck01']]+np.array([-9.,3.,0])),'lpdbackA':P[IDX['root']]+D['root']@np.array([-11.,0,0]),'lpdbackB':P[IDX['spine01']]+D['spine01']@np.array([-12.,8.,0]),'lpdroll':q+[0,LPD_PAD[1],LPD_PAD[3]],'lpdrollend':q+[0,0,LPD_PAD[3]+LPD_PAD[2]/2],'lpdrollfar':q-[0,0,LPD_PAD[3]+LPD_PAD[2]/2],'lpdknob':q+[*LPD_SET,0],'lpdstack':lpd_at(LPD_TOWER,g['shelf']+g['n']*(g['thick']+g['gap'])/2+rise,g['half'][1]),'lpdseat':lpd_at(0,LPD_SEAT[0],LPD_SEAT[3])}
    for s,n,sg in(('.R','',1.),('.L','L',-1.)):
        a=H[IDX['upperarm01'+s]]; A=P[IDX['foot'+s]]; r.update({'lpdhand'+n:c+[0,0,sg*LPD_WIDE],'lpdfist'+n:P[IDX['finger3-1'+s]],'lpdwrist'+n:P[IDX['wrist'+s]],'lpdelb'+n:P[IDX['lowerarm01'+s]],'lpdsho'+n:P[IDX['upperarm01'+s]],'lpdlat'+n:near(np.array([a[0]-7.,a[1]-17.,sg*15.])),'lpdfoot'+n:np.array([A[0]+7.,FL+1.,A[2]+sg*2.])})
    return r
