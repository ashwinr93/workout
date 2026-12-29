# lunge.py: the reverse lunge with a twist. Read at the end of moves.py, after split.py, whose legs, feet and trunk it uses. Every name of its own starts with rl, since all the exercises share one space.
# He faces +x. His front foot, the right one, never moves: its ankle stays over x=0. His left foot steps back and comes back beside it. He turns to his right, toward the front leg.
RL_TOG=7.5      # feet together: each foot from the middle, cm
RL_WIDE=12.      # the back foot lands this far from the middle, cm: not in line behind the front one, which is hard to balance
RL_SHIN=(6.5,12.,4.)      # how far the front shin leans forward stood tall, on the way and at the bottom, degrees: his hips go back as he bends, so that it stays near upright
RL_BALL=-83.      # where the ball of the back foot lands, cm
RL_HEEL=(48.,64.)      # how far the back heel is up as it lands and at the bottom, degrees
RL_LIFT=6.      # how high the back foot is carried, cm
RL_AWAY,RL_LAND=.09,.66      # of the way down: when the back foot leaves the floor and when it lands
RL_LEAN=(1.,11.)      # his chest upright, and how much it leans while the foot is in the air, which keeps his weight over the front one, degrees
RL_TURN={'spine05':1.,'spine04':3.,'spine03':9.,'spine02':14.,'spine01':15.,'neck01':3.,'neck02':3.,'neck03':2.,'head':2.}      # what each joint of his spine turns, degrees: his chest 42, his head 52, his hips none
RL_DEEP=.9375      # how far down he is while the mistake is shown: a step that the lesson's way down stops on
RL_CAVE=17.      # the mistake: how far the front knee falls in, cm
_RL={}
rl_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
def rl_feet(u):      # each foot by its ball, as ss_foot reads it
    a=rl_ez((u-RL_AWAY)/(RL_LAND-RL_AWAY)); p=RL_HEEL[0]*rl_ez((u-.03)/.34)+(RL_HEEL[1]-RL_HEEL[0])*rl_ez((u-RL_LAND)/(1-RL_LAND))
    return {'.R':(SS_BALL,RL_TOG,0.,0.,SS_OUT),'.L':(SS_BALL+(RL_BALL-SS_BALL)*a,RL_TOG+(RL_WIDE-RL_TOG)*a,RL_LIFT*np.sin(np.pi*a)**.7,p,SS_OUT*(1-a))}
def rl_hip(s):      # where his hips are, from the front ankle: the front leg folds from nearly straight (0) to its thigh level or so (1)
    a,m,b=RL_SHIN; f=np.radians(a+(b-a)*s+(m-(a+b)/2)*4*s*(1-s)*(1-s*.35)); t0=_RL.get('t0',3.); t=np.radians(t0+(_RL.get('t1',86.)-t0)*s); return SEG2['.R']*np.sin(f)-SEG['.R']*np.sin(t),FL+AY+SEG2['.R']*np.cos(f)+SEG['.R']*np.cos(t)
def rl_ends():      # how level the front thigh gets: until the back knee is just off the floor
    if 't1' not in _RL:
        m=(np.argmax(WB,1)==IDX['lowerleg01.L'])|(np.argmax(WB,1)==IDX['upperleg02.L'])
        def knee(t): _RL['t1']=t; D,P=ss_body((*rl_hip(1.),-1.5),rl_feet(1.),SS_TIP[1]); return deform(D,P)[m][:,1].min()-FL
        _RL['t1']=halve(65.,100.,10,lambda t:knee(t)<=SS_CLEAR); print('LOG lunge: front thigh at the bottom, degrees from hanging',round(_RL['t1'],1),'hips along and above the floor',(np.array(rl_hip(1.))-[0,FL]).round(1))
def rl_body(u,turned=0.,cave=0.):      # stood tall, feet together (0); one foot back and both knees bent (1). turned: how far of the turn, 0..1
    rl_ends(); f=rl_feet(u); x,y=rl_hip(.6*u+.4*rl_ez(u)); up=rl_ez(u/.16)*(1-rl_ez((u-.48)/.3)); most=ss_heights(f,x,{'.R':1.,'.L':.994})
    if 'room' not in _RL: x0,y0=rl_hip(0.); _RL['room']=max(0.,y0-ss_heights(rl_feet(0.),x0,{'.R':1.,'.L':.994}))
    if u>0: most+=_RL['room']*(1-rl_ez(u/.1)); e=max(1e-6,.4*rl_ez(u/.12)); y=y-e*np.logaddexp(0,(y-most)/e)      # the limit comes in little by little: all at once, his knees jumped 3 cm on the first step
    D,P=ss_body((x,y,4.5*up-1.5*rl_ez((u-.45)/.45)),f,SS_TIP[1]*u,RL_LEAN[0]+RL_LEAN[1]*up,cave=cave)
    if turned:
        t=0.
        for n,v in RL_TURN.items():
            t+=v*turned; M=about(unit(D[n]@np.array([0,1.,0])),-t); D[n]=M@D[n]
            if n=='spine01':
                for k in D:
                    if k.startswith(('clavicle','shoulder','upperarm','lowerarm','wrist','metacarpal','finger')): D[k]=M@D[k]
        P=fk(D,P[IDX['root']])
    D['rl']=np.array([u,turned]); return D,P
# ---- his hands on his chest: two easy fists side by side, thumbs up, as if round a light weight
RL_HANDS=dict(low=12.5,up=40.,inward=25.,gap=.25,apart=.1)      # knuckles below the shoulder joints, cm; how far the fists point up, and toward each other, degrees; how lightly they touch his chest and, each from the middle, one another, cm
RL_ROOM=.8      # his chest fills out a little as it turns: his fists give way by this much, cm
RL_ELB=(-.35,-1.,.3)      # which way his elbows point, as his chest sees it
def rl_ends_of(s): return np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.endswith(s) and n.startswith(('wrist','meta','finger'))])
def rl_onchest():      # worked out once, as his chest sees it: each fist brought in from the side until it nearly meets the other, and back until it touches him
    if 'hands' in _RL: return _RL['hands']
    q=RL_HANDS; big=np.argmax(WB,1); tr=np.isin(big,[i for n,i in IDX.items() if n.startswith(('spine','breast','root','neck'))]); T=BVHTree.FromPolygons([tuple(x) for x in RESTB],[f for f in quadsB.tolist() if tr[f].all()]); sh=HEADS[IDX['upperarm01.R']][1]; r={}
    for s,sg in(('.R',1.),('.L',-1.)):
        H=HAND[s]; a,b=np.radians(q['up']),np.radians(q['inward']); hd=np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),-sg*np.sin(b)]); pn=np.array([0,0,-sg]); pn=unit(pn-hd*(pn@hd)); W_=basis(hd,pn)@basis(H['hd'],H['pn']).T; G_=cc_fist_at(s)[0]; D={n:EYE3.copy() for n in KEEP}
        for n in SUHA: D[n+s]=W_@G_[n]
        P=fk(D,np.zeros(3)); h=rl_ends_of(s); Y=su_fingers(D,P,skin(D,P))[h]-P[IDX['wrist'+s]]; k=P[IDX['finger3-1'+s]]-P[IDX['wrist'+s]]; w=np.array([30.,sh-q['low']-k[1],0]); w[2]=-sg*(sg*Y[:,2]).min()+sg*q['apart']; Y=Y+w
        def gap(d):
            g=1e9
            for y in Y[::3]-[d,0,0]: c,m,_,l=T.find_nearest(Vector(y)); g=min(g,l*np.sign((y-np.array(c))@np.array(m) or 1.))
            return g
        d=halve(0.,30.,13,lambda d:gap(d)<=q['gap']); r[s]=({n:W_@G_[n] for n in SUHA},w-[d,0,0]-HEADS[IDX['spine01']]); print('LOG lunge: fist',s,'its wrist from the top of his spine',r[s][1].round(1))
    _RL['hands']=r; return r
def rl_hold(D,P):      # both hands there, wherever his chest is
    T=D['spine01'].copy(); c=P[IDX['spine01']].copy()
    for s,sg in(('.R',1.),('.L',-1.)):
        G_,w=rl_onchest()[s]
        for n in SUHA: D[n+s]=T@G_[n]
        P=arm_place(D,P,s,c+T@(w+[RL_ROOM*float(D['rl'][1]) if 'rl' in D else 0.,0,0]),T@(np.array(RL_ELB)*[1,1,sg]))
    return P
def rldown(u): D,P=rl_body(u); return D,rl_hold(D,P),[]
def rlturn(u): D,P=rl_body(1.,u); return D,rl_hold(D,P),[]
def rlhands(u):      # stood tall, feet together: his arms from hanging by his sides (0) to his hands on his chest (1), the right hand first
    D,P=rl_body(0.)
    if u>=1: return D,rl_hold(D,P),[]
    E={k:v.copy() for k,v in D.items()}; Q=su_hang(E,P,12.); F_={k:v.copy() for k,v in D.items()}; Q1=rl_hold(F_,P)
    for s,sg,a in(('.R',1.,0.),('.L',-1.,.14)):
        t=rl_ez((u-a)/.86); w=Q[IDX['wrist'+s]]*(1-t)+Q1[IDX['wrist'+s]]*t+np.array([(9. if sg>0 else 10.),0,2.*sg])*np.sin(np.pi*t); W_=slerp(E['wrist'+s],F_['wrist'+s],t); h={n:slerp(E['wrist'+s].T@E[n+s],F_['wrist'+s].T@F_[n+s],t) for n in SUHA}
        p=lambda q:unit(q[IDX['lowerarm01'+s]]-(q[IDX['upperarm01'+s]]+q[IDX['wrist'+s]])/2); pole=p(Q)*(1-t)+p(Q1)*t
        for n in SUHA: D[n+s]=W_@h[n]
        P=arm_place(D,P,s,w,pole)
    return D,P,[]
def rlcave(u):      # at the bottom: the front knee falls in (.5), then is pushed back out over his toes (1)
    D,P=rl_body(RL_DEEP,0.,RL_CAVE*rl_ez(u/.42)*(1-rl_ez((u-.6)/.34))); return D,rl_hold(D,P),[]
def rl_spots(D,P):      # places the lesson points at: the front ankle and knee, and the floor under them; the front foot's middle, its toes and further along the way they point; where the front knee belongs, over the toes; the ball of the back foot; and the way he turns, a part of a ring over his head, tipped a little so that it shows as one
    A_,K_=P[IDX['foot.R']],P[IDX['lowerleg01.R']]; t=np.radians(SS_OUT); d=np.array([np.cos(t),0,np.sin(t)]); g=np.array([A_[0],FL,A_[2]]); b=P[IDX['foot.L']]+D['foot.L']@(iu_ball('.L')-HEADS[IDX['foot.L']]); r={'toe':g+d*19,'way':g+d*36,'sole':g+d*7,'kneeT':np.array([K_[0],K_[1],A_[2]+(K_[0]-A_[0])*np.tan(t)]),'rlback':np.array([b[0],FL,b[2]]),'rlchest':P[IDX['spine01']]+D['spine01']@np.array([14.,2.,0]),'rlshinA':np.array([A_[0]+2.5,FL+5,A_[2]]),'rlshinB':np.array([A_[0]+2.5,FL+51,A_[2]])}
    c=P[IDX['head']]*[1,0,1]+np.array([0,P[IDX['head']][1]+34.,0]); v=np.array([np.cos(np.radians(60)),0,np.sin(np.radians(60))])
    for i in range(9): a=np.radians(-20+85*i/8); e=26*np.array([np.cos(a),0,np.sin(a)]); r[f'rlarc{i}']=c+e-[0,.35*float(e@v),0]
    return r
MOVES.update(rldown=rldown,rlturn=rlturn,rlhands=rlhands,rlcave=rlcave)
