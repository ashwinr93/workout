# bandrow.py: the band seated row. Read at the end of moves.py, after hip.py (his seat on the mat), bandpulldown.py (the band, the shut hand round it, the elbow's point) and wallslide.py (his shoulder blades under the skin). Every name of its own starts with br.
# He sits facing +x, his hip joints over x=0, his legs out in front. The band's middle lies across the arches of both feet, and each half runs from the outer edge of a foot to a fist.
BR_MAT=('mat',-46,116,40)
BR_TALL=(3.,1.,0.,6.,0.)      # how far his pelvis, lower back, chest, neck and head lean back, sat tall, degrees
BR_FEET=8.      # each ankle from the middle, cm
BR_KNEE=(32.,82.)      # how far the knees are bent: legs out, softly; and drawn in to reach his feet, degrees
BR_ARCH=7.4      # the middle of the arch, from the ankle joint along the foot, cm: his heel's end is at -6, the ball of the foot at 14
BR_OFF=.52      # the middle of the band from the skin of his soles, cm
BR_REST=36.      # how much of it lies between the middle of his soles and each fist when it is slack, cm: held any nearer and it would sag
BR_LONG=112.      # all of the band, from end to end, slack, cm
_BR={}
br_e=lambda x,a=0.,b=1.:(lambda x:x*x*(3-2*x))(min(1.,max(0.,(x-a)/(b-a))))
br_mix=lambda a,b,t:np.asarray(a,float)+(np.asarray(b,float)-np.asarray(a,float))*t
# ---- his body: sat on the mat, his legs in front of him
def br_foot(s,pitch): t=hn_y(3. if s=='.R' else -3.); return about(np.cross(t,np.array([0,1.,0])),pitch)@hn_foot(s,3. if s=='.R' else -3.,0.)      # pitch: how far the toes are up from flat, degrees
def br_leg(D,P,s,knee):      # one leg: the heel on the mat, the knee bent this far, the foot square to the shin
    sg=1. if s=='.R' else -1.; H=P[IDX['upperleg01'+s]]; l1,l2=SEG[s],SEG2[s]; k_=np.radians(knee); L=np.sqrt(l1*l1+l2*l2+2*l1*l2*np.cos(k_)); V=hn_sole(s)[0]; pitch=80.; Hv=H; y=np.array([0,1.,0])
    for i in range(8):
        F=br_foot(s,pitch); A=np.array([0,FL-HN_GIVE-(V@F.T)[:,1].min(),sg*BR_FEET]); d=A-Hv; A[0]=Hv[0]+np.sqrt(max(1.,L*L-d[1]**2-d[2]**2)); n=unit(A-Hv); c=(l1*l1+L*L-l2*l2)/(2*l1*L); m=unit(about(n,3.*sg)@unit(y-(y@n)*n)); k=Hv+l1*c*n+l1*np.sqrt(max(0,1-c*c))*m; q=k-A; pitch=90-float(np.degrees(np.arctan2(q[1],-q[0])))
        X=lambda y_:unit(m-(m@y_)*y_); y1,y2=unit(Hv-k),unit(k-A); f1,f2=(hn_frame(X(v),v) for v in(y1,y2)); fe,ti=f1@A0['fem'+s],f2@A0['tib'+s]; e=unit(head('lowerleg01'+s)-head('upperleg01'+s)); R=D['pelvis'+s]; sw=aim(R,R@e,fe@e)
        D['upperleg01'+s]=slerp(sw,fe,.5); D['upperleg02'+s]=fe; D['lowerleg01'+s]=D['lowerleg02'+s]=ti; D['foot'+s]=F; Hv=Hv-(A-fk(D,P[IDX['root']])[IDX['foot'+s]])
    return fk(D,P[IDX['root']])
def br_body(lean=BR_TALL,knee=BR_KNEE[0]):      # sat, his trunk leaning so, both knees bent so
    D,P=hn_body(0.,lean=tuple(lean)); D['br']=np.zeros(1)
    for s in('.R','.L'): P=br_leg(D,P,s,knee)
    return D,P
# ---- the band round his feet
def br_soles(D,P):      # the skin of both feet at the arch, as wide as the band; and three directions: straight out of the soles, across, up along the feet
    W_=[]; e1=np.zeros(3)
    for s in('.R','.L'): V=hn_sole(s)[0]; l=V@hn_y(17.5 if s=='.R' else -17.5); F=D['foot'+s]; W_.append(V[np.abs(l-BR_ARCH)<BP_WIDE*.52]@F.T+P[IDX['foot'+s]]); e1+=F@np.array([0,-1.,0])
    e1=unit(e1*[1,1,0]); e2=np.array([0,0,1.]); return np.concatenate(W_),e1,e2,np.cross(e2,e1)
def br_round(D,P,ends,over=False):      # the line of a taut band from his right fist round his soles to the left one (straight across if the fists are ahead of his feet, or if it is still over them): points on the soles, the way up along the feet there, and how far each fist is past the soles
    W_,e1,e2,e3=br_soles(D,P); h=float((W_@e3).mean()); q=np.stack([W_@e2,W_@e1],1); r=BR_OFF; a=np.linspace(0,2*np.pi,12,endpoint=False); q=(q[:,None]+r*np.stack([np.cos(a),np.sin(a)],1)[None]).reshape(-1,2); f=[np.array([e@e2,e@e1]) for e in ends]; q=q[(q[:,0]<f[0][0]-.05)&(q[:,0]>f[1][0]+.05)&(not over)]; pts=sorted([tuple(f[1])]+[tuple(x) for x in q]+[tuple(f[0])]); up=[]
    for p in pts:      # the outer side of the outline
        while len(up)>1 and (up[-1][0]-up[-2][0])*(p[1]-up[-2][1])-(up[-1][1]-up[-2][1])*(p[0]-up[-2][0])>=0: up.pop()
        up.append(p)
    return [e2*b+e1*a_+e3*h for b,a_ in up[1:-1]][::-1],e3
def br_tail(low,a,n):      # an end hanging out below a fist, laid along the mat if it is long enough to reach it
    dn=np.array([0,-1.,0]); q=unit(-a*.8+dn); p=low+q*3.; out=[low,p]; n-=3.; fall=max(0.,p[1]-FL-1.5); d=unit(q*.3*[1,1,1]+dn); m=min(n,fall/max(.2,-d[1])); out.append(p+d*m)
    if n-m>1.: out.append(out[-1]+unit(np.array([-.75,0,.55*np.sign(low[2])]))*(n-m))
    return out[1:]
def br_held(D,P,hands,rest=None,tail=None,shut=1.,over=False,on=None,side=None,wide=9.):      # wide: how far out of a fist the band has its full width again. on: what it runs round instead of his feet (points, and which way its width points there); side: which way its width points in each fist and below it. hands: for each fist (its middle, which way its thumb end points), right first. rest: how much lies slack from the middle of his soles to a fist; left out, it is only just taut. Gives the band; what the checks need is in _BP['now']
    E_=[c+a*BP_KNUCK for c,a in hands]; on,e3=on or br_round(D,P,E_,over); q=[E_[0],*on,E_[1]]; far=sum(np.linalg.norm(a-b) for a,b in zip(q,q[1:]))/2; tail=BR_LONG/2-2*BP_KNUCK-min(far,rest or far) if tail is None else tail; path=[]
    for k,(c,a) in enumerate(hands): low=c-a*BP_KNUCK*.95; t=br_tail(low,a,tail); p=bp_corner([*t[::-1],low,E_[k],on[0 if k==0 else -1] if on else (E_[0]+E_[1])/2],2.2); path.append((p,low,E_[k]))
    A,B=path[0][0],path[1][0][::-1]; mid=np.array(on) if on else np.zeros((0,3)); C=bp_even(np.concatenate([A[:-1],mid,B[1:]]) if len(mid) else np.concatenate([A[:-1],B]),.4)
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; at=lambda p:l[np.linalg.norm(C-p,axis=1).argmin()]; aR0,aR1,aL1,aL0=at(path[0][1]),at(E_[0]),at(E_[1]),at(path[1][1]); free=(aL1-aR1)/2; lam=max(1.,free/rest) if rest else 1.; st=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); g=1/np.sqrt(lam)
    fist=np.maximum(st((l-aR0+4.5)/4.)*(1-st((l-aR1-.3)/wide)),st((aL0+4.5-l)/4.)*(1-st((aL1-.3-l)/wide)))*shut; go=np.where((l>(aR0+aR1)/2)&(l<(aL0+aL1)/2),g,1.); w=(1-fist)*BP_WIDE*go+fist*BP_FIST[0]; t=np.maximum((1-fist)*BP_THICK*go+fist*BP_FIST[1],BP_THICK*g)
    _BP['now']=dict(C=C,w=np.maximum(w,t),stretch=[lam,lam],wide=float(BP_WIDE*g),free=float(free),sole=mid,ends=E_,up=e3,on=len(on)); return bp_band(C,w,t,br_flat(C,l,aR1,aL1,e3,side))
def br_flat(C,l,a,b,e3,side=None):      # which way the band's width points: up along his feet between the fists, and out to the side where an end hangs
    T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; st=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); k=st((l-a+2.)/6.)*st((b+2.-l)/6.); out=np.array([.75,0,0]) if side is None else np.where((l<(a+b)/2)[:,None],side[0],side[1]); return k[:,None]*e3+(1-k)[:,None]*out
# ---- his arms
BR_BEND=40.      # the elbow joint, arms straight but soft, degrees (what looks straight is 32 to 37)
BR_DOWN=31.      # how far below level his straight arms point: along the band, to his feet, degrees
BR_LOW=((-36.,13.),(-3.,3.))      # pulled in: how far his upper arm points behind hanging (-) and out to the side; how far below level his forearm points (up to his ribs: -) and how far in, degrees
BR_WZ=21.6      # each wrist from the middle with his arms straight, cm
BR_BLADE=((-12.,1.),(17.,-6.))      # his collarbones: how far back round his ribs and up, arms straight and pulled in, degrees
BR_GIRD=(.24,.16)
BR_COCK=(34.,26.)      # how far his fists lean to the band, degrees
def br_ends():      # where the wrist is from the shoulder joint, arms straight and pulled in, and which way the elbow lies: worked out once, for the right arm
    if 'ends' not in _BR:
        S0,E0,W0=(HEADS[IDX[b+'.R']] for b in('upperarm01','lowerarm01','wrist')); l1,l2=np.linalg.norm(E0-S0),np.linalg.norm(W0-E0); r=np.sqrt(l1*l1+l2*l2+2*l1*l2*np.cos(np.radians(BR_BEND))); d=np.radians(BR_DOWN); a0=r*np.array([np.cos(d),-np.sin(d),0.])
        (a,o),(dn,i)=np.radians(BR_LOW); d1=np.array([np.sin(a)*np.cos(o),-np.cos(a)*np.cos(o),np.sin(o)]); d2=np.array([np.cos(dn)*np.cos(i),-np.sin(dn),-np.sin(i)*np.cos(dn)]); w=d1*l1+d2*l2; n=unit(w); m=d1*l1-w/2; _BR['ends']=(a0,w,unit(m-(m@n)*n))
    return _BR['ends']
def br_set(D,P,s,wr,pole,W_,bk,up,gird,g=1.):      # one arm: the wrist at a place, the hand turned so and shut (g) round the band; gives the fist's middle and which way its thumb end points
    for _ in range(10): H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); P=arm_set(D,P,s,unit(k-H),unit(wr-k),gird); P=yt_girdle(D,P,s,bk,up)
    for n,q in tr_hand(s,g).items(): D[n+s]=W_@q
    settle(D,P,s); P=fk(D,P[IDX['root']]); G_,m,a=ip_shut(s); return P,(P[IDX['wrist'+s]]+W_@m,W_@a)
def br_arms(D,P,u,to=None):      # u: arms straight (0), hands at his lower ribs (1)
    a0,a1,m1=br_ends(); h=[]; bk,up=bp_mix(BR_BLADE,u); T=D['spine01']
    for s,sg in(('.R',1.),('.L',-1.)):
        m=np.array([1,1,sg]); pole=unit(br_mix(unit(np.array([-.25,-1.,.30])),m1,br_e(u,0.,.8)))*m
        for _ in range(12):
            S_=P[IDX['upperarm01'+s]]; w0=S_+a0*m; w0[2]=sg*BR_WZ; w1=S_+a1*m; wr=br_mix(w0,w1,u); H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); P=arm_set(D,P,s,unit(k-H),unit(wr-k),float(bp_mix(BR_GIRD,u))); P=yt_girdle(D,P,s,float(bk),float(up))
        P,c=bp_grip(D,P,s,float(bp_mix(BR_COCK,u))); h.append(c)
    return P,h
def br_kit(D,P,h,rest=BR_REST,over=False): return [br_held(D,P,h,rest,over=over),BR_MAT]
def brrow(u): D,P=br_body(); P,h=br_arms(D,P,u); D['br']=np.array([u]); return D,P,br_kit(D,P,h)      # the rep: arms straight, the band slightly tight (0), hands at his lower ribs (1)
# ---- the thing not to do: his back rounds and his chest drops
BR_SLUMP=(33.,19.,-45.,-56.,-46.)      # how far his pelvis tips back, and which way his lower back, chest, neck and head go from upright, degrees
def brround(u):      # sat tall (0), slumped into a round back (1), his hands staying where they are
    D,P=br_body(); D2=dict(D); P2,h2=br_arms(D2,P,0.)
    if u<=0: return D2,P2,br_kit(D2,P2,h2)
    k=br_e(u); D,P=br_body(lean=np.array(BR_TALL)+np.array(BR_SLUMP)*k); h=[]
    for i,(s,sg) in enumerate((('.R',1.),('.L',-1.))):
        W_=rz(16.*k)@D2['wrist'+s]@ip_shut(s)[0]['wrist'].T; S_,E_=P2[IDX['upperarm01'+s]],P2[IDX['lowerarm01'+s]]; e=unit(P2[IDX['wrist'+s]]-S_); p1=E_-S_; p1=unit(p1-(p1@e)*e); P,q=br_set(D,P,s,h2[i][0]-W_@ip_shut(s)[1],unit(br_mix(p1,unit(np.array([-.8,-.3,.45*sg])),.8*k)),W_,-12.,1.+3.*k,BR_GIRD[0]); h.append(q)
    return D,P,br_kit(D,P,h)
# ---- before the rep
BR_LAP=(np.array([28.,30.,15.]),np.array([.32,.05,-.95]),np.array([.80,.55,.2]))      # the band held between his hands over his lap: his right fist's middle from between his hip joints, which way its thumb end and its knuckles point
BR_LOOK=np.array([31.,37.,15.])      # and where they are while he looks it over, his knees drawn up
def br_turn(s,a,hd): sg=1. if s=='.R' else -1.; m=np.array([1,1,sg]); G_,c,x=ip_shut(s); return basis(unit(a)*m,unit(hd)*m)@basis(x,HAND[s]['hd']).T
def br_hands(D,P,c,a,hd,pole=(-.3,-1.,.35),gird=.22,bk=0.,up=0.):      # both fists, given for the right one: its middle (across: from the middle), its thumb end's way, its knuckles' way
    h=[]
    for s,sg in(('.R',1.),('.L',-1.)): m=np.array([1,1,sg]); W_=br_turn(s,np.asarray(a,float),np.asarray(hd,float)); P,f=br_set(D,P,s,np.asarray(c)*m-W_@ip_shut(s)[1],np.array(pole)*m,W_,bk,up,gird); h.append(f)
    return P,h
def br_bow(D,k,q=(4.,9.,14.,19.)):      # he looks down at his hands
    for n,a in zip(('neck01','neck02','neck03','head'),q): D[n]=rz(-a*k)@D[n]
    return D
BR_O=np.array([0,FL+HN_SEAT,0.])
def brnick(u):      # sat with his knees drawn up, the band drawn out between his hands
    D,P=br_body(knee=BR_KNEE[1]); D=br_bow(D,1.); P=fk(D,P[IDX['root']]); P,h=br_hands(D,P,BR_O+BR_LOOK+np.array([0,0,8.*br_e(u)]),*BR_LAP[1:]); return D,P,br_kit(D,P,h,19.,True)
def brsit(u):      # his knees drawn up (0), his legs out in front of him (1), the band in his hands
    k=br_e(u); D,P=br_body(knee=br_mix(BR_KNEE[1],BR_KNEE[0],k)); D=br_bow(D,1-k); P=fk(D,P[IDX['root']]); P,h=br_hands(D,P,BR_O+br_mix(BR_LOOK,BR_LAP[0],br_e(u,.15)),*BR_LAP[1:]); return D,P,br_kit(D,P,h,BR_REST,True)
BR_LEAN=(-27.,-38.,-41.,-26.,-18.)      # leaned forward to reach his feet, each part from upright, degrees
BR_NEAR=78.      # his knees then
BR_WAY=((.40,(1.,17.5,22.)),(.58,(5.,4.,22.)),(.70,(3.5,.5,22.)))      # the way of his right fist there: when, and where from the middle of his soles: out past them, up along the feet, from the middle
BR_BACK=(63.,16.,19.5)      # and where it ends, beside his shins, from between his hip joints
BR_DIP=np.array([.85,-.45,.1])      # which way his right hand's knuckles point as it goes down past his toes
def br_first():      # how his right hand is turned in the rep, arms straight: its thumb end's way and its knuckles'
    if 'first' not in _BR: D,P=br_body(); P,h=br_arms(D,P,0.); _BR['first']=(h[0][1],D['wrist.R']@HAND['.R']['hd'])
    return _BR['first']
br_pole=lambda g:br_mix((-.3,-1.,.35),(-.9,-.3,.38),g)      # which way his elbow lies as he reaches (0) and draws the band back (1)
def br_reach(D,P,u):
    _,e1,_,e3=br_soles(D,P); o=br_soles(D,P)[0].mean(0)*[1,1,0]; at=lambda q:o+e1*q[0]+e3*q[1]+np.array([0,0,q[2]]); T=np.array([0.]+[t for t,_ in BR_WAY]+[1.]); K_=np.stack([BR_O+BR_LAP[0]]+[at(q) for _,q in BR_WAY]+[BR_O+np.array(BR_BACK)])
    d=np.zeros_like(K_)      # through the places without stopping
    for i in range(1,len(T)-1): a,b=(K_[i]-K_[i-1])/(T[i]-T[i-1]),(K_[i+1]-K_[i])/(T[i+1]-T[i]); d[i]=np.where(a*b>0,2*a*b/np.where(a+b==0,1,a+b),0)
    i=min(len(T)-2,int(np.searchsorted(T,u,'right'))-1); h=T[i+1]-T[i]; x=(u-T[i])/h; c=(2*x**3-3*x*x+1)*K_[i]+(x**3-2*x*x+x)*h*d[i]+(3*x*x-2*x**3)*K_[i+1]+(x**3-x*x)*h*d[i+1]; g=br_e(u,.62,1.); return c,unit(br_mix(unit(BR_LAP[1]),rz(20.)@br_first()[0],g)),unit(br_mix(br_mix(unit(BR_LAP[2]),unit(BR_DIP),br_e(u,.08,.5)),rz(20.)@br_first()[1],g))
def brhook(u):      # from his lap (0) he draws his knees up a little and leans in, takes the band over his toes and down past them, and back on to his arches (1)
    k=br_e(u,0.,.42); D,P=br_body(lean=np.array(BR_TALL)+np.array(BR_LEAN)*k,knee=br_mix(BR_KNEE[0],BR_NEAR,k)); P,h=br_hands(D,P,*br_reach(D,P,u),pole=br_pole(br_e(u,.62,1.)),bk=-12.*k,up=1.*k); return D,P,br_kit(D,P,h,BR_REST,u<.6)
def brtake(u):      # and comes back up, his legs out again, the band running out through his hands until he has an end in each, slightly tight (1)
    k=br_e(u); D,P=br_body(lean=np.array(BR_TALL)+np.array(BR_LEAN)*(1-k),knee=br_mix(BR_NEAR,BR_KNEE[0],k)); D2=dict(D); P2,h2=br_arms(D2,P,0.)
    if u>=1: return D2,P2,br_kit(D2,P2,h2)
    g=br_e(u); c,a,hd=br_reach(D,P,1.); h=[]
    for i,(s,sg) in enumerate((('.R',1.),('.L',-1.))):
        m=np.array([1,1,sg]); W_=slerp(br_turn(s,a,hd),D2['wrist'+s]@ip_shut(s)[0]['wrist'].T,g); S_,E_=P2[IDX['upperarm01'+s]],P2[IDX['lowerarm01'+s]]; e=unit(P2[IDX['wrist'+s]]-S_); p1=E_-S_; p1=unit(p1-(p1@e)*e); f=br_mix(c*m,h2[i][0],g); P,q=br_set(D,P,s,f-W_@ip_shut(s)[1],unit(br_mix(unit(br_pole(1.)*m),p1,g)),W_,-12.,1.,float(br_mix(.22,BR_GIRD[0],g))); h.append(q)
    return D,P,br_kit(D,P,h)
MOVES.update(brrow=brrow,brround=brround,brnick=brnick,brsit=brsit,brhook=brhook,brtake=brtake)
_br_df=deform
def deform(D,P):      # sat: the seat round its hip joints, flesh flat on the mat (hip.py's); whole fingers, his shoulder blades under the skin, the point of a bent elbow
    X=_br_df(D,P)
    if 'br' not in D: return X
    X=su_fingers(D,P,su_hips(D,P,X)); X=ws_blades(D,P,X)
    for s in('.R','.L'):
        H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); u,f=unit(E_-H),unit(A-E_); k=br_e(float(np.degrees(np.arccos(np.clip(u@f,-1,1)))),60,120)
        if k: t=unit(.55*u-f); v=X-E_; g=v@t; m=np.exp(-(np.linalg.norm(v-g[:,None]*t,axis=1)/TR_TIPS[1])**2)*np.clip(g/2,0,1)*(np.linalg.norm(v,axis=1)<14); X=X+(TR_TIPS[0]*k*m)[:,None]*t
    return np.stack([X[:,0],np.maximum(X[:,1],FL+.12),X[:,2]],1)
def br_spots(D,P):      # places the marks need: each fist, elbow, shoulder and knee; on the skin of his back the middle of the upper back and of the lats on each side, the inner edge of each shoulder blade and the spine between them; his ear, the back of his seat, his waist and between his shoulders; the arches; the ends of the band he checks; his lower ribs
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; H=HEADS; i=_BP.get('now',{}); r={}
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)): a=H[IDX['upperarm01'+s]]; r.update({'brh'+n:P[IDX['wrist'+s]]+D['wrist'+s]@ip_shut(s)[1],'bre'+n:P[IDX['lowerarm01'+s]],'brs'+n:P[IDX['upperarm01'+s]],'brk'+n:P[IDX['lowerleg01'+s]],'brf'+n:P[IDX['foot'+s]],'brlat'+n:near(np.array([a[0]-7.,a[1]-17.,sg*15.])),'brup'+n:near(np.array([-12.,52.,sg*6.])),'brblade'+n:near(np.array([-11.,51.,sg*8.])),'brspine'+n:near(np.array([-11.,46.,sg*2.5]))})
    for n,m in enumerate(i.get('ends',())): r[f'brn{n}']=m
    if len(i.get('sole',())): q=i['sole']; r.update(bra0=q[0],bra1=q[len(q)//2],bra2=q[-1])
    r.update({'brear':P[IDX['head']]+D['head']@np.array([0,5.,8.]),'brseat':near(H[IDX['upperleg01.R']]+np.array([-13.,-4.,0.])),'brmid':(P[IDX['upperleg01.R']]+P[IDX['upperleg01.L']])/2,'brwaist':near(H[IDX['spine04']]+np.array([-12.,2.,1.])),'brtop':near(H[IDX['spine01']]+np.array([-14.,4.,1.])),'brrib':P[IDX['spine04']]+D['spine04']@np.array([12.,4.,9.])}); return r
BR_ALL=('brrow','brround','brnick','brsit','brhook','brtake')
