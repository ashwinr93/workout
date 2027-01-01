# nordic.py: the Nordic hamstring curl. Read at the end of moves.py, after barbell.py (bbl_turned), birddog.py (how shins and feet lie, the flat hand), catcow.py (cc_arm, a stomach without folds) and planktaps.py (the flat back). Every name of its own starts with nrd.
# He faces +x and kneels on a cushion, his knees at x=0. Shins, feet, cushion and the bar over his ankles never move. Everything above the knees is made once, kneeling tall, and turned about his knee joints as one piece: that only his knees bend is how he is built and not something to keep true by hand.
NRD_CUSH=(-25.,14.,23.,8.5)      # the cushion: from, to (along him), half its width, how thick, cm
NRD_SINK=2.4      # how far his knees go into it, cm
NRD_OFF=.5      # his shoulder joints this far ahead of the straight line through knees and hips, cm
NRD_NECK=(-7.,-12.)      # neck and head against that line, degrees up
NRD_BLADE=7.      # his shoulder blades a little apart
NRD_LOW=84.      # how far he has leaned at the bottom, degrees from upright
NRD_WRX=-9.      # where each hand lands: its wrist from under his shoulder joint at the bottom, cm ahead
NRD_WRZ=3.      # and how far out
NRD_SOFT=1.5      # the arms as the hands land: how much shorter than long, cm
NRD_ELB=(30.,38.)      # how far out his elbows point, ready and at the bottom, degrees
NRD_READY=(18.,-9.,0.)      # the hands in front of his chest: each wrist from its shoulder joint, in his trunk's frame: ahead, up, out
NRD_TILT=14.      # and how far the fingers tip forward there, degrees: nearer in line with the forearm than a flat palm
NRD_GO=(34.,10.)      # the lean at which the hands start for the floor on the way down, and at which they are back in front of his chest on the way up, degrees: pushed off at speed they would fly back otherwise
NRD_PAD=(6.,21.,-38.5,.7)      # the thick pad round the bar: its radius, half its length, where it lies along his shins, how far it presses in, cm
NRD_BAR=(57.,3,4.6,90.)      # half the bar's bare length; how many plates on each side and how thick each; half the whole bar, cm
_NRD={}
nrd_e=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
nrd_mid=lambda P,b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2
def nrd_places():      # where knees and ankles are: as on the bird dog's mat, his knees lifted by the cushion and his feet still on the floor
    if 'at' not in _NRD:
        g=bd_places(); up=NRD_CUSH[3]-NRD_SINK; ky,ay=g['ky']+up,g['ay']; l=np.hypot(g['ax'],g['ay']-g['ky']); ax=-np.sqrt(l*l-(ky-ay)**2); _NRD['at']=dict(ky=ky,ay=ay,ax=ax,ft=g['ft'],knee={s:np.array([0,ky,sg*BD_KNEE]) for s,sg in(('.R',1.),('.L',-1.))},ankle={s:np.array([ax,ay,sg*BD_KNEE]) for s,sg in(('.R',1.),('.L',-1.))})
    return _NRD['at']
NRD_LEGS=[b+s for b in('lowerleg01','lowerleg02','foot') for s in('.R','.L')]
def nrd_trunk(b):      # his trunk leaned b degrees, the hollow of his standing back taken out as in the plank
    D=bd_trunk(b,ne=NRD_NECK[0],he=NRD_NECK[1]); a=np.cumsum(np.array(CC_FLAT)*PK_FLAT)
    for n,x in zip(CC_CHAIN,a): D[n]=rz(-x)@D[n]
    for s in('.R','.L'): D['pelvis'+s]=rz(-a[0])@D['pelvis'+s]
    return D
def nrd_up():      # how his trunk leans for knees, hips and shoulders to be one straight line, worked out once
    if 'tr' not in _NRD:
        def off(b): P=fk(nrd_trunk(b),np.zeros(3)); return (nrd_mid(P,'upperarm01')-nrd_mid(P,'upperleg01'))[0]
        _NRD['tr']=halve(-25.,25.,16,lambda b:off(b)>NRD_OFF); print('LOG nordic: his trunk leans',round(_NRD['tr'],1))
    return _NRD['tr']
def nrd_body(a,fold=0.):      # leaned a degrees forward from the knees; fold: the mistake, his trunk bent further forward at the hips, degrees
    g=nrd_places(); D=nrd_trunk(nrd_up()+fold)
    P=fk(D,np.zeros(3)); h=nrd_mid(P,'upperleg01'); L=min(SEG.values()); hz=abs(P[IDX['upperleg01.R']][2]); P=fk(D,P[IDX['root']]+np.array([0,g['ky']+np.sqrt(L*L-(hz-BD_KNEE)**2),0])-h)
    for s in('.R','.L'): P=bd_leg_at(D,P,s,g['knee'][s],g['ankle'][s],g['ft'])
    M=rz(-a); K0=np.array([0,g['ky'],0]); r=K0+M@(P[IDX['root']]-K0)
    for n in D:
        if n not in NRD_LEGS: D[n]=M@D[n]
    D['nrd']=np.ones(1); return D,fk(D,r)
NRD_OPEN=.6      # how near his open hand is to one laid flat: with the bird dog's loose fingers, hands held up ready hung like paws
def nrd_open(s): e,(F,_,_)=easy_hand(s,*BD_OPEN),bd_flat(s); return {n:slerp(e[n],F[n],NRD_OPEN) for n in F}
def nrd_floor():      # where his hands land, and the lean at which they do: arms all but long
    if 'floor' not in _NRD:
        D,P=nrd_body(NRD_LOW); y=FL+bd_flat('.R')[2]-BD_HGIVE; S_=P[IDX['upperarm01.R']]; w={s:np.array([S_[0]+NRD_WRX,y,sg*(abs(S_[2])+NRD_WRZ)]) for s,sg in(('.R',1.),('.L',-1.))}
        far=lambda a:np.linalg.norm(nrd_body(a)[1][IDX['upperarm01.R']]-w['.R'])<=long_arm(HEADS,'.R')-NRD_SOFT; ac=halve(30.,NRD_LOW,16,far); _NRD['floor']=(w,ac); D,P=nrd_body(NRD_LOW); X=_nrd_df(D,P); print('LOG nordic: hands land at',w['.R'].round(1),'when he has leaned',round(ac,1),'of',NRD_LOW,'| lowest skin of his trunk at the bottom',round(float(X[WB[:,[IDX[b] for b in CC_CHAIN[:6]]].sum(1)>.5][:,1].min()-FL),1),'of his face',round(float(X[WB[:,IDX['head']]>.5][:,1].min()-FL),1),'cm')
    return _NRD['floor']
def nrd_arms(D,P,a,go=NRD_GO[0]):      # ready in front of his chest, going to the floor as he nears it, and flat on it from then on, his elbows bending with him
    W_,ac=nrd_floor(); k=nrd_e((a-go)/(ac-go)); T=D['spine01']
    for s,sg in(('.R',1.),('.L',-1.)):
        F,W0,_=bd_flat(s); Wf=ry(BD_YAW*sg)@W0; Wr=T@rz(90.-NRD_TILT)@Wf; E_=nrd_open(s); S_=P[IDX['upperarm01'+s]].copy(); w1=S_+T@(np.array(NRD_READY)*[1,1,sg]); wr=w1+(W_[s]-w1)*k; lim=long_arm(P,s)-NRD_SOFT*.5
        for _ in range(4):
            d=wr-P[IDX['upperarm01'+s]]; r=np.linalg.norm(d); wr=P[IDX['upperarm01'+s]]+d*min(1.,lim/r) if a<ac else wr; P=cc_arm(D,P,s,wr,bd_pole(D,s,NRD_ELB[0]+(NRD_ELB[1]-NRD_ELB[0])*k),NRD_BLADE*k,BD_GIRD)
        H_=slerp(Wr,Wf,k)
        for n in F: D[n+s]=H_@slerp(E_[n],F[n],nrd_e((k-.3)/.7))
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
NRD_HANG=(4.,3.,1.5)      # kneeling tall with his hands down: each wrist ahead of its shoulder joint, out from it, and how far short of straight the arm is, cm
def nrd_hands(D,P,u):      # his hands from beside his thighs (0) to ready in front of his chest (1), the forearms folding up ahead of him
    W_,_=nrd_floor(); k=nrd_e(u); f,o,sh=NRD_HANG
    T=D['spine01']
    for s,sg in(('.R',1.),('.L',-1.)):
        F,W0,_=bd_flat(s); Wr=T@rz(90.-NRD_TILT)@ry(BD_YAW*sg)@W0; Wd=basis((.12,-1,0),(0,0,-sg))@basis(HAND[s]['hd'],HAND[s]['pn']).T; E_=nrd_open(s); S_=P[IDX['upperarm01'+s]].copy(); L=long_arm(P,s); a_=np.array([f,-np.sqrt((L-sh)**2-f*f-o*o),o*sg]); b_=T@(np.array(NRD_READY)*[1,1,sg]); l,m=np.linalg.norm(a_),np.linalg.norm(b_); q=slerp(EYE3,aim(EYE3,unit(a_),unit(b_)),k); wr=S_+q@unit(a_)*(l+(m-l)*k); pole=bd_pole(D,s,NRD_ELB[0]); pole=unit(unit(np.array([-1.,-.2,.25*sg]))*(1-k)+unit(pole)*k)
        for _ in range(4): P=cc_arm(D,P,s,wr,pole,0.,BD_GIRD)
        H_=slerp(Wd,Wr,nrd_e(u/.9))
        for n in F: D[n+s]=H_@E_[n]
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
def nrd_down(u=0.,bar=True): D,P=nrd_body(0.); return D,nrd_hands(D,P,u),nrd_kit(bar)      # kneeling tall, hands down (0) or ready (1)
def nrd_bar():      # where the padded bar lies: on the backs of his lower legs, just above the heels; its plates stand on the floor, so they are as big as it is high
    if 'bar' not in _NRD:
        D,P=nrd_body(0.); X=_nrd_df(D,P); R,h,x,pr=NRD_PAD; leg=np.isin(np.argmax(WB,1),[IDX[b] for b in NRD_LEGS]); q=X[leg&(np.abs(X[:,0]-x)<R)]; y=(q[:,1]+np.sqrt(R*R-(q[:,0]-x)**2)).max()-pr; _NRD['bar']=(x,float(y)); print('LOG nordic: the bar lies',round(y-FL,1),'cm up, at',x)
    return _NRD['bar']
def nrd_kit(bar=True): return[('nrdcush',)]+([('nrdbar',*nrd_bar())] if bar else [])
def nrd_make(x,y,mat):
    R,h,_,_=NRD_PAD; I_,n,t,e=NRD_BAR; r=y-FL; c=np.array([x,y,0.]); ax=np.array([0,0,1.]); k=r/BBL_R; o=[bbl_turned([(-I_,BBL_SHAFT),(I_,BBL_SHAFT)],c,ax,'bblsteel',48)]; p=bbl_turned([(-h,1.5),(-h,R-1.6),(-h+.5,R-.5),(-h+1.6,R),(h-1.6,R),(h-.5,R-.5),(h,R-1.6),(h,1.5)],c,ax,'bblsteel',96); p.data.materials.clear(); p.data.materials.append(mat); o.append(p)
    for s in(1.,-1.):
        a=ax*s; o.append(bbl_turned([(I_,1.2),(I_,3.3),(I_+.4,3.7),(I_+2.6,3.7),(I_+2.6,1.2)],c,a,'bblsteel')); l=I_+2.6
        for i in range(n):
            z=l+i*(t+.25); o.append(bbl_turned([(z,2.),(z,r-.6),(z+.15,r-.2),(z+.6,r),(z+t-.6,r),(z+t-.15,r-.2),(z+t,r-.6),(z+t,18.6*k),(z+t-.9,17.6*k),(z+t-.9,8.8*k),(z+t,7.6*k),(z+t,2.)],c,a,'bblplate',160))
        z=l+n*(t+.25); o+=[bbl_turned([(z,2.),(z,4.),(z+.35,4.4),(z+2.4,4.4),(z+2.75,4.),(z+2.75,2.)],c,a,'bblclip'),bbl_turned([(z,BBL_SLEEVE),(e-.3,BBL_SLEEVE),(e,BBL_SLEEVE-.3)],c,a,'bblsteel',64)]
    return o
def nrd_cushion(a,b,w,t,mat):      # a thick cushion that gives under his knees, shins and thighs. Where something presses, the whole column under it is squashed, sides too: pushing only its top down (softbox's own way) folded its front edge through its side when his thighs came down on it
    o=softbox((a,FL,-w),(b,FL+t-.6,w),mat,3.,.6,False,40); m=o[0].data; n=len(m.vertices); v=np.empty(3*n,'f4'); m.vertices.foreach_get('co',v); V=ours(v.reshape(-1,3).astype('f8')); bvh=BVHTree.FromPolygons([tuple(x) for x in _C['X']],quadsB.tolist()); gx,gz=np.linspace(a-1,b+1,60),np.linspace(-w-1,w+1,64); top=np.full((60,64),FL+t); hit=top.copy()
    for i,x in enumerate(gx):
        for j,z in enumerate(gz):
            h=bvh.ray_cast(Vector((x,FL-3.,z)),Vector((0,1,0)),t+6.)[0]
            if h is not None: hit[i,j]=min(hit[i,j],h[1]-.12)
    d0=np.clip(top-hit,0,t-1.5); d=d0.copy()
    for _ in range(60): q=np.pad(d,1,mode='edge'); d=np.maximum(d0,.985*(q[2:,1:-1]+q[:-2,1:-1]+q[1:-1,2:]+q[1:-1,:-2])/4)
    for _ in range(4): q=np.pad(d,1,mode='edge'); d=np.maximum(d0,(q[2:,1:-1]+q[:-2,1:-1]+q[1:-1,2:]+q[1:-1,:-2])/4)
    f=np.clip((V[:,0]-gx[0])/(gx[1]-gx[0]),0,58.999); g=np.clip((V[:,2]-gz[0])/(gz[1]-gz[0]),0,62.999); i,j=f.astype(int),g.astype(int); f,g=f-i,g-j; e=(1-f)*(1-g)*d[i,j]+f*(1-g)*d[i+1,j]+(1-f)*g*d[i,j+1]+f*g*d[i+1,j+1]; V[:,1]=FL+(V[:,1]-FL)*(t-e)/t
    m.vertices.foreach_set('co',theirs(V).astype('f4').ravel()); m.update(); return o
_nrd_make=make
def make(props,iron,chrome,pad):
    o=_nrd_make([p for p in props if p[0] not in('nrdcush','nrdbar')],iron,chrome,pad); a,b,w,t=NRD_CUSH
    for p in props:
        if p[0]=='nrdcush': o+=nrd_cushion(a,b,w,t,iron)
        if p[0]=='nrdbar': o+=nrd_make(p[1],p[2],iron)
    return o
def nrd(a,fold=0.,go=NRD_GO[0]): D,P=nrd_body(a,fold); return D,nrd_arms(D,P,a,go),nrd_kit()
# ---- the clock. One repetition in three pieces, each keeping its own pace (lesson.py's EVEN): a slow lean, the drop and the soft landing, and the way back up. Speeds meet where the pieces do
NRD_HOLD=42.      # where he can't hold it any longer, degrees
def nrd_clock(kind,u):
    if kind not in _NRD:
        x=np.linspace(0,1,401); _,ac=nrd_floor(); A=NRD_LOW
        if kind=='lean': v=np.clip(x/.16,0,1)**2*(3-2*np.clip(x/.16,0,1))*(1.+.35*x); y=np.r_[0,np.cumsum((v[1:]+v[:-1])/2)]; _NRD[kind]=NRD_HOLD*y/y[-1]
        elif kind=='catch':      # falls faster and faster until the hands are down, then slower and slower
            v0=.34; c=.47; v=np.where(x<c,v0+(1.-v0)*(x/c)**1.5,np.clip((1-x)/(1-c),0,1)**1.25); y=np.r_[0,np.cumsum((v[1:]+v[:-1])/2)]; _NRD[kind]=NRD_HOLD+(A-NRD_HOLD)*y/y[-1]
        else: z=x**.9; _NRD[kind]=A*(1-z*z*z*(z*(6*z-15)+10)*.5-.5*z*z*(3-2*z))
    return float(np.interp(u,np.linspace(0,1,401),_NRD[kind]))
NRD_BEND=(20.,24.,52.)      # the mistake: leaned this far in one line, then his thighs this far and his trunk folded this much further, degrees
MOVES.update(nrdkneel=lambda u:nrd_down(),nrdfree=lambda u:nrd_down(bar=False),nrdhands=lambda u:nrd_down(u),nrdlean=lambda u:nrd(nrd_clock('lean',u)),nrdcatch=lambda u:nrd(nrd_clock('catch',u)),nrdup=lambda u:nrd(nrd_clock('up',u),go=NRD_GO[1]),nrdpath=lambda u:nrd(NRD_LOW*u),nrdbend=lambda u:nrd(NRD_BEND[0]+(NRD_BEND[1]-NRD_BEND[0])*nrd_e(u),NRD_BEND[2]*nrd_e(u)))
NRD_ALL=('nrdkneel','nrdfree','nrdhands','nrdlean','nrdcatch','nrdup','nrdpath','nrdbend')
_nrd_df=deform
def deform(D,P):      # whole fingers, smooth armpits, no folds low on his stomach, and hands that lie flat on the floor
    X=_nrd_df(D,P)
    if 'nrd' not in D: return X
    X=armpit(D,P,su_fingers(D,P,cc_belly(X))); return np.stack([X[:,0],np.maximum(X[:,1],FL+.12-BD_SINK*(1-np.exp(-np.maximum(0,FL-X[:,1])/2))),X[:,2]],1)
NRD_RED=(42.,7.)      # up the scan's leg, whose kneecap is at 36: where the red has gone, and how much further up it is whole. Lower down it parts into the two tendons beside the knee
def nrd_red(o):      # the backs of both thighs, each one calm shape with a soft edge, without the tendons beside the knees
    if 'red' not in _NRD:
        st=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1)); x=mask(['hams'],0)*st((_H[:,1]-NRD_RED[0])/NRD_RED[1])
        for _ in range(60): x=.35*x+.65*nbf(x)
        _NRD['red']=st((x-.1)/.62)
    for n in('main','bulk'): o.data.attributes[n].data.foreach_set('value',_NRD['red'].astype('f4'))
    o.data.attributes['tendon'].data.foreach_set('value',np.zeros(NV,'f4'))
def nrd_spots(D,P):      # places the marks need
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; g=nrd_places(); r={}; x,y=nrd_bar(); T=D['spine01']
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)):
        h=HEADS[IDX['upperleg01'+s]]; r.update({'sho'+n:P[IDX['upperarm01'+s]],'elb'+n:P[IDX['lowerarm01'+s]],'wri'+n:P[IDX['wrist'+s]],'hand'+n:P[IDX['finger3-1'+s]],'tip'+n:P[IDX['finger3-3'+s]],'hip'+n:P[IDX['upperleg01'+s]],'knee'+n:g['knee'][s],'ank'+n:g['ankle'][s],'ham'+n:near(h+np.array([-9.,-20.,sg*1.])),'hamo'+n:near(h+np.array([-5.,-20.,sg*6.])),'under'+n:np.array([P[IDX['finger3-1'+s]][0],FL,P[IDX['wrist'+s]][2]])})
    for n,sg in(('R',1.),('L',-1.)): r['nrdleg'+n]=np.array([x,y-NRD_PAD[0]+NRD_PAD[3]/2,sg*BD_KNEE])
    r.update({'nrdhip':nrd_mid(P,'upperleg01'),'nrdsho':nrd_mid(P,'upperarm01'),'nrdknee':(g['knee']['.R']+g['knee']['.L'])/2,'nrdhead':P[IDX['head']]+D['head']@np.array([1.,9.,0]),'nrdear':P[IDX['head']]+D['head']@np.array([-1.,4.,0]),'nrdbar':np.array([x,y,0.]),'nrdpad':np.array([x,y+NRD_PAD[0],0.]),'nrdplR':np.array([x,y,67.]),'nrdplL':np.array([x,y,-67.]),'nrdcush':np.array([NRD_CUSH[1],FL+3.,0.]),'belly':near(np.array([HEADS[IDX['spine05']][0]+13.,HEADS[IDX['spine05']][1]+5.,1.])),'nrdshin':np.array([-25.,FL+12.,0.])}); return r
