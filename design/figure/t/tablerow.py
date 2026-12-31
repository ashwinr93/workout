# tablerow.py: the table row. Read at the end of moves.py, after bandrow.py (br_set: one arm to a place, its hand and its blade), curlup.py (his body lying on the floor, a heel that slides), press.py and sumo.py (whole fingers). Every name of its own starts with tw.
# Which way he lies, from the exercise's text and its sources (docs/sources.md): on his back, head toward -x, his legs under the table and his head and shoulders outside its edge. The edge is over his lower chest. He holds it from outside, knuckles toward his face: fingers on top, thumbs under. The other way round, legs outside, he would pull his face into the wood.
# Only his hands and feet bear him. Knee, hip and shoulder are one straight piece (tw_body) that swings on his shins, the feet flat and still; the hands never move (tw_grip); each arm bends as much as that takes.
TW_H,TW_T=76.,4.      # how high the table is and how thick its top, cm
TW_Z,TW_D,TW_LEG=(135.,85.),84.,8.      # how far its two ends are from him, the near one and the far one, its depth, how thick its legs are, cm: a long table, so that its near legs stand clear of him in the picture. It has no frame under the top: his chest comes up to the wood there
TW_E=0.      # where the edge is
TW_AT=15.      # at the top the edge is over his chest this far below the shoulder joints, cm
TW_BACK=4.      # at the bottom his shoulders are this much further from the edge than at the top, cm
TW_GAP=.25      # and how near his chest comes to the wood, cm
TW_SHIN=4.      # at the top, how far his shins lean, the feet a little beyond the knees, degrees
TW_FEET=9.5      # each ankle from the middle, cm
TW_WIDE=2.      # each wrist this far outside its shoulder joint, cm
TW_BLADE=((-13.,4.),(17.,-5.))      # his collarbones: how far back round his ribs and up, arms straight (let go) and at the top (drawn together), degrees
TW_GIRD=(.30,.14)
TW_POLE=((.30,-1.,.42),(.55,-.75,.62))      # which way his elbows lie, arms straight and pulled
TW_NECK=((-25.,-37.),(-15.,-30.))      # arms straight and at the top: neck and head against the line of his back, degrees: his chin a little in, so his head neither hangs to the floor nor reaches up
TW_FLATS=np.array(CC_FLAT)
_TW={}
tw_e=lambda x,a=0.,b=1.:(lambda x:x*x*(3-2*x))(min(1.,max(0.,(x-a)/(b-a))))
tw_mix=lambda a,b,t:np.asarray(a,float)+(np.asarray(b,float)-np.asarray(a,float))*t
tw_mid=lambda P,b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2*[1,1,0]
tw_low=low
def tw_trunk(d,j=None,nk=TW_NECK[1]):      # his trunk turned d degrees back from standing (90: level on his back), each joint of his back bent forward by j
    R=stand(); D=rotations(R,None); a=np.cumsum(TW_FLATS if j is None else j)
    for n,x in zip(CC_CHAIN,a): D[n]=rz(-x)@D[n]
    for n,x in zip(CC_CHAIN[6:],(.4*nk[0],nk[0],.5*(nk[0]+nk[1]),nk[1])): D[n]=rz(x)@D[n]
    for s in('.R','.L'):
        D['pelvis'+s]=rz(-a[0])@D['pelvis'+s]
        for n in UPPER: D[n+s]=rz(-a[5])@D[n+s]
    return {k:rz(d)@v for k,v in D.items()}
def tw_line():      # how far the line from hip to shoulder leans in tw_trunk(0), degrees, and how long hip to shoulder is, his arms hanging
    if 'line' not in _TW: P=fk(tw_trunk(0.),np.zeros(3)); v=tw_mid(P,'upperarm01')-tw_mid(P,'upperleg01'); _TW['line']=(float(np.degrees(np.arctan2(-v[0],v[1]))),float(np.linalg.norm(v)))
    return _TW['line']
def tw_foot(): return np.array([_TW['foot'],FL+AY,0.])
def tw_body(S_,foot=None,nk=TW_NECK[1]):      # knee, hip and shoulder in one straight piece, its shoulder end at S_, the ankles where they are
    c,l=tw_line(); f=tw_foot() if foot is None else foot; Lt=l+SEG['.R']; K_=ik2(f,S_,SEG2['.R'],Lt,np.array([-.3,1.,0])); v=S_-K_; a=float(np.degrees(np.arctan2(-v[0],v[1]))); D=tw_trunk(a-c,nk=nk); P=fk(D,np.zeros(3)); P=fk(D,P[IDX['root']]+S_-tw_mid(P,'upperarm01')); return D,tw_legs(D,P,f)
def tw_legs(D,P,f=None,lift=(0.,0.)):
    f=tw_foot() if f is None else f
    for s,sg,y in(('.R',1.,lift[0]),('.L',-1.,lift[1])):
        H_=P[IDX['upperleg01'+s]]; Q=rotations({**stand(),**{n+s[1]:rz(120.)@stand()[n+s[1]] for n in('femur',)}},None)
        for b in('upperleg01','upperleg02'): D[b+s]=Q[b+s]
        P=fk(D,P[IDX['root']]); leg_to(D,P,s,np.array([f[0],f[1]+y,sg*TW_FEET])); foot_flat(D,s,-2)
    return fk(D,P[IDX['root']])
# ---- the table
_tw_mk=make
def make(props,iron,chrome,pad):
    out=_tw_mk([p for p in props if p[0]!='twtable'],iron,chrome,pad)
    for p in props:
        if p[0]=='twtable':
            x,h=p[1:]; y=FL+h; l,z,d=TW_LEG,TW_Z,TW_D; out+=box((x,y-TW_T,-z[1]),(x+d,y,z[0]),pad,1.1)
            for a in(x+4.,x+d-4.-l):
                for b in(-z[1]+4.,z[0]-4.-l): out+=box((a,FL,b),(a+l,y-TW_T+.5,b+l),iron,.8)
    return out
def tw_out(X,h=None):      # how far points are outside the table's top, cm (less than 0: in it); its edge is rounded
    r=1.; q=np.stack([TW_E+r-X[:,0],np.abs(X[:,1]-(FL+(h or TW_H)-TW_T/2))-(TW_T/2-r)],1); return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
# ---- his hands on the edge
TW_HAND=dict(tilt=4.,over=.6,press=.2)      # how far the palm leans over the edge, degrees; how far the crease of the fingers is above the top, cm; how far flesh sinks against wood, cm
TW_CLOSE={2:2.3,3:1.1,4:1.1,5:1.1}      # how far each finger's spread is closed: the first one stands off furthest
def tw_grip(s):      # one hand hooked over the edge, worked out once: the palm brought in until it touches the edge, the fingers bent over the top until they lie on it, the thumb brought up under it. Each bone's turn, and where the wrist is from the edge's top corner (x, y)
    if ('grip',s) in _TW: return _TW['grip',s]
    H=HAND[s]; w=IDX['wrist'+s]; big=np.argmax(WB,1); ax=np.cross(H['hd'],H['pn']); own=np.where(np.isin(big,[IDX[n+s] for n in SUHA]))[0]; Q={k:EYE3.copy() for k in KEEP}; full=np.zeros((len(RESTB),3)); seg=xb_seg(s); f_=su_spread(s); tr=lambda x:min((about(H['pn'],x),about(H['pn'],-x)),key=lambda m:abs(np.degrees(np.arctan2((m@H['hd'])@ax,(m@H['hd'])@H['hd']))+x)); mc=np.isin(big,[IDX[f'metacarpal{i}{s}'] for i in(2,3,4)]); th=[np.isin(big,[IDX[f'finger1-{k}{s}']]) for k in(1,2,3)]; q=TW_HAND; best=None
    u_=HEADS[IDX['finger2-1'+s]]-HEADS[IDX['finger5-1'+s]]; u_=unit(xb_flat(xb_flat(u_,H['hd']),H['pn'])); jb=[HEADS[IDX[f'finger1-{k}'+s]] for k in(1,2,3)]
    def hand(W_,b,t):      # b: each finger's three bends; t: the thumb: out from the hand, toward the palm, bent
        for n in('wrist',*(f'metacarpal{i}' for i in range(1,5))): Q[n+s]=W_
        for i in range(2,6):
            for k,x in enumerate(np.cumsum(b[i])): Q[f'finger{i}-{k+1}{s}']=W_@about(ax,x)@tr(TW_CLOSE[i]*f_[i])
        out,ins,tb=t
        for k,m in((1,.5),(2,1.),(3,1.)): A_,p=np.radians(out*(1. if k==1 else .85)),np.radians(ins*m+(tb if k==3 else 0.)); v=unit(jb[min(k,2)]-jb[min(k,2)-1]); Q[f'finger1-{k}{s}']=W_@aim(EYE3,v,(H['hd']*np.cos(A_)+u_*np.sin(A_))*np.cos(p)+H['pn']*np.sin(p))
        P_=fk(Q,np.zeros(3)); full[own]=skin(Q,P_,RESTB[own],WB[own]); return su_fingers(Q,P_,full)-P_[w]
    allv=np.unique(np.concatenate([own,su_skin(s)['v']])); palm_=np.setdiff1d(allv,np.concatenate([v for i in seg for v in seg[i]]+[np.where(m)[0] for m in th])); one=lambda v:np.array(v,float)
    def tot(W_,o,b,t):
        Y=hand(W_,b,t)+o; T_=tw_out(Y[allv]); g=np.full(len(Y),9.); g[allv]=T_; c=0.
        for i in b:
            for k,v in enumerate(seg[i]): d=np.sort(g[v]); c+=abs(d[:4].mean()+.05)*(1.,1.6,1.6)[k]+25*max(0.,-q['press']-d[0])
            c+=.012*max(0.,b[i][0]-90)+.012*abs(b[i][1]-14)+.012*abs(b[i][2]-8)
        for k,m in enumerate(th): d=np.sort(g[m]); c+=(0.,1.2,1.2)[k]*abs(d[:4].mean()+.05)+25*max(0.,-q['press']-d[0])
        d=np.sort(g[mc]); c+=1.5*abs(d[:4].mean()+.1); d=np.sort(g[palm_]); c+=25*max(0.,-q['press']-.15-d[0]); m0=np.mean([b[i] for i in b],0); return c+.004*abs(t[0]-46)+.004*abs(t[1]-60)+.006*abs(t[2])+.02*sum(np.abs(b[i]-m0).sum() for i in b)
    for tilt in(q['tilt']-4,q['tilt'],q['tilt']+4):
        a=np.radians(tilt); W_=basis((np.sin(a),np.cos(a),0),(np.cos(a),-np.sin(a),0))@basis(H['hd'],H['pn']).T
        for up in(9.6,10.4,11.2):
            for m0 in(66.,80.):
                b={i:one([m0,14.,8.]) for i in range(2,6)}; t=one([46.,60.,8.]); o=np.array([TW_E,FL+TW_H-up,0.]); Y=hand(W_,b,t); o[0]=halve(-12.,6.,14,lambda x:tw_out(Y[mc]+o*[0,1,1]+[x,0,0]).min()<-q['press']); c=tot(W_,o,b,t)
                for step in(12.,6.,3.,1.5):
                    for who,ks in(b,(0,1,2)),(o,(0,1)),(t,(0,1,2)),*((b[i],(0,1,2)) for i in b if step<7):
                        for k in ks:
                            for e in(step,-step):
                                w_=list(who.values()) if isinstance(who,dict) else [who]; f=e*.08 if who is o else e
                                for v in w_: v[k]+=f
                                n=1e9 if any(b[i][j]<0 for i in b for j in(1,2)) or any(b[i][2]>35 for i in b) or t[2]<0 else tot(W_,o,b,t)
                                if n<c-1e-6: c=n
                                else:
                                    for v in w_: v[k]-=f
                c+=.02*abs(tilt-q['tilt'])
                if best is None or c<best[0]: best=(c,tilt,up,o.copy(),{i:v.copy() for i,v in b.items()},t.copy(),W_)
    c,tilt,up,o,B,T,W_=best; Y=hand(W_,B,T)+o; _TW['grip',s]=({n:W_.T@Q[n+s] for n in SUHA},W_,np.array([o[0]-TW_E,o[1]-FL-TW_H,0.])); near4=lambda v:round(float(np.sort(tw_out(Y[v]))[:4].mean()),2)
    print('LOG table row hand',s,'cost',round(c,2),'tilt',tilt,'wrist from the corner',np.round(_TW['grip',s][2][:2],2),'bends',{i:v.tolist() for i,v in B.items()},'thumb',T.tolist(),'gaps',[[near4(v) for v in seg[i]] for i in B],'thumb',[near4(v) for v in th],'palm',near4(mc),'deepest',round(float(tw_out(Y[allv]).min()),2),'palm part',round(float(tw_out(Y[palm_]).min()),2)); return _TW['grip',s]
def tw_wrist(s): G_,W_,o=tw_grip(s); return np.array([TW_E+o[0],FL+TW_H+o[1],(1. if s=='.R' else -1.)*(abs(HEADS[IDX['upperarm01'+s]][2])+TW_WIDE)])
def tw_arm(D,P,s,wr,pole,W_,G_,bk,up,gird):      # one arm: the wrist at a place, the hand turned so with its bones so, the blade where it belongs
    for _ in range(10): H_,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H_,wr,np.linalg.norm(E_-H_),np.linalg.norm(A-E_),pole); P=arm_set(D,P,s,unit(k-H_),unit(wr-k),float(gird)); P=yt_girdle(D,P,s,float(bk),float(up))
    for n,m in G_.items(): D[n+s]=W_@m
    settle(D,P,s); return fk(D,P[IDX['root']])
def tw_arms(D,P,u):      # both hands on the edge, his elbows bent as much as that takes; u: how far his blades are drawn together
    bk,up=tw_mix(*TW_BLADE,u)
    for s,sg in(('.R',1.),('.L',-1.)): G_,W_,_=tw_grip(s); P=tw_arm(D,P,s,tw_wrist(s),unit(tw_mix(*TW_POLE,tw_e(u,0.,.7)))*[1,1,sg],W_,G_,bk,up,tw_mix(*TW_GIRD,u))
    return P
TW_LONG=.6      # his straight arms are this much short of looking dead straight, cm
TW_FRONT=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('spine','root'))])&(RESTB[:,0]>HEADS[IDX['spine03']][0]+4)&(np.abs(RESTB[:,2])<16)
def tw_reach(S_):      # how far his shoulder joints are from his wrists, his body in line with its shoulder end at S_ and his blades let go
    D,P=tw_body(S_); P=tw_arms(D,P,0.)
    return float(np.linalg.norm(P[IDX['upperarm01.R']]-tw_wrist('.R')))
def tw_ends():      # where his shoulders are at the top (his chest at the wood) and at the bottom (his arms straight), and where that puts his feet
    if 'ends' in _TW: return _TW['ends']
    w=tw_wrist('.R'); x1=TW_E-TW_AT; l=tw_line()[1]+SEG['.R']; foot=lambda y:(lambda k:k+SEG2['.R']*np.sin(np.radians(TW_SHIN)))(x1+np.sqrt(l*l-(y-(FL+AY+SEG2['.R']*np.cos(np.radians(TW_SHIN))))**2))
    def gap(y): _TW['foot']=foot(y); D,P=tw_body(np.array([x1,y,0.])); return tw_out(quick(D,P,TW_FRONT)).min()
    y1=halve(FL+35,FL+70,14,lambda y:gap(y)<TW_GAP); gap(y1); x0=x1-TW_BACK; y0=halve(FL+5,FL+40,14,lambda y:tw_reach(np.array([x0,y,0.]))<=long_arm(HEADS,'.R')-TW_LONG)
    _TW['ends']=(np.array([x0,y0,0.]),np.array([x1,y1,0.])); print('LOG table row: shoulders at',np.round(_TW['ends'][0]-[0,FL,0],1),'to',np.round(_TW['ends'][1]-[0,FL,0],1),'feet',round(float(_TW['foot']),1),'wrist',np.round(w-[0,FL,0],1),'arm',round(float(long_arm(HEADS,'.R')),1)); return _TW['ends']
def tw_done(D,P,S_,u=0.,flat=0.): D['tw']=np.array([float(u),S_[0],S_[1],flat]); return D,P,[('twtable',TW_E,TW_H)]
def twrow(u): a,b=tw_ends(); S_=tw_mix(a,b,u); D,P=tw_body(S_,nk=tw_mix(*TW_NECK,u)); return tw_done(D,tw_arms(D,P,u),S_,u)      # the rep: arms straight (0), his chest at the edge (1)
# ---- the thing not to do: his hips sag
TW_SAGU=.62      # how far up he is when it happens
TW_SAG=(23.,(0.,9.,8.,5.,3.,0.,0.,0.,0.,0.))      # how far his trunk hangs down from the straight line, degrees, and how his back rounds with it
def twsag(u):      # part of the way up, in one straight line (0); his hips dropped toward the floor (1), his hands, shoulders and feet where they were
    a,b=tw_ends(); S_=tw_mix(a,b,TW_SAGU); D,P=tw_body(S_,nk=tw_mix(*TW_NECK,TW_SAGU)); k=tw_e(u)
    if k>0: v=S_-tw_mid(P,'upperleg01'); an=float(np.degrees(np.arctan2(-v[0],v[1]))); D,P=tw_hang(S_,an-tw_line()[0]-TW_SAG[0]*k,TW_FLATS+np.array(TW_SAG[1])*k,tw_mix(TW_NECK[0],TW_NECK[1],TW_SAGU)+np.array([10.,14.])*k); P=tw_legs(D,P)
    return tw_done(D,tw_arms(D,P,TW_SAGU),S_,TW_SAGU)
def tw_hang(S_,d,j=None,nk=TW_NECK[1]): D=tw_trunk(d,j,nk); P=fk(D,np.zeros(3)); return D,fk(D,P[IDX['root']]+S_-tw_mid(P,'upperarm01'))      # his trunk alone, its shoulder end at S_
# ---- before the rep: he lies under the table, takes the edge, bends his knees, and lifts his hips into the line
TW_SIDE=(27.,-6.,45.5)      # his hands beside him on the floor: each wrist from the middle, how far his fingers point out, how far it is from his shoulders toward his feet
TW_OFF=10.5
TW_WAY=((0.,None),(.32,(18.,14.,35.)),(.52,(10.,35.,30.)),(.70,(TW_OFF,55.,23.)),(.83,(TW_OFF,62.,21.)),(.92,None))      # the way of his right wrist to the edge, coming up outside it: when, and where from the shoulders' place on the floor (x) and the floor
TW_UP=(.32,.74)      # when each elbow leaves the floor, and when it hangs under the hand
TW_ELB=45.      # and how far down its elbow then points, degrees: 90 is straight down, along the raised arm itself, where no way out is left to it
TW_LEGS=(.30,.0)      # when each leg starts to bend, the near one after the far one
TW_FACE=93.      # lying, which way his face looks: 90 is straight up, more is back past his own head, degrees
def tw_lain():      # how he lies: his upper back and his seat both just touching the floor, and the back of his head, his face to the ceiling
    if 'lain' not in _TW:
        x=tw_ends()[0][0]; lo=tw_low; f=float(np.sum(TW_FLATS)); at=lambda d,n=0.,y=0.: tw_hang(np.array([x,y,0.]),d,nk=(n,TW_FACE-d+f)); d=halve(70.,115.,11,lambda d:(lambda q:lo(*q,SEATED)>=lo(*q,BACK))(at(d))); D,P=at(d); y=FL-.5-min(lo(D,P,BACK),lo(D,P,SEATED)); n=halve(-30.,70.,11,lambda n:lo(*at(d,n,y),('head',))<=FL-.2)
        D,P=at(d,n,y); a=halve(70,100,11,lambda a:(lh_bones(D,'.R',a,a-LH_SOFT,90-LH_FOOT-4.,LH_OUT),lo(D,fk(D,P[IDX['root']]),('foot.R',)))[1]>FL-.3); _TW['lain']=(np.array([x,y,0.]),d,(n,TW_FACE-d+f),a); print('LOG table row: lies with his shoulders',round(y-FL,1),'up, his trunk at',round(d,1),'neck',round(n,1),'head',round(TW_FACE-d+f,1),'legs',round(a,1))
    return _TW['lain']
def tw_leg(D,P,s,k):      # one leg: straight along the floor (0), its heel drawn in until the foot is flat where it stays (1)
    if k>=1: E=dict(D); tw_legs(E,P); [D.__setitem__(b+s,E[b+s]) for b in('upperleg01','upperleg02','lowerleg01','lowerleg02','foot')]; return fk(D,P[IDX['root']])
    a=tw_lain()[3]; r=P[IDX['root']]; H_=P[IDX['upperleg01'+s]]; f=tw_foot(); sg=1. if s=='.R' else -1.
    lie=lambda:lh_bones(D,s,a,a-LH_SOFT,90-LH_FOOT-4.,LH_OUT)
    if k<=0: lie(); y=tw_low(D,fk(D,r),('foot'+s,)); a+=float(np.degrees((y-FL+.3)/85.)); return (lh_bones(D,s,a,a-LH_SOFT,90-LH_FOOT-4.,LH_OUT),fk(D,r))[1]
    l1,l2=SEG[s],SEG2[s]; L=np.linalg.norm((H_-f)*[1,1,0]); bent=float(np.degrees(np.arccos(np.clip((L*L-l1*l1-l2*l2)/(2*l1*l2),-1,1)))); lie(); y=fk(D,r)[IDX['foot'+s]][1]; ft=float(tw_mix(90-LH_FOOT-4.,0.,tw_e(k/.85))); out=LH_OUT*(1-tw_e(k/.7)); bend=float(tw_mix(LH_SOFT,bent,tw_e(k)))
    for _ in range(7): th,sh=lh_heel(H_,bend,y,s); lh_bones(D,s,th,sh,ft,out); y+=FL-.3*(1-k)-tw_low(D,fk(D,r),('foot'+s,))
    P=fk(D,r); A=P[IDX['foot'+s]].copy(); A[2]+=(sg*TW_FEET-A[2])*tw_e(k); F_=ry(2.*sg*tw_e(k))@D['foot'+s]; leg_to(D,P,s,A); E=dict(D); tw_legs(E,P,A-[0,0,A[2]]); w=tw_e(k,.3,1.)
    for b in('upperleg01','upperleg02','lowerleg01','lowerleg02'): D[b+s]=slerp(D[b+s],E[b+s],w)
    D['foot'+s]=slerp(F_,E['foot'+s],w); return fk(D,r)
def tw_floor(s): G_,W0,y=bd_flat(s); sg=1. if s=='.R' else -1.; S_=tw_lain()[0]; return G_,ry(sg*TW_SIDE[1])@W0,np.array([S_[0]+TW_SIDE[2],FL+y+.05,sg*TW_SIDE[0]])      # a hand lying beside him, palm down
def tw_to(D,P,t):      # both hands on their way from beside him (0) up outside the edge (.7), its thumb brought round under it, in to it (.92) and shut (1)
    S_=tw_lain()[0]; lift=tw_e(t,.40,.90)
    for s,sg in(('.R',1.),('.L',-1.)):
        F_,Wf,w0=tw_floor(s); G_,Wg,_=tw_grip(s); w1=tw_wrist(s); T=[q[0] for q in TW_WAY]; K_=np.array([w0]+[[S_[0]+q[1][0],FL+q[1][1],sg*q[1][2]] for q in TW_WAY[1:-1]]+[w1]); d=np.zeros_like(K_)
        for i in range(1,len(T)-1): a,b=(K_[i]-K_[i-1])/(T[i]-T[i-1]),(K_[i+1]-K_[i])/(T[i+1]-T[i]); d[i]=np.where(a*b>0,2*a*b/np.where(a+b==0,1,a+b),0)
        q=min(t,T[-1]-1e-9); i=min(len(T)-2,int(np.searchsorted(T,q,'right'))-1); h=T[i+1]-T[i]; x=(q-T[i])/h; w=(2*x**3-3*x*x+1)*K_[i]+(x**3-2*x*x+x)*h*d[i]+(3*x*x-2*x**3)*K_[i+1]+(x**3-x*x)*h*d[i+1]
        W_=slerp(Wf,Wg,tw_e(t,.05,.62)); O_=tr_hand(s,.0); o=tw_e(t,.05,.45); g=tw_e(t,.90,1.); th_=tw_e(t,.42,.64); H_={n:slerp(slerp(F_[n],O_[n],o),G_[n],th_ if n.startswith('finger1') or n=='metacarpal1' else g) for n in G_}; bk,up=tw_mix((0.,0.),TW_BLADE[0],lift); gi=tw_mix(.1,TW_GIRD[0],lift); keep={n+s:D[n+s].copy() for n in UPPER}; P0=P
        m=_TW.setdefault(('arm',s),np.where(part_of(s,'lowerarm01','lowerarm02','upperarm02'))[0]); end=unit(np.array(TW_POLE[0]))
        def at_(c):      # c: the elbow straight out (0) to straight down (90)
            D.update({n:v.copy() for n,v in keep.items()}); c=np.radians(c); return tw_arm(D,P0,s,w,unit(tw_mix((0.,-np.sin(c),np.cos(c)),end,tw_e(t,.40,.82)))*[1,1,sg],W_,H_,bk,up,gi)
        rest=lambda:halve(-40.,85.,11,lambda c:quick(D,at_(c),m)[:,1].min()<FL-.3)      # as far down as the elbow goes: lying on the floor
        if t<=TW_UP[0]: P=at_(rest())
        else:      # from there it swings down under the hand as the hand goes up
            k=('up',s)
            if k not in _TW:
                if t>TW_UP[0]+1e-6: E_=tw_hang(np.array(tw_lain()[0]),float(tw_lain()[1]),nk=tw_lain()[2]); tw_to(*E_,TW_UP[0]+5e-7)
            if k not in _TW: _TW[k]=rest()
            P=at_(float(tw_mix(_TW[k],TW_ELB,tw_e(t,*TW_UP))) if t>TW_UP[0]+1e-6 else _TW[k])
    return P
def twset(kR=0.,kL=0.,t=1.,up=0.):      # the whole of getting ready. k: how far each knee is bent; t: his hands from the floor to the edge; up: his hips lifted into the line
    S0,d0,n0,_=tw_lain(); S1=tw_ends()[0]
    if up>=1: return twrow(0.)
    D1,_=tw_body(S1); d1=float(np.degrees(np.arctan2(-D1['root'][0,1],D1['root'][1,1]))); S_=tw_mix(S0,S1,up); D,P=tw_hang(S_,float(tw_mix(d0,d1,up)),nk=tw_mix(n0,TW_NECK[0],up))
    if up>0: P=tw_legs(D,P)
    else:
        for s,k in(('.R',kR),('.L',kL)): P=tw_leg(D,P,s,k)
    P=tw_arms(D,P,0.) if t>=1 else tw_to(D,P,t); return tw_done(D,P,S_,0.,1.-up)
def twlie(u): return twset(t=u)      # lying, legs out straight, his hands beside him (0); the edge in his hands, his arms straight (1)
def twknees(u): return twset(kR=min(1.,max(0.,(u-TW_LEGS[0])/.7)),kL=min(1.,u/.7))      # his feet drawn in one after the other until both are flat (1)
def twhips(u): return twset(1.,1.,up=tw_e(u))      # his hips lifted until knee, hip and shoulder are in line (1, where the rep starts)
TW_ALL=('twrow','twsag','twlie','twknees','twhips')
MOVES.update({n:globals()[n] for n in TW_ALL})
_tw_df=deform
def deform(D,P):
    X=_tw_df(D,P)
    if 'tw' not in D: return X
    X=su_fingers(D,P,su_hips(D,P,X)); X=ws_blades(D,P,X)
    for s in('.R','.L'):
        H_,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); u,f=unit(E_-H_),unit(A-E_); k=tw_e(float(np.degrees(np.arccos(np.clip(u@f,-1,1)))),60,120)
        if k: t=unit(.55*u-f); v=X-E_; g=v@t; m=np.exp(-(np.linalg.norm(v-g[:,None]*t,axis=1)/TR_TIPS[1])**2)*np.clip(g/2,0,1)*(np.linalg.norm(v,axis=1)<14); X=X+(TR_TIPS[0]*k*m)[:,None]*t
    return np.stack([X[:,0],np.maximum(X[:,1],FL+.03),X[:,2]],1)      # flesh lies flat on the floor
def tw_touch():      # the place on his breastbone that comes to the edge
    if 'touch' not in _TW: D,P,_=twrow(1.); X=deform(D,P); c=np.where((np.abs(RESTB[:,2])<2.5)&np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith('spine')]))[0]; _TW['touch']=int(c[np.argmin(tw_out(X[c]))])
    return _TW['touch']
def tw_skin(n):      # the skin over the inner edge of a shoulder blade, and over the spine beside it: which point it is
    k=('skin',n)
    if k not in _TW: sg=1. if n.endswith('.R') else -1.; q=np.array([-11.,51.,sg*8.] if n[:5]=='blade' else [-11.,46.,sg*2.5]); _TW[k]=int(np.argmin(((RESTB-q)**2).sum(1)))
    return _TW[k]
def tw_axis(D,P): a=HEADS[IDX['spine01']]; return P[IDX['spine01']]+D['spine01']@((HEADS[IDX['upperarm01.R']]+HEADS[IDX['upperarm01.L']])/2-a)      # the middle of his shoulders as his trunk carries it, whatever his shoulder blades do: the end of the straight line
def tw_spots(D,P):      # places the marks need: the middle of his shoulders, hips, knees and ankles (the straight line); each fist, elbow and shoulder; the place on his chest that meets the edge, the edge's lower corner over it and the floor under it; on the skin of his back the upper back, lats, blades and spine; the biceps; the underside of his seat and the floor under it; each sole, and the floor under the table's legs
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; H=HEADS; r={'tws':tw_axis(D,P),'twh':tw_mid(P,'upperleg01'),'twk':tw_mid(P,'lowerleg01'),'twa':tw_mid(P,'foot'),'twhead':P[IDX['head']]+D['head']@np.array([0,8.,0]),'twchest':X[tw_touch()],'twedge':np.array([TW_E,FL+TW_H-TW_T,0.]),'twunder':np.array([TW_E,FL,0.]),'twfall':np.array([tw_mid(P,'upperarm01')[0]-2.,FL,0.])}
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)):
        a=H[IDX['upperarm01'+s]]; f=P[IDX['foot'+s]]; arm=(H[IDX['upperarm01'+s]]+H[IDX['lowerarm01'+s]])/2; r.update({'twhand'+n:np.array([TW_E+.5,FL+TW_H+1.5,P[IDX['wrist'+s]][2]]),'twel'+n:P[IDX['lowerarm01'+s]],'twsh'+n:P[IDX['upperarm01'+s]],'twhip'+n:P[IDX['upperleg01'+s]],'twkn'+n:P[IDX['lowerleg01'+s]],'twan'+n:f,'twheel'+n:np.array([f[0]-5.,FL,f[2]]),'twtoe'+n:np.array([f[0]+20.,FL,f[2]]),'twlat'+n:near(np.array([a[0]-7.,a[1]-12.5,sg*11.5])),'twup'+n:near(np.array([-12.,52.,sg*6.])),'twblade'+n:X[tw_skin('blade'+s)],'twspine'+n:X[tw_skin('spine'+s)],'twbi'+n:near(arm+np.array([6.,-2.,0.]))})
    q=near(H[IDX['upperleg01.R']]*[1,1,0]+np.array([-13.,-2.,7.])); r.update(twseat=q,twfloor=np.array([q[0],FL,q[2]])); l,z,d=TW_LEG,TW_Z,TW_D
    for n,(a,b) in enumerate(((TW_E+4.,-z[1]+4.),(TW_E+4.,z[0]-4.-l),(TW_E+d-4.-l,-z[1]+4.),(TW_E+d-4.-l,z[0]-4.-l))): r[f'twleg{n}']=np.array([a+l/2,FL,b+l/2])
    return r
TW_LAMP=1.1      # how bright the lamp beneath the floor is, against the brightest one above
def tw_under():      # a look from beneath the floor sees through it, with a lamp of its own down there: his back faces it all through the exercise
    f=[o for o in sc.objects if o.is_shadow_catcher]; under=CAM.location.z<f[0].location.z
    for o in f: o.hide_render=under
    if under and 'lamp' not in _TW: e=max(o.data.energy for o in sc.objects if o.type=='LIGHT'); old=set(sc.objects); area((-150,-260,120),(0,-20,0),190,1,(1,.985,.96)); _TW['lamp']=[o for o in sc.objects if o not in old]; [setattr(o.data,'energy',TW_LAMP*e) for o in _TW['lamp']]
    for o in _TW.get('lamp',()): o.hide_render=not under
TW_RED=(102.,.30,9.,0.,4.)      # where the lats' red has gone at its foot, cm off the floor standing, how much higher away from the middle of its tip, and over how much it fades; and where it fades toward his front, cm
def tw_red(o):      # seen whole from beneath, the foot of the lats' red would end in a hard, square-cut edge: it fades out in a tongue
    t,b,n_,f0,f1=TW_RED; x=np.clip((_H[:,1]-t-b*(np.abs(np.abs(_H[:,2])-10.))**1.5)/n_,0,1); x=x*x*(3-2*x)*(1-np.clip((_H[:,0]-f0)/(f1-f0),0,1))      # from the side, what comes over the top of his shoulder would look like a bib
    for n in('main','bulk'): v=np.empty(NV,'f4'); q=o.data.attributes[n].data; q.foreach_get('value',v); q.foreach_set('value',(v*x).astype('f4'))
