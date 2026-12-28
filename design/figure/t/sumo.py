# sumo.py: the sumo deadlift with one dumbbell. Read at the end of moves.py. The dumbbell lies across him, flat on the floor between his feet, and both hands close side by side round its handle, palms to him ("take the handle in both hands"; the demo's overhand grip).
# Everything hangs from one number, u: 0 stood tall with it, 1 with it on the floor. The rep goes only to SU_LOW, where it nearly touches; taking it and standing up with it use the last bit too.
SU_ST,SU_TO=31.,26.      # each ankle from the middle, cm (his hip joints are 10.8, his shoulder joints 18); toes turned out, degrees
SU_SR,SU_SL,SU_SH=5.8,33.4,6.2      # the dumbbell: half its height, its length, how thick each head is: its handle is long enough for two hands side by side
SU_LEAN=58.      # how far his chest leans at the floor, degrees
SU_AHEAD=16.5      # how far in front of his ankles the dumbbell goes straight up and down: just clear of his thighs when he stands, over the balls of his feet
SU_LOW=.93      # where a rep turns round: the dumbbell about 5 cm off the floor
SU_OPEN={'spine03':1.5,'spine02':5.,'spine01':9.,'neck01':9.,'neck02':8.,'neck03':7.,'head':6.}      # the chest a little open as he leans, so a straight back looks straight, degrees
_S={}
su_sez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
def su_leg(D,P,s,ankle,toes,cave=0.,heel=0.):      # one leg from the hip, where it is, to an ankle: the knee over the line the toes point along, the kneecap facing the way the knee bends (the box squat's)
    sg=1. if s=='.R' else -1.; H=P[IDX['upperleg01'+s]]; A=np.array(ankle,float); t=np.radians(toes); toe=np.array([np.cos(t),0,sg*np.sin(t)]); n=unit(A-H); l1,l2=SEG[s],SEG2[s]; L=min(np.linalg.norm(A-H),l1+l2-.02); c=(l1*l1+L*L-l2*l2)/(2*l1*L); r=l1*np.sqrt(max(0,1-c*c)); m0=unit(toe-(toe@n)*n); knee=lambda m:H+l1*c*n+r*m; to=lambda a:about(n,a*sg)@m0
    out=lambda a:sg*(knee(to(a))[2]-A[2])-np.tan(t)*(knee(to(a))[0]-A[0]); bend=np.degrees(np.arcsin(min(1,r/l1)))+np.degrees(np.arcsin(min(1,r/l2))); a=halve(-60,80,16,lambda a:out(a)>=0)*su_sez(bend/45); m=to(a)      # nearly straight, there is no telling where a knee points, so there it goes the way the toes do
    k=knee(m); X=lambda y:unit(m-(m@y)*y); y1,y2=unit(H-k),unit(k-A); f1,f2=(np.stack([X(y),y,np.cross(X(y),y)],1) for y in(y1,y2)); fe,ti=f1@A0['fem'+s],f2@A0['tib'+s]; b=unit(head('lowerleg01'+s)-head('upperleg01'+s)); sw=aim(D['root'],D['root']@b,fe@b)
    D['upperleg01'+s]=slerp(sw,fe,.5); D['upperleg02'+s]=fe; D['lowerleg01'+s]=D['lowerleg02'+s]=ti; foot_flat(D,s,toes-17.); D['foot'+s]=rz(-heel)@D['foot'+s]
def su_plant(D,P,s,ankle,toes=SU_TO,heel=0.):      # the same, and the ankle ends exactly there
    to=np.array(ankle,float); a=to.copy()
    for _ in range(3): su_leg(D,P,s,to,toes,0.,heel); to=to+a-fk(D,P[IDX['root']])[IDX['foot'+s]]
def su_trunk(le,sag=0.,back=1.):      # hips and back leaning le degrees as one; sag: shoulders hanging, before he sets them
    R=stand(); turn(R,['pelvis','lumbar','thorax']+ARM('R')+ARM('L'),rz(-le)); turn(R,['neck'],rz(-.80*le)); turn(R,['head'],rz(-.62*le)); D=rotations(R,None); g=le/45
    for b,v in SU_OPEN.items(): D[b]=rz(v*min(1.3,g)*back)@D[b]
    for b,v in LOOSE.items(): D[b]=rz(v*sag)@D[b]
    for s,sg in(('.R',1.),('.L',-1.)):
        for b in('clavicle','shoulder01'): D[b+s]=rz(SU_OPEN['spine01']*min(1.3,g)*back+LOOSE['spine01']*sag)@ry(-sg*(7.-24.*sag))@D[b+s]
    D['sumo']=np.array([SU_TO,SU_TO]); return D
def su_stand(D,hip,st=None,ax=0.):      # hips put there (the middle of the two joints), both feet flat and wide
    P=fk(D,np.zeros(3)); P=fk(D,np.array([hip[0],hip[1],0.])-(P[IDX['upperleg01.R']]+P[IDX['upperleg01.L']])/2*[1,1,0]+P[IDX['root']]*0)
    for s,sg in(('.R',1.),('.L',-1.)): su_plant(D,P,s,(ax,FL+AY,sg*(SU_ST if st is None else st)))
    return fk(D,P[IDX['root']])
SU_GRIPS=(0.,14.,5.4)      # as GRASP: his palm straight over the handle; his forearms come in towards the middle; each hand from the middle
SU_TUCK={2:60.,3:60.,4:45.,5:45.}      # how much further his fingertips curl in, degrees: the grasp alone leaves them standing up behind the handle
def su_grip(s):      # both hands closed on the handle (the bridge's grasp), found once: each bone's turn and the wrist's place in the handle's own frame (down his palm, out from it, across him)
    global BDB,BL,BH,GRASP
    if ('su',s) not in _B:
        was,keep=(BDB,BL,BH,GRASP),{k:_B.pop(k) for k in('.R','.L','close') if k in _B}; BDB,BL,BH,GRASP=SU_SR,SU_SL,SU_SH,SU_GRIPS
        for q in('.R','.L'):
            G_,wr=grasp(q); G_={n:m.copy() for n,m in G_.items()}; W_=G_['wrist']; ax=np.cross(HAND[q]['hd'],HAND[q]['pn'])
            for i in range(2,6): G_[f'finger{i}-3']=W_@about(ax,SU_TUCK[i])@W_.T@G_[f'finger{i}-3']
            _B['su',q]=(G_,wr.copy())
        BDB,BL,BH,GRASP=was; [_B.pop(k,None) for k in('.R','.L','close')]; _B.update(keep)
    return _B['su',s]
def su_open(s,g):      # his hand part-way open (0) to closed (1): each joint opens by its own share; the bones as the wrist sees them
    if ('suop',s) not in _B: Q={'wrist'+s:EYE3}; keep=dict(SU_REST); SU_REST.update(curl={i:(-20,30,15) for i in range(2,6)},shut=1.7); su_rest(Q,s); SU_REST.update(keep); Q.update({f'metacarpal{i}{s}':EYE3 for i in range(1,5)}); _B['suop',s]={n[:-2]:m for n,m in Q.items()}
    G_,O_=su_grip(s)[0],_B['suop',s]; W_=G_['wrist'].T; r={f'metacarpal{i}':EYE3 for i in range(1,5)}
    for i in range(1,6):
        a=b=c=EYE3
        for j in(1,2,3): n=f'finger{i}-{j}'; q=W_@G_[n]; c=c@slerp(a.T@O_[n],b.T@q,g); a,b=O_[n],q; r[n]=c
    return r
def su_frame(a): t=np.radians(a); return np.stack([np.array([np.sin(t),-np.cos(t),0]),np.array([np.cos(t),np.sin(t),0]),np.array([0,0,1.])],1)      # the handle's frame when his forearms lean a degrees forward of hanging
SU_ALEN=lambda s:(lambda l1,l2:np.sqrt(l1*l1+l2*l2+2*l1*l2*np.cos(np.radians(35.))))(*(np.linalg.norm(HEADS[IDX[a+s]]-HEADS[IDX['lowerarm01'+s]]) for a in('upperarm01','wrist')))      # shoulder to wrist with an arm that looks straight: 35 degrees at his joint (measure.py)
def su_reach(D,P,x,le=0.):      # how high the middle of the handle hangs from his long arms when it is x in front of his ankles
    G_,wr=su_grip('.R'); sh=P[IDX['upperarm01.R']]; F_=su_frame(0.); y=None
    for _ in range(4): w=np.array([x,0,0])+F_@wr; d=w-sh; dy=np.sqrt(max(1.,(SU_ALEN('.R')+1.2*(le/58.)**2)**2-d[0]**2-d[2]**2)); y=sh[1]-dy-(F_@wr)[1]; F_=su_frame(np.degrees(np.arctan2(d[0],dy)))
    return y,np.degrees(np.arctan2(d[0],dy))
def su_hold(D,P,c,a,g=1.):      # both hands round the handle whose middle is at c
    F_=su_frame(a)
    for s,sg in(('.R',1.),('.L',-1.)):
        G_,wr=su_grip(s); w=c+F_@wr; W_=F_@G_['wrist']; h=su_open(s,g) if g<1 else None
        for n in['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING: D[n+s]=F_@G_[n] if h is None else W_@h[n] if n in h else W_
        for _ in range(4): arm_to(D,P,s,w,pole=np.array([-1.,0,.45*sg])); P=fk(D,P[IDX['root']])
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
def su_db(c): return('db',c,np.array([0,0,1.]),(0,1.,0),SU_SR,SU_SL,SU_SH)
def su_tip(D,P,c=None,kg=75.,db=16.):      # how far his weight and the dumbbell's together are in front of his ankles, cm (measure.py's shares)
    m=lambda b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2; hip,kn,an_,sh=(m(b) for b in('upperleg01','lowerleg01','foot','upperarm01')); hd=P[IDX['head']]+D['head']@np.array([1.,7.,0]); w=np.array([SU_AHEAD,0,0]) if c is None else c; q=[(.497,(hip+sh)/2),(.081,hd),(.1,(sh+w)/2),(.2,hip+(kn-hip)*.43),(.093,kn+(an_-kn)*.43),(.029,np.array([7.,0,0]))]+([(db/kg,w)] if db else []); return float(sum(s*v[0] for s,v in q)/sum(s for s,_ in q))
SU_OVER=6.5      # where that should be: over the middle of his feet; stood tall his hips stay a little further back, so the dumbbell hangs in front of his thighs
su_over=lambda le:SU_OVER-2.4*(1-su_sez((le-1.5)/20.))
def su_lean_at(u): return 1.5+(SU_LEAN-1.5)*(1-(1-min(1.,u))**1.7)      # he leans first and most of the way, so that from the floor hips and chest rise together
SU_FULL=.996      # stood: how nearly straight his legs are
def su_hip(): return FL+AY+np.sqrt((SU_FULL*(SEG['.R']+SEG2['.R']))**2-(SU_ST-10.8)**2)      # how high his hips are when he stands
def su_body(le,hy,sag=0.,db=16.):      # leaning le, hips at height hy: they go as far back as keeps him balanced
    D=su_trunk(le,sag); P0=None
    def at_(x): E={k:v.copy() for k,v in D.items()}; return E,su_stand(E,(x,hy))
    lo,hi=-48.,14.
    for _ in range(9):
        x=(lo+hi)/2; E,P=at_(x); lo,hi=(lo,x) if su_tip(E,P,None if db else P[IDX['wrist.R']],db=db)>su_over(le) else (x,hi)
    return E,P
SU_HANG=FL+SU_SR*1.06*.866+.02      # the middle of the dumbbell when it lies on the floor
def su_low(sag=0.):      # how low his hips are with the dumbbell on the floor: as low as puts his long arms' hands on it
    if sag not in _S.setdefault('hy',{}): _S['hy'][sag]=halve(FL+25,FL+75,11,lambda y:su_reach(*su_body(SU_LEAN,y,sag),SU_AHEAD,SU_LEAN)[0]>=SU_HANG); print('LOG sumo: hips at the floor',round(_S['hy'][sag]-FL,1),'stood',round(su_hip()-FL,1))
    return _S['hy'][sag]
def su_at(u,sag=0.,db=16.):      # the body alone, u of the way down, and where the handle hangs from his long arms
    le=su_lean_at(u); lo=su_low() if sag<=0 else su_low()+(su_low(1.)-su_low())*sag; hy=su_hip()+(lo-su_hip())*(.10*u+.90*u**1.35); D,P=su_body(le,hy,sag,db); y,a=su_reach(D,P,SU_AHEAD,le); return D,P,np.array([SU_AHEAD,max(y,SU_HANG),0]),a
def sumo(u,sag=0.): D,P,c,a=su_at(u,sag); return D,su_hold(D,P,c,a),[su_db(c)]
def sumodl(u): return sumo(SU_LOW*u)      # a rep: stood tall (0), the dumbbell nearly at the floor (1)
def sumolift(u): return sumo(1-u)      # standing up with it the first time, off the floor
def sumoset(u): return sumo(1.,1-su_sez(u))      # hands on it at the floor: shoulders hanging (0), drawn back and down with his chest up (1)
SU_FAULT=(29.,7.)      # how far his hips shoot up, and how far the dumbbell has come with them, cm
def sumofault(u):      # from the bottom of a rep his legs straighten first: hips up (1), chest still down where it was
    e=su_sez(u); b=su_low(); _,_,c0,_=su_at(SU_LOW); hy0=su_hip()+(b-su_hip())*(.10*SU_LOW+.90*SU_LOW**1.35); hy=hy0+SU_FAULT[0]*e; want=c0[1]+SU_FAULT[1]*e
    le=halve(50,100,11,lambda l:su_reach(*su_body(l,hy),SU_AHEAD,l)[0]<=want); D,P=su_body(le,hy); y,a=su_reach(D,P,SU_AHEAD,le); c=np.array([SU_AHEAD,y,0]); return D,su_hold(D,P,c,a),[su_db(c)]
# ---- empty hands (the box squat's, film-squat: how a hand hangs when it holds nothing)
SU_REST=dict(shut=1.1,curl={2:(10,18,9),3:(14,23,11),4:(17,27,13),5:(19,30,15)},thumb=(32.,16.,10.))
def su_spread(s):      # how far each finger points away from the middle one in the hand as modelled, degrees
    H=HAND[s]; ax=np.cross(H['hd'],H['pn']); f={}
    for i in range(1,6): d=HEADS[IDX[f'finger{i}-3{s}']]-HEADS[IDX[f'finger{i}-1{s}']]; f[i]=np.degrees(np.arctan2(d@ax,d@H['hd']))
    return {i:f[i]-f[3] for i in f}
def su_rest(D,s):
    H=HAND[s]; W_=D['wrist'+s]; ax=np.cross(H['hd'],H['pn']); f=su_spread(s); R=SU_REST
    turn=lambda d:min((about(H['pn'],d),about(H['pn'],-d)),key=lambda q:abs(np.degrees(np.arctan2((q@H['hd'])@ax,(q@H['hd'])@H['hd']))+d))
    for i in range(2,6):
        for k in range(3): D[f'finger{i}-{k+1}{s}']=W_@about(ax,sum(R['curl'][i][:k+1]))@turn(R['shut']*f[i])
    a,o,b=R['thumb']; sg=np.sign(f[1])
    for k,m in((1,.45),(2,1.),(3,1.5)): D[f'finger1-{k}{s}']=W_@about(ax,o*min(1,m)+b*max(0,m-1)*2)@turn(sg*a*min(1.,.4+.6*m))
SUHA=['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING
def su_hang(D,P,out=17.):      # both arms hanging by his sides, palms in, whatever his chest does
    for s,sg in(('.R',1.),('.L',-1.)): P=reach_out(D,P,s,-17.5,17.5,out,0.); set_hand(D,s,unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]]),np.array([.25,0,-sg])); settle(D,P,s); su_rest(D,s); P=fk(D,P[IDX['root']])
    return P
SU_FLOORC=np.array([SU_AHEAD,SU_HANG,0.])      # the dumbbell lying on the floor
SU_OVERIT=.89      # how far down he is when his open hands are just above the handle
def sumotake(u):      # stood wide over it with empty hands (0), squatting down as his arms come to it (.62), open hands down onto the handle (.76), and shut (1); shoulders still hanging
    d=SU_OVERIT*su_sez(u/.6)+(1-SU_OVERIT)*su_sez((u-.58)/.2); sag=su_sez(u/.5); r=su_sez((u-.12)/.46); g=su_sez((u-.78)/.2); D,P,c,a=su_at(d,sag,.01+15.99*su_sez(u/.62)); E={k:v.copy() for k,v in D.items()}; Q=su_hang(E,P) if r<1 else P; D0={k:v.copy() for k,v in D.items()}; Q1=su_hold(D,P,c+np.array([.7*max(0.,c[1]-SU_HANG-3.5),0,0]),a,g)
    if r<1:      # each hand on its way from his side to the handle: the wrist along a line between the two places, the hand turning and opening as it goes
        for s,sg in(('.R',1.),('.L',-1.)):
            w0,w1=Q[IDX['wrist'+s]],Q1[IDX['wrist'+s]]; W_=slerp(E['wrist'+s],D['wrist'+s],r); h={n:slerp(E['wrist'+s].T@E[n+s],D['wrist'+s].T@D[n+s],r) for n in SUHA}
            for b in SU_ARMB: D[b+s]=D0[b+s].copy()
            P=fk(D,P[IDX['root']]); w=w0+(w1-w0)*r
            for n in SUHA: D[n+s]=W_@h[n]
            for _ in range(4): arm_to(D,P,s,w,pole=np.array([-1.,0,.45*sg])); P=fk(D,P[IDX['root']])
            settle(D,P,s); P=fk(D,P[IDX['root']])
    else: P=Q1
    return D,P,[su_db(SU_FLOORC)]
SU_ARMB=['clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02']
SU_BACK,SU_NARROW,SU_NTOE=-25.,12.,8.      # where he stands before he steps in over it: behind the dumbbell, feet under his hips
def sumofeet(u):      # from behind the dumbbell he steps out and forward, one foot either side of it: feet wide, toes out
    a,b=su_sez((u-.06)/.36),su_sez((u-.54)/.36); st=dict(R=a,L=b); up=dict(R=np.sin(np.pi*a)*6.,L=np.sin(np.pi*b)*6.); D=su_trunk(1.5+3*np.sin(np.pi*su_sez(u))); F_={}
    for q,sg in(('R',1.),('L',-1.)): t=st[q]; F_['.'+q]=(np.array([SU_BACK*(1-t),FL+AY+up[q],sg*(SU_NARROW+(SU_ST-SU_NARROW)*t)]),SU_NTOE+(SU_TO-SU_NTOE)*t,18.*np.sin(np.pi*t)*(1-t))
    m=(F_['.R'][0]+F_['.L'][0])/2; sw=-7.*np.sin(np.pi*su_sez(u/.46))+10.*np.sin(np.pi*su_sez((u-.42)/.5)); x=m[0]+2.5+(3.*np.sin(np.pi*su_sez((u-.45)/.5))); z=m[2]+sw
    def far(y):
        r=0
        for s,sg in(('.R',1.),('.L',-1.)):
            f=F_[s][0]; r=max(r,np.linalg.norm(np.array([x,y,z+sg*10.8])-np.array([f[0],FL+AY,f[2]]))/(SEG[s]+SEG2[s]))
        return r
    y=halve(FL+60,FL+110,16,lambda y:far(y)>=SU_FULL); P=fk(D,np.zeros(3)); P=fk(D,np.array([x,y,z])-(P[IDX['upperleg01.R']]+P[IDX['upperleg01.L']])/2)
    for s in('.R','.L'): su_plant(D,P,s,*F_[s])
    D['sumo']=np.array([F_['.R'][1],F_['.L'][1]]); P=fk(D,P[IDX['root']]); P=su_hang(D,P,11.+6.*max(a,b)+9.*max(np.sin(np.pi*a),np.sin(np.pi*b))); return D,P,[su_db(SU_FLOORC)]
MOVES.update(sumodl=sumodl,sumolift=sumolift,sumoset=sumoset,sumofault=sumofault,sumotake=sumotake,sumofeet=sumofeet)
# ---- the skin round wide, deep hips. Plain skinning lets the seat sink to a thin wedge and hangs the skin between the thighs in a flat sheet; here the seat turns round the hip joint at its own distance, and the skin on the midline stays with the pelvis
SU_HIPS=dict(r=(15.,27.),front=(-5.,3.),mid=(1.,8.),n=6,crease=(((2.5,.5,6.),5.),((7.,0.,3.),4.)),ease=25)
def su_hips(D,P,X):
    mv=np.zeros_like(X); tot=np.zeros(len(X)); leg={s:WB[:,[IDX['upperleg01'+s],IDX['upperleg02'+s],IDX['lowerleg01'+s]]].sum(1) for s in('.L','.R')}; st=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); H=SU_HIPS
    if 'own' not in _S: _S['own']=1-np.clip(WB[:,[i for n,i in IDX.items() if n.startswith(('clav','shoulder','upperarm','lowerarm','wrist','meta','finger'))]].sum(1)*3,0,1)
    for s,sg in(('.L',-1.),('.R',1.)):
        k=IDX['upperleg01'+s]; F,T=D['root'],D['upperleg02'+s]; bend=np.degrees(np.arccos(np.clip((np.trace(F.T@T)-1)/2,-1,1))); v0=RESTB-HEADS[k]; r0=np.linalg.norm(v0,axis=1); z=RESTB[:,2]*sg
        w=_S['own']*(1-st((r0-H['r'][0])/(H['r'][1]-H['r'][0])))*(1-st((v0[:,0]-H['front'][0])/(H['front'][1]-H['front'][0])))*st((z+1.5)/3)*st((bend-15)/45); q=np.where(w>1e-3)[0]
        t=leg[s][q]*st((z[q]-H['mid'][0])/(H['mid'][1]-H['mid'][0])); B=np.array([slerp(F,T,x) for x in np.linspace(0,1,21)]); g_=np.clip(t,0,1)*20; i=np.minimum(g_.astype(int),19); f=(g_-i)[:,None]
        y=(1-f)*np.einsum('nij,nj->ni',B[i],v0[q])+f*np.einsum('nij,nj->ni',B[i+1],v0[q])+P[k]; mv[q]+=(y-X[q])*w[q][:,None]; tot[q]+=w[q]
    mv/=np.maximum(tot,1.)[:,None]
    for _ in range(H['n']): mv=.4*mv+.6*nbr(mv)
    X=X+mv
    if 'crease' not in _S: _S['crease']=np.clip(sum(np.exp(-(np.linalg.norm(RESTB-HEADS[IDX['upperleg01'+s]]-np.array(c)*[1,1,sg],axis=1)/r)**2) for s,sg in(('.L',-1.),('.R',1.)) for c,r in H['crease'])*1.5,0,1)[:,None]*_S['own'][:,None]
    a=_S['crease']*np.clip((max(np.degrees(np.arccos(np.clip((np.trace(D['root'].T@D['upperleg02'+s])-1)/2,-1,1))) for s in('.L','.R'))-30)/40,0,1)
    for _ in range(H['ease']): X=X+.6*a*(nbr(X)-X)      # the outer end of the fold at the front of his hip closes softly, with no pit in it
    return X
SU_THIN=(7.,12.,(-10.,-7.,6.))      # how much a fully stretched seat thins, cm; how far round its fullest place; that place from the hip joint, in the body at rest
def su_thin(D,P,X):      # the seat of a deeply bent hip is stretched long, so it lies flatter than stood: without this it hangs behind him like a ball
    d,r,c=SU_THIN; mv=np.zeros_like(X)
    for s,sg in(('.L',-1.),('.R',1.)):
        k=IDX['upperleg01'+s]; b=np.degrees(np.arccos(np.clip((np.trace(D['root'].T@D['upperleg02'+s])-1)/2,-1,1))); g=np.exp(-(np.linalg.norm(RESTB-HEADS[k]-np.array(c)*[1,1,sg],axis=1)/r)**2)*_S['own']; v=X-P[k]; v[:,2]*=.3; mv-=d*float(np.clip((b-35)/65,0,1))*g[:,None]*v/np.maximum(np.linalg.norm(v,axis=1),1e-6)[:,None]
    for _ in range(4): mv=.4*mv+.6*nbr(mv)
    return X+mv
_dsu=deform
def deform(D,P): X=_dsu(D,P); return su_thin(D,P,su_hips(D,P,X)) if 'sumo' in D else X
def su_spots(D,P):      # places the lesson points at: each toe and the way it points, under each heel, the outside of each shoulder and the floor below it, the front of his chest, the floor under the dumbbell, the back of each thigh
    r={}
    for s,n,sg,t in(('.R','',1.,D['sumo'][0]),('.L','L',-1.,D['sumo'][1])):
        A,S_=P[IDX['foot'+s]],P[IDX['upperarm01'+s]]; w=np.array([np.cos(np.radians(t)),0,sg*np.sin(np.radians(t))]); g=np.array([A[0],A[1]-AY,A[2]]); r.update({'toe'+n:g+w*17+np.array([0,2.5,0]),'way'+n:g+w*28,'heel'+n:g-w*5,'side'+n:S_+np.array([0,0,sg*4.]),'sideF'+n:np.array([A[0]+8,FL,S_[2]+sg*4.]),'sho'+n:S_,'ham'+n:P[IDX['upperleg01'+s]]+D['upperleg02'+s]@np.array([-7.,-26.,sg*2.])})
    r['chest']=P[IDX['spine01']]+D['spine01']@np.array([12.,-6.,0]); w=PROPS.get('w'); w is not None and r.update({'under':np.array([w[0],w[1]-SU_SR*1.06*.866,SU_SL/2]),'floor':np.array([w[0],FL,SU_SL/2]),'floorL':np.array([w[0],FL,-SU_SL/2])}); return r
