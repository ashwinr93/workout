# cross.py: the cross-body shoulder stretch, a hold. Read at the end of moves.py, after arms.py, whose standing body (ac_body) it uses. Every name of its own starts with xb.
# He faces +x, stood tall. His right arm goes across him and his left hand holds it at the elbow. The right arm is given by how far past straight ahead it has swung toward his other side and how far it slopes (xb_dir); the left hand is fitted to the elbow once (xb_grip) and then carried by the upper arm.
XB_AZ=(44.,62.); XB_EL=(-3.,-3.)      # how far across, and the arm's slope (+ up), degrees: as it is taken hold of, and pulled in
XB_CREASE=58.; XB_PALM=20.      # which way the inside of his elbow faces (0 up, 90 in toward him), and how far his palm is turned down from facing him, degrees
XB_SOFT=36.      # how far that elbow's joint is bent: a relaxed straight arm
XB_COLL=(4.,0.); XB_GIRD=.30      # how far the collarbone swings forward and up, degrees; how much of the arm's movement the shoulder blade follows: little, since it is kept back
XB_VIA=(8.,-42.)      # on its way up the arm passes about here (as XB_AZ, XB_EL): forward first, then across
_XB={}
xb_e=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
xb_flat=lambda v,d:unit(v-(v@d)*d)      # the part of v square to d
def xb_dir(az,el): a,e=np.radians(az),np.radians(el); return np.array([np.cos(a)*np.cos(e),np.sin(e),-np.sin(a)*np.cos(e)])
def xb_ends(az,el):      # the arm across him: which way it points, which way the inside of his elbow faces, and which way his palm
    d=xb_dir(az,el); n=xb_flat(np.array([-np.sin(np.radians(az)),0,-np.cos(np.radians(az))]),d); u=xb_flat(np.array([0,1.,0]),d); q,p=np.radians(XB_CREASE),np.radians(XB_PALM); return d,np.cos(q)*u+np.sin(q)*n,np.cos(p)*n-np.sin(p)*u
def xb_hang(D,P):      # both arms hanging, as the squats' empty hands hang, just clear of his thighs: what each arm starts from
    E={k:v.copy() for k,v in D.items()}; return E,su_hang(E,P.copy(),16.2)
def xb_right(D,P,H_,r=1.,az=XB_AZ[1],el=XB_EL[1],coll=XB_COLL,gird=XB_GIRD):      # his right arm, from hanging (r 0) to across him (1)
    s='.R'; E,Q=H_; S_,W0=Q[IDX['upperarm01'+s]],Q[IDX['wrist'+s]]; d0=unit(W0-S_); d1,c1,p1=xb_ends(az,el); m=xb_dir(*XB_VIA); d=unit((1-r)**2*d0+2*r*(1-r)*m*1.1+r*r*d1); c0=np.array([1.,0,-.35]); c=xb_flat((1-r)*c0+r*c1,d); g=.47; t=lambda x:np.cos(np.radians(x))*d+np.sin(np.radians(x))*c; k=xb_e(r)
    P=arm_set(D,P,s,t(-XB_SOFT*g),t(XB_SOFT*(1-g)),.25+(gird-.25)*k); T=D['spine01']; M=rx(-coll[1]*k)@ry(coll[0]*k)
    for b in('clavicle','shoulder01'): D[b+s]=M@D[b+s]
    h=HAND[s]; B_=lambda hd,pn:basis(hd,pn)@basis(h['hd'],h['pn']).T; F_=lambda d,c:np.stack([d,c,np.cross(d,c)],1); a0=xb_flat(c0,d0); R0=F_(d0,a0).T@E['wrist'+s]; t1=lambda x:np.cos(np.radians(x))*d1+np.sin(np.radians(x))*c1; R1=F_(d1,c1).T@B_(t1(XB_SOFT*(1-g)-5.),p1); W_=F_(d,c)@slerp(R0,R1,k); O_=easy_hand(s,.5,1.3)
    for n in SUHA: D[n+s]=W_@slerp(E['wrist'+s].T@E[n+s],O_[n],k)
    P=fk(D,P[IDX['root']]); settle(D,P,s); return fk(D,P[IDX['root']])
# ---- the hand that holds
XB_ON=dict(tilt=38.,along=-1.,up=-1.,thumb=(38.,8.,14.))      # his left hand on the elbow: how far its fingers lean from straight up toward his right shoulder; where the palm lies along the arm from the elbow joint (+ toward the wrist) and above it, cm; the thumb: out from the hand, toward the palm, and bent, degrees
XB_FORE=unit(np.array([.5,.25,.83])); XB_WRIST=55.      # about how that forearm points, and how far the wrist may bend from it before the search minds
XB_SHUT=1.2      # how far its fingers' spread is closed
def xb_axes(P):      # the elbow's own directions: along the upper arm, up from it, and in toward him
    a=unit(P[IDX['lowerarm01.R']]-P[IDX['upperarm01.R']]); b=unit(P[IDX['wrist.R']]-P[IDX['lowerarm01.R']]); d=unit(a+b); u=xb_flat(np.array([0,1.,0]),d); n=np.cross(u,d); return d,u,n*np.sign(-n[0])
def xb_near(T,Y):      # how far each point is outside a surface, cm (less than 0: in it)
    r=[]
    for y in Y:
        c,n,_,d=T.find_nearest(Vector(y)); h=(y-np.array(c))@np.array(n); r.append(-d if h<-.7*d else d)      # straight in behind it; past the edge of a cut piece isn't in it
    return np.array(r)
XB_ARM=('upperarm','lowerarm')
def xb_seg(s):      # which skin points belong to each of the three lengths of each finger
    F=su_skin(s); own=F['W'].argmax(1); L=F['L']; return {i:[F['v'][(own==j)&(L[:,0]>lo)&(L[:,0]<=hi)] for lo,hi in((lambda k,e:((k+1.,k+(e-k)*SU_BONES[0]),(k+(e-k)*SU_BONES[0],k+(e-k)*SU_BONES[1]),(k+(e-k)*SU_BONES[1],99.)))(F['f'][i]['k'][0],F['f'][i]['tip']))] for j,i in enumerate(range(2,6))}
def xb_grip():      # his left hand laid round the elbow, worked out once in the hold: the palm brought in until it touches, then each finger bent until it lies along the arm. Each bone's turn and the wrist's place, as the upper arm sees them
    if 'grip' in _XB: return _XB['grip']
    s='.L'; D,P=ac_body(0.,0.); H_=xb_hang(D,P); P=xb_right(D,P,H_); X=skin(D,P); X=deform_xb(D,P); big=np.argmax(WB,1); ra=np.isin(big,[i for n,i in IDX.items() if n.startswith(XB_ARM) and n.endswith('.R')]); T=BVHTree.FromPolygons([tuple(x) for x in X],[f for f in quadsB.tolist() if ra[f].all()]); q=XB_ON; d,u,n=xb_axes(P); el=P[IDX['lowerarm01.R']]; H=HAND[s]; w=IDX['wrist'+s]; ax=np.cross(H['hd'],H['pn'])
    t=np.radians(q['tilt']); mc=[np.isin(big,[IDX[f'metacarpal{i}{s}']]) for i in range(1,5)]; pal=np.isin(big,[IDX[f'metacarpal{i}{s}'] for i in range(1,5)]); roots=[np.isin(big,[IDX[f'finger{i}-{k}{s}'] for k in(1,2)]) for i in range(2,6)]; Q={k:EYE3.copy() for k in KEEP}
    def face(a,b):      # the palm turned a about the arm and b about straight up, and brought in until it touches: how near its four long bones then lie, on the palm's side
        pn=about(u,b)@about(d,a)@n; hd=xb_flat(np.cos(t)*u-np.sin(t)*d,pn); W_=basis(hd,pn)@basis(H['hd'],H['pn']).T
        for m in('wrist','metacarpal1','metacarpal2','metacarpal3','metacarpal4'): Q[m+s]=W_
        P_=fk(Q,np.zeros(3)); Y=skin(Q,P_)-P_[w]+el+d*q['along']+u*q['up']-W_@H['hd']*H['len']*.72; x=halve(0.,16.,12,lambda x:xb_near(T,Y[pal]-pn*x).min()>-.15); g=[np.sort(xb_near(T,Y[m]-pn*x))[:6].mean() for m in mc]; f1=[xb_near(T,Y[m]-pn*x).min() for m in roots]; return sum(g)+3*sum(max(0.,-.2-v) for v in f1)+.05*max(0.,np.degrees(np.arccos(hd@XB_FORE))-XB_WRIST),a,b,W_,pn
    _,fa,fb,W_,pn=min((face(a,b) for a in range(-24,17,8) for b in range(-72,25,8)),key=lambda v:v[0]+.004*(abs(v[1])+abs(v[2])))
    for m in('wrist','metacarpal1','metacarpal2','metacarpal3','metacarpal4'): Q[m+s]=W_
    f=su_spread(s); tr=lambda x:min((about(H['pn'],x),about(H['pn'],-x)),key=lambda m:abs(np.degrees(np.arctan2((m@H['hd'])@ax,(m@H['hd'])@H['hd']))+x)); b={i:np.array([20.,36.,22.]) for i in range(2,6)}
    def bend(i):
        for k,x in enumerate(np.cumsum(b[i])): Q[f'finger{i}-{k+1}{s}']=W_@about(ax,x)@tr(XB_SHUT*f[i])
    for i in b: bend(i)
    hdr=H['hd']; pnr=H['pn']; o=HEADS[IDX['finger2-1'+s]]-HEADS[IDX['finger5-1'+s]]; o=xb_flat(xb_flat(o,hdr),pnr); jb=[HEADS[IDX[f'finger1-{k}'+s]] for k in(1,2,3)]; out,ins,tb=q['thumb']
    def thumb(ins):
        for k,m in((1,.5),(2,1.),(3,1.)):
            a,p=np.radians(out*(1. if k==1 else .85)),np.radians(ins*m+(tb if k==3 else 0.)); v=unit(jb[min(k,2)]-jb[min(k,2)-1]); Q[f'finger1-{k}{s}']=W_@aim(EYE3,v,(hdr*np.cos(a)+o*np.sin(a))*np.cos(p)+pnr*np.sin(p))
    thumb(ins); seg=xb_seg(s)
    base=el+d*q['along']+u*q['up']-W_@H['hd']*H['len']*.72
    def hand_(wr): P_=fk(Q,np.zeros(3)); Y=su_fingers(Q,P_,skin(Q,P_)); return Y-P_[w]+wr
    Y=hand_(base); near=lambda x:xb_near(T,Y[pal]-pn*x).min(); x=halve(0.,16.,14,lambda x:near(x)>-.15); wr=base-pn*x
    log={'palm turned':(fa,fb)}
    m0=np.array([20.,36.,22.]); off={i:np.zeros(3) for i in b}      # all four bend together first, then each a little more or less, so they stay side by side
    def tot(w): [b.__setitem__(i,np.maximum(m0+off[i],[-8.,4.,4.])) or bend(i) for i in b]; Y=hand_(wr); g={i:np.array([np.sort(xb_near(T,Y[v]))[:3].mean() for v in seg[i]]) for i in b}; return sum(np.abs(v).sum()+6*np.maximum(0,-.25-v).sum() for v in g.values())+w*sum(np.abs(v).sum() for v in off.values())+.05*max(0.,m0[2]-m0[1]),g
    c=tot(.015)
    for step in(16.,8.,8.,8.,8.,4.,4.,2.):
        for who in([m0],[m0,*off.values()])[step<16]:
            for k in range(3):
                for e in(step,-step):
                    o_=who[k]; who[k]+=e; v=tot(.015)
                    if v[0]<c[0]-1e-6: c=v
                    else: who[k]=o_
    c=tot(.015); log.update({i:(b[i].round().tolist(),c[1][i].round(1).tolist()) for i in b})
    th=np.isin(big,[IDX[f'finger1-{k}{s}'] for k in(2,3)]); best=None
    for y in range(-20,61,5):
        thumb(y); g=xb_near(T,hand_(wr)[th]).min(); v=abs(g)+4*max(0,-.2-g)
        if best is None or v<best[0]: best=(v,y,round(float(g),2))
    thumb(best[1]); log['thumb']=best[1:]; print('LOG cross: hand on the elbow',log); U=D['upperarm02.R'].T; _XB['grip']=({k:U@Q[k+s] for k in SUHA},U@(wr-el)); return _XB['grip']
XB_ELB=(.2,-.75,-.7)      # where his left elbow points while he holds
def xb_left(D,P,H_,t=1.):      # his left arm, from hanging (t 0) to holding the elbow (1): it goes forward off his thigh first, clear of his hip and belly, comes up in front of the other arm, open, and closes on it
    s='.L'; E,Q=H_; G_,wo=xb_grip(); U=D['upperarm02.R']; w1=P[IDX['lowerarm01.R']]+U@wo; w0=Q[IDX['wrist'+s]]; p0=Q[IDX['lowerarm01'+s]]-(Q[IDX['upperarm01'+s]]+w0)/2; d,u,n=xb_axes(P); W1=U@G_['wrist']; W0=E['wrist'+s]; k=xb_e(t/.9); off=-n*7.-u*2.; m=w1+off
    x=xb_e(t/.8); c1,c2=w0+[22.,4.,-10.],m+[8.,-16.,-3.]; wr=(1-x)**3*w0+3*x*(1-x)**2*c1+3*x*x*(1-x)*c2+x**3*m; y=xb_e((t-.6)/.4); wr=wr+(w1-m)*y; pole=unit(unit(p0)*(1-k)+unit(np.array(XB_ELB))*k); P=arm_ik(D,P,s,wr,pole,.22); W_=slerp(W0,W1,xb_e(t/.8)); O_=easy_hand(s,.35,1.); z=xb_e((t-.62)/.38); a=xb_e(t/.5)
    for b in SUHA: D[b+s]=W_@slerp(slerp(W0.T@E[b+s],O_[b],a),G_['wrist'].T@G_[b],z)
    P=fk(D,P[IDX['root']]); settle(D,P,s); return fk(D,P[IDX['root']])
def xb_at(r=1.,t=1.,pull=1.,breath=0.,bow=0.,**k):      # r: his right arm, hanging to across; t: his left, hanging to holding; pull: how far it is pulled in
    D,P=ac_body(breath,0.)
    if bow:
        for n,a in zip(('spine02','spine01','neck01','neck02','neck03','head'),np.cumsum(XB_ROLL[3])): D[n]=rz(-a*bow)@D[n]
        P=fk(D,P[IDX['root']])
    H_=xb_hang(D,P); mix=lambda q:q[0]+(q[1]-q[0])*pull; P=xb_right(D,P,H_,r,mix(XB_AZ),mix(XB_EL),**k); P=xb_left(D,P,H_,t); D['xb']=np.ones(1); return D,P,[]
def xbraise(u): return xb_at(u,0.,0.)      # arms by his sides (0), one brought straight across his chest (1)
def xbtake(u): return xb_at(1.,u,0.)      # his other hand comes up to its elbow and holds it
def xbpull(u): return xb_at(1.,1.,xb_e(u))      # and gently pulls it in
def xbinto(u): return xb_at(xb_e(u/.5),min(1.,max(0.,(u-.42)/.42)),xb_e((u-.78)/.22))      # all of it in one go, from arms by his sides (0) to held and pulled in (1): the lesson's opening
XB_EASE=2.6      # each breath in lets the arm out this much, degrees; each breath out eases it back in
def xbhold(u):      # the hold: breath out (0) to breath in (1)
    D,P,q=xb_at(1.,1.,1.-XB_EASE*u/(XB_AZ[1]-XB_AZ[0]),u); D['breath']=np.array(.7*u); return D,P,q
XB_ROLL=(38.,13.,.9,(6.,9.,9.,5.,0.,-10.))      # the mistake at its worst: that collarbone forward and up, the shoulder blade's share, degrees; and how far his upper back rounds after it, joint by joint from spine02 to the head
def xb_mix(a,b,u): return tuple(p+(q-p)*u for p,q in zip(a,b))
def xbroll(u):      # held, the shoulder kept back (0); let roll forward (1)
    k=xb_e(u); return xb_at(1.,1.,1.,bow=k,coll=xb_mix(XB_COLL,XB_ROLL[:2],k),gird=XB_GIRD+(XB_ROLL[2]-XB_GIRD)*k)
XB_UP=24.      # that shoulder let up toward his ear, degrees
def xbshrug(u): return xb_at(1.,1.,1.,coll=(XB_COLL[0],XB_UP*(1-xb_e(u))))      # the shoulder up by his ear (0), drawn down away from it (1)
XB_TENSE=9.      # his collarbones before he lets his shoulders go, degrees up
def xbstand(u):      # stood, arms by his sides, his shoulders a little tense (0) and let go (1): where xbraise starts
    D,P=ac_body(0.,0.); H_=xb_hang(D,P); P=xb_right(D,P,H_,0.); P=xb_left(D,P,H_,0.); k=XB_TENSE*(1-xb_e(u))
    if k>.01:
        for s,sg in(('.R',-1.),('.L',1.)):
            for b in('clavicle','shoulder01'): D[b+s]=rx(sg*k)@D[b+s]
        P=fk(D,P[IDX['root']])
    D['xb']=np.ones(1); return D,P,[]
MOVES.update(xbstand=xbstand,xbraise=xbraise,xbtake=xbtake,xbpull=xbpull,xbinto=xbinto,xbhold=xbhold,xbroll=xbroll,xbshrug=xbshrug)
XB_PIT=(4.,-9.,-1.,15.,50)      # under the arm that is across, his skin is drawn smooth: from that shoulder joint at rest (forward, up, out, cm), how far round it, how many times
_xb_df=deform
def deform_xb(D,P):
    X=su_fingers(D,P,_xb_df(D,P)); f,u,o,r,n=XB_PIT
    if 'pit' not in _XB: q=np.clip(1.5-1.5*np.linalg.norm(RESTB-HEADS[IDX['upperarm01.R']]-[f,u,o],axis=1)/r,0,1); _XB['pit']=(q*q*(3-2*q))[:,None]
    a=unit(P[IDX['lowerarm01.R']]-P[IDX['upperarm01.R']]); q=_XB['pit']*xb_e((a[1]+.8)/.6)
    for _ in range(n): X=X+.6*q*(nbr(X)-X)
    return X
def deform(D,P): return deform_xb(D,P) if 'xb' in D else _xb_df(D,P)
def xb_spots(D,P):      # places the marks need, on his skin: the top, the back and the front of the shoulder that is stretched, his ear and the root of his neck above it, the outside of that elbow, the back of the hand that holds it, the crossing arm's two ends, his heels, and from in front of that elbow in toward his chest, the way of the pull
    X=POSED['X']; big=np.argmax(WB,1); j=HEADS[IDX['upperarm01.R']]; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; r={'xbTop':near(j+[-1.,7.,1.]),'xbRear':near(j+[-7.,-1.,2.]),'xbLongA':near(j+[-9.,-3.,-8.]),'xbLongB':near(j+[0.,-10.,9.]),'xbTopL':near(HEADS[IDX['upperarm01.L']]+[-1.,7.,-1.]),'xbFront':near(j+[7.,0.,2.]),'xbSide':near(j+[0.,0.,9.]),'xbNeck':near(np.array([j[0],j[1]+9.,7.])),'xbSho':P[IDX['upperarm01.R']],'xbWr':P[IDX['wrist.R']],'xbTip':P[IDX['finger3-3.R']],'xbChin':P[IDX['head']]+D['head']@np.array([10.,1.,0.]),'xbEar':P[IDX['head']]+D['head']@np.array([1.,5.,8.]),'xbHead':P[IDX['head']]+D['head']@np.array([1.,12.,0.])}
    d,u,n=xb_axes(P); e=P[IDX['lowerarm01.R']]; r.update({'xbElb':e+[6.,-1.,0],'xbElb0':e+[21.,-1.,0],'xbElbU':e+u*6.,'xbHold':(P[IDX['wrist.L']]+P[IDX['finger3-1.L']])/2-n*2.,'xbArmA':P[IDX['upperarm01.R']]+u*7.,'xbArmB':P[IDX['wrist.R']]+u*6.}); return {k:np.asarray(v,float) for k,v in r.items()}
