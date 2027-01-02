# legext.py: the leg extension on a machine. Read at the end of moves.py. The machine is put together from gym.py's parts; his trunk against the pad is the seated press's. Every name of its own starts with lx.
# He sits facing +x, the crease between the seat and the back pad at x=0. The lever turns about a pivot beside one knee; everything hangs from how far it has turned, and his shins follow it: the roller always just touches them.
LX_SEAT=(56.,5.,20.)      # the seat's face at the crease: how high off the floor; how much its front is tipped up, degrees; half its width
LX_BACK=80.      # how steep the back pad is, degrees from flat
LX_GIVE=.6      # how far he settles into the pads, cm
LX_TURN=(5.,15.,84.)      # how far the lever has come forward from hanging straight down: resting on its stop, at the bottom of a rep (the weights just apart), and at the top, his legs straight, degrees
LX_CAM=15.5      # the wheel the cable winds on: it lifts the stack this much for each radian the lever turns, cm
LX_ROLL=(34.,5.2,34.)      # the roller: how far down the lever from the pivot, its radius and its length
LX_OFF=10.2      # how far in front of the pivot the arm runs, so that it stays in front of his shin
LX_ARMZ=21.      # how far from the middle the arm is, and which side: beyond the far knee
LX_PLAN=(20.,3.)      # how far his toes point down from square to his shins: at the bottom, at the top, degrees
_LX={}
lx_e=lambda x,a=0.,b=1.:(lambda x:x*x*(3-2*x))(min(1.,max(0.,(x-a)/(b-a))))
lx_mix=lambda a,b,t:np.asarray(a,float)+(np.asarray(b,float)-np.asarray(a,float))*t
def lx_seat(): t=np.radians(LX_SEAT[1]); return np.array([0.,FL+LX_SEAT[0],0.]),np.array([np.cos(t),np.sin(t),0.]),np.array([-np.sin(t),np.cos(t),0.])      # its crease, forward along it, straight out of it
# ---- his body
LX_PTS=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('root','spine','pelvis'))])&(np.abs(RESTB[:,2])<13)
LX_BUM=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('root','pelvis','upperleg01','spine05'))])
def lx_body(shift=0.):      # sat down, his back on the pad and his seat on the seat; shift: how far the back pad is from its place, forward +
    if 'body' not in _LX:
        D=ip_trunk(so_lean(1.)); P=fk(D,np.zeros(3)); b,n=ip_dir(LX_BACK); c,e,m=lx_seat()
        for s in('.R','.L'): D['upperleg01'+s]=rz(88.)@D['upperleg01'+s]
        P=fk(D,np.zeros(3)); X=quick(D,P,LX_PTS); Y=quick(D,P,LX_BUM); Y=Y[Y[:,0]<P[IDX['upperleg01.R']][0]+2]; A=np.stack([n[:2],m[:2]]); g=np.array([c@n-1.2-(X@n).min(),c@m-1.4-(Y@m).min()]); v=np.linalg.solve(A,g); _LX['body']=(D,fk(D,np.array([*v,0.])))
    D,P=_LX['body']; D={k:v.copy() for k,v in D.items()}; D['lx']=np.array([shift]); return D,fk(D,P[IDX['root']]+np.array([shift,0,0]))
def lx_leg(D,P,s,up,bend,out=0.,plan=10.,toes=-7.):      # one leg: the thigh's rise from level, the knee's bend, how far the whole leg has rolled out, how far the toes point down; all degrees
    sg=1. if s=='.R' else -1.; a=np.radians(up); t0=t=np.array([np.cos(a),np.sin(a),0.]); k=np.radians(bend); H=P[IDX['upperleg01'+s]]; L=np.linalg.norm(HEADS[IDX['lowerleg01'+s]]-HEADS[IDX['upperleg01'+s]]); goal=None
    for o in((0.,) if out==0 else (0.,out,out,out)):      # rolled out, the knee stays where it was
        m0=unit(np.array([0,1.,0])-t[1]*t); m=about(t,sg*o)@m0; d=np.cos(k)*t-np.sin(k)*m; q=np.cos(k)*m+np.sin(k)*t; f1,f2=hn_frame(m,-t),hn_frame(q,-d); fe,ti=f1@A0['fem'+s],f2@A0['tib'+s]; e=unit(head('lowerleg01'+s)-head('upperleg01'+s)); R=D['pelvis'+s]; sw=aim(R,R@e,fe@e)
        D['upperleg01'+s]=slerp(sw,fe,.5); D['upperleg02'+s]=fe; D['lowerleg01'+s]=D['lowerleg02'+s]=ti; D['foot'+s]=f2@rz(-plan)@ry(-sg*(toes-17.)); P=fk(D,P[IDX['root']]); K=P[IDX['lowerleg01'+s]]; goal=K if goal is None else goal; t=unit(t+(goal-K)/L)
    return P
LX_UNDER={s:np.isin(np.argmax(WB,1),[IDX['upperleg02'+s],IDX['upperleg01'+s]])&(RESTB[:,1]<HEADS[IDX['upperleg01'+s]][1]-16) for s in('.R','.L')}
def lx_rise():      # how far his thighs rise from level when they lie along the seat
    if 'rise' not in _LX:
        c,e,m=lx_seat()
        def low(a): D,P=lx_body(); P=lx_leg(D,P,'.R',a,85.); X=quick(D,P,LX_UNDER['.R'])-c; q=X@e; return ((X@m)[(q>12)&(q<LX_LONG-2)]).min()
        _LX['rise']=halve(-15.,20.,12,lambda a:low(a)>=-1.); print('LOG leg extension: thighs rise from level',round(_LX['rise'],1))
    return _LX['rise']
LX_LONG=33.      # how far forward the seat goes
def lx_pivot():      # where the lever turns: his knee, once he sits as he should
    if 'pivot' not in _LX: D,P=lx_body(); P=lx_leg(D,P,'.R',lx_rise(),85.); _LX['pivot']=P[IDX['lowerleg01.R']]*[1,1,0]; print('LOG leg extension: pivot',(_LX['pivot']-[0,FL,0]).round(1),'knee from the middle',round(P[IDX['lowerleg01.R']][2],1))
    return _LX['pivot'].copy()
def lx_dir(a): t=np.radians(a); return np.array([np.sin(t),-np.cos(t),0.]),np.array([np.cos(t),np.sin(t),0.])      # a lever turned so far: along it, and out in front of it
def lx_roller(a,r): d,f=lx_dir(a); return lx_pivot()+d*r+f*LX_OFF      # the roller's middle
LX_SHIN={s:np.isin(np.argmax(WB,1),[IDX[b+s] for b in('lowerleg01','lowerleg02','foot')])&(RESTB[:,1]<HEADS[IDX['lowerleg01'+s]][1]-10) for s in('.R','.L')}
def lx_touch(D,P,a,r,s='.R'): q=quick(D,P,LX_SHIN[s])-lx_roller(a,r); z=np.array([0,0,1.]); return float((np.linalg.norm(q*[1,1,0],axis=1)-LX_ROLL[1]).min())      # his shin from the roller's surface
def lx_legs(a,r=None,shift=0.,out=0.,plan=None):      # both legs, their shins resting against the roller of a lever turned so far
    r=LX_ROLL[0] if r is None else r; pl=float(lx_mix(*LX_PLAN,lx_e(a,LX_TURN[1],LX_TURN[2]))) if plan is None else plan; D,P=lx_body(shift); up=lx_rise(); bend=halve(125.-a,45.-a,14,lambda b:lx_touch(D,lx_leg(D,P,'.R',up,b,out,pl),a,r)<=-.25)
    for s in('.R','.L'): P=lx_leg(D,P,s,up,bend,out,pl)
    D['lx']=np.array([shift,a,r,bend]); return D,P
# ---- the machine
LX_TOWER=-70.      # the middle of the weight stack's tower
LX_RAIL=36.      # how high the rail the back pad slides along is, off the floor
LX_GRIP=((17.,3.6,27.),24.)      # where a hand holds its handle: ahead of the crease, above the seat, from the middle; and how much its front is tipped up, degrees
def lx_grip(s): (x,y,z),t=LX_GRIP; t=np.radians(t); return np.array([x,FL+LX_SEAT[0]+y,z if s=='.R' else -z]),np.array([np.cos(t),np.sin(t),0.])
def lx_machine(a,r=None,shift=0.,side=-1.):      # the lever turned so far, the roller so far down it, the back pad moved; side: which knee the lever is beside (-1 his left)
    r=LX_ROLL[0] if r is None else r; c,e,m=lx_seat(); b,n=ip_dir(LX_BACK); z=np.array([0,0,1.]); y=np.array([0,1.,0]); K=lx_pivot(); ax=z*side; pt=lambda x,h,q=0.: np.array([x,FL+h,q]); o=[]
    o+=gym_pad(c-e*13.,e,m,LX_LONG+13.,2*LX_SEAT[2],7.5)
    o+=gym_pad(c+b*4.+np.array([shift,0,0]),b,n,70.,31.,7.5)
    # the frame: a beam along the floor with a foot at the front, a post under the seat, a rail from it back to the tower
    o+=gym_beam(pt(LX_TOWER+18,3.),pt(14.,3.),7.,6.)+gym_beam(pt(14.,2.8,-27.),pt(14.,2.8,27.),7.,5.6,bev=1.4)+gym_beam(pt(14.,4.),c+e*13.-m*8.,7.,7.,up=(1.,0,0))+gym_beam(pt(LX_TOWER+20,LX_RAIL),pt(14.,LX_RAIL),5.,7.)+gym_beam(c-e*6.-m*9.6,c+e*(LX_LONG-6.)-m*9.6,7.,3.,up=m)
    # the back pad's carrier: a sleeve on the rail, a post up behind the pad
    s=np.array([shift,0,0]); p=c+b*24.-n*9.+s; q=p-b*((p[1]-FL-LX_RAIL)/b[1]); o+=gym_slide(pt(q[0],LX_RAIL),(1.,0,0),z,(13.,10.,8.))+gym_beam(q,c+b*56.-n*10.4+s,6.,4.,up=n)
    # the pivot: a strut from under the seat to beside the knee
    h=K+ax*(LX_ARMZ+4.6); u=pt(17.,LX_RAIL+6.); o+=gym_beam(u-ax*2.,u+ax*(LX_ARMZ+4.6),5.5,5.5)+gym_beam(u+ax*(LX_ARMZ+4.6),h,4.2,5.6)+gym_hub(K+ax*(LX_ARMZ+2.4),ax,3.6,5.)
    d,f=lx_dir(a); o+=gym_cyl(K+ax*(LX_ARMZ-2.6),K+ax*(LX_ARMZ+2.5),3.,'gymsteel',.4)+gym_lever(K+ax*LX_ARMZ,d,ax,LX_OFF,f,LX_ROLL[0]+4.5)
    k=lx_roller(a,r); o+=gym_slide(k+ax*LX_ARMZ,d,f)+gym_roller(k-ax*.4,ax,LX_ROLL[2],LX_ROLL[1])+gym_cyl(k+ax*10.,k+ax*LX_ARMZ,1.2)
    # the side handles
    for w in('.R','.L'): g,t=lx_grip(w); sg=np.array([0,0,1. if w=='.R' else -1.]); v=pt(g[0]+13.5,LX_RAIL+10.,g[2]); o+=gym_handle(g,t)+gym_tube([g-t*5.,g+t*13.,v,v*[1,1,.2]],1.15,'gymframe',5.)
    rise=np.radians(max(0.,a-LX_TURN[0]))*LX_CAM; o+=gym_stack(pt(LX_TOWER,0.),rise)+gym_cable(pt(LX_TOWER+18,22.),pt(12.,22.)); return('gym',o)
# ---- his hands
LX_POLE=(-1.,-.25,.42)
def lx_arm(D,P,s,wr,W_,g,shut,lap=None):      # one arm: the wrist at a place, the hand turned so and this far shut; g: 0 on his thigh, 1 at the handle; lap: the hand's shape on his thigh, and how much of it is left
    sg=1. if s=='.R' else -1.
    for _ in range(4): H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),np.array(LX_POLE)*[1,1,sg]); P=arm_set(D,P,s,unit(k-H),unit(wr-k),.12); P=yt_girdle(D,P,s,2.,-2.)
    for n,q in tr_hand(s,shut).items(): D[n+s]=W_@(q if lap is None else slerp(q,lap[0][n],lap[1]))
    settle(D,P,s); return fk(D,P[IDX['root']])
def lx_shut(D,P,s):      # where the wrist is and how the hand is turned when it is shut round its handle, the wrist as straight as that allows
    if ('shut',s) not in _LX:
        D,P=({k:v.copy() for k,v in D.items()},P.copy()); c,ax=lx_grip(s); G_,m,a_=ip_shut(s); fw=np.array([.2,-1.,0])
        for _ in range(8): W_=basis(ax,fw)@basis(a_,HAND[s]['hd']).T; wr=c-W_@m; P=lx_arm(D,P,s,wr,W_,1.,1.); fw=unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]])
        _LX['shut',s]=(wr,W_)
    return _LX['shut',s]
LX_LAP=(27.,1.5,14.)      # his hands before he takes the handles, resting on his thighs: how far from the hip joint the middle of the palm is, how far out from the thigh's middle, and how far the fingers point in, degrees
def lx_lap(D,P,s):      # the same for a hand resting on its thigh: the wrist from the hip joint (both move together when the back pad is moved), the hand's turn, and each bone's turn from the wrist. Worked out once: the palm turned and lifted from inside the thigh until it just lies on it, then each finger and the thumb bent until they lie along it (cross.py's way), and all of it a good millimetre up, since the thigh fills a little as the knee bends
    if ('lap',s) not in _LX and s=='.L': M=np.diag([1.,1.,-1.]); lx_lap(D,P,'.R'); w,W_,G_=_LX['lap','.R']; _LX['lap',s]=(M@w,M@W_@M,{k:M@v@M for k,v in G_.items()})      # his left hand lies as his right does, mirrored
    if ('lap',s) not in _LX:
        sg=1. if s=='.R' else -1.; H,K=P[IDX['upperleg01'+s]],P[IDX['lowerleg01'+s]]; t=unit(K-H); z=np.array([0,0,1.]); y=unit(np.cross(z,t)); y=y*np.sign(y[1]); x,o,i=LX_LAP; h=HAND[s]; h0,p0=h['hd'],h['pn']; ax=np.cross(h0,p0); w=IDX['wrist'+s]; big=np.argmax(WB,1)
        X=skin(D,P); leg=np.isin(big,[IDX[b+s] for b in('upperleg01','upperleg02','lowerleg01')]); T=BVHTree.FromPolygons([tuple(q) for q in X],[f for f in quadsB.tolist() if leg[f].all()]); c=H+t*x+z*sg*o
        metas=[f'metacarpal{k}' for k in range(1,5)]; mc=[np.isin(big,[IDX[m+s]]) for m in metas]; pal=np.any(mc,0); Q={k:EYE3.copy() for k in KEEP}
        def put(W_): [Q.__setitem__(m+s,W_) for m in('wrist',*metas)]
        def rise(Y,m): return halve(0.,24.,14,lambda q:xb_near(T,Y[m]+y*q).min()>-.25)
        def face(a,b):      # the fingers' end tipped down by a, the palm rolled by b about the hand's own length
            hd=about(z,-a)@about(y,sg*i)@t; W_=basis(hd,about(hd,b)@-y)@basis(h0,p0).T; put(W_); P_=fk(Q,np.zeros(3)); Y=skin(Q,P_)-P_[w]+c-W_@h0*h['len']*.72; q=rise(Y,pal); return sum(np.sort(xb_near(T,Y[m]+y*q))[:6].mean() for m in mc)+.004*(abs(a)+abs(b)),a,b,W_
        _,fa,fb,W_=min((face(a,b) for a in range(-12,25,4) for b in range(-28,29,4)),key=lambda v:v[0]); put(W_); f=su_spread(s); tr=lambda g:min((about(p0,g),about(p0,-g)),key=lambda m:abs(np.degrees(np.arctan2((m@h0)@ax,(m@h0)@h0))+g)); off={k:np.zeros(3) for k in range(2,6)}; m0=np.array([6.,10.,6.]); B={}
        def bend():
            for k in off:
                B[k]=np.maximum(m0+off[k],[-12.,2.,2.])
                for j,q in enumerate(np.cumsum(B[k])): Q[f'finger{k}-{j+1}{s}']=W_@about(ax,q)@tr(.8*f[k])
        O_=easy_hand(s); [Q.__setitem__(f'finger1-{j}{s}',W_@O_[f'finger1-{j}']) for j in(1,2,3)]; seg=xb_seg(s); bend(); base=c-W_@h0*h['len']*.72
        def hand_(wr): P_=fk(Q,np.zeros(3)); return su_fingers(Q,P_,skin(Q,P_))-P_[w]+wr
        wr=base+y*rise(hand_(base),pal)
        def tot(): bend(); Y=hand_(wr); g={k:np.array([np.sort(xb_near(T,Y[v]))[:3].mean() for v in seg[k]]) for k in off}; return sum(np.abs(v).sum()+6*np.maximum(0,-.25-v).sum() for v in g.values())+.02*sum(np.abs(v).sum() for v in off.values()),g
        v=tot()
        for step in(12.,6.,6.,3.,3.,1.5):
            for who in([m0],[m0,*off.values()])[step<12]:
                for j in range(3):
                    for e in(step,-step):
                        was=who[j]; who[j]+=e; n=tot()
                        if n[0]<v[0]-1e-6: v=n
                        else: who[j]=was
        v=tot(); th=np.isin(big,[IDX[f'finger1-{j}{s}'] for j in(2,3)]); own={j:Q[f'finger1-{j}{s}'] for j in(1,2,3)}; l=W_@h0; best=None
        for a in range(-30,31,3):      # the thumb turned about the hand's length, until it lies on the thigh too
            for j in own: Q[f'finger1-{j}{s}']=about(l,a*(.5 if j==1 else 1.))@own[j]
            g=xb_near(T,hand_(wr)[th]).min(); n=abs(g)+4*max(0,-.2-g)+.01*abs(a)
            if best is None or n<best[0]: best=(n,a,round(float(g),2))
        for j in own: Q[f'finger1-{j}{s}']=about(l,best[1]*(.5 if j==1 else 1.))@own[j]
        _LX['lap',s]=(wr-H+y*.14,W_,{k:W_.T@Q[k+s] for k in('wrist',*metas,*(f'finger{k}-{j}' for k in range(1,6) for j in(1,2,3)))}); print('LOG leg extension: hand on the thigh',s,'wrist from the hip',(wr-H).round(1),'palm turned',fa,fb,'off the thigh',{k:(B[k].round().tolist(),q.round(1).tolist()) for k,q in v[1].items()},'thumb',best[1:])
    w,W_,G_=_LX['lap',s]; return w+P[IDX['upperleg01'+s]],W_,G_
def lx_hand(D,P,s,g):      # from his thigh (0) out, down and shut round the handle (1)
    if g>=1: return lx_arm(D,P,s,*lx_shut(D,P,s),1.,1.)
    w0,W0,G0=lx_lap(D,P,s)
    if g<=0: return lx_arm(D,P,s,w0,W0,0.,0.,(G0,1.))
    sg=1. if s=='.R' else -1.; w1,W1=lx_shut(D,P,s); go=lx_e(g,0.,.8); a,h=np.sin(np.pi*go**1.3),np.sin(np.pi*go**.62); return lx_arm(D,P,s,w0+(w1-w0)*go+np.array([-3.*a,6.5*h,sg*8.*a]),slerp(W0,W1,lx_e(g,.05,.8)),go,lx_e(g,.76,1.),(G0,1-lx_e(g,.02,.45)))
def lx_at(a,r=None,shift=0.,out=0.,side=-1.,hands=1.):
    D,P=lx_legs(a,r,shift,out); h=hands if isinstance(hands,dict) else {'.R':hands,'.L':hands}
    for s in('.R','.L'): P=lx_hand(D,P,s,h[s])
    D['lx']=np.array([shift,a,LX_ROLL[0] if r is None else r,D['lx'][3],side]); return D,P,[lx_machine(a,r,shift,side)]
# ---- what he does
LX_FAR=-11.      # before he moves the back pad: how far too far back it is, cm
LX_HIGH=21.      # and how far down the lever the shin pad is, before he sets it: half way down his shins
LX_ROLLED=41.      # the mistake: how far his legs roll out, degrees
lx_turned=lambda u:float(lx_mix(LX_TURN[1],LX_TURN[2],u))
def lx_rep(u): return lx_at(lx_turned(u))      # the weights just apart (0), his legs straight (1)
def lx_lift(u): return lx_at(float(lx_mix(LX_TURN[0],LX_TURN[2],u)))      # the first one: from the weights resting
def lx_fit(u): return lx_at(LX_TURN[0],LX_HIGH,LX_FAR*(1-lx_e(u)),side=1.,hands=0.)      # the back pad comes forward and he with it, until his knee is beside the pivot. The lever is on the side the camera is on
def lx_pad(u): return lx_at(LX_TURN[0],LX_HIGH+(LX_ROLL[0]-LX_HIGH)*lx_e(u),side=1.,hands=0.)      # the shin pad slides down to just above his ankles
def lx_grab(u): return lx_at(LX_TURN[0],hands={'.R':min(1.,max(0.,u/.92)),'.L':min(1.,max(0.,(u-.08)/.92))})
def lx_out(u): return lx_at(lx_turned(lx_e(u)),out=LX_ROLLED*lx_e(u,.25,1.))      # his legs roll out as they straighten
def lx_fix(u): return lx_at(LX_TURN[2],out=LX_ROLLED*(1-lx_e(u)))      # and turn back: kneecaps up
LX_ALL=('lxrep','lxshow','lxlift','lxfit','lxpad','lxgrab','lxout','lxfix')
MOVES.update(lxrep=lx_rep,lxshow=lx_lift,lxlift=lx_lift,lxfit=lx_fit,lxpad=lx_pad,lxgrab=lx_grab,lxout=lx_out,lxfix=lx_fix)
GRP['lxquads']=GRP['quads']
_lx_df=deform
def deform(D,P):      # his seat, his thighs and his back pressed flat on the pads, his fingers mended
    X=_lx_df(D,P)
    if 'lx' not in D: return X
    X=su_fingers(D,P,X); b,n=ip_dir(LX_BACK); c,e,m=lx_seat(); q=X-c-[float(D['lx'][0]),0,0]; d=q@n; k=~HANDSB&(np.abs(X[:,2])<15.5)&(q@b>4)&(q@b<74)&(d<-LX_GIVE)&(d>-9); X=X+np.where(k,-LX_GIVE-d,0.)[:,None]*n
    q=X-c; d=q@m; k=~HANDSB&(np.abs(X[:,2])<LX_SEAT[2])&(q@e>-13)&(q@e<LX_LONG)&(d<-LX_GIVE)&(d>-9); return X+np.where(k,-LX_GIVE-d,0.)[:,None]*m
# ---- for the pictures
def lx_swell(o,D,P,key):      # his thighs' working muscles as they shorten, by the split squat's rule and line (joints.py's swell_split)
    if 'len' not in _LX: _LX['len']=[34+4.5*np.radians(lx_legs(a)[0]['lx'][3]) for a in LX_TURN[1:]]
    l=(34+4.5*np.radians(D['lx'][3]))/np.mean(_LX['len']); x=mask(['quads'],0); g,w=x*3*(l**-.5-1)*2.4,x.astype(float)
    for _ in range(40): g=.35*g+.65*nbf(g); w=.35*w+.65*nbf(w)
    b=np.clip(bulk(SET[key][1][0],0),0,1); push=np.clip(g/np.maximum(w,1e-3),-.8,.8)*b*b*(3-2*b); attr(o,'push',push); print('LOG leg extension muscles, length against the middle of the rep',round(l,3),'thicker by cm',push.min().round(2),push.max().round(2))
def lx_spots(D,P):      # places the lesson points at: the pivot, on the side its lever is; the shin pad's near end; the back pad's top; the top of each thigh; each kneecap, the place it points at, heel and toe; his hands; the near edge of the gap in the stack
    X=POSED['X']; shift,a,r,_,side=D['lx']; b,n=ip_dir(LX_BACK); K=lx_pivot(); z=np.array([0,0,1.]); near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; k=lx_roller(a,r); R={'lxpivot':K+z*side*(LX_ARMZ+8.),'lxpad':k+z*LX_ROLL[2]/2,'lxpadin':k+z*LX_ROLL[2]/2+lx_dir(a)[1]*LX_ROLL[1],'lxback':lx_seat()[0]+b*30.-n*12.+[shift,0,0]}
    d,f=lx_dir(a); R['lxarm']=k+f*4.+z*LX_ARMZ
    for s,m,sg in(('.R','',1.),('.L','L',-1.)):
        H,E_=HEADS[IDX['upperleg01'+s]],HEADS[IDX['lowerleg01'+s]]; F=D['foot'+s]; A_=P[IDX['foot'+s]]; t=about(np.array([0,1.,0]),-sg*17.)@np.array([1.,0,0]); R.update({'lxquad'+m:near(H+(E_-H)*.6+np.array([9.,0,sg*2.])),'lxcap'+m:near(E_+np.array([8.,0,0])),'lxcapn'+m:near(E_+np.array([8.,0,0]))+unit((D['upperleg02'+s]+D['lowerleg01'+s])@np.array([1.,0,0]))*22.,'lxtoe'+m:A_+F@(t*17.-[0,3.,0]),'lxheel'+m:A_+F@(-t*5.-[0,5.,0]),'lxhand'+m:P[IDX['finger3-1'+s]]})
    g=GYM_ST; h=FL+g['shelf']+(g['n']-6)*(g['thick']+g['gap']); up=np.radians(max(0.,a-LX_TURN[0]))*LX_CAM; R['lxgap']=np.array([LX_TOWER,h+up/2,g['half'][1]]); R['lxgapA']=np.array([LX_TOWER+g['half'][0],h+up/2,g['half'][1]]); R['lxgapB']=np.array([LX_TOWER-g['half'][0],h+up/2,g['half'][1]]); return R
