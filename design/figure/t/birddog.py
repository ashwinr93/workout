# birddog.py: the bird dog. Read at the end of moves.py, after deadbug.py: it is the dead bug turned over, and uses its open hand (easy_hand) and overhead armpit, the push-up's straight trunk (iu_trunk) and the press's arms (arm_set). Every name of its own starts with bd.
# He faces +x. His knees, shins, feet and hands have fixed places on the mat; the trunk is one straight piece over them, and each arm and leg is given by how far it has gone, 0 (on the mat) to 1 (reached out, level with his body).
BD_MAT=('mat',-100,112,40)      # long enough for his feet and his hands
BD_GIVE=.6      # how far his knees, shins and feet press into the mat, cm
BD_KNEE=9.5      # each knee from the middle, cm: his hip joints are 10.8
BD_HAND=(1.,0.)      # each wrist from under its shoulder joint, cm: how far ahead, and how far out
BD_YAW=2.      # his fingers point ahead and this much in, degrees
BD_SOFT=1.0      # how much further than an arm that looks straight his elbows are from locked, cm
BD_NECK=(-10.,-15.)      # neck and head against the line of his back, degrees up: he looks at the floor
BD_ARM=(-6.,4.,.42,.20)      # the arm reached out: how far it is from the line of his trunk, degrees up; how far it points out; how much his shoulder blade and his collarbone go with it
BD_LEG=(1.,3.,50.)      # the leg reached out: how far the thigh is from the line of his trunk, degrees up; how soft the knee is; how far the foot points past a right angle
BD_SHIFT=(0.,.7)      # how far his weight goes over the hand and the knee that stay, cm: along him, and to the side of that knee
_BDG={}
bd_e=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
bd_mid=lambda P,b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2
BD_OPEN=(.22,1.9)      # the open hand: fingers a little longer and closer than the dead bug's
BD_HGIVE=.2      # and his hands, cm: less, or a fingertip goes under
def bd_flat(s):      # his hand flat on the mat, worked out once: the row's palm (palm_down), its fingers laid along the mat by their own skin (su_fingers). Each bone's turn, and how high the wrist is
    if ('flat',s) in _BDG: return _BDG['flat',s]
    H=HAND[s]; G_,a,y=palm_down(s); a=np.radians(a); W_=basis((np.cos(a),-np.sin(a),0),(-np.sin(a),-np.cos(a),0))@basis(H['hd'],H['pn']).T; ax=np.cross(H['hd'],H['pn']); D=rotations(stand(),None); F=su_skin(s); f=su_spread(s); w=IDX['wrist'+s]
    for n,m in G_.items(): D[n+s]=W_@m
    for i in range(1,5): D[f'metacarpal{i}{s}']=W_.copy()
    P=fk(D,np.zeros(3)); X0=skin(D,P); own=F['W'].argmax(1); t={i:np.array([-4.,8.,4.]) for i in range(2,6)}; tr=lambda d:min((about(H['pn'],d),about(H['pn'],-d)),key=lambda q:abs(np.degrees(np.arctan2((q@H['hd'])@ax,(q@H['hd'])@H['hd']))+d))
    seg={i:[F['v'][(own==j)&(F['L'][:,0]>lo)&(F['L'][:,0]<=hi)] for lo,hi in((lambda k,e:((k+2.2,k+(e-k)*SU_BONES[0]),(k+(e-k)*SU_BONES[0],k+(e-k)*SU_BONES[1]),(k+(e-k)*SU_BONES[1],99.)))(F['f'][i]['k'][0],F['f'][i]['tip']))] for j,i in enumerate(range(2,6))}
    def cost(t):      # each finger by itself: how far each of its three parts is from just touching
        for i in t:
            for k,c in enumerate(np.cumsum(t[i])): D[f'finger{i}-{k+1}{s}']=W_@about(ax,c)@tr(BD_SPREAD*f[i])
        X=su_fingers(D,P,X0); r={}
        for i in t: g=np.array([X[v][:,1].min()-P[w][1]+y+.1 for v in seg[i]]); r[i]=(np.abs(g).sum()+6*np.maximum(0,-.3-g).sum()+.012*np.abs(t[i]-[-4,8,4]).sum(),g)
        return r
    best=cost(t)
    for step in(8.,4.,2.,1.):
        for _ in range(2):
            for k in range(3):
                for d in(step,-step):
                    q={i:t[i]+d*np.eye(3)[k] for i in t}; c=cost(q)
                    for i in t:
                        if c[i][0]<best[i][0]: best[i]=c[i]; t[i]=q[i]
    cost(t); print('LOG bird dog flat hand',s,{i:(t[i].round().tolist(),best[i][1].round(2).tolist()) for i in t}); _BDG['flat',s]=({n:W_.T@D[n+s] for n in SUHA},W_,y); return _BDG['flat',s]
BD_SPREAD=.5      # how far a flat hand's fingers are closed from the spread they are modelled with
def bd_trunk(lean,dp=0.,dl=0.,dt=0.,ne=0.,he=0.):      # his trunk leaned forward as one piece, degrees (90 lies level, face down); dp, dl, dt: the pelvis, the lower back and the chest tipped further; ne, he: neck and head brought up
    D=iu_trunk(lean+dt,lean+dp,lean+dl,lean+dt-ne+IU_NECK[0],lean+dt-he+IU_NECK[1]); return D
def bd_bones(D,s,th,sh,ft,out=0.):      # one leg by the lean of its thigh, shin and foot, degrees (0 as he stands, -90 pointing back)
    c=s[1]; R=stand(); turn(R,['pelvis'],D['root']@stand()['pelvis'].T); turn(R,['femur'+c],rz(th)); turn(R,['tibia'+c],rz(sh)); turn(R,['foot'+c],rz(ft)@ry(out*(1 if s=='.R' else -1))); Q=rotations(R,None)
    for b in('upperleg01','upperleg02','lowerleg01','lowerleg02','foot'): D[b+s]=Q[b+s]
def bd_leg_at(D,P,s,knee,ankle,ft):      # one leg to a knee and an ankle, both given; ft: the foot's lean
    H=P[IDX['upperleg01'+s]]; lean=lambda v:float(np.degrees(np.arctan2(v[0],-v[1]))); bd_bones(D,s,lean(knee-H),lean(ankle-knee),ft,BD_FOOTIN); P=fk(D,P[IDX['root']]); K0,A0_=P[IDX['lowerleg01'+s]],P[IDX['foot'+s]]; f,t=aim(EYE3,K0-H,knee-H),aim(EYE3,A0_-K0,ankle-knee)
    for b in('upperleg01','upperleg02'): D[b+s]=f@D[b+s]
    for b in('lowerleg01','lowerleg02'): D[b+s]=t@D[b+s]
    return fk(D,P[IDX['root']])
BD_FOOTIN=3.      # how much each foot turns, degrees
def bd_places():      # where everything rests, worked out once: how the shin and the foot lie, how high the hips are, how much his back slopes up to his shoulders, where his hands go
    if 'at' in _BDG: return _BDG['at']
    s='.R'; big=np.argmax(WB,1); foot=big==IDX['foot'+s]; toe=foot&(RESTB[:,0]>iu_ball(s)[0]+3.); inst=foot&(RESTB[:,0]<iu_ball(s)[0]-1.); low_=np.isin(big,[IDX[b+s] for b in('upperleg02','lowerleg01','lowerleg02')]); v=RESTB-HEADS[IDX['lowerleg01'+s]]; kn=low_&(np.abs(v[:,1])<9); sh,ft=-90.,-160.
    for _ in range(7):
        D=bd_trunk(90.); bd_bones(D,s,0.,sh,ft,BD_FOOTIN); P=fk(D,np.zeros(3)); X=_bd_df(D,P); k,i,t=(float(X[m][:,1].min()) for m in(kn,inst,toe)); ft+=np.degrees(np.arctan((t-i)/11.))*.8; sh+=np.degrees(np.arctan((min(i,t)-k)/46.))*.9
    H,K_,A_=(P[IDX[b+s]] for b in('upperleg01','lowerleg01','foot')); y=lambda p:p[1]-k-BD_GIVE; g=dict(sh=sh,ft=ft,ky=FL+y(K_),ay=FL+y(A_),ax=A_[0]-K_[0]); g['knee']={q:np.array([0,g['ky'],sg*BD_KNEE]) for q,sg in(('.R',1.),('.L',-1.))}; g['ankle']={q:g['knee'][q]+np.array([g['ax'],g['ay']-g['ky'],0]) for q in g['knee']}
    wy=FL+bd_flat(s)[2]-BD_HGIVE
    def far(lean): D,P=bd_body(lean,g); S_=P[IDX['upperarm01'+s]]; return np.hypot(S_[1]-wy,BD_HAND[0])<=long_arm(P,s)-BD_SOFT
    g['lean']=halve(60.,95.,13,far); D,P=bd_body(g['lean'],g); S_=P[IDX['upperarm01'+s]]; g['wrist']={q:np.array([S_[0]+BD_HAND[0],wy,sg*(S_[2]+BD_HAND[1])]) for q,sg in(('.R',1.),('.L',-1.))}
    print('LOG bird dog: shin lies',round(sh,1),'foot',round(ft,1),'left over knee, instep, toes',round(k-min(k,i,t),2),round(i-min(k,i,t),2),round(t-min(k,i,t),2),'knee, ankle up',round(g['ky']-FL,1),round(g['ay']-FL,1),'hips up',round(float(P[IDX['upperleg01.R']][1]-FL),1),'shoulders up',round(float(S_[1]-FL),1),'back slopes',round(90-g['lean'],1),'hand from knee',round(float(g['wrist']['.R'][0]),1)); _BDG['at']=g; return g
def bd_body(lean,g,dx=0.,dz=0.,**k):      # the trunk over his knees: dx ahead of them, dz to the side
    D=bd_trunk(lean,**{'ne':BD_NECK[0],'he':BD_NECK[1],**k}); P=fk(D,np.zeros(3)); h=bd_mid(P,'upperleg01'); L=min(SEG.values()); hz=abs(P[IDX['upperleg01.R']][2]); y=g['ky']+np.sqrt(L*L-dx*dx-(abs(dz)+abs(hz-BD_KNEE))**2); return D,fk(D,P[IDX['root']]+np.array([dx,y,dz])-h)
def bd_pole(D,s,ab): T=D['spine01']; a=np.radians(ab); return T@np.array([0,-np.cos(a),(1. if s=='.R' else -1.)*np.sin(a)])      # which way his elbow points: towards his feet, and ab degrees out
def bd_reach_ik(D,P,s,wr,pole,gird,coll):      # his arm to a wrist, the shoulder blade and the collarbone going with it
    T=D['spine01']; a=unit(HEADS[IDX['lowerarm01'+s]]-HEADS[IDX['upperarm01'+s]])
    for _ in range(5): H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); P=arm_set(D,P,s,unit(k-H),unit(wr-k),gird); D['clavicle'+s]=slerp(T,aim(T,T@a,unit(k-H)),coll); P=fk(D,P[IDX['root']])
    return P
BD_ELB=28.; BD_GIRD=.3
BD_LONG=(.12,1.7); BD_THUMB=((38,20),(12,28),(6,22))      # the hand that reaches: its fingers' bend and closeness; each thumb bone, degrees out from the first finger's side and towards the palm (a little flatter and the thumb goes into the finger)
def bd_long(s):      # the hand that reaches: fingers long and together, the thumb lying along them, so that it is a hand from behind and above as well as from the side
    if ('bdlong',s) not in _D:
        Q=dict(easy_hand(s,*BD_LONG)); hd,pn=HAND[s]['hd'],HAND[s]['pn']; b=[HEADS[IDX[f'finger1-{k}'+s]] for k in(1,2,3)]; o=HEADS[IDX['finger2-1'+s]]-HEADS[IDX['finger5-1'+s]]; o=unit(o-hd*(o@hd)-pn*(o@pn))
        for k,(a,p) in enumerate(np.radians(BD_THUMB)): n=f'finger1-{k+1}'; v=unit(b[min(k+1,2)]-b[min(k,1)]); Q[n]=aim(Q[n],Q[n]@v,(hd*np.cos(a)+o*np.sin(a))*np.cos(p)+pn*np.sin(p))
        _D['bdlong',s]=Q
    return _D['bdlong',s]
def bd_arm(D,P,s,u,wr=None,soft=0.):      # one arm at u: the hand flat on the mat (0), picked up, and reached out ahead beside his ear (1)
    g=bd_places(); sg=1. if s=='.R' else -1.; F,W0,_=bd_flat(s); W0=ry(BD_YAW*sg)@W0; w0=g['wrist'][s] if wr is None else wr; p0=bd_pole(D,s,BD_ELB)
    if u<=0:
        P=bd_reach_ik(D,P,s,w0,p0,BD_GIRD,0.)
        for n,m in F.items(): D[n+s]=W0@m
        settle(D,P,s); return fk(D,P[IDX['root']])
    up,out,gi,co=BD_ARM; o=np.radians(out); th=180.-g['lean']+up; to=lambda a:np.array([np.sin(np.radians(a))*np.cos(o),-np.cos(np.radians(a))*np.cos(o),sg*np.sin(o)]); f=.47      # th: the arm's lean from hanging straight down
    E1={k:v.copy() for k,v in D.items()}; P1=P.copy()
    for _ in range(2): P1=arm_set(E1,P1,s,to(th-(BD_SOFTR+soft)*f),to(th+(BD_SOFTR+soft)*(1-f)),gi); T=E1['spine01']; a=unit(HEADS[IDX['lowerarm01'+s]]-HEADS[IDX['upperarm01'+s]]); E1['clavicle'+s]=slerp(T,aim(T,T@a,to(th-(BD_SOFTR+soft)*f)),co); P1=fk(E1,P1[IDX['root']])
    S1,w1,e1=(P1[IDX[b+s]] for b in('upperarm01','wrist','lowerarm01')); d1=to(th+(BD_SOFTR+soft)*(1-f)*.75); W1=basis(d1,np.array(BD_PALM)*[1,1,-sg])@basis(HAND[s]['hd'],HAND[s]['pn']).T
    S0=P[IDX['upperarm01'+s]]; r0,r1=w0-S0,w1-S1; an=lambda v:np.degrees(np.arctan2(v[0],-v[1])); a0,a1=an(r0),an(r1); l0,l1=(np.hypot(v[0],v[1]) for v in(r0,r1)); w=bd_e(u); q=a0+(a1-a0)*w; l=(l0+(l1-l0)*w)*(1-BD_BEND*np.sin(np.pi*min(1.,u*1.15)**.75)); S_=S0+(S1-S0)*w; wr=S_+np.array([l*np.sin(np.radians(q)),-l*np.cos(np.radians(q)),r0[2]+(r1[2]-r0[2])*w]); p1=e1-(S1+w1)/2; turned=rz(q-a0)@unit(p0); pole=unit(turned)*(1-w)+unit(p1)*w
    P=bd_reach_ik(D,P,s,wr,pole,BD_GIRD+(gi-BD_GIRD)*w,co*w); x=bd_e(u/.85); W_=slerp(W0,W1,x); E_=bd_long(s); y=bd_e(u/.5)
    for n in F: D[n+s]=W_@slerp(F[n],E_[n],y)
    settle(D,P,s); return fk(D,P[IDX['root']])
BD_SOFTR=32.      # the reached arm's elbow, degrees: what looks straight, from the side and from behind (measure.py); soft: more, where the sagging chest tips up under it
BD_PALM=(0.,-.35,1.)      # reached out, his palm faces in and a little down, his thumb up
BD_BEND=.20      # how much his elbow folds to bring the hand off the mat, as a part of the arm's length
def bd_leg(D,P,s,u,high=0.):      # one leg at u: kneeling on the mat (0), slid back and up, and straight out behind him (1); high: lifted this much further, degrees
    g=bd_places()
    if u<=0: return bd_leg_at(D,P,s,g['knee'][s],g['ankle'][s],g['ft'])
    H=P[IDX['upperleg01'+s]]; lean=lambda v:float(np.degrees(np.arctan2(v[0],-v[1]))); t0,s0=lean(g['knee'][s]-H),lean(g['ankle'][s]-g['knee'][s]); up,soft,pt=BD_LEG; t1=-g['lean']-up-high; s1=t1-soft; f0,f1=g['ft'],s1-pt; w=bd_e(u); th=t0+(t1-t0)*w; sh=s0+(s1-s0)*w-BD_FOLD*np.sin(np.pi*min(1.,u*1.1))**2
    bd_bones(D,s,th,sh,f0+(f1-f0)*bd_e(u/.8),BD_FOOTIN*(1-w)); out=(1. if s=='.R' else -1.)*np.degrees(np.arctan((H[2]-g['knee'][s][2])*(1. if s=='.R' else -1.)/SEG[s]))*(1-w); M_=rx(-out)
    for b in('upperleg01','upperleg02'): D[b+s]=M_@D[b+s]
    return fk(D,P[IDX['root']])
BD_FOLD=4.      # how much the shin lags on the way, so the foot clears the mat, degrees
def bd(aR=0.,aL=0.,lR=0.,lL=0.,sh=0.,sag=0.):      # on all fours; sh: how much of his weight has gone over the hand and knee that stay (+ over his right knee); sag: how much of the mistake
    g=bd_places(); at_=lambda dt:bd_body(g['lean'],g,BD_SHIFT[0]*abs(sh),BD_SHIFT[1]*sh,dp=BD_SAG[0]*sag,dl=BD_SAG[1]*sag,dt=dt)
    # his chest tips back up as far as it must for his shoulders to stay as high as they were
    dt=-halve(0.,45.,12,lambda m:bd_mid(at_(-m)[1],'upperarm01')[1]>bd_mid(bd_body(g['lean'],g,BD_SHIFT[0]*abs(sh),BD_SHIFT[1]*sh)[1],'upperarm01')[1]) if sag>0 else 0.
    D,P=at_(dt); D['bd']=np.ones(1)
    for s,l in(('.R',lR),('.L',lL)): P=bd_leg(D,P,s,l,BD_SAG[2]*sag if l>0 else 0.)
    for s,a in(('.R',aR),('.L',aL)): P=bd_arm(D,P,s,a,soft=8*sag)
    return D,P
BD_SAG=(30.,20.,34.)      # the mistake at its worst, a little exaggerated: the pelvis and the lower back tipped forward, and the leg lifted past level, degrees
bd_lift=lambda u:min(1.,max(0.,(u-.07)/.93)); bd_over=lambda u:bd_e(u/.4)      # his weight goes over first, then the hand and the knee leave the mat
def bd_a(u): v=bd_lift(u); return bd(aL=v,lR=v,sh=-bd_over(u))+([BD_MAT],)      # one arm and the opposite leg
def bd_b(u): v=bd_lift(u); return bd(aR=v,lL=v,sh=bd_over(u))+([BD_MAT],)      # the other two
def bd_sag(u): return bd(aL=1.,lR=1.,sh=-1.,sag=bd_e(u))+([BD_MAT],)      # reached out and level (0); the leg lifted higher, the lower back sagging with it (1)
BD_KNEELHAND=(3.,2.,12.)      # kneeling tall, his hands hang beside his thighs: how far ahead of the shoulder joint, how far out, and how far short of straight the arm is, cm
def bd_on(u):      # knelt up tall on the mat (0); hips back, hands reaching down to the mat ahead of him (.75); his weight brought over them, on all fours (1)
    g=bd_places(); w=bd_e(u/.97); lean=g['lean']*w; back=-13.*np.sin(np.pi*min(1.,u/.97))**1.3; D,P=bd_body(lean,g,back,ne=BD_NECK[0]*w,he=BD_NECK[1]*w); D['bd']=np.ones(1)
    if u>=1: return bd()+([BD_MAT],)
    for s in('.R','.L'): P=bd_leg_at(D,P,s,g['knee'][s],g['ankle'][s],g['ft'])
    for s,sg in(('.R',1.),('.L',-1.)):
        F,W0,_=bd_flat(s); W0=ry(BD_YAW*sg)@W0; S_=P[IDX['upperarm01'+s]]; L=long_arm(P,s); f,o,sh_=BD_KNEELHAND; a_=S_+unit(np.array([f,-L,o*sg]))*(L-sh_*.1); b_=g['wrist'][s]; v=bd_e(u/.8); wr=a_+(b_-a_)*v+np.array([4.,5.,0])*np.sin(np.pi*v); d=wr-S_; r=np.linalg.norm(d); lim=L-.4
        if r>lim: wr=S_+d*lim/r if u<.7 else wr
        P=bd_reach_ik(D,P,s,wr,bd_pole(D,s,BD_ELB),BD_GIRD,0.); W1=basis((.12,-1,0),(0,0,-sg))@basis(HAND[s]['hd'],HAND[s]['pn']).T; E_=easy_hand(s,*BD_OPEN); x=bd_e((u-.25)/.53); W_=slerp(W1,W0,x); y=bd_e((u-.5)/.3)
        for n in F: D[n+s]=W_@slerp(E_[n],F[n],y)
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return D,P,[BD_MAT]
_bd_df=deform
def deform(D,P):      # whole fingers, a smooth armpit under the arm that reaches, and flesh that lies flat where it rests on the mat
    X=_bd_df(D,P)
    if 'bd' not in D: return X
    X=armpit(D,P,su_fingers(D,P,X)); return np.stack([X[:,0],np.maximum(X[:,1],FL+.12-BD_SINK*(1-np.exp(-np.maximum(0,FL-X[:,1])/2))),X[:,2]],1)
BD_SINK=.05
def bd_spots(D,P):      # places the marks need: each shoulder, wrist, hip, knee and ankle, the middle of each hand and each heel; the ends of a line across the back of his hips; his back from tail to shoulders; the middles of the muscles on the skin
    X=POSED['X']; big=np.argmax(WB,1); near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; r={}; T=D['root']; c=bd_mid(P,'upperleg01')
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)):
        f=big==IDX['foot'+s]; h=HEADS[IDX['upperleg01'+s]]; a=HEADS[IDX['upperarm01'+s]]; r.update({'sho'+n:P[IDX['upperarm01'+s]],'wri'+n:P[IDX['wrist'+s]],'hand'+n:P[IDX['finger3-1'+s]],'hip'+n:P[IDX['upperleg01'+s]],'bdhead':P[IDX['head']]+D['head']@np.array([1.,8.,0]),'knee'+n:P[IDX['lowerleg01'+s]],'ank'+n:P[IDX['foot'+s]],'heel'+n:X[f][np.argmin(RESTB[f][:,0])],'lev'+n:c+T@np.array([0.,-5.,sg*27.]),'glu'+n:near(h+np.array([-12.,-3.,sg*2.])),'delt'+n:near(a+np.array([-3.,2.,sg*6.])),'loin'+n:near(HEADS[IDX['spine03']]+np.array([-12.,2.,sg*3.])),'under'+n:np.array([P[IDX['wrist'+s]][0]+5.,FL,P[IDX['wrist'+s]][2]])})
    a_,b_=(HEADS[IDX[b]] for b in('spine05','spine01')); r['abs']=near(np.array([a_[0]+14.,(a_[1]+b_[1])/2-2.,1.5])); r['bdtail']=near(HEADS[IDX['root']]+np.array([-14.,2.,1.])); r['bdwaist']=near(HEADS[IDX['spine04']]+np.array([-12.,2.,1.])); r['bdtop']=near(HEADS[IDX['spine01']]+np.array([-14.,4.,1.])); return r
def bd_weight(P):      # the middle of his weight (the shares measure.py uses), and how far it is to the side of the line from the hand to the knee that stay on the mat, cm: (for the right hand and left knee, for the left hand and right knee)
    j=lambda b,s:P[IDX[b+s]]; m=(P[IDX['head']]*.081+(bd_mid(P,'upperarm01')+bd_mid(P,'upperleg01'))/2*.497).copy()
    for s in('.R','.L'):
        S_,E_,W_,H,K_,A_=(j(b,s) for b in('upperarm01','lowerarm01','wrist','upperleg01','lowerleg01','foot')); m+=.028*(S_+(E_-S_)*.44)+.022*(E_+(W_-E_)*.68)+.10*(H+(K_-H)*.43)+.0465*(K_+(A_-K_)*.43)+.0145*(A_+(A_-K_)/np.linalg.norm(A_-K_)*5)
    m/=.578+2*(.028+.022+.10+.0465+.0145); r=[]
    for h,k in(('.R','.L'),('.L','.R')): a,b=(j('lowerleg01',k)*[1,0,1],j('wrist',h)*[1,0,1]+np.array([5.,0,0])); t=unit(b-a); r.append(float(np.cross(t,m*[1,0,1]-a)[1]))
    return m,r
MOVES.update(birda=bd_a,birdb=bd_b,birdsag=bd_sag,birdon=bd_on,birdbrace=lambda u:bd()+([BD_MAT],))
