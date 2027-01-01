# hamstring.py: the doorway hamstring stretch, a hold. Read at the end of moves.py, after lying.py (how he lies), birddog.py (bd_flat, a hand laid flat), slbridge.py, calf.py and doorway.py (the colours of its wall and frame). Every name of its own starts with hmd.
# On his back, head toward -x, feet toward +x, through a doorway whose wall stands across him at HMD_WALL. His right leg is the one that goes up the frame, his left lies along the floor through the opening. The frame and the wall never move; he does: 'back' is how far his hips are from where they lie in the stretch, cm.
HMD_NEAR=22.      # his hip joint from the frame's face in the stretch, cm
HMD_BACK=44.      # and how much further off he sits and lies down, cm
HMD_EDGE=3.; HMD_OPEN=82.      # the opening: from just beside his middle, toward his left, and how wide, cm
HMD_TRIM=9.; HMD_DEEP=10.; HMD_HIGH=203.      # the frame: how wide, how deep, and the opening's height, cm
HMD_HEEL=9.5      # where the raised heel rests, from his middle, cm: on the frame
HMD_BENT=112.; HMD_LONG=5.      # the raised knee's bend, the heel first on the frame, and in the stretch: straight, not locked, degrees
HMD_FOOT=-20.      # an easy foot, from square to the shin, degrees
HMD_PULL=12.      # a foot pulled back
HMD_SOFT=2.; HMD_OUT=11.; HMD_LEGZ=13.      # the other leg along the floor: its knee, how far it rolls out by itself, degrees, and its heel from his middle, cm
HMD_FEET=37.; HMD_FOOTZ=11.      # sat: his feet from his hips, and from his middle, cm
HMD_HAND=(-9.,32.); HMD_YAW=16.      # his hands on the floor: each wrist from his hip joint and from his middle, cm; how far his fingers point out, degrees
HMD_FAULT=(44.,62.)      # the mistake: how far the raised knee and the other bend, degrees
HMD_SHUFFLE=(15.,-3.)      # how much further off and nearer than in the stretch he shuffles, cm
_HMD={}
hmd_e=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
hmd_mix=lambda a,b,u:a+(b-a)*u
hmd_copy=lambda D:{k:v.copy() for k,v in D.items()}
def hmd_lain():      # how he lies (lying.py's), as the lean of each part of his trunk, and where his hip joints are
    if 'lain' not in _HMD:
        D,P,_=lh_lain(); le=lambda b:float(np.degrees(np.arctan2(D[b][1,0],D[b][0,0]))); _HMD['hip']=P[IDX['upperleg01.R']].copy(); _HMD['lain']=(D,P)
        def at(m,h): D=lh_trunk(m,h); P=fk(D,np.zeros(3)); return D,P+np.array([-P[IDX['spine01']][0]-42,FL-1.1-lh_low(D,P,BACK),0])
        th=halve(-14,14,10,lambda m:lh_low(*at(m,0.),SEATED)>=FL-.8); hd=halve(-25,25,10,lambda h:lh_low(*at(th,h),('head',))<=FL-.4); tk=LH_TUCK; _HMD['lean']=(90+th+tk,90+th+.6*tk,90+.92*th+7,90+.3*th+.75*hd+4,90+hd)
        print('LOG doorway hamstring: hip',_HMD['hip'].round(1),'shoulder',P[IDX['upperarm01.R']].round(1),'head',P[IDX['head']].round(1),'legs',round(SEG['.R'],1),round(SEG2['.R'],1),'arm',round(float(long_arm(P,'.R')),1),'floor',round(FL,1),'ankle',round(float(AY),1))
    return _HMD['lain']
def hmd_wall(): hmd_lain(); return float(_HMD['hip'][0]+HMD_NEAR)
def hmd_sole(D,s):      # his foot's skin from his ankle joint, as the foot is turned now
    if ('sole',s) not in _HMD: m=WB[:,IDX['foot'+s]]>.85; _HMD['sole',s]=RESTB[m]-HEADS[IDX['foot'+s]]
    return _HMD['sole',s]@D['foot'+s].T
def hmd_leg(D,P,s,A,foot,out=0.):      # one leg: the hip where it is, the ankle at A, the knee over it on the side a knee bends to (rolled outward by out, degrees); foot(shin) gives the foot's own turn
    H=P[IDX['upperleg01'+s]]; sg=1. if s=='.R' else -1.; l1,l2=SEG[s],SEG2[s]; v=np.array(A,float)-H; L=min(np.linalg.norm(v),(l1+l2)*np.cos(np.radians(HMD_SOFT/2))); n=unit(v); A=H+n*L; p=np.array([-n[1],n[0],sg*np.tan(np.radians(out))]); k=ik2(H,A,l1,l2,p); h=unit(np.cross(p,-n)); fr=lambda d:np.stack([np.cross(-d,h),-d,h],1); sh=fr(unit(A-k)); c=s[1]
    R=stand(); turn(R,['pelvis'],D['root']@stand()['pelvis'].T); R['femur'+c],R['tibia'+c],R['foot'+c]=fr(unit(k-H)),sh,foot(sh); Q=rotations(R,None)
    for b in('upperleg01','upperleg02','lowerleg01','lowerleg02','foot'): D[b+s]=Q[b+s]
    return fk(D,P[IDX['root']])
hmd_flat=lambda s,toe=7.:ry(-toe if s=='.R' else toe)      # a foot flat on the floor
def hmd_up(D,P,bend,foot=HMD_FOOT,gap=0.,s='.R'):      # the raised leg: the heel on the frame, however much the knee is bent; gap: how far the heel is still off it, cm
    H=P[IDX['upperleg01'+s]]; l1,l2=SEG[s],SEG2[s]; L=np.sqrt(l1*l1+l2*l2+2*l1*l2*np.cos(np.radians(bend))); w=hmd_wall()+.25-gap; off=6.
    for _ in range(5): dx,dz=w-off-H[0],HMD_HEEL-H[2]; A=H+np.array([dx,np.sqrt(max(1.,L*L-dx*dx-dz*dz)),dz]); P=hmd_leg(D,P,s,A,lambda sh:sh@rz(foot)); off=float(hmd_sole(D,s)[:,0].max())
    return P
def hmd_along(D,P,x,roll,s='.L'):      # the other leg along the floor: its ankle at x; roll: the foot from flat (0) to lying on its heel, toes up (1). Its lowest skin stays on the floor
    sg=1. if s=='.R' else -1.; y=AY
    for _ in range(4): P=hmd_leg(D,P,s,np.array([x,FL+y,sg*hmd_mix(HMD_FOOTZ,HMD_LEGZ,roll)]),lambda sh:slerp(hmd_flat(s),sh@rz(HMD_FOOT-4.),roll),HMD_OUT*roll); y+=hmd_mix(.12,-.25,roll)-(P[IDX['foot'+s]][1]+hmd_sole(D,s)[:,1].min()-FL)
    return P
def hmd_reach(P,bend,s='.L'): l1,l2=SEG[s],SEG2[s]; q=np.radians(bend); return float(P[IDX['upperleg01'+s]][0]+np.sqrt(l1*l1+l2*l2+2*l1*l2*np.cos(q)))      # how far out along the floor the ankle is for a knee bent this much
# ---- his trunk and arms: sat (0), rolled down on to his back (1), and wherever that is
def hmd_trunk(r,at=(0.,0.)):      # at: how far back from the stretch, and how far across the doorway, cm
    D1,P1=hmd_lain(); q=np.array([-at[0],0.,at[1]])
    if r>=1: return hmd_copy(D1),P1+q
    end=_HMD['lean']; a=[p+(z-p)*hmd_e((r-w)/(1-w-v)) for p,z,(w,v) in zip(SIT,end,WHEN)]; D=trunk_at(*a,0.); P=fk(D,np.zeros(3)); x=_HMD['hip'][0]+9.5*np.radians(end[0]-a[0]); ON_=BACK+SEATED+('spine04','head')
    return D,P+np.array([x-P[IDX['upperleg01.R']][0],FL-1.1-low(D,P,ON_),0])+q
def hmd_palm(s,at=(0.,0.)): sg=1. if s=='.R' else -1.; h=hmd_lain() and _HMD['hip']; return np.array([h[0]+HMD_HAND[0]-at[0],FL+bd_flat(s)[2]+.1,sg*HMD_HAND[1]+at[1]])
def hmd_arms(D,P,r,w=None,lift=(0.,0.)):      # both palms on the floor beside his hips, where they stay while he rolls down between them; his elbows go back and out as he sits, and lie on the floor as he lies
    for i,(s,sg) in enumerate((('.R',1.),('.L',-1.))):
        G_,W0,_=bd_flat(s); W_=ry(-HMD_YAW*sg)@W0; wr=(hmd_palm(s) if w is None else w[i])+np.array([0,lift[i],0]); keep=hmd_copy({n:D[n] for n in D if n.endswith(s)}); P0=P
        def at_(p):
            D.update(hmd_copy(keep)); P=arm_ik(D,P0,s,wr,p,.1)
            for n,m in G_.items(): D[n+s]=W_@m
            settle(D,P,s); return fk(D,P[IDX['root']])
        if 'elbow' not in _HMD: E0=hmd_trunk(1.)[1]; _HMD['elbow']=[]
        if len(_HMD['elbow'])<=i:      # how far down his elbow points, lying, so that the arm just rests
            Dk,Pk,wk=D,P,wr; D1,P1=hmd_trunk(1.); m=np.isin(np.argmax(WB,1),[IDX[b+s] for b in('lowerarm01','lowerarm02','upperarm02')])
            def rests(g): E=hmd_copy(D1); g=np.radians(g); Q=arm_ik(E,P1,s,hmd_palm(s),np.array([0,-np.sin(g),sg*np.cos(g)]),.1); return skin(E,Q)[m][:,1].min()<FL+.1
            _HMD['elbow'].append(halve(-30,90,9,rests)); print('LOG doorway hamstring: elbow points',s,round(_HMD['elbow'][i],1))
        g=np.radians(_HMD['elbow'][i]); k=hmd_e(r/.8); P=at_(unit(np.array([-.8,-.1,.6*sg])*(1-k)+np.array([0,-np.sin(g),sg*np.cos(g)])*k))
    return P
def hmd_done(D,P,flat=1.,breath=None,cut='near'):
    D['hmd']=np.ones(1); D['bug']=np.array([float(flat)])
    if breath is not None: D['breath']=np.array(float(breath))
    return D,P,[('hmddoor',hmd_wall(),cut)]
def hmd_at(back=0.,bend=HMD_LONG,foot=HMD_FOOT,gap=0.,low_=HMD_SOFT,breath=None,cut='near'):      # lying in the doorway, one leg up the frame, the other through the opening
    D,P=hmd_trunk(1.,(back,0.)); P=hmd_arms(D,P,1.,[hmd_palm(s,(back,0.)) for s in('.R','.L')]); P=hmd_up(D,P,bend,foot,gap); P=hmd_along(D,P,hmd_reach(P,low_),1.-.45*hmd_e(low_/90.)); return hmd_done(D,P,1.,breath,cut)
def hmdup(u): return hmd_at(bend=hmd_mix(HMD_BENT,HMD_LONG,u))      # the heel on the frame, the knee bent (0); straightened (1)
def hmdrest(u): return hmd_at(gap=0.,bend=HMD_BENT+4.*(1-hmd_e(u))) if u>=1 else hmd_at(gap=4.*(1-hmd_e(u)),bend=HMD_BENT+4.*(1-hmd_e(u)))      # the heel brought to the frame
def hmdhold(u): return hmd_at(breath=.8*u)      # the stretch: breathed out (0), in (1)
def hmdfoot(u): return hmd_at(foot=hmd_mix(HMD_PULL,HMD_FOOT,u))      # the foot pulled back (0), and let go (1)
def hmdnear(u): return hmd_at(back=hmd_mix(*HMD_SHUFFLE,u))      # further off (0), closer (1); the stretch itself is at HMD_MID
HMD_MID=HMD_SHUFFLE[0]/(HMD_SHUFFLE[0]-HMD_SHUFFLE[1])
def hmdbend(u): return hmd_at(bend=hmd_mix(HMD_LONG,HMD_FAULT[0],hmd_e(u/.6)),low_=hmd_mix(HMD_SOFT,HMD_FAULT[1],hmd_e((u-.35)/.65)))      # the mistake: both legs straight (0), the raised knee bent, then the other too (1)
def hmd_feet(D,P,f,lift=(0.,0.)):      # both feet flat on the floor at f
    for i,s in enumerate(('.R','.L')): P=hmd_leg(D,P,s,np.array([f[i][0],FL+AY+lift[i],f[i][1]]),lambda sh:hmd_flat(s))
    return P
def hmd_stand(back,z=0.): hmd_lain(); x=_HMD['hip'][0]-back+HMD_FEET; return [(x,z+HMD_FOOTZ),(x,z-HMD_FOOTZ)]
def hmd_sat(r,at,f,w,lift=(0.,0.),hl=(0.,0.),up=0.):      # sat or rolling down, feet at f and wrists at w; his thighs settle too
    D,P=hmd_trunk(r,at); P=P+np.array([0,up,0]); P=hmd_feet(D,P,f,lift)
    if r<1:
        for _ in range(2): P=hmd_feet(D,P+np.array([0,FL-1.1+up-low(D,P,BACK+SEATED+('spine04','head')),0]),f,lift)
    return D,hmd_arms(D,P,r,w,hl)
def hmdsit(u): at=(HMD_BACK,0.); D,P=hmd_sat(u,at,hmd_stand(HMD_BACK),[hmd_palm(s,at) for s in('.R','.L')]); return hmd_done(D,P,hmd_e((u-.8)/.2))      # sat in front of the doorway (0); rolled down on to his back between his hands (1)
def hmdslide(u):      # lying, both feet flat (0); the far leg slid out straight through the opening (1)
    at=(HMD_BACK,0.); D,P=hmd_sat(1.,at,hmd_stand(HMD_BACK),[hmd_palm(s,at) for s in('.R','.L')]); b0=180.-np.degrees(np.arccos(np.clip(unit(P[IDX['upperleg01.L']]-P[IDX['lowerleg01.L']])@unit(P[IDX['foot.L']]-P[IDX['lowerleg01.L']]),-1,1))); P=hmd_along(D,P,hmd_reach(P,hmd_mix(b0,HMD_SOFT,hmd_e(u))),hmd_e(u/.9)); return hmd_done(D,P)
HMD_HOPS=3      # how many shuffles bring him up to the frame
def hmd_hops(u,n=HMD_HOPS): u=min(1.,max(0.,u)); i=min(n-1,int(u*n)); return (i+hmd_e((u*n-i)/.85))/n
def hmdshuffle(u,n=HMD_HOPS,off=4.):      # one leg along the floor; the other foot lifted, the knee over him, his bottom shuffled up to the frame (1, where hmdrest starts: the heel still off the frame)
    b=HMD_BACK*(1-hmd_hops((u-.12)/.88,n)); at=(b,0.); D,P=hmd_trunk(1.,at); P=hmd_arms(D,P,1.,[hmd_palm(s,at) for s in('.R','.L')]); P=hmd_along(D,P,hmd_reach(P,HMD_SOFT),1.); k=hmd_e(u/(.55 if n>1 else .85))
    E=hmd_copy(D); Q=hmd_up(E,hmd_trunk(1.)[1],HMD_BENT+off,gap=off); rel=Q[IDX['foot.R']]-Q[IDX['upperleg01.R']]; H=P[IDX['upperleg01.R']]; a0=np.array([hmd_stand(HMD_BACK)[0][0],FL+AY,HMD_FOOTZ]); F1=hmd_copy(D); hmd_leg(F1,P,'.R',H+rel,lambda sh:sh@rz(HMD_FOOT))
    A=hmd_mix(a0,H+rel,k)+np.array([-5.,2.,0])*np.sin(np.pi*k); P=hmd_leg(D,P,'.R',A,lambda sh:slerp(hmd_flat('.R'),sh@rz(HMD_FOOT),hmd_e(k))); return hmd_done(D,P)
# ---- to the other side of the doorway, sat, hands and feet first and his bottom after them
HMD_STEPS=4      # so that neither arm has to reach further than it is long
def hmdmove(u):
    Z=-(HMD_OPEN-2*HMD_EDGE); g=Z/HMD_STEPS; u=min(1.,max(0.,u))*HMD_STEPS; i=min(HMD_STEPS-1,int(u)); t=u-i; p=lambda a,b:hmd_e((t-a)/(b-a)); l,b,r=p(0.,.5),p(.1,.9),p(.5,1.); hop=lambda v:np.sin(np.pi*v) if 0<v<1 else 0.
    z=(i+b)*g; zl,zr=(i+l)*g,(i+r)*g; x=hmd_stand(HMD_BACK); at=lambda q:(HMD_BACK,q); D,P=hmd_sat(0.,at(z),[(x[0][0],x[0][1]+zr),(x[1][0],x[1][1]+zl)],[hmd_palm('.R',at(zr)),hmd_palm('.L',at(zl))],(3.*hop(r),3.*hop(l)),(4.*hop(r),4.*hop(l)),2.5*hop(b)); return hmd_done(D,P,0.)
def hmdback(u): return hmdshuffle(u,1,4.*(1-hmd_e(u)))      # the same in one smooth slide that brings the heel to the frame too (1, where hmdup starts), for the change of side
def hmd_seen(f,cut):      # the same with both walls there ('' : seen from his side of the wall), or for the other side of the doorway ('far'): that is shown mirrored, so its door stands at the other end
    def g(u): D,P,q=f(u); return D,P,[(*q[0][:2],cut)]
    return g
for _n in('up','back','slide','sit','move'): globals()['hmdw'+_n]=hmd_seen(globals()['hmd'+_n],''); globals()['hmdo'+_n]=hmd_seen(globals()['hmd'+_n],'far')
HMD_ALL=('hmdup','hmdrest','hmdhold','hmdfoot','hmdnear','hmdbend','hmdback','hmdsit','hmdslide','hmdshuffle','hmdmove',*(w+n for w in('hmdw','hmdo') for n in('up','back','slide','sit')),'hmdwmove')
MOVES.update({k:globals()[k] for k in HMD_ALL})
HMD_DIMPLE=(2.,3.,7.,11.,45)      # beside a hip the skin folds to a dimple as the thigh comes up (lying.py): from the hip joint at rest (forward, up, out, cm), how far round it is drawn smooth, how many times
_hmd_df=deform
def deform(D,P):
    X=_hmd_df(D,P)
    if 'hmd' not in D: return X
    if D['bug'][0]<=0: X=su_fingers(D,P,X)
    f,u,o,r,n=HMD_DIMPLE
    for s,sg in(('.R',1.),('.L',-1.)):
        t=D['upperleg02'+s]@np.array([0,-1.,0]); g=hmd_e((float(t@(D['root']@np.array([1.,0,0])))+.1)/.8)
        if g<=0: continue
        if ('dim',s) not in _HMD: q=np.clip(1.5-1.5*np.linalg.norm(RESTB-HEADS[IDX['upperleg01'+s]]-[f,u,o*sg],axis=1)/r,0,1); _HMD['dim',s]=(q*q*(3-2*q))[:,None]
        for _ in range(n): d=.6*g*_HMD['dim',s]*(nbr(X)-X); X=X+d; X=X-.55*g*_HMD['dim',s]*(nbr(X)-X)
    return X
def hmd_spots(D,P):      # places the marks need: his raised leg's joints and the middle of the back of that thigh; his other leg's; the floor beside him, from where he lies down to the frame; the frame's far edge at the height of his heel; where his hips and lower back rest; the floor behind him, from one side of the doorway to the other
    H,K_,A=(P[IDX[b+'.R']] for b in('upperleg01','lowerleg01','foot')); a=unit(K_-H); b=-(D['upperleg02.R']@np.array([1.,0,0])); w=hmd_wall(); up=np.array([0,1.,0]); X=POSED['X']; big=np.argmax(WB,1)
    r={'hmdhip':H,'hmdknee':K_,'hmdank':A,'hmdham':H+a*np.linalg.norm(K_-H)*.72+b*7.,'hmdhipL':P[IDX['upperleg01.L']],'hmdkneeL':P[IDX['lowerleg01.L']],'hmdankL':P[IDX['foot.L']],'hmdoverL':P[IDX['lowerleg01.L']]+up*15.,'hmdheelL':P[IDX['foot.L']]+up*15.,'hmdtoe':A+D['foot.R']@np.array([26.,-5.,0]),'hmdrise':np.array([w+HMD_DEEP,A[1],HMD_EDGE+HMD_TRIM])}
    for i,x in enumerate((-72.,-10.,-56.,-22.)): r[f'hmdgo{i}']=np.array([w+x,FL,62.])
    for i in(0,1): r[f'hmdside{i}']=np.array([w-HMD_BACK-92.,FL,-i*(HMD_OPEN-2*HMD_EDGE)])
    trunk=~np.isin(big,[i for m,i in IDX.items() if m.startswith(('upperarm','lowerarm','wrist','meta','finger','upperleg02','lowerleg','foot'))])
    for n,b_ in(('hmdseat','root'),('hmdloin','spine03')): x_=P[IDX[b_]][0]; q=X[(np.abs(X[:,0]-x_)<2)&(X[:,1]<FL+7)&trunk]; r[n]=np.array([x_,FL,q[:,2].max(initial=14.)])
    return r
# ---- the doorway he lies through: ('hmddoor', the face turned to him along x, which wall is left out of the picture: 'near', his raised leg's; '', neither; 'far', neither and the whole doorway turned round)
HMD_STUB=3.      # how much is left of a wall that is cut away, cm
HMD_AJAR=14.      # how far past square its door stands open, degrees
HMD_WALLS=(26.,70.)      # how far past the frame the wall is all there, and gone into the dark, cm
def hmd_wallmat(side):      # calf.py's wall, fading away from the frame
    k='hmdwall'+side
    if k not in _BP:
        m=_BP[k]=mat_principled(k,hexc(WC_TONE),.85,0,.15); N,K_=m.node_tree.nodes,m.node_tree.links; out=next(n for n in N if n.type=='OUTPUT_MATERIAL'); face=out.inputs['Surface'].links[0].from_socket
        z=lambda d:(HMD_EDGE+HMD_TRIM+d) if side=='near' else (HMD_EDGE-HMD_OPEN-HMD_TRIM-d); a,b=(np.array(vec(np.array([0,0,z(d)]))) for d in HMD_WALLS); ax=int(np.abs(b-a).argmax()); g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); r=N.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHERSTEP'; t=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader')
        lo,hi=sorted((a[ax],b[ax])); r.inputs['From Min'].default_value=lo; r.inputs['From Max'].default_value=hi; r.inputs['To Min'].default_value,r.inputs['To Max'].default_value=(1.,0.) if a[ax]<b[ax] else (0.,1.)
        K_.new(g.outputs['Position'],s.inputs[0]); K_.new(s.outputs[ax],r.inputs['Value']); K_.new(r.outputs['Result'],mx.inputs[0]); K_.new(t.outputs[0],mx.inputs[1]); K_.new(face,mx.inputs[2]); K_.new(mx.outputs[0],out.inputs['Surface'])
    return _BP[k]
BP_COL.update(hmdleaf=('#56626e',.6),hmdknob=('#98a3ae',.35)); BP_KINDS+=('hmdwallnear','hmdwallfar','hmdleaf','hmdknob')      # they keep their own colour whatever the scheme, as the other walls do
_hmd_mk=make
def make(props,iron,chrome,pad):
    out=_hmd_mk([p for p in props if p[0]!='hmddoor'],iron,chrome,pad)
    for p in props:
        if p[0]=='hmddoor':
            x,cut=p[1:]; T,t,h,y=HMD_DEEP,HMD_TRIM,HMD_HIGH,FL; z1,z0=HMD_EDGE,HMD_EDGE-HMD_OPEN; fr,dr,kn=(bp_mat(n) for n in('bpframe','hmdleaf','hmdknob')); q=[]; W=HMD_WALLS[1]+2; f=(lambda v:z1+z0-v) if cut=='far' else (lambda v:v); bx=lambda lo,hi,m,bv:box((lo[0],lo[1],min(f(lo[2]),f(hi[2]))),(hi[0],hi[1],max(f(lo[2]),f(hi[2]))),m,bv)      # 'far': the whole doorway turned round, left for right
            for side,a,b in(('near',z1+t,z1+t+W),('far',z0-t-W,z0-t)):
                if side=='far' or cut!='near':
                    m=hmd_wallmat('near' if f(a)>z0 else 'far'); v=bx((x+1.5,y,a),(x+T-1.5,y+(262 if cut!='near' else h+t-1),b),m,.05)
                    for o in v: o.modifiers.clear(); o.data.shade_flat()
                    q+=v+bx((x+.3,y,a),(x+T-.3,y+8,b),m,.3)
            if cut=='near': q+=bx((x+1.5,y,z1+t),(x+T-1.5,y+HMD_STUB,z1+t+W),hmd_wallmat('near'),.2)      # where that wall stands, cut off low
            for a,b in((z1,z1+t),(z0-t,z0)): q+=bx((x,y,a),(x+T,y+h,b),fr,.4)
            q+=bx((x,y+h,z0-t),(x+T,y+h+t,z1+t),fr,.4)
            if cut!='near':      # the wall over the door
                v=bx((x+1.5,y+h+t,z0-t),(x+T-1.5,y+262,z1+t),hmd_wallmat('far'),.05)
                for o in v: o.modifiers.clear(); o.data.shade_flat()
                q+=v
            # its door, standing wide open behind the far post: a leaf with its rails proud, as bandpulldown.py's
            X0,L_,Z=x+T+.6,HMD_OPEN-1.,z0-1.; lf=bx((X0,y+.8,Z-3.6),(X0+L_,y+h,Z),dr,.3); r_=11.
            for u0,u1,v0,v1 in((r_-.3,L_-r_+.3,.8,22.),(r_-.3,L_-r_+.3,88.,103.),(r_-.3,L_-r_+.3,h-r_,h),(0,r_,.8,h),(L_-r_,L_,.8,h)): lf+=bx((X0+u0,y+v0,Z-4.6),(X0+u1,y+v1,Z+1.),dr,.4)
            k=X0+L_-6.; lf+=bx((k-2,y+86,Z),(k+2,y+102,Z+1.7),kn,.35)+bx((k-.9,y+94,Z),(k+.9,y+96,Z+6.),kn,.5)+bx((k-12.5,y+93.9,Z+4.),(k+1,y+96,Z+5.8),kn,.7); q+=lf
            c=np.array([X0,0,f(Z)]); R=ry(HMD_AJAR if cut!='far' else -HMD_AJAR)
            for o in lf:
                v=np.array([p_.co[:] for p_ in o.data.vertices])+np.array(o.location); w_=theirs((ours(v)-c)@R.T+c); o.location=(0,0,0)
                for p_,g in zip(o.data.vertices,w_): p_.co=g
                o.data.update()
            for o in q: o.visible_shadow=False
            out+=q
    return out
