# split.py: the split squat. Read at the end of moves.py. Every name of its own starts with ss, since all the exercises share one space.
# He faces +x. His hips stay over x=0 all the way, so the rep is a lift: straight down and straight up. His right leg, the near one from the side, is in front; the left is up on its toes behind.
SS_F,SS_B=38.,45.      # from under his hips: how far in front the front ankle is, and how far behind the ball of the back foot, cm. Long enough that at the bottom the front shin is near upright and the back thigh hangs straight down
SS_W=12.      # each foot from the middle, cm: his hip joints are 10.9, the outsides of his hips 17
SS_OUT=5.      # his toes point this far out, degrees; the back foot points straight ahead
SS_HEEL=(44.,66.)      # how far the back heel is up, stood tall and at the bottom, degrees
SS_CLEAR=3.5      # the back knee stops this far above the floor, cm
SS_TIP=(-7.,2.)      # how far his pelvis is tipped (- forward) stood tall, when the back leg pulls on it, and at the bottom, degrees
SS_LEAN=2.      # his chest is upright: how far it leans forward, degrees
_SS={}
ss_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
ss_mid=lambda P,b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2
SS_AXIS=18.      # his foot as modelled points this far out, degrees
def ss_foot(D,P,s,f,cave=0.):      # one leg from the hip, where it is, to a foot given by the ball of it: f=(x, from the middle, off the floor, heel up (or toes up, less than 0), toes out)
    x,z,up,pitch,out=f; sg=1. if s=='.R' else -1.; yaw=-sg*(out-SS_AXIS); up=up+max(0.,-np.sin(np.radians(pitch))*18.7); a=iu_foot(D,s,pitch,yaw); to=np.array([x,iu_ball(s)[1]+up,sg*z])+a
    plant(D,P,s,to,out,cave); iu_foot(D,s,pitch,yaw); return fk(D,P[IDX['root']])
def ss_trunk(tip,lean,roll=0.):      # upright, the pelvis tipped by itself, the whole leaning to his right by roll
    R=stand(); turn(R,['pelvis'],rz(tip)); turn(R,['lumbar'],rz(.35*tip-.6*lean)); turn(R,['thorax']+ARM('R')+ARM('L'),rz(-lean)); turn(R,['neck'],rz(-.5*lean)); D=rotations(R,None)
    if roll:
        for n in D: D[n]=rx(roll*(.4 if n in('root','pelvis.L','pelvis.R') or n.startswith(('upperleg','lowerleg','foot')) else .5 if n=='head' else 1.))@D[n]
    return D
def ss_body(hip,feet,tip=0.,lean=SS_LEAN,roll=0.,cave=0.):      # hip: the middle of his two hip joints
    D=ss_trunk(tip,lean,roll); P=fk(D,np.zeros(3)); P=fk(D,np.array(hip,float)-ss_mid(P,'upperleg01'))
    for s in('.R','.L'): P=ss_foot(D,P,s,feet[s],cave if s=='.R' else 0.)
    D['ss']=np.ones(1); return D,P
SS_BALL=12.4      # the ball of his foot is this far ahead of the ankle, cm
def ss_feet(u,back=0.): return {'.R':(SS_F+SS_BALL,SS_W,0.,0.,SS_OUT),'.L':(-SS_B,SS_W-2*SS_W*back,0.,SS_HEEL[0]+(SS_HEEL[1]-SS_HEEL[0])*u,0.)}      # back: the back foot brought across behind the front one (1)
def ss_ends():      # how high his hips are stood tall (both legs as long as they go, the knees soft) and at the bottom (the back knee just off the floor)
    if 'h' not in _SS:
        l=SEG['.R']+SEG2['.R']; top=FL+AY+np.sqrt((.988*l)**2-SS_F**2); m=(np.argmax(WB,1)==IDX['lowerleg01.L'])|(np.argmax(WB,1)==IDX['upperleg02.L'])
        def knee(h): D,P=ss_body((0,h,0),ss_feet(1.),SS_TIP[1]); return deform(D,P)[m][:,1].min()-FL
        _SS['h']=(top,halve(FL+42,FL+62,10,lambda h:knee(h)>=SS_CLEAR)); print('LOG split squat: hips above the floor, tall',round(_SS['h'][0]-FL,1),'low',round(_SS['h'][1]-FL,1))
    return _SS['h']
def ss_low(u,cave=0.,fwd=0.):      # the body alone: tall (0), the back knee just off the floor (1); fwd: how far his hips have drifted forward, the thing not to do
    a,b=ss_ends(); return ss_body((fwd,a+(b-a)*u,0),ss_feet(u),SS_TIP[0]+(SS_TIP[1]-SS_TIP[0])*u,cave=cave)
def sssquat(u): D,P=ss_low(u); return D,ss_hips(D,P),[]
# ---- his hands on his hips
SS_HAND=dict(at=(-6.1,15.2,20.4),turn=(21.3,12.2,10.7),curl={2:(6.3,6.3,4.6),3:(11.4,6.3,4.6),4:(5.,6.2,4.6),5:(2.3,6.1,4.6)},thumb=(95.6,59.7,22.7),fan={2:15.,3:0.,4:-10.,5:-29.})      # as the pelvis sees his right hand (the left is its mirror image): the wrist from the middle of his hip joints, cm; the hand turned in, pointed down and rolled; each finger's three joints; the thumb away from the hand, across it and bent; how far each finger is turned towards the middle one, degrees, so that they lie together
SS_ELBOW=(-.55,-.1,1.)
def ss_shape(D,s,H_=None):      # the fingers and thumb of a hand held that way, as turned from the wrist
    Q=H_ or SS_HAND; H=HAND[s]; W_=D['wrist'+s]; ax=np.cross(H['hd'],H['pn']); sg=np.sign(su_spread(s)[1])
    turn=lambda d:min((about(H['pn'],d),about(H['pn'],-d)),key=lambda q:abs(np.degrees(np.arctan2((q@H['hd'])@ax,(q@H['hd'])@H['hd']))+d))
    for i in range(1,5): D[f'metacarpal{i}{s}']=W_.copy()
    for i in range(2,6):
        for k in range(3): D[f'finger{i}-{k+1}{s}']=W_@about(ax,sum(Q['curl'][i][:k+1]))@turn(sg*Q['fan'][i])
    a,o,b=Q['thumb']
    for k,m in((1,.45),(2,1.),(3,1.5)): D[f'finger1-{k}{s}']=W_@about(ax,o*min(1,m)+b*max(0,m-1)*2)@turn(sg*a*min(1.,.4+.6*m))
def ss_turn(s,sg):      # the hand's own directions there, in the pelvis' frame
    y,p,r=np.radians(SS_HAND['turn']); h=np.array([np.cos(y)*np.cos(p),-np.sin(p),-np.sin(y)*np.cos(p)]); n=unit(np.cross(h,[0,1.,0])); n=n if n[2]<0 else -n; n=np.cos(r)*n+np.sin(r)*np.cross(h,n); m=np.array([1.,1.,sg]); return h*m,n*m
def ss_hips(D,P):
    c,R=ss_mid(P,'upperleg01'),D['root']
    for s,sg in(('.R',1.),('.L',-1.)):
        w=c+R@(np.array(SS_HAND['at'])*[1,1,sg]); h,n=ss_turn(s,sg); set_hand(D,s,R@h,R@n); ss_shape(D,s); P=arm_place(D,P,s,w,np.array(SS_ELBOW)*[1,1,sg])
    return P
def ss_arms(D,P,r,wide=0.,sway=0.):      # his arms from hanging by his sides (0) to his hands on his hips (1); wide: swung out from the shoulders to steady himself, degrees more; sway: which way he is tipping, -1..1
    if r>=1: return ss_hips(D,P)
    P0=P[IDX['root']]; E={k:v.copy() for k,v in D.items()}; Q=su_hang(E,P,12.)
    if r<=0:
        for s,sg in(('.R',1.),('.L',-1.)):
            a=np.radians(-sg*(wide+(18.*sway*sg if wide else 0.))); T=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
            for k in E:
                if k.endswith(s) and any(k.startswith(n) for n in('upperarm','lowerarm','wrist','metacarpal','finger')): E[k]=T@E[k]
        D.update(E); return fk(D,P0)
    F_={k:v.copy() for k,v in D.items()}; Q1=ss_hips(F_,P); t=ss_ez(r)
    for s,sg in(('.R',1.),('.L',-1.)):      # the wrist goes round the outside, the elbow turns out as it comes, the hand turns and shapes itself on the way
        w=Q[IDX['wrist'+s]]*(1-t)+Q1[IDX['wrist'+s]]*t+np.array([-1.,0,8.*sg])*np.sin(np.pi*t); W_=slerp(E['wrist'+s],F_['wrist'+s],t); h={n:slerp(E['wrist'+s].T@E[n+s],F_['wrist'+s].T@F_[n+s],t) for n in SUHA}
        p=lambda q:unit(q[IDX['lowerarm01'+s]]-(q[IDX['upperarm01'+s]]+q[IDX['wrist'+s]])/2); pole=p(Q)*(1-t)+p(Q1)*t
        for n in SUHA: D[n+s]=W_@h[n]
        P=arm_place(D,P,s,w,pole)
    return P
# ---- getting there: the step, the two widths of stance, and the knee
SS_STEP=-SS_B-SS_BALL      # where he stands before the step: the back foot is already in its place, flat
def ss_heights(feet,x,full):      # the highest his hips can be over x with neither leg longer than it goes
    y=1e9; D=ss_trunk(0,0)
    for s in feet:
        a=iu_foot(D,s,feet[s][3],0.); up=feet[s][2]+max(0.,-np.sin(np.radians(feet[s][3]))*18.7); A=np.array([feet[s][0]+a[0],iu_ball(s)[1]+up+a[1]]); l=(SEG[s]+SEG2[s])*full[s]; y=min(y,A[1]+np.sqrt(max(100.,l*l-(x-A[0])**2)))
    return y
def ssstep(u):      # from standing, feet hip-width apart, one long step straight forward; his weight follows it, and the heel he leaves behind comes up
    a=ss_ez((u-.06)/.42); w=ss_ez((u-.1)/.42); q=ss_ez((u-.5)/.34); k=ss_ez((u-.24)/.26); x=SS_STEP+(-10.-SS_STEP)*w+10.*q; hl=30.*k+(SS_HEEL[0]-30.)*q
    fr=(SS_STEP+SS_BALL+(SS_F-SS_STEP)*a,SS_W,8.*np.sin(np.pi*a)**1.2,-17.*ss_ez((a-.45)/.35)*(1-ss_ez((u-.44)/.1)),SS_OUT); f={'.R':fr,'.L':(-SS_B,SS_W,0.,hl,0.)}
    full=dict(zip(('.R','.L'),(.988,.994))); y=ss_heights(f if u>.4 else {'.L':f['.L']},x,full); y=y if u>.4 else y*(1-ss_ez((u-.2)/.2))+min(y,ss_heights(f,x,full))*ss_ez((u-.2)/.2)
    if u>.84: y=y+(ss_ends()[0]-y)*ss_ez((u-.84)/.1)
    D,P=ss_body((x,y,-3.*np.sin(np.pi*ss_ez((u-.02)/.5))),f,SS_TIP[0]*max(w*.6,q)); return D,ss_arms(D,P,0.),[]
SS_IN,SS_OFF=.2,.78      # when the back foot has got there, and when it leaves again
def ssnarrow(u):      # stood tall in the stance, the feet hip-width apart (0); the back foot goes straight behind the front one, and he has to sway to stay up; then it goes back out (1)
    m=ss_ez(u/SS_IN)*(1-ss_ez((u-SS_OFF)/(.98-SS_OFF))); t=np.clip((u-SS_IN*.8)/(SS_OFF-SS_IN*.8),0,1); w=np.sin(2*np.pi*2.*t)*min(1.,t*5,(1-t)*6); f=ss_feet(0.); f['.L']=(-SS_B,SS_W-2*SS_W*m,4.*np.sin(np.pi*m),SS_HEEL[0],0.); z=SS_W*m+2.6*w*m
    D,P=ss_body((0,ss_ends()[0]-2.5*m,z),f,SS_TIP[0],roll=-9.*w*m); return D,ss_arms(D,P,0.,42.*ss_ez(t*4)*(1-ss_ez((u-SS_OFF)/.2)),w*m),[]
def sshands(u): D,P=ss_low(0.); return D,ss_arms(D,P,u),[]      # his hands go to his hips
SS_CAVE=13.      # how far the front knee falls in, in the mistake, cm
def ssknee(u):      # down to near the bottom with the front knee falling in (.5), then the knee brought back over his toes (1)
    D,P=ss_low(.9*ss_ez(u/.42),SS_CAVE*ss_ez((u-.06)/.36)*(1-ss_ez((u-.64)/.26))); return D,ss_hips(D,P),[]
def ss_spots(D,P):      # places the lesson points at: the way each foot runs on the floor; under the front foot and under the ball of the back one; the back knee's lowest skin and the floor there; the back heel; where the front knee belongs, over the toes; a plumb line behind his back, as far as he drops
    X=POSED['X']; big=np.argmax(WB,1); k=X[(big==IDX['lowerleg01.L'])|(big==IDX['upperleg02.L'])]; k=k[k[:,1]<k[:,1].min()+1.5].mean(0); r={'kneeB':k,'gapA':np.array([k[0]-17,FL,k[2]]),'gapB':np.array([k[0]+17,FL,k[2]]),'heelB':P[IDX['foot.L']]+D['foot.L']@np.array([-5.,-3.,0]),'shoulderL':P[IDX['upperarm01.L']]}
    A_=P[IDX['foot.R']]; t=np.radians(SS_OUT); d=np.array([np.cos(t),0,np.sin(t)]); g=np.array([A_[0],FL,A_[2]]); r.update({'toe':g+d*19,'way':g+d*36,'sole':g+d*7,'soleL':np.array([-SS_B,FL,-SS_W])})
    for n,z in(('laneR',SS_W),('laneL',-SS_W)): r.update({n+'0':np.array([-SS_B-40,FL,z]),n+'1':np.array([SS_F+38,FL,z])})
    top,low=ss_ends(); K_=P[IDX['lowerleg01.R']]; r['kneeT']=np.array([K_[0],K_[1],A_[2]+(K_[0]-A_[0])*np.tan(t)]); b_=ss_mid(P,'upperleg01'); r.update({'uprA':b_+np.array([-26.,56,0]),'uprB':b_+np.array([-26.,2,0]),'dropA':np.array([-31.,top+44,0]),'dropB':np.array([-31.,top-12,0]),'quad':(P[IDX['upperleg01.R']]+P[IDX['lowerleg01.R']])/2+D['upperleg02.R']@np.array([5.,0,3.])}); return r
_ss_df=deform
def deform(D,P):      # the skin of his fingers, swept along their own middle lines (sumo.py)
    X=_ss_df(D,P); return su_fingers(D,P,X) if 'ss' in D else X
MOVES.update(splitsquat=sssquat,ssstep=ssstep,ssnarrow=ssnarrow,sshands=sshands,ssknee=ssknee)
