# onearm.py: the one-arm dumbbell row. Read at the end of moves.py. Every name of its own starts with oa, since all the exercises share one space.
# The body on the bench (perch), the working arm (row_arm) and the standing foot (foot_down) are moves.py's; the hands are the newer ones: shut on the dumbbell with incline.py's ip_hold, flat on the pad with birddog.py's bd_flat, whole fingers in deform.
OA_TURN=5.      # how far the flat hand's fingers point out, degrees
OA_PRESS=.3     # how far his flat hand sinks into the pad, cm
_OA={}
oa_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
OA_HAND=['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING
def oa_prop(): return ('bench',)+BENCH[1:]
def oa_flat(D,P):      # his other hand flat on the pad under its own shoulder, the elbow soft and pointing back
    s='.L'; G_,W0,y=bd_flat(s); W_=ry(OA_TURN)@W0
    for n,m in G_.items(): D[n+s]=W_@m
    at=P[IDX['upperarm01'+s]].copy(); wr=np.array([at[0],0,at[2]])-ry(OA_TURN)@np.array([HAND[s]['len']*.4,0,0]); wr[1]=FL+BENCH[0]+y-OA_PRESS
    for _ in range(4): arm_to(D,P,s,wr,pole=np.array([-1.,0,-.3])); P=fk(D,P[IDX['root']])
    settle(D,P,s); return fk(D,P[IDX['root']])
def oa_row(u,foot=1.):      # the arm hanging (0), the elbow up past his side (1); foot: 0 on its toes, 1 set flat
    D,P=perch(u); g=foot*foot*(3-2*foot); x,z=(a+(b-a)*g for a,b in zip(WIDE,STEP)); P=foot_down(D,P,'.R',x,z,HEEL*(1-g),2.5*np.sin(np.pi*foot) if 0<foot<1 else 0.)
    P,ax=row_arm(D,P,u); P,db=ip_hold(D,P,'.R',ax); P=oa_flat(D,P); D['oa']=np.array([TWIST]); return D,P,[db,oa_prop()]
def oa_foot(u): return oa_row(0.,u)
def oa_twist(u):      # the top of the row going wrong
    global TWIST
    TWIST=u
    try: return oa_row(1.)
    finally: TWIST=0.
def oa_on(u):      # getting on, the dumbbell already in his hand: stood beside the bench (0), bent over with a hand on it, then that side's knee (1, where oa_foot(0) starts)
    if 'on' not in _OA: _OA['on']=oa_row(0.,0.)
    D1,P1,pr=_OA['on']; ez=oa_ez; a=ez(u/.45); rt=IDX['root']; N=rotations(stand(),None); E_,_=perch(0.); D={k:v.copy() for k,v in D1.items()}
    for k in D:
        if k!='oa' and not k.startswith(('upperleg','lowerleg','foot')): D[k]=slerp(N[k],E_[k],a)
    hips=lambda P:(P[IDX['upperleg01.L']]+P[IDX['upperleg01.R']])/2; h1=hips(P1); h0=np.array([WIDE[0]+3.,FL+AY+.992*(SEG['.R']+SEG2['.R']),WIDE[1]-SIDE_]); h=h0+(h1-h0)*np.array([a,a,.42*a+.58*ez((u-.62)/.26)]); P=fk(D,P1[rt]); P=fk(D,P1[rt]+h-hips(P))
    P=foot_down(D,P,'.R',*WIDE,HEEL*ez((u-.6)/.4))
    # the other leg: planted until the hand is down, then the knee comes up and folds behind him, over the edge of the pad, and settles on it
    f0=np.array([WIDE[0]+1.,WIDE[1]-2*SIDE_+1.])
    Q={k:v.copy() for k,v in D.items()}; foot_flat(Q,'.L',-2); leg_to(Q,P,'.L',np.array([f0[0],FL+AY,f0[1]])); w1=ez((u-.45)/.3); w2=ez((u-.45)/.36); lift=ez((u-.44)/.3)*(1-ez((u-.84)/.16))
    out_=about(np.array([1.,0,0]),-15.*ez((u-.43)/.22)*(1-ez((u-.62)/.2))); up_=out_@rz(-14*ez(1.6*lift))      # his foot held higher than his knee until it is past the end of the pad
    for n in('upperleg01.L','upperleg02.L'): D[n]=out_@rz(KNEE*lift)@slerp(Q[n],D1[n],w2)
    for n in('lowerleg01.L','lowerleg02.L'): D[n]=up_@slerp(Q[n],D1[n],w1)
    D['foot.L']=up_@slerp(Q['foot.L'],D1['foot.L'],w1); P=fk(D,P[rt])
    P=reach_out(D,P,'.R',-17.5+(ARMS[0][0]+17.5)*a,17.5+(ARMS[0][1]-17.5)*a,13.-10.*a+6*np.sin(np.pi*a),6.-6*a+3*np.sin(np.pi*a)); P,db=ip_hold(D,P,'.R',rz(LEVEL*(17.5+(ARMS[0][1]-17.5)*a))@np.array([1.,0,0]))
    # the free hand: easy at his side, then on the pad, there before the foot leaves the floor
    s='.L'; w=ez((u-.08)/.38); G_={k:D[k].copy() for k in D}; P0=reach_out(G_,P.copy(),s,-17.5,17.5,10.,4.); fw=unit(P0[IDX['wrist'+s]]-P0[IDX['lowerarm01'+s]]); H=HAND[s]; W_h=basis(fw,np.array([.25,0,1.]))@basis(H['hd'],H['pn']).T; E_h=easy_hand(s,*BD_OPEN); W1=P1[IDX['wrist'+s]]; W0=P0[IDX['wrist'+s]]; F=bd_flat(s)[0]; x=ez(w*1.15); W_=slerp(W_h,D1['wrist'+s],x)
    for n in OA_HAND: D[n+s]=W_@slerp(E_h[n],F[n],x)
    far=.912*(np.linalg.norm(P[IDX['lowerarm01'+s]]-P[IDX['upperarm01'+s]])+np.linalg.norm(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]])); sh=P[IDX['upperarm01'+s]]; to=W0+(W1-W0)*w+np.sin(np.pi*w)*np.array([4.,3.,-2.])-sh; to=sh+to*min(1.,far/np.linalg.norm(to))      # never further than a soft arm reaches
    for _ in range(4): arm_to(D,P,s,to,pole=np.array([-1.,0,-.3])); P=fk(D,P[rt])
    settle(D,P,s); return D,fk(D,P[rt]),[db,pr[1]]
_oa_df=deform
def deform(D,P):      # whole fingers, and a smooth fold under the arm
    X=_oa_df(D,P); return armpit(D,P,su_fingers(D,P,X)) if 'oa' in D else X
OA_FRONT=(TW_RED[3],TW_RED[4])      # where the red fades out over the top of his shoulder: any further forward and it hangs down there like a strap
def oa_red(o):      # his working side only. The scan's red ends in a square step at the armpit and a hard edge along the spine: bbrow.py's softer shape, and the far side of the spine left out, over a finger's width
    bbrw_red(o); st=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); x=st((_H[:,2]+.6)/1.6)*(1-st((_H[:,0]-OA_FRONT[0])/(OA_FRONT[1]-OA_FRONT[0])))
    for n in('main','bulk'): v=np.empty(NV,'f4'); q=o.data.attributes[n].data; q.foreach_get('value',v); q.foreach_set('value',(v*x).astype('f4'))
def oa_spots(D,P):      # places the marks need: his near side's armpit, waist and the middle of each muscle on the skin; the flat hand; the end of the dumbbell
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; a=HEADS[IDX['upperarm01.R']]; w=np.array(PROPS['w'])
    return {'oahipL':P[IDX['upperleg01.L']],'oahipA':P[IDX['upperleg01.L']]+(P[IDX['lowerleg01.L']]-P[IDX['upperleg01.L']])*.38,'oakneeL':P[IDX['lowerleg01.L']],'oashoL':P[IDX['upperarm01.L']],'oalat':near(np.array([a[0]-7.,a[1]-20.,15.])),'oaup':near(np.array([-12.,52.,6.])),'oawaist':P[IDX['spine04']]+D['spine04']@np.array([2.,0,14.]),'oafist':P[IDX['finger3-1.R']],'oafloor':np.array([w[0],FL,w[2]]),'oapalm':P[IDX['finger3-1.L']],'oatoe':P[IDX['foot.R']]+np.array([16.,-3.,2.]),'oabelly':near((HEADS[IDX['spine03']]+HEADS[IDX['spine04']])/2+np.array([14.,2.,0])),'oabackA':P[IDX['root']]+D['root']@np.array([-13.,0.,0]),'oabackB':P[IDX['spine01']]+D['spine01']@np.array([-13.,10.,0]),'oahip':P[IDX['upperleg01.R']]+np.array([0,2.,10.])}
MOVES.update(sarow=oa_row,rowon=oa_on,rowfoot=oa_foot,twisted=oa_twist)
