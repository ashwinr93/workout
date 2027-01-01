# floorpush.py: the push-up, on the floor. Read at the end of moves.py, after pushbody.py, which does his hands, arms and the skin at his armpits. His straight line is the plank's (planktaps.py: pk_trunk, pk_legs), his feet up on their toes the incline push-up's. Every name of its own starts with fpu.
# He faces +x. The balls of his feet stay at x=0, his hands where they lie on the floor: under his shoulders with long arms. His body is one piece from heels to head and turns about the balls of his feet.
FPU_FEET=10.5      # each foot from the middle, cm: under his hips
FPU_ANKLE=92.      # the angle of sole to shin, which stays: his feet tip with him, degrees
FPU_HIP=2.5      # his hip joints this far above the line from ankles to shoulders, cm (PK_HIP)
FPU_ELB=38.      # how far out his elbows point at the bottom, degrees from his sides: angled back
FPU_TOP=30.      # and with long arms
FPU_YAW=3.      # his fingers point ahead and this much out, degrees
FPU_LOW=3.5      # how near the floor his chest or his face comes at the bottom, cm: whichever is first
FPU_BACK=(0.,1.5)      # each wrist from under its shoulder joint with long arms, cm: how far ahead, and how much further out than PBD_WIDE
FPU_NECK=(-6.,-2.)      # his neck and head this much higher than the plank's: his chest nears the floor with his face, not after it, and he looks at the floor just ahead of his hands, degrees
_FPU={}
def fpu_trunk(b): D=pk_trunk(b); D.update({n:rz(-a)@D[n] for n,a in(('neck01',FPU_NECK[0]/2),('neck02',FPU_NECK[0]),('neck03',FPU_NECK[0]),('head',FPU_NECK[0]+FPU_NECK[1]))}); return D
def fpu_line(th,hip=FPU_HIP,tr=0.,lg=0.):      # one straight line th degrees from the floor; without his arms. hip, tr, lg: his hips off that line, his trunk and his legs each turned more, for the mistake
    k=('b',None)
    if k not in _PK: _PK[k]=halve(-60.,40.,18,lambda e:pk_slope(fk(pk_trunk(90.+e),np.zeros(3)))<=0.)
    l_=th+lg+np.degrees(np.arcsin(hip/84.)); t_=th+tr-np.degrees(np.arcsin(hip/47.)); D=fpu_trunk(90.-t_+_PK[k]); P=fk(D,np.zeros(3)); a=pk_foot(D,'.R',(0.,FPU_FEET),0.,180.-FPU_ANKLE-th-lg*.6,-2.); h=pk_mid(P,'upperleg01'); L=np.sqrt(pk_L('.R')**2-(a[2]-P[IDX['upperleg01.R']][2]+h[2])**2); at=a*[1,1,0]+L*np.array([np.cos(np.radians(l_)),np.sin(np.radians(l_)),0]); P=fk(D,P[IDX['root']]+at-h)
    if lg or tr:      # his legs turned with their own slope first, so the knees stay on the side they bend to
        for n in('upperleg01','upperleg02','lowerleg01','lowerleg02'):
            for s in('.R','.L'): D[n+s]=rz(lg-tr)@D[n+s]
        P=fk(D,P[IDX['root']])
    P=pk_legs(D,P,{s:(0.,FPU_FEET,0.) for s in('.R','.L')}); D['pbd']=D['fpu']=np.ones(1); return D,P
def fpu_turn(): return {s:ry(-FPU_YAW*sg) for s,sg in(('.R',1.),('.L',-1.))}
def fpu_low(D,P): X=quick(D,P,PBD_FACE|PBD_CHEST); return float(X[:,1].min()-FL)
def fpu_place():      # where his hands are, and how steep he is at the top and the bottom, worked out once
    if 'g' not in _FPU:
        y=FL+bd_flat('.R')[2]-BD_HGIVE; wr=lambda P:{s:np.array([P[IDX['upperarm01'+s]][0]+FPU_BACK[0],y,sg*(abs(HEADS[IDX['upperarm01.R']][2])+PBD_WIDE+FPU_BACK[1])]) for s,sg in(('.R',1.),('.L',-1.))}
        top=halve(8.,38.,14,lambda t:(lambda D,P:pbd_far(D,P,wr(P),PBD_BLADE[0]))(*fpu_line(t))>=0); g=dict(top=top,wr=wr(fpu_line(top)[1]),T=fpu_turn()); g['low']=halve(-5.,top,14,lambda t:fpu_low(*fpu_line(t))>=FPU_LOW); _FPU['g']=g
        D,P=fpu_line(g['low']); X=quick(D,P,PBD_CHEST); F=quick(D,P,PBD_FACE); print('LOG push-up: slopes',round(top,1),'to',round(g['low'],1),'chest off the floor at the bottom',round(float(X[:,1].min()-FL),1),'face',round(float(F[:,1].min()-FL),1),'his shoulders go ahead of his wrists by',round(float(P[IDX['upperarm01.R']][0]-g['wr']['.R'][0]),1))
    return _FPU['g']
def fpu_done(D,P,ab,blade): g=fpu_place(); return D,pbd_hands(D,P,g['wr'],g['T'],ab,blade),[]
def fpurep(u): g=fpu_place(); return fpu_done(*fpu_line(g['top']+(g['low']-g['top'])*u),FPU_TOP+(FPU_ELB-FPU_TOP)*min(1.,2*u),PBD_BLADE[0]+(PBD_BLADE[1]-PBD_BLADE[0])*u)      # the push-up: long arms (0), his chest nearly at the floor (1)
FPU_PIKE=(17.,)      # the mistake, his hips piking up: how much steeper his legs go, degrees; his trunk follows from his hands
def fpupike(u):      # at the top of the push-up: in line (0), his hips piked up (1); his hands and the balls of his feet stay
    g=fpu_place()
    if u<=0: return fpurep(0.)
    lg=FPU_PIKE[0]*u; c=halve(-70.,0.,16,lambda c:pbd_far(*fpu_line(g['top'],tr=c,lg=lg),g['wr'],PBD_BLADE[0])>=0); return fpu_done(*fpu_line(g['top'],tr=c,lg=lg),FPU_TOP,PBD_BLADE[0])
# ---- getting there, as the plank's (pk_into): on hands and knees, his hands where they will stay; one leg straightened back on to its toes, then the other
FPU_LEGS=((.04,.49),(.49,.94))      # when each leg goes back, as a part of the whole
FPU_KNEE=9.5      # each knee from the middle, cm
FPU_TUCK=74.      # his toes tucked under there: how far his heels are up, degrees
def fpu_fours():      # on hands and knees: his shoulders over his hands, his hips just behind his knees, his back level or nearly
    if 'f' not in _FPU:
        D1,P1=fpu_line(fpu_place()['top']); S_=pk_mid(P1,'upperarm01'); ky=bd_places()['ky']; L1=SEG['.R']; D=pk_trunk(90.); P=fk(D,np.zeros(3)); r=np.linalg.norm((pk_mid(P,'upperarm01')-pk_mid(P,'upperleg01'))[:2]); hz=abs(P[IDX['upperleg01.R']][2]); hy=ky+np.sqrt(L1*L1-(hz-FPU_KNEE)**2-PK_FOURS[2]**2)-.3; hx=S_[0]-np.sqrt(r*r-(S_[1]-hy)**2); kx=hx+PK_FOURS[2]; o=iu_foot(D,'.R',FPU_TUCK); ay=iu_ball('.R')[1]+o[1]; ax=kx-np.sqrt(SEG2['.R']**2-(ay-ky)**2)
        _FPU['f']=dict(hip=np.array([hx,hy,0]),ball=ax-o[0],S0=S_,S1=S_); print('LOG push-up from all fours: hips',round(float(hx),1),round(float(hy-FL),1),'toes',round(float(ax-o[0]),1),'shoulders',round(float(S_[1]-FL),1))
    return _FPU['f']
def fpuin(u):
    if u>=1: return fpurep(0.)
    f=fpu_fours(); g=fpu_place(); D1,P1=fpu_line(g['top']); h1=pk_mid(P1,'upperleg01'); w=bd_e((u-.05)/.9); v=[bd_e((u-a)/(b-a)) for a,b in FPU_LEGS]; bump=lambda a,b:np.sin(np.pi*min(1.,max(0.,(u-a)/(b-a))))**2; side=PK_LEAN*(bump(*FPU_LEGS[1])-bump(*FPU_LEGS[0]))
    h=f['hip']+(h1-f['hip'])*w+np.array([0,0,side]); d=f['S0']-h; sl=float(np.degrees(np.arctan2(d[1],d[0]))); D=fpu_trunk(90.-sl+_PK['b',None]); P=fk(D,np.zeros(3)); P=fk(D,P[IDX['root']]+h-pk_mid(P,'upperleg01')); D['pbd']=D['fpu']=np.ones(1)
    for s,sg,q in(('.R',1.,v[0]),('.L',-1.,v[1])):      # a leg goes back by its knee opening and the whole of it swinging, each at an even pace, so that the knee never snaps straight
        H=P[IDX['upperleg01'+s]]; l1,l2=SEG[s],SEG2[s]; b0=(f['ball'],sg*FPU_KNEE); b1=(0.,sg*FPU_FEET); A0=pk_foot(D,s,b0,0.,FPU_TUCK,-2.); pt=FPU_TUCK; ank=A0
        if q>0:
            p1=halve(25.,95.,16,lambda p:np.linalg.norm(pk_foot(D,s,b1,0.,p,-2.)-H)<=pk_L(s)); A1=pk_foot(D,s,b1,0.,p1,-2.); open_=lambda A:np.arccos(np.clip((l1*l1+l2*l2-((A-H)@(A-H)))/(2*l1*l2),-1,1)); dip=lambda A:np.arctan2(H[1]-A[1],H[0]-A[0])
            o_,d_=(g_(A0)+(g_(A1)-g_(A0))*q for g_ in(open_,dip)); d_-=np.radians(PK_UP)*np.sin(np.pi*q); r=np.sqrt(l1*l1+l2*l2-2*l1*l2*np.cos(o_)); zz=A0[2]+(A1[2]-A0[2])*q-H[2]; r=np.sqrt(r*r-zz*zz); ank=np.array([H[0]-r*np.cos(d_),H[1]-r*np.sin(d_),H[2]+zz]); pt=FPU_TUCK+(p1-FPU_TUCK)*q
        h_,k_,a_=(P1[IDX[b+s]] for b in('upperleg01','lowerleg01','foot')); w_=unit(a_-h_); w_=unit(k_-h_-w_*((k_-h_)@w_)); kn=ik2(H,ank,l1,l2,unit(np.array([.35,-1.,0.]))*(1-q**3)+w_*q**3); P=bd_leg_at(D,P,s,kn,ank,0.); pk_foot(D,s,b0,0.,pt,-2.); P=fk(D,P[IDX['root']])
    return fpu_done(D,P,FPU_TOP,PBD_BLADE[0])
_fpu_df=deform
def deform(D,P):      # his stomach and the lower edge of his chest smooth, and nothing of him through the floor
    X=_fpu_df(D,P)
    if 'fpu' not in D: return X
    X=cc_belly(X); return np.stack([X[:,0],np.maximum(X[:,1],FL+.12-BD_SINK*(1-np.exp(-np.maximum(0,FL-X[:,1])/2))),X[:,2]],1)
def fpu_spots(D,P):      # and the floor under his chest and his face, the balls of his feet, his eyes, and a place ahead of his hands
    r=pbd_spots(D,P,'fpu'); X=POSED['X']; c=X[PBD_CHEST]; c=c[np.where(np.abs(RESTB[PBD_CHEST][:,2])<6,c[:,1],99.).argmin()]; f=X[PBD_FACE]; f=f[f[:,1].argmin()]; e=P[IDX['head']]+D['head']@np.array([10.,7.,0.]); g=lambda p:np.array([p[0],FL,p[2]])
    for s,n in(('.R','R'),('.L','L')): b=P[IDX['foot'+s]]+D['foot'+s]@(iu_ball(s)-HEADS[IDX['foot'+s]]); r['ball'+n]=g(b); r['hip'+n]=P[IDX['upperleg01'+s]]
    r.update(fpufront=c,fpufrontF=g(c),fpuface=f,fpufaceF=g(f),fpueye=e,fpueyeF=g(e)); return r
FPU_ALL=('fpurep','fpuin','fpupike')
MOVES.update(fpurep=fpurep,fpuin=fpuin,fpupike=fpupike)
