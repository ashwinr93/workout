# moves.py: exercises posed here, not in the app's old data. Each takes u, 0 to 1 (start to end of the rep), and gives joint turns, joint places and kit.
# A bone's turn is rz(d) from standing: a leg bone points (sin d, -cos d), so 0 hangs down, 90 points forward; the trunk's up is (-sin d, cos d).
EYE3=np.eye(3)
def stand(): return {k:np.array(v,float) for k,v in FR['neutral']['R'].items()}
def turn(R,names,M):
    for n in names: R[n]=M@R[n]
ARM=lambda c:[n+c for n in('clavicle','scapula','humerus','forearm','ulna','hand')]
def low(D,P,bones):      # the lowest point of the skin that moves with these bones
    X=deform(D,P); return X[np.isin(np.argmax(WB,1),[IDX[b] for b in bones])][:,1].min()
def foot_flat(D,s,out=8): D['foot'+s]=ry(-out if s=='.R' else out)@EYE3
def hand_on(D,P,s,wr,hd,pn,pole,curlv=(8,14,8,0,4)):
    set_hand(D,s,hd,pn); arm_to(D,P,s,np.array(wr,float),pole=np.array(pole,float)); P=fk(D,P[IDX['root']]); settle(D,P,s); curlset(D,s,*curlv); return fk(D,P[IDX['root']])
_B={}; TOOHIGH=0.      # TOOHIGH 1: the bridge pushed past the straight line, the lower back arched to get there: the mistake to show
HIGH=(-13.,5.,14.)      # degrees at its worst: pelvis tipped forward, lower back, chest rolled up steeper
def bridge_lie(th,hd=0.):
    R=stand(); turn(R,['pelvis'],rz(90+th+HIGH[0]*TOOHIGH)); turn(R,['lumbar'],rz(90+th+HIGH[1]*TOOHIGH)); up=max(0,min(1,(th+3)/35)); tx=90+.92*th+7*(1-up)+HIGH[2]*TOOHIGH; turn(R,['thorax']+ARM('R')+ARM('L'),rz(tx)); turn(R,['neck'],rz(90+.3*th+.75*hd+4*(1-up))); turn(R,['head'],rz(90+hd))
    turn(R,['femurR','femurL'],rz(138)); turn(R,['tibiaR','tibiaL'],rz(2)); D=rotations(R,None); D['spine01']=rz(tx-9*up+7*(1-up))
    P=fk(D,np.zeros(3)); P=P+np.array([-P[IDX['spine01']][0]-42,FL-1.1-low(D,P,('spine03','spine02','spine01')),0]); return D,P
def bridge(u):
    global TOOHIGH
    if 'up' not in _B:
        want=TOOHIGH; TOOHIGH=0.
        D,P=bridge_lie(0); T=np.linalg.norm(P[IDX['upperleg01.R']]-P[IDX['spine01']]); 
        lo,hi=-14,14                                     # down: the hips just touch the floor
        for _ in range(9):
            m=(lo+hi)/2; D,P=bridge_lie(m); y=low(D,P,('pelvis.L','pelvis.R','root','spine05','upperleg01.L','upperleg01.R')); lo,hi=(m,hi) if y<FL-.6 else (lo,m)
        _B['down']=m; lo,hi=10,40                       # up: shoulders, hips and knees in one line, shins upright
        for _ in range(12):
            m=(lo+hi)/2; D,P=bridge_lie(m); h=P[IDX['upperleg01.R']]; sh=P[IDX['upperarm01.R']]; d=h-sh; d[2]=0; k=h+unit(d)*SEG['.R']; lo,hi=(m,hi) if k[1]<FL+AY+SEG2['.R'] else (lo,m)
        _B['up']=m; _B['ax']=k[0]
        for n in('down','up'):
            lo,hi=-40,40
            for _ in range(9): m=(lo+hi)/2; D,P=bridge_lie(_B[n],m); lo,hi=(lo,m) if low(D,P,('head',))<FL-.3 else (m,hi)
            _B['hd'+n]=m
        print('LOG bridge',{a:round(float(b),1) for a,b in _B.items()})
        TOOHIGH=1.; lo,hi=-40,40
        for _ in range(9): m=(lo+hi)/2; D,P=bridge_lie(_B['up'],m); lo,hi=(lo,m) if low(D,P,('head',))<FL-.3 else (m,hi)
        _B['hdhigh']=m; TOOHIGH=want
    D,P=bridge_lie(_B['down']+u*(_B['up']-_B['down']),_B['hddown']+u*(_B['hdup']-_B['hddown'])+TOOHIGH*(_B['hdhigh']-_B['hdup']))
    for s,sg in(('.R',1),('.L',-1)): leg_to(D,P,s,np.array([_B['ax'],FL+AY,sg*11.5])); foot_flat(D,s)
    P=fk(D,P[IDX['root']]); b=IDX['root']; hc=(HEADS[IDX['upperleg01.L']]+HEADS[IDX['upperleg01.R']])/2; m=(np.abs(RESTB[:,1]-(hc[1]+7.5))<1.5)&(np.abs(np.abs(RESTB[:,2])-9)<2); f=np.array([RESTB[m][:,0].max(),hc[1]+7.5,0.])
    c=P[b]+D['root']@(f-HEADS[b]); up=D['root']@np.array([1.,0,0]); c[2]=0; X=deform(D,P); a_=np.argmax(WB,1); X=X[(np.abs(X[:,2])>4.5)&(np.abs(X[:,2])<15)&np.isin(a_,[i for b_,i in IDX.items() if b_.startswith(('root','spine','pelvis','upperleg'))])][:,:2]
    al_=D['root']@np.array([0,1.,0]); best=None      # as low as it can lie in the crease of the hips, resting on belly and thighs, not sunk in
    for t_ in np.arange(-6.,6.1,.25) if not TOOHIGH else(-6.,):      # pushed too high, it stays where it lay at the top (-6): it doesn't slide
        for h_ in np.arange(-4,20,.1):
            if h_>0 and np.linalg.norm(X-(c+al_*t_+up*h_)[:2],axis=1).min()>=DB-.3: break
        if best is None or h_+.35*max(0,t_)<best[0]: best=(h_+.35*max(0,t_),t_,h_)
    c=c+al_*best[1]; h_=best[2]; _B['db']=(round(float(best[1]),2),round(float(h_),1))
    c=c+up*h_; L=26 if BODY=='man' else 23
    for s,sg in(('.R',1),('.L',-1)):      # a palm over the top of each plate, from the head side, so the weight itself stays in view
        f_=D['root']@np.array([0,-1.,0]); z_=np.array([0,0,1.*sg]); pn=unit(f_*.62-up*.45-z_*.35); hd=unit(f_*.45+up*.75-z_*.15); H=HAND[s]; set_hand(D,s,hd,pn); pc=c-pn*(DB+.4)+z_*(L/2-3.5); wr=pc-D['wrist'+s]@(H['hd']*H['len']*.9+H['pn']*1.6)
        P=hand_on(D,P,s,wr,hd,pn,(-.3,-.62-.38*min(1,u/.4),(1.-.55*min(1,u/.4))*sg),(22,30,18,14,4))
    return D,P,[('db',c,(0,0,1)),('mat',-112,66)]
SEAT,PADH=43.,5.
CHAIR=(-2.,-46.,80.)      # to hold on to while getting in: ahead of the front ankle, out to his left, height of its top rail
ARCH=0.      # 1: the lower back arched, the pelvis tipped forward: the mistake to show
def couch(u):
    lean,ext=-(34-31*u),-(1+11*u); R=stand(); turn(R,['pelvis'],rz(.45*lean+7*u-30*ARCH)); turn(R,['lumbar'],rz(.75*lean+3*u-9*ARCH)); turn(R,['thorax']+ARM('R')+ARM('L'),rz(lean+12*ARCH)); turn(R,['neck'],rz(.6*lean)); turn(R,['head'],rz(.35*lean))
    turn(R,['femurR'],rz(ext)); turn(R,['tibiaR'],rz(-152)); turn(R,['footR'],rz(-181)); turn(R,['femurL'],rz(88)); turn(R,['tibiaL'],rz(0)); D=rotations(R,None); P=fk(D,np.zeros(3)); kn=P[IDX['lowerleg01.R']]
    P=P+np.array([0,FL+PADH+5.6,kn[2]])-kn; X=deform(D,P); q=(np.abs(X[:,0]-P[IDX['lowerleg01.R']][0])<14)&(np.linalg.norm(X-P[IDX['lowerleg01.R']],axis=1)<14); P=P+np.array([0,FL+PADH-.8-X[q][:,1].min(),0])
    leg_to(D,P,'.L',np.array([_B.get('front',43.),FL+AY,-11.])); foot_flat(D,'.L',6); P=fk(D,P[IDX['root']])
    k=P[IDX['lowerleg01.L']]; h=P[IDX['upperleg01.L']]; t=unit(k-h)
    for s,q,z in(('.L',.80,-2.5),('.R',.62,3.5)):      # both hands flat on the front thigh
        c=h+q*(k-h)+np.array([0,8.2,z]); H=HAND[s]; hd=unit(t+np.array([0,0,-.35 if s=='.R' else .25])); set_hand(D,s,hd,(0,-1,0)); wr=c-D['wrist'+s]@(H['hd']*H['len']*.9); P=hand_on(D,P,s,wr,hd,(0,-1,0),(-.5,-.2,1.2 if s=='.R' else -1.2),(6,16,10,4,4))
    a=P[IDX['foot.R']]; X=deform(D,P); w=WB[:,IDX['foot.R']]>.6; sh=X[(np.argmax(WB,1)==IDX['lowerleg01.R'])|(np.argmax(WB,1)==IDX['lowerleg02.R'])]; seat=float(X[w][:,1].min()+.5); fr=float(sh[np.abs(sh[:,1]-seat+3)<3][:,0].min()+.5); print('LOG couch seat',round(seat-FL,1),'front',round(fr,1),'knee',P[IDX['lowerleg01.L']].round(1),'ankle',P[IDX['foot.L']].round(1)); return D,P,[('couch',fr,seat),('cushion',P[IDX['lowerleg01.R']][0],P[IDX['lowerleg01.R']][2]),('chair',P[IDX['foot.L']][0]+CHAIR[0],CHAIR[1],FL+CHAIR[2])]
_df=deform
def deform(D,P):      # a bent knee keeps its size: plain skinning drags the front of it in behind the joint, so that skin is turned round the joint instead
    X=_df(D,P); mv=np.zeros_like(X)
    for s in('.L','.R'):
        k=IDX['lowerleg01'+s]; F,T=D['upperleg02'+s],D['lowerleg01'+s]; bend=np.degrees(np.arccos(np.clip((np.trace(F.T@T)-1)/2,-1,1)))
        if bend<20: continue
        v0=RESTB-HEADS[k]; r0=np.linalg.norm(v0,axis=1); q=np.where((r0<15)&(v0[:,0]>-1))[0]; lo_=WB[q][:,[IDX['lowerleg01'+s],IDX['lowerleg02'+s]]].sum(1); hi_=WB[q][:,[IDX['upperleg01'+s],IDX['upperleg02'+s]]].sum(1); t=lo_/np.maximum(lo_+hi_,1e-6)
        B=np.array([slerp(F,T,x) for x in np.linspace(0,1,21)]); g=t*20; i=np.minimum(g.astype(int),19); f=(g-i)[:,None]; y=(1-f)*np.einsum('nij,nj->ni',B[i],v0[q])+f*np.einsum('nij,nj->ni',B[i+1],v0[q])+P[k]
        w=np.clip((v0[q,0]+1)/4,0,1)*np.clip((15-r0[q])/6,0,1)*min(1,(bend-20)/40); mv[q]=(y-X[q])*w[:,None]
    for _ in range(4): mv=.4*mv+.6*nbr(mv)
    return X+mv
_I={}; GRIP=[.60,(74,14,8,40,2)]; SWAY=-8.; TIP={'spine05':1.,'spine04':2.,'spine03':4.,'spine02':6.,'spine01':6.,'neck01':4.,'neck02':2.}      # on one leg his weight goes over the standing foot and a little towards the chair: cm, degrees
def lean_(k): a=np.radians(TIP.get(k,0)); return np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]])
def couchin(u):      # getting into the stretch: stood with one foot up behind (0), that knee lowered onto the cushion (.55), the other foot stepped forward (1, where couch(0) starts)
    if not _I: _I['E']=couch(0)
    D1,P1,pr=_I['E']; ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x))); a,b=ez(u/.55),ez((u-.55)/.25); D={k:v.copy() for k,v in D1.items()}; rt=IDX['root']
    N=rotations(stand(),None); trunk_=['root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head','pelvis.L','pelvis.R']
    for k in trunk_: D[k]=slerp(lean_(k)@rz(-6 if k in trunk_[3:6] else 0)@N[k],D1[k],a)
    arms=[k for k in D if k.endswith(('.L','.R')) and k.startswith(('clavicle','shoulder','upperarm','lowerarm','wrist','meta','finger'))]
    for k in arms: D[k]=D[ 'spine01']@N[k]
    for k in arms:      # the free arm hangs clear of his thigh
        if k.endswith('.R') and k.startswith(('upperarm','lowerarm','wrist','meta','finger')): D[k]=np.array([[1,0,0],[0,.985,.174],[0,-.174,.985]])@D[k]
    aR,aL=P1[IDX['foot.R']],P1[IDX['foot.L']]; x0=aL[0]-19.; hip=lambda P,s:P[IDX['upperleg01'+s]]; h1=(hip(P1,'.L')+hip(P1,'.R'))/2; h0=np.array([x0-9,aL[1]+np.sqrt((.985*(SEG['.L']+SEG2['.L']))**2-81-9),SWAY])
    h=(1-a)*h0+a*h1; P=fk(D,P1[rt]); P=fk(D,P1[rt]+h-(hip(P,'.L')+hip(P,'.R'))/2); fl=aL.copy(); fl[0]=x0+19*b; fl[1]+=5*np.sin(np.pi*b)
    leg_to(D,P,'.R',aR+np.array([0,1.1*(1-a)+.9*np.sin(np.pi*a),0])); leg_to(D,P,'.L',fl); P=fk(D,P[rt]); w=ez((u-.36)/.28)
    wL=ez((u-.78)/.22); r_=pr[2]; rail=np.array([x0+13.,r_[3]+1.6,r_[2]])      # the left hand holds the chair until the front foot has stepped forward (.8)
    HL=dict(hd=unit(np.array([.25,-.12,-1.])),pn=np.array([0,-1.,0]))
    def hold(D,P): H=HAND['.L']; set_hand(D,'.L',HL['hd'],HL['pn']); wr=rail-D['wrist.L']@(H['hd']*H['len']*GRIP[0])+np.array([0,1.4,0]); _I['want']=wr; return hand_on(D,P,'.L',wr,HL['hd'],HL['pn'],(-.8,-.5,-.6),GRIP[1])
    HB=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.endswith('.L') and n.startswith(('meta','wrist'))])      # the palm rests on the rail, the fingers close over the far side
    for _ in range(3):      # settled onto the rail: neither floating nor sunk in
        P=hold(D,P); q=deform(D,P)[HB]; q=q[(np.abs(q[:,2]-r_[2])<1.7)&(np.abs(q[:,0]-r_[1])<21)]
        if len(q): rail[1]-=q[:,1].min()-r_[3]+.3
    P=hold(D,P); _I['miss']=float(np.linalg.norm(P[IDX['wrist.L']]-_I['want']))      # over 1 cm: the rail is out of his reach
    if max(w,wL)>0:      # the hands come to the front thigh, the right on the way down
        Q={k:v.copy() for k,v in D.items()}; P2=P.copy(); k=P[IDX['lowerleg01.L']]; h_=hip(P,'.L'); t=unit(k-h_); up=unit(np.cross(np.array([0,0,1.]),t)); up=up if up[1]>0 else -up
        for s,q,z in(('.L',.80,-2.5),('.R',.62,3.5)):
            c=h_+q*(k-h_)+up*8.2+np.array([0,0,z]); H=HAND[s]; hd=unit(t+np.array([0,0,-.35 if s=='.R' else .25])); set_hand(Q,s,hd,-up); wr=c-Q['wrist'+s]@(H['hd']*H['len']*.9); P2=hand_on(Q,P2,s,wr,hd,-up,(-.5,-.2,1.2 if s=='.R' else -1.2),(6,16,10,4,4))
        W0,W1=[{s:q[IDX['wrist'+s]].copy() for s in('.L','.R')} for q in(P,P2)]
        for n in arms: D[n]=slerp(D[n],Q[n],w if n.endswith('.R') else wL)
        P=fk(D,P[rt]); g=max(np.sin(np.pi*w),np.sin(np.pi*wL))      # each hand swings round in front, not across the body
        if g>.01:
            for s,z,w_ in[q for q in(('.L',-1,wL),('.R',1,w)) if q[2]>0]: arm_to(D,P,s,W0[s]+(W1[s]-W0[s])*w_+np.sin(np.pi*w_)*np.array([9.,7.,(16 if z>0 else 3)*z]),pole=np.array([-.5,-.2,1.2*z])); P=fk(D,P[rt])
    return D,P,pr
_U={}
def couchup(u):      # before that: stood on both feet with a hand on the chair (0), the back foot lifted, heel towards the seat of his trousers, and laid on the sofa, top of the foot down (1, where couchin(0) starts)
    if not _U: _U['E']=couchin(0); couchup(0)
    D1,P1,pr=_U['E']; ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x))); rt=IDX['root']; N=rotations(stand(),None); D={k:v.copy() for k,v in D1.items()}; t=ez(u); foot=P1[IDX['foot.L']]
    for k in('root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head','pelvis.L','pelvis.R'): D[k]=slerp(lean_(k)@N[k],D1[k],t)
    hip=lambda P,s:P[IDX['upperleg01'+s]]; h1=(hip(P1,'.L')+hip(P1,'.R'))/2; h0=np.array([foot[0]-3.,foot[1]+.985*(SEG['.L']+SEG2['.L']),-5.])
    P=fk(D,P1[rt]); P=fk(D,P1[rt]+(1-t)*h0+t*h1-(hip(P,'.L')+hip(P,'.R'))/2)
    # the back leg: thigh and shin turn from standing to where they end, by way of a knee lifted forward and folded, so the toes pass over the edge of the seat
    b,c=np.sin(np.pi*min(1,max(0,u))**.62)**1.5,np.sin(np.pi*min(1,max(0,u)))**1.5; k_=ez((u-.06)/.76); f_=ez((u-.45)/.5)
    for n in('upperleg01.R','upperleg02.R'): D[n]=rz(LIFT[0]*b)@slerp(N[n],D1[n],k_)
    for n in('lowerleg01.R','lowerleg02.R'): D[n]=rz(-LIFT[1]*c)@slerp(N[n],D1[n],k_)
    r0,r1=N['lowerleg02.R'].T@N['foot.R'],D1['lowerleg02.R'].T@D1['foot.R']; D['foot.R']=D['lowerleg02.R']@slerp(r0,r1,f_)
    leg_to(D,P,'.L',foot); P=fk(D,P[rt])
    g=1-ez(u/.3); n1=D['foot.R'].copy(); foot_flat(D,'.R'); D['foot.R']=slerp(n1,D['foot.R'],g)
    if not 'd' in _U: _U['d']=np.array([foot[0]-1,FL+AY,9.])-P[IDX['foot.R']] if u<=0 else np.zeros(3)
    leg_to(D,P,'.R',P[IDX['foot.R']]+g*_U['d']); P=fk(D,P[rt])
    X=deform(D,P); q=X[np.argmax(WB,1)==IDX['foot.R']]; e=ez(u/.12)*2+FL; cu=pr[1]; o_=q[(np.abs(q[:,0]-cu[1]-1)<17)]      # never into the floor or the cushion
    up=max(0,e-q[:,1].min(),FL+PADH+1.5-o_[:,1].min() if len(o_) and u>.1 else 0)
    if up>0: leg_to(D,P,'.R',P[IDX['foot.R']]+np.array([0,up,0])); P=fk(D,P[rt])
    w=P1[IDX['wrist.L']]; arm_to(D,P,'.L',w,pole=np.array([-.8,-.5,-.6])); W_=D1['wrist.L']      # the hand stays put on the chair
    for n in D:
        if n.endswith('.L') and n.startswith(('wrist','meta','finger')): D[n]=D1[n].copy()
    P=fk(D,P[rt]); settle(D,P,'.L'); return D,fk(D,P[rt]),pr
LIFT=(34.,30.)
def rounded(u):      # the bottom of the deadlift going wrong
    global ROUND
    ROUND=u
    try: return pose('rdl',mixF('rdl',1))
    finally: ROUND=0.
def slumped(u):      # standing ready: shoulders hanging forward (0), then drawn back and down (1), a touch past how he stands
    global SLUMP
    if 'off' not in _R: pose('rdl',mixF('rdl',40))
    SLUMP=1.-1.1*u
    try: return pose('rdl',mixF('rdl',40))
    finally: SLUMP=0.
STRAY=(12,22.)      # where on the way down (step), and how far (cm)
def strayed(u):      # half way down, the weights drifting away from his legs
    global DRIFT
    if 'off' not in _R: pose('rdl',mixF('rdl',40))
    DRIFT=STRAY[1]*u
    try: return pose('rdl',mixF('rdl',STRAY[0]))
    finally: DRIFT=0.
def arched(u):      # the top of the stretch going wrong
    global ARCH
    ARCH=u
    try: return couch(1.)
    finally: ARCH=0.
def toohigh(u):      # the top of the bridge going wrong
    global TOOHIGH
    TOOHIGH=u
    try: return bridge(1.)
    finally: TOOHIGH=0.
MOVES={'bridge':bridge,'toohigh':toohigh,'couch':couch,'couchin':couchin,'couchup':couchup,'rounded':rounded,'slumped':slumped,'strayed':strayed,'arched':arched}
