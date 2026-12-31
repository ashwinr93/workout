# cablerow.py: the seated cable row on a machine. Read at the end of moves.py. The machine is put together from gym.py's parts; this one brought the footplates, the low wheel between them and the close two-hand handle. Every name of its own starts with cwr.
# He sits facing the machine, +x, his hip joints over x=0. Everything hangs from where the middle of the handle is: his arms reach for it, the cable runs from it under the low wheel, up over the two at the top, and the weights are up by exactly what the handle has pulled out.
CWR_SEAT=(41.,-27.,47.,15.)      # the seat's face: how high off the floor; from and to, along x; half its width
CWR_GIVE=.9      # how far he settles into the seat, cm
CWR_TALL=(3.,0.,-1.,4.,0.)      # how far his pelvis, lower back, chest, neck and head lean back, sat tall, degrees
CWR_HINGE=(-36.,-35.,-31.,-14.,-6.)      # leaned forward from the hips to the handle, his back flat: the same parts, from upright
CWR_FOOT=(1.,16.5,8.,18.)      # his ankles: above his hip joints, from the middle, cm; toes out; how far the plates lean away from him at the top, degrees
CWR_KNEE=28.      # how far his knees are bent, degrees
CWR_WHEEL=(106.5,18.)      # the low wheel: ahead of his hips; how high the cable runs under it, above his hip joints, cm
CWR_TOWER=136.      # the middle of the weight stack
CWR_TALLNESS=134.      # how high its frame is, cm
CWR_GRIP=(7.4,12.6,1.6,7.,13.5)      # the handle: each grip from the middle, how long and how thick it is; how far their tops lean in, degrees; from between the grips to where the cable is tied, cm
CWR_START=(25.,.4)      # the handle in his straight arms: above his hip joints; how much nearer than his arms can reach, cm
CWR_END=(24.5,1.)      # pulled in: above his hip joints; how near his hands come to his skin, cm
CWR_REST=(82.,18.)      # where the handle waits: ahead of his hips and above them, cm
CWR_BLADE=((-13.,-3.),(18.,-8.))      # his collarbones: how far back round his ribs and up, arms straight and pulled in, degrees
CWR_GIRD=(.26,.15)      # how much of the arm's turn his shoulder blade takes
CWR_POLE=((-.12,-1.,.30),(-.75,-1.,.54))      # which way his right elbow goes, arms straight and pulled in
CWR_THUMB=-35.      # how far his open thumbs are held out of the grip's way until his fingers close, degrees
CWR_PIN=3      # how many plates are picked under the top one: a light weight
_CWR={}
cwr_e=lambda x,a=0.,b=1.:(lambda x:x*x*(3-2*x))(min(1.,max(0.,(x-a)/(b-a))))
cwr_mix=lambda a,b,t:np.asarray(a,float)+(np.asarray(b,float)-np.asarray(a,float))*t
cwr_at=lambda x,h,z=0.:np.array([x,FL+h,z])
cwr_mid=lambda P,b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2
CWR_BUM=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('root','pelvis','upperleg01','spine05'))])
# ---- his body
def cwr_trunk(l,hip): D=trunk_at(*l,0.); P=fk(D,np.zeros(3)); return D,fk(D,cwr_at(*hip)-cwr_mid(P,'upperleg01'))
def cwr_hip():      # how high his hip joints are when he sits: his seat pressed a little into the pad
    if 'hip' not in _CWR:
        D,P=cwr_trunk(CWR_TALL,(0.,100.))
        for s in('.R','.L'): P=lx_leg(D,P,s,6.,40.)
        Y=quick(D,P,CWR_BUM); Y=Y[Y[:,0]<14]; _CWR['hip']=float(100.-Y[:,1].min()+FL+CWR_SEAT[0]-2*CWR_GIVE); print('LOG cable row: hip joints off the floor',round(_CWR['hip'],1))
    return _CWR['hip']
def cwr_foot(s): return rz(90.-CWR_FOOT[3])@hn_foot(s,CWR_FOOT[2] if s=='.R' else -CWR_FOOT[2],0.)
def cwr_ankle(s):      # where each ankle is, for good: his knees slightly bent once he sits in his place
    y,z=CWR_FOOT[:2]; l1,l2=SEG[s],SEG2[s]; L=np.sqrt(l1*l1+l2*l2+2*l1*l2*np.cos(np.radians(CWR_KNEE))); return np.array([np.sqrt(L*L-y*y-(z-10.8)**2),FL+cwr_hip()+y,z if s=='.R' else -z])
def cwr_leg(D,P,s):      # one leg to its footplate, the knee up and over the foot
    sg=1. if s=='.R' else -1.; F,A=cwr_foot(s),cwr_ankle(s); H=P[IDX['upperleg01'+s]]; l1,l2=SEG[s],SEG2[s]; Hv=H; y=np.array([0,1.,0])
    for _ in range(8):
        n=unit(A-Hv); L=min(np.linalg.norm(A-Hv),l1+l2-.02); c=(l1*l1+L*L-l2*l2)/(2*l1*L); m=about(n,4.*sg)@unit(y-(y@n)*n); k=Hv+l1*c*n+l1*np.sqrt(max(0,1-c*c))*m; X=lambda v:unit(m-(m@v)*v); y1,y2=unit(Hv-k),unit(k-A); f1,f2=(hn_frame(X(v),v) for v in(y1,y2)); fe,ti=f1@A0['fem'+s],f2@A0['tib'+s]; e=unit(head('lowerleg01'+s)-head('upperleg01'+s)); R=D['pelvis'+s]; sw=aim(R,R@e,fe@e)
        D['upperleg01'+s]=slerp(sw,fe,.5); D['upperleg02'+s]=fe; D['lowerleg01'+s]=D['lowerleg02'+s]=ti; D['foot'+s]=F; Hv=Hv-(A-fk(D,P[IDX['root']])[IDX['foot'+s]])
    return fk(D,P[IDX['root']])
def cwr_body(hinge=0.,back=0.,lean=None,sink=0.):      # hinge: sat tall (0), leaned forward to the handle (1); back: how far his seat has slid, cm; lean: the lean of each part given instead; sink: his head down between his shoulders (the mistake)
    l=cwr_mix(CWR_TALL,CWR_HINGE,hinge) if lean is None else lean; D,P=cwr_trunk(l,(back,cwr_hip()))
    for n,a in(('neck01',4.),('neck02',7.),('neck03',4.)): D[n]=rz(-a*CWR_SHRUG[1]/5*sink)@D[n]
    P=fk(D,P[IDX['root']])
    for s in('.R','.L'): P=cwr_leg(D,P,s)
    return D,P
# ---- the machine
def cwr_plate(s):      # a footplate: the middle of its face, up along it, and straight on from the sole
    F=cwr_foot(s); V=hn_sole(s)[0]@F.T; a=np.radians(90.-CWR_FOOT[3]); t,n=np.array([np.cos(a),np.sin(a),0.]),np.array([np.sin(a),-np.cos(a),0.]); A=cwr_ankle(s); return A+t*6.5+n*(float((V@n).max())-.25),t,n
def cwr_low(): return np.array([CWR_WHEEL[0],FL+cwr_hip()+CWR_WHEEL[1]+GYM_RUN,0.])
def cwr_wheels(): a=cwr_low(); y=FL+CWR_TALLNESS-10.; return[(a,1),(np.array([a[0]+2*GYM_RUN,y,0.]),-1),(np.array([CWR_TOWER-GYM_RUN,y,0.]),-1)]
def cwr_rest(): return cwr_at(CWR_REST[0],cwr_hip()+CWR_REST[1])
def cwr_cable(c):      # the cable with the handle at c: its line, which way it leaves the handle, how far the weights are up
    W=cwr_wheels(); b=gym_top(cwr_at(CWR_TOWER,0.),0.); C,L=gym_reeve(c,W,b); rise=max(0.,L-gym_reeve(cwr_rest(),W,b)[1]); u=unit(C[1]-C[0]); C,_=gym_reeve(c,W,b+[0,rise,0]); C=C.copy(); C[0]=c+u*(CWR_GRIP[4]+2.); return C,u,rise
def cwr_axis(u,s): z,_,_,t,_=CWR_GRIP; sg=1. if s=='.R' else -1.; up=np.array([-u[1],u[0],0.]); up=up*np.sign(up[1]); t=np.radians(t); return np.array([0,0,sg*z]),unit(up*np.cos(t)-np.array([0,0,sg])*np.sin(t))      # a grip: its middle from the handle's, and which way its top points
def cwr_handle(c,u):      # the close two-hand handle: two upright grips, each carried by a bent rod, tied together where the cable begins
    _,l,r,_,e=CWR_GRIP; E=c+u*e; o=[]
    for s in('.R','.L'): q,a=cwr_axis(u,s); g=c+q; h=l/2+.6; n=np.array([0,0,np.sign(q[2])]); o+=gym_tube([E+a*1.1+n*.9,g+a*h+u*.4,g-a*h+u*.4,E-a*1.1+n*.9],.75,'gymsteel',2.4)+gym_handle(g,a,l-1.6,r)
    return o+gym_cyl(E-u*2.2,E+u*2.6,1.9,'gymframe',.5)
def cwr_machine(c,pin=0.,bare=False):      # bare: without the tower, its weights and the footplates, for the view from right behind him, where they would grow out of his head
    h,x0,x1,w=CWR_SEAT; z=np.array([0,0,1.]); y=np.array([0,1.,0]); x=np.array([1.,0,0]); p=cwr_at; W=cwr_wheels(); T=CWR_TOWER; C,u,rise=cwr_cable(c); H=CWR_TALLNESS; o=[]; a=W[0][0]; ay=a[1]-FL
    o+=gym_pad(p(x0,h),x,y,x1-x0,2*w,7.)+gym_beam(p(x0+4,h-9.2),p(x1-3,h-9.2),7.,3.6)
    for q in(x0+13.,x1-9.): o+=gym_beam(p(q,4.),p(q,h-9.),6.5,6.5,up=x)
    o+=gym_beam(p(x0+5.,3.),p(a[0] if bare else T,3.),7.,6.)+gym_beam(p(x0+8.,2.8,-23.),p(x0+8.,2.8,23.),7.,5.6,bev=1.4)      # along the floor, with a foot at the back
    k=[]
    for s in('.R','.L'): m,t,n=cwr_plate(s); R=np.stack([t,n,np.cross(t,n)],1); o+=[] if bare else [('box',m+n*1.4,np.array([15.5,1.4,7.6]),R,'gymframe',.9),('box',m+n*.35-n*.3,np.array([14.6,.35,6.8]),R,'gymgrip',.3)]; k.append(m-t*8.+n*5.4)
    o+=gym_beam(k[0]+z*4.,k[1]-z*4.,5.,5.); q=(k[0]+k[1])/2; o+=gym_beam(p(a[0],4.),a-y*9.,6.,6.,up=x)+gym_beam(q,np.array([a[0],q[1],0.]),5.,5.)+gym_pulley(a,-y,10.)
    q=cwr_rest()+[6.5,-CWR_GRIP[1]/2-1.2,0]; o+=gym_tube([a+[-2.,-10.5,0],q+[4.,0,0]],1.1,'gymsteel')+gym_cyl(q+[4.,0,-7.5],q+[4.,0,7.5],1.,'gymgrip',.4)      # the little shelf its lower rods wait on
    if bare: return('gym',o+gym_line(C[C[:,0]<=a[0]])+cwr_handle(c,u))
    o+=gym_beam(p(W[1][0][0]-7.,H),p(T,H),6.,8.,bev=1.6)
    for b,_ in W[1:]: o+=gym_pulley(b,y,8.)
    return('gym',o+gym_pin(gym_stack(p(T,0.),rise,CWR_PIN,wide=(0,0,1.),face=(-1.,0,0),tall=H,cable=False),pin)+gym_line(C)+cwr_handle(c,u))
# ---- his arms
def cwr_hands(D,P,c,u=0.,g=1.,off=None,blade=None,pole=None):      # both hands on the handle whose middle is at c. u: how far the arms are pulled in, 0 to 1; g: 0 open hands, 1 shut; off: his hands still so far from it
    d=cwr_cable(c)[1]; bk,up=cwr_mix(*CWR_BLADE,u) if blade is None else blade; gi=float(cwr_mix(*CWR_GIRD,u)); pl=unit(cwr_mix(unit(np.array(CWR_POLE[0])),unit(np.array(CWR_POLE[1])),u)) if pole is None else unit(np.array(pole,float))
    for s,sg in(('.R',1.),('.L',-1.)):
        m=np.array([1,1,sg]); q,a=cwr_axis(d,s); G_,k,b=ip_shut(s); at=c+q+(0 if off is None else np.array(off)*m)
        for _ in range(14): H,E_,A=(P[IDX[n+s]] for n in('upperarm01','lowerarm01','wrist')); W_=basis(a,unit(A-E_))@basis(b,HAND[s]['hd']).T; wr=at-W_@k; j=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pl*m); P=arm_set(D,P,s,unit(j-H),unit(wr-j),gi); P=yt_girdle(D,P,s,float(bk),float(up))
        for n,r in tr_hand(s,g).items(): D[n+s]=W_@r
        if g<1:      # his thumb out of the grip's way
            for i in(1,2,3): D[f'finger1-{i}'+s]=about(W_@HAND[s]['pn'],sg*CWR_THUMB*(1-g)**.5)@D[f'finger1-{i}'+s]
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
def cwr_far(D,P,h,**k):      # the handle as far off as his straight arms hold it, h above his hip joints
    c=cwr_at(58.,cwr_hip()+h); E={n:v.copy() for n,v in D.items()}
    for _ in range(6): Q=cwr_hands(E,P,c,0.,**k); S_,W_=Q[IDX['upperarm01.R']],Q[IDX['wrist.R']]; L=long_arm(P,'.R')-CWR_START[1]; v=W_-S_; t=np.sqrt(max(1.,L*L-v[1]**2-v[2]**2))-v[0]; E_,w=Q[IDX['lowerarm01.R']],Q[IDX['wrist.R']]; c=c+[t,0,0]
    return c
CWR_FRONT=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('spine','breast','root','pelvis'))])
CWR_PALMS=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('wrist','meta','finger'))])
def cwr_near(D,P):      # pulled in: his hands just off the skin of his upper stomach
    y=cwr_hip()+CWR_END[0]; X=quick(D,P,CWR_FRONT); X=X[(np.abs(X[:,1]-FL-y)<14)&(X[:,0]>3)]
    def gap(x): E={n:v.copy() for n,v in D.items()}; Q=cwr_hands(E,P,cwr_at(x,y),1.); Y=quick(E,Q,CWR_PALMS); Y=Y[np.abs(Y[:,2])<13]; Y=Y[np.argsort(Y[:,0])[:300]]; return min(float(v[0]-X[np.argsort(np.linalg.norm((X-v)[:,1:],axis=1))[:4],0].max()) for v in Y)
    return cwr_at(halve(14.,34.,9,lambda x:gap(x)>=CWR_END[1]),y)
def cwr_ends():
    if 'ends' not in _CWR: D,P=cwr_body(); _CWR['ends']=(cwr_far(D,P,CWR_START[0]),cwr_near(D,P)); print('LOG cable row: the handle, arms straight and pulled in, off the floor',*[(e-[0,FL,0]).round(1) for e in _CWR['ends']])
    return _CWR['ends']
# ---- what he does
def cwr_held(D,P,c,u=0.,g=1.,pin=0.,shrug=0.): D['cwr']=np.array([*c,u,g,shrug]); return D,P,[cwr_machine(c,pin)]
def cwr_rep(u): D,P=cwr_body(); a,b=cwr_ends(); c=a+(b-a)*u; P=cwr_hands(D,P,c,u); return cwr_held(D,P,c,u)      # arms straight (0), the handle at his upper stomach (1)
def cwr_bare(u): D,P,_=cwr_rep(u); return D,P,[cwr_machine(D['cwr'][:3],bare=True)]      # the same rep, the tower left out
CWR_SHRUG=(56.,23.)      # the mistake: how much more his collarbones lift, and how far his head sinks between them, degrees
CWR_LOOSE=((0.,-6.,-13.,-3.,1.),(-20.,17.))      # before he lifts his chest: the lean of each part, his collarbones
def cwr_full():      # how far he leans to have the handle in his straight arms where it waits
    if 'full' not in _CWR: _CWR['full']=halve(.2,1.4,10,lambda h:cwr_far(*cwr_body(h),CWR_REST[1])[0]>=CWR_REST[0]); print('LOG cable row: leans forward, of CWR_HINGE',round(_CWR['full'],2))
    return _CWR['full']
CWR_FROM=(.12,(-31.,0.,7.5))      # as he starts to reach: how much of the lean he has; where his hands are from the grips, cm (the last one outwards)
def cwr_reach(u):      # leaning forward from his hips, his open hands come to the handle (0) and close round it (1)
    f=cwr_full(); h,o=CWR_FROM; D,P=cwr_body(f*(h+(1-h)*cwr_e(u,0.,.72))); w=1-cwr_e(u,0.,.66); g=cwr_e(u,.70,1.); c=cwr_rest(); P=cwr_hands(D,P,c,0.,g,off=np.array(o)*[w,w,1-cwr_e(u,.52,.92)]); return cwr_held(D,P,c,0.,g)
def cwr_up(u):      # the handle in his straight arms he sits back up (1), and the weights come off the stack
    k=cwr_e(u); D,P=cwr_body(cwr_full()*(1-k)); c=cwr_far(D,P,float(cwr_mix(CWR_REST[1],CWR_START[0],k))) if u<1 else cwr_ends()[0]; P=cwr_hands(D,P,c); return cwr_held(D,P,c)
def cwr_tall(u):      # his chest lifts and his shoulders go down and back (1)
    k=cwr_e(u); D,P=cwr_body(lean=cwr_mix(CWR_LOOSE[0],CWR_TALL,k)); b=cwr_mix(CWR_LOOSE[1],CWR_BLADE[0],k); c=cwr_far(D,P,CWR_START[0],blade=b); P=cwr_hands(D,P,c,blade=b); return cwr_held(D,P,c)
CWR_BAD=(.26,.69)      # where in the pull his shoulders start to creep up, and where he stops and sees it
def cwr_hunch(r,k): D,P=cwr_body(sink=k); a,b=cwr_ends(); c=a+(b-a)*r+[0,6.*k,0]; q=cwr_mix(*CWR_BLADE,r)+np.array([-6.*k,CWR_SHRUG[0]*k]); P=cwr_hands(D,P,c,r,blade=q); return cwr_held(D,P,c,r,shrug=k)
def cwr_shrug(u): return cwr_hunch(cwr_mix(*CWR_BAD,cwr_e(u)),cwr_e(u,.1,.95))      # the mistake: as he pulls, his shoulders come up to his ears
def cwr_fix(u): return cwr_hunch(CWR_BAD[1],1-cwr_e(u))      # and down again, his hands staying where they are
CWR_SLID=11.      # how far forward on the seat he starts, cm
CWR_LAP=(27.,15.3,0.,.42,.32)      # a hand on his thigh: the wrist from the hip joint along the thigh, up from the bone and out, cm; how much the hand points down on to it, and how much its palm turns in over the outside
CWR_FALL={2:12.,3:11.,4:1.,5:13.}      # how far each finger comes down on to his thigh, degrees
def cwr_lap(D,P,s):      # benchpress.py's bnp_hand_on, nearer the knee: with his thigh drawn up his forearm would be in his stomach
    sg=1. if s=='.R' else -1.; H,k=P[IDX['upperleg01'+s]],P[IDX['lowerleg01'+s]]; t=unit(k-H); n=unit(np.array([0,1.,0])-t[1]*t); l,h,o,d,r=CWR_LAP; w=H+t*l+n*h+np.array([0,0,sg*o])
    P=arm_ik(D,P,s,w,np.array([-.7,-.6,.75*sg]),.2); set_hand(D,s,unit(t-d*n),unit(-n-r*sg*np.array([0,0,1.]))); P=fk(D,P[IDX['root']]); settle(D,P,s); curlset(D,s,5,8,8,-4,2); ax=np.cross(D['wrist'+s]@HAND[s]['hd'],D['wrist'+s]@HAND[s]['pn']); W_=D['wrist'+s]@HAND[s]['pn']
    for i in(1,2,3): D[f'finger1-{i}'+s]=about(W_,-20*sg)@D[f'finger1-{i}'+s]      # his thumb beside his hand, not under it
    for f,a in CWR_FALL.items():      # each finger down until it lies on his thigh
        for i in(1,2,3): D[f'finger{f}-{i}'+s]=about(ax,a*(.5+.25*i))@D[f'finger{f}-{i}'+s]
    return fk(D,P[IDX['root']])
def cwr_sat(back=0.,pin=0.):      # sat with his hands on his thighs, his feet on the plates, the handle waiting
    D,P=cwr_body(back=back)
    for s in('.R','.L'): P=cwr_lap(D,P,s)
    return cwr_held(D,P,cwr_rest(),0.,0.,pin)
def cwr_sit(u): return cwr_sat(CWR_SLID*(1-cwr_e(u)))      # his feet on the plates he slides back until his knees are only slightly bent (1)
def cwr_pick(u): return cwr_sat(pin=9.*(1-cwr_e(u)))      # the pin goes in near the top of the stack
CWR_ALL=('cwrrep','cwrbare','cwrreach','cwrup','cwrtall','cwrshrug','cwrfix','cwrsit','cwrpick')
MOVES.update(cwrrep=cwr_rep,cwrbare=cwr_bare,cwrreach=cwr_reach,cwrup=cwr_up,cwrtall=cwr_tall,cwrshrug=cwr_shrug,cwrfix=cwr_fix,cwrsit=cwr_sit,cwrpick=cwr_pick)
_cwr_df=deform
def deform(D,P):      # his fingers mended, his armpits smooth, his shoulder blades under the skin, the point of a bent elbow; his seat flat where it presses on the pad
    X=_cwr_df(D,P)
    if 'cwr' not in D: return X
    X=ws_blades(D,P,armpit(D,P,su_fingers(D,P,su_hips(D,P,X)))); j=float(D['cwr'][5])
    if j>0:      # shrugged, the muscle beside his neck heaps up and its skin is drawn smooth (arms.py, ytw.py)
        X=ac_trap({'ac':[j]},P,X); q=yt_neck()*j
        for _ in range(60): X=X+.6*q*(nbr(X)-X)
    for s in('.R','.L'):
        H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); u,f=unit(E_-H),unit(A-E_); k=cwr_e(float(np.degrees(np.arccos(np.clip(u@f,-1,1)))),60,120)
        if k: t=unit(.55*u-f); v=X-E_; g=v@t; m=np.exp(-(np.linalg.norm(v-g[:,None]*t,axis=1)/TR_TIPS[1])**2)*np.clip(g/2,0,1)*(np.linalg.norm(v,axis=1)<14); X=X+(TR_TIPS[0]*k*m)[:,None]*t
    h,x0,x1,w=CWR_SEAT; d=X[:,1]-FL-h; k=~HANDSB&(np.abs(X[:,2])<w)&(X[:,0]>x0)&(X[:,0]<x1)&(d<-CWR_GIVE)&(d>-9); return X+np.where(k,-CWR_GIVE-d,0.)[:,None]*[0,1.,0]
def cwr_red(o): bbrw_red(o)
# ---- for the pictures
def cwr_spots(D,P):      # places the marks need: the middle of the handle, and where it ends; each fist, wrist, elbow, shoulder, knee and foot; on the skin the lats, the upper back beside each shoulder blade and the inner edge of the blade; his ear, the front of his chest, his upper stomach; the line up his back; the pin; the top of his thigh and of his shin
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; H=HEADS; c=D['cwr'][:3]; rise=cwr_cable(c)[2]; g=GYM_ST; h=g['shelf']+(g['n']-CWR_PIN-.5)*(g['thick']+g['gap'])+rise
    r={'cwrgrip':c,'cwrgoal':cwr_ends()[1],'cwrear':P[IDX['head']]+D['head']@np.array([0,5.,8.]),'cwrchest':near(H[IDX['spine01']]+np.array([14.,2.,0])),'cwrbelly':near(H[IDX['spine04']]+np.array([14.,10.,0])),'cwrbackA':P[IDX['root']]+D['root']@np.array([-13.,-2.,0]),'cwrbackB':P[IDX['spine01']]+D['spine01']@np.array([-13.,10.,0]),'cwrnape':near(H[IDX['neck01']]+np.array([-9.,3.,0])),'cwrpin':cwr_at(CWR_TOWER-g['half'][1]-3.,h),'cwrpad':cwr_at(CWR_SEAT[1],CWR_SEAT[0])}
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)):
        a=H[IDX['upperarm01'+s]]; K=P[IDX['lowerleg01'+s]]; T_=P[IDX['upperleg01'+s]]; A=P[IDX['foot'+s]]; r.update({'cwrfist'+n:P[IDX['finger3-1'+s]],'cwrwrist'+n:P[IDX['wrist'+s]],'cwrelb'+n:P[IDX['lowerarm01'+s]],'cwrsho'+n:P[IDX['upperarm01'+s]],'cwrtop'+n:near(a+np.array([-2.,7.,-3.*sg])),'cwrknee'+n:K,'cwrhip'+n:T_+(K-T_)*.1,'cwrankle'+n:K+(A-K)*.95,'cwrthigh'+n:T_+(K-T_)*.35,'cwrshin'+n:K+(A-K)*.6,'cwrfoot'+n:A,'cwrlat'+n:near(np.array([a[0]-7.,a[1]-17.,sg*15.])),'cwrup'+n:near(np.array([-12.,52.,sg*6.])),'cwrblade'+n:near(np.array([-11.,51.,sg*9.]))})
    return r
