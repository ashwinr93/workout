# wallslide.py: the wall slide with a small towel. Read at the end of moves.py, after split.py (ss_foot), birddog.py (bd_long, bd_flat), calf.py (the wall, wc_reach), arms.py and ytw.py (the shrug). Every name of its own starts with ws.
# He faces the wall, +x, his ankles over x=0. The near foot, his right, steps in as his hands slide up, and back as they come down. Both hands and the towel keep to the wall all the while.
WS_WALL=47.      # the wall's face, cm: his bent arms reach it with his elbows ahead of his ribs
WS_FEET=11.      # each foot from the middle, cm: hip-width
WS_TOE=6.      # his toes point this far out, degrees
WS_KNEE=.992      # how long his legs are stood, of their whole length: knees soft
WS_STEP=17.; WS_LIFT=2.6      # the step in: how far, and how high the foot is carried, cm
WS_HIP=(1.5,7.7)      # his hips ahead of the back ankle: stood, and stepped in, cm
WS_LEAN=(1.,3.)      # his body leans to the wall, degrees
WS_Z=17.      # the little-finger edge of each hand from the middle, cm: shoulder-width
WS_LOW,WS_HIGH=13.,49.      # his wrists above his shoulder joints as he stands, cm: at the start and at the top
WS_ELB=(-.1,-1.,.32)      # which way his elbows go: down and a little out
WS_GIRD=(.30,.46)      # how much of the arm's movement his shoulder blade follows, at the start and at the top
WS_UP=(2.,8.)      # his collarbones, up, degrees: they rise a little with the arms, and no more
WS_FWD=(9.,13.)      # and forward round his ribs, as he presses into the wall
WS_NECK=(3.,13.)      # his head goes back a little as his eyes follow his hands
WS_SHRUG=(46.,20.)      # the mistake: how much more his collarbones lift, and how far his head sinks between them, degrees
WS_TOWEL=(23.,36.,.7)      # the towel: half its width, its height and how thick it lies, cm
WS_HEM=13.      # it reaches this far below his wrists
WS_PRESS=(.1,.27)      # how far his hands press into it, palms flat and on their edges, cm
WS_KIT=('wcwall',WS_WALL,-290.,190.,265.)
_WS={}
ws_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
ws_mix=lambda v,t:v[0]+(v[1]-v[0])*t
# ---- his body
def ws_body(step=0.,into=0.,look=0.,shrug=0.):      # step: both feet level (0), the near foot a small step in (1); into: his weight where it started (0), brought in over it (1)
    D=ss_trunk(0.,ws_mix(WS_LEAN,into)); n_=ws_mix(WS_NECK,look)
    for n,w in(('neck01',.25),('neck02',.5),('neck03',.75),('head',1.)): D[n]=rz(n_*w)@D[n]
    if shrug:
        for n,a in(('neck01',4.),('neck02',7.),('neck03',4.)): D[n]=rz(-a*WS_SHRUG[1]/5*shrug)@D[n]
    a=ws_ez((step-.06)/.74); up=WS_LIFT*np.sin(np.pi*a)**1.2 if 0<a<1 else 0.; p=14.*ws_ez(step/.3)*(1-ws_ez((step-.5)/.34))
    f={'.R':(SS_BALL+WS_STEP*a,WS_FEET,up,p,WS_TOE),'.L':(SS_BALL,WS_FEET,0.,0.,WS_TOE)}; x=ws_mix(WS_HIP,into); lim=[wc_reach(D,s,f[s],x,WS_KNEE) for s in('.R','.L')]; e=.25; y=-e*np.logaddexp(-lim[0]/e,-lim[1]/e)
    P=fk(D,np.zeros(3)); P=fk(D,np.array([x,y,0.])-ss_mid(P,'upperleg01'))
    for s in('.R','.L'): P=ss_foot(D,P,s,f[s])
    D['ws']=np.array([shrug]); return D,P
# ---- his hands: each bone as turned from the wrist, the wrist's own turn, and how far the wrist is from the towel when the hand just touches it
def ws_hand(s,edge):      # edge: the palm flat on the towel (0), rolled onto its little-finger edge, thumb toward him (1)
    k=('hand',s,round(edge,4))
    if k in _WS: return _WS[k]
    sg=1. if s=='.R' else -1.; F,W0,_=bd_flat(s); G_=bd_long(s); W_a=rz(90)@W0
    if ('turn',s) not in _WS: _WS['turn',s]=ws_tilt(s)
    W_b=ws_edge(s,_WS['turn',s]); W_=slerp(W_a,W_b,edge); H={n[:-2] if n.endswith(s) else n:m for n,m in G_.items()}
    r={n:W_@slerp(F[n],H[n],edge) for n in H if n in F}; lo=ws_far(s,r); _WS[k]=(r,lo); return _WS[k]
def ws_edge(s,t): sg=1. if s=='.R' else -1.; t=np.radians(t); return basis((np.sin(t),np.cos(t),0),(0,0,-sg))@basis(HAND[s]['hd'],HAND[s]['pn']).T      # fingers up, palm to the middle, thumb toward him; tipped t degrees to the wall
def ws_cloud(s,r):      # the skin of a hand turned this way, from its wrist
    D=rotations(stand(),None)
    for n,m in r.items(): D[n+s]=m
    D['ws']=np.zeros(1); P=fk(D,np.zeros(3)); return su_fingers(D,P,skin(D,P))[ws_own(s)]-P[IDX['wrist'+s]]
def ws_own(s): return np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.endswith(s) and n.startswith(('wrist','meta','finger'))])
def ws_far(s,r): return float(np.sort(ws_cloud(s,r)[:,0])[-6])      # how far towards the wall it reaches (a few points give)
def ws_tilt(s):      # the tilt that lays the heel of the hand and the little finger on the wall together
    W0=ws_edge(s,0.); C=ws_cloud(s,{n[:-2] if n.endswith(s) else n:W0@m for n,m in bd_long(s).items()}); best=(9e9,0.)
    for t in np.arange(-6,22,.5): Q=C@rz(-t).T; lo=Q[:,1]<6.; hi=Q[:,1]>11.; best=min(best,(abs(Q[lo][:,0].max()-Q[hi][:,0].max()),t))
    return best[1]
def ws_stood():      # his shoulder joint as he stands, before anything moves
    if 'sho' not in _WS: _WS['sho']=ws_body()[1][IDX['upperarm01.R']].copy()
    return _WS['sho']
def ws_arms(D,P,h,shrug=0.,edge=1.,far=0.):      # h: his hands at the start (0), at the top (1); far: off the wall, cm
    y=ws_stood()[1]+ws_mix((WS_LOW,WS_HIGH),h)
    for s,sg in(('.R',1.),('.L',-1.)):
        r,lo=ws_hand(s,edge); w=np.array([WS_WALL-WS_TOWEL[2]-lo-far+ws_mix(WS_PRESS,edge),y,sg*(WS_Z-4.2*(1-ws_ez(edge)))]); pole=np.array(WS_ELB)*[1,1,sg]
        for _ in range(14): H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H,w,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); P=arm_set(D,P,s,unit(k-H),unit(w-k),ws_mix(WS_GIRD,h)); P=yt_girdle(D,P,s,-ws_mix(WS_FWD,h)*(1-.5*shrug),ws_mix(WS_UP,h)+WS_SHRUG[0]*shrug)
        for n,m in r.items(): D[n+s]=m
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P,(P[IDX['wrist.R']][1]+P[IDX['wrist.L']][1])/2      # the towel goes with his wrists
def ws_towel(y,far=0.):      # flat on the wall behind both hands, its hem hanging free below them; y: his wrists
    w,h,t=WS_TOWEL; nz,ny=93,61; z=np.linspace(-1,1,nz); q=np.linspace(0,1,ny); Z,Q=np.meshgrid(z,q); a=Z*w; free=np.clip((h*(1-Q)-(h-WS_HEM+1.))/WS_HEM,0,1)**1.3; mid=np.clip(1-np.abs(a)/12.5,0,1); mid=mid*mid*(3-2*mid); top=np.clip((Q-.86)/.14,0,1)**1.5
    X=t+mid*(.45+.35*np.sin(a*.55+1.1+.8*Q))+free*(.55+.45*np.sin(a*.62+.9*np.sin(a*.21)+.5))+top*(.25+.25*np.sin(a*.8+2.)); r=np.minimum((1-np.abs(Z))*w,np.minimum(Q,1-Q)*h); X=X*np.sqrt(np.clip(.12+r/.8,0,1))+.18*np.exp(-((Q*h-2.4)/.28)**2)-.16*np.exp(-((Q*h-3.3)/.35)**2)
    Y=y-WS_HEM+h*Q+.45*np.sin(a*.31+.6)*(1-Q)-.35*mid*Q; Zc=a+.35*np.sin(Q*4.5+.4)*Z-.5*Z*free; f=np.stack([WS_WALL-far-X,Y,Zc],-1); b=f.copy(); b[...,0]=np.minimum(WS_WALL-far-.02,f[...,0]+t); V=np.concatenate([f.reshape(-1,3),b.reshape(-1,3)]); n=nz*ny; i=lambda r,c:r*nz+c; F_=[]
    for r in range(ny-1):
        for c in range(nz-1): F_+=[(i(r,c),i(r,c+1),i(r+1,c+1),i(r+1,c)),(n+i(r,c),n+i(r+1,c),n+i(r+1,c+1),n+i(r,c+1))]
    for c in range(nz-1): F_+=[(i(0,c),n+i(0,c),n+i(0,c+1),i(0,c+1)),(i(ny-1,c),i(ny-1,c+1),n+i(ny-1,c+1),n+i(ny-1,c))]
    for r in range(ny-1): F_+=[(i(r,0),i(r+1,0),n+i(r+1,0),n+i(r,0)),(i(r,nz-1),n+i(r,nz-1),n+i(r+1,nz-1),i(r+1,nz-1))]
    return('wstowel',V,F_)
def ws_at(h,step,shrug=0.,edge=1.,into=None): D,P=ws_body(step,h if into is None else into,h,shrug); P,y=ws_arms(D,P,h,shrug,edge); D['wsh']=np.array([h,step]); return D,P,[ws_towel(y),WS_KIT]
WS_GO=.74      # he has stepped in by the time his hands are this far up
def wsrep(u): return ws_at(u,min(1.,u/WS_GO))      # hands at the start, feet level (0); stepped in, hands at the top (1). His foot goes first and his weight follows his hands
def ws_cloth(D,P,s='.R'):      # the towel gathered in one hanging hand: a little of it above the fist, the rest hanging in folds
    W_=D['wrist'+s]; H=HAND[s]; c=P[IDX['wrist'+s]]+W_@(H['hd']*H['len']*.98+H['pn']*2.3); nu,nq=40,26; a=np.linspace(0,2*np.pi,nu,endpoint=False); V=[]
    for q in np.linspace(0,1,nq):
        y=3.4-WS_HANG*q; g=ws_ez((q-.10)/.6); w=1.25+6.6*g+.5*np.exp(-((q-0.)/.05)**2); t=1.0+.8*g; r=1+.15*g*np.cos(a*5+.6)+.08*g*np.cos(a*3+1.); V.append(c+np.stack([w*np.cos(a)*r,np.full(nu,y)+g**2*(1.6*np.cos(a+.4)+2.2*np.cos(a*3+1.4)),t*np.sin(a)*r+.5*g*np.sin(a*0+3.*q)],1))
    V=np.concatenate(V+[np.array([c+[0,3.6,0],c+[0,3.4-WS_HANG-.1,0]])]); F_=[(r*nu+i,r*nu+(i+1)%nu,(r+1)*nu+(i+1)%nu,(r+1)*nu+i) for r in range(nq-1) for i in range(nu)]+[(nq*nu,(i+1)%nu,i) for i in range(nu)]+[(nq*nu+1,(nq-1)*nu+i,(nq-1)*nu+(i+1)%nu) for i in range(nu)]; return('wstowel',V,F_)
WS_HANG=37.      # how long the towel hangs, held in one hand, cm
def wsstand(u):      # stood tall in front of the wall, the towel in his near hand: breathed out (0), in (1)
    D,P=ws_body(); D['breath']=np.array(float(u)); P=su_hang(D,P,13.); return D,P,[ws_cloth(D,P),WS_KIT]
def wsflat(u): return ws_at(.22*ws_ez(u),0.,edge=0.)      # both palms flat on the towel: it slides up with them (1)
def wsroll(u): return ws_at(0.,0.,edge=ws_ez(u))      # the palms (0) rolled onto the edges of the hands, thumbs toward him (1)
WS_BAD=(.30,.70)      # where on the way up his shoulders start to creep, and where he stops and sees it
def wsshrug(u): h=ws_mix(WS_BAD,u); return ws_at(h,min(1.,h/WS_GO),shrug=ws_ez(u/.9))      # the mistake: his shoulders come up to his ears as his hands go up
def wsfix(u): h=ws_mix((WS_BAD[1],1.),max(0.,u-.4)/.6*ws_ez((u-.4)/.3)); return ws_at(h,1.,shrug=1-ws_ez(u/.55))      # his shoulders come down first, his hands staying where they are; then his little fingers reach on up
def ws_spots(D,P):      # places the marks need: ahead of the near toes on the floor, and the foot of the wall there; on the open wall beside the towel, level with his wrists, and at the start and the top; in the air behind the heel of his far hand, and close to it; the near hand's little-finger edge, wrist to tip; the top of the near shoulder, and the outside of the far one; the working shoulder; the skin over each shoulder blade
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; W_=P[IDX['wrist.R']]; F_=P[IDX['foot.R']]; y0=ws_stood()[1]; z=WS_TOWEL[0]+12.; S0=HEADS[IDX['upperarm01.R']]; B=HEADS[IDX['shoulder01.R']]; f=np.array([F_[0]+22.5,FL,F_[2]+1.5]); c,k=D['wrist.R'],HAND['.R']; H=X[ws_own('.R')]; f_=(H-W_)@c; e=lambda a:(lambda q:q[np.argmin(((q-W_)@c)@k['kn'])])(H[np.abs(f_@k['hd']-a)<1.])
    r={'wstoe':f,'wsfoot':np.array([WS_WALL-1.4,FL,f[2]]),'wsgo0':np.array([18.,FL,WS_FEET+13]),'wsgo1':np.array([18.+WS_STEP,FL,WS_FEET+13]),'wsnow':np.array([WS_WALL,W_[1]+4,z]),'wslow':np.array([WS_WALL,y0+WS_LOW+4,z]),'wstop':np.array([WS_WALL,y0+WS_HIGH+4,z]),'wsair':P[IDX['wrist.L']]+[-25.,-1.,0.],'wswall':P[IDX['wrist.L']]+[-7.,-1.,0.],'wsheel':e(1.5),'wsmid':e(8.),'wstip':e(15.5)}
    r.update({'wssho':near(S0+[0,6.,-3.]),'wsfar':near(HEADS[IDX['upperarm01.L']]+[-2.,3.,-7.]),'wsdelt':near(S0+[-2.,2.,7.])}); r.update({'wsblade'+m:near(np.array([-11.,51.,sg*8.])) for m,sg in(('R',1.),('L',-1.))}); return r
MOVES.update(wsrep=wsrep,wsstand=wsstand,wsflat=wsflat,wsroll=wsroll,wsshrug=wsshrug,wsfix=wsfix)
WS_TONE='#54708a'      # a dull blue, so that his hands stand out on it and it stands out on the wall
def ws_mat():      # towelling: no shine, a fine nap
    if 'mat' not in _WS:
        m=_WS['mat']=mat_principled('wstowel',hexc(WS_TONE),.95,0,.05); N,K_=m.node_tree.nodes,m.node_tree.links; t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=420.; t.inputs['Detail'].default_value=2.; c=N.new('ShaderNodeTexCoord'); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.35; b.inputs['Distance'].default_value=.002; K_.new(c.outputs['Object'],t.inputs['Vector']); K_.new(t.outputs['Fac'],b.inputs['Height']); K_.new(b.outputs['Normal'],N['Principled BSDF'].inputs['Normal'])
    return _WS['mat']
_ws_mk=make
def make(props,iron,chrome,pad):
    out=_ws_mk([p for p in props if p[0]!='wstowel'],iron,chrome,pad)
    for p in props:
        if p[0]=='wstowel': m=bpy.data.meshes.new('wstowel'); m.from_pydata(theirs(p[1]).tolist(),[],p[2]); m.validate(); m.shade_smooth(); o=bpy.data.objects.new('wstowel',m); sc.collection.objects.link(o); m.materials.append(ws_mat()); out.append(o)
    return out
WS_RIM=((8.8,45.0),(6.6,47.6),(5.4,50.6),(5.0,54.),(5.6,57.2),(7.4,59.4))      # the inner edge of his right shoulder blade, from its lower corner up: from the middle and up, in his body at rest, as the bone lies
WS_BLADE=(1.05,2.6,.4,1.5)      # how far that edge lifts the skin, cm, and how wide; how deep the furrow inside it, and how wide
def ws_blades(D,P,X):      # the edge of each shoulder blade under his skin, wherever the blade has turned to: without it his back is smooth and nothing shows them move
    if 'back' not in _WS:
        q=np.clip((-RESTB[:,0]-3.)/3.,0,1)*np.clip((RESTB[:,1]-37.)/6.,0,1)*np.clip((66.-RESTB[:,1])/6.,0,1)*(1-WB[:,[i for n,i in IDX.items() if n.startswith(('upperarm','lowerarm','head','neck'))]].sum(1).clip(0,1))
        for _ in range(4): q=.5*q+.5*nbr(q[:,None])[:,0]
        _WS['back']=q
    T=D['spine01']; c=P[IDX['spine01']]; Y=(X-c)@T; go=np.zeros(len(X)); hi,wi,lo,wo=WS_BLADE; t=np.linspace(0,len(WS_RIM)-1,40); rim=np.stack([np.interp(t,range(len(WS_RIM)),[r[j] for r in WS_RIM]) for j in(0,1)],1)
    for s,sg in(('.R',1.),('.L',-1.)):
        J=IDX['shoulder01'+s]; L=np.stack([np.full(len(rim),-6.),rim[:,1],sg*rim[:,0]],1); L=(((L-HEADS[J])@D['shoulder01'+s].T+P[J])-c)@T; L=L[:,1:]*[1,sg]; q=Y[:,1:]*[1,sg]; m=(_WS['back']>.01)&(q[:,1]>-3)
        d=np.linalg.norm(q[m][:,None]-L[None],axis=2); k=d.argmin(1); tg=np.gradient(L,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; o=q[m]-L[k]; side=np.sign(o[:,1]*tg[k,0]-o[:,0]*tg[k,1]); r=d.min(1)*side; fade=np.clip((len(rim)-1-k)/14.,0,1); go[m]+=fade*(hi*np.exp(-((r-1.3)/wi)**2)-lo*np.exp(-((r+1.5)/wo)**2))
    return X-(go*_WS['back'])[:,None]*T[:,0]
_ws_df=deform
def deform(D,P):
    X=_ws_df(D,P)
    if 'ws' not in D: return X
    X=armpit(D,P,ws_blades(D,P,su_fingers(D,P,X))); k=float(D['ws'][0])
    if k<=0: return X
    X=ac_trap({'ac':[k]},P,X); q=yt_neck()*k
    for _ in range(60): X=X+.6*q*(nbr(X)-X)
    return X      # shrugged, the muscle beside his neck heaps up and its skin is drawn smooth (arms.py, ytw.py)
