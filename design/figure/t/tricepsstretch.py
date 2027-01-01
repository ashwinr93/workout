# tricepsstretch.py: the overhead triceps stretch, a hold with two sides. Read at the end of moves.py, after arms.py (ac_body), cross.py (xb_near, xb_seg), ytw.py (yt_frame, yt_turn, yt_girdle) and sumo.py (the hanging arms). Every name of its own starts with tcs.
# He faces +x, stood tall. His right arm reaches up, folds, and its hand lies down his upper back; his left hand comes up and over behind his head and holds that arm just below the point of the elbow.
# What is fixed is where the two hands lie: each is fitted once (tcs_fit). The elbow is then found from the hand on the back, and how far it is drawn toward his head (TCS_LEAN).
TCS_WR=(-10.,62.,2.)      # the wrist of the hand on his back, stretched: about here before it is laid on, cm
TCS_HAND=(.1,-1.,.12)      # and which way that hand points
TCS_ROLLS=range(5,16,5)      # how far it may be turned about its own length to lie flat, degrees
TCS_SLIDE=4.      # how much higher it lies before the pull, cm
TCS_TIP=.05      # and how far it tips back behind his ear
TCS_LEAN=(20.,5.)      # which way the elbow points, degrees from straight up: out from his head as it is taken hold of, in toward it once pulled
TCS_GIRD=.5; TCS_UP=(13.,12.)      # how much of the arm's movement the shoulder blade follows; the collarbone of a raised arm: up, and back, degrees
TCS_UPL=(11.,14.)      # the same, the arm that holds
TCS_GRIP=dict(down=7.5,back=3.,tilt=16.,turn=12.)      # the hand that holds: its palm this far down the arm from the elbow joint and behind it, cm; its fingers point this far down from level, and this far forward from straight across, degrees
TCS_POLE=(-.35,.8,-.55)      # which way the holding arm's elbow goes
TCS_SHRUG=40.; TCS_BOTH=24.; TCS_RIDE=5.      # the mistake: how much further that collarbone goes up, degrees, and the other one, so that the wrist that holds isn't folded over, and how far the hand on his back is drawn up with it, cm
_TCS={}
tcs_e=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
tcs_ez=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1))
tcs_mix=lambda v,u:v[0]+(v[1]-v[0])*u
TCS_BONES=['wrist']+[f'metacarpal{i}' for i in range(1,5)]+[f'finger{i}-{k}' for i in range(1,6) for k in(1,2,3)]
def tcs_skin(D,P,pick):      # a part of his skin to lay a hand on
    X=deform(D,P); big=np.argmax(WB,1); m=pick(big); return BVHTree.FromPolygons([tuple(x) for x in X],[f for f in quadsB.tolist() if m[f].all()])
def tcs_bones(big,*b,s=''): return np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)])
def tcs_fit(s,T,at,hd0,pn0,roll,tip,m0,lim,thumb,shut=1.2,keep=.015,press=.15,fore=None,flat=0.,sweep=(-24,61),apart=99.):      # a hand laid on a piece of skin: turned about its own length (roll) and tipped (tip) until the palm's four long bones lie nearest, brought in along the palm until it touches, then all four fingers bent together and each a little more or less, then the thumb. Gives each bone's turn and the wrist's place
    H=HAND[s]; w=IDX['wrist'+s]; big=np.argmax(WB,1); ax=np.cross(H['hd'],H['pn']); Q={k:EYE3.copy() for k in KEEP}; hd0=unit(np.array(hd0,float)); pn0=unit(np.array(pn0,float)-(np.array(pn0,float)@hd0)*hd0); mc=[big==IDX[f'metacarpal{i}{s}'] for i in range(1,5)]; pal=np.any(mc,0); wide=np.cross(hd0,pn0)
    def put(W_):
        for m in TCS_BONES[:5]: Q[m+s]=W_
    def face(a,b):
        R=about(wide,b)@about(hd0,a); hd,pn=R@hd0,R@pn0; W_=basis(hd,pn)@basis(H['hd'],H['pn']).T; put(W_); Y=skin(Q,fk(Q,np.zeros(3)))-fk(Q,np.zeros(3))[w]+at-hd*H['len']*.72
        x=halve(0.,18.,13,lambda x:xb_near(T,Y[pal]-pn*(12.-x)).min()<-press); g=[np.sort(xb_near(T,Y[m]-pn*(12.-x)))[:6].mean() for m in mc]; return sum(np.abs(g))+.02*(abs(a)+abs(b))+(.05*max(0.,np.degrees(np.arccos(np.clip(hd@unit(np.array(fore,float)),-1,1)))-40.) if fore is not None else 0.),a,b,W_,hd,pn,at-hd*H['len']*.72-pn*(12.-x)
    c_,a,b,W_,hd,pn,wr=min((face(a,b) for a in roll for b in tip),key=lambda v:v[0]); put(W_); f=su_spread(s); tr=lambda x:min((about(H['pn'],x),about(H['pn'],-x)),key=lambda m:abs(np.degrees(np.arctan2((m@H['hd'])@ax,(m@H['hd'])@H['hd']))+x)); m0=np.array(m0,float); off={i:np.zeros(3) for i in range(2,6)}; B_={}
    def bend(i):
        B_[i]=np.maximum(m0+off[i],lim)
        for k,x in enumerate(np.cumsum(B_[i])): Q[f'finger{i}-{k+1}{s}']=W_@about(ax,x)@tr(shut*f[i])
    o=xb_flat(xb_flat(HEADS[IDX['finger2-1'+s]]-HEADS[IDX['finger5-1'+s]],H['hd']),H['pn']); jb=[HEADS[IDX[f'finger1-{k}'+s]] for k in(1,2,3)]; out,ins,tb=thumb
    def thumb_(ins):
        for k,m in((1,.5),(2,1.),(3,1.)): a_,p=np.radians(out*(1. if k==1 else .85)),np.radians(ins*m+(tb if k==3 else 0.)); v=unit(jb[min(k,2)]-jb[min(k,2)-1]); Q[f'finger1-{k}{s}']=W_@aim(EYE3,v,(H['hd']*np.cos(a_)+o*np.sin(a_))*np.cos(p)+H['pn']*np.sin(p))
    seg=xb_seg(s)
    def hand_(): P_=fk(Q,np.zeros(3)); return su_fingers(Q,P_,skin(Q,P_))-P_[w]+wr
    def tot():
        for i in off: bend(i)
        Y=hand_(); g={i:np.array([np.sort(xb_near(T,Y[v]))[:3].mean() for v in seg[i]]) for i in off}; return sum(np.abs(v).sum()+6*np.maximum(0,-.25-v).sum() for v in g.values())+keep*sum(np.abs(v).sum() for v in off.values())+flat*np.abs(m0).sum()+sum(np.maximum(0,np.abs(v)-apart).sum() for v in off.values()),g
    thumb_(ins); c=tot()
    for step in(16.,8.,8.,4.,4.,2.,2.):
        for who in([m0],[m0,*off.values()])[step<16]:
            for k in range(3):
                for e in(step,-step):
                    o_=who[k]; who[k]+=e; v=tot()
                    if v[0]<c[0]-1e-6: c=v
                    else: who[k]=o_
    c=tot(); th=tcs_bones(big,'finger1-2','finger1-3',s=s); best=None
    for y in range(*sweep,4):
        thumb_(y); g=xb_near(T,hand_()[th]).min(); v=abs(g)+4*max(0,-.2-g)+.01*abs(y-ins)
        if best is None or v<best[0]: best=(v,y,round(float(g),2))
    thumb_(best[1]); print('LOG tcs: hand',s,'turned',a,b,'off',round(c_,2),'fingers',{i:(B_[i].round().tolist(),c[1][i].round(1).tolist()) for i in off},'thumb',best[1:]); return {k:Q[k+s].copy() for k in TCS_BONES},wr
TCS_BY=(-.15,0.,.99)      # the shoulder blade follows the arm up by this way: out to the side, which keeps the round of the shoulder. Taken from the arm's own shortest turn it would flip, since straight up is as far from hanging as it gets
TCS_CUT=-90.; TCS_ROUND=(40.,165.)      # the arm's own turn in the shoulder is shared between its two halves; counted from here on, so it can't flip, degrees. Overhead the skin lies better with the first half turned the other way round: it goes over to that while the arm rises between these, degrees up from hanging
def tcs_set(D,P,s,F,bend,up,hand,rel=True):      # an arm by its upper arm's frame (the way it points, the way its elbow folds), how far it is bent, its collarbone (tcs_up), and its hand: each bone as the forearm sees it (rel) or as the room does
    H,E_,A=(HEADS[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); a,b=unit(E_-H),unit(A-E_); n=np.cross(a,b); d1=F[:,0]; d2,c2=yt_turn(F,bend); m=np.cross(d1,d2); R1,R2=frame_of(d1,m)@frame_of(a,n).T,frame_of(d2,m)@frame_of(b,n).T; T=D['spine01']; sg=1. if s=='.R' else -1.; n_=T@unit(np.cross(a,np.array(TCS_BY)*[1,1,sg])); t=float(np.degrees(np.arccos(np.clip((T@a)@d1,-1,1)))); S_=about(n_,up[2]*t)@T; sw=aim(S_,S_@a,d1)
    D['clavicle'+s]=T.copy(); D['shoulder01'+s]=S_; q=sw.T@R1; x=T@a; v=sw.T@d1; ro=float(np.degrees(np.arctan2(np.array([q[2,1]-q[1,2],q[0,2]-q[2,0],q[1,0]-q[0,1]])@v,np.trace(q)-1)))*sg; ro=(ro-TCS_CUT)%360+TCS_CUT; ro=ro*.5-180*tcs_e((t-TCS_ROUND[0])/(TCS_ROUND[1]-TCS_ROUND[0])); _TCS['roll'+s]=ro; D['upperarm01'+s]=about(d1,sg*ro)@sw; D['upperarm02'+s]=R1; D['lowerarm01'+s]=R2.copy(); D['lowerarm02'+s]=R2.copy(); P=yt_girdle(D,P,s,up[1],up[0]); W_=yt_frame(d2,c2) if rel else EYE3
    for n_,m_ in hand.items(): D[n_+s]=W_@m_
    P=fk(D,P[IDX['root']]); settle(D,P,s); return fk(D,P[IDX['root']])
def tcs_to(D,P,s,wr,pole,up,hand):      # the same, its wrist put at a place and its elbow towards pole. Gives the frame and the bend it came to
    for _ in range(8): S_,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(S_,wr,np.linalg.norm(E_-S_),np.linalg.norm(A-E_),np.array(pole,float)); d1,d2=unit(k-S_),unit(wr-k); F=yt_frame(d1,d2); b=float(np.degrees(np.arccos(np.clip(d1@d2,-1,1)))); P=tcs_set(D,P,s,F,b,up,hand,rel=False)
    return P,F,b
def tcs_up(s,r=1.,shrug=0.): u=TCS_UP if s=='.R' else TCS_UPL; return ((u[0]+(TCS_SHRUG if s=='.R' else TCS_BOTH)*shrug)*r,u[1]*r,.25+(TCS_GIRD-.25)*r)
def tcs_pole(pull): a=np.radians(tcs_mix(TCS_LEAN,pull)); return np.array([TCS_TIP,np.cos(a),np.sin(a)])
def tcs_back(pull=1.):      # his right hand on his upper back: each bone's turn and the wrist's place, as his chest sees them
    if 'back' not in _TCS:
        D,P=ac_body(); H={n:EYE3 for n in TCS_BONES}; w=np.array(TCS_WR); hd=unit(np.array(TCS_HAND)); H={n:basis(hd,(1.,0,0))@basis(HAND['.R']['hd'],HAND['.R']['pn']).T@m for n,m in {'wrist':EYE3,**{f'metacarpal{i}':EYE3 for i in range(1,5)},**easy_hand('.R',.2,1.)}.items()}
        P,F,b=tcs_to(D,P,'.R',w,tcs_pole(1.),tcs_up('.R'),H); D['tcs']=np.zeros(1); T=tcs_skin(D,P,lambda big:tcs_bones(big,'spine','neck','shoulder01','clavicle')); c=D['spine01']; j=P[IDX['spine01']]; r=[]
        Q,wr=tcs_fit('.R',T,w+hd*HAND['.R']['len']*.72,hd,(1.,0,0),TCS_ROLLS,range(-24,25,4),(-6.,6.,4.),(-16.,0.,0.),(28.,2.,4.),shut=1.,press=.4,flat=.06,sweep=(0,41),apart=10.); pn=Q['wrist']@HAND['.R']['pn']; hd=Q['wrist']@HAND['.R']['hd']
        D_={k:EYE3.copy() for k in KEEP}; D_.update({n+'.R':m for n,m in Q.items()}); P_=fk(D_,np.zeros(3)); Y=su_fingers(D_,P_,skin(D_,P_))-P_[IDX['wrist.R']]+wr; big=np.argmax(WB,1); Y=Y[tcs_bones(big,'meta','finger2','finger3','finger4','finger5',s='.R')]; up=-hd*TCS_SLIDE; tips=[i for i in range(2,6)]; seg=xb_seg('.R'); best=None
        Y_=su_fingers(D_,P_,skin(D_,P_))-P_[IDX['wrist.R']]; own=tcs_bones(big,'meta','finger2','finger3','finger4','finger5',s='.R')
        for a in range(-24,25,4):      # higher up, his back has another slope: turned about its own length until its four fingertips lie alike
            R=about(hd,a); Z=Y_@R.T+wr+up; x=halve(-4.,4.,12,lambda x:xb_near(T,Z[own]+pn*x).min()<-.4); g=[float(np.sort(xb_near(T,Z[seg[i][2]]+pn*x))[:3].mean()) for i in tips]; v=sum(abs(q) for q in g)+.01*abs(a)
            if best is None or v<best[0]: best=(v,a,x,R,g)
        v,a,x,R,g=best; _TCS['back']=({n:c.T@m for n,m in Q.items()},c.T@(wr-j),c.T@(up+pn*x),c.T@R@c); print('LOG tcs: higher on his back, turned',a,'moved in',round(float(x),2),'fingertips off',np.round(g,1).tolist())
    return _TCS['back']
def tcs_right(D,P,pull=1.,shrug=0.):      # his right arm in the stretch
    G_,w,o,R=tcs_back(); T=D['spine01']; R=slerp(EYE3,R,1-pull); return tcs_to(D,P,'.R',P[IDX['spine01']]+T@(w+o*(1-pull)+np.array([-.2,1.,0])*TCS_RIDE*shrug),T@tcs_pole(pull),tcs_up('.R',1.,shrug),{n:T@R@m for n,m in G_.items()})
def tcs_held():      # his left hand round that arm just below the elbow: as the upper arm sees it
    if 'held' not in _TCS:
        D,P=ac_body(); D['tcs']=np.zeros(1); P,F,b=tcs_right(D,P); T=tcs_skin(D,P,lambda big:tcs_bones(big,'upperarm','lowerarm',s='.R')); q=TCS_GRIP; e=P[IDX['lowerarm01.R']]; a=unit(P[IDX['upperarm01.R']]-e); f=unit(P[IDX['wrist.R']]-e); t,g=np.radians(q['tilt']),np.radians(q['turn']); hd=np.array([np.sin(g)*np.cos(t),-np.sin(t),np.cos(g)*np.cos(t)]); pn=np.array([np.cos(g),0,-np.sin(g)]); at=e+unit(a+f)*q['down']+np.array([-q['back'],0,0])
        fore=None; U=D['upperarm02.R'].T
        for _ in range(2):      # the second time knowing where the forearm comes from, so that the wrist isn't folded over
            Q,wr=tcs_fit('.L',T,at,hd,pn,range(-40,41,10),range(-24,25,8),(22.,34.,20.),(-4.,6.,4.),(40.,8.,14.),fore=fore); _TCS['held']=({n:U@m for n,m in Q.items()},U@(wr-e)); P_=tcs_left(dict(D),P)[0]; fore=P_[IDX['wrist.L']]-P_[IDX['lowerarm01.L']]
    return _TCS['held']
def tcs_left(D,P,shrug=0.):      # his left arm, holding it
    G_,w=tcs_held(); U=D['upperarm02.R']; return tcs_to(D,P,'.L',P[IDX['lowerarm01.R']]+U@w,TCS_POLE,tcs_up('.L',1.,shrug),{n:U@m for n,m in G_.items()})
TCS_MID={'.R':((.80,.25,.55),(-.30,.9,0.)),'.L':((.35,.45,-.82),(.1,.9,.3))}      # where each arm points half way up, and which way its elbow would fold there
TCS_TOP=((.02,1.,.20),(-.75,0.,-.66),24.)      # his right arm straight up, before it folds: where it points, which way it will fold, how bent it still is
def tcs_key(k):      # an arm at one of its places, as his chest sees it: the frame, the bend, its hand as the forearm sees it
    if 'key'+k not in _TCS:
        s='.'+k[0]; D,P=ac_body()
        if k[1:]=='hang':
            P=su_hang(D,P,16.2); S_,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); d1,d2=unit(E_-S_),unit(A-E_); F=yt_frame(d1,d2); b=float(np.degrees(np.arccos(np.clip(d1@d2,-1,1))))
        else:
            D['tcs']=np.zeros(1); P,F,b=tcs_right(D,P,0.); 
            if s=='.L': P,F,b=tcs_left(D,P)
        W_=yt_frame(*yt_turn(F,b)); H={n:W_.T@D[n+s] for n in TCS_BONES}; T=D['spine01']; _TCS['key'+k]=(T.T@F,b,H)
    return _TCS['key'+k]
def tcs_open(s):      # the hand on its way, as the forearm sees it: open and at ease, in line with the forearm, the palm turned half way between how it hangs and how it holds
    if 'open'+s not in _TCS:
        H0,H2=(tcs_key(s[1]+k)[2]['wrist'] for k in('hang','hold')); hd=np.array([1.,0,0]); p=slerp(H0,H2,.5)@HAND[s]['pn']; W_=basis(hd,unit(p-(p@hd)*hd))@basis(HAND[s]['hd'],HAND[s]['pn']).T; L=bd_long(s); _TCS['open'+s]={n:W_@L.get(n,EYE3) for n in TCS_BONES}
    return _TCS['open'+s]
TCS_TURN=.3      # from where on its way the holding hand turns to take hold
TCS_CROOK=(20.,1.)      # how much more the holding arm's elbow bends on the way, degrees, so that it comes up close to him, and by where that is over, before the hand goes past his face
def tcs_path(D,P,s,r,b=0.):      # an arm on its way: r, from hanging to up (the right: straight; the left: holding), b, the right one's fold
    T=D['spine01']; F0,b0,H0=tcs_key(s[1]+'hang'); F2,b2,H2=tcs_key(s[1]+'hold'); Ho=tcs_open(s); M=yt_frame(*(np.array(v) for v in TCS_MID[s])); bz=lambda A,B,C,t:slerp(slerp(A,B,t),slerp(B,C,t),t); up=np.sin(np.pi*min(1.,r/TCS_CROOK[1]))**2*TCS_CROOK[0]*(s=='.L')
    if s=='.R': U=yt_frame(*(np.array(v) for v in TCS_TOP[:2])); F=slerp(bz(F0,M,U,r),F2,b) if b>0 else bz(F0,M,U,r); be=b0+(TCS_TOP[2]-b0)*r+(b2-TCS_TOP[2])*b; h=tcs_e(b)
    else: F=bz(F0,M,F2,r); be=b0+(b2-b0)*r; h=tcs_e((r-TCS_TURN)/(1-TCS_TURN))
    o=tcs_e(r/.45); return tcs_set(D,P,s,T@F,be+up,tcs_up(s,r),{n:slerp(slerp(H0[n],Ho[n],o),H2[n],h) for n in TCS_BONES})
TCS_RIBS=dict(spine05=2.,spine04=5.,spine03=9.,spine02=12.,spine01=13.,neck01=11.,neck02=7.,neck03=3.,head=1.); TCS_TENSE=9.      # his ribs let up before they ease down (tcsribs), degrees back, joint by joint; his collarbones before he lets his shoulders go, degrees up
def tcs_at(r=1.,b=1.,t=1.,pull=0.,breath=0.,shrug=0.,ribs=0.):      # r: his right arm up; b: folded, its hand on his back; t: the other hand on it; pull: the elbow drawn in
    D,P=ac_body(breath); D['tcs']=np.array([shrug])
    if ribs:
        for n,a in TCS_RIBS.items(): D[n]=rz(a*ribs)@D[n]
        P=fk(D,P[IDX['root']])
    P=tcs_right(D,P,pull,shrug)[0] if b>=1 else tcs_path(D,P,'.R',r,b); P=tcs_left(D,P,shrug)[0] if t>=1 else tcs_path(D,P,'.L',t); return D,P,[]
def tcsraise(u): return tcs_at(r=u,b=0.,t=0.)      # from standing to one arm straight up
def tcsfold(u): return tcs_at(b=u,t=0.)      # the elbow folds, that hand goes down his upper back
def tcstake(u): return tcs_at(t=u)      # the other hand comes over behind his head and takes hold
def tcspull(u): return tcs_at(pull=tcs_e(u))      # held, before the pull (0); the elbow drawn toward his head (1)
def tcshold(u): return tcs_at(pull=1.-.5*tcs_e(u),breath=tcs_e(u))      # the hold: breath out (0) to breath in (1); the elbow eases out a little with each breath in
def tcsribs(u): return tcs_at(pull=1.,ribs=1-tcs_e(u))      # held, his ribs let up a little (0); eased down (1)
def tcsinto(u): return tcs_at(r=tcs_e(u/.42),b=tcs_e((u-.3)/.34),t=tcs_e((u-.4)/.47),pull=tcs_e((u-.84)/.16))      # all of it in one go, from arms by his sides (0) to held and pulled in (1): the lesson's opening
def tcsstand(u):      # stood, arms by his sides, his shoulders a little tense (0) and let go (1): where tcsraise starts
    D,P,q=tcs_at(0.,0.,0.); k=TCS_TENSE*(1-tcs_e(u))
    for s,sg in(('.R',-1.),('.L',1.)):
        for b in('clavicle','shoulder01'): D[b+s]=rx(sg*k)@D[b+s]
    return D,fk(D,P[IDX['root']]),q
def tcsshrug(u): return tcs_at(pull=.15+.85*tcs_e(u),shrug=tcs_e(u))      # the mistake: that shoulder up by his ear (1). Held right (0), his elbow is still a little out, so that there is room to see between his shoulder and his ear: fully drawn in, the two looked alike on a phone
MOVES.update(tcsraise=tcsraise,tcsfold=tcsfold,tcstake=tcstake,tcspull=tcspull,tcshold=tcshold,tcsshrug=tcsshrug,tcsribs=tcsribs,tcsinto=tcsinto,tcsstand=tcsstand)
def tcs_raised(D,P,s,lo=35.,by=45.): a=unit(P[IDX['lowerarm01'+s]]-P[IDX['upperarm01'+s]]); return float(tcs_e((np.degrees(np.arccos(np.clip(a@(D['spine01']@np.array([0,-1.,0])),-1,1)))-lo)/by))      # how far that arm has gone up, for its skin: 0 until it is a third of the way to level, 1 just short of level
TCS_PIT=dict(arm=(.55,.8),rib=(9.,14.),n=24,soft=40,keep=.45,stay=.02,fill=(.05,.3,.95),last=4)      # a raised arm's armpit: the skin that is laid afresh: the arm's, all of it up to this much of its length and none past that, and the ribs' this near the crease, cm; rounds; how far the scan's own folds are smoothed out of what it remembers, rounds, and how much of each round is given back so the arm keeps its thickness; how hard it holds to where the bones put it; then the arm is given back its thickness near the shoulder, where it was drawn thin: from here along it, all of it from there, and how much
TCS_FROM=(120.,35.,-.6)      # from this far up, over this many degrees, the armpit is worked out from how it lies in the hold before the pull: starting from the bones alone, the last degrees toward his head turned it inside out, a pouch through the front of the armpit
def tcs_lap(n,E_): A=np.zeros((n,n)); i,j=E_.T; np.add.at(A,(i,i),1.); np.add.at(A,(j,j),1.); np.add.at(A,(i,j),-1.); np.add.at(A,(j,i),-1.); return A
def tcs_two(D,P,s): return (D['spine01'],P[IDX['spine01']]),(D['upperarm02'+s],P[IDX['upperarm02'+s]])      # the two things a raised arm's armpit hangs between
def tcs_pit(D,P,X):      # the scan's ribs are sewn straight to the far half of the upper arm, which has turned half round by the time the arm is up: the skin between is wrung to a point, and stands up in a fin that no smoothing takes off (armpit, deadbug.py). So it is laid afresh between what holds still on both sides: every patch keeps its own shape and size as nearly as it can, and they share the turn between them
    f=TCS_PIT
    if 'soft' not in _TCS:
        Z=RESTB
        for _ in range(f['soft']): Z=Z+.6*(nbr(Z)-Z); Z=Z-f['keep']*(nbr(Z)-Z)
        _TCS['soft']=Z
    Z=_TCS['soft']
    for s,sg in(('.R',1.),('.L',-1.)):
        k=tcs_raised(D,P,s)
        if k<=0: continue
        J=HEADS[IDX['upperarm01'+s]]
        if 'pit'+s not in _TCS:
            big=np.argmax(WB,1); F_=np.array(quadsB); e=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); arm=tcs_bones(big,'upperarm',s=s); rib=tcs_bones(big,'spine','clavicle','shoulder01','breast','neck')&(RESTB[:,2]*J[2]>0); cr=np.unique(F_[arm[F_].any(1)&rib[F_].any(1)]); a=HEADS[IDX['lowerarm01'+s]]-J; q=np.zeros(len(RESTB)); q[arm]=e((f['arm'][1]-(RESTB[arm]-J)@a/(a@a))/(f['arm'][1]-f['arm'][0])); n=np.where(rib)[0]; q[n]=e((f['rib'][1]-np.linalg.norm(RESTB[n][:,None]-RESTB[cr][None],axis=2).min(1))/(f['rib'][1]-f['rib'][0]))
            n=np.where(q>.001)[0]; E_=np.unique(np.sort(np.concatenate([F_[:,[0,1]],F_[:,[1,2]],F_[:,[2,3]],F_[:,[3,0]],F_[:,[0,2]],F_[:,[1,3]]]),1),axis=0); E_=E_[E_[:,0]!=E_[:,1]]; E_=E_[np.isin(E_,n).any(1)]; m=np.unique(E_); at=np.full(len(RESTB),-1); at[m]=np.arange(len(m)); E_=at[E_]; hold=q[m]<=.001
            w=f['stay']+(1-q[m])**2*1.; A=np.diag(w+hold*1e3); np.add.at(A,(E_[:,0],E_[:,0]),1.); np.add.at(A,(E_[:,1],E_[:,1]),1.); np.add.at(A,(E_[:,0],E_[:,1]),-1.); np.add.at(A,(E_[:,1],E_[:,0]),-1.); _TCS['pit'+s]=m,E_,np.linalg.inv(A),w+hold*1e3,q[m][:,None]; print('LOG tcs: armpit',s,len(m))
        m,E_,Ai,w,q=_TCS['pit'+s]; Y0=X[m]; Y=Y0.copy(); i,j=E_.T; g_=tcs_raised(D,P,s,*TCS_FROM[:2])
        if g_>0 and 'held' in _TCS and 'from' not in _TCS: _TCS['from']={}; deform(*tcs_at(pull=TCS_FROM[2])[:2]); _TCS['from']['set']=1
        old=_TCS.get('from',{})
        if g_>0 and 'set' in old: Y=Y+g_*(sum(b_[:,None]*(y@R_.T+c_) for (R_,c_),y,b_ in zip(tcs_two(D,P,s),*old[s]))-Y)
        e0=Z[m][i]-Z[m][j]
        for _ in range(f['n']):
            e1=Y[i]-Y[j]; S_=np.zeros((len(m),3,3)); o=np.einsum('ea,eb->eab',e0,e1); np.add.at(S_,i,o); np.add.at(S_,j,o); U,_s2,V=np.linalg.svd(S_); V=V.transpose(0,2,1); dt=np.linalg.det(V@U.transpose(0,2,1)); V[:,:,2]*=np.sign(dt)[:,None]; R=V@U.transpose(0,2,1); g=.5*np.einsum('eab,eb->ea',R[i]+R[j],e0); b=w[:,None]*Y0; np.add.at(b,i,g); np.add.at(b,j,-g); Y=Ai@b
        if 'from' in _TCS and 'set' not in old: h_=w[:]*(w>900); b_=np.linalg.solve(np.diag(h_+1e-9)+tcs_lap(len(m),E_),h_*(RESTB[m]@np.array([0,0,1.])*np.sign(J[2])>abs(J[2])+2.)); old[s]=[(Y-c_)@R_ for R_,c_ in tcs_two(D,P,s)],(1-b_,b_)
        X=X.copy(); X[m]=Y0+(Y-Y0)*k*np.clip(q*4,0,1); g0,g1,g2=f['fill']
        if g2:
            n=_TCS.setdefault('arm'+s,np.where(tcs_bones(np.argmax(WB,1),'upperarm',s=s))[0]); h=P[IDX['upperarm01'+s]]; a=P[IDX['lowerarm01'+s]]-h; v=X[n]-h; u=v@a/(a@a); c=u[:,None]*a; w=v-c; r=np.linalg.norm(w,axis=1); R=float(np.median(r[np.abs(u-.62)<.08]))*g2; d=R-r; d=np.where(d>0,d,0)*tcs_ez((u-g0)/(g1-g0))*tcs_ez((.8-u)/.2)*k; X[n]+=w/np.maximum(r,1e-6)[:,None]*d[:,None]
            for _ in range(f['last']): Y0=X[m]; X[m]=Y0+.5*k*np.clip(q*4,0,1)*(nbr(X)[m]-Y0)
    return X
_tcs_df=deform
def deform(D,P):
    X=_tcs_df(D,P)
    if 'tcs' not in D: return X
    X=tcs_pit(D,P,armpit(D,P,su_fingers(D,P,X))); k=float(D['tcs'][0]); q=yt_neck()*np.where(RESTB[:,2:]>0,tcs_raised(D,P,'.R',90.),tcs_raised(D,P,'.L',90.))
    for _ in range(14): X=X+.6*q*(nbr(X)-X)      # a raised arm pinches the skin where its shoulder meets the neck
    if k<=0: return X
    Y=ac_trap({'ac':[k]},P,X); X=np.where(X[:,2:]>P[IDX['neck01']][2],Y,X); q=yt_neck()*k*np.clip((RESTB[:,2:]-1)/3,0,1)
    for _ in range(40): X=X+.6*q*(nbr(X)-X)
    return X      # shrugged, the muscle beside his neck heaps up on that side (arms.py, ytw.py)
TCS_RED=(15.,11.5,42.,5.6,7.)      # its red, as it lies in the hold: the middle of it along the upper arm and half its length, cm from the shoulder joint; which way it faces, degrees from his front toward that side, and half its width, cm straight across: counted in degrees round the arm it came to a point where the arm thins out; how far behind the joint the middle of the arm lies there, cm
def tcs_red(o,D,P):      # the back of the stretched arm only, as one rounded shape, drawn where that skin lies in the hold. The scan's own triceps, and the floor lessons' bounds for it (fpn_red, floorpr.py), run on into the armpit, which a raised arm pulls to a long point down his side
    if 'tcsred' not in _co:
        course('lats'); R_=_co['rest']; a,e=head('upperarm01.R'),head('lowerarm01.R'); u=unit(e-a); v=R_-a; g=v@u; arm=(np.linalg.norm(v-g[:,None]*u,axis=1)<16.)*(g>-14)*(g<np.linalg.norm(e-a)+3.)*(R_[:,2]>0)
        D_,P_=tcs_at(pull=.5)[:2]; set_base(deform(D_,P_)); q=build(); X=ours(skin_of(q).astype('f8')); bpy.data.meshes.remove(q.data); set_base(POSED['X'])
        a,e=P_[IDX['upperarm01.R']],P_[IDX['lowerarm01.R']]; u=unit(e-a); m,l,c,w,o_=TCS_RED; f=np.array([np.cos(np.radians(c)),0,np.sin(np.radians(c))]); a=a-o_*f; u=unit(e-a); f=unit(f-(f@u)*u); b=np.cross(u,f); v=X-a; g=v@u; r=v@b; x=tcs_ez((v@f+1.)/3.)*(1-tcs_ez(((np.abs((g-m)/l)**2.3+np.abs(r/w)**2.3)**(1/2.3)-.9)/.14))*arm
        for _ in range(8): x=.35*x+.65*nbf(x)
        _co['tcsred']=x,1-tcs_ez((bulk(['triceps'])-.1)/.2)
    x,q_=_co['tcsred']; x=x*tcs_raised(D,P,'.R',115.,40.)      # it comes up as the arm does: hanging, that skin is turned to his side and the red would be a patch in an odd place
    for n in('main','bulk'): o.data.attributes[n].data.foreach_set('value',x.astype('f4'))
    v=np.empty(NV,'f4'); q=o.data.attributes['tendon'].data; q.foreach_get('value',v); q.foreach_set('value',(v*q_).astype('f4'))
def tcs_spots(D,P):      # places the marks need: the tops of both shoulders and the ear on the raised side; the raised shoulder's outside; the elbow that is stretched; the hand that holds it; the red's two ends, on the skin; the bottom of his ribs in front
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-np.array(q))**2).sum(1))]; j,h=HEADS[IDX['upperarm01.R']],HEADS[IDX['upperarm01.L']]; S_,E_=P[IDX['upperarm01.R']],P[IDX['lowerarm01.R']]; u=unit(E_-S_); H_=P[IDX['head']]; T=D['spine01']; f=T@unit(np.array([.74,0,.67])); w=T@np.array([1.5,0,-1.3])
    r={'tcTop':near(j+[-1.,7.,1.]),'tcTopL':near(h+[-1.,7.,-1.]),'tcSho':S_,'tcEar':H_+D['head']@np.array([1.,5.,8.]),'tcHead':H_+D['head']@np.array([1.,14.,0.]),'tcElb':E_+u*5.,'tcGrip':(P[IDX['wrist.L']]+P[IDX['finger3-1.L']])/2,'tcRedA':E_+f*4.-u*2.+w,'tcRedB':S_+(E_-S_)*.5+f*1.+w,'tcTips':P[IDX['finger3-3.R']],'tcRib':P[IDX['spine03']]+D['spine02']@np.array([15.,6.,0.]),'tcHip':P[IDX['root']]+np.array([12.,0,0])}
    return {k:np.asarray(v,float) for k,v in r.items()}
