# lying.py: the lying hamstring stretch, a hold. Read at the end of moves.py, after deadbug.py (his body lying on the mat, easy_hand) and cross.py (xb_near, xb_seg: a hand fitted to a limb). Every name of its own starts with lh.
# On his back, head toward -x, feet toward +x. The right leg, the near one, is the one he stretches; the other lies on the mat. Only four things move: that thigh (lh_leg), its shin, his hands (lh_hands), and his breath. His hips, his back, his head and the other leg never do.
LH_TUCK=5.      # how far his pelvis is rolled back from standing, degrees: the bridge presses his lower back flat with 12; here it only rests
LH_OUT=11.      # how far a leg that lies on the mat rolls outward by itself, degrees
LH_SOFT=2.      # a leg lying straight keeps its knee this soft, degrees
LH_THIGH=197.      # the thigh held: 180 is straight up, more is toward his chest, degrees
LH_BENT=90.      # the shin's lean while he takes hold: the lower leg hangs, about level (90 is level)
LH_KNEE=(25.,28.)      # how far the knee stays bent in the stretch, breathed out and breathed in, degrees
LH_FOOT=20.      # how far his foot points away from square to the shin: a foot nobody is holding, degrees
LH_LIFT=.12      # how much of the way the heel is drawn in along the mat before it rises
LH_BOB=(42.,8.)      # the mistake: the knee's bend at the two ends of a bounce, degrees
LH_IN=8.      # the raised thigh comes this much in toward the middle of his chest, degrees
LH_SIGN=-1.
LH_MAT=('mat',-118,112,46)
_LH={}
GRP['lhhams']=['bf','st','sm']      # the hamstrings, by a name of their own, so that joints.py can leave out a scrap of their red on the other thigh, which touches this one as he stands
lh_low=low      # measure.py uses the name low for something else
lh_e=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
lh_mix=lambda a,b,u:a+(b-a)*u
def lh_bones(D,s,th,sh,ft,out=0.,in_=0.):      # one leg by the lean of its thigh, shin and foot, degrees (90 straight out along the mat, 180 straight up), the whole of it rolled outward round its thigh
    c=s[1]; R=stand(); turn(R,['pelvis'],D['root']@stand()['pelvis'].T); t=np.radians(th); M=rx(LH_SIGN*in_)@about(np.array([np.sin(t),-np.cos(t),0.]),out*(-1. if s=='.R' else 1.))
    for n,a in(('femur',th),('tibia',sh),('foot',ft)): turn(R,[n+c],M@rz(a))
    Q=rotations(R,None)
    for b in('upperleg01','upperleg02','lowerleg01','lowerleg02','foot'): D[b+s]=Q[b+s]
def lh_trunk(th,hd): tk=LH_TUCK; return trunk_at(90+th+tk,90+th+.6*tk,90+.92*th+7,90+.3*th+.75*hd+4,90+hd,0.)
def lh_lain():      # how he lies, worked out once: his seat just touching the mat, the back of his head too, and his legs straight out with their heels on it
    if 'lain' not in _LH:
        def at(m,h): D=lh_trunk(m,h); P=fk(D,np.zeros(3)); return D,P+np.array([-P[IDX['spine01']][0]-42,FL-1.1-lh_low(D,P,BACK),0])
        th=halve(-14,14,10,lambda m:lh_low(*at(m,0.),SEATED)>=FL-.8); hd=halve(-25,25,10,lambda h:lh_low(*at(th,h),('head',))<=FL-.4)
        D,P=at(th,hd); f=lambda s,a:(lh_bones(D,s,a,a-LH_SOFT,90-LH_FOOT-4.,LH_OUT),lh_low(D,fk(D,P[IDX['root']]),('foot'+s,)))[1]; leg=halve(70,100,11,lambda a:f('.L',a)>FL-.3); _LH['lain']=(D,P,leg)
        print('LOG lying: seat',round(th,1),'head',round(hd,1),'leg',round(leg,1),'hip up',round(float(P[IDX['upperleg01.R']][1]-FL),1))
    D,P,leg=_LH['lain']; return {k:v.copy() for k,v in D.items()},P.copy(),leg
def lh_heel(H_,bend,y,s='.R'):      # the lean of thigh and shin for a knee bent this much and its ankle at height y, toward his feet from the hip: so a heel can slide or rise as it should
    l1,l2=SEG[s],SEG2[s]; q=np.radians(bend); L=np.sqrt(l1*l1+l2*l2+2*l1*l2*np.cos(q)); c=np.degrees(np.arctan2(l2*np.sin(q),l1+l2*np.cos(q))); b=90+np.degrees(np.arcsin(np.clip((y-H_[1])/L,-1,1))); return b+c,b+c-bend
def lh_leg(D,P,up,knee=None):      # the near leg: lying straight (up 0), the heel drawn in just over the mat and the knee brought up over his hip, the lower leg hanging (1); then the knee's bend, degrees, instead, the thigh held
    a=lh_lain()[2]; H_=P[IDX['upperleg01.R']]
    if knee is None:
        k=min(1.,max(0.,up)); y0=H_[1]-SEG['.R']*np.cos(np.radians(a))-SEG2['.R']*np.cos(np.radians(a-LH_SOFT)); y1=H_[1]-SEG['.R']*np.cos(np.radians(LH_THIGH))-SEG2['.R']*np.cos(np.radians(LH_BENT)); bend=lh_mix(LH_SOFT,LH_THIGH-LH_BENT,lh_e(k)); th=lh_heel(H_,bend,lh_mix(y0,y1,lh_e((k-LH_LIFT)/(1-LH_LIFT))+.03*np.sin(np.pi*min(1.,k*1.6))**2))[0]
    else: k=1.; th,bend=LH_THIGH,knee
    ft=lh_mix(90-LH_FOOT-4.-(a-LH_SOFT),-LH_FOOT,lh_e(k/.5)); lh_bones(D,'.R',th,th-bend,th-bend+ft,LH_OUT*(1-lh_e(k/.6)),LH_IN*lh_e(k)); return fk(D,P[IDX['root']])
# ---- the two hands behind the thigh
LH_GRIP={'.R':dict(thumb=(13.,6.,14.),on=.52,phi=53.,tilt=15.,press=.2),'.L':dict(thumb=(34.,6.,14.),on=.58,phi=48.,tilt=-2.,press=.88)}      # each palm: how far from hip to knee, how far round from the thigh's side toward its back, how far its fingers lean toward the knee, degrees; the thumb: out from the hand, toward the palm, and bent; press: how far the palm sinks into the flesh, cm
LH_PALM=27.; LH_YAW=8.; LH_REST=(-.2,-.35,1.)      # lying: each wrist from the middle, cm; how far his fingers point out, degrees; which way his elbows go
LH_GIRD=.5; LH_COLL={'.R':3.,'.L':18.}; LH_ELB=(0.,-.55,.85)      # how much of the arm's movement the shoulder blade follows; how far each collarbone swings up off the mat, the far one more, since it reaches across, degrees; which way his elbows point: out, and down to the mat
def lh_axes(D,P): H,K_=P[IDX['upperleg01.R']],P[IDX['lowerleg01.R']]; a=unit(K_-H); b=-(D['upperleg02.R']@np.array([1.,0,0])); b=unit(b-(b@a)*a); z=np.cross(a,b); return H,a,b,z*np.sign(z[2]),np.linalg.norm(K_-H)      # the thigh: its root, along it, out of its back, out to his side, how long
def lh_grip(s):      # one hand laid round the back of the thigh, worked out once in the hold: the palm brought in until it touches, all four fingers bent together and then each a little, then the thumb. Each bone's turn and the wrist's place, as the thigh sees them
    if ('grip',s) in _LH: return _LH['grip',s]
    q=LH_GRIP[s]; sg=1. if s=='.R' else -1.; D,P,_=lh_lain(); P=lh_leg(D,P,1.,LH_KNEE[0]); X=deform(D,P); big=np.argmax(WB,1); ok=np.isin(big,[IDX[n] for n in KEEP if n.endswith('.R') and n.startswith(('upperleg','pelvis','lowerleg'))]); V=[tuple(x) for x in X]; F2=[f for f in quadsB.tolist() if ok[f].all()]; T0=T=BVHTree.FromPolygons(V,F2)
    if s=='.R': Y=lh_grip('.L') and _LH['other']; n_=len(V); hb=np.isin(big,[IDX[k+'.L'] for k in SUHA]); V+=[tuple(x) for x in Y]; F2+=[[i+n_ for i in f] for f in quadsB.tolist() if hb[f].all()]; T=BVHTree.FromPolygons(V,F2)      # his near hand lies over the fingers of the other
    H_,a,b,z,L=lh_axes(D,P); H=HAND[s]; w=IDX['wrist'+s]; ax=np.cross(H['hd'],H['pn']); o=H_+a*L*q['on']; S_=P[IDX['upperarm01'+s]]; mc_=('wrist','metacarpal1','metacarpal2','metacarpal3','metacarpal4'); mc=[np.isin(big,[IDX[m+s]]) for m in mc_[1:]]; pal=np.any(mc,0); roots=[np.isin(big,[IDX[f'finger{i}-1{s}']]) for i in range(2,6)]; Q={k:EYE3.copy() for k in KEEP}; R0=basis(H['hd'],H['pn']).T
    def frame(phi,tip,tilt): f=np.radians(phi); n=np.cos(f)*sg*z+np.sin(f)*b; t=-np.sin(f)*sg*z+np.cos(f)*b; tl=np.radians(tilt); hd=np.cos(tl)*t+np.sin(tl)*a; pn=about(hd,tip)@-n; return hd,pn
    def face(phi,tip,tilt):
        hd,pn=frame(phi,tip,tilt); W_=basis(hd,pn)@R0
        for m in mc_: Q[m+s]=W_
        P_=fk(Q,np.zeros(3)); Y=skin(Q,P_)-P_[w]+o-hd*H['len']*.72; x=halve(-14.,16.,12,lambda x:xb_near(T,Y[pal]-pn*x).min()>-q['press']); g=[np.sort(xb_near(T,Y[m]-pn*x))[:6].mean() for m in mc]; f1=[xb_near(T,Y[m]-pn*x).min() for m in roots]; wr=o-hd*H['len']*.72-pn*x; fo=unit(wr-S_); bend=np.degrees(np.arccos(np.clip(hd@fo,-1,1)))
        return sum(g)+3*sum(max(0.,-q['press']-v) for v in f1)+.06*max(0.,bend-55.)+.03*abs(phi-q['phi'])+.012*(abs(tip)+abs(tilt-q['tilt'])),phi,tip,tilt,W_,pn,wr,round(bend)
    best=min((face(q['phi']+i,j,q['tilt']+k) for i in(-4,0,4) for j in(-8,-4,0,4,8) for k in(-5,0,5)),key=lambda v:v[0]); _,phi,tip,tilt,W_,pn,wr,bend=best
    for m in mc_: Q[m+s]=W_
    f=su_spread(s); tr=lambda x:min((about(H['pn'],x),about(H['pn'],-x)),key=lambda m:abs(np.degrees(np.arctan2((m@H['hd'])@ax,(m@H['hd'])@H['hd']))+x)); m0=np.array([14.,26.,14.]); off={i:np.zeros(3) for i in range(2,6)}; seg=xb_seg(s)
    def pose_():
        for i in off:
            for k,x in enumerate(np.cumsum(np.maximum(m0+off[i],[-8.,2.,2.]))): Q[f'finger{i}-{k+1}{s}']=W_@about(ax,x)@tr(XB_SHUT*f[i])
    def hand_(): P_=fk(Q,np.zeros(3)); return su_fingers(Q,P_,skin(Q,P_))-P_[w]+wr
    def tot():
        pose_(); Y=hand_(); d={i:[np.sort(xb_near(T,Y[v])) for v in seg[i]] for i in off}; g={i:np.array([x[:3].mean() for x in v]) for i,v in d.items()}; return sum(np.abs(v).sum() for v in g.values())+20*sum(max(0.,-.5-x[0]) for v in d.values() for x in v)+.02*sum(np.abs(v).sum() for v in off.values())+.05*max(0.,m0[2]-m0[1]),g
    hdr,pnr=H['hd'],H['pn']; u_=HEADS[IDX['finger2-1'+s]]-HEADS[IDX['finger5-1'+s]]; u_=xb_flat(xb_flat(u_,hdr),pnr); jb=[HEADS[IDX[f'finger1-{k}'+s]] for k in(1,2,3)]; out,ins,tb=q['thumb']
    def thumb(ins):
        for k,m in((1,.5),(2,1.),(3,1.)): A_,p=np.radians(out*(1. if k==1 else .85)),np.radians(ins*m+(tb if k==3 else 0.)); v=unit(jb[min(k,2)]-jb[min(k,2)-1]); Q[f'finger1-{k}{s}']=W_@aim(EYE3,v,(hdr*np.cos(A_)+u_*np.sin(A_))*np.cos(p)+pnr*np.sin(p))
    thumb(ins); c=tot()
    for step in(16.,8.,8.,4.,4.,2.):
        for who in([m0],[m0,*off.values()])[step<16]:
            for k in range(3):
                for e in(step,-step):
                    o_=who[k]; who[k]+=e; v=tot()
                    if v[0]<c[0]-1e-6: c=v
                    else: who[k]=o_
    c=tot(); th=np.isin(big,[IDX[f'finger1-{k}{s}'] for k in(2,3)]); bt=None
    for y in range(-20,61,5):
        thumb(y); g=xb_near(T,hand_()[th]).min(); v=abs(g)+4*max(0,-.2-g)
        if bt is None or v<bt[0]: bt=(v,y,round(float(g),2))
    thumb(bt[1]); _LH['other']=hand_(); F_=np.stack([a,b,z],1); arm=long_arm(P,s); print('LOG lying: hand',s,'round, tipped, leaned',phi,tip,tilt,'wrist',bend,'reach',round(float(np.linalg.norm(wr-S_)),1),'of',round(float(arm),1),'fingers',{i:((m0+off[i]).round().tolist(),c[1][i].round(1).tolist()) for i in off},'thumb',bt[1:])
    _LH['grip',s]=({k:F_.T@Q[k+s] for k in SUHA},F_.T@(wr-H_)); return _LH['grip',s]
def lh_floor(D,P,s):      # that arm lying by his side, palm down: worked out once
    if ('fl',s) not in _LH:
        E={k:v.copy() for k,v in D.items()}; Q=P.copy()
        for z,sg in(('.R',1.),('.L',-1.)):
            G_,W0,y=bd_flat(z); A=Q[IDX['upperarm01'+z]]; y=FL+y+.35; w=sg*LH_PALM; wr=np.array([A[0]+np.sqrt(long_arm(Q,z)**2-(y-A[1])**2-(w-A[2])**2),y,w]); W_=ry(-LH_YAW*sg)@W0; Q=arm_ik(E,Q,z,wr,np.array(LH_REST)*[1,1,sg],.1)
            for n,m in G_.items(): E[n+z]=W_@m
            settle(E,Q,z); Q=fk(E,Q[IDX['root']])
        for z in('.R','.L'): _LH['fl',z]={k:v.copy() for k,v in E.items() if k.endswith(z)},Q.copy()
    return _LH['fl',s]
def lh_ik(D,P,s,wr,pole,gird,coll,c):      # arm_ik (press.py), that shoulder reaching up off the mat too, and never further than a straight arm goes: past that the elbow would fold backwards
    M=rx(-coll if s=='.R' else coll)
    for _ in range(7): H_,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); v=wr-H_; d=np.linalg.norm(v); m=long_arm(P,s)-1.5; w=H_+v/d*(d-c*(d-m-2.*np.tanh((d-m)/2.)) if d>m else d); k=ik2(H_,w,np.linalg.norm(E_-H_),np.linalg.norm(A-E_),pole); arm_set(D,P,s,unit(k-H_),unit(w-k),gird); D['clavicle'+s]=M@D['clavicle'+s]; P=fk(D,P[IDX['root']])
    return P
LH_VIA={'.R':((2.,20.,6.),(-10.,-3.,4.)),'.L':((-4.,34.,-8.),(-6.,14.,-17.))}      # the way each hand comes up: the two bends of its path, from where it lay and from where it closes, cm. The far one goes up beside him and over his other hip, never through it
LH_FIRST=.82      # the far hand has its hold this far in; the near one starts later by as much and closes last, so neither passes through the other
def lh_hands(D,P,t_):      # both hands from the mat by his sides (0), up and round the thigh from either side, open, and closed behind it (1)
    H_,a,b,z,L=lh_axes(D,P); F_=np.stack([a,b,z],1)
    for s,sg in(('.R',1.),('.L',-1.)):
        E,Q=lh_floor(D,P,s); G_,wo=lh_grip(s)
        t=min(1.,max(0.,t_/LH_FIRST if s=='.L' else (t_-1+LH_FIRST)/LH_FIRST))
        if t<=0:
            for n,m in E.items():
                if n.startswith(('clavicle','shoulder01','upperarm','lowerarm','wrist','metacarpal','finger')): D[n]=m.copy()
            P=fk(D,P[IDX['root']]); continue
        w1=H_+F_@wo; W1=F_@G_['wrist']; w0,W0=Q[IDX['wrist'+s]],E['wrist'+s]; f=np.radians(50.); n_=np.cos(f)*sg*z+np.sin(f)*b; m=w1+n_*(8.5 if s=='.R' else 11.)
        x=lh_e(t/.74); y=lh_e((t-.62)/.38); c1,c2=w0+np.array(LH_VIA[s][0]),m+np.array(LH_VIA[s][1]); wr=(1-x)**3*w0+3*x*(1-x)**2*c1+3*x*x*(1-x)*c2+x**3*m+(w1-m)*y
        p0=unit(Q[IDX['lowerarm01'+s]]-(Q[IDX['upperarm01'+s]]+w0)/2); k=lh_e(t/.8); pole=unit(p0*(1-k)+unit(np.array(LH_ELB)*[1,1,sg])*k); P=lh_ik(D,P,s,wr,pole,LH_GIRD*k+.1*(1-k),LH_COLL[s]*k,lh_e(t/.3)); W_=slerp(W0,W1,lh_e(t/.6)); O_=easy_hand(s,.06,1.); i=lh_e((t-.7)/.3); j=lh_e(t/.45)
        for n in SUHA: D[n+s]=W_@slerp(slerp(W0.T@E[n+s],O_[n],j),G_['wrist'].T@G_[n],i)
        P=fk(D,P[IDX['root']]); settle(D,P,s); P=fk(D,P[IDX['root']])
        if t_>=1 and ('said',s) not in _LH: _LH['said',s]=1; j=[P[IDX[q+s]] for q in('upperarm01','lowerarm01','wrist')]; print('LOG lying: arm',s,'short of its place by',round(float(np.linalg.norm(j[2]-w1)),2),'elbow bent',round(float(np.degrees(np.arccos(unit(j[1]-j[0])@unit(j[2]-j[1]))))),'elbow above the mat',round(float(j[1][1]-FL),1))
    return P
def lh_at(up=1.,hold=1.,knee=None,breath=None):
    D,P,_=lh_lain(); P=lh_leg(D,P,up,knee); P=lh_hands(D,P,hold); D['bug']=np.ones(1); D['lh']=np.ones(1)
    if breath is not None: D['breath']=np.array(float(breath))
    return D,P,[LH_MAT]
LH_HANG=LH_THIGH-LH_BENT      # the knee's bend while he takes hold, degrees
def lhup(u): return lh_at(lh_e(u/.66),min(1.,max(0.,(u-.2)/.8)))      # lying straight (0); one knee drawn up and both hands round the back of that thigh (1)
def lhlong(u): return lh_at(1.,1.,LH_HANG+(LH_KNEE[0]-LH_HANG)*u,0.)      # held, the knee bent (0); straightened as far as it goes, the thigh where it was (1)
def lhhold(u): return lh_at(1.,1.,lh_mix(*LH_KNEE,u),.7*u)      # the hold: breathed out (0) to breathed in (1)
def lhbob(u): return lh_at(1.,1.,lh_mix(LH_BOB[1],LH_BOB[0],u),0.)      # the bounce: the knee flicked past the stretch (0), and dropped back (1)
def lhinto(u): return lhup(u/.6) if u<.6 else lhlong(lh_e((u-.6)/.4))      # all of it in one go: the lesson's opening
def lhrest(u): D,P,q=lh_at(0.,0.); D['breath']=np.array(.7*u); return D,P,q      # lying, legs straight, breathed out (0) and in (1)
LH_DRAWN=84.      # before he straightens it, that knee is bent this much, its foot flat on the mat, degrees
def lhslide(u):      # lying, the near knee bent and its foot on the mat (0); the heel slid away until both legs lie straight (1, where lhup(0) starts)
    s='.R'; D,P,q=lh_at(0.,0.); r=P[IDX['root']]; H_,y=P[IDX['upperleg01'+s]],P[IDX['foot'+s]][1]; k=1-u
    if k<=0: return D,P,q
    ft=lh_mix(90-LH_FOOT-4.,0.,lh_e(k/.85))
    for _ in range(6): th,sh=lh_heel(H_,lh_mix(LH_SOFT,LH_DRAWN,lh_e(k)),y); lh_bones(D,s,th,sh,ft,LH_OUT*(1-lh_e(k/.7))); P=fk(D,r); y+=FL-.3-lh_low(D,P,('foot'+s,))
    return D,P,q
def lh_spots(D,P):      # places the lesson points at: the hip, the knee and the line between them (the thigh that stays put); beyond the foot, behind its heel for the arc it travels and over its toes for the bounce; the ankle; straight on from the thigh, where a straight knee would put the shin; the back of the thigh below his hands; behind the knee; where his hips and his lower back meet the mat
    H,a,b,z,L=lh_axes(D,P); K_=H+a*L; T=D['lowerleg01.R']; l=SEG2['.R']; hp=(P[IDX['upperleg01.R']]+P[IDX['upperleg01.L']])/2
    return {'lhhip':H+z*6.,'lhknee':K_,'lhtip':K_+T@np.array([-8.,-l-14.,0]),'lhtop':K_+T@np.array([5.,-l-25.,0]),'lhankle':P[IDX['foot.R']],'lhonB':K_+a*l,'lhham':H+a*L*.3+b*7.,'lhpop':K_+b*3.,'lhhand':H+a*L*.55+b*9.,'lhseat':np.array([hp[0]+4.,FL,8.]),'lhback':np.array([hp[0]-24.,FL,8.]),'lhfoot':P[IDX['foot.L']]+[2.,24.,0],'lhhead':P[IDX['head']]+[-8.,24.,0]}
MOVES.update(lhslide=lhslide,lhup=lhup,lhlong=lhlong,lhhold=lhhold,lhbob=lhbob,lhinto=lhinto,lhrest=lhrest)
LH_DIMPLE=(2.,3.,7.,11.,45)      # beside that hip the skin folds to a dimple as the thigh comes up: from the hip joint at rest (forward, up, out, cm), how far round it is drawn smooth, how many times
_lh_df=deform
def deform(D,P):
    X=_lh_df(D,P)
    if 'lh' not in D: return X
    f,u,o,r,n=LH_DIMPLE; th=D['upperleg02.R']@np.array([0,-1.,0]); g=lh_e((th[1]+.1)/.8)
    if g<=0: return X
    if 'dim' not in _LH: q=np.clip(1.5-1.5*np.linalg.norm(RESTB-HEADS[IDX['upperleg01.R']]-[f,u,o],axis=1)/r,0,1); _LH['dim']=(q*q*(3-2*q))[:,None]
    for _ in range(n): d=.6*g*_LH['dim']*(nbr(X)-X); X=X+d; X=X-.55*g*_LH['dim']*(nbr(X)-X)      # in and back out, so the hip keeps its size
    return X
