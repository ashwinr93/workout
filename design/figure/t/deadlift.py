# deadlift.py: the barbell deadlift. Read at the end of moves.py. Trunk, legs and floor grip come from the sumo deadlift (sumo.py), the bar and the hand round it from barbell.py.
# The rep hangs from one number, u: 0 stood tall with the bar, 1 with it on the floor. The bar's middle never leaves the line straight up from DLB_X: only its height changes.
DLB_X=9.3      # how far in front of his ankles the bar goes up and down: over the middle of his feet
DLB_ST,DLB_TO=12.5,13.      # each ankle from the middle (his hip joints are 10.8); toes turned out, degrees
DLB_HAND=27.      # the middle of each fist from the middle of the bar, just outside his legs
DLB_LEAN=(1.5,62.)      # how far his chest leans, stood and at the floor, degrees
DLB_SHIN=(-3.1,13.)      # how far his shins lean, stood and at the floor
_DLB={}
dlb_e=su_sez
def dlb_trunk(le,sag=0.,back=1.): D=su_trunk(le,sag,back); del D['sumo']; D['dlb']=np.array([le]); D['bbl']=np.ones(1); D['dlbs']=np.array([sag]); return D
def dlb_shift(D,P,x,y,z=0.): m=(P[IDX['upperleg01.R']]+P[IDX['upperleg01.L']])/2; return fk(D,P[IDX['root']]+np.array([x,y,z])-m)      # the middle of his hip joints there
def dlb_feet(D,P,st=DLB_ST):
    for s,sg in(('.R',1.),('.L',-1.)): su_plant(D,P,s,(0,FL+AY,sg*st),DLB_TO)
    return fk(D,P[IDX['root']])
def dlb_hip(shin,thigh,s='.R'):      # where his hips are when his shins lean forward and his thighs back by so much, seen from the side; feet and knees a little out
    a,b=np.radians(shin),np.radians(thigh); k=np.array([SEG2[s]*np.sin(a),SEG2[s]*np.cos(a)]); return k[0]-SEG[s]*np.sin(b),FL+AY+k[1]+SEG[s]*np.cos(b)*.997
DLB_LONG=((0.,-.85),(17.,-.55),(31.,-.2),(43.,.3),(51.,.8),(62.,1.37),(76.,1.8),(92.,2.),(120.,2.1)),1.25      # how much longer than hanging straight down his arm is taken as at each lean of his chest, and how much less where his shoulders hang, cm: so that the arm you see is straight and never bends backwards (measure.py)
def dlb_long(D,le):
    if 'long' not in _DLB: _DLB['long']=dlb_curve(*zip(*DLB_LONG[0]))
    return _DLB['long'](max(0.,le))-DLB_LONG[1]*D['dlbs'][0]
def dlb_hang(D,P,le,x=None):      # how high the bar hangs from his long arms, over DLB_X, and how far his forearms lean
    x=DLB_X if x is None else x; _,wr=bbl_grip('.R',DLB_YAW,0.); sh=P[IDX['upperarm01.R']]; F_=su_frame(0.)
    for _ in range(4): w=np.array([x,0,DLB_HAND])+F_@wr; d=w-sh; dy=np.sqrt(max(1.,(SU_ALEN('.R')+dlb_long(D,le))**2-d[0]**2-d[2]**2)); y=sh[1]-dy-(F_@wr)[1]; F_=su_frame(np.degrees(np.arctan2(d[0],dy)))
    return y,np.degrees(np.arctan2(d[0],dy))
DLB_YAW=-4.      # his fingers point a little out, as his arms do on their way to hands wider than his shoulders
def dlb_hold(D,P,c,a,g=1.,open_=None):      # both hands on the bar whose middle is at c
    F_=su_frame(a)
    for s,sg in(('.R',1.),('.L',-1.)):
        G_,wr=bbl_grip(s,DLB_YAW,0.); w=c+np.array([0,0,sg*DLB_HAND])+F_@wr; W_=F_@G_['wrist']; h=bbl_open(s,g,DLB_YAW,0.) if g<1 else None
        for n in['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING: D[n+s]=F_@G_[n] if h is None else W_@h[n] if n in h else W_
        for _ in range(4): arm_to(D,P,s,w,pole=np.array([-1.,0,.35*sg])); P=fk(D,P[IDX['root']])
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
def dlb_body(le,shin,thigh,sag=0.): D=dlb_trunk(le,sag); P=dlb_shift(D,fk(D,np.zeros(3)),*dlb_hip(shin,thigh)); P=dlb_feet(D,P); return D,P
def dlb_solve(le,shin,y,sag=0.): return halve(-2,110,17,lambda t:dlb_hang(*dlb_body(le,shin,t,sag),le)[0]<=y)      # how far his thighs lean back when his long arms hold the bar at this height
def dlb_floor(le,shin,sag=0.):      # the same with the bar on the floor
    k=(round(le,4),round(shin,4),round(sag,4))
    if k not in _DLB: _DLB[k]=dlb_solve(le,shin,bbl_floor(),sag)
    return _DLB[k]
DLB_KNOTS=((0.,1.5,-3.1,1.),(.14,17.,0.,.925),(.27,31.,1.5,.817),(.42,43.,2.,.673),(.56,51.,2.2,.53),(.68,57.,3.2,.404),(.84,61.,6.5,.224),(1.,62.,13.,0.))      # u, how far his chest leans, how far his shins lean, how high the bar is (0 the floor, 1 stood): while it goes up his shins hips and shoulders rise together, so his chest keeps its lean; past his knees he stands up into it
def dlb_curve(x,y):      # a smooth way through the knots, never overshooting them
    x,y=np.array(x),np.array(y); h=np.diff(x); d=np.diff(y)/h; m=np.zeros(len(x)); m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(x)-1):
        if d[i-1]*d[i]>0: a,b=2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i]=(a+b)/(a/d[i-1]+b/d[i])
    def at_(u): i=int(np.clip(np.searchsorted(x,u)-1,0,len(h)-1)); t=(u-x[i])/h[i]; return float(y[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+y[i+1]*t*t*(3-2*t)+m[i+1]*h[i]*t*t*(t-1))
    return at_
def dlb_way(u):      # chest, shins and thighs, u of the way down
    if 'way' not in _DLB:
        top=dlb_hang(*dlb_body(*DLB_KNOTS[0][1:3],DLB_THIGH),DLB_KNOTS[0][1])[0]; lo=bbl_floor(); us,le,sh,h=zip(*DLB_KNOTS); th=[DLB_THIGH]+[dlb_solve(a,b,lo+(top-lo)*c) for a,b,c in zip(le[1:-1],sh[1:-1],h[1:-1])]+[dlb_floor(le[-1],sh[-1])]; _DLB['way']=[dlb_curve(us,v) for v in(le,sh,th)]; print('LOG deadlift: bar stood',round(top-FL,1),'thighs',np.round(th,1))
    return [f(u) for f in _DLB['way']]
DLB_THIGH=4.8      # stood, his thighs lean back this much
def dlb_give(D,P,le):
    y,a=dlb_hang(D,P,le); c=np.array([DLB_X,y,0.]); D['dlbc']=c; return D,dlb_hold(D,P,c,a),[bbl_at(c+[0,0,DLB_HAND],c-[0,0,DLB_HAND])]
def dlbpull(u): le,sh,th=dlb_way(u); return dlb_give(*dlb_body(le,sh,th),le)      # a rep: stood tall with it (0), on the floor (1)
DLB_SAG=(5.,.85)      # before he lifts his chest: how much further it hangs, degrees, and how much of the sumo deadlift's hanging shoulders
def dlb_down(s):      # hands on the bar on the floor; s: how much his chest and shoulders still hang
    le,sh=DLB_LEAN[1]+DLB_SAG[0]*s,DLB_SHIN[1]; return le,sh,dlb_floor(le,sh,DLB_SAG[1]*s)
def dlbset(u): s=1-dlb_e(u); le,sh,th=dlb_down(s); D,P=dlb_body(le,sh,th,DLB_SAG[1]*s); return dlb_give(D,P,le)      # taking the slack out: chest up, shoulders down, arms long; the bar doesn't move
DLB_FAULT=(4.5,2.,30.)      # how far the bar has come, cm; how far his shins, and his thighs, lean by then: his legs are nearly straight and his chest is still down
def dlbfault(u):      # from the floor his hips shoot up first (1): the bar has hardly moved
    e=dlb_e(u); le0,sh0,th0=dlb_way(1.); sh=sh0+(DLB_FAULT[1]-sh0)*e; th=th0+(DLB_FAULT[2]-th0)*e; y=bbl_floor()+DLB_FAULT[0]*e; le=le0 if e==0 else halve(40,115,16,lambda l:dlb_hang(*dlb_body(l,sh,th),l)[0]<=y); return dlb_give(*dlb_body(le,sh,th),le)
DLB_FLOORC=np.array([DLB_X,0.,0.])
def dlb_kit(): return[bbl_bar(DLB_FLOORC+[0,bbl_floor(),0])]
DLB_FREE=(2.,2.5,0.)      # how his chest, shins and thighs lean while he stands with empty hands: his weight over the middle of his feet, where with the bar he leans back a little against it
DLB_OVER=.60      # how far through reaching for it his open hands are just above the bar
def dlbreach(u):      # stood over it with empty hands (0), hips back and knees bent till his open hands are over it (.6), down onto it, and shut (1); his chest and shoulders still hang
    d=.90*dlb_e(u/DLB_OVER)+.10*dlb_e((u-DLB_OVER+.04)/.2); s=dlb_e(u/.55); g=dlb_e((u-.78)/.22); r=dlb_e((u-.08)/.5); a,b=dlb_way(d),dlb_way(1.); q=dlb_down(1.); f=1-dlb_e(d/.9); le,sh,th=(x+(z-y)*d*s+(e-t)*f for x,y,z,e,t in zip(a,b,q,DLB_FREE,dlb_way(0.))); D,P=dlb_body(le,sh,th,DLB_SAG[1]*s)
    y,an_=dlb_hang(D,P,le); y=max(y,bbl_floor()); lift=y-bbl_floor(); c=np.array([DLB_X,y,0.]); D['dlbc']=DLB_FLOORC+[0,bbl_floor(),0]; E={k:v.copy() for k,v in D.items()}; Q=su_hang(E,P,15.) if r<1 else P; D0={k:v.copy() for k,v in D.items()}; Q1=dlb_hold(D,P,c+[DLB_AHEAD*dlb_e(u/.5)*(1-dlb_e((u-.62)/.16)),0,0],an_,g)
    if r<1:
        for i,sg in(('.R',1.),('.L',-1.)):
            w0,w1=Q[IDX['wrist'+i]],Q1[IDX['wrist'+i]]; W_=slerp(E['wrist'+i],D['wrist'+i],r); h={n:slerp(E['wrist'+i].T@E[n+i],D['wrist'+i].T@D[n+i],r) for n in SUHA}
            for b_ in SU_ARMB: D[b_+i]=D0[b_+i].copy()
            P=fk(D,P[IDX['root']]); w=w0+(w1-w0)*r+np.array([0,0,sg*DLB_CLEAR*np.sin(np.pi*r)])
            for n in SUHA: D[n+i]=W_@h[n]
            for _ in range(4): arm_to(D,P,i,w,pole=np.array([-1.,0,(.45-.1*r)*sg])); P=fk(D,P[IDX['root']])
            settle(D,P,i); P=fk(D,P[IDX['root']])
    else: P=Q1
    return D,P,dlb_kit()
DLB_AHEAD=4.2      # his open hands come down just in front of the bar, then back onto it
DLB_CLEAR=2.      # his hands go this far out round his thighs on the way
DLB_BACK,DLB_NTOE=-30.,7.      # where he stands before he steps in, behind the bar; his toes there
def dlbstep(u):      # two steps in: his shins stop just short of the bar, the middle of his feet under it
    a,b=dlb_e((u-.04)/.40),dlb_e((u-.52)/.40); D=dlb_trunk(DLB_FREE[0]+2.*np.sin(np.pi*dlb_e(u))); F_={}
    for s,sg,t in(('.R',1.,a),('.L',-1.,b)): F_[s]=(np.array([DLB_BACK*(1-t),FL+AY+7.*np.sin(np.pi*t)**2,sg*DLB_ST]),DLB_NTOE+(DLB_TO-DLB_NTOE)*t,16.*np.sin(np.pi*t)**2*(1-t))
    m=(F_['.R'][0]+F_['.L'][0])/2; h0=dlb_hip(*DLB_FREE[1:]); x=m[0]+h0[0]; z=-6.*np.sin(np.pi*dlb_e(u/.48))+6.*np.sin(np.pi*dlb_e((u-.48)/.5))
    def far(y): return max(np.linalg.norm(np.array([x,y,z+sg*10.8])-np.array([F_[s][0][0],FL+AY,F_[s][0][2]]))/(SEG[s]+SEG2[s]) for s,sg in(('.R',1.),('.L',-1.)))
    soft=.9999-.004*dlb_e(u/.14)*(1-dlb_e((u-.84)/.16))      # his knees give a little before a foot leaves the floor
    y=min(h0[1],halve(FL+60,FL+110,16,lambda y:far(y)>=soft)); P=dlb_shift(D,fk(D,np.zeros(3)),x,y,z)
    for s in('.R','.L'): su_plant(D,P,s,*F_[s])
    P=fk(D,P[IDX['root']]); D['dlbc']=DLB_FLOORC+[0,bbl_floor(),0]; return D,su_hang(D,P,15.),dlb_kit()
MOVES.update(dlbpull=dlbpull,dlbset=dlbset,dlbfault=dlbfault,dlbreach=dlbreach,dlbstep=dlbstep)
DLB_ALL=('dlbpull','dlbset','dlbfault','dlbreach','dlbstep')
_dlb_df=deform
def deform(D,P): X=_dlb_df(D,P); return su_thin(D,P,su_hips(D,P,X)) if 'dlb' in D else X      # the skin round deep hips, as the sumo deadlift's
def dlb_spots(D,P):      # places the lesson points at
    r={}; c=D['dlbc']; T=D['spine01']
    for s,n,sg in(('.R','',1.),('.L','L',-1.)):
        A=P[IDX['foot'+s]]; f=D['foot'+s]@np.array([1.,0,0]); w=unit(np.array([f[0],0,f[2]])); t=np.radians(DLB_TO); w=np.array([np.cos(t),0,sg*np.sin(t)]); g=np.array([A[0],FL,A[2]]); S_=P[IDX['upperarm01'+s]]
        r.update({'toe'+n:g+w*17+np.array([0,2.5,0]),'way'+n:g+w*28,'ank'+n:A,'knee'+n:P[IDX['lowerleg01'+s]],'elb'+n:P[IDX['lowerarm01'+s]],'wri'+n:P[IDX['wrist'+s]],'barO'+n:np.array([c[0],c[1],A[2]+sg*2.1]),'heel'+n:g-w*5,'mid'+n:np.array([c[0],FL+5.5,A[2]+sg*2.1]),'sho'+n:S_,'hipj'+n:P[IDX['upperleg01'+s]],'side'+n:P[IDX['upperleg01'+s]]+np.array([0,0,sg*7.]),'sideF'+n:np.array([A[0]+8,FL,sg*17.8]),'grip'+n:c+np.array([0,0,sg*DLB_HAND]),'shinT'+n:P[IDX['lowerleg01'+s]]+np.array([5.,-6.,0]),'shinB'+n:np.array([5.,FL+14.,A[2]]),'ham'+n:P[IDX['upperleg01'+s]]+D['upperleg02'+s]@np.array([-7.,-24.,sg*2.]),'glu'+n:P[IDX['upperleg01'+s]]+D['root']@np.array([-11.,-5.,sg*4.]),'plate'+n:c+np.array([0,0,sg*(BBL_IN+6.)]),'plateF'+n:np.array([c[0]-12,FL,sg*(BBL_IN+6.)]),'plateB'+n:np.array([c[0]+12,FL,sg*(BBL_IN+6.)]),'fore'+n:(P[IDX['lowerarm01'+s]]+P[IDX['wrist'+s]])/2})
    r.update({'bar':c,'barF':np.array([c[0],FL,0]),'barT':np.array([c[0],FL+110.,0]),'loin':P[IDX['spine04']]+D['spine04']@np.array([-9.,3.,0]),'chest':P[IDX['spine01']]+T@np.array([12.,-6.,0]),'shoT':(P[IDX['upperarm01.R']]+P[IDX['upperarm01.L']])/2}); return r
def dlb_swell(o,D,P,key):      # the working muscles as they shorten, by the sumo deadlift's rule and lines (joints.py), and the lower back's from the pelvis up to the ribs
    def lens(D,P):
        R=D['root']; H,K=P[IDX['upperleg01.R']],P[IDX['lowerleg01.R']]; F,T=D['upperleg02.R'],D['lowerleg01.R']; p=lambda *v:H+R@np.array(v,float); return np.array([np.linalg.norm(p(-10,6,-7)-(H+F@np.array([-2,-10,3.]))),np.linalg.norm(p(-4,-8,-5)-(K+T@np.array([-3,-4,0.]))),1.])
    if 'len' not in _DLB: _DLB['len']=(lens(*dlbpull(0.)[:2])+lens(*dlbpull(1.)[:2]))/2
    L=lens(D,P)/_DLB['len']; g=np.zeros(NV); w=np.zeros(NV)
    for n,l,d in(('gmax',L[0],2.2),('hams',L[1],1.8),('lowerback',L[2],1.)): x=mask([n],0); g+=x*3*(l**-.5-1)*d; w+=x
    for _ in range(40): g=.35*g+.65*nbf(g); w=.35*w+.65*nbf(w)
    b=np.clip(bulk(SET[key][1][0],0),0,1); push=np.clip(g/np.maximum(w,1e-3),-.8,.8)*b*b*(3-2*b); attr(o,'push',push); print('LOG deadlift muscles, length against the middle of the rep',L.round(2),'thicker by cm',push.min().round(2),push.max().round(2))
DLB_LOIN=((91.,2.),(95.,4.6),(100.,6.5),(106.,7.2),(113.,6.2),(120.,4.4),(127.,2.2))      # the lower back's red on the scan: how high, and how far out from the spine it goes there, cm
def dlb_red(o):      # joints.py's paint. The lower back's muscle as it is, one long swell up each side of the spine with the furrow between them, thinning out upwards (the scan's own patch is one flat strip); no hairline of tendon behind the knees; the scrap between his thighs filled in
    if 'red' not in _DLB:
        st=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); y,z=_H[:,1],np.abs(_H[:,2]); wide=np.interp(y,*zip(*DLB_LOIN)); loin=st((wide-z)/1.7+.5)*(1-.6*np.exp(-(z/.7)**2))*st((y-91.5)/3.)*(1-st((y-119.)/9.))*(_H[:,0]<6.); rest=bulk(['gmax','hams'])*st((y-40.5)/5.)
        gap=((lab<0)&(y>66)&(y<77)&(_H[:,0]<6.)&(z<8)|(lab==KEYS.index('addm'))&(y>66)&(z<2)).astype('f8')
        for _ in range(3): loin=.35*loin+.65*nbf(loin)
        for _ in range(6): gap=.35*gap+.65*nbf(gap)
        b=np.maximum(np.maximum(loin,rest),.9*gap); _DLB['red']=(b.astype('f4'),np.clip(loin*3,0,1),np.where(loin>.02,4-.93*z,0),y-106.)
    b,w,ph,al=_DLB['red']
    for n,x in(('main',b),('bulk',b),('phase',ph),('along',al),('tendon',None),('dist',np.ones(NV))):
        v=np.empty(NV,'f4'); q=o.data.attributes[n].data; q.foreach_get('value',v); q.foreach_set('value',np.asarray(x if n in('main','bulk') else v*(1-w) if x is None else np.where(w>.05,x,v) if n in('phase','along') else np.maximum(v,w),'f4'))
