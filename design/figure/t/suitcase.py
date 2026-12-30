# suitcase.py: the suitcase carry, the first exercise that walks. Read at the end of moves.py. Every name of its own starts with sc.
# He faces +x and stays where he is; the floor goes by under him (the kit piece 'scfloor': faint lines across his way), as if the camera walked beside him. One stride, a step with each foot, takes the floor exactly SC_LINES lines on, so the last picture of the stride is the first and the walk can go round for ever. The dumbbell is in his right hand; the other hand is the mirrored film.
# scwalk: one stride (0 to 1), the right heel landing at SC_FROM.
SC_STEP,SC_LINES=40.,2      # how long each step is, cm (heel to heel: small steps), and how many of the floor's lines go by in a stride of two
SC_FROM=.12      # where in a stride of the right leg (0: its heel lands) the film's stride starts
SC_WIDE,SC_TOES=10.8,5.      # each foot from the middle line, cm (right under its hip: any closer and his thighs go into each other, and from the front the feet look crossed); toes turned out, degrees
SC_STANCE=.62      # how much of its stride a foot is on the floor
SC_LEAN=2.      # his chest over his hips, degrees forward
_SC={}; SC_TAU=2*np.pi
sc_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
def sc_curve(ks,x):      # a smooth curve through (where, how much), the same after one whole turn, never past its own highest and lowest places (Fritsch and Carlson's slopes)
    a=np.array(ks,float); t=np.concatenate([a[-2:,0]-1,a[:,0],a[:2,0]+1]); v=np.concatenate([a[-2:,1],a[:,1],a[:2,1]]); h=np.diff(t); d=np.diff(v)/h; m=np.zeros(len(t))
    for i in range(1,len(t)-1):
        if d[i-1]*d[i]>0: w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    x=x%1.; i=int(np.clip(np.searchsorted(t,x)-1,1,len(t)-3)); s=(x-t[i])/h[i]; return float((1+2*s)*(1-s)**2*v[i]+s*(1-s)**2*h[i]*m[i]+s*s*(3-2*s)*v[i+1]+s*s*(s-1)*h[i]*m[i+1])
# ---- one foot, by where it is in its own stride: 0 the heel lands, SC_STANCE the toes leave
SC_PITCH=[(0.,-13.9),(.05,-6.67),(.10,0.),(.37,0.),(.44,1.25),(.50,6.39),(.56,18.24),(.62,37.06),(.68,46.9),(.76,28.21),(.84,4.47),(.90,-1.86),(.96,-9.32)]      # the sole off level: heel up (+), toes up (-), degrees
SC_BEND=[(0.,0.),(.10,0.),(.37,0.),(.44,1.25),(.50,6.39),(.56,18.24),(.62,34.47),(.68,25.8),(.76,6.),(.86,0.)]      # how much of that his toes bend by: all of it while they are on the floor
SC_LIFT=[(0.,0.),(.10,0.),(.62,0.),(.68,.98),(.76,2.1),(.84,2.15),(.90,1.31),(.96,.75)]      # how far the lowest of the foot is off the floor, cm
def sc_sole(s):      # the skin of one foot, from the ball of it
    if ('sole',s) not in _SC: a,b=IU_MTP[s]; _SC['sole',s]=RESTB[WB[:,IDX['foot'+s]]>.6]-(a+b)/2
    return _SC['sole',s]
def sc_foot(D,s,pitch,bend,yaw):      # a foot tipped by pitch, the toes bent back up by bend: iu_foot's, but the toes need not lie flat. Gives the ankle from the ball, and the lowest of the foot and the back of the heel's middle from there
    a=iu_foot(D,s,pitch,yaw); F0,c,ax=D['toes'+s][:3],D['toes'+s][3],D['toes'+s][4]; b=max(0.,bend); G=about(ax,-(pitch-b))@F0; D['toes'+s]=np.vstack([G,c,ax,[b,0,0]]); F=D['foot'+s]
    v=sc_sole(s); fw=np.cross(ax,[0,1.,0]); fw=fw*np.sign(fw[0]); d=(v@F0.T)@fw; t=np.clip((d+IU_BEND[0])/IU_BEND[1],0,1); t=t*t*(3-2*t); y=(1-t)*(v@F.T)[:,1]+t*(v@G.T)[:,1]; return a,float(y.min())
def sc_heel(s):      # the middle of the round of his heel, from the ball of the foot at rest: it rolls there, so that far off the floor
    if ('heel',s) not in _SC: v=sc_sole(s); lo=v[:,1].min(); k=v[(v[:,1]<lo+4.)]; _SC['heel',s]=np.array([k[:,0].min()+3.2,lo+3.2,0.])
    return _SC['heel',s]
def sc_flat(p): return SC_STEP*2*(SC_MID-p)      # where the ball of a foot flat on the floor is, along the way he walks: it goes back as fast as the floor
SC_MID=.405      # when the ball of the foot passes under his hips
def sc_along(s,p):      # the ball of the foot along the way he walks: with the floor while it stands, first rolling over the heel, and swung forward from there to where the heel lands
    p=p%1.
    def over(q): h=sc_heel(s); a=np.radians(min(0.,sc_curve(SC_PITCH,q))); return sc_flat(q)+h[0]+3.2*a-(np.cos(a)*h[0]+np.sin(a)*h[1])
    if p<=.10: return over(p)
    if p<=SC_STANCE: return sc_flat(p)
    T=1-SC_STANCE; x=(p-SC_STANCE)/T; v=-SC_STEP*2*T; e=1e-3; A=over(0.)-sc_flat(SC_STANCE)-v; B=(over(e)-over(0.))/e*T-v; return sc_flat(SC_STANCE)+v*x+(10*A-4*B)*x**3+(7*B-15*A)*x**4+(6*A-3*B)*x**5
# ---- the body over them
SC_HIP=(-1.35,.71,.258)      # his hips over the tallest he could stand, on average, cm; how far they rise and fall either way, twice a stride; and when they are highest after a heel lands
SC_SWAY,SC_TURN,SC_DROP=1.5,(4.,-2.5),1.      # how far his hips go over the foot that stands, cm; how far his hips turn with each step, and his chest the other way; how far the hip of the leg in the air sinks, degrees
SC_ARM=(8.,1.3)      # how far his free arm swings either way, degrees; and the dumbbell, cm
SC_OUT=(11.5,2.2)      # how far the wrist with the dumbbell hangs outside its shoulder joint, so that the weight passes clear of his leg, cm; and how much further when he squats, clear of his knee and his foot
def sc_free(D,P,s,swing=0.,out=14.,low=.25):      # the free arm, loose, a little off his side
    sg=1. if s=='.R' else -1.; P=reach_out(D,P,s,-17.5+swing,17.5+1.25*swing,out,low*out); set_hand(D,s,unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]]),np.array([.25,0,-sg])); settle(D,P,s); su_rest(D,s); return fk(D,P[IDX['root']])
def sc_carry(D,P,low=0.,x=0.,s='.R'):      # the arm that carries, straight down from the shoulder, the hand shut on the dumbbell
    sg=1. if s=='.R' else -1.; L=long_arm(P,s)-.5; o=SC_OUT[0]+SC_OUT[1]*sc_ez(low/.35); P=arm_place(D,P,s,P[IDX['upperarm01'+s]]+np.array([x,-np.sqrt(L*L-o*o-x*x),sg*o]),np.array([-1.,0,.15*sg])); P,db=ip_hold(D,P,s,np.array([1.,0,0])); return P,(*db[:3],(0.,1.,0.),*db[4:])      # a flat side of the dumbbell down, as it lies on the floor
def sc_walk(u,free=0.,arms=True):
    p={'.R':u+SC_FROM,'.L':u+SC_FROM+.5}; c=np.cos(SC_TAU*p['.R']); D=ss_trunk(0.,SC_LEAN); lat=lambda q:np.sin(SC_TAU*(q-.06))      # + over the right foot in the middle of its stance
    way=lambda yaw,dr:ry(yaw)@rx(dr); hips,chest=way(SC_TURN[0]*c,-SC_DROP*lat(p['.R'])),way(SC_TURN[1]*c,0.); mix={'spine05':.3,'spine04':.6,'spine03':.9}
    for n in D:
        if n in('root','pelvis.L','pelvis.R') or n.startswith(('upperleg','lowerleg','foot','toe')): D[n]=hips@D[n]
        elif n in mix: D[n]=slerp(hips,chest,mix[n])@D[n]
        elif n.startswith('neck'): D[n]=slerp(chest,EYE3,int(n[-1])/3)@D[n]
        elif n!='head': D[n]=chest@D[n]
    full=FL+AY+np.sqrt((SEG['.R']+SEG2['.R'])**2-(10.8-SC_WIDE)**2); y=full+SC_HIP[0]+SC_HIP[1]*np.cos(2*SC_TAU*(p['.R']-SC_HIP[2])); P=fk(D,np.zeros(3)); P=fk(D,np.array([0,y,SC_SWAY*lat(p['.R'])])-ss_mid(P,'upperleg01')); D['sc']=np.array([u,0.])
    for s,sg in(('.R',1.),('.L',-1.)):
        q=p[s]; yaw=-sg*(SC_TOES-SS_AXIS); a,low=sc_foot(D,s,sc_curve(SC_PITCH,q),sc_curve(SC_BEND,q),yaw); keep=D['toes'+s].copy(),D['foot'+s].copy(); to=np.array([sc_along(s,q),FL+sc_curve(SC_LIFT,q)-low,sg*SC_WIDE])+a
        plant(D,P,s,to,SC_TOES); D['toes'+s],D['foot'+s]=keep; P=fk(D,P[IDX['root']])
    if not arms: return D,P,[]
    P=sc_free(D,P,'.L',SC_ARM[0]*np.cos(SC_TAU*(p['.R']-.04)),14.+free); P,db=sc_carry(D,P,0.,-SC_ARM[1]*np.cos(SC_TAU*(p['.R']-.08))); return D,P,[db,('scfloor',-2*SC_STEP*u)]
def scwalk(u): return sc_walk(u)
# ---- taking it from the floor and setting it down: the sumo deadlift's flat back over feet hip-width apart, the dumbbell beside him. 0 stood, 1 squatted with it on the floor
SC_ST,SC_TO=12.5,12.      # stood: each ankle from the middle, cm; toes turned out, degrees
SC_DEEP=58.      # how far his chest leans at the floor, degrees
SC_REST=DB*1.06*.866+.02      # the middle of the dumbbell when it lies on the floor, cm
SC_OVER=6.      # where his weight and the dumbbell's together are, ahead of his ankles, cm
def sc_low(le,hy):      # leaning le, hips that high: they go as far back as keeps him balanced
    D=su_trunk(le); f=su_sez((le-1.5)/20.); lo,hi=-48.,14.
    for _ in range(9):
        x=(lo+hi)/2; E={k:v.copy() for k,v in D.items()}; P=fk(E,np.zeros(3)); P=fk(E,np.array([x,hy,0.])-ss_mid(P,'upperleg01'))
        for s,sg in(('.R',1.),('.L',-1.)): su_plant(E,P,s,(0.,FL+AY,sg*SC_ST),SC_TO)
        P=fk(E,P[IDX['root']]); lo,hi=(lo,x) if su_tip(E,P,np.array([4.,0,0]))>SC_OVER-2.*(1-f) else (x,hi)
    E['sumo']=np.array([SC_TO,SC_TO]); E['sc']=np.array([0.,1.]); return E,P
def sc_tall(): return FL+AY+np.sqrt((SU_FULL*(SEG['.R']+SEG2['.R']))**2-(SC_ST-10.8)**2)
def sc_squat(u):
    if 'low' not in _SC:
        def hang(hy): D,P=sc_low(SC_DEEP,hy); return sc_carry(D,P,1.)[1][1][1]-FL
        _SC['low']=halve(FL+22,FL+70,11,lambda h:hang(h)>=SC_REST); D,P=sc_low(SC_DEEP,_SC['low']); _SC['db']=sc_carry(D,P,1.)[1]; print('LOG suitcase: hips at the floor',round(_SC['low']-FL,1),'stood',round(sc_tall()-FL,1),'the dumbbell lies at',(np.array(_SC['db'][1])-[0,FL,0]).round(1))
    return sc_low(1.5+(SC_DEEP-1.5)*(1-(1-u)**1.7),sc_tall()+(_SC['low']-sc_tall())*(.10*u+.90*u**1.35))
def sc_loose(D,P,s,u): return sc_free(D,P,s,15.*u,14.+4.*u)      # an empty hand on the way down: a little forward, clear of his knee
SC_KNEE=(.05,(4.,-6.,11.5),(0.,1.),0.)      # the empty hand comes down beside his knee as he squats: where along the thigh from the knee; the wrist from there, cm (forward, up, out); from where to where in the squat it goes; and how far out it swings on the way, as a part of the arm's length
SC_KPOLE,SC_KDIR,SC_KPALM=(-1.,-.2,.4),(.6,-.8,.0),(.25,.0,-1.)      # there: which way the elbow points, the fingers, and the palm (forward, up, out)
def sc_rest(D,P,u,s='.L'):      # the hand that takes nothing, stood by his side (0), squatted beside his knee (1)
    P=sc_loose(D,P,s,u); (p0,p1),o=SC_KNEE[2:]; a=su_sez((u-p0)/(p1-p0))
    if a<=0: return P      # stood
    sg=1. if s=='.R' else -1.; k,h=P[IDX['lowerleg01'+s]],P[IDX['upperleg01'+s]]; x,y,z=SC_KNEE[1]; on=k+(h-k)*SC_KNEE[0]+np.array([x,y,sg*z]); w0,sh,e0=P[IDX['wrist'+s]].copy(),P[IDX['upperarm01'+s]].copy(),P[IDX['lowerarm01'+s]].copy(); b=np.sin(np.pi*a)
    d0=unit(w0-e0); q0,q1=w0-sh,on-sh; r0,r1=np.linalg.norm(q0),np.linalg.norm(q1); rr=r0-3.*np.logaddexp(0.,(r0-r1)/3.); w=sh+unit(q0/r0*(1-a)+q1/r1*a+np.array([0.,0.,sg*o*b]))*(r0+(rr-r0)*a); pole=unit(unit(e0-(w0+sh)/2)*(1-a)+np.array(SC_KPOLE)*[1,1,sg]*a); P=arm_place(D,P,s,w,pole); set_hand(D,s,unit(d0*(1-a)+np.array(SC_KDIR)*[1,1,sg]*a),unit(np.array([.25,0,-sg])*(1-a)+np.array(SC_KPALM)*[1,1,sg]*a)); settle(D,P,s); su_rest(D,s); return fk(D,P[IDX['root']])
def scpick(u,free=0.):      # squatted with his hand shut on it (0), stood tall with it (1)
    d=1.-u; D,P=sc_squat(d); P=sc_rest(D,P,d); P,db=sc_carry(D,P,d); return D,P,[db]
SC_OPEN=(.30,4.3)      # how far his fingers open for the handle, and how much higher the hand is before it closes, cm
SC_GRAB=(.62,.80)      # when his hand has got down to the handle, and when it starts to close
def sctake(u):      # stood beside it with empty hands (0), squatting down as the hand goes to it, open, and shut on it (1: where scpick starts)
    d=su_sez(u/.66); D,P=sc_squat(d); P=sc_rest(D,P,d); E={k:v.copy() for k,v in D.items()}; Q=sc_loose(E,P,'.R',d); r=su_sez((u-.16)/(SC_GRAB[0]-.10)); g=su_sez((u-SC_GRAB[1])/(1-SC_GRAB[1])); db=_SC['db']
    if 'on' not in _SC: A,B=sc_squat(1.); B=sc_carry(A,B,1.)[0]; _SC['on']=(B[IDX['wrist.R']].copy(),A['wrist.R'].copy(),hand_now(A,'.R')[1])
    w1,W1,h1=_SC['on']; w0,(W0,h0)=Q[IDX['wrist.R']],hand_now(E,'.R'); off=np.array([0.,SC_OPEN[1],2.2])*(1-g)+np.array([0.,9.,5.])*(1-su_sez((u-.45)/.25)); w=w0+(w1+off-w0)*r; h=mixed(mixed(h0,opened('.R',SC_OPEN[0]),r),h1,g); W_=slerp(W0,W1,r)
    a,e=Q[IDX['upperarm01.R']],Q[IDX['lowerarm01.R']]; l,k,d_=long_arm(Q,'.R'),.8*(1-g)+.02,np.linalg.norm(w-a); w=a+(w-a)/d_*(l-k*np.logaddexp(0.,(l-d_)/k)); x=unit(w0-a); q=e-a; q=unit(q-(q@x)*x); pole=unit(q+(np.array([-1.,0,.15])-q)*r)      # never further from his shoulder than the arm is long: he squats faster than the hand goes down
    return D,hand_to(D,P,'.R',W_,h,w,pole),[db]
# ---- the mistake: the shoulder that carries drawn up to his ear
SC_SHRUG=(21.,0.)      # how far the collarbone and the shoulder blade turn up, degrees
def scshrug(u):      # stood tall with it (0), that shoulder shrugged (1)
    D,P=sc_squat(0.); P=sc_loose(D,P,'.L',0.); e=sc_ez(u)
    for b in('clavicle.R','shoulder01.R'): D[b]=rx(-(SC_SHRUG[0] if b[0]=='c' else SC_SHRUG[0]+SC_SHRUG[1])*e)@D[b]
    P=fk(D,P[IDX['root']]); P,db=sc_carry(D,P); D['scup']=np.array([e]); return D,P,[db]
def scfree(u):      # stood tall with it, the other arm hanging (0), then held out to the side (1)
    D,P=sc_squat(0.); e=sc_ez(u)
    for b,g in SC_LIFTED: D[b+'.L']=rx(g*e)@D[b+'.L']
    P=fk(D,P[IDX['root']]); P=sc_free(D,P,'.L',10.*e,14.+SC_WING*e,.25+.7*e); P,db=sc_carry(D,P); return D,P,[db]
SC_WING,SC_LIFTED=30.,(('clavicle',6.),('shoulder01',10.))      # how much further out, and how far his collarbone and shoulder blade turn up with it, degrees
SC_SLOPE=((7.,70.),(8.,69.),(10.,68.),(13.,66.9),(16.,65.8),(19.,64.6),(21.,63.4))      # shrugged, the line from the side of his neck down to his shoulder as it should look from the front: how far to the side, how high, cm (his neck's foot is at 66.7)
SC_SOFT=(7.,2.5,11.)      # how far front to back that reaches, cm; and how far below the line it is whole and where it has gone
def sc_slope(k,P,X):      # the muscle between neck and shoulder comes up with the shoulder: his skin alone would leave a notch there. The skin on top is brought up to that line, each place by what it lacks, so there is one slope and no bump of its own. Only the side that carries
    if 'slope' not in _SC:      # what it lacks, found once with the shoulder all the way up
        Y=_sc_df(*scshrug(1.)[:2]); head_=WB[:,HEADS[:,1]>HEADS[IDX['neck02']][1]-.1].sum(1); arm=WB[:,[i for n,i in IDX.items() if n.startswith(('lowerarm','wrist'))]].sum(1); zs=np.arange(4.,25.,.5); on=(arm<.1)&(head_<.6); top=np.array([Y[on&(np.abs(Y[:,2]-z)<.8),1].max() for z in zs]); at=np.array([Y[on][np.argmax(np.where(np.abs(Y[on,2]-z)<.8,Y[on,1],-999)),0] for z in zs])
        soft=lambda v,n:np.array([np.average(v,weights=np.exp(-((zs-z)/n)**2)) for z in zs]); s=np.array(SC_SLOPE); lack=np.maximum(0,np.interp(zs,s[:,0],s[:,1],right=0.)-top); lack[zs<s[0,0]]=lack[zs>=s[0,0]][0]; lack=soft(lack,.8); _SC['slope']=(zs,lack,soft(top,1.),soft(at,3.),(1-head_).clip(0,1)*np.clip((RESTB[:,2]-3.)/3,0,1))
    zs,lack,top,at,hd=_SC['slope']; z=X[:,2]; l,t,x=(np.interp(z,zs,v,left=0.,right=0.) for v in(lack,top,at)); a,b,c=SC_SOFT; q=np.clip((t-X[:,1]-b)/(c-b),0,1); X=X.copy(); X[:,1]+=k*l*np.exp(-((X[:,0]-x)/a)**2)*(1-q*q*(3-2*q))*hd; return X
_sc_df=deform
def deform(D,P):      # the skin of his fingers, swept along their own middle lines (sumo.py)
    X=_sc_df(D,P)
    if 'sc' in D and 'sumo' not in D: X=su_fingers(D,P,X)
    if 'scup' in D and D['scup'][0]: X=sc_slope(float(D['scup'][0]),P,X)
    return X
# ---- his waist's red: the outer oblique's flesh and no more. On the map (look.py) it also has its flat tendon, which runs across the lower belly to the middle; as red, that is a sash
GRP['scobl']=['oblique']
SC_FLESH=((25.,111.),(21.5,106),(20.5,101),(21.5,95.5),(25.,90.5),(31.5,87),(37.5,88),(42,92.5),(50,94),(62,96),(74,97),(78,100),(70,104),(63,108),(56,112),(49,116.5),(43,118.5),(36,116.5),(30,114.))      # its outline on his left side, stood still: degrees round him from the front, cm off the floor. Down beside the six-pack, to the hip bone, back along the top of the pelvis; up beside the broad back muscle and forward under the ribs' own muscle and the chest
SC_EDGE=(.235,1.8,2.5)      # one degree round him, cm; how round the outline's corners are, cm; and over how many cm the red comes in
SC_WRIST=(.72,.84)      # and the forearm's red ends before the hairline round his wrist: parts of the way from elbow to wrist
def sc_red(o):      # the waist on the side away from the dumbbell, and the forearm that grips it (joints.py's paint)
    if 'red' not in _SC:
        d,r,w=SC_EDGE; q=np.array(SC_FLESH,float)*[d,1]; q=np.concatenate([np.linspace(a,b,max(2,int(np.linalg.norm(b-a)/.2)),endpoint=False) for a,b in zip(q,np.roll(q,-1,0))]); n=len(q); k=np.minimum(np.arange(n),n-np.arange(n))*.2; k=np.exp(-(k/r)**2); k/=k.sum(); q=np.stack([np.fft.irfft(np.fft.rfft(q[:,i])*np.fft.rfft(k),n) for i in(0,1)],1)      # round corners
        on=np.where((SIDE<0)&(_H[:,1]>85)&(_H[:,1]<125)&(bulk(['scobl'])>.01))[0]; v=np.stack([np.degrees(np.arctan2(-_H[on,2],_H[on,0]))*d,_H[on,1]],1); far=np.array([np.sqrt(((q-x)**2).sum(1).min()) for x in v]); a,b=q,np.roll(q,-1,0); inside=np.array([(((a[:,1]>y)!=(b[:,1]>y))&(x<(b[:,0]-a[:,0])*(y-a[:,1])/(b[:,1]-a[:,1]+1e-12)+a[:,0])).sum()%2 for x,y in v])
        waist=np.zeros(NV); waist[on]=np.clip(.49+far*np.where(inside,1,-1)*.26/w,0,1)*np.clip((bulk(['scobl'])[on]-.01)/.15,0,1)
        for _ in range(4): waist=.35*waist+.65*nbf(waist)
        course('lats'); R_=_co['rest']; a,b=head('lowerarm01.R'),head('wrist.R'); g=(R_-a)@unit(b-a)/np.linalg.norm(b-a); arm=bulk(['forearms'])*(SIDE>0)*(1-np.clip((g-SC_WRIST[0])/(SC_WRIST[1]-SC_WRIST[0]),0,1)); _SC['red']=np.maximum(waist,arm).astype('f4'); _SC['waist']=waist
    for n in('main','bulk'): o.data.attributes[n].data.foreach_set('value',_SC['red'])
    v=np.empty(NV,'f4'); q=o.data.attributes['tendon'].data; q.foreach_get('value',v); q.foreach_set('value',np.where(_SC['waist']>0,0,v).astype('f4'))
SC_WALKS=('scwalk',); SC_ALL=('scwalk','scpick','sctake','scshrug','scfree')
MOVES.update(scwalk=scwalk,scfree=scfree,scpick=scpick,sctake=sctake,scshrug=scshrug)
# ---- the floor's lines, which fade out all round him: ('scfloor', how far the floor has gone by)
SC_LINE=(.55,150.,(70.,150.))      # half the width of a line; half its length; how near him it is all there and how far off it is gone, cm
def sc_floormat():
    if 'mat' not in _SC:
        m=_SC['mat']=mat_principled('scfloor',hexc('#55606b'),.9,0,.1); N,K_=m.node_tree.nodes,m.node_tree.links; out=next(n for n in N if n.type=='OUTPUT_MATERIAL'); face=out.inputs['Surface'].links[0].from_socket
        g=N.new('ShaderNodeNewGeometry'); f=N.new('ShaderNodeVectorMath'); f.operation='DISTANCE'; f.inputs[1].default_value=vec(np.array([0.,FL,0.])); r=N.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHERSTEP'; t=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); far=float(np.linalg.norm(np.array(vec(np.array([100.,FL,0.])))-np.array(vec(np.array([0.,FL,0.])))))/100
        r.inputs['From Min'].default_value=SC_LINE[2][1]*far; r.inputs['From Max'].default_value=SC_LINE[2][0]*far
        K_.new(g.outputs['Position'],f.inputs[0]); K_.new(f.outputs['Value'],r.inputs['Value']); K_.new(r.outputs['Result'],mx.inputs[0]); K_.new(t.outputs[0],mx.inputs[1]); K_.new(face,mx.inputs[2]); K_.new(mx.outputs[0],out.inputs['Surface'])
    return _SC['mat']
_sc_mk=make
def make(props,iron,chrome,pad):
    out=_sc_mk([p for p in props if p[0]!='scfloor'],iron,chrome,pad)
    for p in props:
        if p[0]=='scfloor':
            gap=2*SC_STEP/SC_LINES; w,l,(_,far)=SC_LINE
            for i in range(-int(far/gap)-1,int(far/gap)+2):
                x=i*gap+p[1]%gap
                if abs(x)<far:
                    q=box((x-w,FL-.3,-l),(x+w,FL+.12,l),sc_floormat(),.1)
                    for o in q: o.visible_shadow=False
                    out+=q
    return out
def sc_spots(D,P):      # places the lesson points at: the side of his waist away from the dumbbell and the inside of the forearm that grips it, on the skin; the top of each shoulder, the crown of his head and the lobe of the ear on the side that carries; the dumbbell, both hands; the floor halfway between his feet, and the two sides of the way he walks, far and near; the front and back of the floor under each foot
    X=POSED['X']; near=lambda v:X[np.argmin(((RESTB-v)**2).sum(1))]; f=lambda x,z=0.:np.array([x,FL,z]); r=dict(scdb=np.array(PROPS['w']),schandL=P[IDX['finger3-1.L']],schandR=P[IDX['finger3-1.R']],scmid=f(0.),**{f'scway{k}{n}':f(x,z) for k,z in(('R',34.),('L',-34.)) for n,x in((0,-130.),(1,45.))},scplumb=P[IDX['upperarm01.R']])
    a,b=HEADS[IDX['lowerarm01.R']],HEADS[IDX['wrist.R']]; r['scgrip']=near(a+(b-a)*.35+np.array([3.5,0,1.])); r['scelbow'],r['scwrist']=P[IDX['lowerarm01.R']],P[IDX['wrist.R']]
    w=HEADS[IDX['spine04']]; i=(np.abs(RESTB[:,1]-w[1]-4.)<2.5)&(RESTB[:,2]<0)&np.isin(np.argmax(WB,1),[k for n,k in IDX.items() if n.startswith(('spine','root','pelvis'))]); r['scside']=near(w+np.array([8.5,5.,-10.])); r['scwaist']=X[i][np.argmin(X[i][:,2])]
    for s,sg in(('R',1.),('L',-1.)): r['sctop'+s]=near(HEADS[IDX['upperarm01.'+s]]+np.array([0.,6.,-2.*sg])); r['scfoot'+s]=P[IDX['foot.'+s]]; r['scground'+s]=f(P[IDX['foot.'+s]][0]+5.,P[IDX['foot.'+s]][2])
    h=P[IDX['head']]; r['sccrown']=X[np.argmax(X[:,1])]; r['scear']=h+D['head']@np.array([0,6.,8.5]); r['scchin']=h+D['head']@np.array([8.,0.,0.]); r['scchest'],r['schip']=ss_mid(P,'upperarm01'),ss_mid(P,'upperleg01'); r['scbackA'],r['scbackB']=(P[IDX[n]]+D[n]@np.array([-q,0,0]) for n,q in(('spine01',12.5),('root',12.5))); return r
