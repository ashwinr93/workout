# pigeon.py: pigeon pose, a hold on the floor. Read at the end of moves.py, after cross.py. Every name of its own starts with pg.
# He faces +x. His right leg is the front one: folded, lying on its outer side, the knee ahead and out, the heel ahead of the other hip. His left leg lies straight back.
# The front leg is given by where its ankle goes (pg_leg finds the knee), the back one by four numbers on its way round (pg_turned). In both the knee is a hinge: every turn is at the hip.
PG_MAT=('mat',-122,116,64)
PG_GIVE=.4      # how far knees, shins and feet press into the mat, cm
PG_SEAT,PG_HIP=9.6,15.      # the middle of his hip joints above the floor: sat down, and in the hold, cm
PG_SIT=(24.,24.,20.,8.,2.)      # how far his pelvis, lower back, chest, neck and head lean, degrees (- forward): sat, a little weight on the hands behind him
PG_UPRIGHT=(6.,4.,2.,-2.,-4.)      # sat up while the other leg goes out to his side
PG_OVER=(-40.,-32.,-26.,-14.,-6.)      # over his hands while the leg goes back
PG_LEAN=(-34.,-20.,-12.,-5.,0.)      # the hold, tall: as tall as his arms let him (pg_bow)
PG_FOLD=(-64.,-66.,-62.,-52.,-42.)      # folded over the front leg
PG_ANK=(24.,-16.)      # the front ankle from the middle of his hips: ahead, and across (- to his left), cm
PG_FOOT=(38.,6.)      # the front foot: how far it points, and how far its sole turns up, degrees
PG_STAND=((45.,17.),(48.,-26.))      # sat with both knees up: where the two ankles stand
PG_BZ=-12.      # the back leg's line on the mat, cm from the middle
PG_SIDE=(76.,0.,92.)      # the back leg half way round, lying out to his side: which way its thigh points (0 ahead, 90 out, 180 behind), how far the leg is turned (-90 kneecap up, 0 inner side down, 90 kneecap down), and its knee's bend, degrees
PG_BEHIND=((-19.,29.,40.,1.),(-19.,-29.,40.,1.))      # his hands, right and left, sat: each wrist ahead of the middle of his hips, across, and how far its fingers point out, degrees
PG_HANDS=((25.,36.,6.,1.),(32.8,-29.6,3.,1.))      # the hold, tall: either side of the front leg
PG_FAR=((84.,25.,3.,0.),(86.,-23.,3.,0.))      # folded: walked forward
PG_ELB=30.      # how far out his elbows point, degrees
PG_DROP=8.; PG_LONG=1.      # propped on straight arms: how far his collarbones come down, degrees, and how much further than an arm that looks straight his elbows are from locked, cm
_PG={}
pg_e=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
pg_mix=lambda a,b,t:tuple((1-t)*np.array(a,float)+t*np.array(b,float))
pg_big=np.argmax(WB,1)
def pg_own(s,*b): return np.isin(pg_big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)])
pg_near=lambda b,r:np.linalg.norm(RESTB-HEADS[IDX[b]],axis=1)<r
PG_KN={s:pg_own(s,'lowerleg01','upperleg02')&pg_near('lowerleg01'+s,11) for s in('.R','.L')}
PG_FT={s:pg_own(s,'foot')|(pg_own(s,'lowerleg02')&pg_near('foot'+s,9)) for s in('.R','.L')}
def pg_low(D,P,m): return float(skin(D,P,RESTB[m],WB[m])[:,1].min()-FL)
def pg_trunk(lean,roll=0.,yaw=0.,side=0.,twist=0.):      # lean: five parts; roll: his pelvis tipped, + his left hip up; yaw: turned to his right; side: how much of the roll his chest keeps; twist: his chest and head turned to his right over still hips
    R=stand(); g=lambda l,r,t:ry(-t)@rx(r)@rz(l); pe,lu,tx,ne,he=lean
    turn(R,['pelvis'],g(pe,roll,yaw)); turn(R,['lumbar'],g(lu,roll*(.5+.5*side),yaw*.6+twist*.35)); turn(R,['thorax']+ARM('R')+ARM('L'),g(tx,roll*side,yaw*.3+twist)); turn(R,['neck'],g(ne,roll*side*.5,yaw*.15+twist*1.3)); turn(R,['head'],g(he,roll*side*.3,twist*1.6)); return rotations(R,None)
def pg_body(hip,lean,**k):      # his trunk, the middle of his two hip joints put at hip (its height from the floor)
    D=pg_trunk(lean,**k); P=fk(D,np.zeros(3)); m=(P[IDX['upperleg01.R']]+P[IDX['upperleg01.L']])/2; D['pg']=np.ones(1); return D,fk(D,np.array([hip[0],FL+hip[1],hip[2]])-m)
# ---- the legs
def pg_bones(D,s,f1,f2,foot):      # f1, f2: thigh and shin, each (its front, up along it, across); the top of the thigh shares its turn
    fe,ti=f1@A0['fem'+s],f2@A0['tib'+s]; e=unit(head('lowerleg01'+s)-head('upperleg01'+s)); R=D['pelvis'+s]; sw=aim(R,R@e,fe@e)
    D['upperleg01'+s]=slerp(sw,fe,.5); D['upperleg02'+s]=fe; D['lowerleg01'+s]=D['lowerleg02'+s]=ti; D['foot'+s]=foot(ti)
def pg_leg(D,P,s,A,pole,foot,face=None):      # one leg, its ankle at A, the knee towards pole; face: which way the kneecap looks when the leg is so straight that its bend can't say
    H=P[IDX['upperleg01'+s]]; l1,l2=SEG[s],SEG2[s]; Hv=H.copy(); A=np.array(A,float)
    for i in range(5):
        n=unit(A-Hv); L=min(np.linalg.norm(A-Hv),l1+l2-.02); c=(l1*l1+L*L-l2*l2)/(2*l1*L); r=l1*np.sqrt(max(0,1-c*c)); m=unit(pole-(pole@n)*n); k=Hv+l1*c*n+r*m; X=lambda y,v:unit(v-(v@y)*y); y1,y2=unit(Hv-k),unit(k-A); q=m if face is None else unit(face); f1,f2=hn_frame(X(y1,q),y1),hn_frame(X(y2,q),y2)
        pg_bones(D,s,f1,f2,foot); Hv=Hv-(A-fk(D,P[IDX['root']])[IDX['foot'+s]])
    _PG['f'+s]=(f1,f2); return fk(D,P[IDX['root']])
pg_ft=lambda s,pf,inv:lambda ti:ti@A0['tib'+s].T@rx(inv*(1. if s=='.R' else -1.))@rz(-pf)@A0['foot'+s]      # a foot from its shin: pointed pf, its sole turned in by inv, degrees
def pg_sat(D,P,s):      # a leg with its knee up and its foot flat on the mat
    sg=1. if s=='.R' else -1.; x,z=PG_STAND[0 if sg>0 else 1]; F=hn_down(s,sg*8.,0.); V=hn_sole(s)[0]; ay=-PG_GIVE-(V@F.T)[:,1].min(); return pg_leg(D,P,s,np.array([x,FL+ay,z]),unit(np.array([0,1.,.10*sg])),lambda ti:F)
def pg_front(D,P,w=1.):      # the front leg, from its knee up and its foot flat (0) to folded, lying on the mat (1): ankle and knee let down until their skin rests on it
    s='.R'
    if w<1:
        P0=pg_sat(D,P,s); A_s=P0[IDX['foot'+s]].copy(); rel0=D['lowerleg01'+s].T@D['foot'+s]; n=unit(A_s-P[IDX['upperleg01'+s]])
        if w<=0: return P0
    rel1=pg_ft(s,*PG_FOOT)(EYE3); rel=rel1 if w>=1 else slerp(rel0,rel1,pg_e(w*1.1)); e=pg_e(w); ax,az=PG_ANK; lift=1.2*np.sin(np.pi*e)
    if w<1: ax,az=(1-e)*np.array([A_s[0],A_s[2]])+e*np.array([ax,az])
    ay,a=5.7,99.; y=np.array([0,1.,0]); H=P[IDX['upperleg01'+s]]
    def at(a): A_=np.array([ax,FL+ay+lift,az]); n=unit(A_-H); return pg_leg(D,P,s,A_,about(n,a)@unit(y-(y@n)*n),lambda ti:ti@rel)
    for i in range(7):      # the knee rests on the mat at the end of its fall only: before that it is part of the way round
        Q=at(a); g=pg_low(D,Q,PG_KN[s])+PG_GIVE; Q2=at(a+2.); k=(pg_low(D,Q2,PG_KN[s])+PG_GIVE-g)/2.; a=min(125.,max(40.,a-g/(k if abs(k)>.05 else -.5))); Q=at(a); ay-=pg_low(D,Q,PG_FT[s])+PG_GIVE
    if w<1:
        a1=a; a=6.+(a1-6.)*pg_e(w*1.06)
        for i in range(4): Q=at(a); ay-=pg_low(D,Q,PG_FT[s])+PG_GIVE-lift
    return at(a)
def pg_turned(D,P,s,az,el,ro,ka,rel):      # the other leg as four numbers: which way the thigh points and its slope up, the leg's turn, the knee's bend (as PG_SIDE says); rel: the foot as its shin sees it
    a,e,r,k=np.radians((az,el,ro,ka)); t=np.array([np.cos(e)*np.cos(a),np.sin(e),-np.cos(e)*np.sin(a)]); f=np.array([np.sin(a),0,np.cos(a)]); d=np.array([0,-1.,0]); d=unit(d-(d@t)*t); u,y=np.cos(r)*f+np.sin(r)*d,-t; f1=hn_frame(u,y); f2=hn_frame(u*np.cos(k)-y*np.sin(k),y*np.cos(k)+u*np.sin(k))
    pg_bones(D,s,f1,f2,lambda ti:ti@rel); return fk(D,P[IDX['root']])
def pg_read(D,s):      # those numbers, read off a leg that is already in place
    f1,f2=_PG['f'+s]; t=-f1[:,1]; el=np.degrees(np.arcsin(t[1])); az=np.degrees(np.arctan2(-t[2],t[0])); a=np.radians(az); f=np.array([np.sin(a),0,np.cos(a)]); d=np.array([0,-1.,0]); d=unit(d-(d@t)*t); u=f1[:,0]; return np.array([az,el,np.degrees(np.arctan2(u@d,u@f)),np.degrees(np.arctan2(f2[:,1]@u,f2[:,1]@f1[:,1]))]),D['lowerleg01'+s].T@D['foot'+s]
def pg_straight(D,P):      # the back leg lying straight back, kneecap and top of the foot on the mat
    s='.L'; H=P[IDX['upperleg01'+s]]; L=SEG[s]+SEG2[s]-.25; ay,pf=5.2,63.; down=np.array([0,-1.,0]); f=pg_own(s,'foot'); mx=RESTB[f][:,0].max(); toe=f&(RESTB[:,0]>mx-5); ins=f&(RESTB[:,0]<mx-9)
    for _ in range(9): dy=FL+ay-H[1]; dz=PG_BZ-H[2]; A=np.array([H[0]-np.sqrt(L*L-dy*dy-dz*dz),FL+ay,PG_BZ]); Q=pg_leg(D,P,s,A,down,pg_ft(s,pf,0.),down); t,i=pg_low(D,Q,toe),pg_low(D,Q,ins); pf-=np.degrees(np.arctan((t-i)/11.))*.8; ay-=min(t,i)+PG_GIVE
    return Q
def pg_back(D,P,w=2.,slope=None):      # the other leg: knee up, foot flat (0); lying out to his side, its inner side down (1); straight back (2). In between its lowest point keeps to the mat; slope: the thigh's slope, if it is already known
    s='.L'
    if w>=2: return pg_straight(D,P)
    if w<=0: return pg_sat(D,P,s)
    n1=np.array([PG_SIDE[0],-8.,PG_SIDE[1],PG_SIDE[2]]); r1=pg_ft(s,30.,4.)(EYE3); low=pg_own(s,'lowerleg','foot')|PG_KN[s]
    if w<=1:
        if 'up' not in _PG: h,roll,lean,_,_=pg_clock(PG_GO); D0,P0=pg_body((0.,h,0.),lean,roll=roll,side=.3); pg_sat(D0,P0,s); _PG['up']=pg_read(D0,s)      # as the leg is when it sets off
        n0,r0=_PG['up']; az=pg_e(w*1.25); e=pg_e(w); q=np.array([n0[0]+(n1[0]-n0[0])*az,n0[1]+(n1[1]-n0[1])*e,n0[2]+(n1[2]-n0[2])*pg_e(w*1.1),n0[3]+(n1[3]-n0[3])*e]); rel=slerp(r0,r1,e); up=2.*np.sin(np.pi*w)
    else: pg_straight(D,P); n2,r2=pg_read(D,s); v=w-1; q=np.array([n1[0]+(n2[0]-n1[0])*pg_e(v),n1[1]+(n2[1]-n1[1])*pg_e(v),n1[2]+(n2[2]-n1[2])*pg_e((v-.25)/.7),n1[3]+(n2[3]-n1[3])*pg_e(v*1.12)]); rel=slerp(r1,r2,pg_e((v-.2)/.8)); up=0.
    if slope is not None: q[1]=slope; return pg_turned(D,P,s,*q,rel)
    for _ in range(9):      # the slope of the thigh, until the lowest of knee, shin and foot rests on the mat
        Q=pg_turned(D,P,s,*q,rel); g=pg_low(D,Q,low)+PG_GIVE-up; Q=pg_turned(D,P,s,q[0],q[1]+1.,*q[2:],rel); k=pg_low(D,Q,low)+PG_GIVE-up-g; q[1]-=max(-9.,min(9.,g/(k if k>.15 else .5)))
    _PG['slope']=q[1]; return pg_turned(D,P,s,*q,rel)
# ---- the hands
PG_TENT=(22.,(6.,16.,4.),4.)      # a hand up on its fingertips, the palm off the mat: how far it slopes down from the wrist, how much each joint of the middle finger bends, and how far the hand tips to its little finger's side, degrees
PG_SHORT={2:(4.,-6.,0.),3:(0.,0.,0.),4:(2.,-3.,0.),5:(8.,-10.,0.)}      # and how the other fingers' joints differ: the shorter ones bend more at the knuckle and stay straighter
def pg_tent(s):      # that hand, worked out once, as bd_flat gives the flat one: each bone's turn, the hand's own turn, how high the wrist is. The other fingers bend until their tips are as low as the middle one's, the thumb swings down to the mat too
    if ('tent',s) in _PG: return _PG['tent',s]
    H=HAND[s]; a=np.radians(PG_TENT[0]); W_=basis((np.cos(a),-np.sin(a),0),(-np.sin(a),-np.cos(a),0))@basis(H['hd'],H['pn']).T; W_=rx(PG_TENT[2]*(1. if s=='.R' else -1.))@W_; ax=np.cross(H['hd'],H['pn']); D=rotations(stand(),None); E=easy_hand(s,.4); w=IDX['wrist'+s]; f=su_spread(s); F=su_skin(s); own=F['W'].argmax(1); tm=pg_own(s,'finger1')
    for n,m in E.items(): D[n+s]=W_@m
    P=fk(D,np.zeros(3)); X0=skin(D,P); tr=lambda d:min((about(H['pn'],d),about(H['pn'],-d)),key=lambda q:abs(np.degrees(np.arctan2((q@H['hd'])@ax,(q@H['hd'])@H['hd']))+d)); c={i:np.cumsum(np.add(PG_TENT[1],PG_SHORT[i])) for i in PG_SHORT}
    def low(i,e):
        for k in range(3): D[f'finger{i}-{k+1}{s}']=W_@about(ax,c[i][k]+e)@tr(.15*f[i])
        return P[w][1]-su_fingers(D,P,X0)[F['v'][own==i-2]][:,1].min()
    y=low(3,0.)
    for i in(2,4,5):      # how far down each finger points
        g=np.array([low(i,e) for e in range(-40,41,4)]); e=np.arange(-40,41,4)[:g.argmax()+1]; e=float(np.interp(y,g[:len(e)],e)); print('LOG pigeon finger',i,s,'bends by',round(e),'more, and is off the mat by',round(float(y-low(i,e)),2))
    th=[D[f'finger1-{k}{s}'].copy() for k in(1,2,3)]
    def thumb(e):
        for k in(1,2,3): D[f'finger1-{k}{s}']=about(np.array([0,0,-1.]),e)@th[k-1]
        Q=fk(D,np.zeros(3)); return Q[w][1]-skin(D,Q)[tm][:,1].min()
    g=np.array([thumb(e) for e in range(0,61,4)]); e=min(45.,float(np.interp(y-.3,g[:g.argmax()+1],np.arange(0,61,4)[:g.argmax()+1]))); z=thumb(e); print('LOG pigeon fingertips',s,'wrist up',round(float(y),1),'thumb swings',round(e),'and is off the mat by',round(float(y-z),1))
    _PG['tent',s]=({n:W_.T@D[n+s] for n in SUHA},W_,y); return _PG['tent',s]
def pg_hand(s,v):      # a hand between flat on the mat (0) and up on its fingertips (1)
    if v<=0: return bd_flat(s)
    if v>=1: return pg_tent(s)
    (F,W,y),(G,V,z)=bd_flat(s),pg_tent(s); return {n:slerp(F[n],G[n],v) for n in F},slerp(W,V,v),(1-v)*y+v*z
pg_v=lambda wr:wr[3] if len(wr)>3 else 0.
def pg_reach(D,P,s,wr,pole):      # his arm to a wrist, the shoulder blade going with it: from propped up on it, the collarbone down, to reaching far ahead; never longer than an arm that looks straight
    sg=1. if s=='.R' else -1.; L=long_arm(P,s)-PG_LONG
    for _ in range(6):
        H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); v=wr-H; n=np.linalg.norm(v); w=wr if n<=L else H+v*L/n; f=pg_e((v[0]-10.)/30.); k=ik2(H,w,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); P=arm_set(D,P,s,unit(k-H),unit(w-k),.3*f+.05); D['clavicle'+s]=D['spine01']@rx(sg*PG_DROP*(1-f)); P=fk(D,P[IDX['root']])
    return P
def pg_arm(D,P,s,wr,up=0.,ease=0.):      # a hand on the mat, flat, its wrist at (ahead, across), its fingers pointing out by the third number, up on its fingertips by the fourth (0 to 1); up: off the mat, cm; ease: how far it has let go of being flat. Lifted, its fingers hang a little, never into the mat
    sg=1. if s=='.R' else -1.; F,W0,y=pg_hand(s,pg_v(wr)); ax=unit(ry(-sg*wr[2])@np.array([0,0,1.])); W0=about(ax,-np.degrees(np.arcsin(min(.42,max(0.,up)/30.))))@ry(-sg*wr[2])@W0; E=easy_hand(s,.4); a=np.radians(PG_ELB); p=unit(np.array([-np.cos(a),-.25,sg*np.sin(a)])); P=pg_reach(D,P,s,np.array([wr[0],FL+y-BD_HGIVE+up,wr[1]]),p)
    for n,m in F.items(): D[n+s]=W0@(slerp(m,E.get(n,m),ease) if ease>0 else m)
    settle(D,P,s); return fk(D,P[IDX['root']])
def pg_carry(a,b,w,high,out=0.,wait=0.,land=1.):      # a hand on its way from a to b: lifted, let go, set down again; before wait, and after land, parts of its time, it only goes up or down
    e=pg_e((w-wait)/(land-wait)); w=pg_e(w); h=np.sin(np.pi*w) if 0<w<1 else 0.; q=(1-e)*np.array(a,float)+e*np.array(b,float); q[1]+=out*h; return dict(wr=q,up=high*h,ease=.6*h)
def pg_hands(D,P,r,l):
    for s,q in(('.R',r),('.L',l)): P=pg_arm(D,P,s,**(q if isinstance(q,dict) else dict(wr=q)))
    return P
PG_SLACK=1.3      # and how much nearer than that a hand ahead of him is, cm
def pg_bow(hip,lean,hands,**k):      # his back leaned on as far as it takes for both hands to reach the mat with soft elbows; his hips and his head stay as they are
    lean=np.array(lean,float); q=[h if isinstance(h,dict) else dict(wr=h) for h in hands]; b=0.; way=np.array([0,-.75,-1.,-.35,0.])
    def short(b):
        D,P=pg_body(hip,lean+way*b,**k); m=-9.
        for s,h in zip(('.R','.L'),q): w=np.array([h['wr'][0],FL+pg_hand(s,pg_v(h['wr']))[2]-BD_HGIVE+h.get('up',0.),h['wr'][1]]); P=pg_reach(D,P,s,w,np.array([-.9,-.25,0])); S=P[IDX['upperarm01'+s]]; f=min(1.,max(0.,(h['wr'][0]-4.)/12.)); m=max(m,(np.linalg.norm(w-S)-long_arm(P,s)+PG_LONG+PG_SLACK+9.)*f-9.)
        return m
    m0=short(0.)
    if m0<=0: return tuple(lean)
    lo,hi=0.,30.
    for _ in range(9): b=(lo+hi)/2; lo,hi=(b,hi) if short(b)>0 else (lo,b)
    return tuple(lean+way*hi)
def pg_even(key,f,u,wide=.03,n=100):      # his lean over a move from 0 to 1, pg_bow's part in it included: worked out once, and smoothed so that he never starts or stops leaning with a jerk; both ends stay as they are
    if key not in _PG:
        r=np.array([f(x) for x in np.linspace(0,1,n+1)]); m=int(3*wide*n)+1; k=np.exp(-.5*(np.arange(-m,m+1)/(wide*n))**2); k/=k.sum(); _PG[key]=np.array([np.convolve(np.pad(r[:,i],m,mode='reflect',reflect_type='odd'),k,'valid') for i in range(r.shape[1])]).T
    q=_PG[key]; x=min(1.,max(0.,u))*n; i=min(n-1,int(x)); return tuple(q[i]*(1-x+i)+q[i+1]*(x-i))
def pg_at(hip=(0.,PG_HIP,0.),lean=PG_LEAN,hands=PG_HANDS,front=1.,back=2.,slope=None,bow=True,**k):
    D,P=pg_body(hip,pg_bow(hip,lean,hands,**k) if bow else lean,**k); P=pg_front(D,P,front); P=pg_back(D,P,back,slope); return D,pg_hands(D,P,*hands),[PG_MAT]
# ---- getting in, one clock for all of it, in seconds
PG_T=13.
PG_GO=3.3      # when the back leg sets off
PG_UP=20.      # his hips lifted a little on his hands while the leg goes back, before they sink
def pg_clock(t):      # where everything is at t: his hips' height and tip, his lean, and how far each leg has got
    g=lambda a,b:pg_e((t-a)/(b-a)); lean=pg_mix(pg_mix(pg_mix(PG_SIT,PG_UPRIGHT,g(3.,5.3)),PG_OVER,g(4.8,7.2)),PG_LEAN,g(9.,12.2)); roll=10.*g(3.,5.4)-10.*g(6.4,8.8)
    h=PG_SEAT+10.8*np.sin(np.radians(roll))+(PG_UP-PG_SEAT)*g(5.6,8.4)-(PG_UP-PG_HIP)*g(9.2,11.6); return h,roll,lean,min(1.,max(0.,(t-.3)/2.6)),min(1.,max(0.,(t-PG_GO)/2.6))+min(1.,max(0.,(t-5.9)/3.1))
def pg_slope(t):      # how the back thigh slopes on its way round, worked out once and smoothed: as the leg's lowest point passes from foot to knee it would jerk
    if 'slopes' not in _PG:
        T=np.arange(PG_GO,9.001,.05); r=[]
        for x in T: h,roll,lean,f,b=pg_clock(x); D,P=pg_body((0.,h,0.),lean,roll=roll,side=.3); pg_back(D,P,min(1.9999,max(1e-4,b))); r.append(_PG['slope'])
        r=np.array(r); k=np.exp(-.5*(np.arange(-9,10)/PG_SMOOTH)**2); k/=k.sum(); q=np.pad(r,9,mode='reflect',reflect_type='odd'); _PG['slopes']=(T,np.convolve(q,k,'valid')); _PG['raw']=r
    return float(np.interp(t,*_PG['slopes']))
PG_SMOOTH=3.
def pg_inhands(t): return pg_carry(PG_BEHIND[0],PG_HANDS[0],(t-3.)/1.9,9.,5.),pg_carry(PG_BEHIND[1],PG_HANDS[1],(t-4.2)/2.7,27.,-4.,.2,.88)
def pg_in(t):
    h,roll,_,f,b=pg_clock(t); k=dict(roll=roll,side=.3)
    def lean(u): q=pg_clock(PG_T*u); return pg_bow((0.,q[0],0.),q[2],pg_inhands(PG_T*u),roll=q[1],side=.3)
    return pg_at((0.,h,0.),pg_even('in',lean,t/PG_T,.02,130),pg_inhands(t),f,b,pg_slope(t) if 0<b<2 else None,False,**k)
def pgin(u): return pg_in(PG_T*u)
# ---- the hold, folding, the mistake
PG_EASE=(1.,2.2)      # each breath in lifts his hips this much, cm, and his chest this much, degrees; each breath out lets them down again
pg_air=lambda lean,u:tuple(np.array(lean)+np.array([.3,.6,1.,.8,.5])*PG_EASE[1]*u)
def pg_breath(u,lean,hands): D,P,q=pg_at((0.,PG_HIP+PG_EASE[0]*u,0.),pg_air(lean,u),hands); D['breath']=np.array(.8*u); return D,P,q
def pghold(u): return pg_breath(u,PG_LEAN,PG_HANDS)
def pgrest(u): return pg_breath(u,PG_FOLD,PG_FAR)
def pgsink(u): return pg_in(9.+4.*u)      # his hips lower, level, and he comes up tall
PG_STEPS=((0.,.30,'.R',0.,.5),(.23,.53,'.L',0.,.5),(.46,.76,'.R',.5,1.),(.69,.99,'.L',.5,1.))      # hand over hand: from when to when, which, and how much of the way
def pg_walkers(u):
    at={'.R':0.,'.L':0.}; up={}
    for a,b,s,f,t in PG_STEPS:
        if u>=b: at[s]=t
        elif u>a: up[s]=(f,t,(u-a)/(b-a))
    w=lambda p,q,x:(*pg_mix(p,q,x)[:3],1. if x<=0 else 0.)      # the first step already sets the hand down flat
    return [pg_carry(w(p,q,up[s][0]),w(p,q,up[s][1]),up[s][2],6.,9. if s=='.R' else 0.) if s in up else np.array(w(p,q,at[s])) for s,p,q in(('.R',PG_HANDS[0],PG_FAR[0]),('.L',PG_HANDS[1],PG_FAR[1]))]
def pgwalk(u): return pg_at(lean=pg_even('walk',lambda x:pg_bow((0.,PG_HIP,0.),pg_mix(PG_LEAN,PG_FOLD,pg_e(x)*.6+x*.4),pg_walkers(x)),u,.06),hands=pg_walkers(u),bow=False)      # from tall to folded
PG_TIP=(9.,-4.)      # tipped: how much higher the front hip is, cm; and how far he leans over to the other side, cm
PG_PAD=(7.5,1.4)      # the cushion's height, and how much higher his hips are once he sits level on it, cm
PG_PADAT=((-6.,37.),(3.5,17.))      # where it lies beside him, and where it goes: ahead, across
PG_PUSH=(3.,13.,-70.); PG_TURN=24.      # his hand on it as he slides it in: its wrist from the cushion's middle, ahead and out, and which way its fingers point (as PG_BEHIND); how far he turns to do it, degrees
pg_onpad=lambda c:dict(wr=np.array([c[0]+PG_PUSH[0],c[1]+PG_PUSH[1],PG_PUSH[2],0.]),up=PG_PAD[0])
def pg_tipped(key,u,f):      # f: how much higher the front hip is, how much higher both, how far over to the other side, the hands, the twist
    def at(u): h,l,z,hd,t=f(u); return (0.,PG_HIP+h/2+l,z),pg_mix(PG_LEAN,(-40.,-27.,-19.,-8.,0.),h/PG_TIP[0]),hd,dict(roll=-np.degrees(np.arcsin(h/21.6)),twist=t)
    def lean(x): p,l,hd,k=at(x); return pg_bow(p,l,hd,**k)
    p,_,hd,k=at(u); return pg_at(p,pg_even(key,lean,u,.05),hd,bow=False,**k)
def pgtip(u):      # the mistake: he tips over to one side, the front hip in the air; that hand comes off the mat and on to the cushion beside him
    def f(u): e=pg_e(u); w=pg_e((u-.15)/.85); q=pg_onpad(PG_PADAT[0]); r=pg_carry(PG_HANDS[0],q['wr'],(u-.15)/.85,9.,3.); r['up']+=q['up']*w; return PG_TIP[0]*e,0.,PG_TIP[1]*e,(r,PG_HANDS[1]),PG_TURN*w
    D,P,k=pg_tipped('tip',u,f); return D,P,k+[('pgpad',*PG_PADAT[0])]
def pgpad(u):      # he slides it in under the raised hip, takes the hand away and settles on it, level
    g=lambda u,a,b:pg_e((u-a)/(b-a)); c=lambda u:pg_mix(*PG_PADAT,g(u,.04,.36))
    def f(u): q=pg_onpad(c(u)); s=g(u,.54,.9); w=(u-.38)/.42; r=pg_carry(q['wr'],PG_HANDS[0],w,7.,12.); r['up']+=q['up']*(1-pg_e(w)); return PG_TIP[0]*(1-s),PG_PAD[1]*s,PG_TIP[1]*(1-s),(r,PG_HANDS[1]),PG_TURN*(1-g(u,.42,.8))
    D,P,k=pg_tipped('pad',u,f); return D,P,k+[('pgpad',*c(u))]
MOVES.update(pgin=pgin,pghold=pghold,pgrest=pgrest,pgsink=pgsink,pgwalk=pgwalk,pgtip=pgtip,pgpad=pgpad)
PG_ALL=('pgin','pghold','pgrest','pgsink','pgwalk','pgtip','pgpad')
_pg_make=make
def make(pr,*a):
    out=_pg_make([q for q in pr if q[0]!='pgpad'],*a)
    for q in pr:
        if q[0]=='pgpad': out+=softbox((q[1]-15.,FL+.1,q[2]-14.),(q[1]+15.,FL+PG_PAD[0]-1.3,q[2]+14.),a[0],3.,1.3,6.5,44)
    return out
_pg_df=deform
PG_EASED=np.exp(-(np.maximum(0,np.abs(RESTB[:,0]+1.)-7.)/3.5)**2-(np.maximum(0,np.abs(RESTB[:,2])-2.5)/2.2)**2-(np.maximum(0,np.abs(RESTB[:,1]+1.)-3.)/2.8)**2)[:,None]*.8      # the skin between his legs: with one thigh far forward and the other far back it pinches into a fold, which shows when that hip is up, so it is eased smooth
def deform(D,P):
    X=_pg_df(D,P)
    if 'pg' not in D: return X
    X=su_hips(D,P,X)
    for _ in range(14): X=X+PG_EASED*(nbr(X)-X)
    X=su_fingers(D,P,X); return np.stack([X[:,0],np.maximum(X[:,1],FL+.12),X[:,2]],1)
def pg_spots(D,P):      # places the marks need: the front knee, shin and heel; a line across his hips, just clear of him in front and behind; the buttock and outer hip of the front leg, the front of the back hip, on the skin; the floor under each hip; the back foot
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; hr,hl=P[IDX['upperleg01.R']],P[IDX['upperleg01.L']]; h=HEADS[IDX['upperleg01.R']]; a=unit(hr-hl); m=(hr+hl)/2; on=lambda x:np.array([x[0],FL,x[2]])
    r={'pgKnee':P[IDX['lowerleg01.R']],'pgAnk':P[IDX['foot.R']],'pgHipR':hr,'pgHipL':hl,'pgHipRF':on(hr),'pgHipLF':on(hl),'pgLevR':m+a*27.,'pgLevL':m-a*27.,'pgGlute':near(h+np.array([-11.,0.,2.])),'pgMid':near(h+np.array([-11.,3.,3.])),'pgOuter':near(h+np.array([-4.,8.,9.])),'pgFront':near(HEADS[IDX['upperleg01.L']]+np.array([6.,0.,-7.])),'pgThigh':near(HEADS[IDX['upperleg01.L']]+np.array([6.,-22.,-7.])),'pgAnkL':P[IDX['foot.L']],'pgKneeL':P[IDX['lowerleg01.L']],'pgHandR':P[IDX['finger3-1.R']],'pgHandL':P[IDX['finger3-1.L']],'pgCrown':P[IDX['head']]+D['head']@np.array([0,20.,0])}
    r['pgKneeTop']=near(HEADS[IDX['lowerleg01.R']]+np.array([8.,.3,-3.5])); r['pgShin']=r['pgKnee']*.5+r['pgAnk']*.5; return {k:np.asarray(v,float) for k,v in r.items()}
