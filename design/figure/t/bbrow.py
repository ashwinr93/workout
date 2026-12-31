# bbrow.py: the barbell bent-over row. Read at the end of moves.py. The bar and the hand round it are barbell.py's, the feet, the flat back and the way up from the floor the barbell deadlift's (deadlift.py). Every name of its own starts with bbrw.
# Nothing moves in a rep but his arms and shoulder blades: the body is worked out once for each lean (bbrw_body). u: 0 the bar hanging from long arms, 1 the bar against his lower ribs.
BBRW_LEAN=67.      # how far his hips and back lean in the rep, degrees
BBRW_SHIN=4.      # how far his shins lean then: soft knees
BBRW_NECK=(.93,.98)      # his neck and head lean this much of the way his back does: in line with it, his eyes on the floor a little ahead of his feet
BBRW_KG=60.      # the bar's weight, for his balance
BBRW_OVER=9.5      # where his weight and the bar's together are, in front of his ankles, cm: a little toward his toes with the bar hanging, a little toward his heels with it at his ribs
BBRW_HANG=-2.     # how far behind the point straight under his shoulders the bar hangs, cm: his back holds it in a little
BBRW_LONG=.1      # how much longer than SU_ALEN his hanging arm is, so that it looks straight (measure.py)
BBRW_RIB=120.      # the height, on the scan stood up, of the place the bar touches: his lower ribs
BBRW_YAW=(-4.,2.)      # how far his fingers point in, arms hanging and at the ribs: his forearms come in a little on their way down to the bar
BBRW_BLADE=((-12.,14.),(0.,-3.),(.16,.30))      # his shoulder blades, hanging and at the ribs: how far back, how far up, degrees; and how much of the arm's movement each follows
BBRW_POLE=((-1.,0.,.35),(-.80,.50,.28))      # which way his elbows bend, hanging and at the ribs: back past his sides, not out
BBRW_IN=4.      # how the bar goes up: over the last of the way it comes in to his ribs from this far in front of them, so it never scrapes up his stomach, cm
BBRW_OFF=.35      # his sculpted skin lies this far outside the one the pose moves, where the bar touches it, cm
_BBRW={}
bbrw_e=lambda x:su_sez(x)
bbrw_mix=lambda a,b,t:np.asarray(a,float)+(np.asarray(b,float)-np.asarray(a,float))*t
def bbrw_trunk(le):
    D=dlb_trunk(le); del D['dlb']; w=min(1.,max(0.,(le-1.5)/20.)); R=stand(); turn(R,['pelvis','lumbar','thorax']+ARM('R')+ARM('L'),rz(-le)); turn(R,['neck'],rz(-BBRW_NECK[0]*le)); turn(R,['head'],rz(-BBRW_NECK[1]*le)); Q=rotations(R,None)
    for b in('neck01','neck02','neck03','head'): D[b]=slerp(D[b],Q[b],w)
    D['bbrw']=np.array([0.,le]); return D
def bbrw_stance(le,shin,thigh): D=bbrw_trunk(le); P=dlb_shift(D,fk(D,np.zeros(3)),*dlb_hip(shin,thigh)); return D,dlb_feet(D,P)
def bbrw_body(le=BBRW_LEAN,shin=BBRW_SHIN):      # leaning le, his hips as far back as keeps him and the bar under his shoulders balanced over the middle of his feet
    k=(round(float(le),4),round(float(shin),4))
    if k not in _BBRW:
        def tip(t): D,P=bbrw_stance(le,shin,t); s=ss_mid(P,'upperarm01'); return su_tip(D,P,s+np.array([BBRW_HANG,-58.,0]),db=BBRW_KG)
        t=halve(-10.,80.,16,lambda t:tip(t)<=BBRW_OVER); _BBRW[k]=(*bbrw_stance(le,shin,t),t)
    D,P,_=_BBRW[k]; return {n:m.copy() for n,m in D.items()},P.copy()
def bbrw_grip(s,u):      # barbell.py's shut hand, turned in a little more the further up the bar is: found at both ends only, since each takes seconds
    (A,a),(B,b)=(bbl_grip(s,y,0.) for y in BBRW_YAW); return {n:slerp(A[n],B[n],u) for n in A},bbrw_mix(a,b,u)
def bbrw_arms(D,P,c,u,blade=None):      # both hands shut round the bar whose middle is at c, forearm, wrist and hand in one line; u: how far his blades and elbows are on their way
    v=u if blade is None else blade; bk,up,gd=(bbrw_mix(*x,v) for x in BBRW_BLADE); a=None
    for s,sg in(('.R',1.),('.L',-1.)):
        m=np.array([1,1,sg]); G_,wr=bbrw_grip(s,u); pole=unit(bbrw_mix(*BBRW_POLE,bbrw_e(u)))*m; a=0.
        for _ in range(14):
            F_=su_frame(a); w=c+np.array([0,0,sg*DLB_HAND])+F_@wr; H_,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H_,w,np.linalg.norm(E_-H_),np.linalg.norm(A-E_),pole); f=w-k; a=.5*a+.5*float(np.degrees(np.arctan2(f[0],-f[1]))); P=arm_set(D,P,s,unit(k-H_),unit(f),float(gd)); P=yt_girdle(D,P,s,float(bk),float(up))
        for n in['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING: D[n+s]=F_@G_[n]
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P,a
def bbrw_hang(D,P,x,blade=0.):      # the bar's middle at x, as high as his long arms let it hang
    k=('hang',round(float(D['bbrw'][1]),4),round(float(x),3),round(float(blade),4),round(float(P[IDX['root']][0]),3),round(float(P[IDX['root']][1]),3))
    if k not in _BBRW:
        L=SU_ALEN('.R')+BBRW_LONG; y=P[IDX['upperarm01.R']][1]-62.
        for _ in range(9): E={n:m.copy() for n,m in D.items()}; Q,_a=bbrw_arms(E,P.copy(),np.array([x,y,0.]),0.,blade); d=Q[IDX['upperarm01.R']]; w=np.array([x,y,DLB_HAND])+su_frame(_a)@bbrw_grip('.R',0.)[1]; v=w-d; y+=w[1]*0+(-np.sqrt(max(1.,L*L-v[0]**2-v[2]**2))-v[1])
        _BBRW[k]=y
    return np.array([x,_BBRW[k],0.])
BBRW_TRUNK=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('spine','root'))])&(np.abs(RESTB[:,2])<18)
def bbrw_touch(D,P):      # the bar's middle when it just touches the front of his lower ribs
    k=('touch',round(float(D['bbrw'][1]),4),round(float(P[IDX['root']][0]),3))
    if k not in _BBRW:
        X=deform(D,P)[BBRW_TRUNK]; R_=RESTB[BBRW_TRUNK]; h=R_[:,1]-RESTB[:,1].min()-BBRW_RIB; f=(np.abs(h)<2)&(np.abs(R_[:,2])<12)&(R_[:,0]>HEADS[IDX['spine03']][0]+4); n=D['spine03']@np.array([1.,0,0]); b=X[f].mean(0)*[1,1,0]; q=halve(-12.,12.,18,lambda d:d>0 and bbl_near(X,b+n*d,np.array([0,0,1.])).min()>=BBRW_OFF); _BBRW[k]=b+n*q
    return _BBRW[k].copy()
def bbrw_under(P): return float(ss_mid(P,'upperarm01')[0]+BBRW_HANG)
def bbrw_path(D,a,b,u): m=b+D['spine03']@np.array([BBRW_IN,0,0]); return a*(1-u)**2+m*2*u*(1-u)+b*u*u
def bbrw_done(D,P,c,u=0.): D['bbrw'][0]=u; D['bbrwc']=np.array(c); return D,P,[bbl_at(c+[0,0,DLB_HAND],c-[0,0,DLB_HAND])]
def bbrwrow(u): D,P=bbrw_body(); a=bbrw_hang(D,P,bbrw_under(P)); c=bbrw_path(D,a,bbrw_touch(D,P),u); P,_=bbrw_arms(D,P,c,u); return bbrw_done(D,P,c,u)      # the rep
BBRW_UP=24.      # the mistake: how much of his lean he has left at the top, degrees
def bbrwfault(u):      # his chest comes up as he pulls
    e=bbrw_e(u); le=BBRW_LEAN+(BBRW_UP-BBRW_LEAN)*e; D,P=bbrw_body(le,BBRW_SHIN+(1.-BBRW_SHIN)*e); a=bbrw_hang(D,P,bbrw_under(P)); c=bbrw_path(D,a,bbrw_touch(D,P),u); P,_=bbrw_arms(D,P,c,u); return bbrw_done(D,P,c,u)
def bbrwhinge(u):      # stood with the bar (0), hips back into the lean (1). The bar stays by his thighs
    e=bbrw_e(u); D0,P0=bbrw_body(); x1=bbrw_under(P0); t1=_BBRW[(BBRW_LEAN,BBRW_SHIN)][2]; le0,sh0,th0=dlb_way(0.); D,P=bbrw_stance(*(a+(b-a)*e for a,b in((le0,BBRW_LEAN),(sh0,BBRW_SHIN),(th0,t1)))); c=bbrw_hang(D,P,DLB_X+(x1-DLB_X)*e,0.); P,_=bbrw_arms(D,P,c,0.); return bbrw_done(D,P,c)
def bbrwlift(u):      # picking it up as a deadlift: on the floor (0), stood with it (1)
    le,sh,th=dlb_way(1.-u); D,P=bbrw_stance(le,sh,th); y=dlb_hang(D,P,le)[0]; e=bbrw_e(u); y+=(bbrw_hang(D,P,DLB_X)[1]-y)*e if e else 0.; c=np.array([DLB_X,y,0.]); P,_=bbrw_arms(D,P,c,0.); return bbrw_done(D,P,c)
MOVES.update(bbrwrow=bbrwrow,bbrwfault=bbrwfault,bbrwhinge=bbrwhinge,bbrwlift=bbrwlift,bbrwarm=bbrwrow)      # bbrwarm: the rep again, with the front of his upper arms in red
BBRW_ALL=('bbrwrow','bbrwfault','bbrwhinge','bbrwlift','bbrwarm')
_bbrw_df=deform
def deform(D,P): X=_bbrw_df(D,P); return su_thin(D,P,su_hips(D,P,X)) if 'bbrw' in D else X
def bbrw_spots(D,P):      # places the marks need: shoulders, elbows, hands and their knuckles, hips, knees and feet on both sides, the bar and the place on his ribs it goes to, and the red on his back
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; f0=RESTB[:,1].min(); c=D['bbrwc']; T=D['spine01']; r={}
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)):
        A=P[IDX['foot'+s]]; r.update({'sho'+n:P[IDX['upperarm01'+s]],'elb'+n:P[IDX['lowerarm01'+s]],'wri'+n:P[IDX['wrist'+s]],'bic'+n:near(HEADS[IDX['upperarm01'+s]]+(HEADS[IDX['lowerarm01'+s]]-HEADS[IDX['upperarm01'+s]])*.6+np.array([7.,0,0])),'fist'+n:c+np.array([0,0,sg*DLB_HAND]),'hipj'+n:P[IDX['upperleg01'+s]],'hipS'+n:P[IDX['upperleg01'+s]]+np.array([0,0,sg*7.]),'kne'+n:P[IDX['lowerleg01'+s]],'foo'+n:np.array([A[0]+8.,FL+5.,A[2]+sg*2.]),'fooF'+n:np.array([A[0]+8.,FL,A[2]+sg*2.]),'lat'+n:near(np.array([HEADS[IDX['spine03']][0]-6.,f0+114.,sg*12.5])),'bld'+n:near(np.array([HEADS[IDX['spine01']][0]-12.,HEADS[IDX['upperarm01.R']][1]-5.,sg*7.]))})
    e=P[IDX['head']]+D['head']@np.array([9.,8.,0]); g=D['head']@rz(-12.)@np.array([1.,0,0]); r.update({'bar':c,'rib':near(np.array([RESTB[BBRW_TRUNK][:,0].max(),f0+BBRW_RIB,0.])),'mid':near(np.array([HEADS[IDX['spine01']][0]-12.,HEADS[IDX['upperarm01.R']][1]-5.,0])),'eyes':e,'sees':e+g*min(300.,(e[1]-FL)/max(1e-3,-g[1])),'waist':near(np.array([RESTB[BBRW_TRUNK][:,0].max(),f0+108.,0.])),'toes':np.array([P[IDX['foot.R']][0]+20.,FL,0.]),'under':np.array([c[0],FL,0.])}); return r
BBRW_SPINE=((100.,6.5),(108.,5.4),(116.,4.4),(122.,2.8),(128.,1.2),(134.,.6),(140.,.6))      # the bare strip down the middle of his back: how high on the scan, and how far out from the spine it goes there, cm
BBRW_FOOT=(93.,.55,16.)      # where the lats' red has gone at its foot, how much higher away from the middle of its tip, and over how much it fades, cm
def bbrw_red(o):      # seen from behind and above, the scan's bare strip has a square step where the shoulder muscles' tendon meets the lower back, and the lats end in a hard point: here the strip is one long soft wedge, and the lats fade out in a tongue
    st=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); y,z=_H[:,1],np.abs(_H[:,2]); t,b,n_=BBRW_FOOT; x=np.where(_H[:,0]<HEADS[IDX['spine03']][0]+4.,st((z-np.interp(y,*zip(*BBRW_SPINE)))/2.+.5),1.)*st((y-t-b*np.abs(z-10.)**1.5)/n_); fill=np.where(_H[:,0]<HEADS[IDX['spine03']][0]+4.,st((y-119.)/7.)*(1-st((y-134.)/5.))*st((5.5-z)/2.)*(1-.6*np.exp(-(z/.7)**2)),0.)      # between his shoulder blades, where the coach says it is felt, the scan has a bare band of tendon: red but for the thin line of the spine
    for n in('main','bulk'):
        v=np.empty(NV,'f4'); q=o.data.attributes[n].data; q.foreach_get('value',v); v=np.maximum(v*x,fill)
        for _ in range(10): v=.35*v+.65*nbf(v)
        q.foreach_set('value',v.astype('f4'))
    v=np.empty(NV,'f4'); q=o.data.attributes['tendon'].data; q.foreach_get('value',v); q.foreach_set('value',(v*(1-np.clip(fill*1.6,0,1))).astype('f4'))
