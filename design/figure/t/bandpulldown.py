# bandpulldown.py: the kneeling band pulldown, and two pieces of kit any exercise can use: a flat resistance band and a door. Read at the end of moves.py, after birddog.py (knelt on the mat), incline.py (the shut hand), facepull.py, wallslide.py (his shoulder blades under the skin) and catcow.py (deep knees). Every name of its own starts with bp.
# He kneels upright facing the door, +x, his knees at x=0. The band goes over a strap shut in at the top of the door, one end in each hand.
# ---- the band. bp_band(points, wide, thick, across) makes one from a middle line. bp_held gives the middle line and the thickness of a band that runs from two fists round one place: straight and taut, gathered in each fist, a short tail below it. The stretch is worked out from the length between the fists, and the band gets narrower and thinner by as much as it gets longer
BP_WIDE,BP_THICK=5.6,.42      # the band lying slack, cm
BP_REST=55.      # how much of it lies between the strap and each fist when it is slack, cm: held any nearer and it would sag
BP_TAIL=13.      # and how much hangs out below each fist, cm
BP_FIST=(2.7,2.3)      # gathered up inside a fist, how wide and thick, cm
BP_LOOP=(2.3,1.3)      # and where it goes round the strap
BP_TURN=1.7      # how tight it turns round the strap, cm
BP_STRAP=8.      # how far the strap reaches out of the door, cm
BP_TONE='#5fb4e6'; BP_WEB='#c9ced6'      # the band, and the strap
_BP={}
bp_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
bp_e=lambda x,a,b:bp_ez((x-a)/(b-a))
def bp_corner(p,r,step=.35):      # a line through points, each corner rounded to radius r
    out=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        u,v=unit(a-b),unit(c-b); h=np.arccos(np.clip(u@v,-1,1))/2; t=min(r/np.tan(h),.48*min(np.linalg.norm(a-b),np.linalg.norm(c-b))); q=t*np.tan(h); m=b+unit(u+v)*q/np.sin(h); x,y=b+u*t-m,b+v*t-m; w=np.pi-2*h
        out+=[m+(x*np.sin((1-k)*w)+y*np.sin(k*w))/np.sin(w) for k in np.linspace(0,1,max(3,int(q*w/step)))] if w>.02 else [b]
    return bp_even(np.array(out+[p[-1]]),step)
def bp_even(C,step): s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; n=max(3,int(s[-1]/step)); q=np.linspace(0,s[-1],n); return np.stack([np.interp(q,s,C[:,i]) for i in range(3)],1)
def bp_band(C,wide,thick,across,kind='bpband',m=28):      # C: its middle line; wide, thick: at each point; across: which way its width points at each point (or everywhere)
    C=np.asarray(C,float); n=len(C); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; A=np.broadcast_to(np.asarray(across,float),(n,3)); A=A-(A*T).sum(1)[:,None]*T; A=A/np.linalg.norm(A,axis=1)[:,None]; N_=np.cross(T,A); a=np.linspace(0,2*np.pi,m,endpoint=False); f=lambda x,p:np.sign(x)*np.abs(x)**p
    w,t=(np.broadcast_to(np.asarray(x,float),(n,))[:,None] for x in(wide,thick)); p=np.clip(.32+.68*(t/w-.12)/.5,.32,1.); x,y=f(np.cos(a)[None],p)*w/2,f(np.sin(a)[None],p)*t/2; V=(C[:,None]+x[...,None]*A[:,None]+y[...,None]*N_[:,None]).reshape(-1,3); V=np.concatenate([V,C[:1],C[-1:]])
    F_=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m)]+[(n*m,(j+1)%m,j) for j in range(m)]+[(n*m+1,(n-1)*m+j,(n-1)*m+(j+1)%m) for j in range(m)]; return(kind,V,F_)
def bp_held(top,hands,rest=BP_REST,tail=BP_TAIL,shut=1.):      # top: where the strap comes from (it reaches out towards his hands); hands: for each fist (its middle, which way its thumb end points), right hand first. shut: how far the fists have gathered it (0: it hangs free, see bp_hang). Gives the band, the strap, and what the checks need
    top=np.array(top,float); E_=[c+a*BP_KNUCK for c,a in hands]; mid=(E_[0]+E_[1])/2; d=unit(mid-top); c0=top+d*(BP_STRAP+BP_TURN); s=[]; W_=[]; info={}
    z=unit((E_[0]-E_[1])-((E_[0]-E_[1])@d)*d)
    for k,((c,a),e) in enumerate(zip(hands,E_)):
        zz=z*(1-2*k); h,L=(e-c0)@zz,(e-c0)@d; r=np.hypot(h,L); th=np.arctan2(L,h)-np.arccos(BP_TURN/r); tp=c0+BP_TURN*(np.cos(th)*zz+np.sin(th)*d); arc=[c0+BP_TURN*(np.cos(q)*zz+np.sin(q)*d) for q in np.linspace(-np.pi/2,th,9)]
        low=c-a*BP_KNUCK*.95; dn=np.array([0,-1.,0]); q=unit(-a*.8+dn); tl=[low+q*3.,low+q*3.+unit(q*.3+dn)*(tail-3.)]; C=bp_corner([*tl[::-1],low,e,tp],2.2); C=np.concatenate([C[:-1],np.array(arc)[::-1]]); C=bp_even(C,.4); s.append((C,e,low,tp,zz)); info[k]=dict(C=C,free=float(np.linalg.norm(e-tp)+BP_TURN*(th+np.pi/2)))
    lam=[max(1.,info[k]['free']/rest) for k in(0,1)]; out=[]
    for k,(C,e,low,tp,zz) in enumerate(s):
        g=1/np.sqrt(lam[k]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; at=lambda p:l[np.linalg.norm(C-p,axis=1).argmin()]; a0,a1,L=at(low),at(e),l[-1]; st=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); fist=shut*st((l-a0+4.5)/4.)*(1-st((l-a1-.3)/8.)); loop=st((l-L+13.)/10.); fr=1-np.maximum(fist,loop); go=np.where(l>(a0+a1)/2,g,1.)
        w=fr*BP_WIDE*go+fist*BP_FIST[0]+(1-fr-fist)*BP_LOOP[0]; t=fr*BP_THICK*go+fist*BP_FIST[1]+(1-fr-fist)*BP_LOOP[1]; t=np.maximum(t,BP_THICK*g)
        out.append((C,w,t,loop,zz)); info[k].update(stretch=lam[k],wide=float(BP_WIDE*g),slack=info[k]['free']<rest)
    A,B=out; C=np.concatenate([A[0][:-1],B[0][::-1]]); w,t,lo=(np.concatenate([A[i][:-1],B[i][::-1]]) for i in(1,2,3)); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; n_=unit(np.cross(z,d)); f=np.r_[np.ones(len(A[0])-1),np.ones(len(B[0]))]
    ac=(1-lo)[:,None]*z+lo[:,None]*n_*np.sign(n_[1] or 1.)      # flat to him along its length, on edge where it goes round the strap
    band=bp_band(C,w,t,ac); info['stretch']=lam; info['C']=C; info['w']=np.maximum(w,t); info['apex']=c0-d*BP_TURN; info['top']=top
    return band,bp_strap(top,info['apex'],d,z),info
def bp_strap(top,at,d,z,r=1.55,wide=2.6):      # a webbing strap out of the top of the door, its loop round the band
    n=np.cross(z,d); L=(at-top)@d; q=np.linspace(-2.25,2.25,19); ring=[at+r*(np.cos(x)*d+np.sin(x)*n) for x in q]; back=top-d*.5; C=bp_corner([back+n*-.12,ring[0]-d*1.2+n*.55,*ring,ring[-1]-d*1.2-n*.55,back+n*.12],.6,.25); return bp_band(C,wide,.22,z,'bpstrap',16)
BP_STOP=(3.2,11.)      # the strap's stopper, a foam roll that can't come through the gap over a shut door: its radius and length, cm
def bp_stop(lift):      # in the open door's own place, seen along its edge: where the stopper is, from resting on the door's top (1) to hanging behind it (0), and the strap from it to the front of the door
    y=FL+BP_LEAF[2]; x=BP_DOOR+BP_SET; W=bp_corner([np.array(p,float) for p in((x+2.,y+BP_STOP[0]+.5,0),(x+8.,y+BP_STOP[0]+.5,0),(x+8.,y-7,0))],3.); c=W[int(round((1-lift)*(len(W)-1)))]
    return c,[c,np.array([min(x+4.5,c[0]),y+.45,0]),np.array([x-1.4,y+.45,0])]
bp_long=lambda p:float(sum(np.linalg.norm(b-a) for a,b in zip(p,p[1:])))
def bp_slip(lift): return bp_long(bp_stop(0.)[1])-bp_long(bp_stop(lift)[1])      # how much lower the band hangs in front while the stopper isn't behind the door yet
def bp_over(ang=0.,lift=0.):      # the rest of the strap: over the top edge of the door, its stopper behind, so the shut door holds it. ang: how far open the door stands
    R=ry(ang); c=np.array([BP_DOOR+BP_SET+4,0,BP_LEAF[0]]); o,q=bp_stop(lift); q=q+[q[-1]-[0,1.65+bp_slip(lift),0]]; to=lambda p:R@(p-c)+c; return bp_band(bp_corner([to(p) for p in q],.5,.2),2.6,.3,R[:,2],'bpstrap',16)
def bp_roll(ang=0.,lift=0.):      # the stopper itself
    R=ry(ang); c=np.array([BP_DOOR+BP_SET+4,0,BP_LEAF[0]]); o=R@(bp_stop(lift)[0]-c)+c; r,l=BP_STOP; q=np.linspace(-1,1,41); w=2*r*(1-np.clip((np.abs(q)-.78)/.22,0,1)**2*.45); return bp_band(o+np.outer(q*l/2,R[:,2]),w,w,R[:,0],'bpstop',28)
BP_KNUCK=4.7      # how far along a fist it is from the middle to where the band leaves it, over the first finger, cm
# ---- the door: ('bpdoor', where the wall's face is along x, how far open it stands, degrees). It is shut unless told; it opens away from him, its hinges on his left
BP_LEAF=(-41.,41.,203.)      # the leaf: from, to, and how high, cm
BP_SET=5.      # how far back in the wall the leaf is: a door that opens away from you sits deep in its frame
BP_COL={'bpstop':('#e9edf0',.7),'bpdoor':('#8b97a3',.55),'bpframe':('#66727e',.6),'bpknob':('#d6dbe0',.3)}
BP_FAR=(-300.,-120.); BP_NEAR=420.      # where the wall fades into the dark beyond the door, and how far it comes the other way, past the picture's edge, along z
BP_KINDS=('bpband','bpstrap','bpwall','dwwall',*BP_COL)      # these keep their own colours whatever the scheme (tones.py)
def bp_mat(n):
    if n not in _BP:
        if n=='bpband': _BP[n]=mat_principled(n,hexc(BP_TONE),.5,0,.35)
        elif n=='bpwall':      # calf.py's wall, with its own fade
            global WC_FADE
            was,WC_FADE=(WC_FADE,_WC.pop('mat',None)),BP_FAR; _BP[n]=wc_wallmat(); _BP[n].name=n; WC_FADE=was[0]; _WC.pop('mat'); was[1] and _WC.update(mat=was[1])
        elif n=='bpstrap': _BP[n]=mat_principled(n,hexc(BP_WEB),.8,0,.1)
        else: _BP[n]=mat_principled(n,hexc(BP_COL[n][0]),BP_COL[n][1],0,.25)
    return _BP[n]
def bp_door(x,ang=0.):
    z0,z1,h=BP_LEAF; wl,fr,dr,kn=(bp_mat(n) for n in('bpwall','bpframe','bpdoor','bpknob')); y=FL; out=[]; T=WC_THICK
    out+=box((x,y,-310.),(x+T,y+265,z0-3),wl,.3)+box((x,y,z1+3),(x+T,y+265,BP_NEAR),wl,.3)+box((x,y+h+3,z0-3),(x+T,y+265,z1+3),wl,.05)      # the wall round it
    for o in out: o.modifiers.clear(); o.data.shade_flat()      # one flat face, with no line where its pieces meet
    out+=box((x-1.4,y,-310.),(x+1,y+9,z0-10),wl,.5)+box((x-1.4,y,z1+10),(x+1,y+9,BP_NEAR),wl,.5)
    for a,b in((z0-10,z0-1.),(z1+1.,z1+10)): out+=box((x-1.8,y,a),(x+T,y+h+1.,b),fr,.5)      # its frame
    out+=box((x-1.8,y+h+1.,z0-10),(x+T,y+h+10,z1+10),fr,.5)
    X=x+BP_SET; lf=box((X,y+.8,z0),(X+4,y+h,z1),dr,.3); s,r=11.,1.1      # the leaf: a slab, with its rails and stiles standing proud, so there are two sunk panels
    for a,b,c,d in((.8,h,z0,z0+s),(.8,h,z1-s,z1),(h-s,h,z0+s-1,z1-s+1),(.8,22.,z0+s-1,z1-s+1),(88.,103.,z0+s-1,z1-s+1)): lf+=box((X-r,y+a,c),(X+1,y+b,d),dr,.45)
    zk=z1-6.; hy=y+95.; lf+=box((X-r-.7,hy-9,zk-2),(X-r+.4,hy+7,zk+2),kn,.35)+box((X-r-5.2,hy-.9,zk-.9),(X-r,hy+.9,zk+.9),kn,.5)+box((X-r-5.6,hy-1.,zk-12.5),(X-r-3.7,hy+1.,zk+1.),kn,.7)      # its handle
    if ang:
        c=np.array([X+4,0,z0]); R=ry(ang)
        for o in lf:
            for q in o.modifiers: q.show_render=True
            v=np.array([p.co[:] for p in o.data.vertices])+np.array(o.location); w=theirs((ours(v)-c)@R.T+c); o.location=(0,0,0)
            for p,g in zip(o.data.vertices,w): p.co=g
            o.data.update()
    for o in out+lf: o.visible_shadow=False
    return out+lf
_bp_mk=make
def make(props,iron,chrome,pad):
    mine=('bpband','bpstrap','bpstop','bpdoor'); out=_bp_mk([p for p in props if p[0] not in mine],iron,chrome,pad)
    for p in props:
        if p[0]=='bpdoor': out+=bp_door(*p[1:])
        elif p[0] in mine: m=bpy.data.meshes.new(p[0]); m.from_pydata(theirs(p[1]).tolist(),[],p[2]); m.validate(); m.shade_smooth(); o=bpy.data.objects.new(p[0],m); sc.collection.objects.link(o); m.materials.append(bp_mat(p[0])); out.append(o)
    return out
# ---- his body, knelt upright on the mat: the bird dog's knees, shins and feet
BP_DOOR=72.      # the wall's face ahead of his knees, cm: a little way back from the door
BP_TOP=np.array([BP_DOOR+BP_SET-1.3,FL+BP_LEAF[2]-.4,0.])      # where the strap comes out over the top of the door
BP_KIT=[('mat',-78,42,34),('bpdoor',BP_DOOR)]
BP_NECK=(2.,4.)      # his head goes back a little as he looks up along the band, degrees
def bp_body(lean=0.,dx=0.,look=0.,lb=0.):      # lean: his trunk forward (back is less than 0); dx: his hips ahead of his knees, cm; look: up along the band (1); lb: his lower back hollowed too, degrees
    g=bd_places(); D,P=bd_body(lean,g,dx,dp=lb*.6,dl=lb*.3,ne=BP_NECK[0]*look,he=BP_NECK[1]*look); D['bd']=np.ones(1); D['bp']=np.zeros(1)
    for s in('.R','.L'): P=bd_leg_at(D,P,s,g['knee'][s],g['ankle'][s],g['ft'])
    return D,P
# ---- his arms. The wrist goes straight from where it is at the top to where it is at the bottom, and the elbow from ahead of him down to his side
BP_REACH=(33.,47.)      # at the top: how far forward of straight up his arm points, and how bent the elbow joint is, degrees (what looks straight is 32)
BP_WZ=(19.,23.)      # each wrist from the middle, at the top and at the bottom, cm
BP_LOW=((5.,20.),130.)      # at the bottom: how far his upper arm points ahead of hanging, and out to the side; the elbow joint's bend, degrees
BP_POLE=((.62,-.5,.62),(-.1,-1.,.28))      # which way his elbow goes, at the top and at the bottom
BP_BLADE=((-7.,9.),(14.,-9.))      # his collarbones: how far back round his ribs and up, at the top and at the bottom, degrees
BP_GIRD=(.34,.22)
BP_COCK=(30.,24.)      # how far his wrist is tipped so that the fist leans to the band, degrees
bp_mix=lambda v,t:np.asarray(v[0],float)+(np.asarray(v[1],float)-np.asarray(v[0],float))*t
def bp_ends():      # where the wrist is from the shoulder joint, at the top and at the bottom, in his own upright trunk: worked out once, for the right arm
    if 'ends' not in _BP:
        S0,E0,W0=(HEADS[IDX[b+'.R']] for b in('upperarm01','lowerarm01','wrist')); l1,l2=np.linalg.norm(E0-S0),np.linalg.norm(W0-E0); f,b=np.radians(BP_REACH); r=np.sqrt(l1*l1+l2*l2+2*l1*l2*np.cos(b)); top=r*np.array([np.sin(f),np.cos(f),0.])
        (a,o),c=np.radians(BP_LOW[0]),np.radians(BP_LOW[1]); d1=np.array([np.sin(a)*np.cos(o),-np.cos(a)*np.cos(o),np.sin(o)]); q=np.pi-c+a; d2=np.array([np.sin(q),np.cos(q)*1.,0.]); low=d1*l1+unit(d2)*l2; _BP['ends']=(top,low)
    return _BP['ends']
def bp_arms(D,P,u,ax=None):      # u: arms up (0), pulled down (1). Gives each fist: its middle and which way its thumb end points
    top,low=bp_ends(); T=D['spine01']; h=[]
    for s,sg in(('.R',1.),('.L',-1.)):
        m=np.array([1,1,sg]); pole=T@(unit(bp_mix(BP_POLE,bp_e(u,0.,.9)))*m)
        for _ in range(12):
            bk,up=bp_mix(BP_BLADE,u); S_=P[IDX['upperarm01'+s]]; wr=S_+T@(bp_mix((top,low),u)*m); q=T.T@(wr-P[IDX['spine01']]); q[2]=sg*bp_mix(BP_WZ,u); wr=P[IDX['spine01']]+T@q
            H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); P=arm_set(D,P,s,unit(k-H),unit(wr-k),float(bp_mix(BP_GIRD,u))); P=yt_girdle(D,P,s,float(bk),float(up))
        P,c=bp_grip(D,P,s,float(bp_mix(BP_COCK,u))); h.append(c)
    return P,h
def bp_grip(D,P,s,cock,to=BP_TOP,g=1.):      # his hand round the band, palm facing in, the fist leaning to where the band comes from; g: open (0), shut (1)
    fw=unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]]); sg=1. if s=='.R' else -1.; back=unit(np.cross(np.array([0,0,1.]),fw)); back=unit(back-(back@fw)*fw); c=np.radians(cock); ax=np.cos(c)*back+np.sin(c)*fw; G_,m,a=ip_shut(s); W_=basis(ax,fw)@basis(a,HAND[s]['hd']).T
    for n,q in tr_hand(s,g).items(): D[n+s]=W_@q
    settle(D,P,s); P=fk(D,P[IDX['root']]); return P,(P[IDX['wrist'+s]]+W_@m,W_@a)
def bp_kit(h,top=BP_TOP): b,s,i=bp_held(top,h); _BP['now']=i; return [b,s]+BP_KIT+[bp_over()]
def bppull(u):      # the rep: arms up, the band slightly tight (0), elbows at his sides (1)
    D,P=bp_body(look=1-.6*u); P,h=bp_arms(D,P,u); D['bp']=np.array([u]); return D,P,bp_kit(h)
# ---- before the rep: the band hanging from the door, how he comes up tall, takes hold and comes back until it is slightly tight
BP_HANG=(np.array([-.14,-1.,0.]),9.)      # which way it hangs out of the door, and how far its ends hang from the middle, cm
def bp_hang(top=BP_TOP,turn=EYE3):      # where the two fists would be on the band as it hangs: their middles, and up along it. turn: with the door, as it swings
    d=turn@unit(BP_HANG[0]); c0=top+d*(BP_STRAP+BP_TURN); h=[]
    for sg in(1.,-1.): e=c0+unit(d*BP_REST+turn@np.array([0,0,sg*BP_HANG[1]]))*BP_REST*1.002; a=unit(c0-e); h.append((e-a*BP_KNUCK,a))
    return h
def bp_hung(top=BP_TOP,ang=0.,lift=0.): b,s,i=bp_held(top,bp_hang(top,ry(ang)),shut=0.); _BP['now']=i; return [b,s,BP_KIT[0],('bpdoor',BP_DOOR,ang),bp_over(ang,lift),bp_roll(ang,lift)]
BP_SAT=(47.,14.)      # sat back: how far his thighs lean back from upright, and his trunk forward, degrees
def bpsit(u):      # sat back towards his heels, arms by his sides (0), up tall on his knees (1)
    w=1-bp_ez(u); D,P=bp_body(BP_SAT[1]*w,-min(SEG.values())*np.sin(np.radians(BP_SAT[0]*w)),look=.5*u); P=su_hang(D,P,13.); return D,P,bp_hung()
BP_GO=(17.,7.)      # reaching for the band: how far his trunk leans forward, degrees, and his hips come ahead of his knees, cm
BP_TIP=28.      # how far his fists lean back from the hanging band as they take it, degrees: square to it, his wrists bent 60
BP_SHUT=(.42,.56)      # his hands are on it, and shut, this far through
def bptake(u):      # up tall, arms by his sides (0); he leans in and takes the band where it hangs; and comes back upright with it, which draws it slightly tight (1)
    a,b=BP_SHUT; w=bp_e(u,0.,a)*(1-bp_e(u,b,.97)); D,P=bp_body(BP_GO[0]*w,BP_GO[1]*w,look=.5+.5*bp_e(u,0.,a)); g=bp_e(u,a-.04,b); E={k:v.copy() for k,v in D.items()}; Q=su_hang(E,P.copy(),13.); D1={k:v.copy() for k,v in D.items()}; h1=bp_hang(); c0=BP_TOP+unit(BP_HANG[0])*(BP_STRAP+BP_TURN); out=[]; to_=[]; up=bp_e(u,b,1.)
    if up>0: F={k:v.copy() for k,v in D.items()}; R,h2=bp_arms(F,P.copy(),0.)
    for i,(s,sg) in enumerate((('.R',1.),('.L',-1.))):
        c,a_=h1[i]; e=c+a_*BP_KNUCK; at_=rz(BP_TIP)@a_; c=e-at_*BP_KNUCK; W1=basis(np.array([.93,.30,-.12*sg]),np.array([.1,0,-sg]))@basis(HAND[s]['hd'],HAND[s]['pn']).T; G_,m,ha=ip_shut(s); W1=aim(EYE3,W1@ha,at_)@W1; to_.append((c,at_))
        if u<a: r=bp_e(u,.02,a); H=P[IDX['upperarm01'+s]]; w0,w1=Q[IDX['wrist'+s]],c-W1@m; wr=w0+(w1-w0)*r+np.array([-3.,-2.,6.*sg])*np.sin(np.pi*r); W_=slerp(E['wrist'+s],W1,bp_e(u,.05,a-.02)); pole=unit(np.array([-.5,-.6,.35*sg])*(1-r)+np.array([-.1,-1.,.5*sg])*r)
        elif up<=0: wr,W_,pole=c-W1@m,W1,np.array([-.1,-1.,.5*sg])
        else:      # with the band: its length grows evenly from slack to slightly tight, so it never sags on the way
            W2=F['wrist'+s]; e2=h2[i][0]+h2[i][1]*BP_KNUCK; W_=slerp(W1,W2,up); r1,r2=e-c0,e2-c0; l1,l2=np.linalg.norm(r1),np.linalg.norm(r2); d_=slerp(EYE3,aim(EYE3,r1,r2),up)@unit(r1); e_=c0+d_*(l1+(l2-l1)*up); wr=e_-W_@(ha*np.sign(ha@HAND[s]['kn']))*BP_KNUCK-W_@m; S2,E2,A2=(R[IDX[q+s]] for q in('upperarm01','lowerarm01','wrist')); pole=unit(np.array([-.1,-1.,.5*sg])*(1-up)+unit(E2-(S2+A2)/2)*up)
        bk,ub=bp_mix(((0.,0.),BP_BLADE[0]),max(up,.6*bp_e(u,.1,a))); gi=float(bp_mix((.3,BP_GIRD[0]),up))
        for _ in range(12): H,E_,A=(P[IDX[q+s]] for q in('upperarm01','lowerarm01','wrist')); k=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); P=arm_set(D,P,s,unit(k-H),unit(wr-k),gi); P=yt_girdle(D,P,s,float(bk),float(ub))
        o=easy_hand(s); t=tr_hand(s,g)
        for n,q in t.items(): D[n+s]=W_@q
        if u<a-.04:
            z=bp_e(u,.05,.3); 
            for n in t:
                if n!='wrist': D[n+s]=W_@slerp(E['wrist'+s].T@E[n+s],t[n],z)
        settle(D,P,s); P=fk(D,P[IDX['root']]); out.append((P[IDX['wrist'+s]]+W_@m,W_@ha))
    if u<b: h=[(p+(q-p)*g,unit(v+(w_-v)*g)) for (p,v),(q,w_) in zip(h1,to_)]; b_,s_,i_=bp_held(BP_TOP,h,shut=g); _BP['now']=i_; return D,P,[b_,s_]+BP_KIT+[bp_over()]      # it is gathered into his hands as they shut
    return D,P,bp_kit(out)
# ---- the check for nicks: knelt up tall, the band drawn out between his hands in front of his chest
BP_LOOK=(35.,-13.,(15.,23.))      # how far ahead of his shoulder joints and above them his fists are, and each from the middle, before and after he draws it out, cm
def bpnick(u):
    D,P=bp_body(4.,0.,look=0.); w=bp_ez(u); h=[]
    for n,a in(('neck01',4.),('neck02',9.),('neck03',14.),('head',19.)): D[n]=rz(-a)@D[n]      # he looks at it
    P=fk(D,P[IDX['root']]); S_=bd_mid(P,'upperarm01')
    for s,sg in(('.R',1.),('.L',-1.)):
        G_,m,a=ip_shut(s); W_=basis(np.array([.25,.12,-sg]),np.array([.90,.35,-.1*sg]))@basis(a,HAND[s]['hd']).T; c=S_+np.array([BP_LOOK[0],BP_LOOK[1],sg*bp_mix(BP_LOOK[2],w)]); wr=c-W_@m; pole=np.array([-.3,-1.,.75*sg])
        for _ in range(12): H,E_,A=(P[IDX[q+s]] for q in('upperarm01','lowerarm01','wrist')); k=ik2(H,wr,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); P=arm_set(D,P,s,unit(k-H),unit(wr-k),.25)
        for n,q in tr_hand(s,1.).items(): D[n+s]=W_@q
        settle(D,P,s); P=fk(D,P[IDX['root']]); h.append((P[IDX['wrist'+s]]+W_@m,W_@a))
    return D,P,[bp_between(h),BP_KIT[0]]
BP_SPARE=34.      # how much band hangs out of each fist while he looks it over, cm
def bp_between(h,rest=19.):      # a piece of band from one fist straight to the other, their thumb ends towards each other, a tail out of each
    pts=[]
    for k,(c,a) in enumerate(h): low=c-a*BP_KNUCK*.95; dn=np.array([0,-1.,0]); q=unit(-a+dn*.35); p=[low+q*3.+unit(q*.12+dn)*BP_SPARE,low+q*3.,low,c+a*BP_KNUCK]; pts+=p if k==0 else p[::-1]
    C=bp_corner(pts,2.6); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; at=lambda p:l[np.linalg.norm(C-p,axis=1).argmin()]; st=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); free=np.linalg.norm(pts[3]-pts[4]); lam=max(1.,free/rest); g=np.ones(len(l)); fist=np.zeros(len(l)); inn=(l>at(pts[2]))&(l<at(pts[5])); g[inn]=1/np.sqrt(lam)
    for a0,a1 in((at(pts[2]),at(pts[3])),(at(pts[4]),at(pts[5]))): fist=np.maximum(fist,st((l-a0+4.)/4.)*(1-st((l-a1)/4.)))
    w=(1-fist)*BP_WIDE*g+fist*BP_FIST[0]; t=np.maximum((1-fist)*BP_THICK*g+fist*BP_FIST[1],BP_THICK*g); _BP['now']=dict(C=C,w=np.maximum(w,t),stretch=[lam,lam],line=(pts[3],pts[4]),free=float(free)); T=np.gradient(C,axis=0); return bp_band(C,w,t,np.cross(np.array([1.,-.35,0]),T))      # its flat to the front all the way, tails too
# ---- the door shutting on the strap, before he kneels: no one in the picture
BP_AJAR=52.
def bpshut(u,lift=0.):      # the door stood open, away from him, the band over the top of it (0); shut (1)
    a=_BP['ajar']=BP_AJAR*(1-bp_ez(u)); _BP['lift']=lift; D,P=bpsit(0.)[:2]; P=fk(D,P[IDX['root']]+np.array([-3000.,0,0])); hinge=np.array([BP_DOOR+BP_SET+4,0,BP_LEAF[0]]); t=ry(a)@(BP_TOP-[0,bp_slip(lift),0]-hinge)+hinge; return D,P,[p for p in bp_hung(t,a,lift) if p[0]!='mat']
def bphook(u): return bpshut(bp_e(u,.5,1.),1-bp_ez(u/.42))      # the stopper on top of the open door (0), dropped behind it (.42), and the door shut (1)
def bpbare(u): D,P,k=bpshut(1.); return D,P,[p for p in k if p[0] not in('bpband','bpstrap','bpstop')]      # the shut door, nothing on it yet
# ---- the mistake: his whole body leans back to help the pull
BP_BACK=(-30.,-8.,14.)      # his trunk, degrees; his hips behind his knees, cm; his lower back hollowed, degrees
def bplean(u):      # arms up, upright (0); pulled down by leaning back (1)
    w=bp_e(u,.05,.95); D,P=bp_body(BP_BACK[0]*w,BP_BACK[1]*w,look=1-.6*u,lb=BP_BACK[2]*w); P,h=bp_arms(D,P,.92*u); D['bp']=np.array([u]); return D,P,bp_kit(h)
MOVES.update(bppull=bppull,bpsit=bpsit,bptake=bptake,bpnick=bpnick,bpshut=bpshut,bphook=bphook,bpbare=bpbare,bplean=bplean)
_bp_df=deform
def deform(D,P):      # over the bird dog's whole fingers and smooth armpits: his shoulder blades under the skin, the point of a bent elbow, thigh and calf folded flat when he sits back
    X=_bp_df(D,P)
    if 'bp' not in D: return X
    X=ws_blades(D,P,X)
    for s in('.R','.L'):
        H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); u,f=unit(E_-H),unit(A-E_); k=bp_ez((np.degrees(np.arccos(np.clip(u@f,-1,1)))-60)/60)
        if k: t=unit(.55*u-f); v=X-E_; g=v@t; m=np.exp(-(np.linalg.norm(v-g[:,None]*t,axis=1)/TR_TIPS[1])**2)*np.clip(g/2,0,1)*(np.linalg.norm(v,axis=1)<14); X=X+(TR_TIPS[0]*k*m)[:,None]*t
    return cc_fold(D,P,X)
def bp_spots(D,P):      # places the marks need: each fist, elbow, shoulder, hip and knee, his ear; the lats on each side, the inner edge of each shoulder blade and the spine between them; his stomach and seat; along his side from the shoulder to the hip; the strap; the ends of the band he checks; the floor at his knees and at the door; the door's free edge
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; i=_BP.get('now',{}); r={}; H=HEADS; T=D['spine01']
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)):
        a=H[IDX['upperarm01'+s]]; c=P[IDX['wrist'+s]]+D['wrist'+s]@ip_shut(s)[1]; r.update({'bph'+n:c,'bpe'+n:P[IDX['lowerarm01'+s]],'bps'+n:P[IDX['upperarm01'+s]],'bpk'+n:P[IDX['lowerleg01'+s]],'bpp'+n:P[IDX['upperleg01'+s]],'bplat'+n:near(np.array([a[0]-7.,a[1]-17.,sg*15.])),'bpblade'+n:near(np.array([-11.,51.,sg*8.])),'bpspine'+n:near(np.array([-11.,46.,sg*2.5])),'bptrap'+n:near(a+np.array([-2.,7.,-sg*5.]))})
    h=(P[IDX['upperleg01.R']]+P[IDX['upperleg01.L']])/2; k=(P[IDX['lowerleg01.R']]+P[IDX['lowerleg01.L']])/2; u=(P[IDX['upperarm01.R']]+P[IDX['upperarm01.L']])/2; r.update({'bpear':P[IDX['head']]+D['head']@np.array([0,5.,8.]),'bpbelly':P[IDX['spine04']]+D['spine04']@np.array([11.,0,0]),'bpseat':near(H[IDX['upperleg01.R']]+np.array([-13.,-4.,0.])),'bpk':k,'bpup':u,'bpmid':h,'bpkf':np.array([k[0]+5.,FL,20.]),'bpdf':np.array([BP_DOOR,FL,20.]),'bpstrap':i.get('apex',BP_TOP),'bpend':i['C'][len(i['C'])//7] if 'C' in i else BP_TOP,'bptop':i.get('top',BP_TOP)})
    if 'line' in i: r.update({'bpn0':i['line'][0],'bpn1':i['line'][1]})
    g=_BP.get('ajar',0.); q=np.array([BP_DOOR+BP_SET+4,0,BP_LEAF[0]]); r['bpstop']=ry(g)@(bp_stop(_BP.get('lift',0.))[0]-q)+q; r['bpedge']=ry(g)@(np.array([BP_DOOR+BP_SET,FL+60.,BP_LEAF[1]])-q)+q; return r
BP_ALL=('bppull','bpsit','bptake','bpnick','bpshut','bpbare','bphook','bplean')
