# ytw.py: Y-T-W raises. Read at the end of moves.py. The bench, his body on it and his feet are the chest-supported row's (csrow.py); the hands are the incline press's (ip_grip), round small dumbbells. Every name of its own starts with yt.
# Each letter is one place of his arms, given in the plane of his body: how far from straight past his head the upper arm points, how the elbow folds, where the thumb points. u goes from hanging (0) to the letter (1).
YT_DB=(3.9,17.6,3.6)      # the light dumbbells: how thick, how long, and how long each head is, cm
YT_SOFT=33.      # how far the elbow joint is bent when the arm looks straight (measure.py)
YT_OUT=5.      # how far out from straight down his arms hang, degrees: clear of the pad
YT=dict(      # a: the arm, from straight past his head, degrees; e: above (+) his body's own line; q: which way the inside of the elbow faces, up from the way his chest faces; bend: at the elbow joint; blades back, up (degrees at the collarbone); gird: how much of the arm's movement the shoulder blade follows
 Y=dict(a=40.,e=-1.,q=76.,bend=YT_SOFT,back=6.,up=11.,gird=.42),
 T=dict(a=93.,e=-3.,q=62.,bend=YT_SOFT,back=17.,up=0.,gird=.36),
 W=dict(a=135.,e=-1.,q=86.,bend=104.,back=21.,up=-7.,gird=.24))
YT_HANG=dict(back=-15.,up=0.,gird=.16)
YT_BL=.72      # his blades are there by this much of the way: they start each lift
_YT={}
yt_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
yt_turn=lambda F,b:(lambda d,c:(np.cos(np.radians(b))*d+np.sin(np.radians(b))*c,np.cos(np.radians(b))*c-np.sin(np.radians(b))*d))(F[:,0],F[:,1])      # an arm and the way its elbow folds, b degrees round
def yt_frame(d,c): d=unit(d); c=unit(c-(c@d)*d); return np.stack([d,c,np.cross(d,c)],1)
def yt_end(k):      # the right arm at one end: the upper arm's frame (its way, the way the elbow folds), the bend, and how far the thumb is turned from the fold
    if k not in _YT:
        u,n=cr_dir(); z=np.array([0,0,1.])
        if k=='hang': d=unit(np.array([0,-1.,np.tan(np.radians(YT_OUT))])); c=np.array([1.,0,0]); th=c; b=YT_SOFT
        else:
            g=YT[k]; a,e,q=(np.radians(g[x]) for x in'aeq'); b=g['bend']; d0=np.cos(a)*u+np.sin(a)*z; m=np.sin(a)*u-np.cos(a)*z; d=np.cos(e)*d0+np.sin(e)*n; c=np.sin(q)*m-np.cos(q)*n; th=np.array([0,1.,0])
        F=yt_frame(d,c)
        if k!='W': F=yt_frame(*yt_turn(F,-.47*b))      # it is the whole arm that points that way, not the upper arm
        d2,c2=yt_turn(F,b); s=np.cross(d2,c2); _YT[k]=(F,b,float(np.degrees(np.arctan2(th@s,th@c2))))
    return _YT[k]
def yt_girdle(D,P,s,back,up):      # the collarbone back round his ribs and up, the blade with it
    sg=1. if s=='.R' else -1.; T=D['spine01']; q=ry(-sg*back)@rx(-sg*up); D['clavicle'+s]=T@q; D['shoulder01'+s]=T@q@T.T@D['shoulder01'+s]; return fk(D,P[IDX['root']])
def yt_at(k,u,shrug=0.,body=None,v=None,down=0.):      # his arms u of the way from hanging to a letter, his blades v of the way; shrug: his shoulders up by his ears
    D,P=cr_body() if body is None else body; F0,b0,p0=yt_end('hang'); F1,b1,p1=yt_end(k); g=YT[k]; h=YT_HANG; F=slerp(F0,F1,u); b=b0+(b1-b0)*u+YT_SHRUG[2]*shrug; p=p0+(p1-p0)*u; v=yt_ez(u/YT_BL) if v is None else v; mix=lambda n,t:h[n]+(g[n]-h[n])*t; d2,c2=yt_turn(F,b); th=np.cos(np.radians(p))*c2+np.sin(np.radians(p))*np.cross(d2,c2); pr=[]
    for n,w in(('neck01',4.),('neck02',7.),('neck03',4.)): D[n]=rz(-w*YT_SHRUG[1]/5*shrug)@D[n]      # as the arm circles' shrug (arms.py)
    P=fk(D,P[IDX['root']])
    for s,sg in(('.R',1.),('.L',-1.)):
        m=np.array([1,1,sg]); P=arm_set(D,P,s,F[:,0]*m,d2*m,mix('gird',u)); P=yt_girdle(D,P,s,mix('back',v)*(1-.8*shrug),mix('up',v)+down+YT_SHRUG[0]*shrug); P,db=ip_hold(D,P,s,th*m); pr.append(db+YT_DB)
    D['yt']=np.array([shrug]); return D,P,pr+[('crbench',CR_DEG)]
YT_DOWN=-7.      # and in the right way, how far his collarbones are drawn down at the start, degrees
YT_SHRUG=(47.,22.,12.)      # the thing not to do: how far his collarbones lift, degrees, how far his head sinks between them, and how much more his elbows bend (or the lifted shoulders make them look bent backwards)
def yt_y(u): return yt_at('Y',u)
def yt_t(u): return yt_at('T',u)
def yt_w(u): return yt_at('W',u)
YT_LOW=.55      # both are shown with his arms only this far up, where his neck and shoulders are the picture
def yt_shrug(u): return yt_at('T',YT_LOW*u,yt_ez(u/.8))      # the thing not to do: his shoulders come up by his ears as the arms go out
yt_on=lambda x:(lambda x:x*x/.64 if x<.4 else (2*x-.4)/1.6)(min(1.,max(0.,x)))      # sets off softly and then goes on evenly: the end is eased by the shot itself
def yt_set(u): return yt_at('T',YT_LOW*yt_on((u-.3)/.7),0.,None,yt_ez(u/.42),YT_DOWN*yt_ez(u/.42))      # the way to do it: his blades go back and down first, then the arms go out
MOVES.update(yty=yt_y,ytt=yt_t,ytw=yt_w,ytshrug=yt_shrug,ytset=yt_set)
def yt_spots(D,P):      # places the marks need, on top of the row's (cr_spots): his spine level with his shoulders and lower down, the thumb's end of each hand, his ears, the line of his body on past his head
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; T=D['spine01']; x,y=HEADS[IDX['spine01']][0]-12.,HEADS[IDX['upperarm01.R']][1]; mid=cr_mid(P,'upperarm01'); hip=cr_mid(P,'upperleg01'); up=unit(mid-hip); r={'mid':near(np.array([x,y+1.,0])),'tail':near(np.array([x,y-40.,0])),'skull':P[IDX['head']]+D['head']@np.array([1.,8.,0]),'on':mid+up*62.+np.array([0,0,20.])}
    for s,m,sg in(('.R','R',1.),('.L','L',-1.)): c=P[IDX['finger3-1'+s]]; r.update({'th'+m:c+unit(D['wrist'+s]@HAND[s]['kn'])*13.,'thumb'+m:P[IDX['finger1-3'+s]],'ear'+m:P[IDX['head']]+D['head']@np.array([0,6.,sg*8.5]),'low'+m:near(np.array([x,y-13.,sg*4.])),'top'+m:near(HEADS[IDX['upperarm01'+s]]+np.array([0,7.,sg*1.]))})
    return r
def yt_neck():      # his skin from the side of the neck to the top of the shoulder: shrugged, it is drawn smooth, one slope and no furrow
    if 'neck' not in _YT:
        q=np.zeros(len(RESTB)); n0=HEADS[IDX['neck01']]
        for s,sg in(('.R',1.),('.L',-1.)):
            a=n0+np.array([0,2.,sg*3.]); b=HEADS[IDX['upperarm01'+s]]+np.array([0,4.,sg*1.]); t=np.clip((RESTB-a)@(b-a)/((b-a)@(b-a)),0,1); q=np.maximum(q,np.clip((11.-np.linalg.norm(RESTB-a-t[:,None]*(b-a),axis=1))/6.,0,1))
        q=q*(1-WB[:,HEADS[:,1]>HEADS[IDX['neck02']][1]-.1].sum(1).clip(0,1))
        for _ in range(3): q=.5*q+.5*nbr(q[:,None])[:,0]
        _YT['neck']=q[:,None]
    return _YT['neck']
_yt_df=deform
def deform(D,P):
    X=_yt_df(D,P)
    if 'yt' not in D: return X
    X=armpit(D,P,X); T=D['spine01']; k=float(D['yt'][0])
    if not k: return X
    X=ac_trap({'ac':[k]},P@T,X@T)@T.T; q=yt_neck()*k
    for _ in range(60): X=X+.6*q*(nbr(X)-X)
    return X      # shrugged, the muscle beside his neck heaps up (arms.py), along his body and not along the room
