# lowjacks.py: low-impact jacks. Read at the end of moves.py, after split.py (his feet, hands on hips, the hanging arms), bwsquat.py (his skin drawn plain at the navel and the groin) and calfraise.py (the calves' red). Every name of its own starts with lj.
# He faces +x, his feet together under him. One number, u, is a whole step to one side: stood tall, both hands on his hips (0); one foot out to the side, the opposite hand up over his head (1). The way back is the same way backwards. side: which foot steps, 1 his right, -1 his left, the one the mirror image of the other.
LJ_IN,LJ_WIDE=6.6,38.      # each ankle from the middle, cm: feet together, and stepped out
LJ_TOE=(5.,9.)      # his toes point this far out, together and stepped out, degrees
LJ_LEG=(.9955,.9935)      # how long the standing and the stepping leg are at most, of their whole length: straight, not locked
LJ_OVER,LJ_BEAR=4.9,7.      # where his weight is, from the middle, cm: over the foot that stays before the other leaves the floor, and then a little of it on the foot that has landed
LJ_X=3.6      # and ahead of his ankles, cm: over the middle of his feet
LJ_GO,LJ_LAND=.15,.84      # when the ball of the stepping foot leaves the floor and when it is down again
LJ_UP=4.2      # how high it is carried, cm
LJ_HEEL=(17.,13.)      # how far its heel is up as it leaves the floor and as it lands: the ball of the foot is the last to leave and the first to land, degrees
LJ_TOP=dict(th=163.,f=3.,be=45.,ro=66.,ph=-20.,wr=2.,dv=0.)      # the raised arm, as lj_dirs reads it
LJ_ARM=(.07,.2)      # when the arm sets off, a moment after his weight, so that the foot is seen to lead; and over how much of its way it gathers pace
LJ_GIRD,LJ_COLL,LJ_BACK=(.30,.52),(0.,13.),(0.,3.)      # how much of the arm's movement his shoulder blade follows, how far the collarbone rises and how far it goes back: hand on the hip, hand overhead
LJ_ARCH=(-26.,-24.)      # the mistake: how far his pelvis tips forward and how far his chest leans back over it, degrees
_LJ={}
lj_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
lj_start=lambda x:(lambda x,k:(x*x/(2*k) if x<k else x-k/2)/(1-k/2))(min(1.,max(0.,x)),LJ_ARM[1])      # from rest, then even
def lj_feet(u,side):      # the stepping foot and the one that stays: ahead, from the middle, off the floor, heel up, toes out
    a=min(1.,max(0.,(u-LJ_GO)/(LJ_LAND-LJ_GO))); x=lj_ez(a); h=LJ_HEEL[0]*lj_ez((u-.03)/(LJ_GO-.03+.04))*(1-lj_ez((a-.12)/.5))+LJ_HEEL[1]*lj_ez((a-.3)/.5)*(1-lj_ez((u-LJ_LAND)/(1-LJ_LAND)))
    go=(SS_BALL,LJ_IN+(LJ_WIDE-LJ_IN)*x,LJ_UP*np.sin(np.pi*a)**1.3 if 0<a<1 else 0.,h,LJ_TOE[0]+(LJ_TOE[1]-LJ_TOE[0])*x); stay=(SS_BALL,LJ_IN,0.,0.,LJ_TOE[0]); return {'.R':go,'.L':stay} if side>0 else {'.R':stay,'.L':go}
def lj_sway(u,side): return side*(-LJ_OVER*lj_ez(u/LJ_GO)+(LJ_OVER+LJ_BEAR)*lj_ez((u-.5)/.5))      # where his weight is, + to his right
def lj_high(feet,hz):      # the highest his hips can be with no leg longer than it goes, hz: where the middle of them is
    e=.3; D=ss_trunk(0.,0.); r=[]
    for s,sg in(('.R',1.),('.L',-1.)):
        x,z,up,pitch,out=feet[s]; a=iu_foot(D,s,pitch,-sg*(out-SS_AXIS)); A=np.array([x,iu_ball(s)[1]+up,sg*z])+a; l=(SEG[s]+SEG2[s])*(LJ_LEG[1] if z>LJ_IN+1e-6 else LJ_LEG[0]); r.append(A[1]+np.sqrt(max(100.,l*l-(A[2]-hz-sg*10.9)**2)))
    return -e*np.logaddexp(-r[0]/e,-r[1]/e)
LJ_KNEE=8.      # how far outside the way his toes point each knee folds, degrees
def lj_leg(D,P,s,f):      # one leg from the hip to a foot given by the ball of it, as ss_foot, but the knee folds the way the toes point however far out the foot is: held over the toes, as in a squat, it swung out to the side as he stepped
    x,z,up,pitch,out=f; sg=1. if s=='.R' else -1.; yaw=-sg*(out-SS_AXIS); want=np.array([x,iu_ball(s)[1]+up,sg*z])+iu_foot(D,s,pitch,yaw); t=np.radians(out); toe=np.array([np.cos(t),0,sg*np.sin(t)]); A=want.copy(); l1,l2=SEG[s],SEG2[s]; b=unit(head('lowerleg01'+s)-head('upperleg01'+s)); H=P[IDX['upperleg01'+s]]
    for _ in range(4):
        n=unit(A-H); L=min(np.linalg.norm(A-H),l1+l2-.02); c=(l1*l1+L*L-l2*l2)/(2*l1*L); m=about(n,LJ_KNEE*sg)@unit(toe-(toe@n)*n); k=H+l1*c*n+l1*np.sqrt(max(0,1-c*c))*m; X=lambda y:unit(m-(m@y)*y); y1,y2=unit(H-k),unit(k-A); f1,f2=(np.stack([X(y),y,np.cross(X(y),y)],1) for y in(y1,y2)); fe,ti=f1@A0['fem'+s],f2@A0['tib'+s]
        D['upperleg01'+s]=slerp(aim(D['root'],D['root']@b,fe@b),fe,.5); D['upperleg02'+s]=fe; D['lowerleg01'+s]=D['lowerleg02'+s]=ti; A=A+want-fk(D,P[IDX['root']])[IDX['foot'+s]]
    return fk(D,P[IDX['root']])
def lj_body(feet,hx,hz,arch=0.,breath=0.):
    D=ss_trunk(LJ_ARCH[0]*arch,LJ_ARCH[1]*arch)
    if breath:
        for n,a in(('spine03',.3),('spine02',.9),('spine01',1.3),('neck01',.6),('neck02',.2)): D[n]=rz(a*breath)@D[n]
    P=fk(D,np.zeros(3)); P=fk(D,np.array([hx,lj_high(feet,hz)-.35*arch,hz])-ss_mid(P,'upperleg01'))
    for s in('.R','.L'): P=lj_leg(D,P,s,feet[s])
    D['lj']=np.ones(1); return D,P
# ---- the arm. In his chest's own directions, for his right arm (the left is its mirror image): th, how far the upper arm is from hanging, out to the side and up, and f, how far forward; be, the elbow's bend; ro, which way the elbow folds (0 forward; less than 0 towards the middle while it hangs, more than 0 towards the middle once it is up); ph, which way the palm faces, round the forearm (0 the way the elbow folds); wr and dv, how far the hand leans off the forearm, that way and across it
def lj_dirs(q):
    t,f,b,r=(np.radians(q[k]) for k in('th','f','be','ro')); d=np.array([np.sin(f),-np.cos(t)*np.cos(f),np.sin(t)*np.cos(f)]); fw=unit(np.array([1.,0,0])-d[0]*d); c=np.cos(r)*fw+np.sin(r)*np.cross(d,fw); d2=np.cos(b)*d+np.sin(b)*c; c2=np.cos(b)*c-np.sin(b)*d; n2=np.cross(d2,c2)
    w,v,p=(np.radians(q[k]) for k in('wr','dv','ph')); hd=unit(d2+np.tan(w)*c2+np.tan(v)*n2); return d,d2,hd,np.cos(p)*c2+np.sin(p)*n2
def lj_read(D,P,s):      # the same numbers, read off an arm as it is
    m=np.array([1.,1.,1. if s=='.R' else -1.]); T=D['spine01']; S_,E_,W_=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); d,d2=((T.T@unit(v))*m for v in(E_-S_,W_-E_)); H=HAND[s]; hd,pn=((T.T@D['wrist'+s]@H[k])*m for k in('hd','pn')); g=lambda a,b:float(np.degrees(np.arctan2(a,b)))
    c=unit(d2-(d2@d)*d); fw=unit(np.array([1.,0,0])-d[0]*d); c2=unit((d@d2)*c-(d2@c)*d); n2=np.cross(d2,c2); q=pn-(pn@d2)*d2
    return dict(th=g(d[2],-d[1]),f=float(np.degrees(np.arcsin(d[0]))),be=float(np.degrees(np.arccos(d@d2))),ro=g(c@np.cross(d,fw),c@fw),ph=g(q@n2,q@c2),wr=g(hd@c2,hd@d2),dv=g(hd@n2,hd@d2))
LJ_BONES=('clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02')
def lj_shape(D,P,s,q,k,rel):      # the arm set by those numbers; k: how far its shoulder has followed, 0 to 1
    m=np.array([1.,1.,1. if s=='.R' else -1.]); T=D['spine01']; d,d2,hd,pn=((T@(v*m)) for v in lj_dirs(q)); mix=lambda a:a[0]+(a[1]-a[0])*k; P=arm_set(D,P,s,d,d2,mix(LJ_GIRD)); P=yt_girdle(D,P,s,mix(LJ_BACK),mix(LJ_COLL)); W_=basis(hd,pn)@basis(HAND[s]['hd'],HAND[s]['pn']).T
    for n,r in rel.items(): D[n+s]=W_@r
    P=fk(D,P[IDX['root']]); settle(D,P,s); return fk(D,P[IDX['root']])
LJ_KEYS={'th':(.12,1.),'f':(0.,1.),'be':(.0,.5),'ro':(0.,1.),'ph':(0.,1.),'wr':(0.,.8),'dv':(0.,.8)}      # when each of them changes, as parts of the arm's way
def lj_arm(D,P,s,v):      # one arm, from its hand on the hip (0), where ss_hips has put it, to overhead (1)
    if v<=0: return P
    q0=lj_read(D,P,s); W0=D['wrist'+s]; r0={n:W0.T@D[n+s] for n in SUHA}; Z={k:x.copy() for k,x in D.items()}; lj_shape(Z,P,s,q0,0.,r0); R0={b:D[b+s]@Z[b+s].T for b in LJ_BONES}; R0.update({n:W0@Z['wrist'+s].T for n in SUHA})      # what the hand on the hip has that these numbers don't: gone as the arm goes up
    L=bd_long(s); w=lj_ez(v/.55); rel={n:slerp(r0[n],L.get(n,EYE3) if n!='wrist' else EYE3,w) for n in SUHA}; e=lambda n:(lambda a,b:min(1.,max(0.,(v-a)/(b-a))))(*LJ_KEYS[n]); q={n:q0[n]+(LJ_TOP[n]-q0[n])*(lj_ez(e(n)) if LJ_KEYS[n]!=(0.,1.) else v) for n in LJ_TOP}
    P=lj_shape(D,P,s,q,v,rel); y=1-lj_ez(v/.5)
    if y>0:
        for b in R0: D[b+s]=slerp(EYE3,R0[b],y)@D[b+s]
        P=fk(D,P[IDX['root']])
    return P
def lj_even(x):      # how far the arm is along when its fingertips have gone x of their way, so that the hand keeps one pace: without it the hand shot past the shoulder and crept over the head
    if 'even' not in _LJ:
        D0,P0=lj_body(lj_feet(0.,1),2.,0.); P0=ss_hips(D0,P0); q=[]; vs=np.linspace(0,1,81)
        for v in vs: D={k:a.copy() for k,a in D0.items()}; P=lj_arm(D,P0,'.R',v); q.append(np.r_[P[IDX['finger3-3.R']],.45*P[IDX['wrist.R']],.45*P[IDX['lowerarm01.R']]])
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(q),axis=0),axis=1))]; l=.88*l/l[-1]+.12*vs; _LJ['even']=l,vs
    return float(np.interp(x,*_LJ['even']))
def lj_hips(D,P,arch):      # hands on the hips, further back as his lower back arches: his pelvis tips, and the far hand showed in front of his belly from the side
    at=SS_HAND['at']; SS_HAND['at']=tuple(np.array(at)-[4.*arch,0,0]); P=ss_hips(D,P); SS_HAND['at']=at; return P
def lj_at(u,side=1,arch=0.,arm=None,foot=None,hands=None,feet=None,sway=None,ahead=LJ_X):      # arm, foot: each its own way along, when they don't go together
    a=u if arm is None else arm; f=u if foot is None else foot; F=lj_feet(f,side) if feet is None else feet; want=np.array([ahead,lj_sway(f,side) if sway is None else sway]); h=np.array([2.,want[1]]); s='.L' if side>0 else '.R'
    for _ in range(3):      # his hips go where they put his weight where it should be
        D,P=lj_body(F,h[0],h[1],arch); P=(lj_hips(D,P,arch) if arch else ss_hips(D,P)) if hands is None else ss_arms(D,P,hands); P=lj_arm(D,P,s,lj_even(lj_start((a-LJ_ARM[0])/(1-LJ_ARM[0])))) if a>0 else P; c=bd_weight(P)[0]; h=h+want-c[[0,2]]
    return D,P,[]
def ljone(u): return lj_at(u,1)      # his right foot out, his left arm up
def ljtwo(u): return lj_at(u,-1)      # and the other way
LJ_T=(1.03,.09,1.01,.07)      # the pace of the loop, seconds: out, there, back in, together. Both sides take twice their sum
def lj_pace(x):      # how far out he is, x seconds after stood together: even on the way, soft at both ends
    a,b,c,d=LJ_T; r=lambda y:(lambda y,k:(y*y/(2*k*(1-k)) if y<k else 1-(1-y)**2/(2*k*(1-k)) if y>1-k else (y-k/2)/(1-k)))(min(1.,max(0.,y)),.34); return r(x/a) if x<a+b else 1-r((x-a-b)/c)
def ljgo(u):      # the exercise itself, both sides once: it ends where it starts
    T=sum(LJ_T); t=(u%1.)*2*T; return lj_at(lj_pace(t%T),1 if t<T else -1)
LJ_EVEN,LJ_BACK_=15.7,2.5      # in the mistake and its fix: his weight ends midway between his feet, this far from the middle, cm, or his near knee bends as his back arches and two things change; and arched, his weight goes back towards his heels this much, so that his hips stay nearer over his feet
def lj_mid(u): return LJ_OVER*lj_ez(u/LJ_GO)-(LJ_OVER+LJ_EVEN)*lj_ez((u-.6)/.4)
def ljarch(u): a=lj_ez((u-.12)/.8); return lj_at(u,-1,arch=a,sway=lj_mid(u),ahead=LJ_X-LJ_BACK_*a)      # the mistake: his lower back arches as his arm goes up, his legs as straight as they are without it. His right arm, the near one from his right side
def ljfix(u): a=1-lj_ez(u); return lj_at(1.,-1,arch=a,sway=lj_mid(1.),ahead=LJ_X-LJ_BACK_*a)      # and with the arm still up his stomach draws his ribs back down over his hips
LJ_APART=11.5      # before he has brought his feet together, each ankle from the middle, cm
def ljset(u):      # stood easy, arms by his sides (0); one foot in, then the other, then both hands on his hips (1): where the exercise starts
    g={'.R':lj_ez((u-.06)/.22),'.L':lj_ez((u-.34)/.22)}; up=lambda s:np.sin(np.pi*g[s])**1.3 if 0<g[s]<1 else 0.; f={s:(SS_BALL,LJ_APART+(LJ_IN-LJ_APART)*g[s],2.2*up(s),7.*up(s),LJ_TOE[0]) for s in g}
    w=-6.*lj_ez(u/.08)*(1-lj_ez((u-.24)/.1))+4.6*lj_ez((u-.24)/.1)*(1-lj_ez((u-.54)/.12)); return lj_at(0.,1,feet=f,sway=w,hands=.16+.84*lj_ez((u-.55)/.45))
LJ_ALL=('ljone','ljtwo','ljgo','ljarch','ljfix','ljset')
MOVES.update({k:globals()[k] for k in LJ_ALL})
_lj_df=deform
def deform(D,P):      # whole fingers, and the fold under a raised arm drawn smooth
    X=_lj_df(D,P); return armpit(D,P,su_fingers(D,P,X)) if 'lj' in D else X
LJ_CALF=(46.,8.,5.,5.)      # where the calves' red ends at the top, below the back of the knee, cm off the floor: in the middle of its back; how much lower at its sides, this far from the middle; over how many cm it goes. A round shoulder to each, where a straight edge looked cut out
def lj_red(o):      # the calves' red as in the calf raise, filled in, with a tongue at its foot, and round at the top; the shoulders' as it is
    r=cz_red('calves'); low=_H[:,1]<62
    if 'red' not in _LJ:
        a=np.zeros(NV); b=np.arange(20.,44.,2.)
        for sg in(1,-1): k=SIDE==sg; y=_H[(r['fill']>.5)&low&k]; a[k]=(_H[:,2]-np.polyval(np.polyfit(b+1,[np.mean(np.percentile(y[(y[:,1]>q)&(y[:,1]<q+2)][:,2],[3,97])) for q in b],1),_H[:,1]))[k]
        t,dn,w,n_=LJ_CALF; x=np.clip((t-dn*np.minimum(1.,np.abs(a)/w)**2-_H[:,1])/n_,0,1); _LJ['red']=x*x*(3-2*x)*r['whole']
    for n in('main','bulk','tendon'):
        v=np.empty(NV,'f4'); q=o.data.attributes[n].data; q.foreach_get('value',v); w=v*(1-_LJ['red']) if n=='tendon' else np.maximum(v,r['fill'])*_LJ['red']; q.foreach_set('value',np.where(low,w,v).astype('f4'))
def lj_spots(D,P):      # places the lesson points at, his left with an L: fingertips, the middle of the hand and the elbow; the shoulder's flesh; the ball of the foot, and the outer edge of the toes; the calf's back; the front of his stomach; the hollow of his lower back, on the skin
    r={}; X=POSED['X']; big=np.argmax(WB,1); near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; on=lambda x:np.array([x[0],FL,x[2]])
    for s,n,sg in(('.R','',1.),('.L','L',-1.)):
        w=P[IDX['wrist'+s]]; S0=HEADS[IDX['upperarm01'+s]]; b=(lambda q:q[np.argsort(q[:,0])[-400:]].mean(0))(X[big==IDX['foot'+s]]) if (big==IDX['foot'+s]).any() else P[IDX['foot'+s]]
        r.update({'ljtip'+n:P[IDX['finger3-3'+s]],'ljhand'+n:w+D['wrist'+s]@HAND[s]['hd']*8.,'ljelb'+n:P[IDX['lowerarm01'+s]],'ljsho'+n:near(S0+np.array([3.,1.,sg*7.])),'ljback'+n:near(S0+np.array([-6.,1.,sg*5.])),'ljball'+n:b,'ljtoe'+n:np.array([b[0],P[IDX['foot'+s]][1]-3.,b[2]+sg*4.]),'ljank'+n:P[IDX['foot'+s]],'ljfoot'+n:(b+P[IDX['foot'+s]])/2,'ljcalf'+n:P[IDX['lowerleg01'+s]]+D['lowerleg01'+s]@np.array([-5.,-13.,sg*1.])})
    q=X[np.isin(big,[IDX[n] for n in('root','spine05','spine04','spine03','spine02') if n in IDX])&(np.abs(X[:,2]-P[IDX['spine03']][2])<4)]; y0,y1=P[IDX['spine05']][1],P[IDX['spine01']][1]
    for n,f in(('A',-.15),('B',.35),('C',.85)): y=y0+(y1-y0)*f; k=q[np.abs(q[:,1]-y)<1.5]; k=k if len(k) else q; r['ljloin'+n]=k[np.argmin(k[:,0])]
    r['ljbelly']=(lambda k:k[np.argmax(k[:,0])])(q[np.abs(q[:,1]-(y0+(y1-y0)*.3))<1.5]); return r
