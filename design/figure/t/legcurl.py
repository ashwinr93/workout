# legcurl.py: the seated leg curl on a machine. Read at the end of moves.py, after legext.py. The machine is put together from gym.py's parts; one leg (lx_leg) is the leg extension's, his trunk against the pad the incline press's. Every name of its own starts with lc.
# He sits facing +x, the crease between the seat and the back pad at x=0 once the seat is where it should be. The lever turns about a pivot beside his knees; everything hangs from how far it has turned, and his legs follow it: the roller, BEHIND them, always just touches them.
LC_SEAT=(62.,9.,17.)      # the seat's face at the crease: how high off the floor; how much its front is tipped up, degrees; half its width
LC_LONG=20.      # how far forward the seat goes: short, so that the backs of his thighs stay in sight ahead of it
LC_THICK=5.      # how thick its pad is: thin enough for the roller to come back under it, cm
LC_BACK=72.      # how steep the back pad is, degrees from flat
LC_HEAD=(9.,4.)      # he looks straight ahead: how far his neck and head lean back, degrees
LC_GIVE=.7      # how far he settles into the pads, cm
LC_TURN=(98.,91.,-24.)      # how far the lever is forward of hanging straight down: resting on its stop, the weights down; at the start of a rep, his legs almost straight and the weights just apart; and curled, under the seat, degrees
LC_CAM=14.      # the wheel the cable winds on: it lifts the stack this much for each radian the lever turns, cm
LC_ROLL=(38.5,5.2,34.)      # the roller: how far down the lever from the pivot (right above his heels: higher up, it looks half way up his calves once they hang), its radius and its length
LC_OFF=9.4      # how far behind the pivot's line the arm runs, so that the roller sits behind his legs
LC_ARMZ=21.      # how far from the middle the arm is: beyond the far knee
LC_PLAN=17.      # his feet hang: how far his toes point down from square to his shins, degrees
_LC={}
lc_seat=lambda:(lambda t:(np.array([0.,FL+LC_SEAT[0],0.]),np.array([np.cos(t),np.sin(t),0.]),np.array([-np.sin(t),np.cos(t),0.])))(np.radians(LC_SEAT[1]))      # its crease, forward along it, straight out of it
# ---- his body
def lc_lean(): return (*ip_lie(LC_BACK)[:3],*LC_HEAD)
def lc_body(shift=0.,off=0.):      # sat down, his back on the pad and his seat on the seat; shift: how far the whole seat is from its place, forward +; off: the mistake, his back and hips coming away from the pads
    if 'body' not in _LC:
        D=ip_trunk(lc_lean()); b,n=ip_dir(LC_BACK); c,e,m=lc_seat()
        for s in('.R','.L'): D['upperleg01'+s]=rz(90.)@D['upperleg01'+s]
        P=fk(D,np.zeros(3)); X=quick(D,P,LX_PTS); Y=quick(D,P,LX_BUM); Y=Y[Y[:,0]<P[IDX['upperleg01.R']][0]+2]; A=np.stack([n[:2],m[:2]]); g=np.array([c@n-1.3-(X@n).min(),c@m-1.6-(Y@m).min()]); v=np.linalg.solve(A,g); _LC['body']=(D,fk(D,np.array([*v,0.])))
    D,P=_LC['body']; D={k:v.copy() for k,v in D.items()}; r=P[IDX['root']]+np.array([shift,0,0])
    if off:
        l=tuple(a+b*off for a,b in zip(lc_lean(),LC_FAULT[0])); D=ip_trunk(l); r=r+np.array([LC_FAULT[1][0],LC_FAULT[1][1],0.])*off
    D['lc']=np.array([shift]); return D,fk(D,r)
LC_FAULT=((-20.,-17.,-14.,-6.,-2.),(-1.8,9.5))      # the mistake: how much further each part of him leans forward (-), degrees; how far his hips slide forward and come up, cm
LC_RISE=20.      # how far his thighs rise from level: enough to show their backs over a short seat, and still resting on it
lc_rise=lambda:LC_RISE
def lc_pivot():      # where the lever turns: his knee, once he sits as he should
    if 'pivot' not in _LC: D,P=lc_body(); P=lx_leg(D,P,'.R',lc_rise(),60.); _LC['pivot']=P[IDX['lowerleg01.R']]*[1,1,0]; print('LOG leg curl: pivot',(_LC['pivot']-[0,FL,0]).round(1),'knee from the middle',round(P[IDX['lowerleg01.R']][2],1),'hip',(P[IDX['upperleg01.R']]-[0,FL,0]).round(1))
    return _LC['pivot'].copy()
def lc_roller(a,r): d,f=lx_dir(a); return lc_pivot()+d*r-f*LC_OFF      # the roller's middle
def lc_touch(D,P,a,r,s='.R'): q=quick(D,P,LX_SHIN[s])-lc_roller(a,r); return float((np.linalg.norm(q*[1,1,0],axis=1)-LC_ROLL[1]).min())      # his lower leg from the roller's surface
def lc_legs(a,r=None,shift=0.,off=0.):      # both legs, lying against the roller of a lever turned so far
    r=LC_ROLL[0] if r is None else r; D,P=lc_body(shift,off); up=lc_rise()
    if off: H=P[IDX['upperleg01.R']]; K=lc_pivot()+np.array([0,LC_KNEE*off,0]); L=np.linalg.norm(HEADS[IDX['lowerleg01.R']]-HEADS[IDX['upperleg01.R']]); up=float(np.degrees(np.arcsin(np.clip((K-H)[1]/L,-1,1))))
    bend=halve(125.+up-a,60.+up-a,15,lambda b:lc_touch(D,lx_leg(D,P,'.R',up,b,0.,LC_PLAN),a,r)>=-.25)
    for s in('.R','.L'): P=lx_leg(D,P,s,up,bend,0.,LC_PLAN)
    D['lc']=np.array([shift,a,r,bend,off]); return D,P
LC_KNEE=1.5      # in the mistake his knees come up too, under a pad that is too high, cm
# ---- the machine
LC_TOWER=143.      # the middle of the weight stack's tower, in front of his feet
LC_RAIL=40.      # how high the rail the seat slides along is, off the floor
LC_POST=5.      # where the post under the seat stands: back, so that his heels have room
LC_TPAD=(15.,15.,34.,7.5)      # the thigh pad: how far short of the pivot its middle is, how long it is along the thighs, how wide, how thick
LC_UP=11.      # how high over his thighs it waits before it is lowered, cm
LC_GRIP=(12.,8.,-.4)      # its two handles: how far each is from the middle, how high over the bar that carries the pad its middle is, how far it is tipped forward (-: back to him, square to his forearms)
def lc_top():      # where the thigh pad's face lies when it is snug: on top of his thighs, and how far they rise there
    if 'top' not in _LC:
        D,P=lc_body(); P=lx_leg(D,P,'.R',lc_rise(),60.); t=np.radians(lc_rise()); u=np.array([np.cos(t),np.sin(t),0.]); X=quick(D,P,np.isin(np.argmax(WB,1),[IDX[b+'.R'] for b in('upperleg01','upperleg02','lowerleg01')])); K=lc_pivot(); x=(X-K)@u; q=X[(np.abs(x+LC_TPAD[0])<LC_TPAD[1]/2)]; y=q[:,1]; best=None
        for a in np.arange(-14.,15.,1.):      # lay a flat board on them: the tilt at which it touches at both ends
            w=np.radians(a); e=np.array([np.cos(w),np.sin(w),0.]); m=np.array([-e[1],e[0],0.]); h=(q@m).max(); g=[h-(q@m)[(q-K)@e+LC_TPAD[0]<-3].max(),h-(q@m)[(q-K)@e+LC_TPAD[0]>3].max()]; z=max(g)
            if best is None or z<best[0]: best=(z,a,h,e,m)
        _,a,h,e,m=best; c=K-u*LC_TPAD[0]; c=c+m*(h-c@m-LC_GIVE); _LC['top']=(c,e,m); print('LOG leg curl: the thigh pad lies',a,'degrees from level, its middle',(c-[0,FL,0]).round(1))
    return _LC['top']
def lc_bar(lift): c,e,m=lc_top(); return c+m*(LC_TPAD[3]+2.6)+np.array([0,lift,0.])      # the bar across the top of the thigh pad
def lc_grip(s,lift=0.): x,y,t=LC_GRIP; ax=unit(np.array([t,1.,0.])); return lc_bar(lift)+ax*y+np.array([0,0,x if s=='.R' else -x]),ax
def lc_machine(a,r=None,shift=0.,lift=0.,side=-1.,pin=0.):      # the lever turned so far, the roller so far down it, the seat moved, the thigh pad so far above his thighs; side: which knee the lever is beside (-1 his left); pin: how far out it is drawn
    r=LC_ROLL[0] if r is None else r; c,e,m=lc_seat(); s_=np.array([shift,0,0]); c=c+s_; b,n=ip_dir(LC_BACK); z=np.array([0,0,1.]); y=np.array([0,1.,0]); K=lc_pivot(); ax=z*side; pt=lambda x,h,q=0.: np.array([x,FL+h,q]); o=[]
    o+=gym_pad(c-e*13.,e,m,LC_LONG+13.,2*LC_SEAT[2],LC_THICK)+gym_pad(c+b*4.,b,n,72.,31.,7.5)
    # the seat's carriage: a sleeve on the rail, a post up behind the pad
    q=c+b*30.-n*10.4; o+=gym_beam(c-e*9.-m*8.6,c+e*(LC_LONG-9.)-m*8.6,7.,3.,up=m)+gym_beam(pt(c[0]+3.,LC_RAIL+3.),c+e*3.-m*9.,7.,9.,up=(1.,0,0))+gym_slide(pt(c[0]+3.,LC_RAIL),(1.,0,0),z,(15.,10.,8.))+gym_beam(c-e*8.-m*9.8,q,6.,4.,up=n)+gym_beam(q,c+b*60.-n*10.4,6.,4.,up=n)
    # the frame: a beam along the floor to the tower with a foot at the back, two posts, the rail between them
    o+=gym_beam(pt(-22.,3.),pt(LC_TOWER-18.,3.),7.,6.)+gym_beam(pt(-22.,2.8,-28.),pt(-22.,2.8,28.),7.,5.6,bev=1.4)+gym_beam(pt(-22.,4.),pt(-22.,LC_RAIL+3.5),6.,6.,up=(1.,0,0))+gym_beam(pt(-24.,LC_RAIL),pt(LC_POST+3.5,LC_RAIL),5.,7.)+gym_beam(pt(LC_POST,4.),pt(LC_POST,LC_RAIL-3.),6.,6.,up=(1.,0,0))
    # the pivot: a strut from the rail to beside the knee
    h=K+ax*(LC_ARMZ+4.6); u=pt(LC_POST,LC_RAIL); o+=gym_beam(u,u+ax*(LC_ARMZ+7.),5.5,5.5)+gym_beam(u+ax*(LC_ARMZ+4.6),h,4.2,5.6)+gym_hub(K+ax*(LC_ARMZ+2.4),ax,3.6,5.)
    d,f=lx_dir(a); o+=gym_cyl(K+ax*(LC_ARMZ-2.6),K+ax*(LC_ARMZ+2.5),3.,'gymsteel',.4)+gym_lever(K+ax*LC_ARMZ,d,ax,LC_OFF,-f,LC_ROLL[0]+4.5)
    k=lc_roller(a,r); o+=gym_slide(k+ax*LC_ARMZ,d,-f)+gym_roller(k-ax*.4,ax,LC_ROLL[2],LC_ROLL[1])+gym_cyl(k+ax*10.,k+ax*LC_ARMZ,1.2)
    # the thigh pad: a post beyond his far thigh, a sleeve that slides on it, a bar across, the pad under it and a handle at each end
    c2,e2,m2=lc_top(); v=lc_bar(lift); g=-(LC_ARMZ+4.6); w=np.array([v[0],0,0]); o+=gym_beam(np.array([v[0],FL+LC_RAIL+2.,g]),np.array([v[0],v[1]-lift+LC_UP+7.,g]),4.4,5.,up=(1.,0,0))
    if side>0: o+=gym_beam(pt(LC_POST,LC_RAIL),pt(LC_POST,LC_RAIL,g-2.4),5.5,5.5)
    o+=gym_beam(pt(LC_POST,LC_RAIL,g),np.array([v[0]+2.2,FL+LC_RAIL,g]),4.4,5.)+gym_slide(np.array([v[0],v[1],g]),(0,1.,0),(1.,0,0),(7.,6.6,6.6))+gym_cyl(np.array([v[0],v[1],g]),v+z*(LC_GRIP[0]+3.),1.7,'gymframe',.6)
    p=c2+np.array([0,lift,0]); o+=[('box',p+m2*(LC_TPAD[3]/2),np.array([LC_TPAD[1]/2,LC_TPAD[3]/2,LC_TPAD[2]/2]),np.stack([e2,m2,z],1),'gympad',2.6)]+gym_beam(p+m2*(LC_TPAD[3]+.5)-z*13,p+m2*(LC_TPAD[3]+.5)+z*13,8.,1.4,up=m2)
    for s in('.R','.L'): G_,t=lc_grip(s,lift); o+=gym_handle(G_,t,12.5)+gym_cyl(G_-t*LC_GRIP[1],G_-t*5.8,1.2,'gymframe',.3)
    rise=np.radians(max(0.,LC_TURN[0]-a))*LC_CAM; o+=gym_pin(gym_stack(pt(LC_TOWER,0.),rise,LC_PIN),pin)+gym_cable(pt(LC_TOWER-18,9.),pt(LC_POST+3.,9.)); return('gym',o)
LC_PIN=3      # how many plates are picked under the top one: a light weight
# ---- his hands
LC_POLE=(-.35,-1.,.55)
def lc_arm(D,P,s,wr,W_):      # one arm: the wrist at a place, the hand turned so and shut
    sg=1. if s=='.R' else -1.
    for _ in range(4): H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),np.array(LC_POLE)*[1,1,sg]); P=arm_set(D,P,s,unit(k-H),unit(wr-k),.12); P=yt_girdle(D,P,s,2.,-2.)
    for n,q in tr_hand(s,1.).items(): D[n+s]=W_@q
    settle(D,P,s); return fk(D,P[IDX['root']])
def lc_hold(D,P,s,lift):      # his hand round its handle, wrist as straight as that allows
    c,ax=lc_grip(s,lift); G_,m,a_=ip_shut(s); fw=np.array([1.,-.3,0])
    for _ in range(6): W_=basis(ax,fw)@basis(a_,HAND[s]['hd']).T; wr=c-W_@m; P=lc_arm(D,P,s,wr,W_); fw=unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]])
    return P
def lc_at(a,r=None,shift=0.,lift=0.,side=-1.,pin=0.,off=0.):
    D,P=lc_legs(a,r,shift,off)
    for s in('.R','.L'): P=lc_hold(D,P,s,lift)
    D['lc']=np.array([shift,a,LC_ROLL[0] if r is None else r,D['lc'][3],off,lift,side]); return D,P,[lc_machine(a,r,shift,lift,side,pin)]
# ---- what he does
LC_FAR=-10.      # before he moves the seat: how far too far back it is, cm
LC_HIGH=24.      # and how far down the lever the leg pad is, before he sets it: half way down his calves
LC_LOOSE=6.      # the mistake: how far above his thighs the pad is, cm
lc_turned=lambda u:float(lx_mix(LC_TURN[1],LC_TURN[2],u))
def lc_rep(u): return lc_at(lc_turned(u))      # his legs almost straight (0), curled under the seat (1)
def lc_curl(u): return lc_at(float(lx_mix(LC_TURN[0],LC_TURN[2],u)))      # the first one: from the weights resting
def lc_fit(u): return lc_at(LC_TURN[0],LC_HIGH,LC_FAR*(1-lx_e(u)),LC_UP,1.)      # the seat comes forward and he with it, until his knees are beside the pivot. The lever is on the side the camera is on
def lc_pad(u): return lc_at(LC_TURN[0],LC_HIGH+(LC_ROLL[0]-LC_HIGH)*lx_e(u),0.,LC_UP,1.)      # the leg pad slides down to just above his ankles
def lc_pinned(u): return lc_at(LC_TURN[0],None,0.,LC_UP,pin=LC_OUT*(1-lx_e(u)))      # the pin goes all the way in
LC_OUT=11.      # how far out it is before, cm
def lc_low(u): return lc_at(LC_TURN[0],None,0.,LC_UP*(1-lx_e(u)))      # the thigh pad comes down until it is snug
def lc_out(u): return lc_at(lc_turned(lx_e(u)),None,0.,LC_LOOSE,off=lx_e(u,.12,1.))      # his hips and back come up as he curls, under a pad that is too high
def lc_fix(u): return lc_at(LC_TURN[2],None,0.,LC_LOOSE*(1-lx_e(u,.1,1.)),off=1-lx_e(u,0.,.9))      # and sit still again, the pad snug
LC_ALL=('lcrep','lccurl','lcfit','lcpad','lcpin','lclow','lcout','lcfix')
MOVES.update(lcrep=lc_rep,lccurl=lc_curl,lcfit=lc_fit,lcpad=lc_pad,lcpin=lc_pinned,lclow=lc_low,lcout=lc_out,lcfix=lc_fix)
GRP['lchams']=GRP['hams']
_lc_df=deform
def deform(D,P):      # his seat, his thighs and his back pressed flat on the pads, the tops of his thighs under the thigh pad, his fingers mended
    X=_lc_df(D,P)
    if 'lc' not in D: return X
    X=su_fingers(D,P,X); sh,lift=float(D['lc'][0]),float(D['lc'][5]) if len(D['lc'])>5 else 99.; b,n=ip_dir(LC_BACK); c,e,m=lc_seat(); s_=np.array([sh,0,0])
    q=X-c-s_; d=q@n; k=~HANDSB&(np.abs(X[:,2])<15.5)&(q@b>4)&(q@b<76)&(d<-LC_GIVE)&(d>-9); X=X+np.where(k,-LC_GIVE-d,0.)[:,None]*n
    q=X-c-s_; d=q@m; k=~HANDSB&(np.abs(X[:,2])<LC_SEAT[2])&(q@e>-13)&(q@e<LC_LONG)&(d<-LC_GIVE)&(d>-9); X=X+np.where(k,-LC_GIVE-d,0.)[:,None]*m
    c2,e2,m2=lc_top(); q=X-c2-[0,lift,0]; d=q@m2; k=np.isin(np.argmax(WB,1),[i for n_,i in IDX.items() if n_.startswith(('upperleg','lowerleg01'))])&(np.abs(X[:,2])<LC_TPAD[2]/2)&(np.abs(q@e2)<LC_TPAD[1]/2)&(d>LC_GIVE)&(d<7); return X+np.where(k,LC_GIVE-d,0.)[:,None]*m2
# ---- for the pictures
LC_ENDS=(39.,13.)      # up the scan's leg, whose kneecap is at 36 or so: where the red has gone, and how much further up it is whole
def lc_red(): return (lambda x:x*x*(3-2*x))(np.clip((_H[:,1]-LC_ENDS[0])/LC_ENDS[1],0,1))      # the red without its tendons, which made a pale knob at the side of a bent knee
def lc_swell(o,D,P,key):      # the backs of his thighs as they shorten: the flesh of each is about 30 cm long and winds 3.5 cm behind the knee, so it loses that much for each radian the knee bends (a rule of thumb on this figure, not a published model's); thicker by what keeps its volume the same, drawn 3 times true like the others (joints.py)
    if 'len' not in _LC: _LC['len']=[30-3.5*np.radians(lc_legs(a)[0]['lc'][3]) for a in LC_TURN[1:]]
    l=(30-3.5*np.radians(D['lc'][3]))/np.mean(_LC['len']); x=mask(['hams'],0); g,w=x*3*(l**-.5-1)*1.8,x.astype(float)
    for _ in range(40): g=.35*g+.65*nbf(g); w=.35*w+.65*nbf(w)
    b=np.clip(bulk(SET[key][1][0],0),0,1); push=np.clip(g/np.maximum(w,1e-3),-.8,.8)*b*b*(3-2*b); attr(o,'push',push); print('LOG leg curl muscles, length against the middle of the rep',round(l,3),'thicker by cm',push.min().round(2),push.max().round(2))
def lc_spots(D,P):      # places the lesson points at: the pivot, on the side its lever is; the leg pad; the thigh pad; the pin; his hands; the backs of his thighs; each heel and toe; behind the seat; the back pad's line and his own back's
    X=POSED['X']; shift,a,r,_,off,lift,side=D['lc']; b,n=ip_dir(LC_BACK); K=lc_pivot(); z=np.array([0,0,1.]); y=np.array([0,1.,0]); near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; k=lc_roller(a,r); d,f=lx_dir(a); c,e,m=lc_seat(); c=c+[shift,0,0]; c2,e2,m2=lc_top(); g=GYM_ST
    R={'lcpivot':K+z*side*(LC_ARMZ+8.),'lcpad':k+z*LC_ROLL[2]/2,'lcpadout':k+z*LC_ROLL[2]/2-f*LC_ROLL[1],'lcarm':k-f*4.+z*LC_ARMZ,'lcback':c+b*20.-n*13.,'lcgap':c+np.array([9.,9.,8.]),'lcpost':np.array([lc_bar(0.)[0]+4.,lc_bar(lift)[1],0.]),'lcpinin':np.array([LC_TOWER,FL+g['shelf']+(g['n']-LC_PIN-.5)*(g['thick']+g['gap']),g['half'][1]+16.]),'lcseat':c+e*LC_LONG*.4-m*4.+z*LC_SEAT[2],'lctpad':c2+m2*4.+[0,lift,0]+z*LC_TPAD[2]/2,'lctpadA':c2-e2*LC_TPAD[1]/2+m2*4.+[0,lift,0]+z*LC_TPAD[2]/2,'lctpadB':c2+e2*LC_TPAD[1]/2+m2*4.+[0,lift,0]+z*LC_TPAD[2]/2,'lcpin':np.array([LC_TOWER,FL+g['shelf']+(g['n']-LC_PIN-.5)*(g['thick']+g['gap'])+np.radians(max(0.,LC_TURN[0]-a))*LC_CAM,g['half'][1]+4.])}
    H=P[IDX['upperleg01.R']]; R.update({'lcbackA':c+b*12.+z*14,'lcbackB':c+b*76.+z*14,'lcspineA':P[IDX['root']]+D['root']@np.array([-11.,0,0]),'lcspineB':P[IDX['spine01']]+D['spine01']@np.array([-12.,8.,0]),'lchip':H+z*9.,'lcbum':X[LX_BUM][np.argmin(X[LX_BUM][:,1])],'lccrease':c+z*LC_SEAT[2]})
    for s,m_,sg in(('.R','',1.),('.L','L',-1.)):
        H,E_=HEADS[IDX['upperleg01'+s]],HEADS[IDX['lowerleg01'+s]]; F=D['foot'+s]; A_=P[IDX['foot'+s]]; t=about(np.array([0,1.,0]),-sg*17.)@np.array([1.,0,0]); R.update({'lcham'+m_:near(H+(E_-H)*.62+np.array([-9.,0,sg*3.])),'lctoe'+m_:A_+F@(t*17.-[0,3.,0]),'lcheel'+m_:A_+F@(-t*5.-[0,5.,0]),'lcankle'+m_:A_,'lchand'+m_:P[IDX['finger3-1'+s]],'lcknee'+m_:P[IDX['lowerleg01'+s]]+z*sg*6.})
    return R
