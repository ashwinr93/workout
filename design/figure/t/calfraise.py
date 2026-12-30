# calfraise.py: the standing calf raise on a step. Read at the end of moves.py, after split.py and pushup.py, whose trunk and toe-bending foot it uses, birddog.py and calf.py (his hand flat on the wall, and the wall itself). Every name of its own starts with cz.
# He faces the wall, +x. The balls of both feet stay at x=0 on the step, whose edge is just behind them; one number, how far the soles are tipped (heels below the ball or above it), moves everything else.
CZ_H=15.      # how high the step is, cm: more than the heels go down
CZ_EDGE=-2.4      # its edge, from the line his toes bend at: behind the ball of the little toe too, cm
CZ_ROUND=1.2      # how rounded that edge is, cm
CZ_WALL=44.      # the wall's face; the step is pushed up against it, cm
CZ_HALF=26.      # half the step's length across him, cm: a box, no wider, so that its far end does not run out behind his heels in the picture and hide that they hang free
CZ_WIDE=11.      # each foot from the middle, cm: hip-width
CZ_OUT=5.      # toes out, degrees
CZ_TIP=(-19.5,45.5)      # how far the soles are tipped: heels below the step, and as high as they go, degrees
CZ_LEVEL=-CZ_TIP[0]/(CZ_TIP[1]-CZ_TIP[0])      # where on the way up they are level
CZ_LEG=.9990      # hip to ankle as a part of thigh and shin: straight, not locked
CZ_HIP=(-3.2,-.4)      # his hips from the balls of his feet along x, heels low and heels high, cm: his weight stays over them all the way
CZ_LEAN=(3.5,1.5)      # how far his trunk leans to the wall, degrees
CZ_NECK=(5.,9.)      # neck and head against that, degrees back: he looks straight ahead
CZ_GIVE=.25      # how far his soles give on the step, cm
CZ_WALLHAND='.L'      # the hand on the wall
_CZ={}
cz_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
cz_mix=lambda q,u:q[0]+(q[1]-q[0])*u
# ---- the step
def cz_top(x):      # how high the step's top is over the floor at x; nothing behind its edge
    x=np.asarray(x,float); d=CZ_EDGE+CZ_ROUND-x; return np.where(d>CZ_ROUND,-99.,CZ_H-CZ_ROUND+np.sqrt(np.maximum(0,CZ_ROUND**2-np.maximum(0,d)**2)))
_cz_mk=make
def make(props,iron,chrome,pad):      # ('czstep', its edge, where it ends, half its length, how high): a thick tread on a solid base set back a little under it
    out=_cz_mk([p for p in props if p[0]!='czstep'],iron,chrome,pad)
    for p in props:
        if p[0]=='czstep': _,x0,x1,z,h=p; out+=box((x0,FL+h-4.5,-z),(x1,FL+h,z),pad,CZ_ROUND)+box((x0+2.5,FL,-z+2.5),(x1,FL+h-4.,z-2.5),pad,.5)
    return out
CZ_KIT=[('wcwall',CZ_WALL,-290.,190.,280.),('czstep',CZ_EDGE,CZ_WALL-1.,CZ_HALF,CZ_H)]
# ---- his feet: given by the ball (along x, from the middle, off the floor), the heel's tip and the toes' turn
def cz_foot(D,s,f):
    x,z,up,tip,out=f; sg=1. if s=='.R' else -1.; a=iu_foot(D,s,tip,-sg*(out-SS_AXIS)); return np.array([x,iu_ball(s)[1]+up,sg*z])+a
def cz_leg(D,P,s,f): plant(D,P,s,cz_foot(D,s,f),f[4]); cz_foot(D,s,f); return fk(D,P[IDX['root']])
def cz_up(tip):      # how far the ball must rise or sink as the foot tips, so that its flesh always just presses on the step
    if 'up' not in _CZ:
        t=np.linspace(-26,50,20); r=[]; m=np.where(WB[:,IDX['foot.R']]>.5)[0]
        for q in t:
            D=rotations(stand(),None); P=np.array(HEADS); a=cz_foot(D,'.R',(0.,CZ_WIDE,0.,q,CZ_OUT)); P=fk(D,np.zeros(3)); P=fk(D,a-P[IDX['foot.R']]); D['cz']=np.zeros(1); X=cz_skin(D,P,skin(D,P))[m]; r.append(FL-X[X[:,0]>CZ_EDGE+CZ_ROUND][:,1].min()-CZ_GIVE)
        _CZ['up']=np.polyfit(t,r,6); print('LOG calf raise: the ball of the foot, up or down as it tips',dict(zip(t.round().astype(int).tolist(),np.round(r,2).tolist())),'fitted within',np.abs(np.polyval(_CZ['up'],t)-r).max().round(3))
    return float(np.polyval(_CZ['up'],tip))
def cz_skin(D,P,X):      # the toes flat on the step whichever way the foot is tipped (pushup.py does it for a lifted heel only)
    for s in('.R','.L'):
        if 'toes'+s not in D: continue
        F0,c,ax,(tip,_,_)=D['toes'+s][:3],D['toes'+s][3],D['toes'+s][4],D['toes'+s][5]
        if abs(tip)<.05: continue
        k=IDX['foot'+s]; q=np.where(WB[:,k]>.3)[0]; fw=np.cross(ax,[0,1.,0]); fw=fw*np.sign(fw[0]); v=(RESTB[q]-c)@F0.T; d=v@fw; t=np.clip((d+IU_BEND[0])/IU_BEND[1],0,1); t=t*t*(3-2*t); B=np.array([about(ax,-tip*(1-x)) for x in np.linspace(0,1,41)]); y=np.einsum('nij,nj->ni',B[np.round(t*40).astype(int)],v); X[q]+=(y-v@B[0].T)*WB[q,k][:,None]
    return X
_cz_df=deform
def deform(D,P):
    if 'cz' not in D: return _cz_df(D,P)
    E_={k:v for k,v in D.items() if not k.startswith('toes')}; X=cz_skin(D,P,_cz_df(E_,P)); X=su_fingers(D,P,X); m=np.where(WB[:,IDX['foot.R']]+WB[:,IDX['foot.L']]>.3)[0]; t=FL+cz_top(X[m][:,0]); d=t-X[m][:,1]; k=(d>0)&(d<3.); X[m[k],1]=t[k]; return X      # and what would sink into the step lies flat on it
# ---- his body
def cz_trunk(lean): return iu_trunk(lean,ne=lean-CZ_NECK[0],he=lean-CZ_NECK[1])
def cz_reach(D,s,f,x,full=CZ_LEG):      # the highest his hips can be over x with this leg no longer than it goes
    A=cz_foot(D,s,f); l=(SEG[s]+SEG2[s])*full; h=abs(HEADS[IDX['upperleg01'+s]][2])-abs(A[2]); return A[1]+np.sqrt(max(100.,l*l-(x-A[0])**2-h*h))
def cz_body(hip,lean,feet):      # hip: the middle of his hip joints (x,y)
    D=cz_trunk(lean); P=fk(D,np.zeros(3)); P=fk(D,np.array([hip[0],hip[1],0.])-ss_mid(P,'upperleg01'))
    for s in('.L','.R'): P=cz_leg(D,P,s,feet[s])
    D['cz']=np.ones(1); return D,P
def cz_on(tip): f=(0.,CZ_WIDE,CZ_H+cz_up(tip),tip,CZ_OUT); return {'.R':f,'.L':f}
def cz_at(u):      # both feet on the step's edge: heels below it (0), up on the balls of his feet (1). Without his arms
    f=cz_on(cz_mix(CZ_TIP,u)); x=cz_mix(CZ_HIP,u); D=cz_trunk(0.); return cz_body((x,min(cz_reach(D,s,f[s],x) for s in f)),cz_mix(CZ_LEAN,u),f)
CZ_YAW=4.      # his fingers on the wall point up and this much out, degrees
CZ_LOW=13.      # that wrist below his shoulder joint when the soles are level, cm
CZ_ELB=(-.35,-1.,.55)      # which way that elbow bends: down, and a little out
def cz_spot(s):      # where on the wall his hand lies, and how it is turned: worked out once, soles level; it never moves
    if ('spot',s) not in _CZ:
        sg=1. if s=='.R' else -1.; S_=cz_at(CZ_LEVEL)[1][IDX['upperarm01'+s]]; _,W0,y=bd_flat(s); _CZ['spot',s]=(np.array([CZ_WALL-y,S_[1]-CZ_LOW,sg*(abs(S_[2])+1.)]),rx(CZ_YAW*sg)@rz(90)@W0)
    return _CZ['spot',s]
def cz_wallhand(D,P,s):
    sg=1. if s=='.R' else -1.; w,W_=cz_spot(s); P=bd_reach_ik(D,P,s,w,np.array(CZ_ELB)*[1,1,sg],WC_GIRD,.25)
    for n,m in bd_flat(s)[0].items(): D[n+s]=W_@m
    settle(D,P,s); return fk(D,P[IDX['root']])
def cz_arms(D,P):      # one hand on the wall, the other arm hanging
    P=su_hang(D,P,12.); return cz_wallhand(D,P,CZ_WALLHAND)
def czrise(u): D,P=cz_at(u); return D,cz_arms(D,P),CZ_KIT
CZ_IN=16.5      # how far in from the edge the balls of his feet are before he has moved back: both soles on the step, cm
CZ_CARRY=2.2      # how high a foot is carried as it moves back, cm
CZ_BACK=.997      # his legs as he moves back, a hair softer than in the exercise
def czback(u):      # stood on the step with the whole of both feet (0); the near foot moves back until its heel is off the edge (.45), then the other (1): both arms hanging
    a={'.R':cz_ez((u-.04)/.4),'.L':cz_ez((u-.54)/.4)}; f={s:(CZ_IN*(1-q),CZ_WIDE,CZ_H+cz_up(0.)+CZ_CARRY*np.sin(np.pi*q),0.,CZ_OUT) for s,q in a.items()}
    b=cz_ez((u-.02)/.36)*.62+cz_ez((u-.56)/.4)*.38; x=cz_mix(CZ_HIP,CZ_LEVEL)+(CZ_IN-CZ_TOFORE)*(1-b)      # his weight goes back with them
    k=cz_ez((u-.9)/.1); D=cz_trunk(0.); l=[cz_reach(D,s,f[s],x,CZ_BACK+(CZ_LEG-CZ_BACK)*k) for s in f]; e=.25; y=-e*np.logaddexp(-l[0]/e,-l[1]/e)*(1-k)+min(l)*k
    D,P=cz_body((x,y),cz_mix(CZ_LEAN,CZ_LEVEL),f); return D,su_hang(D,P,12.),CZ_KIT
CZ_TOFORE=5.      # with his whole feet on the step his weight is over their middles: this much behind the balls, more than on the edge, cm
def czhand(u):      # stood on the edge, soles level: his arm hanging (0), then that hand flat on the wall (1)
    D,P=cz_at(CZ_LEVEL); s=CZ_WALLHAND; sg=1. if s=='.R' else -1.
    if u>=1: return D,cz_arms(D,P),CZ_KIT
    E_={k:v.copy() for k,v in D.items()}; Q=su_hang(E_,P,12.); F_={k:v.copy() for k,v in D.items()}; Q1=cz_arms(F_,P); P=su_hang(D,P,12.); t=cz_ez(u); W_=slerp(E_['wrist'+s],F_['wrist'+s],t); h={n:slerp(E_['wrist'+s].T@E_[n+s],F_['wrist'+s].T@F_[n+s],t) for n in SUHA}
    w=Q[IDX['wrist'+s]]*(1-t)+Q1[IDX['wrist'+s]]*t+np.array([-5.,-3.,3.*sg])*np.sin(np.pi*t); p=lambda q:unit(q[IDX['lowerarm01'+s]]-(q[IDX['upperarm01'+s]]+q[IDX['wrist'+s]])/2)
    for n in SUHA: D[n+s]=W_@h[n]
    pole=p(Q)*(1-t)+p(Q1)*t; Z={k:v.copy() for k,v in E_.items()}; arm_place(Z,Q,s,Q[IDX['wrist'+s]],p(Q)); G={k:v.copy() for k,v in D.items()}; arm_place(D,P,s,w,pole); bd_reach_ik(G,P,s,w,np.array(CZ_ELB)*[1,1,sg]*t+p(Q)*(1-t),WC_GIRD,.25); settle(G,fk(G,P[IDX['root']]),s)      # two ways to the same place, the hanging arm's and the wall's: from the one to the other, so his shoulder never jumps; and at the start just as it hangs in the part before
    for n in('clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02'): D[n+s]=slerp(slerp(EYE3,E_[n+s]@Z[n+s].T,1-t)@D[n+s],G[n+s],t)
    return D,fk(D,P[IDX['root']]),CZ_KIT
CZ_BOB=(-.05,.45)      # the mistake: how low each bounce drops and how high it springs, as parts of the rise
def czbob(u): D,P=cz_at(cz_mix(CZ_BOB,u)); return D,cz_arms(D,P),CZ_KIT
# ---- his calves' red: the whole of both heads and the muscle under them, without the pale hole at the top of the tendon, and ending above the heel, not in a thin line round the tendon
def cz_swell(o,D,P,key):      # thicker as they shorten, by the others' rule (joints.py's swell_press): from above the back of the knee to the heel's bone
    def lens(D,P): K_,A_=P[IDX['lowerleg01.R']],P[IDX['foot.R']]; f=D['foot.R']; return np.linalg.norm(K_+np.array([-4.,4.,0])-(A_+f@(np.array([-5.5,-3.,0]))))-CZ_TENDON
    if 'len' not in _CZ: q=[lens(*pose('czrise',x)[:2]) for x in(0.,1.)]; _CZ['len']=(q[0]+q[1])/2
    l=lens(D,P)/_CZ['len']; r=cz_red('wcgas' if key=='czgas' else 'calves'); push=3*(l**-.5-1)*CZ_FAT*r['belly']; attr(o,'push',push); print('LOG calf length against the middle of the rise',round(float(l),3),'thicker by cm',push.min().round(2),push.max().round(2))
    for n in('main','bulk','tendon'):
        v=np.empty(NV,'f4'); q=o.data.attributes[n].data; q.foreach_get('value',v); q.foreach_set('value',(v*(1-r['whole']) if n=='tendon' else np.maximum(v,r['fill'])*r['whole']).astype('f4'))
CZ_TENDON=20.      # the part of that length that is tendon, and stays as long as it is, cm
CZ_FAT=3.      # how thick the calf is, cm
CZ_ENDS=(15.,6.5,5.2,6.)      # where the red ends, low on the leg: in the middle of its back, cm off the floor; how much higher at its sides, this far from the middle; over how many cm it goes. A tongue that runs into the tendon: cut straight across, it looked like a sock
def cz_red(m='calves'):
    if m not in _CZ:
        st=lambda x,a,b:(lambda x:x*x*(3-2*x))(np.clip((x-a)/(b-a),0,1)); x=mask([m],0); f=x.copy()
        for _ in range(60): f=.35*f+.65*nbf(f)
        g=mask(['calves'],0)>.5; a=np.zeros(NV)
        for sg in(1,-1): k=SIDE==sg; y_=_H[g&k]; b=np.arange(14.,40.,2.); a[k]=(_H[:,2]-np.polyval(np.polyfit(b+1,[np.mean(np.percentile(y_[(y_[:,1]>q)&(y_[:,1]<q+2)][:,2],[3,97])) for q in b],1),_H[:,1]))[k]
        lo,up,w,n_=CZ_ENDS; whole=st(_H[:,1]-lo-up*np.minimum(1.,np.abs(a)/w)**2,0.,n_)
        _CZ[m]=dict(fill=st(f,.42,.7),whole=whole,belly=np.clip(bulk([m],0),0,1)*st(_H[:,1],22.,32.))
    return _CZ[m]
def cz_spots(D,P):      # places the lesson points at, for each leg (the far one's with an L): the underside of the heel's back, and that a little behind him; a point on the step's edge by the ball of the foot; down the back of the leg, clear of it: above the knee, behind it, at the calf's middle, above the heel; a straight line behind the whole of it, from the thigh to the heel; the back of the knee; the calf itself; the wall by his hand; the step's near corner
    r={}
    for s,m,sg in(('.R','',1.),('.L','L',-1.)):
        K_,A_=P[IDX['lowerleg01'+s]],P[IDX['foot'+s]]; f,t=D['upperleg02'+s],D['lowerleg01'+s]; g=D['foot'+s]@np.array([-5.5,-6.,0]); h=A_+g; r.update({'czheel'+m:h,'czback'+m:h+np.array([-6.,0,0]),'czedge'+m:np.array([CZ_EDGE,FL+CZ_H,sg*(CZ_WIDE+6.)]),'czball'+m:np.array([0,FL+CZ_H+2.,sg*(CZ_WIDE+3.)])})
        r.update({'czA'+m:K_+f@np.array([-15.,7.,0]),'czB'+m:K_+t@np.array([-15.,-2.,0]),'czC'+m:K_+t@np.array([-17.5,-14.,0]),'czD'+m:K_+t@np.array([-14.,-27.,0]),'czS'+m:K_+f@np.array([-14.5,5.,0]),'czT'+m:A_+t@np.array([-10.5,4.,0]),'czknee'+m:K_+t@np.array([-6.5,-1.,0]),'czcalf'+m:K_+t@np.array([-5.,-13.,sg*2.])})
    r['czhand']=P[IDX['wrist'+CZ_WALLHAND]]+np.array([0,7.,0]); r['czstep']=np.array([CZ_EDGE+3.,FL+4.,CZ_HALF-2.]); return r
MOVES.update(czrise=czrise,czback=czback,czhand=czhand,czbob=czbob)
CZ_ALL=('czrise','czback','czhand','czbob')
