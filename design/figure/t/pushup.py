# pushup.py: the incline push-up. Read at the end of moves.py. Every name of its own starts with iu, since all the exercises share one space.
# He faces +x. The balls of his feet stay at x=0 once he is in place; the table's edge is where his chest comes down to it. His arms are press.py's (given by the wrist and the way the elbow points), his hand on the table is the row's flat one (palm_down).
IU_TABLE,IU_BENCH=74.,43.      # how high each surface is, cm: an ordinary table, which is the one he uses, and a bench, shown once beside it as the lower one
IU_CHEST=15.      # where his chest comes down to the edge: this far below the shoulder joints, cm
IU_NEAR=3.5      # how close his chest comes to the edge at the bottom, cm
IU_IN=2.2      # his wrists are this far in from the edge, so the heels of his hands lie on it, cm
IU_WIDE=1.5      # his hands are under his shoulders: each wrist this far outside the shoulder joint, cm
IU_YAW=4.      # his fingers point ahead and a little in, degrees
IU_ANKLE=92.      # at the top, the angle of sole to shin once he is on his toes, degrees
IU_ELB=(33.,96.)      # how far his upper arms are from his sides at the bottom, degrees: angled back, and flared out, the thing not to do
IU_GIRD=.3      # how much of the arm's movement his shoulder blade follows: they are free here
IU_FEET=8.5      # each ankle from the middle, cm
_IU={}
iu_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
IU_MTP={s:(head('toe1-1'+s),head('toe5-1'+s)) for s in('.R','.L')}      # the joints his toes bend at: the big one's and the little one's
def iu_foot(D,s,pitch,yaw=None):      # his foot up on its toes: the heel lifted pitch degrees round the line his toes bend at, the toes left flat (deform, below); gives where the ankle is from the middle of that line
    F0=ry((-4. if s=='.R' else 4.) if yaw is None else yaw)@EYE3; a,b=IU_MTP[s]; ax=unit(F0@((a-b) if s=='.L' else (b-a))); ax=unit(ax*[.5,0,1]); F=about(ax,-pitch)@F0; c=(a+b)/2; D['foot'+s]=F; D['toes'+s]=np.vstack([F0,c,ax,[pitch,0,0]]); return F@(HEADS[IDX['foot'+s]]-c)
def iu_ball(s): return (IU_MTP[s][0]+IU_MTP[s][1])/2
def iu_legs(D,P,feet,soft=None):      # both legs to where the balls of his feet are (x, how far off the floor, how far the heel is up); a planted heel comes up by itself if the leg is too short to leave it down
    for s,sg in(('.R',1.),('.L',-1.)):
        x,up,pitch=feet[s]; H=P[IDX['upperleg01'+s]]; L=(SEG[s]+SEG2[s])*.9985
        def ankle(p): o=iu_foot(D,s,p); return np.array([x,iu_ball(s)[1]+up,sg*IU_FEET+o[2]*0])+o*[1,1,0]
        if soft:      # walking back: a leg comes near its full length gently, its heel lifting a little early, so the knee never snaps
            q=np.linalg.norm(ankle(pitch)-H)/L; L=min(L,L*(q-.007*np.logaddexp(0,(q-soft)/.007)))
        if np.linalg.norm(ankle(pitch)-H)>L: pitch=halve(pitch,70.,12,lambda p:np.linalg.norm(ankle(p)-H)<=L)
        leg_to(D,P,s,ankle(pitch)); P=fk(D,P[IDX['root']])
    return P
def iu_trunk(lean,pe=None,lu=None,ne=None,he=None):      # his standing body leaned forward as one piece, degrees; or each part by its own
    R=stand(); g=lambda v:lean if v is None else v; turn(R,['pelvis'],rz(-g(pe))); turn(R,['lumbar'],rz(-g(lu))); turn(R,['thorax']+ARM('R')+ARM('L'),rz(-lean)); turn(R,['neck'],rz(-g(ne)+IU_NECK[0])); turn(R,['head'],rz(-g(he)+IU_NECK[1])); turn(R,['femurR','femurL','tibiaR','tibiaL'],rz(-g(pe))); return rotations(R,None)
IU_NECK=(9.,-3.)
def iu_line(th,pitch):      # his body in one straight line th degrees from the floor, the balls of his feet at x=0
    D=iu_trunk(90.-th); P=fk(D,np.zeros(3)); m=lambda P,b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2; o=iu_foot(D,'.R',pitch); a=np.array([0,iu_ball('.R')[1],0])+o*[1,1,0]; L=min(SEG[s]+SEG2[s] for s in SEG)*.998
    h=a+L*np.array([np.cos(np.radians(th)),np.sin(np.radians(th)),0]); P=fk(D,P[IDX['root']]+h-m(P,'upperleg01')*[1,1,0]); return D,iu_legs(D,P,{s:(0.,0.,pitch) for s in('.R','.L')})
def iu_flat(s,yaw=None): 
    H=HAND[s]; G_,a,y=palm_down(s); a=np.radians(a); yaw=IU_YAW if yaw is None else yaw; W_=ry(yaw if s=='.R' else -yaw)@basis((np.cos(a),-np.sin(a),0),(-np.sin(a),-np.cos(a),0))@basis(H['hd'],H['pn']).T; return{n:W_@m for n,m in G_.items()},y
def iu_wrist(s,g): o,l=g.get('out',{}).get(s,(0.,0.)); return np.array([g['edge']+IU_IN,FL+g['h']+iu_flat(s)[1]-.3+l,(1. if s=='.R' else -1.)*(g['z']+o)])      # out: one hand moved out to the side, and lifted
def iu_reach(P,s,wr): return np.linalg.norm(P[IDX['upperarm01'+s]]-wr)
def iu_long(P,s): return long_arm(P,s)+1.2      # how far apart shoulder and wrist are when his arm looks straight; the shoulder comes forward this much with the arm
def iu_pole(D,s,ab): T=D['spine01']; a=np.radians(ab); return T@np.array([-.25*np.cos(a),-np.cos(a),(1. if s=='.R' else -1.)*np.sin(a)])      # which way the elbow goes: towards his feet (0), straight out to the side (90)
def iu_hands(D,P,g,ab=None,yaw=None):      # both hands flat on the edge, his elbows bent as much as that takes
    for s in('.R','.L'):
        P=arm_ik(D,P,s,iu_wrist(s,g),iu_pole(D,s,IU_ELB[0] if ab is None else ab),IU_GIRD)
        for n,M_ in iu_flat(s,yaw)[0].items(): D[n+s]=M_
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
def iu_front(D,P,g):      # how far his chest and stomach are from the edge, cm: the nearest of them
    X=quick(D,P,IU_SKIN); q=X-[g['edge'],FL+g['h'],0]; n=np.where((q[:,1]<0)&(q[:,0]<0),-q[:,0],np.where(q[:,0]<0,np.hypot(q[:,0],q[:,1]),q[:,1])); return float(n.min())
IU_SKIN=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('spine','root'))])&(RESTB[:,0]>HEADS[IDX['spine03']][0]+4)&(np.abs(RESTB[:,2])<12)
def iu_place(h):      # everything that follows from how high the surface is, worked out once: where its edge is, and how steep his body is at the top (his arms long) and at the bottom (his chest nearly at the edge)
    if h in _IU: return _IU[h]
    sh=HEADS[IDX['upperarm01.R']]; g=dict(h=h,z=abs(sh[2])+IU_WIDE); m=IU_SKIN&(np.abs(RESTB[:,1]-sh[1]+IU_CHEST)<1.2); at_=lambda th,p:quick(*iu_line(th,p),m)
    t0=halve(5.,75.,12,lambda t:at_(t,max(0.,IU_ANKLE-t))[:,1].min()>FL+h+1.); X=at_(t0,IU_ANKLE-t0); g['edge']=float(X[:,0].max()); 
    pit_=lambda th:max(0.,90.-IU_ANKLE+90.-th)
    for _ in range(4):
        far=lambda th:(lambda D,P:max(iu_reach(P,s,iu_wrist(s,g))-iu_long(P,s) for s in('.R','.L')))(*iu_line(th,pit_(th)))
        g['top']=halve(t0+5,89.,12,lambda t:far(t)>=0); g['low']=halve(t0-15,g['top'],12,lambda t:iu_front(*iu_line(t,pit_(t)),g)>=IU_NEAR)
        X=at_(g['low'],pit_(g['low'])); g['edge']+=.8*float(X[:,0].max()-g['edge']-IU_NEAR*np.sin(np.radians(g['low'])))
    g['pit']=pit_; g['rest']=halve(t0,g['top']+12,12,lambda t:(lambda D,P:iu_reach(P,'.R',iu_wrist('.R',g))-iu_long(P,'.R'))(*iu_line(t,0.))>=0)      # rest: the same line with his heels still down
    print('LOG incline',h,{k:round(float(v),1) for k,v in g.items() if k!='pit'}); _IU[h]=g; return g
def iu_kit(h): return[('iutable' if h>60 else 'iubench',iu_place(h)['edge'],h)]
def iu_at(u,h=IU_TABLE,ab=None,yaw=None):      # the push-up: long arms (0), his chest nearly at the edge (1). His body turns round the balls of his feet as one piece
    g=iu_place(h); th=g['top']+(g['low']-g['top'])*u; D,P=iu_line(th,g['pit'](th)); P=iu_hands(D,P,g,ab,yaw); D['iu']=np.array([g['edge'],h]); return D,P,iu_kit(h)
def iu_lower(u): return iu_at(u,IU_BENCH)
def iu_flare(u): return iu_at(1.,ab=IU_ELB[0]+(IU_ELB[1]-IU_ELB[0])*u,yaw=IU_YAW+22.*u)      # at the bottom: elbows angled back (0), flared out (1)
IU_SAG=(15.,22.)      # hips sagging: how much flatter his legs lie, and how much further his pelvis tips than his legs do, degrees
def iu_sag(u):      # at the top of the push-up, his hips sinking towards the floor (1) from the straight line (0); his hands and feet stay
    if u<=0: return iu_at(0.)
    g=iu_place(IU_TABLE); th=g['top']; lg=th-IU_SAG[0]*u; p=g['pit'](th); mid=lambda P,b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2
    def body(ch):      # ch: how far his chest leans forward
        D=iu_trunk(ch,90.-lg-IU_SAG[1]*u,(90.-lg-IU_SAG[1]*u)*.45+ch*.55,90.-th-2.*u,90.-th+3.*u); P=fk(D,np.zeros(3)); o=iu_foot(D,'.R',p+IU_SAG[0]*u*.5); a=np.array([0,iu_ball('.R')[1],0])+o*[1,1,0]; L=min(SEG[s]+SEG2[s] for s in SEG)*.998; hp=a+L*np.array([np.cos(np.radians(lg)),np.sin(np.radians(lg)),0]); P=fk(D,P[IDX['root']]+hp-mid(P,'upperleg01')*[1,1,0]); return D,P,p+IU_SAG[0]*u*.5
    ch=halve(-35.,100.-th,14,lambda c:(lambda P:iu_reach(P,'.R',iu_wrist('.R',g))<=iu_long(P,'.R')-1.2*min(1.,u*4))(body(c)[1])); D,P,q=body(ch); P=iu_legs(D,P,{s:(0.,0.,q) for s in('.R','.L')}); P=iu_hands(D,P,g); D['iu']=np.array([g['edge'],IU_TABLE]); return D,P,iu_kit(IU_TABLE)
# ---- getting there: stood at the table, hands on its edge, the feet walked back, up on to the toes
IU_NEAR0=(12.,30.)      # stood with his hands on the edge: how far his arms lean from hanging, how far his body leans forward, degrees
def iu_rise(u):      # in the straight line, his heels still down (0), then up on his toes (1, where the push-up starts); his weight comes forward over his hands
    g=iu_place(IU_TABLE); p=g['pit'](g['top'])*u; th=g['top'] if u>=1 else halve(g['rest']-12,g['top']+12,12,lambda t:(lambda D,P:iu_reach(P,'.R',iu_wrist('.R',g))-iu_long(P,'.R'))(*iu_line(t,p))>=0)
    D,P=iu_line(th,p); P=iu_hands(D,P,g); D['iu']=np.array([g['edge'],IU_TABLE]); return D,P,iu_kit(IU_TABLE)
def iu_stood(ps,lean,feet,g,hip=0.,soft=None):      # leaning on the edge with long arms: ps, how far they lean from hanging
    pe=lean+hip; D=iu_trunk(lean,pe,pe,lean*.8,lean*.7); P=fk(D,np.zeros(3)); w=iu_wrist(max(('.R','.L'),key=lambda s:g.get('out',{}).get(s,(0,0))[0]),g)*[1,1,1]; w[2]=abs(w[2]); w[1]=FL+g['h']+iu_flat('.R')[1]-.3; a=np.radians(ps); dz=w[2]-P[IDX['upperarm01.R']][2]; L=np.sqrt((iu_long(P,'.R')-1.6*min(1.,max(0.,(41.-ps)/29.)))**2-dz**2); sh=(P[IDX['upperarm01.R']]+P[IDX['upperarm01.L']])/2; P=fk(D,P[IDX['root']]+np.array([w[0]-L*np.sin(a),w[1]+L*np.cos(a),0])-sh*[1,1,0])
    for n in('upperleg01','upperleg02','lowerleg01','lowerleg02'):
        for s in('.R','.L'): D[n+s]=rz(6. if n[0]=='u' else -6.)@rz(pe)@D[n+s]      # hanging straight, the knees soft and pointing ahead
    P=fk(D,P[IDX['root']]); return D,iu_legs(D,P,feet,soft)
def iu_ends():      # his arms and his lean at both ends of the walk, and where his feet start
    if 'ends' not in _IU:
        g=iu_place(IU_TABLE); D,P,_=iu_rise(0.); w=iu_wrist('.R',g); S_=P[IDX['upperarm01.R']]; ps1=np.degrees(np.arctan2(w[0]-S_[0],S_[1]-w[1])); D0=iu_trunk(IU_NEAR0[1]); P0=fk(D0,np.zeros(3)); hx=(P0[IDX['upperleg01.R']]-P0[IDX['upperarm01.R']])[0]+w[0]-iu_long(P0,'.R')*np.sin(np.radians(IU_NEAR0[0])); _IU['ends']=(ps1,90.-g['rest'],hx+16.)
        print('LOG incline walk: arms lean',round(float(ps1),1),'body leans',round(float(90-g['rest']),1),'his feet start at',round(float(hx+16.),1))
    return _IU['ends']
IU_STEPS=(('.R',.02,.30,.55),('.L',.24,.54,.55),('.R',.48,.77,1.),('.L',.71,.99,1.))      # which foot, from when, until when, and how much of the way back it has gone by then
def iu_walk(u):      # his hands on the edge, his feet walked back a step at a time (0 to 1, where iu_rise(0) starts)
    if u>=1: return iu_rise(0.)
    g=iu_place(IU_TABLE); ps1,l1,x0=iu_ends(); feet={}
    for s in('.R','.L'):
        done=0.; up=pt=0.
        for f,a,b,to in IU_STEPS:
            if f!=s or u<=a: continue
            v=min(1.,(u-a)/(b-a)); fr=done; done=fr+(to-fr)*iu_ez(v); up=4.5*np.sin(np.pi*v)**2; pt=16.*np.sin(np.pi*v)**2
        feet[s]=(x0*(1-done),up,pt)
    w=iu_ez(u); D,P=iu_stood(IU_NEAR0[0]+(ps1-IU_NEAR0[0])*w,IU_NEAR0[1]+(l1-IU_NEAR0[1])*w,feet,g,soft=.985); P=iu_hands(D,P,g); D['iu']=np.array([g['edge'],IU_TABLE]); z=iu_ez((u-.8)/.2)
    if z>0:      # the last of it runs into the pose the rise starts from, to the millimetre: two nearly straight legs can have their knees centimetres apart
        if 'rise0' not in _IU: _IU['rise0']=iu_rise(0.)
        D1,P1,_=_IU['rise0']; rt=IDX['root']; g_=P[rt]+(P1[rt]-P[rt])*z
        for n in D:
            if n in D1 and D[n].shape==(3,3) and n!='iu': D[n]=slerp(D[n],D1[n],z)
        P=fk(D,g_)
    return D,P,iu_kit(IU_TABLE)
IU_SPREAD=17.      # hands too wide: how far out each has gone, cm
def iu_wide(u):      # leaning on the edge where the walk starts: his hands under his shoulders (0), then moved out wide one after the other (1), the thing not to do
    g=dict(iu_place(IU_TABLE)); _,_,x0=iu_ends(); g['out']={s:(IU_SPREAD*iu_ez(v),3.*np.sin(np.pi*min(1.,max(0.,v)))**1.3) for s,v in(('.R',u/.5),('.L',(u-.5)/.5))}
    D,P=iu_stood(*IU_NEAR0,{s:(x0,0.,0.) for s in('.R','.L')},g); P=iu_hands(D,P,g); D['iu']=np.array([g['edge'],IU_TABLE]); return D,P,iu_kit(IU_TABLE)
IU_HANG=(-16.,19.,9.,5.)      # stood, his arms hang loose: the lean of the upper arm and the forearm, and how far each points out, degrees
def iu_on(u):      # stood at the table, arms by his sides (0), then leaning in, his hands on its edge (1, where the walk starts)
    if 'on' not in _IU: _IU['on']=iu_walk(0.)
    D1,P1,pr=_IU['on']; g=iu_place(IU_TABLE); x0=iu_ends()[2]; a=iu_ez(u/.9); w=iu_ez((u-.12)/.88); D=iu_trunk(IU_NEAR0[1]*a,ne=IU_NEAR0[1]*.8*a,he=IU_NEAR0[1]*.7*a); mid=lambda P,b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2
    for n in('upperleg01','upperleg02','lowerleg01','lowerleg02'):
        for s in('.R','.L'): D[n+s]=rz(6. if n[0]=='u' else -6.)@rz(IU_NEAR0[1]*a)@D[n+s]
    P=fk(D,np.zeros(3)); an=mid(P1,'foot'); h1=mid(P1,'upperleg01'); h0=np.array([an[0]+3.5,an[1]+.992*(SEG['.R']+SEG2['.R']),0]); P=fk(D,P[IDX['root']]+(h0+(h1-h0)*a-mid(P,'upperleg01'))*[1,1,0]); P=iu_legs(D,P,{s:(x0,0.,0.) for s in('.R','.L')})
    for s,sg in(('.R',1.),('.L',-1.)):
        Q={k:v.copy() for k,v in D.items()}; P0=reach_out(Q,P.copy(),s,*IU_HANG); fw=unit(P0[IDX['wrist'+s]]-P0[IDX['lowerarm01'+s]]); W_=basis(fw,np.array([-.25,0,-sg]))@basis(HAND[s]['hd'],HAND[s]['pn']).T; Q.update({n+s:W_@m for n,m in {**easy_hand(s,.4,1.7),**{q:m for q,m in bd_long(s).items() if q.startswith('finger1')}}.items()}); W0,W1=P0[IDX['wrist'+s]],P1[IDX['wrist'+s]]; e0=P0[IDX['lowerarm01'+s]]-(P0[IDX['upperarm01'+s]]+W0)/2
        to=W0+(W1-W0)*w+np.sin(np.pi*w)*np.array([-7.,10.,2.*sg])*(1 if w<1 else 0); P=arm_ik(D,P,s,to,(1-w)*unit(e0)+w*iu_pole(D,s,IU_ELB[0]),IU_GIRD); q=iu_ez(w*1.1)
        for n in['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING: D[n+s]=slerp(Q[n+s],D1[n+s],q)
        settle(D,P,s); P=fk(D,P[IDX['root']])
    D['iu']=np.array([g['edge'],IU_TABLE]); return D,P,pr
_iu_df=deform
def deform(D,P):      # up on his toes: his rig's foot is one piece, so what lies ahead of the joints his toes bend at is turned back flat to the floor, over a few centimetres, round that line
    X=_iu_df(D,P)
    for s in('.R','.L'):
        if 'toes'+s not in D: continue
        F0,c,ax,(pitch,_,_)=D['toes'+s][:3],D['toes'+s][3],D['toes'+s][4],D['toes'+s][5]
        if pitch<.05: continue
        k=IDX['foot'+s]; q=np.where(WB[:,k]>.3)[0]; fw=np.cross(ax,[0,1.,0]); fw=fw*np.sign(fw[0]); v=(RESTB[q]-c)@F0.T; d=v@fw; t=np.clip((d+IU_BEND[0])/IU_BEND[1],0,1); t=t*t*(3-2*t); pv=P[k]+D['foot'+s]@(c-HEADS[k]); B=np.array([about(ax,-pitch*(1-x)) for x in np.linspace(0,1,41)]); i=np.round(t*40).astype(int); y=np.einsum('nij,nj->ni',B[i],v); y0=v@B[0].T; X[q]+=(y-y0)*WB[q,k][:,None]
    return X
IU_BEND=(1.6,3.6)      # from this far behind the line his toes bend at, over this length, cm
_iu_mk=make
def make(props,iron,chrome,pad):      # the two surfaces: a table on four thick legs, deep under its edge and with rails near the floor, and a low bench on two broad feet, both as long as he is wide twice over
    out=_iu_mk([p for p in props if not p[0].startswith('iu')],iron,chrome,pad)
    for p in props:
        if p[0]=='iutable':
            x,h=p[1:]; z,d,l=IU_TOP; y=FL+h; out+=box((x,y-4.,-z),(x+d,y,z),pad,1.2)+box((x+4,y-13.,-z+4),(x+d-4,y-3.5,z-4),iron,.8)
            for a in(x+2.5,x+d-2.5-l):
                for b in(-z+2.5,z-2.5-l): out+=box((a,FL,b),(a+l,y-3.5,b+l),iron,1.)
            for b in(-z+2.5+l/2,z-2.5-l/2): out+=box((x+5,FL+10,b-2.5),(x+d-5,FL+17,b+2.5),iron,.8)
            out+=box((x+d-l-1,FL+10,-z+5),(x+d-l+4,FL+17,z-5),iron,.8)
        elif p[0]=='iubench':
            x,h=p[1:]; z=IU_TOP[0]; y=FL+h; out+=box((x,y-7.,-z),(x+34,y,z),pad,2.4)
            for b in(-z+14,z-14): out+=box((x+3,FL,b-4),(x+31,y-6.5,b+4),iron,1.)
    return out
IU_TOP=(49.,66.,8.)      # the table: half its length, its depth, how thick its legs are, cm
def iu_spots(D,P):      # places the marks need: his line from head to heels, his arms, his hands on the edge, his chest against it, and the middles of the muscles
    edge,h=D['iu']; X=POSED['X']; big=np.argmax(WB,1); on=lambda x:np.array([x[0],FL,x[2]]); near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; r={}; T=D['spine01']; y=FL+h
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)):
        S_,E_,W_=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); f=X[(big==IDX['foot'+s])]; heel=f[np.argmin((RESTB[big==IDX['foot'+s]][:,0]))]; r.update({'sho'+n:S_,'elb'+n:E_,'wri'+n:W_,'hand'+n:(W_+P[IDX['finger3-1'+s]])/2,'fing'+n:P[IDX['finger3-1'+s]],'side'+n:S_-T[:,1]*30.,'heel'+n:heel,'ball'+n:np.array([P[IDX['foot'+s]][0]+(D['foot'+s]@(iu_ball(s)-HEADS[IDX['foot'+s]]))[0],FL,P[IDX['foot'+s]][2]]),'ank'+n:P[IDX['foot'+s]]})
    c=X[IU_SKIN]; e=c-[edge,y,0]; k=np.where(np.abs(RESTB[IU_SKIN][:,2])<3.,np.where(e[:,0]<0,np.where(e[:,1]<0,-e[:,0],np.hypot(e[:,0],e[:,1])),e[:,1]),99.).argmin()
    a_,e_=(HEADS[IDX[b+'.R']] for b in('upperarm01','lowerarm01')); m=lambda b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2
    r.update({'iuhead':P[IDX['head']]+D['head']@np.array([1.,6.,0]),'iusho':m('upperarm01'),'iuhip':m('upperleg01'),'iuknee':m('lowerleg01'),'iuank':m('foot'),'iuheel':(r['heelR']+r['heelL'])/2,'iuchest':c[k],'iuedge':np.array([edge,y,0]),'iupress':np.array([edge+27,y,15.]),'edgeR':np.array([edge,y,IU_TOP[0]]),'edgeL':np.array([edge,y,-IU_TOP[0]]),'iubelly':P[IDX['spine04']]+D['spine04']@np.array([11.,0,0]),'iubum':P[IDX['upperleg01.R']]+D['root']@np.array([-11.,-4.,0]),'iutall':np.array([edge-7.,y,0]),'iutallF':np.array([edge-7.,FL,0]),'iufoot':np.array([edge+6.5,FL,IU_TOP[0]-6.5]),'iufar':np.array([edge+IU_TOP[1]-6.5,FL,IU_TOP[0]-6.5]),'chest':near(np.array([a_[0]+13.,a_[1]-8.,2.])),'chestR':near(np.array([a_[0]+12.,a_[1]-7.,9.])),'deltR':near(a_+np.array([8.,0.,3.])),'triR':near(a_+(e_-a_)*.5+np.array([-9.,0,0]))}); return r
MOVES.update(iupush=iu_at,iulow=iu_lower,iuflare=iu_flare,iusag=iu_sag,iurise=iu_rise,iuwalk=iu_walk,iuwide=iu_wide,iuon=iu_on)
