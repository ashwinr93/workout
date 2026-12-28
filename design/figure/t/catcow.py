# catcow.py: cat-cow, then child's pose. Read at the end of moves.py, after birddog.py, whose all fours it is: where knees, shins, feet and hands lie (bd_places), the flat hand (bd_flat), getting on to the mat (bd_on). Every name of its own starts with cc.
# He faces +x. His spine is given by how much each of its joints bends (cc_spine), so that the dip and the round are one smooth curve and never a hinge. His knees and hands stay; the whole of him turns and slides over them until both arms are as long as they were.
CC_CHAIN=('root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head')
CC_FLAT=(0.,5.,5.,4.,3.,-3.,0.,0.,0.,0.)      # a flat back: his standing back has a hollow of its own, which looks like a sag on all fours; this much of it is taken out, degrees at each joint
CC_CAT=(0.,12.,13.,13.,13.,14.,7.,6.,5.,4.)      # the round: how much further forward each part leans than the one below it, degrees; the first is the pelvis, whose own tilt is worked out
CC_COW=(0.,-17.,-18.,-14.,-11.,-8.,0.,0.,0.,0.)      # the dip: back the other way, less, and the neck just carries his back's line on
CC_BLADE=(18.,-22.)      # how far his shoulders go forward round his ribs in the round (his shoulder blades apart), and back in the dip (together), degrees
_CC={}
CC_LEAD=np.array([.3,.3,.2,.1,0.,-.1,-.6,-.7,-.7,-.7])      # his pelvis leads: away from flat, how far each joint is ahead of the middle of his back
def cc_joints(c): a=abs(c); e=np.array(CC_FLAT)+np.array(CC_CAT if c>0 else CC_COW)*a*(1+CC_LEAD*(1-a)); return e,CC_BLADE[c<=0]*a      # c: 1 the whole round, 0 flat, -1 the whole dip
def cc_spine(joints,b,D=None):      # his trunk on all fours with these bends added, all of it leaned b further forward
    g=bd_places(); D=bd_trunk(g['lean'],ne=BD_NECK[0],he=BD_NECK[1]); a=b+np.cumsum(joints)
    for n,x in zip(CC_CHAIN,a): D[n]=rz(-x)@D[n]
    for s in('.R','.L'): D['pelvis'+s]=rz(-a[0])@D['pelvis'+s]
    return D
def cc_arm(D,P,s,wr,pole,blade,gird=None):      # one arm to a wrist, his shoulder first carried round his ribs
    T=D['spine01']; sg=1. if s=='.R' else -1.; C=T@ry(sg*blade)
    for _ in range(4):
        H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); P=arm_set(D,P,s,unit(k-H),unit(wr-k),BD_GIRD if gird is None else gird); D['clavicle'+s]=C; P=fk(D,P[IDX['root']])
    return P
def cc_hands(D,P,wr,blade,out=BD_ELB,gird=None):      # both hands flat on the mat; wr: where each wrist is
    for s,sg in(('.R',1.),('.L',-1.)):
        F,W0,_=bd_flat(s); W0=ry(BD_YAW*sg)@W0; P=cc_arm(D,P,s,wr[s],bd_pole(D,s,out),blade,gird)
        for n,m in F.items(): D[n+s]=W0@m
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
def cc_hips(D,dx):      # his hips over his knees, dx ahead of them
    g=bd_places(); P=fk(D,np.zeros(3)); h=bd_mid(P,'upperleg01'); L=min(SEG.values()); y=g['ky']+np.sqrt(max(0.,L*L-dx*dx-(abs(P[IDX['upperleg01.R']][2])-BD_KNEE)**2)); return fk(D,P[IDX['root']]+np.array([dx,y,0])-h)
def cc_balance(joints,blade):      # how far he leans and how far his hips are ahead of his knees, so that shoulders and hands stay as far apart as on a flat back, and what his back loses in length is shared: hips forward, shoulders back
    g=bd_places(); w=g['wrist']['.R']
    if 'arm' not in _CC: D=cc_spine(np.zeros(10),0.); P=cc_hips(D,0.); P=cc_arm(D,P,'.R',w,bd_pole(D,'.R',BD_ELB),0.); S_=P[IDX['upperarm01.R']]; _CC['arm']=(np.linalg.norm((S_-w)[:2]),S_[0]-w[0])
    R_,x0=_CC['arm']
    def off(v): D=cc_spine(joints,v[0]); P=cc_hips(D,v[1]); P=cc_arm(D,P,'.R',w,bd_pole(D,'.R',BD_ELB),blade); S_=P[IDX['upperarm01.R']]; return np.array([np.linalg.norm((S_-w)[:2])-R_,S_[0]-w[0]-x0+v[1]])
    v=np.array([-joints.sum()*.45,0.])
    for _ in range(6): e=off(v); J_=np.stack([(off(v+d)-e)/.5 for d in np.eye(2)*.5],1); v=v-np.linalg.solve(J_,e)
    return v
def cc_lean(joints,blade):      # the same, each worked out once
    g=bd_places(); k=tuple(np.round(np.r_[joints,blade,g['ky'],g['wrist']['.R'][1]],4))
    if k not in _CC: _CC[k]=cc_balance(np.array(joints,float),blade)
    return _CC[k]
def cc_at(joints,blade):      # on all fours with this spine
    g=bd_places(); b,dx=cc_lean(joints,blade); D=cc_spine(joints,b); P=cc_hips(D,dx); D['bd']=np.ones(1); D['cc']=np.ones(1)
    for s in('.R','.L'): P=bd_leg_at(D,P,s,g['knee'][s],g['ankle'][s],g['ft'])
    return D,cc_hands(D,P,g['wrist'],blade)
def cc(c): e,bl=cc_joints(c); return cc_at(e,bl)
def cc_curl(u): return cc(2*u-1)+([BD_MAT],)      # from the dip (0) through flat (.5) to the round (1)
CC_BACK=66.      # child's pose: how far his thighs lean back from upright when his seat is on his heels, degrees
CC_CHILD=(0.,8.,9.,8.,7.,8.,3.,3.,4.,4.)      # his back then: softly rounded over his thighs, his neck long
CC_SLIDE=16.      # how far his hands glide forward on the mat as he sits back, so that his arms stay long, cm
CC_LONG=-1.      # his arms then: how much further short of straight than on all fours, cm (less than none: a little straighter)
CC_REACH=(.35,.25)      # and how much of the arm's movement his shoulder blade and collarbone follow
def cc_sit(u,joints=None):      # from all fours, back flat (0), to child's pose (1)
    g=bd_places(); w=bd_e(u); q=np.array(CC_FLAT)*(1-w)+np.array(CC_CHILD)*w
    b0,dx0=cc_lean(CC_FLAT,0.); L=min(SEG.values()); dx=dx0*(1-w)-L*np.sin(np.radians(CC_BACK*w)); wr={s:x+np.array([CC_SLIDE*w,0,0]) for s,x in g['wrist'].items()}; W_=wr['.R']; R_=_CC['arm'][0]-CC_LONG*w; b=b0; gi=BD_GIRD+(CC_REACH[0]-BD_GIRD)*w
    pole=lambda D,s:unit(bd_pole(D,s,BD_ELB)*(1-w)+np.array([-.1,-.5,.8 if s=='.R' else -.8])*w)
    def arms(D,P,s):
        P=cc_arm(D,P,s,wr[s],pole(D,s),0.,gi); T=D['spine01']; a,e,k_=(HEADS[IDX[b_+s]] for b_ in('upperarm01','lowerarm01','wrist')); l1,l2=np.linalg.norm(e-a),np.linalg.norm(k_-e)
        for _ in range(4): C=slerp(T,aim(T,T@unit(e-a),P[IDX['lowerarm01'+s]]-P[IDX['upperarm01'+s]]),CC_REACH[1]*w); D['clavicle'+s]=C; P=fk(D,P[IDX['root']]); H=P[IDX['upperarm01'+s]]; k=ik2(H,wr[s],l1,l2,pole(D,s)); P=arm_set(D,P,s,unit(k-H),unit(wr[s]-k),gi); D['clavicle'+s]=C; P=fk(D,P[IDX['root']])
        return P
    for _ in range(7):      # lean him about his hips until his shoulder is an arm's length from his hand
        D=cc_spine(q,b); P=cc_hips(D,dx); P=arms(D,P,'.R'); S_=P[IDX['upperarm01.R']]; H=P[IDX['upperleg01.R']]; h,s_=H[:2],S_[:2]; r=np.linalg.norm(s_-h); d=W_[:2]-h; n=np.linalg.norm(d); c=np.clip((r*r+n*n-R_*R_)/(2*r*n),-1,1); up=np.arctan2(d[1],d[0])+np.arccos(c); b-=np.degrees(up-np.arctan2(*(s_-h)[::-1]))
    D=cc_spine(q,b); P=cc_hips(D,dx); D['bd']=np.ones(1); D['cc']=np.ones(1)
    for s in('.R','.L'): P=bd_leg_at(D,P,s,g['knee'][s],g['ankle'][s],g['ft'])
    for s,sg in(('.R',1.),('.L',-1.)):
        P=arms(D,P,s); F,W0,_=bd_flat(s); W0=ry(BD_YAW*sg)@W0
        for n,m in F.items(): D[n+s]=W0@m
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return D,P,[BD_MAT]
def cc_set(u): return cc_at(np.array(CC_FLAT)*u,0.)+([BD_MAT],)      # the bird dog's all fours, his back as it hangs (0), then made flat (1)
CC_THROWN=(-6.,-20.,-17.,-17.,-14.)      # the mistake, a little exaggerated: how far his upper back, his neck and his head are thrown back out of his back's line, degrees at each joint
def cc_throw(u): e,bl=cc_joints(-1.); e=e.copy(); e[5:]+=np.array(CC_THROWN)*bd_e(u); return cc_at(e,bl)+([BD_MAT],)      # in the dip, his neck long (0), his head thrown back (1)
class cc_with:      # all fours with something else under his knees or his hands, for as long as it lasts
    def __init__(s,**k): s.k=k
    def __enter__(s): s.g=bd_places(); _BDG['at']={**s.g,**s.k}
    def __exit__(s,*a): _BDG['at']=s.g
CC_PAD=(5.,1.2)      # a cushion under both knees: how high, and how far they sink in, cm
def cc_pad(u):      # on all fours, a cushion under his knees; his feet stay on the mat
    g=bd_places(); up=np.array([0,CC_PAD[0]-CC_PAD[1],0])
    with cc_with(ky=g['ky']+up[1],knee={s:k+up for s,k in g['knee'].items()}): D,P=cc(0.)
    return D,P,[BD_MAT,('cccushion',-9.,13.)]
_cc_make=make
def make(pr,*a):
    out=_cc_make([q for q in pr if q[0]!='cccushion'],*a)
    for q in pr:
        if q[0]=='cccushion': out+=softbox((q[1],FL+.1,-23.),(q[2],FL+CC_PAD[0]-.8,23.),a[0],2.,.8,6.5,44)
    return out
CC_FIST=(.17,-.985,0.)
def cc_fist_at(s):      # his fist stood on its knuckles, palm facing in, thumb ahead: each bone as the wrist sees it, how the wrist is turned, and how high it is
    if ('fist',s) not in _CC:
        G_=su_grip(s)[0]; W0=G_['wrist'].T; G_={n:W0@m for n,m in G_.items()}; sg=1. if s=='.R' else -1.; W_=basis(CC_FIST,(0,0,-sg))@basis(HAND[s]['hd'],HAND[s]['pn']).T; D=rotations(stand(),None)
        for n,m in G_.items(): D[n+s]=W_@m
        P=fk(D,np.zeros(3)); X=su_fingers(D,P,skin(D,P)); m=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.endswith(s) and n.startswith(('meta','finger'))]); _CC['fist',s]=(G_,W_,float(P[IDX['wrist'+s]][1]-X[m][:,1].min()))
    return _CC['fist',s]
def cc_fist(u):      # on all fours on his fists
    g=bd_places(); wr={s:np.array([w[0]+2.,FL+cc_fist_at(s)[2]-BD_HGIVE,w[2]]) for s,w in g['wrist'].items()}
    cc(0.); keep=_CC['arm']; _CC['arm']=(keep[0]+1.3,keep[1])      # his arms a little straighter: turned palm in, the same bend shows more
    with cc_with(wrist=wr):
        D,P=cc(0.); _CC['arm']=keep
        for s in('.R','.L'):
            G_,W_,_=cc_fist_at(s)
            for n,m in G_.items(): D[n+s]=W_@m
            settle(D,P,s); P=fk(D,P[IDX['root']])
    return D,P,[BD_MAT]
MOVES.update(cccurl=cc_curl,ccsit=cc_sit,ccset=cc_set,ccthrow=cc_throw,ccpad=cc_pad,ccfist=cc_fist)
_cc_df=deform
def deform(D,P):      # knees folded deep: the back of the thigh, the seat and the calf lie flat against each other instead of passing through
    X=_cc_df(D,P)
    return cc_fold(D,P,cc_belly(X)) if 'cc' in D else X
def cc_belly(X):      # the folds the body has low on its stomach, and the lower edge of its chest, would show as bumps under him: eased away
    if 'belly' not in _CC: v=RESTB-HEADS[IDX['root']]; st=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); own=WB[:,[IDX[n] for n in CC_CHAIN[:6]]+[IDX['pelvis.R'],IDX['pelvis.L']]].sum(1); _CC['belly']=(st((v[:,0]-1.)/5)*st((v[:,1]+9)/5)*st((30-v[:,1])/8)*st((15-np.abs(v[:,2]))/5)*own+st((v[:,0]-3.)/4)*st((v[:,1]-32)/4)*st((50-v[:,1])/5)*st((17-np.abs(v[:,2]))/3)*own)[:,None]
    X=X.copy()
    for _ in range(14): X+=_CC['belly']*.7*(nbr(X)-X)
    return X
CC_SHARE=-1.4      # where thigh and calf meet, from half way between their bones, cm: the thigh is the thicker
def cc_fold(D,P,X):
    big=WB; own=lambda s,*b:WB[:,[i for n,i in IDX.items() if n.startswith(b) and (n.endswith(s) or '.' not in n)]].sum(1); X=X.copy()
    for s,sg in(('.R',1.),('.L',-1.)):
        H,K_,A_=(P[IDX[b+s]] for b in('upperleg01','lowerleg01','foot')); f,t=unit(H-K_),unit(A_-K_); bend=180-np.degrees(np.arccos(np.clip(f@t,-1,1))); 
        if bend<105: continue
        side=X[:,2]*sg>0; m=unit(f+t); n=unit(f-t); v=X-K_; a=v@m; d=v@n-CC_SHARE; up=np.clip(own(s,'upperleg','pelvis','root')*2-.6,0,1)*side; lo_=np.clip(own(s,'lowerleg')*2-.6,0,1)*side; ft=np.clip(own(s,'foot')*2-.6,0,1)*side
        g=np.arange(0,62,2.); top=np.array([max(0.,d[(ft>.5)&(np.abs(a-x)<2.5)].max(initial=0.)) for x in g]); top=running(top,1); on=np.clip((a-5)/7,0,1); on=on*on*(3-2*on); h=np.interp(a,g,top)*(a>30)
        mu=np.maximum(0,h-d)*up*on*(np.abs(v[:,2])<15); ml=np.maximum(0,d)*lo_*on
        for q,sgn in((mu,1.),(ml,-1.)):
            e=q.copy()
            for _ in range(4): e=np.maximum(q,.5*e+.5*nbr(e[:,None])[:,0])
            X+=n*(sgn*e)[:,None]; X[:,2]+=.25*e*np.tanh(v[:,2]/4)
    return X
