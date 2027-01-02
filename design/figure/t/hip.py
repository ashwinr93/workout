# hip.py: the 90/90 hip swivels. Read at the end of moves.py, after birddog.py, whose flat hand (bd_flat) it uses. Every name of its own starts with hn.
# He sits facing +x, feet wide, hands on the floor behind him. What is fixed is his seat, the spot on the floor under each heel, and each hand. Each leg is one number, a: how far its knee has swung round the line from hip to ankle, degrees, 0 upright, + towards his right. The knee stays a hinge: all the turn is at the hip, and the foot rolls on its heel.
HN_MAT=('mat',-64,100,74)
HN_W=37.      # each ankle from the middle, cm: his shoulder joints are 18, his hip joints 10.8
HN_SEAT=9.6      # the hip joint above the floor, his seat flattened under it, cm
HN_F,HN_B=81.,76.      # how far the knee of the front leg and of the back leg go down, degrees: almost to the mat, a few fingers of air left under them
HN_SINK=.6      # and how much further the buttock his knees lean to is flattened, all his weight on it, cm
HN_LEAN=(22.,20.,18.,8.,2.)      # how far his pelvis, lower back, chest, neck and head lean back, degrees: tall, a little weight on his hands
HN_TIP=(17.,23.,4.)      # knees down to one side: how far his pelvis tips on to that side and turns that way, and how much of the turn his chest follows, degrees
HN_TOE=8.      # how far each foot turns on its heel as the knee goes all the way out or in, degrees: little, or it leaves its place on the mat
HN_ROLL=.95      # how far the foot rolls on to its edge, as a part of what its shin asks for
HN_HAND=(150.,.42)      # his hands: which way the fingers point, degrees from straight ahead, outwards; and how far out they are for each cm behind his shoulders
HN_DROP=(9.,12.)      # how far his collarbones come down as he props himself up, and how much further as his hips tip, so that his hands stay where they are, degrees
HN_SOFT=2.3      # how much further than an arm that looks straight his elbows are from locked, cm
_HN={}
hn_e=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
hn_y=lambda a:np.array([np.cos(np.radians(a)),0.,np.sin(np.radians(a))])      # a level direction, degrees from straight ahead, + to his right
def hn_frame(t,u): return np.stack([t,u,np.cross(t,u)],1)
def hn_foot(s,yaw,roll): t=hn_y(yaw); return hn_frame(t,np.cos(np.radians(roll))*np.array([0,1.,0])+np.sin(np.radians(roll))*hn_y(yaw+90))@hn_frame(hn_y(17.5 if s=='.R' else -17.5),np.array([0,1.,0])).T
def hn_sole(s):      # the skin of a foot, and the middle of its heel, from the ankle joint
    if ('sole',s) not in _HN: v=RESTB[WB[:,IDX['foot'+s]]>.55]-HEADS[IDX['foot'+s]]; t=v@hn_y(17.5 if s=='.R' else -17.5); h=v[(t<-1.5)&(v[:,1]<-3)]; _HN['sole',s]=(v,(h.min(0)+h.max(0))/2)
    return _HN['sole',s]
def hn_down(s,yaw,roll):      # a foot rolled on to its edge, tipped until its heel and its ball are both on the mat
    F=hn_foot(s,yaw,roll); V=hn_sole(s)[0]; t=hn_y(yaw); l=V@hn_y(17.5 if s=='.R' else -17.5); b,f=l<0,(l>8)&(l<16)
    for _ in range(3): y=(V@F.T)[:,1]; F=about(np.cross(t,np.array([0,1.,0])),float(np.degrees(np.arctan2(y[b].min()-y[f].min(),16.))))@F
    return F
def hn_places():      # where each heel stands, so that with the knees up they are bent to a right angle
    if 'at' not in _HN:
        d2=SEG['.R']**2+SEG2['.R']**2; x=np.sqrt(d2-(HN_W-10.8)**2-(HN_SEAT-AY)**2); out=np.degrees(np.arctan2(HN_W-10.8,x)); _HN['out']=out
        _HN['at']={s:(np.array([x,0,sg*HN_W])+hn_foot(s,sg*out,0.)@hn_sole(s)[1])*[1,0,1] for s,sg in(('.R',1.),('.L',-1.))}; print('LOG hip: ankles ahead of his hips',round(x,1),'feet turned out',round(out,1))
    return _HN['at']
def hn_leg(D,P,s,a,heel=None,up=0.):      # one leg, its knee swung round to a
    sg=1. if s=='.R' else -1.; C=hn_places()[s] if heel is None else heel; out=_HN['out']; full=HN_F if a*sg>0 else HN_B; yaw=sg*out+HN_TOE*np.clip(a/full,-1.2,1.2); V,h=hn_sole(s); H=P[IDX['upperleg01'+s]]; l1,l2=SEG[s],SEG2[s]; roll=.9*a; Hv=H
    for i in range(7):
        F=hn_down(s,yaw,roll); A=C-(F@h)*[1,0,1]; A[1]=FL+up-HN_GIVE-(V@F.T)[:,1].min(); n=unit(A-Hv); L=min(np.linalg.norm(A-Hv),l1+l2-.02); c=(l1*l1+L*L-l2*l2)/(2*l1*L); r=l1*np.sqrt(max(0,1-c*c)); y=np.array([0,1.,0]); m=about(n,a)@unit(y-(y@n)*n); k=Hv+l1*c*n+r*m
        if i==6: break
        b=unit(k-A); t=hn_y(yaw); q=b-(b@t)*t; roll=HN_ROLL*float(np.degrees(np.arctan2(q@hn_y(yaw+90),q[1])))
        X=lambda y_:unit(m-(m@y_)*y_); y1,y2=unit(Hv-k),unit(k-A); f1,f2=(hn_frame(X(v),v) for v in(y1,y2)); fe,ti=f1@A0['fem'+s],f2@A0['tib'+s]; e=unit(head('lowerleg01'+s)-head('upperleg01'+s)); R=D['pelvis'+s]; sw=aim(R,R@e,fe@e)
        D['upperleg01'+s]=slerp(sw,fe,.5); D['upperleg02'+s]=fe; D['lowerleg01'+s]=D['lowerleg02'+s]=ti; D['foot'+s]=F; Hv=Hv-(A-fk(D,P[IDX['root']])[IDX['foot'+s]])      # the top of the thigh shares its turn, which shifts the knee a little
    return fk(D,P[IDX['root']])
HN_GIVE=.3      # how far heels, hands and the edges of his feet press into the mat, cm
def hn_trunk(tip,lean=HN_LEAN,over=0.,round_=0.,look=0.):      # tip: -1..1, his pelvis with the knees; over: his chest leaning to his right, degrees; round_: slumped, degrees; look: his head turned to his right, degrees
    R=stand(); g=lambda l,r,t:ry(-t)@rx(r)@rz(l); pe,lu,tx,ne,he=lean; p,y,c=(v*tip for v in HN_TIP)
    turn(R,['pelvis'],g(pe+.5*round_,p,y)); turn(R,['lumbar'],g(lu+.2*round_,.45*p+.35*over,.6*y)); turn(R,['thorax']+ARM('R')+ARM('L'),g(tx-.5*round_,over,c)); turn(R,['neck'],g(ne-.9*round_,.7*over,.6*c+.45*look)); turn(R,['head'],g(he-.8*round_,.5*over,.3*c+look)); return rotations(R,None)
def hn_body(tip,**k):      # his trunk sat on the floor: the hip on the side his knees are on stays as low, the other comes up
    D=hn_trunk(tip,**k); P=fk(D,np.zeros(3)); a,b=(P[IDX['upperleg01'+s]] for s in('.R','.L')); m=(a+b)/2; return D,fk(D,P[IDX['root']]+np.array([0,FL+HN_SEAT-HN_SINK*abs(tip),2.*tip])-np.array([m[0],min(a[1],b[1]),m[2]]))
def hn_wrists():      # where his hands stand, from how he sits with his knees up: his arms long
    if 'wr' not in _HN:
        D,P=hn_body(0.); _HN['wr']={}
        for s in('.R','.L'): D['clavicle'+s]=D['spine01']@rx((1. if s=='.R' else -1.)*HN_DROP[0])
        P=fk(D,P[IDX['root']])
        for s,sg in(('.R',1.),('.L',-1.)): S_=P[IDX['upperarm01'+s]]; y=FL+bd_flat(s)[2]-HN_GIVE; o=unit(np.array([-1.,0,sg*HN_HAND[1]])); L=long_arm(P,s)-HN_SOFT; d=np.sqrt(max(4.,L*L-(S_[1]-y)**2)); w=S_+o*d; _HN['wr'][s]=np.array([w[0],y,w[2]]); print('LOG hip: shoulder up',round(float(S_[1]-FL),1),'wrist from it',(w-S_).round(1))
    return _HN['wr']
def hn_reach(D,P,s,wr,pole,drop):      # an arm to a wrist, the collarbone down a little; a wrist further off than his arm is long slides in along the mat
    sg=1. if s=='.R' else -1.
    for _ in range(5): H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); q=max(4.,(long_arm(P,s)+.9)**2-(H[1]-wr[1])**2)**.5; v=(wr-H)*[1,0,1]; n=np.linalg.norm(v); w=wr if n<=q else np.array([H[0],wr[1],H[2]])+v*q/n; k=ik2(H,w,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); P=arm_set(D,P,s,unit(k-H),unit(w-k)); D['clavicle'+s]=D['spine01']@rx(sg*drop); P=fk(D,P[IDX['root']])
    return P
def hn_arms(D,P,which=('.R','.L'),drop=0.,slide=(0.,0.)):      # slide: how far his left hand has slid forward and out along the mat, cm
    wr=dict(hn_wrists()); wr['.L']=wr['.L']+np.array([slide[0],0,-slide[1]])
    for s in which:
        sg=1. if s=='.R' else -1.; F,W0,_=bd_flat(s); W0=ry(-sg*HN_HAND[0])@W0; P=hn_reach(D,P,s,wr[s],np.array([-1.,.1,.55*sg]),drop)
        for n,m in F.items(): D[n+s]=W0@m
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
def hn_at(r,l,tip=None,drop=0.,slide=(0.,0.),**k):      # sat, his right knee at r and his left at l
    tip=(r+l)/(HN_F+HN_B) if tip is None else tip; D,P=hn_body(tip,**k); D['hn']=np.ones(1)
    for s,a in(('.R',r),('.L',l)): P=hn_leg(D,P,s,a)
    return D,hn_arms(D,P,drop=HN_DROP[0]+HN_DROP[1]*abs(tip)+drop,slide=slide),[HN_MAT]
HN_LEAD=.9      # how much the back knee leads
def hn_go(u,a=1.,b=1.):      # both knees from one side to the other (u 0 to 1), the back one first: how far each has gone. a, b: how much of the whole way down he goes at the start and at the end
    d=HN_LEAD*u*(1-u)**2; w0,w1=u+d,u-d; F_,B_=HN_F,HN_B; return F_*a+(-B_*b-F_*a)*w1,B_*a+(-F_*b-B_*a)*w0      # the front leg's (out, then in), the back leg's (in, then out)
def hn_over(u): r,l=hn_go(u); return hn_at(r,l)      # knees on his right, over to his left
def hn_back(u): l,r=hn_go(u); return hn_at(-r,-l)      # and back
HN_SWING=(.28,.62,1.)      # the first swing, the next, the whole one: how far of the way down
def hn_grow(i):      # swings that grow: 0 back and 1 over, small; 2 back and 3 over, wider; 4 over from the whole swing to where the small one starts
    s,m,w=HN_SWING; a,b=((s,s),(s,m),(m,m),(m,w),(w,s))[i]
    def f(u):
        if i%2 or i==4: return hn_at(*hn_go(u,a,b))
        l,r=hn_go(u,a,b); return hn_at(-r,-l)
    return f
def hn_fall(u): e=hn_e(u); return hn_at(-HN_B*e,-HN_F*e)      # from knees up to knees down on his left
HN_NEAR=((13.,17.),(1.5,3.))      # sat down, before he sets his feet wide: how much nearer the middle each foot is and how much further from him, cm; how high each is lifted on its way, and how far his knees lean while the other foot stands
def hn_sit(u):      # sat down with his feet close, he sets one foot wide, then the other
    D,P=hn_body(0.); D['hn']=np.ones(1)
    for s,sg,e in(('.R',1.,hn_e(u/.5)),('.L',-1.,hn_e(u/.5-1))): c=hn_places()[s]+np.array([HN_NEAR[0][1],0,-sg*HN_NEAR[0][0]*1.6])*(1-e); P=hn_leg(D,P,s,0.,c,HN_NEAR[1][1]*np.sin(np.pi*e))
    return D,hn_arms(D,P,drop=HN_DROP[0]),[HN_MAT]
def hn_slump(u):      # the mistake: his chest slumped, and hanging over the side his knees are on
    e=hn_e(u); return hn_at(HN_F,HN_B,over=HN_OVER[0]*e,round_=HN_OVER[1]*e,drop=6*e,slide=(HN_SLIDE[0]*e,HN_SLIDE[1]*e))
def hn_tall(u): return hn_at(-HN_B,-HN_F,round_=HN_LOW*(1-hn_e(u)))      # knees down, he sits up from a little slumped to tall
HN_LOW=36.
HN_SLIDE=(12.,8.)      # his far hand slides beside his hip as he leans away from it: behind him it would hide the arm, cm
HN_OVER=(17.,46.)      # leaning over, and slumped, degrees
HN_EASY=.85      # before he pushes, his knees are as far down as is easy, a part of the whole way
HN_PUSH=(5.,20.,85.,65.)      # the other mistake: how far he leans over the knee he pushes, how hunched he is as he does, how far each knee is pushed down, degrees
def hn_palm(s,fe):      # his hand on top of his knee, fingers over it: how it is turned as his thigh is, and its wrist from the knee joint, so that the palm just rests on the skin
    if ('palm',s) not in _HN:
        sg=1. if s=='.R' else -1.; H=HAND[s]; W0=basis(unit(np.array([.5,-.5,.8*sg])),np.array([-.2,-1.,-.35*sg]))@basis(H['hd'],H['pn']).T; _HN['palm',s]=(fe.T@W0,None)
        for _ in range(3):      # settled in three goes: each moves the arm a little, and with it the skin
            D,P,_=hn_force(1.); X=deform(D,P); b=np.argmax(WB,1); own=lambda *q:np.isin(b,[i for m,i in IDX.items() if m.startswith(q) and m.endswith(s)]); h,l=X[own('wrist','meta','finger')],X[own('upperleg','lowerleg')]; gap=60.
            for v in h: q=l[np.hypot(l[:,0]-v[0],l[:,2]-v[2])<1.3]; gap=min(gap,v[1]-q[:,1].max()) if len(q) else gap
            K=P[IDX['lowerleg01'+s]]; fe1=D['upperleg02'+s]; _HN['palm',s]=(fe1.T@W0 if _HN['palm',s][1] is None else _HN['palm',s][0],fe1.T@(P[IDX['wrist'+s]]-np.array([0,gap+.3,0])-K)); print('LOG hip: palm down on his knee by',round(float(gap),1))
    return _HN['palm',s]
def hn_force(u):      # his hand comes off the floor on to the knee that is turned out (to .5) and pushes it down
    e,f=hn_e(u/.5),hn_e(u/.5-1); g=e*.6+f*.4; over,hunch,r,l=HN_PUSH; s='.R'; tip=HN_EASY+(1-HN_EASY)*f; r0,l0=HN_F*HN_EASY,HN_B*HN_EASY
    D,P=hn_body(tip,over=over*g,round_=hunch*g,look=38.*g); D['hn']=np.ones(1); P=hn_leg(D,P,'.R',r0+(r-r0)*f); P=hn_leg(D,P,'.L',l0+(l-l0)*f); P=hn_arms(D,P,('.L',),HN_DROP[0]+HN_DROP[1]*tip+6*g)
    fe=D['upperleg02'+s]; Q,o=hn_palm(s,fe); K=P[IDX['lowerleg01'+s]]; top=K+(np.array([-11.,17.,-11.]) if o is None else fe@o); F,W0,_=bd_flat(s); W0=ry(-HN_HAND[0])@W0; W1=fe@Q; w0=hn_wrists()[s]; w=w0+(top-w0)*e+np.array([-2.,9.,9.])*np.sin(np.pi*e); W_=slerp(W0,W1,e); E1=easy_hand(s,.5)
    P=hn_reach(D,P,s,w,np.array([-1.,.1-.6*e,.55-.2*e]),HN_DROP[0]+HN_DROP[1]*tip*(1-e))
    for n,m in F.items(): D[n+s]=W_@slerp(m,E1.get(n,E1.get(n+s,m)),.3*e)
    settle(D,P,s); return D,fk(D,P[IDX['root']]),[HN_MAT]
MOVES.update(hnover=hn_over,hnback=hn_back,hnfall=hn_fall,hnsit=hn_sit,hnslump=hn_slump,hnforce=hn_force,hntall=hn_tall,**{f'hng{i}':hn_grow(i) for i in range(5)})
HN_ALL=('hnover','hnback','hnfall','hnsit','hnslump','hnforce','hntall','hng0','hng1','hng2','hng3','hng4')
_hn_df=deform
def deform(D,P):      # whole fingers, the seat round its hip joints, and flesh that lies flat on the mat
    X=_hn_df(D,P)
    if 'hn' not in D: return X
    if 'h' not in os.environ.get('HNX',''): su_hips.__defaults__; X=su_hips(D,P,X)
    X=su_fingers(D,P,X); return np.stack([X[:,0],np.maximum(X[:,1],FL+.12),X[:,2]],1)
def hn_spots(D,P):      # places the marks need: each hip, knee, shoulder and hand; a ring on the mat round the spot each foot keeps to; his seat, back and head; the muscles on the skin
    X=POSED['X']; big=np.argmax(WB,1); near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; r={}
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)):
        H,K,h=P[IDX['upperleg01'+s]],P[IDX['lowerleg01'+s]],HEADS[IDX['upperleg01'+s]]; c=hn_places()[s]; f=X[big==IDX['foot'+s]]; m=np.array([(f[:,0].min()+f[:,0].max())/2,FL,(f[:,2].min()+f[:,2].max())/2]); r.update({'hip'+n:H,'knee'+n:K,'top'+n:K+np.array([0,7.,0]),'sho'+n:P[IDX['upperarm01'+s]],'wri'+n:P[IDX['wrist'+s]],'hand'+n:P[IDX['finger3-1'+s]],'heel'+n:c*[1,0,1]+np.array([0,FL,0]),'foot'+n:m,'glu'+n:near(h+np.array([-11.,-4.,sg*4.])),'add'+n:near(h+np.array([3.,-18.,-sg*5.])),'thigh'+n:near(h+(HEADS[IDX['lowerleg01'+s]]-h)*.5+np.array([8.,0,0]))})
        o_=hn_y(sg*_HN['out']); x_=hn_y(sg*_HN['out']+90)
        for i in range(16): g=2*np.pi*i/16; r[f'pin{n}{i}']=c*[1,0,1]+np.array([0,FL,0])+o_*(8.5+17*np.cos(g))+x_*12.5*np.sin(g)      # room for the whole foot, whichever way its toes point
    r.update({'seat':near(HEADS[IDX['root']]+np.array([-14.,-4.,0])),'loin':near(HEADS[IDX['spine04']]+np.array([-12.,2.,0])),'nape':near(HEADS[IDX['neck01']]+np.array([-10.,0.,0])),'crown':near(HEADS[IDX['head']]+np.array([0,30.,0])),'neck':P[IDX['neck01']],'mid':(P[IDX['upperleg01.R']]+P[IDX['upperleg01.L']])/2}); return r
