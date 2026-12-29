# seatedohp.py: the seated dumbbell overhead press, palms facing each other. Read at the end of moves.py. The bench is the incline press's (incline.py), its back set upright; the hands are too (ip_grip). Every name of its own starts with so.
# He sits facing +x, the crease between the bench's seat and its back at x=0. Each arm lies in one upright plane, turned forward from straight out to the side: that turn is what the exercise is about.
SO_DEG=80.      # how steep the bench's back is, degrees from flat
SO_ARM=26.      # how far up the back pad the strut holds it: where the incline press's does, it is too short for a back this steep
SO_DB=(4.8,21.,5.)      # the dumbbells: how thick, how long, and how long each head is, cm
SO_PL=50.      # how far his elbows are ahead of straight out to the sides, degrees
SO_E=(-56.,66.)      # how far the upper arm points above level (+): the dumbbells at his shoulders, and overhead, degrees
SO_L=(0.,17.5)      # how far the forearm leans in over the shoulder, degrees: upright at the bottom; at the top the elbow bones are bent 41 degrees, which looks almost straight (measure.py)
SO_GIRD=(.22,.50); SO_UP=(1.,20.); SO_BK=(-4.,6.)      # how much of the arm's movement the shoulder blade follows, how far the collarbone rises, and how far it goes back, bottom and top
SO_FEET=(50.,17.,0.,12.,0.)      # his ankles: ahead of the crease, from the middle, off the floor, toes out, heel up
SO_SIT=(-3.,-5.,-6.,-3.,-4.)      # sat up a little off the back pad, before he leans on it: how far each part leans back, degrees
SO_HEAD=(6.,3.)      # against the pad he looks straight ahead: how far his neck and head lean back, degrees
SO_ARCH=(-20.,7.,20.,5.,2.)      # the mistake: how much further each part leans back (+) once his lower back has left the pad, degrees
SO_KNEE=33.      # where the dumbbells stand on his thighs: this far from the hip joint, cm
SO_KICK=(20.,-5.,16.)      # a knee helping its dumbbell up: how far the foot leaves the floor, how much nearer it comes, how far its toes hang, degrees
_SO={}
so_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
def so_up(f,*a,**k):      # does something of the incline press's with the bench upright
    global IP_DEG
    was=IP_DEG; IP_DEG=SO_DEG
    try: return f(*a,**k)
    finally: IP_DEG=was
_so_mk=make
def make(props,iron,chrome,pad):      # ('sobench', angle): the incline press's bench, its strut hooked on lower down
    global IP_ARM
    was=IP_ARM; IP_ARM=SO_ARM
    try: return _so_mk([('ipbench',p[1]) if p[0]=='sobench' else p for p in props],iron,chrome,pad) if any(p[0]=='sobench' for p in props) else _so_mk(props,iron,chrome,pad)
    finally: IP_ARM=was
# ---- his body
def so_lean(back=1.,arch=0.):      # how far each part leans back: sat up (0), against the pad (1); arch: the mistake
    if 'flat' not in _SO: f=ip_lie(SO_DEG); _SO['flat']=(*f[:3],*SO_HEAD); print('LOG seated press: his lean against the pad',np.round(_SO['flat'],1))
    return tuple(a+(b-a)*back+c*arch for a,b,c in zip(SO_SIT,_SO['flat'],SO_ARCH))
def so_body(back=1.,arch=0.,feet=None):
    D,P=so_up(ip_body,so_lean(back,arch),SO_FEET if feet is None else feet); del D['ip']; D['so']=np.array([SO_DEG,arch]); return D,P
# ---- his arms
def so_way(e,l,pl,sg):      # the upper arm's and the forearm's directions, in their upright plane
    p=np.radians(pl); h=np.array([np.sin(p),0,sg*np.cos(p)]); y=np.array([0,1.,0]); a,b=np.radians(e),np.radians(l); return np.cos(a)*h+np.sin(a)*y,np.cos(b)*y-np.sin(b)*h
def so_lift(u):      # how far up the arm is (0 to 1 of its turn) when the press is u done: halfway between an even turn of the arm and an even rise of the hand, so neither elbow nor dumbbell whips
    if 'lift' not in _SO:
        a=np.linspace(0,1,101); up=np.array([[w[0][1]*30+w[1][1]*26 for w in[so_way(SO_E[0]+(SO_E[1]-SO_E[0])*q,SO_L[0]+(SO_L[1]-SO_L[0])*q,SO_PL,1.)]][0] for q in a]); _SO['lift']=(a,.5*a+.5*(up-up[0])/(up[-1]-up[0]))
    a,g=_SO['lift']; return float(np.interp(u,g,a))
def so_arm(D,P,s,u,pl=None,over=0.):      # one arm, u of the way from his shoulder to overhead, its hand shut on its dumbbell
    sg=1. if s=='.R' else -1.; q=so_lift(u); mix=lambda v:v[0]+(v[1]-v[0])*q; P=arm_set(D,P,s,*so_way(mix(SO_E),mix(SO_L),SO_PL if pl is None else pl,sg),mix(SO_GIRD)); P=yt_girdle(D,P,s,mix(SO_BK),mix(SO_UP)); P,db=ip_hold(D,P,s,np.array([-1.,0,0])); return P,db+SO_DB
def so_at(u,pl=None,back=1.,arch=0.):
    D,P=so_body(back,arch); pr=[]
    for s in('.R','.L'): P,db=so_arm(D,P,s,u,pl); pr.append(db)
    return D,P,pr+[('sobench',SO_DEG)]
def so_press(u): return so_at(u)      # at his shoulders (0), overhead (1)
def so_arched(u): return so_at(u,arch=so_ez(u/.85))      # the thing not to do: his lower back comes off the pad as he presses
def so_brace(u): return so_at(1.,arch=1-so_ez(u))      # overhead: his lower back laid flat on the pad again
SO_OUT=8.      # before he draws his elbows forward, how far ahead of straight out they are, degrees
def so_elbows(u): return so_at(0.,SO_OUT+(SO_PL-SO_OUT)*so_ez(u))
def so_lay(u): return so_at(0.,SO_OUT,back=so_ez(u))      # the dumbbells at his shoulders, he sits back against the pad
# ---- how he gets the dumbbells up
def so_ontop(D,P,s):      # the middle of a dumbbell stood on his thigh, and which way it stands
    H,k=P[IDX['upperleg01'+s]],P[IDX['lowerleg01'+s]]; t=unit(k-H); n=unit(np.array([0,1.,0])-t[1]*t); X=quick(D,P,np.isin(np.argmax(WB,1),[IDX[b+s] for b in('upperleg01','upperleg02','lowerleg01')])); q=X-H; m=(np.abs(q@t-SO_KNEE)<SO_DB[0])&(np.abs(q@np.cross(t,n))<SO_DB[0]); return H+t*SO_KNEE+n*(float((q[m]@n).max())+SO_DB[1]/2-.25),n
SO_POLE=(-.6,-1.,.45)
def so_kick(u):      # sat up, a dumbbell upright on each knee (0); one knee helps its dumbbell up to the shoulder, then the other (1)
    ts=[min(1.,max(0.,(u-a)/.5)) for a in(.02,.48)]; f={}; go={}
    for s,t in zip(('.R','.L'),ts): up=so_ez(t/.42)*(1-so_ez((t-.42)/.50)); a,b,c,d,_=SO_FEET; f[s]=(a+SO_KICK[1]*up,b,SO_KICK[0]*up,d,SO_KICK[2]*up); go[s]=so_ez((t-.26)/.70)
    D,P=so_body(0.,0.,f); D1,P1,pr1=so_at(0.,SO_OUT,back=0.); pr=[]
    for i,(s,sg) in enumerate((('.R',1.),('.L',-1.))):
        g=go[s]; c0,n=so_ontop(D,P,s); pole=np.array(SO_POLE)*[1,1,sg]; G,c,a_=ip_shut(s); fw=np.array([1.,-.2,-.1*sg])
        for _ in range(4): W0=basis(n,fw)@basis(a_,HAND[s]['hd']).T; P=so_ik(D,P,s,c0-W0@c,pole,g); fw=unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]])
        W1=D1['wrist'+s]; W_=slerp(W0,W1,g); at=c0+(pr1[i][1]-c0)*g+np.sin(np.pi*g)*np.array([4.,5.,2.*sg]); p1=P1[IDX['lowerarm01'+s]]-P1[IDX['upperarm01'+s]]; P=so_ik(D,P,s,at-W_@c,(1-g)*unit(pole)+g*unit(p1),g); P,db=ip_grip(D,P,s,W_); pr.append(db+SO_DB)
    return D,P,pr+[('sobench',SO_DEG)]
def so_ik(D,P,s,wr,pole,g):      # the arm to a wrist; g: how far its shoulder is into the press's own start
    for _ in range(5): H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); arm_set(D,P,s,unit(k-H),unit(wr-k),SO_GIRD[0]); P=yt_girdle(D,P,s,SO_BK[0]*g-6.*(1-g),SO_UP[0])
    return P
def so_spots(D,P):      # places the marks need: his shoulders, elbows, hands, dumbbells and feet; a line straight out to the side from each shoulder, as long as the upper arm; the front edge of the back pad; the hollow of his lower back; the muscles
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; b,n=ip_dir(SO_DEG); c=ip_crease(); r={'padA':c+b*IP_BACK[0]+[0,0,IP_W],'padB':c+b*IP_BACK[1]+[0,0,IP_W]}
    for i in(12,20,28,36,44): r[f'pad{i}']=c+b*i; q=X[np.isin(np.argmax(WB,1),[i_ for m,i_ in IDX.items() if m.startswith(('root','spine','pelvis'))])]; q=q[(np.abs((q-c)@b-i)<1.5)&(np.abs(q[:,2])<7)]; r[f'back{i}']=q[np.argmin(q@n)] if len(q) else c+b*i
    for s,m,sg in(('.R','R',1.),('.L','L',-1.)):
        S_,E_,W_,F_=(P[IDX[q+s]] for q in('upperarm01','lowerarm01','wrist','foot')); a_,e_=(HEADS[IDX[q+s]] for q in('upperarm01','lowerarm01')); L=np.linalg.norm(E_-S_); r.update({'sho'+m:S_,'elb'+m:E_,'fwd'+m:E_+[np.sign(n[0])*20,0,0],'wri'+m:W_,'hand'+m:P[IDX['finger3-1'+s]],'out'+m:np.array([S_[0],E_[1],S_[2]+sg*np.hypot(E_[0]-S_[0],E_[2]-S_[2])]),'root'+m:np.array([S_[0],E_[1],S_[2]]),'w'+m:np.array(PROPS['w' if m=='R' else 'w2']),'sole'+m:np.array([F_[0]+8.,FL,F_[2]]),'toe'+m:np.array([F_[0]+20.,FL,F_[2]+sg*4.]),**{f'arc{i}{m}':np.array([S_[0]+1.5*np.hypot(E_[0]-S_[0],E_[2]-S_[2])*np.sin(g),E_[1],S_[2]+sg*1.5*np.hypot(E_[0]-S_[0],E_[2]-S_[2])*np.cos(g)]) for i,g in enumerate(np.linspace(0,np.arctan2(E_[0]-S_[0],abs(E_[2]-S_[2])),7))},'side'+m:near(a_+np.array([0.,-3.,sg*7.])),'top'+m:near(a_+np.array([2.,6.,sg*1.])),'tri'+m:near((a_*.45+e_*.55)+np.array([-6.,0,0]))})
    return r
MOVES.update(sopress=so_press,soarch=so_arched,sobrace=so_brace,soelbows=so_elbows,solay=so_lay,sokick=so_kick)
_so_df=deform
def deform(D,P):
    if 'so' not in D: return _so_df(D,P)
    X=_so_df({**D,'ip':np.array([SO_DEG,0.])},P); return armpit(D,P,X)      # pressed flat on the pads and the fingers mended, as the incline press; the fold under a raised arm drawn smooth (deadbug.py)
