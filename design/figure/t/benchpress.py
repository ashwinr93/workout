# benchpress.py: the barbell bench press. Read at the end of moves.py. The bar is barbell.py's, the rack rack.py's, the hand on the bar bbsquat.py's (bbsq_fist), the flat bench pose.py's.
# He lies on his back along x: his shoulder joints at x 0, his head towards -x, his feet towards +x, y up, z out to his right. The rack stands beyond his head.
BNP_H=43.      # how high the bench's top is over the floor
BNP_PAD=(-38.,74.,14.)      # where the pad starts and ends along x, half its width
BNP_GIVE=.6      # how far he sinks into it
BNP_FEET=(86.,25.,14.)      # each ankle: along x, from the middle, toes turned out, degrees
BNP_HIP=45.6      # how far along x his hip joints are: lying, that puts his shoulder joints at 0
BNP_R=16.      # the plates' radius: small, so that they hide little of him
_BNP={}
bnp_e=su_sez
bnp_y=lambda:FL+BNP_H
def bnp_lie():      # how far each part of him leans back, lying
    if 'down' not in _B: bridge_ends()
    return tuple(lying(_B['down'],_B['hddown'])[:5])
def bnp_trunk(back=1.,a=None):      # his trunk lying on the bench, before it is put there; back: his shoulder blades squeezed together (1); a: some other lean of each part
    D=trunk_at(*(bnp_lie() if a is None else a),.086); D['spine01']=rz(3.*back)@D['spine01']; return D
BNP_TR=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('root','spine','pelvis'))])&(np.abs(RESTB[:,2])<13)
def bnp_body(back=1.,feet=None,a=None):
    k=('b',round(back,4),feet,None if a is None else tuple(np.round(a,3)))
    if k not in _BNP:
        D=bnp_trunk(back,a); P=fk(D,np.zeros(3)); X=quick(D,P,BNP_TR); P=P+np.array([BNP_HIP-P[IDX['upperleg01.R']][0],bnp_y()-1.4-X[:,1].min(),0]); f=feet or BNP_FEET
        for s,sg in(('.R',1.),('.L',-1.)): su_plant(D,P,s,(f[0],FL+AY,sg*f[1]),f[2]); P=fk(D,P[IDX['root']])
        D['bnp']=np.array([back]); D['bbl']=np.ones(1); _BNP[k]=(D,P)
    D,P=_BNP[k]; return {n:m.copy() for n,m in D.items()},P.copy()
_bnp_mk=make
def make(props,iron,chrome,pad): return _bnp_mk([('bench',*p[1:]) if p[0]=='bnpbench' else p for p in props],iron,chrome,pad)      # its own name, since joints.py takes 'bench' for the one-arm row
def bnp_bench(): a,b,w=BNP_PAD; return('bnpbench',a,b,-w,w)
BNP_SOFT=~np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('wrist','meta','finger','foot','lowerleg','lowerarm'))])
_bnp_df=deform
def deform(D,P):      # lying on the pad, what would sink into it is pressed flat
    X=_bnp_df(D,P)
    if 'bnp' not in D: return X
    a,b,w=BNP_PAD; d=X[:,1]-bnp_y(); m=BNP_SOFT&(np.abs(X[:,2])<w)&(X[:,0]>a)&(X[:,0]<b)&(d<-BNP_GIVE)&(d>-9); X[:,1]+=np.where(m,-BNP_GIVE-d,0.); return X
# ---- his arms and the bar
BNP_Z=29.      # the middle of each fist from the middle of the bar: a little wider than his shoulders (their outsides are 24 out)
BNP_X=13.      # the bar touches him this far down from his shoulder joints: the middle of his chest, level with the nipples
BNP_TOP=1.      # at the top it is over his shoulder joints
BNP_LONG=1.4      # his arms look straight but are never locked: this much short of long_arm, cm
BNP_BACK=7.      # how far his wrists are bent back, degrees
BNP_BLADE=(-6.,14.)      # how far his shoulder blades are turned back, loose and squeezed, degrees
def bnp_hands(D,P,c,pole,g=1.,blade=1.,z=None,back=None):      # both hands on a level bar at c. pole: which way his right elbow points, or one for each hand
    b=BNP_BLADE[0]+(BNP_BLADE[1]-BNP_BLADE[0])*blade
    for s,m in(('.R',np.ones(3)),('.L',np.array([1,1,-1.]))): P,_=bbsq_fist(D,P,s,c,BNP_Z if z is None else z,np.array(pole,float)*m,back=BNP_BACK if back is None else back,blade=b,g=g)
    return P
def bnp_from(P,s='.R'): return float(np.linalg.norm(P[IDX['wrist'+s]]-P[IDX['upperarm01'+s]]))
BNP_ON=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('spine','shoulder','clavicle','upperarm01'))])
def bnp_low():      # where the bar's middle is when it just touches his chest, and where his right elbow is then from his shoulder: straight under the wrist, seen from his feet
    if 'low' not in _BNP:
        y=bnp_y()+26.7; p=np.array([.8,-1.,.45])
        for _ in range(4):
            D,P=bnp_body(); P=bnp_hands(D,P,(BNP_X,y,0),p); H,E_,W_=(P[IDX[b+'.R']] for b in('upperarm01','lowerarm01','wrist')); n=unit(W_-H); d=(W_-H)@n; l1,l2=(np.linalg.norm(HEADS[IDX[b+'.R']]-HEADS[IDX['lowerarm01.R']]) for b in('upperarm01','wrist')); a=(l1*l1+d*d-l2*l2)/(2*l1*d); r=l1*np.sqrt(1-a*a); e1=unit(np.cross(n,[0,1.,0])); e2=np.cross(n,e1); best=[]
            for t in np.linspace(0,2*np.pi,721):
                k=H+l1*a*n+r*(np.cos(t)*e1+np.sin(t)*e2)
                if k[1]<H[1]: best.append((abs(k[2]-W_[2])+.02*abs(k[0]-W_[0]),t))
            t=min(best)[1]; p=np.cos(t)*e1+np.sin(t)*e2; X=deform(D,P); q=X[BNP_ON&(np.abs(X[:,2])<20)]; y-=float(bbl_near(q,np.array([BNP_X,y,0]),np.array([0,0,1.]),BNP_R).min())
        _BNP['low']=(np.array([BNP_X,y,0]),p)
    return _BNP['low']
def bnp_straight(x):      # how high the bar is with his arms straight and the bar this far along
    k=('st',round(x,3))
    if k not in _BNP:
        D,P=bnp_body(); L=long_arm(P,'.R')-BNP_LONG; y=bnp_y()+66.
        for _ in range(6): D,P=bnp_body(); P=bnp_hands(D,P,(x,y,0),bnp_pole(1.)); w=P[IDX['wrist.R']]-P[IDX['upperarm01.R']]; y+=np.sqrt(L*L-w[0]**2-w[2]**2)-w[1]
        _BNP[k]=y
    return _BNP[k]
def bnp_curve(x):      # that, for any x: fitted once
    if 'curve' not in _BNP: q=np.linspace(-32.,4.,7); _BNP['curve']=np.polyfit(q,[bnp_straight(v) for v in q],4)
    return float(np.polyval(_BNP['curve'],x))
BNP_UPPOLE=np.array([.62,-.55,.56])      # which way his elbows point with his arms up
def bnp_pole(u): p=bnp_low()[1] if u<1 else BNP_UPPOLE; return p*(1-u)+BNP_UPPOLE*u
# ---- the rack
BNP_HX=-27.      # the bar in the hooks is over his eyes
BNP_UNDER=6.2      # the hooks hold it this far under where his straight arms would: enough to clear their lips, no more
BNP_GAP=3.6      # the safety arms are this far under the bar when it touches him
BNP_TALL,BNP_ARM=116.,56.      # the uprights' height and the safety arms' length
BNP_TOUCH=RCK_OUT-RCK_TUBE-.8-BBL_SHAFT      # from its place in the hooks back to where it touches the uprights
def bnp_heights(): return bnp_curve(BNP_HX)-BNP_UNDER-FL,bnp_low()[0][1]-BBL_SHAFT-BNP_GAP-FL
def bnp_rack(hook=None,arm=None): h,a=bnp_heights(); return rck_at(BNP_HX,h if hook is None else hook,a if arm is None else arm or None,d=1,tall=BNP_TALL,reach=BNP_ARM)
def bnp_hung(): return np.array([BNP_HX,FL+bnp_heights()[0],0.])
def bnp_kit(D,c,hook=None,arm=None):
    pr=[] if c is None else [bbl_bar(c,(0,0,1.),BNP_R)]; D['bnpc']=bnp_hung() if c is None else np.array(c,float); r=bnp_rack(hook,arm); D['bnprk']=np.array([r[2],r[3] or bnp_heights()[1]]); return pr+[r,bnp_bench()]
# ---- the moves
BNP_BOW=1.5      # the bar comes back over his shoulders a little sooner than a straight line
def bnp_way(u):      # the bar's middle, from his chest (0) to over his shoulders (1)
    a=bnp_low()[0]; b=np.array([BNP_TOP,bnp_curve(BNP_TOP),0]); return np.array([a[0]+(b[0]-a[0])*(1-(1-u)**BNP_BOW),a[1]+(b[1]-a[1])*u,0])
BNP_OUT=.16      # how much further out his elbows go part way up
BNP_SLIP=-6.      # with his elbows flared the bar goes up nearer his neck
def bnprep(u,flare=0.):
    D,P=bnp_body(); c=bnp_way(u)+np.array([BNP_SLIP*flare,0,0]); p=unit(unit(bnp_pole(max(0.,(u-.5)*2)**2))+np.array([0,0,BNP_OUT*np.sin(np.pi*u)]))
    if flare: p=unit(p*(1-flare)+unit(np.array([-.10,-.45,1.]))*flare)
    P=bnp_hands(D,P,c,p); return D,P,bnp_kit(D,c)
BNP_LIFT=.40      # how much of the way out is his arms straightening
def bnp_out(u):      # from the hooks (0): straight up out of them, then over his shoulders (1)
    h=bnp_hung(); x=h[0]+(BNP_TOP-h[0])*bnp_e((u-BNP_LIFT*.9)/(1-BNP_LIFT*.9)); return np.array([x,bnp_curve(x)-BNP_UNDER*(1-bnp_e(u/BNP_LIFT)),0])
def bnp_in(u):      # from over his shoulders (0): back until it touches the uprights, then down on to the hooks (1)
    h=bnp_hung(); t=h[0]-BNP_TOUCH; a=bnp_e(u/.58); d=bnp_e((u-.64)/.36); x=BNP_TOP+(t-BNP_TOP)*a; return np.array([x+BNP_TOUCH*d,bnp_curve(x)*(1-d)+h[1]*d,0])
def bnp_up(c,g=1.,blade=1.,D=None,P=None):
    if D is None: D,P=bnp_body()
    return D,bnp_hands(D,P,c,bnp_pole(1.),g=g,blade=blade)
def bnpoff(u): c=bnp_out(u); D,P=bnp_up(c); return D,P,bnp_kit(D,c)
def bnpback(u): c=bnp_in(u); D,P=bnp_up(c); return D,P,bnp_kit(D,c)
BNP_WAIT=np.array([-3.,-15.,0.])      # where his open hands wait, from the bar in the hooks
def bnpgrip(u):      # his open hands go up to the bar (.6) and shut round it (1)
    h=bnp_hung(); r=bnp_e(u/.6); g=bnp_e((u-.6)/.4); D,P=bnp_up(h+BNP_WAIT*(1-r),g); return D,P,bnp_kit(D,h)
def bnphooks(u):      # his arms reach straight up, his hands where the bar would be; the empty hooks come up to just under them
    x=BNP_HX; D,P=bnp_up(np.array([x,bnp_curve(x),0]),0.); h=bnp_heights()[0]; return D,P,bnp_kit(D,None,hook=h-34.*(1-bnp_e(u)),arm=0.)      # arm 0: no safety arms yet
def bnparms(u):      # the bar at his chest; the safety arms come up to just under it
    D,P,_=bnprep(0.); a=bnp_heights()[1]; return D,P,bnp_kit(D,D['bnpc'],arm=a-26.*(1-bnp_e(u)))
# ---- lying down
BNP_SAT=(4.,2.,0.,2.,-4.)      # sat up: how far each part leans back, degrees
BNP_WAITS=((0.,.30),(.03,.22),(.10,.10),(.16,0.),(.20,0.))      # as he lies back: how long each part waits, and how long before the end it is there
BNP_THIGH=(19.,16.6,1.,.26)      # his hand on his thigh: the wrist from the hip joint along the thigh, up from the bone and out, cm; how much the hand points down on to it
def bnp_hand_on(D,P,s):      # sat, a hand resting on his thigh
    sg=1. if s=='.R' else -1.; H,k=P[IDX['upperleg01'+s]],P[IDX['lowerleg01'+s]]; t=unit(k-H); n=unit(np.array([0,1.,0])-t[1]*t); l,h,o,d=BNP_THIGH; w=H+t*l+n*h+np.array([0,0,sg*o])
    P=arm_ik(D,P,s,w,np.array([-.7,-.5,.75*sg]),.2); set_hand(D,s,unit(t-d*n),-n); P=fk(D,P[IDX['root']]); settle(D,P,s); curlset(D,s,8,12,10,6,3); return fk(D,P[IDX['root']])
def bnplie(u):      # sat on the end of the bench, his back to the bar (0); lies back until his eyes are under it, his hands coming up (1)
    a=[p+(q-p)*bnp_e((u-w)/(1-w-v)) for p,q,(w,v) in zip(BNP_SAT,bnp_lie(),BNP_WAITS)]; back=bnp_e((u-.6)/.4); D,P=bnp_body(back,a=a); g=bnp_e((u-.30)/.70); h=bnp_hung()
    if 'sat' not in _BNP:
        D0,P0=bnp_body(0.,a=BNP_SAT)
        for s in('.R','.L'): P0=bnp_hand_on(D0,P0,s)
        D1,P1=bnp_up(h+BNP_WAIT,0.); _BNP['sat']=(D0,D1)
    D0,D1=_BNP['sat']; T,T0,T1=D['spine01'],D0['spine01'],D1['spine01']
    for s in('.R','.L'):
        for b in BBSQ_ARMB: D[b+s]=T@slerp(T0.T@D0[b+s],T1.T@D1[b+s],g)
        for b in(*[f'metacarpal{i}' for i in range(1,5)],*FING): D[b+s]=D['wrist'+s]@slerp(D0['wrist'+s].T@D0[b+s],D1['wrist'+s].T@D1[b+s],g)
        P=fk(D,P[IDX['root']]); settle(D,P,s)
    P=fk(D,P[IDX['root']]); return D,P,bnp_kit(D,h)
BNP_WIDE=.22      # how far up the bar is while his elbows go wrong
def bnpflare(u): return bnprep(BNP_WIDE,bnp_e(u))
def bnpblades(u):      # the bar over his shoulders; his shoulder blades squeezed together
    c=bnp_way(1.); D,P=bnp_up(c,blade=bnp_e(u)); return D,P,bnp_kit(D,c)
BNP_ALL=('bnprep','bnplie','bnpoff','bnpback','bnpgrip','bnphooks','bnparms','bnpflare','bnpblades')
MOVES.update({k:globals()[k] for k in BNP_ALL})
def bnp_spots(D,P):      # places the lesson points at
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; c=np.array(D['bnpc']); h,a=D['bnprk']; r={}; E=[((v-HEADS[IDX['head']])@D['head'].T+P[IDX['head']]).mean(0) for _,v in EY]; e=sum(E)/2; T=bnp_y()
    r.update({'bar':c,'hung':bnp_hung(),'eyes':e,'eyebar':np.array([e[0],c[1],0]),'benchF':np.array([BNP_PAD[1],T-4,0]),'benchS':np.array([BNP_PAD[1]-14,T-4,BNP_PAD[2]]),'benchL':np.array([BNP_PAD[1]-14,T-4,-BNP_PAD[2]]),'barin':c+[0,0,-44.],'meet':c+[-BBL_SHAFT,0,-RCK_Z+RCK_TUBE],'mid':np.array([bnp_low()[0][0],bnp_low()[0][1]-BBL_SHAFT,0]),'low':bnp_low()[0],'over':bnp_way(1.)})
    for s,m,sg in(('.R','R',1.),('.L','L',-1.)):
        S_,E_,W_,F_=(P[IDX[q+s]] for q in('upperarm01','lowerarm01','wrist','foot')); a_=HEADS[IDX['upperarm01'+s]]; up=BNP_HX-RCK_OUT
        r.update({'sho'+m:S_,'elb'+m:E_,'wri'+m:W_,'hand'+m:P[IDX['finger3-1'+s]],'thumb'+m:P[IDX['finger1-2'+s]],'fist'+m:c+[0,0,sg*BNP_Z],'side'+m:S_+np.array([34.,0,0]),'out'+m:S_+np.array([0,0,sg*32.]),'ank'+m:F_,'sole'+m:np.array([F_[0]+8.,FL,F_[2]]),'knee'+m:P[IDX['lowerleg01'+s]],'hip'+m:P[IDX['upperleg01'+s]],
            'hook'+m:np.array([BNP_HX,FL+h-2.,sg*RCK_Z]),'hookgo'+m:np.array([BNP_HX,FL+bnp_heights()[0]-2.,sg*RCK_Z]),'arm'+m:np.array([BNP_X,FL+a,sg*RCK_Z]),'armend'+m:np.array([up+RCK_TUBE+BNP_ARM,FL+a,sg*RCK_Z]),'post'+m:np.array([up,FL+BNP_TALL,sg*RCK_Z]),'plate'+m:c+[0,0,sg*(BBL_IN+6.)],'end'+m:c+[0,0,sg*BBL_LONG/2],'barout'+m:c+[0,0,sg*48.],
            'delt'+m:near(a_+np.array([7.,-1.,sg*2.])),'chest'+m:near(np.array([a_[0]+12.,a_[1]-9.,sg*9.])),'tri'+m:near((a_+HEADS[IDX['lowerarm01'+s]])/2+np.array([-6.,0,0])),'edge'+m:near(a_+np.array([3.,3.,sg*4.]))*[1,1,0]+[0,0,sg*24.],'front'+m:near(a_+np.array([5.,0,0])),'above'+m:np.array([c[0],c[1],S_[2]]),'wide'+m:np.array([BNP_HX,bnp_hung()[1],sg*24.]),'tip'+m:P[IDX['finger1-3'+s]],'reach'+m:np.array([BNP_HX,bnp_curve(BNP_HX),sg*RCK_Z]),'low'+m:np.array([up,FL+32.,sg*RCK_Z]),'pad'+m:np.array([-6.,T-5.,sg*BNP_PAD[2]])})
        t=np.radians(BNP_FEET[2]); q=np.array([F_[0]+6.*np.cos(t),FL,F_[2]+sg*6.*np.sin(t)])
        for i in range(25): g=2*np.pi*i/24; v,w=19.*np.cos(g),9.*np.sin(g); r[f'ring{m}{i}']=q+[v*np.cos(t)-w*np.sin(t),0,sg*(v*np.sin(t)+w*np.cos(t))]
    q=ours(np.array([v.co[:] for v in next(o for o in OBJ if o.name=='right scapula').data.vertices])).mean(0); r.update({'bladeR':q,'bladeL':q*[1,1,-1.]}); return r
