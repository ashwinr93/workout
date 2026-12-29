# arms.py: arm circles. Read at the end of moves.py. Every name of its own starts with ac.
# He faces +x, stood tall. Each arm is given by the way it points (out to the side, and round a circle about that), and by how far the palm has turned: 0 down, 1 up.
AC_FEET=18.5      # each ankle from the middle, cm: under his shoulder joints
AC_TOE=9.      # his toes point this far out, degrees
AC_KNEE=.991      # how long his legs are stood, of their whole length: knees soft
AC_SOFT=34.      # how far the elbow joint is bent: his arm looks straight at that (measure.py)
AC_ROLL=(8.,50.)      # which way the inside of his elbow faces, palms down and palms up: degrees up from straight ahead. The rest of the turn is his forearm's
AC_PALM=(4.,172.)      # how far the palm has turned from facing the floor, degrees
AC_GIRD=(.30,.5); AC_COLL=(.05,.26)      # how much of the arm's movement his shoulder blade and his collarbone follow, arm hanging and arm level
AC_HAND=1.      # how far the hand leans off the line of the arm, the way the elbow folds, degrees
AC_R=(7.5,21.)      # the circle, as how far his arm is from pointing straight out, degrees: about a football at first, the biggest at the end
AC_TURN=1.9; AC_SEG=6.; AC_FLIP=1.; AC_GROW=5.6      # seconds for one circle; for each quarter of the loop; for turning the palms over; for the short piece that grows from small to big
AC_SHRUG=(46.,11.)      # the mistake: how far his collarbones lift, degrees, and how far his head sinks between them
_AC={}
ac_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
def ac_body(breath=0.,sway=0.,shrug=0.):      # stood tall; breath: 0 out, 1 in; sway: his weight a little to one side, cm
    D=ss_trunk(0.,0.); b=breath
    for n,a in(('spine03',.3),('spine02',.9),('spine01',1.3),('neck01',.6),('neck02',.2)): D[n]=rz(a*b)@D[n]
    if shrug:
        for n,a in(('neck01',4.),('neck02',7.),('neck03',4.)): D[n]=rz(-a*AC_SHRUG[1]/5*shrug)@D[n]
    P=fk(D,np.zeros(3)); l=(SEG['.R']+SEG2['.R'])*AC_KNEE; h=ss_mid(P,'upperleg01'); y=FL+AY+np.sqrt(l*l-(AC_FEET-10.9)**2); P=fk(D,np.array([2.,y,sway])-h)
    for s in('.R','.L'): P=ss_foot(D,P,s,(SS_BALL,AC_FEET+2.,0.,0.,AC_TOE))
    return D,P
def ac_arm(D,P,s,lift=90.,tilt=0.,phase=0.,palm=0.,shrug=0.,breath=0.):      # lift: 0 hanging, 90 out at shoulder height; tilt: how far off that it points, degrees, and phase: which way (0 up, 90 forward); palm: 0 down, 1 up
    sg=1. if s=='.R' else -1.; a=np.radians(lift); d0=np.array([0,-np.cos(a),sg*np.sin(a)]); dn=np.array([0,-np.sin(a),-sg*np.cos(a)]); fw=np.array([1.,0,0]); r,f=np.radians(tilt),np.radians(phase); d=np.cos(r)*d0+np.sin(r)*(-np.cos(f)*dn+np.sin(f)*fw); M=aim(EYE3,d0,d); dn,fw=M@dn,M@fw
    k=ac_ez(lift/90.) if lift<90 else 1.; q=np.radians(AC_ROLL[0]+(AC_ROLL[1]-AC_ROLL[0])*palm); c=np.cos(q)*fw-np.sin(q)*dn; g=.47; t=lambda x:np.cos(np.radians(x))*d+np.sin(np.radians(x))*c; d1,d2=t(-AC_SOFT*g),t(AC_SOFT*(1-g)); gi=AC_GIRD[0]+(AC_GIRD[1]-AC_GIRD[0])*k; co=AC_COLL[0]+(AC_COLL[1]-AC_COLL[0])*k
    P=arm_set(D,P,s,d1,d2,gi); T=D['spine01']; u=unit(HEADS[IDX['lowerarm01'+s]]-HEADS[IDX['upperarm01'+s]]); up=rx(-sg*(AC_SHRUG[0]*shrug+1.2*breath)); D['clavicle'+s]=up@slerp(T,aim(T,T@u,d1),co)
    if shrug: D['shoulder01'+s]=rx(-sg*AC_SHRUG[0]*.4*shrug)@D['shoulder01'+s]
    n=np.radians(AC_PALM[0]+(AC_PALM[1]-AC_PALM[0])*palm); W_=basis(t(AC_HAND),np.cos(n)*dn+np.sin(n)*fw)@basis(HAND[s]['hd'],HAND[s]['pn']).T
    for b,m in bd_long(s).items(): D[b+s]=W_@m
    P=fk(D,P[IDX['root']]); settle(D,P,s); return fk(D,P[IDX['root']])
def ac_both(breath=0.,sway=0.,shrug=0.,size=AC_R[1],**k):      # size: how wide the circles are just now, for the arrow that grows with them
    D,P=ac_body(breath,sway,shrug); D['ac']=np.array([shrug,size/AC_R[1]])
    for s in('.R','.L'): P=ac_arm(D,P,s,shrug=shrug,breath=breath,**k)
    return D,P,[]
def ac_rings(x,L,T,r0,r1,back=False):      # x seconds into T: still until L, then round and round, from r0 degrees wide to r1, and still again at T
    on=ac_ez((x-L)/.9)*ac_ez((T-x)/1.); w=360./AC_TURN*max(0.,x-L)-25.; r=r0+(r1-r0)*ac_ez((x-L-.4)/(T-L-1.6)); return dict(size=r,tilt=on*r,phase=-w if back else w)
def ac_life(t,T): return .5-.5*np.cos(2*np.pi*t/T*round(T/4.)),.35*np.sin(2*np.pi*t/T*max(1,round(T/8.)))      # his breath, one in about 4 seconds, and his weight, never quite still; both back where they were after T
def acgo(u):      # the whole exercise in four turns: forward, palms down; palms turned up and forward again, wider; then backward, palms up; palms turned down and backward again, wider. It ends as it starts
    t=4*AC_SEG*u; i=min(3,int(t/AC_SEG+1e-9)); x=t-i*AC_SEG; m=(AC_R[0]+AC_R[1])/2; y=ac_ez(x/AC_FLIP); b,s=ac_life(t,4*AC_SEG)
    return ac_both(b,s,palm=(0,y,1,1-y)[i],**ac_rings(x,.95*AC_FLIP if i%2 else .1,AC_SEG,m if i%2 else AC_R[0],AC_R[1] if i%2 else m,i>1))
def acgrow(u): t=AC_GROW*u; b,s=ac_life(t,AC_GROW); return ac_both(b,s,**ac_rings(t,.1,AC_GROW,*AC_R))      # forward, palms down, from the smallest circle straight to the biggest
def acraise(u):      # arms hanging by his sides (0), raised out to shoulder height, palms down (1)
    return ac_both(.6*np.sin(np.pi*ac_ez(u)),0.,lift=9.+81.*ac_ez(u))
def acpalms(u): return ac_both(0.,0.,palm=ac_ez(u))      # arms out and still, the palms turned from down (0) to up (1)
def acshrug(u): return ac_both(0.,0.,shrug=ac_ez(u))      # arms out, shoulders down (0); shrugged up toward his ears (1)
def acbig(u): return ac_both(0.,0.,tilt=AC_R[1],phase=360.*u)      # for looking: once round the biggest circle, palms down
def acbigup(u): return ac_both(0.,0.,tilt=AC_R[1],phase=360.*u,palm=1.)      # and palms up
MOVES.update(acgo=acgo,acgrow=acgrow,acraise=acraise,acpalms=acpalms,acshrug=acshrug,acbig=acbig,acbigup=acbigup)
AC_TRAP=(5.5,6.5,5.)      # shrugged, the muscle between his neck and shoulder heaps up: how high, cm, and how far front to back and downwards it reaches
def ac_trap(D,P,X):      # without it his skin would leave a notch there, the shoulders going up past the neck's foot
    k=float(D['ac'][0]); X=X.copy(); up,wx,wy=AC_TRAP; hd=1-WB[:,HEADS[:,1]>HEADS[IDX['neck02']][1]-.1].sum(1).clip(0,1)      # hd: not his head
    for s,sg in(('.R',1.),('.L',-1.)):
        n=P[IDX['neck01']]+np.array([0,1.,sg*4.]); a=P[IDX['upperarm01'+s]]+np.array([0,3.,-sg*3.]); t=(X[:,2]-n[2])/(a[2]-n[2]); l=n+(a-n)*np.clip(t,0,1)[:,None]; w=np.where((t>0)&(t<1),np.sin(np.pi*np.clip(t,0,1)**.75)**1.3,0)*np.exp(-((X[:,0]-l[:,0])/wx)**2)*np.array([ac_ez(v) for v in (X[:,1]-l[:,1]+wy+4.)/(wy+4.)])*np.array([ac_ez(v) for v in (l[:,1]+9.-X[:,1])/6.]); X[:,1]+=up*k*w*hd
    return X
_ac_df=deform
def deform(D,P):
    X=_ac_df(D,P)
    if 'ac' not in D: return X
    X=armpit(D,P,su_fingers(D,P,X)); return ac_trap(D,P,X) if D['ac'][0] else X
AC_HOOP=(-115.,78.,19.,30.)      # the arrow that says which way round: from the back, over the top, down to the front; how big and how far past his fingertips, cm
AC_FLIPS=(-35.,190.,9.,13.)      # and the one that says which way the palm turns: from the front, over the top, to the back
def ac_spots(D,P):      # places the marks need
    r={}
    for s,sg in(('.R',1.),('.L',-1.)):
        q=s[1]; j=P[IDX['upperarm01'+s]]; L=np.linalg.norm(P[IDX['finger3-3'+s]]-j)+2.; w=P[IDX['wrist'+s]]; r['acsho'+q]=j; r['acwri'+q]=w; r['acpalm'+q]=(w+P[IDX['finger3-1'+s]])/2; r['actip'+q]=P[IDX['finger3-3'+s]]; r['acfoot'+q]=P[IDX['foot'+s]]; r['aceye'+q]=P[IDX['head']]+D['head']@np.array([0.,6.,sg*8.])
        o=AC_AT[s]; z=AC_HOOP[2]*(.4+.6*D['ac'][1])      # both stand still while he moves beside them; the first is as big as the circles are
        for k,(f,g) in enumerate(zip(np.radians(np.linspace(*AC_HOOP[:2],13)),np.radians(np.linspace(*AC_FLIPS[:2],13)))): r[f'ac{q}{k}']=o+np.array([z*np.sin(f),z*np.cos(f),sg*(L+AC_HOOP[3])]); r[f'acf{q}{k}']=o+np.array([AC_FLIPS[2]*np.cos(g),AC_FLIPS[2]*np.sin(g),sg*(L+AC_FLIPS[3])])
        r['acside'+q]=j+D['upperarm01'+s]@AC_ON[s]['side']; r['acrear'+q]=j+D['upperarm01'+s]@AC_ON[s]['rear']
    return r
def ac_on(s,sg):      # the middle of the side of his shoulder and of its back, on his skin, as they are at rest from the joint
    j=HEADS[IDX['upperarm01'+s]]; d=(unit(HEADS[IDX['lowerarm01'+s]]-j)); out=np.array([0,0,sg])-d*d[2]*sg; out=unit(out); m=RESTB-j; r={}
    for n,v in(('side',out),('rear',np.array([-1.,0,0]))): r[n]=m[np.argmin(np.linalg.norm(m-(d*(5.5 if n=='side' else 3.)+v*9.),axis=1))]
    return r
AC_ON={s:ac_on(s,g) for s,g in(('.R',1.),('.L',-1.))}
AC_AT=(lambda P:{s:P[IDX['upperarm01'+s]].copy() for s in('.R','.L')})(ac_both()[1])
