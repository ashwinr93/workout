# facepull.py: the bent-over dumbbell face pull. Read at the end of moves.py. His legs are planted by the sumo's (su_plant), the hands are the incline press's (ip_hold), the dumbbells small and light. Every name of its own starts with fq.
# Nothing moves in a rep but his arms and shoulder blades: the body is worked out once for each lean (fq_body). An arm is given by where the upper arm and the forearm point, x the way he faces, y up, z out to his side.
FQ_DB=(4.2,19.,3.9)      # the light dumbbells: how thick, how long, and how long each head is, cm
FQ_LEAN=(2.,60.)      # how far his trunk leans, stood and hinged, degrees
FQ_KNEE=(27.,30.)      # how far his knees are bent, stood and hinged: soft, and enough to see from the side (at 18 the leg looked straight), degrees
FQ_NECK=(.90,.82)      # his neck and head lean this much of the way his trunk does: in line with his back, his face to the floor a step ahead
FQ_ST,FQ_TO=11.5,9.      # each ankle from the middle, cm: hip-width; toes out, degrees
FQ_OVER=3.      # where his weight is with his arms hanging, in front of his ankles, cm: a little back of the middle of his feet, since the arms bring it forward as they rise
FQ_E,FQ_IN=3.,14.      # at eye level: how far above level the upper arm is, and how far the forearm turns in from straight ahead (it looks to turn out: his elbow joint looks some 33 degrees straighter than it is, measure.py), degrees
FQ_GIRD=(.14,.34); FQ_BLADE=(-9.,9.)      # how much of the arm's movement his shoulder blade follows, and how far the blades are drawn back, degrees: hanging and at eye level
FQ_PAST=dict(e=27.,f=24.,back=24.,gird=.42)      # the mistake: how far the upper arms go on up behind him, the forearms up from eye level, and his blades back, degrees
_FQ={}
fq_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
def fq_trunk(le):      # hips, back and head leaning as one piece, the chest a little open, so a straight back looks straight
    R=stand(); turn(R,['pelvis','lumbar','thorax']+ARM('R')+ARM('L'),rz(-le)); turn(R,['neck'],rz(-FQ_NECK[0]*le)); turn(R,['head'],rz(-FQ_NECK[1]*le)); D=rotations(R,None); g=min(1.3,le/45)
    for b in('spine03','spine02','spine01'): D[b]=rz(SU_OPEN[b]*g)@D[b]
    return D
def fq_body(h):      # h: 0 stood, 1 hinged forward at his hips. The hips go as far back as keeps his weight over the middle of his feet
    h=round(float(h),5)
    if h not in _FQ:
        le,kn=(a+(b-a)*h for a,b in(FQ_LEAN,FQ_KNEE)); l1,l2=SEG['.R'],SEG2['.R']; L=np.sqrt(l1*l1+l2*l2+2*l1*l2*np.cos(np.radians(kn))); D0=fq_trunk(le)
        def at_(a):
            D={k:v.copy() for k,v in D0.items()}; P=fk(D,np.zeros(3)); P=fk(D,np.array([-L*np.sin(np.radians(a)),FL+AY+L*np.cos(np.radians(a)),0])-ss_mid(P,'upperleg01')*[1,1,0])
            for s,sg in(('.R',1.),('.L',-1.)): su_plant(D,P,s,(0.,FL+AY,sg*FQ_ST),FQ_TO)
            return D,fk(D,P[IDX['root']])
        tip=lambda a:(lambda D,P:su_tip(D,P,ss_mid(P,'upperarm01')-np.array([0,58.,0]),db=8.))(*at_(a)); a=halve(-10.,45.,12,lambda a:tip(a)<=FQ_OVER); D,P=at_(a); D['fq']=np.array([h,0.]); _FQ[h]=(D,P)
    D,P=_FQ[h]; return {k:v.copy() for k,v in D.items()},P.copy()
def fq_arms(D,P,u,past=0.,h=1.):      # both arms, u of the way from hanging (0) to eye level (1); past: on from there, the mistake. The elbows lead and the forearms follow
    a=1-(1-u)**1.25; f=u**1.35; mix=lambda t,x:x[0]+(x[1]-x[0])*t; g=FQ_PAST; lift=fq_level() if u else 0.; tilt=about(np.array([0,0,1.]),FQ_FWD*(1-h)); up=np.array([0,1.,0]); bk=np.array([-np.cos(np.radians(FQ_LEAN[1])),np.sin(np.radians(FQ_LEAN[1])),0]); pr=[]
    e=np.radians(FQ_E+g['e']*past); top=np.cos(e)*np.array([0,0,1.])+np.sin(e)*unit(up+(bk-up)*past); d1=slerp(yt_frame(*map(np.array,FQ_HANG[:2])),yt_frame(top,np.array([1.,0,0])),a)[:,0]      # up out to the side; past eye level, on up behind his back
    ph=np.radians(mix(f,(FQ_HANG[2],90.+lift))+g['f']*past); om=np.radians(mix(f,(FQ_HANG[3],-FQ_IN))); d2=np.array([np.sin(ph)*np.cos(om),-np.cos(ph),np.sin(ph)*np.sin(om)]); th=unit(np.array([mix(u,(.45,.12)),0,-1.]))
    for s,sg in(('.R',1.),('.L',-1.)):
        m=np.array([1,1,sg]); P=arm_set(D,P,s,tilt@d1*m,tilt@d2*m,mix(u,FQ_GIRD)+(g['gird']-FQ_GIRD[1])*past); P=yt_girdle(D,P,s,mix(fq_ez(u/.8),FQ_BLADE)+(g['back']-FQ_BLADE[1])*past,0.); P,db=ip_hold(D,P,s,th*m); pr.append(db+FQ_DB)
    return D,P,pr
FQ_HANG=((-.27,-1.,.16),(1.,0,0),17.5,-6.)      # hanging: the way the upper arm points, the way the elbow folds; how far the forearm is up from straight down, and turned out, degrees. Long and soft, the elbow a little behind
FQ_FWD=11.5      # stood, his arms hang this much further forward, so the dumbbells are in front of his thighs, degrees
def fq_level():      # how far above level the forearms are when the dumbbells are at the height of his eyes, found once
    if 'lv' not in _FQ:
        _FQ['lv']=0.
        def y(a): _FQ['lv']=a; D,P,pr=fq_arms(*fq_body(1.),1.); return pr[0][1][1]-tr_eye(D,P)[1]
        _FQ['lv']=halve(-25.,40.,14,lambda a:y(a)>=0); d=y(_FQ['lv']); D,P,pr=fq_arms(*fq_body(1.),1.); e=tr_eye(D,P); print('LOG face pull: forearms above level',round(_FQ['lv'],1),'dumbbell from eyes',(pr[0][1]-e).round(1),'shoulder from eyes',(P[IDX['upperarm01.R']]-e).round(1),'elbow from eyes',(P[IDX['lowerarm01.R']]-e).round(1))
    return _FQ['lv']
def fqpull(u): return fq_arms(*fq_body(1.),float(u))      # the rep: arms hanging (0), the dumbbells at eye level (1)
def fqhinge(u): return fq_arms(*fq_body(u),0.,0.,float(u))      # stood, a dumbbell in each hand (0); hinged at his hips, his arms hanging (1)
def fqpast(u): D,P,pr=fq_arms(*fq_body(1.),1.,float(u)); D['fq'][1]=u; return D,P,pr      # the thing not to do: from eye level (0) on up, back past his ears (1)
MOVES.update(fqpull=fqpull,fqhinge=fqhinge,fqpast=fqpast)
_fq_df=deform
def deform(D,P):      # the sumo's hips and fingers, the armpits, and the point of a bent elbow (the triceps extension's)
    X=_fq_df(D,P)
    if 'fq' not in D: return X
    X=armpit(D,P,su_fingers(D,P,su_thin(D,P,su_hips(D,P,X))))
    for s in('.R','.L'):
        H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); u,f=unit(E_-H),unit(A-E_); k=fq_ez((np.degrees(np.arccos(np.clip(u@f,-1,1)))-60)/60)
        if k: t=unit(.55*u-f); v=X-E_; g=v@t; m=np.exp(-(np.linalg.norm(v-g[:,None]*t,axis=1)/TR_TIPS[1])**2)*np.clip(g/2,0,1)*(np.linalg.norm(v,axis=1)<14); X=X+(TR_TIPS[0]*k*m)[:,None]*t
    return fq_soft(D,P,X)
FQ_FILL=((8.,1.5,4.),(3.,13.),(5.,3.),15)      # the fold at the front of each hip: where from the hip joint, in the body at rest (x ahead, y up, z out); whole and gone this far round it, cm; how far it is filled, ahead and outward, cm; how many times it is smoothed after
FQ_RIBS=((9.,28.,4.),(3.,10.),20)      # the lower edge of his ribs above it, which made a second step there: only smoothed
FQ_EASE=((3.,-1.,1.),(4.,11.),120,.48)      # the fold inside each elbow, the same, each time let back out this much, so that the arm keeps its thickness
def fq_soft(D,P,X):      # his belly and thighs are soft, so the fold between them fills as he hinges: left as it was, its outer end was a sharp notch in his waist from behind. And the fold inside a bent elbow drawn soft: a hard edge there cut the forearm off from the upper arm
    if 'soft' not in _FQ: _FQ['soft']={w+s:fq_mask((RESTB-HEADS[IDX[b+s]])*[1,1,sg]-np.array(c[0]),*c[1]) for w,b,c in(('hip','upperleg01',FQ_FILL),('ribs','upperleg01',FQ_RIBS),('elbow','lowerarm01',FQ_EASE)) for s,sg in(('.R',1.),('.L',-1.))}
    for s,sg in(('.R',1.),('.L',-1.)):
        for w,(a,b,c),n in(('hip',('spine03','upperleg01'+s,'lowerleg01'+s),FQ_FILL[3]),('ribs',('spine03','upperleg01'+s,'lowerleg01'+s),FQ_RIBS[2]),('elbow',('upperarm01'+s,'lowerarm01'+s,'wrist'+s),FQ_EASE[2])):
            u,v=(unit((P[IDX[x]]-P[IDX[b]])*([1,1,0] if w!='elbow' else 1.)) for x in(a,c)); k=fq_ez((165-np.degrees(np.arccos(np.clip(u@v,-1,1))))/60); m=_FQ['soft'][w+s]
            if k and w=='hip': X=X+k*m*(FQ_FILL[2][0]*unit(u+v)+[0,0,sg*FQ_FILL[2][1]])
            for _ in range(n if k else 0):
                X=X+.6*k*m*(nbr(X)-X)
                if w=='elbow': X=X-FQ_EASE[3]*k*m*(nbr(X)-X)
    return X
def fq_mask(v,r0,r1): x=np.clip((r1-np.linalg.norm(v*[1,1,.6],axis=1))/(r1-r0),0,1); return (x*x*(3-2*x))[:,None]
def fq_spots(D,P):      # places the marks need: his eyes and a line level with them, from side to side ahead of him, the dumbbells, elbows, shoulders and feet, his back's line and the red on it
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; e=tr_eye(D,P); x,y=HEADS[IDX['spine01']][0]-12.,HEADS[IDX['upperarm01.R']][1]; r={'eyes':e,'level':e+np.array([6.,0,0]),'eyeA':e+np.array([6.,0,72.]),'eyeB':e+np.array([6.,0,-72.]),'mid':near(np.array([x,y-3.,0])),'hipB':near(np.array([x,HEADS[IDX['upperleg01.R']][1]+4,0])),'skull':P[IDX['head']]+D['head']@np.array([-9.,12.,0])}
    for s,m,sg,w in(('.R','R',1.,'w'),('.L','L',-1.,'w2')): r.update({'w'+m:np.array(PROPS[w]),'sho'+m:P[IDX['upperarm01'+s]],'elb'+m:P[IDX['lowerarm01'+s]],'foot'+m:P[IDX['foot'+s]]+np.array([7.,2.-AY,0]),'knee'+m:P[IDX['lowerleg01'+s]],'hip'+m:P[IDX['upperleg01'+s]],'ankle'+m:P[IDX['foot'+s]],'delt'+m:near(HEADS[IDX['upperarm01'+s]]+np.array([-6.,0,sg*3.])),'blade'+m:near(np.array([x,y-6.,sg*7.]))})
    return r
