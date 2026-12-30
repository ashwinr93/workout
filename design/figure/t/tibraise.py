# tibraise.py: tibialis raises, his bottom against a wall. Read at the end of moves.py, after split.py (plant), pushup.py (his trunk, the toes that bend), birddog.py (an arm to a place) and calf.py (the wall's stuff). Every name of its own starts with tb.
# He faces +x and the wall is behind him. Both ankles stand at x=0 with the feet flat; the wall's face is TB_FAR behind them. One number, how far the toes are up, moves the feet; everything else stays where it is.
TB_FAR=38.      # his ankles from the wall, cm: his heels are then about 32 off it, a step
TB_NEAR=27.      # the same after he has stepped nearer it, which is easier
TB_WIDE=10.      # each ankle from the middle, cm: hip-width
TB_OUT=6.      # toes out, degrees
TB_UP=30.      # how far his soles tip up at the top, degrees
TB_TOES=18.      # and how much further his toes themselves lift, degrees
TB_KNEE=4.      # how far his knees are bent with his feet flat: straight, not locked, degrees
TB_RISE=1.1      # how much his hips give upward at the top, cm; the rest of what the tipping foot takes comes from his knees
TB_GIVE=(.7,.2)      # how far his bottom gives against the wall, and his heels on the floor, cm
TB_TALL=(6.,8.,10.,6.,3.)      # how far pelvis, lower back, chest, neck and head lean forward: stood against the wall, degrees
TB_HINGE=(33.,40.,46.,44.,40.)      # and hinged, his hands on his thighs
TB_Q=.63      # the middle of each palm along the thigh, from the hip joint to the knee joint
TB_ELB=(-.55,-.15,.85)      # which way his elbows point: back and out
TB_GIRD=(.3,.25)      # how much of the arm's movement his shoulder blade and his collarbone follow
_TB={}
tb_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
tb_mix=lambda a,b,u:tuple(p+(q-p)*u for p,q in zip(a,b))
GRP['tbshin']=['tibA','extDig']      # the front of the shin: the muscle that pulls the foot up, and the toes' two beside it
# ---- the wall behind him: ('tbwall', where its face is along x, from z, to z, how high), of calf.py's stuff
TB_THICK=220.      # deep enough that, seen along its face, it fills the picture behind him, cm
_tb_mk=make
def make(props,iron,chrome,pad):
    out=_tb_mk([p for p in props if p[0]!='tbwall'],iron,chrome,pad)
    for p in props:
        if p[0]=='tbwall':
            _,x,z0,z1,h=p; q=box((x-TB_THICK,FL,z0),(x,FL+h,z1),wc_wallmat(),.4)+box((x-1,FL,z0),(x+1.4,FL+9,z1),wc_wallmat(),.5)
            for o in q: o.visible_shadow=False
            out+=q
    return out
TB_KIT=('tbwall',-TB_FAR,-130.,1500.,265.)
# ---- his feet: the heels stay where they are on the floor, and roll there without slipping as the toes come up
def tb_foot(D,s,up):      # the foot tipped back on its heel, and its toes a little further
    sg=1. if s=='.R' else -1.; F=rz(up)@ry(-sg*(TB_OUT-SS_AXIS))@EYE3; D['foot'+s]=F; a,b=IU_MTP[s]; ax=unit(F@((a-b) if s=='.L' else (b-a))); t=TB_TOES*up/TB_UP; D['toes'+s]=np.vstack([about(ax,t)@F,(a+b)/2,ax,[t,0,0]])
def tb_ankle(up):      # where the ankle joint has gone, along x and up off the floor: worked out once from his heel's own skin
    if 'roll' not in _TB:
        m=np.where(WB[:,IDX['foot.R']]>.9)[0]; q=np.linspace(0,TB_UP+8.,73); V=(RESTB[m]-HEADS[IDX['foot.R']])@ry(-(TB_OUT-SS_AXIS)).T; x,r=0.,[]
        for i,a in enumerate(q):
            Y=V@rz(a).T; back=V[:,0]<V[:,0].min()+7.; Yb=Y[back]; k=Yb[:,1]<Yb[:,1].min()+.35; c=Yb[k][:,0].mean() if i else 0.; h=-Yb[:,1].min()-TB_GIVE[1]
            if i: x-=np.radians(q[1])*h
            r.append((x,h))
        r=np.array(r); _TB['roll']=(q,r); print('LOG tib raise: the ankle goes back and up as the toes lift',{int(a):r[i].round(2).tolist() for i,a in enumerate(q) if i%12==0})
    q,r=_TB['roll']; return np.array([np.interp(up,q,r[:,0]),np.interp(up,q,r[:,1])])
# ---- his body
def tb_trunk(l): return iu_trunk(l[2],l[0],l[1],l[3]+IU_NECK[0],l[4]+IU_NECK[1])
def tb_legs(D,P,x,up):      # both feet to where they stand; x and up: each foot's own
    for s,sg in(('.R',1.),('.L',-1.)):
        a=tb_ankle(up[s][0]); plant(D,P,s,np.array([x[s]+a[0],FL+a[1]+up[s][1],sg*TB_WIDE]),TB_OUT); tb_foot(D,s,up[s][0]); P=fk(D,P[IDX['root']])
    return P
def tb_hips(D,P,x): return fk(D,P[IDX['root']]+np.array([x[0],x[1],0.])-ss_mid(P,'upperleg01')*[1,1,0])
TB_SEAT=('root','pelvis.L','pelvis.R','spine05','upperleg01.L','upperleg01.R')
def tb_high(hx,ax,knee):      # how high his hip joints are over the floor when they are hx along x, the ankle ax, and the knee is bent this much
    a,b=SEG['.R'],SEG2['.R']; l=np.sqrt(a*a+b*b+2*a*b*np.cos(np.radians(knee))); z=abs(HEADS[IDX['upperleg01.R']][2])-TB_WIDE; return tb_ankle(0.)[1]+np.sqrt(l*l-(hx-ax)**2-z*z)
def tb_seat(l,ax):      # how far in front of the wall his hip joints are when his bottom rests on it, for this trunk
    k=('seat',tuple(np.round(l,2)),round(ax,2))
    if k not in _TB:
        d=13.
        for _ in range(4): D=tb_trunk(l); P=tb_hips(D,fk(D,np.zeros(3)),(d,FL+tb_high(d,ax,TB_KNEE))); P=tb_legs(D,P,{s:ax for s in('.R','.L')},{s:(0.,0.) for s in('.R','.L')}); D['tb']=np.ones(1); d-=low_x(deform(D,P))+TB_GIVE[0]
        _TB[k]=d
    return _TB[k]
def low_x(X): return float(X[np.isin(np.argmax(WB,1),[IDX[b] for b in TB_SEAT])][:,0].min())
def tb_lean(u):      # his trunk on the way from stood against the wall (0) to hinged (1), and his hip joints from the wall: read off a curve, so it never shakes
    if 'way' not in _TB:
        q=np.linspace(0,1,9); _TB['way']=np.polyfit(q,[tb_seat(tb_mix(TB_TALL,TB_HINGE,x),TB_FAR) for x in q],5); print('LOG tib raise: hip joints from the wall, stood to hinged',np.polyval(_TB['way'],q).round(2).tolist())
    return tb_mix(TB_TALL,TB_HINGE,u),float(np.polyval(_TB['way'],u))
def tb_body(u=1.,up=0.,far=None,lift=None,off=(0.,0.),l=None):      # u: how far he has hinged; up: how far the toes are up, 0 to 1; far: each ankle from the wall; off: his hips off the wall and up. Without his arms
    far={s:TB_FAR for s in('.R','.L')} if far is None else far; lift={s:0. for s in far} if lift is None else lift; t,d=tb_lean(u); D=tb_trunk(t if l is None else l); w=(far['.R']+far['.L'])/2; h=tb_high(d,w,TB_KNEE)+TB_RISE*up
    P=tb_hips(D,fk(D,np.zeros(3)),(d-TB_FAR+off[0],FL+h+off[1])); P=tb_legs(D,P,{s:far[s]-TB_FAR for s in far},{s:(TB_UP*up,lift[s]) for s in far}); D['tb']=np.ones(1); return D,P
# ---- his hands, flat on his thighs just above the knees: fitted to the leg once, the way the couch stretch's are, and then carried by it
TB_PALM={'.R':(-.5,.1),'.L':(.5,-.1)}      # how far each palm is across the thigh from its middle (+ his right), cm, and which way the fingers turn
def tb_thigh(P,s): h,k=P[IDX['upperleg01'+s]],P[IDX['lowerleg01'+s]]; t=unit(k-h); up=unit(np.cross([0,0,1.],t)); return h,k,np.stack([t,up,np.cross(t,up)],1)
def tb_laid(s):      # each bone of the hand and the wrist's place, in the thigh's own frame
    if ('hand',s) in _TB: return _TB['hand',s]
    D,P=tb_body(); h,k,T_=tb_thigh(P,s); t,up,z_=T_.T; z,yw=TB_PALM[s]; X=deform(D,P); big=np.argmax(WB,1); legv=np.isin(big,[IDX[n+s] for n in('upperleg01','upperleg02','lowerleg01','lowerleg02')]); bvh=BVHTree.FromPolygons([tuple(x) for x in X],[f for f in quadsB.tolist() if legv[f].all()])
    Q={k_:v.copy() for k_,v in D.items()}; H=HAND[s]; own=WB[:,[i for n,i in IDX.items() if n.endswith(s) and n.startswith(('wrist','meta','finger'))]].sum(1)>.6; w=IDX['wrist'+s]; ax=np.cross(H['hd'],H['pn'])
    def gap(wr,*b):      # how far clear of the leg each point of these bones' skin is
        P_=fk(Q,np.zeros(3)); m=own&np.isin(big,[IDX[n+s] for n in b]); Y=skin(Q,P_,RESTB[m],WB[m])-P_[w]+wr; r=[]
        for y in Y: c,n,_,d=bvh.find_nearest(Vector(y)); r.append(d*np.sign((y-np.array(c))@np.array(n) or 1.))
        return np.array(r)
    m_=[f'metacarpal{i}' for i in range(1,5)]; ro=[f'finger{i}-1' for i in range(2,6)]; c=h+TB_Q*(k-h)+z_*z; best=None
    E_=bd_long(s)
    def bend(W_,c,th):      # his long hand, its fingers together, each bent a little more
        for i,q in c.items():
            for k_ in(1,2,3): Q[f'finger{i}-{k_}{s}']=W_@about(ax,sum(q[:k_]))@E_[f'finger{i}-{k_}']
        for j in(1,2,3): Q[f'finger1-{j}{s}']=W_@about(ax,th*j/2)@E_[f'finger1-{j}']
    def lay(roll,tip): n=about(t,roll)@up; d=unit(t+z_*yw); d=unit(d-(d@n)*n); d=about(np.cross(n,d),tip)@d; n=unit(n-(n@d)*d); Q.update({k_:v.copy() for k_,v in D.items()}); set_hand(Q,s,d,-n); W=Q['wrist'+s]; bend(W,{i:(6,8,4) for i in(2,3,4,5)},0); b=c-W@(H['hd']*H['len']*.75); return W,b+up*come_down(lambda x:gap(b+up*x,*m_,'wrist').min()<-.5,16.)
    for roll in range(-18,19,6):
        for tip in range(-6,31,6):
            W,wr=lay(roll,tip); e=[gap(wr,b).min() for b in m_+ro]; bend(W,{i:(-6,2,0) for i in(2,3,4)},0); deep=[gap(wr,f'finger{i}-2',f'finger{i}-3').min() for i in(2,3,4)]; v=2*sum(max(0,.3-x) for x in deep)+sum(abs(x+.2)**1.5 for x in e)+3*max(0,-.6-min(e))+.02*abs(roll)+.03*abs(tip)
            if best is None or v<best[0]: best=(v,roll,tip)
    tilt_=best[1:]; W_,wr=lay(*tilt_); F=su_skin(s); fin=F['W'].argmax(1); parts={i:[F['v'][(fin==j)&(F['L'][:,0]>a)&(F['L'][:,0]<=b)] for a,b in(lambda k,e:((k+2.2,k+(e-k)*SU_BONES[0]),(k+(e-k)*SU_BONES[0],k+(e-k)*SU_BONES[1]),(k+(e-k)*SU_BONES[1],99.)))(F['f'][i]['k'][0],F['f'][i]['tip'])] for j,i in enumerate(range(2,6))}; mine=np.where(own)[0]
    def touch(c):      # with his fingers' own skin (su_fingers): how far each of a finger's three parts is from the leg, for all four at once
        bend(W_,c,0); P_=fk(Q,np.zeros(3)); Y=np.zeros_like(RESTB); Y[mine]=skin(Q,P_,RESTB[mine],WB[mine]); Y=su_fingers(Q,P_,Y)-P_[w]+wr; r={}
        for i in c:
            g=np.array([min(d*np.sign((y-np.array(c_))@np.array(n) or 1.) for y in Y[q] for c_,n,_,d in[bvh.find_nearest(Vector(y))]) for q in parts[i]]); a=np.array(c[i])
            r[i]=(np.abs(g+.15).sum()+6*np.maximum(0,-.5-g).sum()+.02*np.abs(a-[4,14,8]).sum()+.3*(max(0,a[0]-12)+max(0,-10-a[0])+max(0,-a[1])+max(0,-a[2])),g.round(1).tolist())
        return r
    said={i:(4,12,6) for i in range(2,6)}; now=touch(said)
    for step in(9,9,5,5,3,2):      # each finger bent, joint by joint, until its whole length lies along the leg
        for k_ in range(3):
            for way in(1,-1):
                c={i:tuple(a+(way*step if n==k_ else 0) for n,a in enumerate(q)) for i,q in said.items()}
                for i,r in touch(c).items():
                    if r[0]<now[i][0]-1e-6: said[i]=c[i]; now[i]=r
    bend(W_,said,0); said={i:(q,now[i][1]) for i,q in said.items()}; best=None
    for x in range(-12,13,4):
        bend(W_,{},x); e=gap(wr,'finger1-2','finger1-3'); v=abs(e.min()+.15)+4*max(0,-.45-e.min())
        if best is None or v<best[0]: best=(v,x)
    bend(W_,{},best[1])
    tip_=float(max((fk(Q,np.zeros(3))[IDX[f'finger3-3{s}']]-fk(Q,np.zeros(3))[w]+wr-k)@t for _ in(0,))); print('LOG tib raise: hand on the thigh',s,'tipped',tilt_,'palm',round(float(gap(wr,*m_).min()),2),said,'thumb',best[1],'palm\'s joints',[round(float(gap(wr,b).min()),1) for b in m_+ro],'last finger joint from the knee joint, cm',round(tip_,1),'wrist from the shoulder',round(float(np.linalg.norm(wr-P[IDX['upperarm01'+s]])),1),'arm',round(float(long_arm(P,s)),1))
    _TB['hand',s]=({n:T_.T@Q[n+s] for n in SUHA},T_.T@(wr-k)); return _TB['hand',s]
def tb_hands(D,P):
    for s,sg in(('.R',1.),('.L',-1.)):
        G_,wr=tb_laid(s); h,k,T_=tb_thigh(P,s); P=bd_reach_ik(D,P,s,k+T_@wr,np.array(TB_ELB)*[1,1,sg],*TB_GIRD)
        for n,M_ in G_.items(): D[n+s]=T_@M_
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
TB_HAND_UP=(3.,2.,4.)      # how his hands swing clear of him on their way to his thighs: along x, up, and out, cm
def tb_reaching(D,P,u):      # both arms on their way from hanging by his sides (0) to his hands lying on his thighs (1)
    if u>=1: return tb_hands(D,P)
    E_={k:v.copy() for k,v in D.items()}; Q=su_hang(E_,P,12.)
    if u<=0: D.update(E_); return Q
    F_={k:v.copy() for k,v in D.items()}; Q1=tb_hands(F_,P); D.update({k:v.copy() for k,v in E_.items()}); P=Q.copy(); t=tb_ez(u); p=lambda q,s:unit(q[IDX['lowerarm01'+s]]-(q[IDX['upperarm01'+s]]+q[IDX['wrist'+s]])/2)
    for s,sg in(('.R',1.),('.L',-1.)):
        W_=slerp(E_['wrist'+s],F_['wrist'+s],t); h={n:slerp(E_['wrist'+s].T@E_[n+s],F_['wrist'+s].T@F_[n+s],t) for n in SUHA}; w=Q[IDX['wrist'+s]]*(1-t)+Q1[IDX['wrist'+s]]*t+np.array(TB_HAND_UP)*[1,1,sg]*np.sin(np.pi*t)
        for n in SUHA: D[n+s]=W_@h[n]
        Z={k:v.copy() for k,v in E_.items()}; bd_reach_ik(Z,Q,s,Q[IDX['wrist'+s]],p(Q,s),*TB_GIRD); settle(Z,fk(Z,Q[IDX['root']]),s); G={k:v.copy() for k,v in D.items()}; bd_reach_ik(G,P,s,w,p(Q,s)*(1-t)+np.array(TB_ELB)*[1,1,sg]*t,*TB_GIRD); settle(G,fk(G,P[IDX['root']]),s)
        for n in SU_ARMB: D[n+s]=slerp(E_[n+s]@Z[n+s].T,EYE3,t)@G[n+s]      # from just as it hangs to just as it leans on his thigh, so his shoulder never jumps
        P=fk(D,P[IDX['root']])
    return P
TB_FROM=(-1.,4.,(1.5,1.5,1.5,1.,0.))      # stood up, before he leans back: his hip joints along x from his ankles, cm; how far his knees are bent; and his trunk's lean, degrees
TB_SIT=(16.,20.,23.,17.,9.); TB_DIP=12.      # on the way his trunk tips forward and his knees give, or he would fall back, degrees
def tbset(u):      # stood upright a step in front of the wall (0), his bottom back against it (1), arms hanging
    q=tb_ez(u); b=np.sin(np.pi*q)**1.5; l=tuple(x+y*b for x,y in zip(tb_mix(TB_FROM[2],TB_TALL,q),TB_SIT)); x1=tb_lean(0.)[1]-TB_FAR; x=TB_FROM[0]+(x1-TB_FROM[0])*q; kn=TB_FROM[1]+(TB_KNEE-TB_FROM[1])*q+TB_DIP*b
    D=tb_trunk(l); P=tb_hips(D,fk(D,np.zeros(3)),(x,FL+tb_high(x,0.,kn))); P=tb_legs(D,P,{s:0. for s in('.R','.L')},{s:(0.,0.) for s in('.R','.L')}); D['tb']=np.ones(1); return D,su_hang(D,P,12.),[TB_KIT]
def tbhinge(u): D,P=tb_body(tb_ez(u/.85)); return D,tb_reaching(D,P,min(1.,max(0.,(u-.12)/.88))),[TB_KIT]      # bottom on the wall, arms hanging (0); hinged forward, his hands on his thighs (1)
TB_CARRY=3.5      # how high a foot is carried as it steps, cm
def tbstep(u):      # hinged; the near foot steps closer to the wall and then the other, his hips sliding up it a little
    g={'.R':tb_ez((u-.02)/.44),'.L':tb_ez((u-.54)/.44)}; far={s:TB_FAR+(TB_NEAR-TB_FAR)*q for s,q in g.items()}; lift={s:TB_CARRY*np.sin(np.pi*q) for s,q in g.items()}
    d0,d1=tb_seat(TB_HINGE,TB_FAR),tb_seat(TB_HINGE,TB_NEAR); w=(g['.R']+g['.L'])/2; d=tb_lean(1.)[1]+(d1-d0)*w; h=[tb_high(d,far[s],TB_KNEE) for s in far]; e=.35; k=(tb_ez(u/.12))*(1-tb_ez((u-.88)/.12)); y=-e*np.logaddexp(-h[0]/e,-h[1]/e)+e*np.log(2)*(1-k)
    D=tb_trunk(TB_HINGE); P=tb_hips(D,fk(D,np.zeros(3)),(d-TB_FAR,FL+y)); P=tb_legs(D,P,{s:far[s]-TB_FAR for s in far},{s:(0.,lift[s]) for s in far}); D['tb']=np.ones(1); return D,tb_hands(D,P),[TB_KIT]
TB_ROCK=(20.,9.,(-4.,-6.,-8.,-7.,-5.))      # the mistake: how far his hips swing off the wall, cm; how much more his knees bend, and his trunk's lean, degrees
def tbswing(u):      # the toes flung up by rocking his whole body: from the right way's start (0) to hips off the wall and toes in the air (1)
    q=u; l=tuple(a+b*q for a,b in zip(TB_HINGE,TB_ROCK[2])); x=tb_lean(1.)[1]-TB_FAR+TB_ROCK[0]*q; D=tb_trunk(l); P=tb_hips(D,fk(D,np.zeros(3)),(x,FL+tb_high(x,0.,TB_KNEE+TB_ROCK[1]*q))); P=tb_legs(D,P,{s:0. for s in('.R','.L')},{s:(TB_UP*q,0.) for s in('.R','.L')}); D['tb']=np.ones(1); return D,tb_hands(D,P),[TB_KIT]
def tbrise(u): D,P=tb_body(1.,u); return D,tb_hands(D,P),[TB_KIT]      # feet flat (0), toes up (1)
_tb_df=deform
def deform(D,P):
    if 'tb' not in D: return _tb_df(D,P)
    X=su_fingers(D,P,_tb_df(D,P)); m=np.where(WB[:,IDX['foot.R']]+WB[:,IDX['foot.L']]>.3)[0]; d=FL-X[m][:,1]; k=(d>0)&(d<1.5); X[m[k],1]=FL; return X      # his heels' flesh lies flat on the floor
MOVES.update(tbrise=tbrise,tbset=tbset,tbhinge=tbhinge,tbstep=tbstep,tbswing=tbswing)
TB_ALL=('tbrise','tbset','tbhinge','tbstep','tbswing')
# ---- his shins' red: the whole front muscle, in a tongue that thins out toward the ankle, with no scraps by the ankle bone and no straight-cut top; thicker as it shortens, by the others' rule (joints.py's swell_press)
TB_FAT=3.      # how thick that muscle is, cm
TB_CORD=16.      # the part of its length that is tendon, and stays as long as it is, cm
TB_ENDS=(11.,7.,41.,8.)      # the red's lower end in its middle, off the floor, and over how many cm it goes; its top, and the same
TB_ROUND=(5.,6.)      # how much sooner it ends at its sides, below and above, cm: cut straight across, it looked painted on
def tb_red():
    if 'red' not in _TB:
        st=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); lo,a,hi,b=TB_ENDS; h=_H[:,1]; x=mask(['tbshin'],0)>.5; s=np.zeros(NV)
        for sg in(1,-1):      # how far each point is from the red's middle, round the leg: 0 there, 1 at its sides
            k=(SIDE==sg)&(h<48)&(h>8); band=k&(h>24)&(h<36); c=_H[band][:,[0,2]]; c=(c.max(0)+c.min(0))/2; g=np.degrees(np.arctan2((_H[:,2]-c[1])*sg,_H[:,0]-c[0])); m=g[band&x]; p,q=np.percentile(m,[3,97]); s[k]=np.abs((g[k]-(p+q)/2)/((q-p)/2)); print('LOG shin red lies',round(p),'to',round(q),'degrees round the leg from straight ahead')
        s=np.minimum(s,1.3)**2; _TB['red']=dict(whole=st((h-lo-TB_ROUND[0]*s)/a)*st((hi-TB_ROUND[1]*s-h)/b),belly=np.clip(bulk(['tbshin'],0),0,1)*st((h-lo-4)/12)*st((hi-h)/8))
    return _TB['red']
def tb_swell(o,D,P,key):
    def lens(D,P): K_,A_=P[IDX['lowerleg01.R']],P[IDX['foot.R']]; return np.linalg.norm(K_+D['lowerleg01.R']@np.array([3.,-5.,1.5])-(A_+D['foot.R']@np.array([6.,-1.,-2.])))-TB_CORD
    if 'len' not in _TB: q=[lens(*pose('tbrise',x)[:2]) for x in(0.,1.)]; _TB['len']=(q[0]+q[1])/2
    l=lens(D,P)/_TB['len']; r=tb_red(); push=3*(l**-.5-1)*TB_FAT*r['belly']; attr(o,'push',push); print('LOG shin muscle, length against the middle of the rise',round(float(l),3),'thicker by cm',push.min().round(2),push.max().round(2))
    for n in('main','bulk'): v=np.empty(NV,'f4'); q=o.data.attributes[n].data; q.foreach_get('value',v); q.foreach_set('value',(v*r['whole']).astype('f4'))
def tb_spots(D,P):      # places the lesson points at, for each leg (the far one's with an L): under the back of the heel; the floor from the foot of the wall to it; a little beyond the toes, for the way they go; the front of the ankle, the shin and the top of the foot; the front of the knee; the back of the hand; and how far his bottom is off the wall
    r={}
    for s,m,sg in(('.L','',-1.),('.R','L',1.)):      # seen from his other side: .L is the near one
        K_,A_=P[IDX['lowerleg01'+s]],P[IDX['foot'+s]]; F,t,f=D['foot'+s],D['lowerleg01'+s],D['upperleg02'+s]; o=np.radians(SS_AXIS); way=F@np.array([np.cos(o),0,sg*np.sin(o)]); he=A_-way*4.+F@np.array([0,-6.,0]); h=np.array([A_[0]-5.2,FL,A_[2]])
        r.update({'tbheel'+m:h,'tbbase'+m:np.array([-TB_FAR+1.6,FL,A_[2]]),'tbtoe'+m:he+way*32.+F@np.array([0,3.,0]),'tbank'+m:A_+t@np.array([4.,2.,0]),'tbshin'+m:K_+t@np.array([4.,-14.,0]),'tbtop'+m:A_+way*9.+F@np.array([0,-1.,0]),'tbknee'+m:K_+t@np.array([6.5,-1.,0]),'tbhand'+m:P[IDX['finger3-1'+s]]+D['wrist'+s]@(-HAND[s]['pn']*1.5)})
    p=P[IDX['upperleg01.L']]; r['tbbum']=np.array([p[0]-9.,p[1]-1.,p[2]]); r['tbwall']=np.array([-TB_FAR,p[1]-1.,p[2]]); return r
