# hammercurl.py: the incline hammer curl. Read at the end of moves.py. The bench and the way he sits on it are the incline press's (incline.py), at another angle; he faces +x. Every name of its own starts with hc.
# The whole lesson is an upper arm that doesn't move: its direction is worked out once, hanging (hc_hang), and a curl only turns the forearm about the elbow's own hinge.
HC_DEG=60.      # how steep the bench's back is, degrees from flat
HC_FEET=(49.,17.,0.,12.,0.)      # his feet: how far in front of the crease the ankles are, how far from the middle, off the floor, toes out, heels up
HC_HEAD=(33.,29.)      # how far his neck and head lean back: about as his chest does (30), his face a little less, so he looks ahead and not at the ceiling; it rests just off the pad, degrees
HC_OUT=7.7
HC_IN=.16      # each hand hangs this far outside its shoulder joint, so the arm clears the pad's edge, cm; and how much his elbows turn in towards his sides as they point back, so the forearm comes up a little outwards and the dumbbell passes clear of his thigh and his ribs
HC_LONG=.35      # his hanging arms look straight but aren't locked: this much short of long_arm, cm
HC_TOP=148.      # the elbow joint's bend at the top of the curl, degrees (it looks some 35 less than the joint's: measure.py)
HC_BACK=.7      # how far his shoulder blades are drawn back on to the pad (0 to 1, as the press's)
HC_WIDE=3.      # sat up, his arms hang this much further out, past his hips, degrees
HC_SWING,HC_THROW=30.,.62      # the mistake: how far the upper arm swings forward, degrees, and how much of the way to sitting up his trunk comes
_HC={}
hc_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
def hc_bench(f,*a,**k):      # the incline press's functions, with the bench as steep as this
    global IP_DEG
    was,IP_DEG=IP_DEG,HC_DEG
    try: return f(*a,**k)
    finally: IP_DEG=was
def hc_lie(): return (*hc_bench(ip_lie,HC_DEG)[:3],*HC_HEAD)
def hc_body(a=None,back=HC_BACK): D,P=hc_bench(ip_body,hc_lie() if a is None else a,HC_FEET,back); del D['ip']; D['hc']=np.array([back,0.,0.]); return D,P
def hc_hang():      # the right arm hanging long, straight down from the shoulder: which way the upper arm points, the elbow's hinge, and how far the elbow joint is bent
    if 'hang' not in _HC:
        D,P=hc_body(); s='.R'; d1,d2=unit(np.array([-.3,-1.,0])),unit(np.array([.3,-1.,0]))
        for _ in range(8): P=ip_arm(D,P,s,d1,d2,HC_BACK); H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); L=long_arm(P,s)-HC_LONG; w=H+np.array([0,-np.sqrt(L*L-HC_OUT**2),HC_OUT]); e=ik2(H,w,np.linalg.norm(E_-H),np.linalg.norm(A-E_),np.array([-1.,0,-HC_IN])); d1,d2=unit(e-H),unit(w-e)
        _HC['hang']=(d1,unit(np.cross(d1,d2)),float(np.degrees(np.arccos(np.clip(d1@d2,-1,1))))); print('LOG hammer curl: upper arm hangs',d1.round(3),'hinge',_HC['hang'][1].round(3),'elbow joint bent',round(_HC['hang'][2],1))
    return _HC['hang']
def hc_arm(D,P,s,c,back=HC_BACK,swing=0.,wide=0.):      # one arm, curled c (0 hanging, 1 at the top). The palm faces in all the way, since the handle turns with the forearm. swing: the whole arm forward from the shoulder; wide: out to the side, degrees
    d1,n,b0=hc_hang(); m=np.array([1,1,1. if s=='.R' else -1.]); t=(HC_TOP-b0)*c; ax=np.cross(n,about(n,b0)@d1)      # the handle: square to the forearm, thumb side forward
    R=about(np.array([1.,0,0]),-wide)@about(n,swing); f=lambda v:(R@v)*m; P=ip_arm(D,P,s,f(d1),f(about(n,b0+t)@d1),back); return ip_hold(D,P,s,f(about(n,t)@unit(ax)))
def hc_pose(D,P,r=0.,l=0.,back=HC_BACK,swing=0.,wide=0.,wl=None):
    pr=[]; D['hc']=np.array([back,r,l])
    for s,c,w,o in(('.R',r,swing,wide),('.L',l,0.,wide if wl is None else wl)): P,db=hc_arm(D,P,s,c,back,w,o); pr.append(db)
    return D,P,pr+[('ipbench',HC_DEG)]
def hc_curl(u): return hc_pose(*hc_body(),r=u)      # the near arm, from hanging (0) to the top (1)
def hc_other(u): return hc_pose(*hc_body(),l=u)      # and the other one
def hc_up(k): return [p+(q-p)*k for p,q in zip(hc_lie(),(*IP_SAT[:3],4.,0.))]      # his trunk on the pad (0), sat up (1)
def hc_sit(u):      # sat up on the seat, a dumbbell hanging from each hand (0); leaning back until his back is on the pad (1). The arms hang straight down all the way
    k=1-hc_ez(u); return hc_pose(*hc_body(hc_up(k),0.),back=0.,wide=HC_WIDE*k)
def hc_press(u): b=round(HC_BACK*float(u),4); return hc_pose(*hc_body(back=b),back=b)      # his shoulders and upper back drawn back on to the pad
def hc_heave(u):      # the mistake: his shoulders come off the bench and the weight is thrown up
    g=1-(1-u)**1.8; k=HC_THROW*g; return hc_pose(*hc_body(hc_up(k)),r=.8*u**1.3,swing=HC_SWING*g,wide=HC_WIDE*k,wl=HC_WIDE*k)
_hc_df=deform
def deform(D,P):      # his fingers' skin, and what presses on the pads: as for the press
    if 'hc' not in D: return _hc_df(D,P)
    E_=dict(D); E_['ip']=np.array([HC_DEG,0.]); X=_hc_df(E_,P)
    for s in('.R','.L'):      # a bent elbow has a point: the bone's end, which the skin alone rounds off
        H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); u,f=unit(E_-H),unit(A-E_); k=hc_ez((np.degrees(np.arccos(np.clip(u@f,-1,1)))-65)/65)
        if k: t=unit(.55*u-f); v=X-E_; g=v@t; m=np.exp(-(np.linalg.norm(v-g[:,None]*t,axis=1)/HC_TIP[1])**2)*np.clip(g/2,0,1)*(np.linalg.norm(v,axis=1)<14); X=X+(HC_TIP[0]*k*m)[:,None]*t
    return X
def hc_swell(o,D,P,key):      # the working muscles as they shorten, by the others' rule (joints.py's swell_press), each arm for itself: the biceps from the front of the shoulder to just past the elbow, the forearm's top from the arm bone to the thumb's side. Only the arm whose turn it is is red, hanging and all, so the lesson can fade it in before it starts
    def lens(D,P,s):
        a,e,w=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); u,f=unit(e-a),unit(w-e); fr=unit(f-(f@u)*u+1e-6); return np.array([np.linalg.norm(a+fr*3-(e+f*4.5)),np.linalg.norm(e-u*7-(e+f*18))])
    if 'len' not in _HC: q=[lens(*pose('hccurl',x)[:2],'.R') for x in(0.,1.)]; _HC['len']=(q[0]+q[1])/2
    g=np.zeros(NV); w=np.zeros(NV); keep=np.zeros(NV); lg=[]
    for s,sg in(('.R',1),('.L',-1)):
        L=lens(D,P,s)/_HC['len']; lg+=L.round(2).tolist(); keep+=(SIDE*sg>0)*((key=='hcother')==(s=='.L'))
        for n,l,d in(('biceps',L[0],HC_FAT[0]),('forearms',L[1],HC_FAT[1])): x=mask([n],0)*(SIDE*sg>0); g+=x*3*(l**-.5-1)*d; w+=x
    for _ in range(40): g=.35*g+.65*nbf(g); w=.35*w+.65*nbf(w)
    b=np.clip(bulk(SET[key][1][0],0),0,1); push=np.clip(g/np.maximum(w,1e-3),-1.,1.4)*b*b*(3-2*b); attr(o,'push',push); print('LOG curl muscles, length against the middle of the curl',lg,'thicker by cm',push.min().round(2),push.max().round(2))
    keep=keep*hc_trim()
    for n in('main','bulk'): v=np.empty(NV,'f4'); q=o.data.attributes[n].data; q.foreach_get('value',v); q.foreach_set('value',(v*keep).astype('f4'))
def hc_trim():      # the red without the scrap on his chest under the armpit, and without the hairline round each wrist
    if 'trim' not in _HC:
        from mathutils.kdtree import KDTree
        course('lats'); R_=_co['rest']; kd=KDTree(len(RESTB)); [kd.insert(q,i) for i,q in enumerate(RESTB.tolist())]; kd.balance(); near=np.array([kd.find(q)[1] for q in R_.tolist()])      # the film's skin is finer than the one that is posed: each of its points goes by the nearest of those
        x=np.clip((WB[near][:,[i for n,i in IDX.items() if n.startswith(('upperarm','lowerarm','wrist'))]].sum(1)-.3)/.3,0,1)
        for s in('.R','.L'): a,b=HEADS[IDX['lowerarm01'+s]],HEADS[IDX['wrist'+s]]; g=(R_-a)@unit(b-a)/np.linalg.norm(b-a); on=np.linalg.norm(R_-a-(g*np.linalg.norm(b-a))[:,None]*unit(b-a),axis=1)<12; x=x*np.where(on,1-np.clip((g-.72)/.12,0,1),1.)
        for _ in range(6): x=.35*x+.65*nbf(x)
        _HC['trim']=x
    return _HC['trim']
HC_TIP=(1.1,2.4)      # how far a bent elbow's point stands out, and how broad it is, cm
HC_FAT=(2.4,1.)      # how thick each of them is, cm
MOVES.update(hccurl=hc_curl,hcother=hc_other,hcsit=hc_sit,hcpress=hc_press,hcheave=hc_heave)
HC_ALL=('hccurl','hcother','hcsit','hcpress','hcheave')
def hc_spots(D,P):      # places the marks need: each shoulder, elbow, wrist, hand and dumbbell; the muscles on the skin; the pad's line and the plumb line; the floor under his feet
    b,n=ip_dir(HC_DEG); X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; r={}
    for s,m,sg in(('.R','R',1.),('.L','L',-1.)):
        S_,E_,W_,F_=(P[IDX[q+s]] for q in('upperarm01','lowerarm01','wrist','foot')); a_,e_,w_=(HEADS[IDX[q+s]] for q in('upperarm01','lowerarm01','wrist')); db=PROPS['w' if m=='R' else 'w2']; u=unit(E_-S_)
        r.update({'sho'+m:S_,'elb'+m:E_,'wri'+m:W_,'hand'+m:P[IDX['finger3-1'+s]],'w'+m:np.array(db),'thumb'+m:P[IDX['finger1-3'+s]],'ank'+m:F_,'sole'+m:np.array([F_[0]+8.,FL,F_[2]]),'bi'+m:near(a_+(e_-a_)*.55+np.array([6.,0,0])),'fore'+m:near(e_+(w_-e_)*.33+np.array([5.,1.5,sg*2.])),'plumb'+m:S_+np.array([0,-62.,0]),'delt'+m:near(a_+np.array([7.,2.,sg*2.]))})
    z=np.array([0,0,IP_W+.5]); c=ip_crease(); T=D['spine01']; r.update({'padT':c+b*88+z,'padM':c+b*55+z,'padB':c+b*4+z,'padFar':c+b*62-n*7+z,'level':c+z+np.array([-52.,0,0]),'hinge':c+z,'chest':P[IDX['spine01']]+T@np.array([13.,4.,0])}); V=c-n*IP_T+b*IP_BACK[0]+z; at=lambda g,R:V+R*np.array([-np.cos(np.radians(g)),np.sin(np.radians(g)),0.])
    t=float((r['shoR']-c)@b); z_=np.array([0,0,r['shoR'][2]])
    for i,q in enumerate((t+3,t-13)): r.update({f'into{i}':c+b*q+n*17+z_,f'onto{i}':c+b*q+n*1.+z_})      # from in front of his shoulder, and of his ribs, straight back to the pad
    r.update({'lieA':c+b*(t+9)+z,'lieB':c+b*(t-27)+z}); w=X[np.isin(np.argmax(WB,1),[IDX[k] for k in('spine01','spine02','shoulder01.R','clavicle.R')])&(X[:,2]>4)]; k=w[np.argmin((w-c)@n)]; r.update({'backS':k*[1,1,0]+z,'padS':(k-n*((k-c)@n))*[1,1,0]+z})      # where his upper back lies on the pad; and once it has left it, the back of him nearest to it and the pad straight behind that
    for i in range(9): r[f'hca{i}']=at(HC_DEG*i/8,34.)
    r.update({'hcv':V,'hch':at(0.,52.),'hcp':at(HC_DEG,52.),'hct':at(HC_DEG/2,46.)}); return r
