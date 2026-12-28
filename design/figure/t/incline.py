# incline.py: the incline dumbbell press, and the adjustable bench it is done on. Read at the end of moves.py. Every name of its own starts with ip, since all the exercises share one space.
# He faces +x. The crease between the bench's seat and its back is at x=0; the back rises behind it (-x). His arms are press.py's (given by where the elbow points and where the wrist is).
IP_DEG=30.      # how steep the bench's back is, degrees from flat. The one number to change: the strut, the pad and he follow it
IP_H,IP_W,IP_T=43.,14.,6.5      # how high the top of the seat is, half the pads' width, how thick they are, cm
IP_SEAT,IP_BACK=(1.2,37.),(2.5,94.)      # where the seat starts and ends from the crease, and the back pad, along itself
IP_RAIL=(-90.,27.)      # the beam along the floor, from under the head end to under the front of the seat
IP_ARM,IP_STRUT=39.,65.5      # how far up the back pad the strut holds it, and how long the strut is: its foot stands in another notch for each angle
IP_GIVE=.6      # how far he sinks into the pads, cm
_IP={}
ip_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
ip_dir=lambda A:(np.array([-np.cos(np.radians(A)),np.sin(np.radians(A)),0.]),np.array([np.sin(np.radians(A)),np.cos(np.radians(A)),0.]))      # up the back pad, and straight out of it
ip_crease=lambda:np.array([0.,FL+IP_H,0.])
def ip_strut(A):      # the strut's two ends: under the back pad, and in its notch on the beam
    b,n=ip_dir(A); a=ip_crease()+b*IP_ARM-n*(IP_T+2.6); y=FL+9.; return a,np.array([a[0]-np.sqrt(max(0.,IP_STRUT**2-(a[1]-y)**2)),y,0.])
def ip_box(c,half,R,mat,bev):      # a box turned any way: its middle, half its size along its own three directions (the columns of R)
    bpy.ops.mesh.primitive_cube_add(size=2); o=bpy.context.object; v=np.array([q.co[:] for q in o.data.vertices]); w=theirs(np.array(c,float)+(v*np.array(half,float))@np.asarray(R,float).T)
    for q,x in zip(o.data.vertices,w): q.co=x
    if np.linalg.det(R)>0: o.data.flip_normals()
    o.data.update(); q=o.modifiers.new('b','BEVEL'); q.width=bev/K; q.segments=5; o.data.materials.append(mat); o.data.shade_smooth(); return [o]
def ip_bar(a,b,w,h,mat,bev=.7):      # a square tube from a to b, w across (z) and h the other way
    a,b=np.array(a,float),np.array(b,float); u=unit(b-a); z=np.array([0,0,1.]); return ip_box((a+b)/2,(np.linalg.norm(b-a)/2,h/2,w/2),np.stack([u,np.cross(z,u),z],1),mat,bev)
_ip_mk=make
def make(props,iron,chrome,pad):      # the bench: ('ipbench', angle). Two thick pads on a beam along the floor with a wide foot at each end; a post under the crease; the strut that holds the back up, in one of its row of notches
    out=_ip_mk([p for p in props if p[0]!='ipbench'],iron,chrome,pad)
    for p in props:
        if p[0]!='ipbench': continue
        A=p[1]; b,n=ip_dir(A); c=ip_crease(); z=np.array([0,0,1.]); R=np.stack([b,n,z],1); s0,s1=IP_SEAT; b0,b1=IP_BACK; a,f=ip_strut(A); r0,r1=IP_RAIL
        out+=box((s0,FL+IP_H-IP_T,-IP_W),(s1,FL+IP_H,IP_W),pad,2.2)+ip_box(c+b*(b0+b1)/2-n*IP_T/2,((b1-b0)/2,IP_T/2,IP_W),R,pad,2.2)
        out+=box((r0,FL+3.2,-3.2),(r1,FL+9.,3.2),iron,.8)
        for x in(r0+3.,r1-3.): out+=box((x-3.4,FL,-23 if x<0 else -19.),(x+3.4,FL+5.4,23 if x<0 else 19.),iron,1.1)
        out+=box((3.,FL+8,-3.),(9.5,FL+IP_H-IP_T-2.,3.),iron,.7)+box((-2.,FL+IP_H-IP_T-3.4,-3.),(s1-5,FL+IP_H-IP_T+.2,3.),iron,.7)      # the post, and the arm under the seat
        out+=ip_bar(c+b*3.-n*(IP_T+1.6),c+b*(b1-9.)-n*(IP_T+1.6),5.6,3.6,iron)      # the beam up the back pad
        for sg in(-1.,1.): out+=ip_bar(a+z*sg*4.3,f+z*sg*4.3,1.8,4.6,iron)      # the strut: two flat bars either side of the beam
        for g in range(30,76,9): q=ip_strut(g)[1]; out+=box((q[0]-1.4,FL+8.6,-3.),(q[0]+1.4,FL+11.4,3.),iron,.5)      # its notches
    return out
# ---- his body on it
IP_SAT=(4.,2.,0.,2.,-4.)      # sat up: how far each part leans back, degrees
IP_WAIT=((0.,.36),(.03,.28),(.10,.12),(.18,.0),(.22,.0))      # as he lies back: how long each part waits, and how long before the end it is there
IP_Z,IP_TOE=32.,22.      # his feet: how far each ankle is from the middle (his shoulder joints are 18, the outsides of his shoulders 24), toes out, degrees
IP_FX=47.      # how far in front of the crease his ankles are
IP_NZ,IP_NTOE=15.,10.      # and before he sets them wide
IP_TR=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('root','spine','pelvis'))])&(np.abs(RESTB[:,2])<IP_W-1)
IP_BUM=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('root','pelvis','upperleg01','spine05'))])
def ip_lie(A):      # how far each part leans back when he lies on it: as he lies on the floor, turned up by the angle
    if 'down' not in _B: bridge_ends()
    return tuple(v-A for v in lying(_B['down'],_B['hddown'])[:5])
def ip_trunk(a):
    D=trunk_at(*a,.086); return D
def ip_put(D):      # sat into the crease: his seat on the seat, whatever of his back is nearest on the back pad
    P=fk(D,np.zeros(3)); X=quick(D,P,IP_TR); Y=quick(D,P,IP_BUM); b,n=ip_dir(IP_DEG); y=FL+IP_H-1.4-Y[:,1].min(); e=float((X@n).min()); c=ip_crease()@n-1.2
    return fk(D,P[IDX['root']]+np.array([(c-e-y*n[1])/n[0],y,0.]))
def ip_leg(D,P,s,f):      # one leg: f=(ankle x, from the middle, off the floor, toes out, heel up)
    sg=1. if s=='.R' else -1.; x,z,up,toe,pitch=f; su_plant(D,P,s,(x,FL+AY+up,sg*z),toe,pitch); return fk(D,P[IDX['root']])
def ip_feet(w=1.): return (IP_FX,IP_NZ+(IP_Z-IP_NZ)*w,0.,IP_NTOE+(IP_TOE-IP_NTOE)*w,0.)
def ip_body(a=None,feet=None,back=0.):      # back: his shoulder blades drawn together (1)
    k=('b',tuple(np.round(ip_lie(IP_DEG) if a is None else a,3)),IP_DEG,back)
    if k not in _IP: D=ip_trunk(ip_lie(IP_DEG) if a is None else a); ip_blades(D,back); _IP[k]=(D,ip_put(D))
    D,P=_IP[k]; D={n:m.copy() for n,m in D.items()}; P=P.copy(); f=ip_feet() if feet is None else feet; f=f if isinstance(f,dict) else {'.R':f,'.L':f}
    for s in('.R','.L'): P=ip_leg(D,P,s,f[s])
    D['ip']=np.array([IP_DEG,back]); return D,P
IP_BL,IP_OPEN=(-9.,13.),3.      # how far each collarbone points forward (-) before, and back once his blades are together, degrees; how much his chest lifts with it
def ip_blades(D,back):
    T0=D['spine01'].copy(); D['spine01']=rz(IP_OPEN*back)@T0
def ip_arm(D,P,s,d1,d2,back):      # the arm along these two directions (press.py's arm_set), the collarbone and blade where they belong
    sg=1. if s=='.R' else -1.; arm_set(D,P,s,d1,d2,.16); T=D['spine01'].copy(); q=ry(-sg*(IP_BL[0]+(IP_BL[1]-IP_BL[0])*back)); D['clavicle'+s]=T@q; D['shoulder01'+s]=T@q@T.T@D['shoulder01'+s]; return fk(D,P[IDX['root']])
def ip_ik(D,P,s,wr,pole,back):
    for _ in range(5): H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); P=ip_arm(D,P,s,unit(k-H),unit(wr-k),back)
    return P
def ip_shut(s):      # his hand shut on a handle, the fingers laid round it by sumo.py's su_shut: each bone's turn from the wrist, and the handle's middle and direction as the hand sees them
    if ('shut',s) not in _IP:
        G,c,a=closed(s); kn=HAND[s]['kn']; a=a*np.sign(a@kn); Q=aim(EYE3,a,np.array([0,0,1.])); G_={n:Q@m for n,m in G.items()}; G_['wrist']=Q; su_shut(s,G_); _IP['shut',s]=({n:Q.T@m for n,m in G_.items()},c,a)
    return _IP['shut',s]
def ip_hold(D,P,s,ax):      # shut on a handle that points along ax, thumb towards ax, the wrist as straight as that allows; gives the dumbbell too
    G,c,a=ip_shut(s); fw=unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]]); return ip_grip(D,P,s,basis(ax,fw)@basis(a,HAND[s]['hd']).T)
def ip_grip(D,P,s,W_):
    G,c,a=ip_shut(s)
    for n,m in G.items(): D[n+s]=W_@m
    settle(D,P,s); P=fk(D,P[IDX['root']]); return P,('db',P[IDX['wrist'+s]]+W_@c,W_@a,tuple(W_@basis(a,HAND[s]['hd'])@basis(np.array([-1.,0,0]),np.array([0,1.,0])).T@np.array([0,0,1.])))      # the dumbbell turns with his hand, flat sides and all
# ---- the press
IP_AB,IP_E=45.,-30.      # at the bottom: how far his upper arms are from his sides, and how far below the line of his chest (-), degrees
IP_LONG=1.4      # his arms look straight but are never locked: this much short of long_arm, cm
IP_ARC=(1.8,2.4)      # how the dumbbells come back over his shoulders as they rise, and in towards each other: 1 straight, more a rounder arc
IP_LEAD=.4      # how much his elbows lead towards his feet on the way up, so his forearms lean in less
def ip_way(T,s,ab,e):      # which way an upper arm points: from his side (degrees), and out in front of his chest (+), as his ribs lie
    u=T@np.array([0,-1.,0]); f=T@np.array([1.,0,0]); z=np.array([0,0,1. if s=='.R' else -1.]); a,b=np.radians(ab),np.radians(e); return unit(np.cos(b)*(np.cos(a)*u+np.sin(a)*z)+np.sin(b)*f)
def ip_ends(back,ab,e):      # the wrist's two places from the shoulder joint, for the right arm: at the bottom the forearm is upright, at the top the hand is over the shoulder
    k=('ends',back,ab,e,IP_DEG)
    if k not in _IP:
        D,P=ip_body(back=back); s='.R'; up=np.array([0,1.,0]); P=ip_arm(D,P,s,ip_way(ip_flat(D),s,ab,e),up,back); lo=P[IDX['wrist'+s]].copy(); H=P[IDX['upperarm01'+s]]; k_=P[IDX['lowerarm01'+s]]-H
        L=long_arm(P,s)-IP_LONG; hi=H+np.array([0,L,1.2])
        for _ in range(6): P=ip_ik(D,P,s,hi,k_,back); H=P[IDX['upperarm01'+s]]; hi=H+np.array([0,L,1.2])
        _IP[k]=(lo,hi,k_)
    return _IP[k]
ip_flat=lambda D:rz(-IP_DEG+90.)      # his chest's own frame, lying on the pad
def ip_at(u,ab=None,e=None,back=1.,feet=None,ax=None):      # at his chest (0), pressed up over his shoulders (1)
    ab,e=IP_AB if ab is None else ab,IP_E if e is None else e; D,P=ip_body(back=back,feet=feet); lo,hi,k=ip_ends(back,ab,e); pr=[]
    v=max(0.,u); w=lo+(hi-lo)*np.array([v**IP_ARC[0],u,v**IP_ARC[1]]); k=k+np.array([1.,-.3,0])*np.linalg.norm(k)*IP_LEAD*np.sin(np.pi*min(v,.5))
    for s,m in(('.R',np.ones(3)),('.L',np.array([1,1,-1.]))): P=ip_ik(D,P,s,w*m,k*m,back); P,db=ip_hold(D,P,s,np.array([-1.,0,0]) if ax is None else np.array(ax)*m); pr.append(db)
    return D,P,pr+[('ipbench',IP_DEG)]
_ip_df=deform
def deform(D,P):      # his fingers' skin swept along their own middle lines (sumo.py); lying on the pads, what would sink into them is pressed flat
    X=_ip_df(D,P)
    if 'ip' not in D: return X
    X=su_fingers(D,P,X); b,n=ip_dir(float(D['ip'][0])); q=X-ip_crease(); s,d=q@b,q@n; soft=~HANDSB
    m=soft&(np.abs(X[:,2])<IP_W)&(s>IP_BACK[0]-1)&(s<IP_BACK[1])&(d<-IP_GIVE)&(d>-9); X=X+(np.where(m,-IP_GIVE-d,0.)[:,None])*n
    q=X-ip_crease(); m=soft&(np.abs(X[:,2])<IP_W)&(q[:,0]>-3)&(q[:,0]<IP_SEAT[1])&(q[:,1]<-IP_GIVE)&(q[:,1]>-9)&(q@n>-IP_GIVE-.1); X[:,1]+=np.where(m,-IP_GIVE-q[:,1],0.); return X
HANDSB=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('wrist','meta','finger','foot','lowerleg','lowerarm'))])
# ---- how he gets there
IP_KNEE=30.      # where the dumbbells stand on his thighs: this far from the hip joint, cm
IP_KICK=(33.,-7.,24.)      # his knees come up as he lies back: how far his feet leave the floor, how much nearer they come, how far his toes hang, degrees
IP_PALM=52.      # how far his elbows are from his sides while his palms still face his feet, degrees
IP_THIGH=np.isin(np.argmax(WB,1),[IDX[b+'.R'] for b in('upperleg01','upperleg02','lowerleg01')])
def ip_ontop(D,P,s):      # the middle of a dumbbell stood on his thigh, and which way it stands
    H,k=P[IDX['upperleg01'+s]],P[IDX['lowerleg01'+s]]; t=unit(k-H); n=unit(np.array([0,1.,0])-t[1]*t); X=quick(D,P,IP_THIGH if s=='.R' else np.isin(np.argmax(WB,1),[IDX[b+'.L'] for b in('upperleg01','upperleg02','lowerleg01')])); q=X-H; m=(np.abs(q@t-IP_KNEE)<DB)&(np.abs(q@np.cross(t,n))<DB); return H+t*IP_KNEE+n*(float((q[m]@n).max())+L_DB/2-.25),n
def ip_carry(D,P,s,at,W_,pole,back):      # the arm to a hand held like W_ round a handle whose middle is at a place
    P=ip_ik(D,P,s,at-W_@ip_shut(s)[1],pole,back); return ip_grip(D,P,s,W_)
IP_SITPOLE=(-.75,-1.,.30)
def ip_sit(u):      # sat up, a dumbbell upright on each knee (0); lying back while his knees help them up; at his chest, palms facing his feet, his feet down again (1)
    end=ip_lie(IP_DEG); a=[p+(q-p)*ip_ez((u-w)/(1-w-v)) for p,q,(w,v) in zip(IP_SAT,end,IP_WAIT)]; up=np.sin(np.pi*min(1.,max(0.,(u-.08)/.84)))**2; f=ip_feet(0.); f=(f[0]+IP_KICK[1]*up,f[1],IP_KICK[0]*up,f[3],IP_KICK[2]*up); D,P=ip_body(a,f); g=ip_ez((u-.50)/.46); pr=[]
    P=P-np.array([0,1.5*up,0])      # his knees coming up would lift the skin of his seat off the pad: he stays down on it
    for s in('.R','.L'): P=ip_leg(D,P,s,f)
    if 'palm' not in _IP: _IP['palm']=ip_turn(0.)
    D1,P1,pr1=_IP['palm']
    for i,(s,sg) in enumerate((('.R',1.),('.L',-1.))):
        c0,n=ip_ontop(D,P,s); H=P[IDX['upperarm01'+s]]; pole=np.array(IP_SITPOLE)*[1,1,sg]; G,c,a_=ip_shut(s); fw=np.array([1.,-.2,-.1*sg])
        for _ in range(4): W0=basis(n,fw)@basis(a_,HAND[s]['hd']).T; P=ip_ik(D,P,s,c0-W0@c,pole,0.); fw=unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]])
        W1=D1['wrist'+s]; W_=slerp(W0,W1,g); at=c0+(pr1[i][1]-c0)*g+np.sin(np.pi*g)*np.array([2.,6.,3.*sg]); p1=P1[IDX['lowerarm01'+s]]-P1[IDX['upperarm01'+s]]; P,db=ip_carry(D,P,s,at,W_,(1-g)*unit(pole)+g*unit(p1),0.); pr.append(db)
    return D,P,pr+[('ipbench',IP_DEG)]
def ip_turn(u):      # at his chest: palms facing his feet (0), turned to face each other (1)
    t=np.radians(90*u); return ip_at(0.,ab=IP_PALM+(IP_AB-IP_PALM)*u,back=0.,feet=ip_feet(0.),ax=(-np.sin(t),0,-np.cos(t)))
def ip_step(u):      # his feet set down wider, one and then the other
    f={}
    for s,w in(('.R',.04),('.L',.52)): g=ip_ez((u-w)/.44); x=ip_feet(g); f[s]=(x[0],x[1],3.5*np.sin(np.pi*g),x[3],10.*np.sin(np.pi*g))
    return ip_at(0.,back=0.,feet=f)
def ip_squeeze(u): return ip_at(0.,back=round(float(u),4))      # his shoulder blades drawn together and down into the bench
IP_FLARE=82.      # elbows out wide, the thing not to do, degrees
def ip_flare(u): return ip_at(0.,ab=IP_AB+(IP_FLARE-IP_AB)*u)
IP_BOUNCE=((0.,1.),(.16,-.07),(.31,.45),(.45,-.07),(.60,.45),(.74,-.07),(1.,1.))      # when, and how high the dumbbells are: dropped, and thrown up off the bottom each time
def ip_bounced(u):      # lesson.py eases every part in and out, so that is undone here: a bounce turns sharply at the bottom and slows at the top
    x=.5-np.sin(np.arcsin(1-2*min(1.,max(0.,u)))/3)
    for (a,p),(b,q) in zip(IP_BOUNCE,IP_BOUNCE[1:]):
        if x<=b: t=(x-a)/(b-a); return ip_at(p+(q-p)*(t*t if q<p else 1-(1-t)**2))
def ip_spots(D,P):      # places the marks need: his shoulders, elbows, hands and feet; the line of each side; the dumbbells; the bench's angle, drawn in the plane of its near edge, under the back pad; his shoulder blades; the muscles
    A=float(D['ip'][0]); b,n=ip_dir(A); X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; r={}; z=np.array([0,0,IP_W+.5]); V=ip_crease()-n*IP_T+b*IP_BACK[0]+z; at=lambda g,R:V+R*np.array([-np.cos(np.radians(g)),np.sin(np.radians(g)),0.])
    for i in range(9): r[f'ipa{i}']=at(A*i/8,40.)
    r.update({'ipv':V,'iph':at(0.,60.),'ipp':at(A,60.),'ipt':at(A/2,52.),'ipt2':at(A/2,25.)})
    T=ip_flat(D)
    for s,m,sg in(('.R','R',1.),('.L','L',-1.)):
        S_,E_,W_,F_=(P[IDX[q+s]] for q in('upperarm01','lowerarm01','wrist','foot')); a_,e_=(HEADS[IDX[q+s]] for q in('upperarm01','lowerarm01')); w=PROPS['w' if m=='R' else 'w2']
        r.update({'sho'+m:S_,'elb'+m:E_,'wri'+m:W_,'hand'+m:P[IDX['finger3-1'+s]],'side'+m:S_-T[:,1]*38.,'ank'+m:F_,'sole'+m:np.array([F_[0]+8.,FL,F_[2]]),'toe'+m:np.array([F_[0]+20.,FL,F_[2]+sg*6.]),'out'+m:np.array([F_[0]+33.,FL,sg*26.]),'inn'+m:np.array([F_[0]-6.,FL,sg*26.]),'w'+m:np.array(w),'delt'+m:near(a_+np.array([7.,-1.,sg*2.])),'upper'+m:near(np.array([a_[0]+10.,a_[1]-2.5,sg*10.])),'chest'+m:near(np.array([a_[0]+12.,a_[1]-9.,sg*9.]))})
    c=ours(np.array([v.co[:] for v in next(o for o in OBJ if o.name=='right scapula').data.vertices])).mean(0); r.update({'bladeR':c,'bladeL':c*[1,1,-1.]}); return r
MOVES.update(ippress=ip_at,ipsit=ip_sit,ipturn=ip_turn,ipstep=ip_step,ipsqueeze=ip_squeeze,ipflare=ip_flare,ipbounce=ip_bounced)
