# pullover.py: the floor pullover. Read at the end of moves.py. The body lying still is the floor press's (press.py); everything else is here. x is towards his feet, y up, z out to his right. Every name of its own starts with pul.
# One dumbbell held by one end: his hands are fitted to it once, in the dumbbell's own frame (its middle at 0, y towards the end he holds, x towards his feet), and never move on it. A rep only swings that frame round his shoulders.
PUL_DB=(5.8,26.,6.4)      # the dumbbell: how thick, how long, how long each head is, cm
PUL_GRIP={'yaw':28.0,'wr':(6.3,10.8),'off':2.0,'tilt':-3.0,'fan':{2:15.0,3:10.0,4:-3.0,5:-6.0},'bend':{2:(14.0,48.0,16.0),3:(41.0,60.0,16.0),4:(50.0,60.0,16.0),5:(59.0,60.0,16.0)},'thumb':(-49.9,-52.6,-9.5,22.4),'thumbL':(-39.6,-50.2,-30.3,20.6)}      # his right hand under the top head: how far his fingers turn in from straight towards his head, degrees; his wrist from the middle of the handle, towards his feet and out, cm; how far its joint is under the head, cm; each finger spread and bent, and the thumb, degrees
_PUL={}
pul_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
def pul_hand(s,g=None):      # his cupped hand in the dumbbell's frame: each bone's turn, and where the wrist goes
    g=g or PUL_GRIP; sg=1. if s=='.R' else -1.; H=HAND[s]; y,t=np.radians(g['yaw']),np.radians(g['tilt']); hd=np.array([-np.cos(y)*np.cos(t),np.sin(t),-sg*np.sin(y)*np.cos(t)]); W_=basis(hd,(0,1.,0))@basis(H['hd'],H['pn']).T; ax=np.cross(H['hd'],H['pn']); Q={'wrist':W_,**{f'metacarpal{i}':W_ for i in range(1,5)}}; f=su_spread(s); lean=su_skin(s)['sg']*su_skin(s)['f'][3]['fan']*.6
    an_=lambda q:np.degrees(np.arctan2((q@H['hd'])@ax,(q@H['hd'])@H['hd'])); turn=lambda d:min((about(H['pn'],d),about(H['pn'],-d)),key=lambda q:abs(an_(q)+d)); k5=np.sign(f[1])
    for i in range(2,6):
        for k in(1,2,3): Q[f'finger{i}-{k}']=W_@about(ax,sum(g['bend'][i][:k]))@turn(SIDEBY*f[i]+lean+k5*g['fan'][i])
    a,b1,b2,b3=g.get('thumbL',g['thumb']) if s=='.L' else g['thumb']
    for k,m in((1,.45),(2,1.),(3,1.)): Q[f'finger1-{k}']=W_@about(ax,(b1,b1+b2,b1+b2+b3)[k-1])@turn(k5*a*m)
    return Q,np.array([g['wr'][0],PUL_DB[1]/2-PUL_DB[2]-g['off'],sg*g['wr'][1]])
PUL_BEND=52.      # the elbow joint's one bend, kept all the way: it looks softly bent (his mesh's arm looks straight at about 32)
PUL_SWING=(-15.,86.7)      # where his wrists are, seen from his shoulders: degrees back from straight up, with the weight over his chest and with it on the floor behind his head
PUL_TIP=(0.,62.)      # how far the dumbbell's own line has turned from upright at each of those, the end he holds going first, degrees
PUL_POLE=.45      # how far his elbows point out to the sides, for each bit they point up and footward: nowhere near flared
PUL_MAT=('mat',-142,112,46)
def pul_body(): D,P=floor_lie(); D.pop('fp',None); D['pul']=np.zeros(1); return D,P
def pul_arms(D,P,wrs,F_,poles,k,hands=None):      # both arms to these wrists, the hands as the dumbbell's frame has them; k: how much the shoulder blades and collarbones follow, 0 arms up, 1 overhead
    D['pulF']=np.array(F_,float)      # which way the dumbbell lies
    for s in('.R','.L'):
        g=OVER_G[0]+(OVER_G[1]-OVER_G[0])*k; c=OVER_C[0]+(OVER_C[1]-OVER_C[0])*k; T=D['spine01']; a=unit(HEADS[IDX['lowerarm01'+s]]-HEADS[IDX['upperarm01'+s]])
        for _ in range(8):
            H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); j=ik2(H,wrs[s],np.linalg.norm(E_-H),np.linalg.norm(A-E_),poles[s]); d1=unit(j-H); arm_set(D,P,s,d1,unit(wrs[s]-j),g); D['clavicle'+s]=slerp(T,aim(T,T@a,d1),c); P=fk(D,P[IDX['root']])
        for n,m in (hands or {q:pul_hand(q)[0] for q in('.R','.L')})[s].items(): D[n+s]=F_@m
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
def pul_swing(D,P,ph,tip,k):      # the dumbbell in both hands, the wrists ph degrees back from straight up on an arm of one length; gives its middle and its frame
    F_=rz(tip); w={s:pul_hand(s)[1] for s in('.R','.L')}; l1,l2=(np.linalg.norm(HEADS[IDX[a+'.R']]-HEADS[IDX[b+'.R']]) for a,b in(('upperarm01','lowerarm01'),('lowerarm01','wrist'))); L2=l1*l1+l2*l2+2*l1*l2*np.cos(np.radians(PUL_BEND)); q=np.radians(ph); up=np.array([-np.sin(q),np.cos(q),0]); pole=lambda sg:np.array([np.cos(q),np.sin(q),PUL_POLE*sg])
    for _ in range(5):
        H=(P[IDX['upperarm01.R']]+P[IDX['upperarm01.L']]*[1,1,-1])/2; wz=w['.R'][2]; at=H*[1,1,0]+up*np.sqrt(L2-(H[2]-wz)**2); c=at-F_@(w['.R']*[1,1,0]); P=pul_arms(D,P,{s:c+F_@w[s] for s in w},F_,{'.R':pole(1.),'.L':pole(-1.)},k)
    return P,c,F_
def pul_rep(u):      # over his chest (0) to lightly on the floor behind his head (1)
    D,P=pul_body(); m=lambda ab:ab[0]+(ab[1]-ab[0])*u; P,c,F_=pul_swing(D,P,m(PUL_SWING),m(PUL_TIP),min(1.,max(0.,m(PUL_SWING)/88.))); return D,P,[pul_db(c,F_),PUL_MAT]
# ---- how he gets it there: sat with it hugged upright to his chest, both hands cupped round its head (the goblet squat's hold); rolled down on to his back, the weight lying along him; stood on its end on his chest; his hands turned under the head one after the other; and pressed up to where the rep starts
PUL_SAT=(58.,50.,34.,26.,16.); PUL_WHEN=((0,.42),(.05,.30),(.18,.10),(.30,0),(.36,0))      # sat: how far each part leans back; rolling down: how long each part waits, and how long before the end it is there
PUL_STAND=(-44.,.3)      # stood on his chest: where its middle is, and how far its foot is above his skin, cm
def pul_cups(s): G_,w=gsq_cup(s); return G_,w
PUL_LOW=(-.3,-3.5,0.)      # how much lower on his chest than the squat's hold, so its top stays clear of his chin, cm
def pul_at(D,P): c,F_=at_chest(D,P); return c+F_@np.array(PUL_LOW),F_
def pul_hug(D,P,out=.1):      # the weight held to his chest wherever his chest is
    c,F_=pul_at(D,P); T=D['spine01']; w={s:c+F_@pul_cups(s)[1] for s in('.R','.L')}; P=pul_arms(D,P,w,F_,{s:T@np.array([.1,-1.,out*sg]) for s,sg in(('.R',1.),('.L',-1.))},0.,{s:pul_cups(s)[0] for s in w}); return P,c,F_
def pul_sit(u):      # sat with it (0), rolled down on to his back, lowest part first (1)
    D1,P1=pul_body(); th,hd=_B['down'],_B['hddown']; end=lying(th,hd); a=[p+(q-p)*pul_ez((u-w)/(1-w-v)) for p,q,(w,v) in zip(PUL_SAT,end,PUL_WHEN)]; root=P1[IDX['upperleg01.R']]; h='upperleg01.R'; ON_=BACK+SEATED+('spine04','head')
    D=trunk_at(*a,end[5]); P=fk(D,np.zeros(3)); P=P+np.array([root[0]+9.5*np.radians(end[0]-a[0])-P[IDX[h]][0],FL-1.1-low(D,P,ON_),0])
    for _ in range(3): P=feet_at(D,P,(_B['ax']+PFEET,)*2); P=P+np.array([0,FL-1.1-low(D,P,ON_),0])
    P=feet_at(D,P,(_B['ax']+PFEET,)*2); D['pul']=np.zeros(1); P,c,F_=pul_hug(D,P); return D,P,[pul_db(c,F_),PUL_MAT]
def pul_db(c,F_): return ('db',c,F_[:,1],F_[:,2])+PUL_DB
def pul_stood():      # where it stands on his chest
    if 'stood' not in _PUL:
        D,P=pul_body(); X=deform(D,P); big=np.argmax(WB,1); X=X[~np.isin(big,[i for n,i in IDX.items() if n.startswith(('upperarm','lowerarm','wrist','meta','finger','head','neck'))])]; x=PUL_STAND[0]; _PUL['stood']=np.array([x,next(y for y in np.arange(-25,-70,-.1) if db_depth(X,np.array([x,y,0.]),np.array([0,1.,0]),np.array([0,0,1.]),*PUL_DB[:1],L=PUL_DB[1],h=PUL_DB[2]).min()<PUL_STAND[1]),0.]); print('LOG pullover: stands at',_PUL['stood'].round(1))
    return _PUL['stood']
PUL_EL=(.25,-1.,.55); PUL_EW=(.3,-.62,1.1)      # which way his elbows point with the weight stood on his chest: in the first hold, and with his hands under it
def pul_side(v): return {'.R':np.array(v),'.L':np.array(v)*[1,1,-1]}
def pul_stand(u):      # from along his body (0) to upright on his chest (1)
    D,P=pul_body(); c0,F0=pul_at(D,P); c1=pul_stood(); x=pul_ez(u); F_=slerp(F0,EYE3,x); c=c0+(c1-c0)*x+np.array([0,3.,0])*np.sin(np.pi*x); T=D['spine01']; a,b=T@np.array([.1,-1.,.1]),unit(np.array(PUL_EL)); po=pul_side(unit(a)*(1-x)+b*x); P=pul_arms(D,P,{s:c+F_@pul_cups(s)[1] for s in po},F_,po,0.,{s:pul_cups(s)[0] for s in po}); return D,P,[pul_db(c,F_),PUL_MAT]
def pul_turn(u):      # his hands turned from round the sides of its head (0) to under it (1), one a little after the other, so that one always steadies it
    D,P=pul_body(); c=pul_stood(); w,h,po={},{},{}
    for s,sg,x in(('.R',1.,u/.66),('.L',-1.,(u-.34)/.66)):
        q=pul_ez(x); A_,wa=pul_cups(s); B_,wb=pul_hand(s); W_=slerp(A_['wrist'],B_['wrist'],q); ra,rb=({n:M['wrist'].T@m for n,m in M.items()} for M in(A_,B_)); o=easy_hand(s); o={'wrist':EYE3,**{f'metacarpal{i}':EYE3 for i in range(1,5)},**{(n[:-2] if n.endswith(('.R','.L')) else n):m for n,m in o.items()}}; k=np.clip(x,0,1); rel=mixed(ra,o,pul_ez(k/.35)) if k<.5 else mixed(o,rb,pul_ez((k-.5)/.5)); h[s]={n:W_@m for n,m in rel.items()}
        w[s]=c+wa+(wb-wa)*q+np.sin(np.pi*q)*np.array([1.,-1.5,3.5*sg]); po[s]=(unit(np.array(PUL_EL))*(1-q)+unit(np.array(PUL_EW))*q)*[1,1,sg]
    P=pul_arms(D,P,w,EYE3,po,0.,h); return D,P,[pul_db(c,EYE3),PUL_MAT]
def pul_up(u):      # pressed up from his chest (0) to where the rep starts (1)
    D1,P1,pr=pul_rep(0.); c1=pr[0][1]; c0=pul_stood(); c=c0+(c1-c0)*u+np.array([2.,0,0])*np.sin(np.pi*u); q=np.radians(PUL_SWING[0]); a,b=unit(np.array(PUL_EW)),unit(np.array([np.cos(q),np.sin(q),PUL_POLE])); po=pul_side(a*(1-u)+b*u); D,P=pul_body(); P=pul_arms(D,P,{s:c+rz(PUL_TIP[0])@pul_hand(s)[1] for s in po},rz(PUL_TIP[0]),po,0.); return D,P,[pul_db(c,rz(PUL_TIP[0])),PUL_MAT]
# ---- the mistake: from where he should have stopped (0), on down to the floor with his lower back arched off the mat to get there (1). His seat and his upper back stay down
PUL_STOP=.62      # how far down the rep he stops, done right, when his back wants to lift
PUL_ARCH=(-44.,-30.)      # degrees at its worst: pelvis tipped forward, and lower back; his ribs come up as far as it takes to keep his upper back down
def pul_fault(u):
    x=pul_ez(u); D,P=pul_trunk(x); at=PUL_STOP+(1-PUL_STOP)*u; m=lambda ab:ab[0]+(ab[1]-ab[0])*at; P,c,F_=pul_swing(D,P,m(PUL_SWING)+PUL_MORE*x,m(PUL_TIP),min(1.,max(0.,m(PUL_SWING)/88.))); return D,P,[pul_db(c,F_),PUL_MAT]
PUL_MORE=-3.1      # his shoulders ride lower with his back arched, so his arms turn a little less to reach the floor, degrees
PUL_LOOSE=.45      # how arched he is before he draws his ribs down, of the mistake's worst: an easy, everyday arch
def pul_flat(u):      # the weight over his chest: from his back's easy arch (0) to ribs down and lower back flat (1)
    D,P=pul_trunk(PUL_LOOSE*(1-pul_ez(u))); P,c,F_=pul_swing(D,P,PUL_SWING[0],PUL_TIP[0],0.); return D,P,[pul_db(c,F_),PUL_MAT]
def pul_trunk(x):      # his trunk with the arch x of its worst: seat and upper back both on the mat, his feet where they were
    if x<=0: return pul_body()
    D0,P0=pul_body(); pe,lu,tx,ne,he,up=lying(_B['down'],_B['hddown'])
    def at(t,h=he): D=trunk_at(pe+PUL_ARCH[0]*x,lu+PUL_ARCH[1]*x,t,ne+(h-he),h,up); P=fk(D,np.zeros(3)); return D,P+np.array([P0[IDX['upperleg01.R']][0]-P[IDX['upperleg01.R']][0],FL-1.1+.46*(1-x)**2-low(D,P,SEATED),0])      # lying flat, his seat rides 4.6 mm higher than this puts it: let down gently, or the picture hitches
    t=halve(tx-10,tx+45,11,lambda t:low(*at(t),('spine01','spine02'))<FL-1.1); h=halve(he-40,he+40,10,lambda h:low(*at(t,h),('head',))<FL-.3); D,P=at(t,h); P=feet_at(D,P,(_B['ax']+PFEET,)*2); D['pul']=np.array([x]); return D,P
_pul_df=deform
def deform(D,P):      # lying, his back settles on the mat, whole fingers and a smooth armpit (the dead bug's)
    if 'pul' not in D: return _pul_df(D,P)
    E_=dict(D); E_['bug']=np.ones(1)*(1-float(D['pul'][0])); return _pul_df(E_,P)
MOVES.update(pulrep=pul_rep,pulsit=pul_sit,pulstand=pul_stand,pulturn=pul_turn,pulup=pul_up,pulflat=pul_flat,pulfault=pul_fault)
PUL_ALL=('pulrep','pulsit','pulstand','pulturn','pulup','pulfault','pulflat')
def pul_spots(D,P):      # places the marks need: each shoulder, elbow and wrist; the dumbbell's two ends, the lowest point of the free one and the floor under it; the near lat and the chest on his skin; his hands; and the near edge of his lower back with the floor under it
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; c=np.array(PROPS['w']); ax=D['pulF'][:,1]; r={'pulw':c}
    for s,m in(('.R','R'),('.L','L')): r.update({'sho'+m:P[IDX['upperarm01'+s]],'elb'+m:P[IDX['lowerarm01'+s]],'wri'+m:P[IDX['wrist'+s]],'hand'+m:P[IDX['finger3-1'+s]]})
    lo=c-ax*(PUL_DB[1]/2); dn=np.array([0,-1.,0]); dn=dn-(dn@ax)*ax; lo=lo+dn/max(np.linalg.norm(dn),1e-6)*PUL_DB[0]*1.06; a_=HEADS[IDX['upperarm01.R']]; b_=HEADS[IDX['spine01']]
    r.update({'pulhold':c+ax*(PUL_DB[1]/2-PUL_DB[2]/2),'pulfree':c-ax*(PUL_DB[1]/2-PUL_DB[2]/2),'pullow':lo,'pulfloor':np.array([lo[0],FL,lo[2]]),'pullat':near(np.array([a_[0]-5.,a_[1]-21.,15.])),'pulchest':near(np.array([a_[0]+13.,a_[1]-8.,8.])),'pulhead':P[IDX['head']]+D['head']@np.array([0,20.,0])})
    big=np.argmax(WB,1); on=np.isin(big,[i for n,i in IDX.items() if n.startswith(('spine','root','pelvis'))])
    a0,a1=P[IDX['root']][0]-2.,P[IDX['spine01']][0]-2.; r['pulrib']=near(HEADS[IDX['spine03']]+np.array([20.,5.,0]))
    for k,n in enumerate('ABCDE'):      # from his seat to his upper back
        x=a0+(a1-a0)*k/4; q=X[on&(np.abs(X[:,0]-x)<2.)&(np.abs(X[:,2])<12)]; r['pul'+n]=np.array([x,q[:,1].min(),9.]); r['pul'+n+'F']=np.array([x,FL,9.])
    for n,b in(('pulG','root'),('pulH','spine02')): r[n]=np.array([P[IDX[b]][0]-(3. if n=='pulG' else -3.),FL,17.])
    return r
PUL_ROUND=(90,60)      # how far the chest's and the lats' corners are rounded, passes over the skin
def pul_red(o):      # the lats and the chest with calm edges, each one broad shape: no torn point at the armpit when his arms go back, no scraps along the arms
    if 'pulred' not in _co:
        st=lambda x,a,b:(lambda x:x*x*(3-2*x))(np.clip((x-a)/(b-a),0,1)); course('lats'); X=_co['rest']; arm=0.; x=0.
        for s in('.R','.L'): a,e=head('upperarm01'+s),head('lowerarm01'+s); v=X-a; u=unit(e-a); g=v@u; arm=np.maximum(arm,st(g,2.,5.)*(1-st(np.linalg.norm(v-g[:,None]*u,axis=1),6.,7.5)))
        for m,n in((bulk(['chest']),PUL_ROUND[0]),(bulk(['lats']),PUL_ROUND[1])):
            m=m*(1-arm); c=st(m,.36,.62)
            for _ in range(n): c=.35*c+.65*nbf(c)
            x=np.maximum(x,st(m,.1,.5)*st(c,.3,.52))
        for _ in range(8): x=.35*x+.65*nbf(x)
        _co['pulred']=x
    for n in('main','bulk'): o.data.attributes[n].data.foreach_set('value',_co['pulred'].astype('f4'))
def pul_swell(o,D,P,key):      # both muscles as they shorten, by the other lessons' rule: the chest from the breastbone to the upper arm bone, the lats from the middle of the back to it. Straight lines on this figure, not a published model's
    def lens(D,P):
        T=D['spine01']; a,e=(P[IDX[b+'.R']] for b in('upperarm01','lowerarm01')); hu=a+unit(e-a)*6; b=IDX['spine01']; h=HEADS[IDX['upperarm01.R']]; br=P[b]+T@(np.array([HEADS[b][0]+13.,h[1]-9.,1.5])-HEADS[b]); m=IDX['spine03']; return np.array([np.linalg.norm(hu-br),np.linalg.norm(hu-P[m]-D['spine03']@np.array([-7.,2.,2.]))])
    if 'pulswell' not in _co: _co['pulswell']=(lens(*pose('pulrep',0.)[:2])+lens(*pose('pulrep',1.)[:2]))/2
    L=lens(D,P)/_co['pulswell']; g=np.zeros(NV); w=np.zeros(NV)
    for n,l,d in(('chest',L[0],1.5),('lats',L[1],1.5)): x=mask([n],0); g+=x*3*(l**-.5-1)*d; w+=x
    for _ in range(40): g=.35*g+.65*nbf(g); w=.35*w+.65*nbf(w)
    b=np.clip(bulk(SET[key][1][0],0),0,1); push=g/np.maximum(w,1e-3)*b*b*(3-2*b); attr(o,'push',push); print('LOG pullover muscles, length against the middle of the rep',L.round(2),'thicker by cm',push.min().round(2),push.max().round(2))
