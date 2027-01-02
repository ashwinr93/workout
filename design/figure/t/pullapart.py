# pullapart.py: the band pull-apart. Read at the end of moves.py, after arms.py (stood tall, the shrug), incline.py (the shut hand), wallslide.py (his shoulder blades under the skin) and bandrow.py (the band from fist to fist). Every name of its own starts with bap.
# He faces +x, stood as in the arm circles. An arm is one direction: round from straight ahead (90) to straight out to his side (0), or up from hanging to level. His palms face the floor throughout, so the band runs out of each fist over the thumb, towards the other one.
BAP_HAND=21.      # the middle of each fist from the middle of him, arms ahead, cm: shoulder-width
BAP_OUT=0.      # pulled apart: how far ahead of straight out to his side each arm points, degrees: in line with his shoulders
BAP_SOFT=33.      # how far the elbow joint is bent: his arm looks straight at that (measure.py)
BAP_ROLL=22.      # the inside of his elbow faces the other arm, and this far up, degrees
BAP_GIRD=.5; BAP_COLL=.2      # how much of the arm's movement his shoulder blade and his collarbone follow
BAP_BLADE=(-5.,17.)      # his collarbones drawn back round his ribs as well, arms ahead and pulled apart, degrees
BAP_LEVEL=88.      # how far up from hanging his arms are, level with his shoulders, degrees: a touch under the joint, so that the band lies across his upper chest and not his collarbones
BAP_LOW=((.10,-1.,.13),(1.,.05,0.))      # before he raises them: which way his upper arm and his forearm point, elbows by his sides, the band ahead of his waist
BAP_REST=15.8      # how much band lies slack from the middle to each fist, cm: held any nearer and it would sag
BAP_TAIL=17.      # and how much hangs out of each fist, cm
BAP_OPEN=4.5      # how far out of each fist the band lies flat again, at its full width, cm
BAP_OFF=.3      # the middle of the band from his skin where it lies on his chest, cm
_BAP={}
bap_mix=lambda a,b,t:a+(b-a)*t
def bap_girdle(D,s,d1,back,follow,shrug,breath):      # his collarbone and shoulder blade: following the arm a little, drawn back round his ribs, shrugged
    sg=1. if s=='.R' else -1.; T=D['spine01']; u=unit(HEADS[IDX['lowerarm01'+s]]-HEADS[IDX['upperarm01'+s]]); D['clavicle'+s]=rx(-sg*(AC_SHRUG[0]*shrug+1.2*breath))@ry(-sg*back)@slerp(T,aim(T,T@u,d1),follow); D['shoulder01'+s]=rx(-sg*AC_SHRUG[0]*.4*shrug)@ry(-sg*back)@D['shoulder01'+s]
def bap_arm(D,P,s,az=90.,up=90.,back=0.,shrug=0.,breath=0.):      # az: round from straight ahead (90) to out to the side (0); up: from hanging (0) to level (90). Gives the arm's direction and the fist: its middle, and which way its thumb end points
    sg=1. if s=='.R' else -1.; a,e=np.radians(az),np.radians(up); lv=np.array([np.sin(a),0,sg*np.cos(a)]); d=np.sin(e)*lv+np.array([0,-np.cos(e),0]); pn=-np.cos(e)*lv+np.array([0,-np.sin(e),0]); th=np.array([np.cos(a),0,-sg*np.sin(a)]); q=np.radians(BAP_ROLL); c=np.cos(q)*th-np.sin(q)*pn; t=lambda x:np.cos(np.radians(x))*d+np.sin(np.radians(x))*c; d1=t(-BAP_SOFT*.47)
    P=arm_set(D,P,s,d1,t(BAP_SOFT*.53),BAP_GIRD); bap_girdle(D,s,d1,back,BAP_COLL*up/90.,shrug,breath)
    G_,m,x=ip_shut(s); W_=basis(th,d)@basis(x,HAND[s]['hd']).T
    for n,r in tr_hand(s,1.).items(): D[n+s]=W_@r
    P=fk(D,P[IDX['root']]); settle(D,P,s); P=fk(D,P[IDX['root']]); return P,d,(P[IDX['wrist'+s]]+W_@m,W_@x)
def bap_ahead():      # how far round his arms are when his fists are shoulder-width apart ahead of him, found once
    if 'az' not in _BAP: _BAP['az']=halve(70.,110.,14,lambda a:bap_arm(*ac_body(),'.R',a,back=BAP_BLADE[0])[2][0][2]<=BAP_HAND)
    return _BAP['az']
def bap_round(D,P,ends):      # the line of the taut band from his right fist to his left: straight, or round the front of his chest and shoulders once they are in its way
    X=deform(D,P); y=(ends[0][1]+ends[1][1])/2; big=np.argmax(WB,1)
    if 'skin' not in _BAP: _BAP['skin']=~np.isin(big,[i for n,i in IDX.items() if n.startswith(('wrist','meta','finger','head','neck02','neck03','jaw'))])
    q=X[_BAP['skin']&(np.abs(X[:,1]-y)<BP_WIDE*.28)]; f=[(e[2],e[0]) for e in ends]; q=[(b,a+BAP_OFF) for a,b in q[:,[0,2]] if f[1][0]+.5<b<f[0][0]-.5]; up=[]
    for p in sorted([f[1],*q,f[0]]):      # the front of the outline
        while len(up)>1 and (up[-1][0]-up[-2][0])*(p[1]-up[-2][1])-(up[-1][1]-up[-2][1])*(p[0]-up[-2][0])>=0: up.pop()
        up.append(p)
    on=[np.array([a,y,b]) for b,a in up[1:-1]][::-1]; return on,np.array([0,1.,0])
def bap_bare(az,up=BAP_LEVEL,back=BAP_BLADE[0],shrug=0.,breath=0.):      # him without the band
    D,P=ac_body(breath,0.,shrug); D['ac']=np.array([shrug,0.]); D['bap']=np.ones(1); h=[]; side=[]
    for s in('.R','.L'): P,d,f=bap_arm(D,P,s,az,up,back,shrug,breath); h.append(f); side.append(d)
    return D,P,h,side
def bap_at(*a,**k):
    D,P,h,side=bap_bare(*a,**k); return D,P,[br_held(D,P,h,BAP_REST,BAP_TAIL,on=bap_round(D,P,[c+a*BP_KNUCK for c,a in h]),side=side,wide=BAP_OPEN)]
def baprep(u): return bap_at(bap_mix(bap_ahead(),BAP_OUT,u),back=bap_mix(*BAP_BLADE,u),breath=.7*(1-ac_ez(u)))      # the rep: arms straight ahead, the band slightly tight (0), pulled apart until they line up with his shoulders (1)
def bapup(u):      # palms down already, his elbows bent by his sides and the band ahead of his waist (0); his arms raised straight out, level with his shoulders (1)
    k=ac_ez(u); D,P,kit=baprep(0.)
    if u>=1: return D,P,kit
    E,Q,_=D,P,kit; D,P=ac_body(.7,0.,0.); D['ac']=np.zeros(2); D['bap']=np.ones(1); h=[]; side=[]
    for s,sg in(('.R',1.),('.L',-1.)):
        m=np.array([1,1,sg]); S_,E_,A=(Q[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); d1,d2=(unit(aim_mix(unit(np.array(a)*m),unit(b),k)) for a,b in zip(BAP_LOW,(E_-S_,A-E_))); W_=E['wrist'+s]; T=D['spine01']
        P=arm_set(D,P,s,d1,d2,bap_mix(.1,BAP_GIRD,k)); bap_girdle(D,s,d1,bap_mix(0.,BAP_BLADE[0],k),BAP_COLL*k*BAP_LEVEL/90.,0.,.7)
        for n in E:
            if n.endswith(s) and n.startswith(('wrist','meta','finger')): D[n]=E[n].copy()
        P=fk(D,P[IDX['root']]); settle(D,P,s); P=fk(D,P[IDX['root']]); G_,c,x=ip_shut(s); h.append((P[IDX['wrist'+s]]+W_@c,W_@x)); side.append(W_@HAND[s]['hd'])
    return D,P,[br_held(D,P,h,BAP_REST,BAP_TAIL,on=([],np.array([0,1.,0])),side=side,wide=BAP_OPEN)]
aim_mix=lambda a,b,t:slerp(EYE3,aim(EYE3,a,b),t)@a      # from one direction to another, t of the way round
def bapshrug(u):      # the thing not to do: pulled apart, shoulders down (0), and shrugged up toward his ears (1), his hands staying as high as they were
    k=ac_ez(u); go=lambda up:bap_at(BAP_OUT,up,BAP_BLADE[1]*(1-.5*k),k); y=lambda q:q[1][IDX['wrist.R']][1]
    if 'low' not in _BAP: _BAP['low']=y(baprep(1.))
    return go(halve(55.,95.,11,lambda a:y(bap_bare(BAP_OUT,a,BAP_BLADE[1]*(1-.5*k),k))>=_BAP['low']) if k else BAP_LEVEL)
BAP_ALL=('baprep','bapup','bapshrug'); MOVES.update(baprep=baprep,bapup=bapup,bapshrug=bapshrug)
_bap_df=deform
def deform(D,P): X=_bap_df(D,P); return ws_blades(D,P,X) if 'bap' in D else X      # over the arm circles' armpits, fingers and shrug: his shoulder blades under the skin
def bap_spots(D,P):      # places the marks need: each fist, elbow and shoulder; on his skin the middle of his upper back, the back of each shoulder, the inner edge of each shoulder blade and the spine between them, his stomach; the band's middle
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; H=HEADS; i=_BP['now']; r={}
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)): a=H[IDX['upperarm01'+s]]; r.update({'bape'+n:P[IDX['lowerarm01'+s]],'baps'+n:P[IDX['upperarm01'+s]],'bapup'+n:near(np.array([-12.,52.,sg*6.])),'bapblade'+n:near(np.array([-11.,51.,sg*8.])),'bapspine'+n:near(np.array([-11.,46.,sg*2.5])),'baprear'+n:near(a+np.array([-7.,0,sg*3.]))})
    for n,e in zip('RL',i['ends']): r['baph'+n]=e
    C=i['C']; r.update(bapmid=C[len(C)//2],bapabs=near((H[IDX['spine05']]+H[IDX['spine03']])/2+np.array([14.,0,0]))); return r
