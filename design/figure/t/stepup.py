# stepup.py: the step-up with dumbbells. Read at the end of moves.py, after split.py (his feet), birddog.py (the middle of his weight), incline.py (the hands shut on the dumbbells) and calfraise.py (the step itself). Every name of its own starts with ep.
# He faces +x; the step's front edge is at x=0. His right leg, the near one from the side, is the one on the step. One number, ep_at(u), is the whole way up: stood on the floor before it (0), the right foot on it (EP_ON), his weight over that foot (EP_OVER), the other foot up beside it, stood tall (1). The way down is the same way back, so that the back foot goes down first.
EP_H=22.      # how high the step is, cm: a stair's height or so, which keeps the knee just short of a right angle at its most bent
EP_DEEP,EP_HALF=42.,26.      # how deep the step is, and half its length across him, cm
EP_BALL=(-15.5,21.5)      # the balls of his feet along x, on the floor and on the step: his toes a hand's breadth from it, and his heels 3 cm in from its edge, cm
EP_Z=8.5      # each foot from the middle, cm
EP_ON,EP_OVER,EP_LAND=.31,.57,.92      # when the right foot is flat on the step; when his weight is over it and the back foot leaves the floor; when that foot is on the step too
EP_OFF=.035      # when the right foot leaves the floor
EP_LEAN=24.      # how far his trunk leans forward as his weight goes over the front foot, degrees
EP_HEEL=24.      # how far the back heel has come up when that foot leaves the floor: peeled off by his hips moving on, not pushed, degrees
EP_SWAY=6.4      # how far his weight goes over to the side of the foot that carries him, cm
EP_MID=-7.4      # over the middle of a foot, from its ball, cm
EP_FULL=.987      # his legs stood tall: straight, not locked
EP_OUT,EP_LONG=11.5,.5      # each wrist hangs this far outside its shoulder joint, clear of hip and thigh; and this much short of long_arm, cm
EP_KG=.08      # each dumbbell as a part of his own weight
_EP={}; AY_EP=float(HEADS[IDX['foot.R']][1]-FL)
ep_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
ep_kit=lambda:[('czstep',0.,EP_DEEP,EP_HALF,EP_H)]
def ep_carry(a,out,back=0.):      # a foot on its way from the floor (0) to the step (1): how far along, how far up, and its tilt (+ heel up): up first, then over the edge, then down on to it. back: how far its heel is up as it leaves
    x=ep_ez((a-.24)/.7); y=EP_H*ep_ez(a/.64)+7.*np.sin(np.pi*min(1.,max(0.,a)))**2; p=back*(1-ep_ez(a/.55))+16.*np.sin(np.pi*min(1.,a/.55))**2-7.*np.sin(np.pi*min(1.,max(0.,(a-.4)/.6)))**2
    return EP_BALL[0]+(EP_BALL[1]-EP_BALL[0])*x,y,p
def ep_feet(u):
    a=(u-EP_OFF)/(EP_ON-EP_OFF); b=(u-EP_OVER)/(EP_LAND-EP_OVER); r=ep_carry(min(1.,max(0.,a)),0.); l=ep_carry(min(1.,max(0.,b)),0.,EP_HEEL) if b>0 else (EP_BALL[0],0.,EP_HEEL*ep_ez((u-.39)/(EP_OVER-.39)))
    return {'.R':(r[0],EP_Z,r[1],r[2],SS_OUT),'.L':(l[0],EP_Z,l[1],l[2],SS_OUT)}
def ep_trunk(lean):      # bent forward at the hips, his back long, his eyes ahead of him
    R=stand(); turn(R,['pelvis'],rz(-.8*lean)); turn(R,['lumbar'],rz(-.92*lean)); turn(R,['thorax']+ARM('R')+ARM('L'),rz(-lean)); turn(R,['neck'],rz(-.7*lean)); turn(R,['head'],rz(-.45*lean)); return rotations(R,None)
def ep_weight(P):      # the middle of his weight and the dumbbells', whose arms hang straight down
    m,_=bd_weight(P); s=(P[IDX['upperarm01.R']]+P[IDX['upperarm01.L']])/2; arms=sum((P[IDX['lowerarm01'+q]]*.45+P[IDX['wrist'+q]]*.55) for q in('.R','.L'))/2; m=m+(s-arms)*[.1,0,.1]; return (m+2*EP_KG*s)/(1+2*EP_KG)
def ep_body(feet,to,y,lean,full=.988,ease=.6):      # his weight over the point to (x, from the middle), his hips as high as y, but never so high that a leg can't reach its foot
    h=np.array([to[0],0,to[1]])
    for _ in range(4):
        most=ss_heights(feet,h[0],{'.R':full,'.L':full}); yy=y-ease*np.logaddexp(0,(y-most)/ease); D=ep_trunk(lean); P=fk(D,np.zeros(3)); P=fk(D,np.array([h[0],yy,h[2]])-ss_mid(P,'upperleg01'))
        for s in('.R','.L'): P=ss_foot(D,P,s,feet[s])
        c=ep_weight(P); h=h+[to[0]-c[0],0,to[1]-c[2]]
    D['ep']=np.ones(1); return D,P
def ep_tall():      # how high his hips are stood tall on the floor
    if 'y' not in _EP: _EP['y']=ss_heights({s:(0.,EP_Z,0.,0.,SS_OUT) for s in('.R','.L')},-SS_BALL,{'.R':EP_FULL,'.L':EP_FULL})
    return _EP['y']
def ep_at(u):
    f=ep_feet(u); t=ep_ez((u-EP_ON)/.3); x=EP_BALL[0]+EP_MID+(EP_BALL[1]-EP_BALL[0])*t; z=-EP_SWAY*ep_ez(u/.055)+2*EP_SWAY*ep_ez((u-EP_ON)/.28)-EP_SWAY*ep_ez((u-.9)/.1)
    return ep_body(f,(x,z),ep_tall()+EP_H*ep_ez((u-.47)/.45),EP_LEAN*ep_ez((u-EP_ON)/.27)*(1-ep_ez((u-.55)/.37)))
def ep_arms(D,P,out=EP_OUT):      # both arms hanging straight down, however he leans, a dumbbell in each hand, palms in
    pr=[]
    for s,sg in(('.R',1.),('.L',-1.)):
        L=long_arm(P,s)-EP_LONG; P=arm_place(D,P,s,P[IDX['upperarm01'+s]]+np.array([0,-np.sqrt(L*L-out**2),sg*out]),np.array([-1.,0,.15*sg])); P,db=ip_hold(D,P,s,np.array([1.,0,0])); pr.append(db)
    return P,pr
def ep_held(D,P): P,pr=ep_arms(D,P); return D,P,pr+ep_kit()
def epup(u): return ep_held(*ep_at(u))
EP_DIP,EP_TOES,EP_HOP=.34,.88,6.      # of the mistake: when his back knee has dipped, when he is up on those toes, and how far off the floor he then springs, cm
def epbob(u):      # the mistake: the front foot on the step, his weight still on the back one, which dips (EP_DIP) and springs up on to its toes (EP_TOES) and off the floor (1)
    d,t,h=ep_ez(u/EP_DIP)*(1-ep_ez((u-EP_DIP)/.3)),ep_ez((u-EP_DIP)/(EP_TOES-EP_DIP)),ep_ez((u-EP_TOES)/(1-EP_TOES)); f=ep_feet(EP_ON); f['.L']=(EP_BALL[0],EP_Z,EP_HOP*h,10.*ep_ez(u/EP_DIP)+42.*t,SS_OUT)
    x=EP_BALL[0]+EP_MID+4.*ep_ez(u/EP_DIP)+6.*t; y=ep_tall()-9.*d+(12.+EP_HOP*h)*t; return ep_held(*ep_body(f,(x,-EP_SWAY),y,6.*d))
_ep_df=deform
def deform(D,P):      # the skin of his fingers, swept along their own middle lines (sumo.py)
    X=_ep_df(D,P); return su_fingers(D,P,X) if 'ep' in D else X
EP_UP,EP_FORE=15.,14.      # his shoulders before he sets them: up toward his ears, and rounded forward, degrees
def epset(u):      # stood on the floor before the step: his shoulders let up and forward (0), then drawn down and back (1), where epup starts
    D,P=ep_at(0.); k=1-ep_ez(u)
    for s,sg in(('.R',1.),('.L',-1.)):
        for b in('clavicle','shoulder01'): D[b+s]=rx(-sg*EP_UP*k)@ry(sg*EP_FORE*k)@D[b+s]
    return ep_held(D,fk(D,P[IDX['root']]))
EP_ALL=('epup','epbob','epset')
MOVES.update(epup=epup,epbob=epbob,epset=epset)
def ep_swell(o,D,P,key):      # the lifting leg's working muscles as they shorten, by the split squat's rule and lines (joints.py's swell_split)
    def lens(D,P):
        R=D['root']; H,K,A=(P[IDX[b+'.R']] for b in('upperleg01','lowerleg01','foot')); return np.array([np.linalg.norm(H+R@np.array([-10.,6,-7])-(H+D['upperleg02.R']@np.array([-2,-10,3.]))),34+4.5*np.arccos(np.clip(unit(K-H)@unit(A-K),-1,1))])
    if 'len' not in _EP: _EP['len']=(lens(*ep_at(0.))+lens(*ep_at(EP_OVER)))/2
    L=lens(D,P)/_EP['len']; g=np.zeros(NV); w=np.zeros(NV)
    for n,l,d in(('gmax',L[0],2.2),('quads',L[1],2.4)): x=mask([n],1); g+=x*3*(l**-.5-1)*d; w+=x
    for _ in range(40): g=.35*g+.65*nbf(g); w=.35*w+.65*nbf(w)
    b=np.clip(bulk(SET[key][1][0],1),0,1); push=np.clip(g/np.maximum(w,1e-3),-.8,.8)*b*b*(3-2*b); attr(o,'push',push); print('LOG step-up muscles, length against the middle of the rep',L.round(2),'thicker by cm',push.min().round(2),push.max().round(2))
def ep_spots(D,P):      # places the lesson points at, R the foot on the step and L the back one: hips, knees, ankles; each heel, ball and toe on the sole; the top of each foot; the middle of the right thigh and buttock on the skin; the step's corners; where the back foot lands; shoulders and dumbbells
    X=POSED['X']; r={}; near=lambda v:X[np.argmin(((RESTB-v)**2).sum(1))]
    for s in('R','L'):
        q='.'+s; A_=P[IDX['foot'+q]]; F=D['foot'+q]; at=lambda x,y:A_+F@np.array([x,y,0.]); r.update({'ephip'+s:P[IDX['upperleg01'+q]],'epknee'+s:P[IDX['lowerleg01'+q]],'epank'+s:A_,'epheel'+s:at(-5.5,-AY_EP),'epball'+s:at(12.4,-AY_EP),'eptoe'+s:at(19.,-AY_EP),'epback'+s:at(-7.5,-3.),'epinst'+s:at(8.,1.),'epsho'+s:P[IDX['upperarm01'+q]],'epwri'+s:P[IDX['wrist'+q]]})
    h,n=HEADS[IDX['upperleg01.R']],HEADS[IDX['lowerleg01.R']]; r['epquad']=near(h+(n-h)*.55+np.array([9.,0,2.])); r['epglute']=near(h+np.array([-11.,-2.,4.])); r['epcap']=near(n+np.array([6.,2.,0])); t=FL+EP_H
    r.update(epcom=ep_weight(P),epnear=np.array([0,t,EP_HALF]),epnearF=np.array([0,FL,EP_HALF]),epfar=np.array([EP_DEEP,t,EP_HALF]),epland=np.array([EP_BALL[0],FL,-EP_Z]),epfoot=np.array([EP_BALL[0],FL,EP_Z]),epside=np.array([EP_DEEP,t-9,-EP_HALF]),epsteph=np.array([EP_DEEP*.5,t,0]))
    r['epwR'],r['epwL']=np.array(PROPS['w']),np.array(PROPS['w2']); return r
