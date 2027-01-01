# pushbody.py: what the wall push-up (wallpushup.py) and the floor push-up share: his body in one straight line turned about his feet, his palms flat on whatever he pushes, his arms and shoulder blades, and the skin at his armpits. Read at the end of moves.py. Every name of its own starts with pbd.
# It leans on pushup.py (iu_trunk, iu_foot, iu_pole), split.py (ss_foot), birddog.py (bd_flat, his hand laid flat) and catcow.py (cc_arm, the shoulder carried round his ribs).
pbd_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
PBD_GIRD=.3      # how much of the arm's movement his shoulder blade follows
PBD_BLADE=(9.,-9.)      # how far his shoulders are carried forward round his ribs with long arms, and back at the bottom (his shoulder blades coming together), degrees
PBD_ELB=35.      # how far his elbows point out from his sides at the bottom, degrees
PBD_WIDE=1.5      # each wrist this far outside the shoulder joint, cm
PBD_FULL=.9985      # a straight leg, as a part of thigh and shin
PBD_LONG=.2      # how much further than long_arm a long arm reaches, cm
pbd_mid=lambda P,b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2
def pbd_legs(D,P,feet):      # both legs from the hips to the feet, each given as split.py's are: (the ball along x, from the middle, off the floor, heel up, toes out)
    for s in('.L','.R'): P=ss_foot(D,P,s,feet[s])
    return P
def pbd_put(D,hip,feet):      # the middle of his hips at (x,y), then his legs
    P=fk(D,np.zeros(3)); P=fk(D,np.array([hip[0],hip[1],0.])-pbd_mid(P,'upperleg01')); D['pbd']=np.ones(1); return pbd_legs(D,P,feet)
def pbd_over(lean,A,z):      # where his hips are with straight legs leaned this much over an ankle at A
    r=(SEG['.R']+SEG2['.R'])*PBD_FULL; h=abs(HEADS[IDX['upperleg01.R']][2])-z; r=np.sqrt(r*r-h*h); t=np.radians(lean); return A[0]+r*np.sin(t),A[1]+r*np.cos(t)
def pbd_palm(D,s,T_):      # his palm flat on a surface: T_ turns the floor into it
    F,W0,y=bd_flat(s); W_=T_@W0
    for n,m in F.items(): D[n+s]=W_@m
    return y
def pbd_hands(D,P,wr,T_,ab=None,blade=0.):      # both palms where they belong, his elbows bent as much as that takes; wr, T_: each wrist, and the turn of the surface
    for s in('.R','.L'):
        P=cc_arm(D,P,s,wr[s],iu_pole(D,s,PBD_ELB if ab is None else ab),blade,PBD_GIRD); pbd_palm(D,s,T_[s]); settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
pbd_long=lambda P,s='.R':long_arm(P,s)+PBD_LONG
def pbd_far(D,P,wr,blade,s='.R'):      # how much further the wrist is than a long arm goes, his shoulder carried forward by blade
    Q={k:v.copy() for k,v in D.items()}; P1=cc_arm(Q,P.copy(),s,wr[s],iu_pole(D,s,PBD_ELB),blade,PBD_GIRD); return np.linalg.norm(P1[IDX['upperarm01'+s]]-wr[s])-pbd_long(P1,s)
PBD_FACE=np.isin(np.argmax(WB,1),[IDX['head']])&(np.abs(RESTB[:,2])<5)
PBD_CHEST=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('spine','clavicle','shoulder'))])&(RESTB[:,0]>HEADS[IDX['spine03']][0]+2)
PBD_LIP=(-8.,-9.5,-3.,5.,13.)      # behind each armpit: where it is from the shoulder joint, cm (ahead, up, out), all of it within the first distance and none past the second
def pbd_back(X):      # as his shoulder blades come together the skin behind each armpit is pushed up into a lip, a hard step in the line of his back from the side: drawn smooth there
    if 'pbdlip' not in _D:
        q=np.zeros(len(RESTB)); dx,dy,dz,r0,r1=PBD_LIP
        for s,sg in(('.R',1.),('.L',-1.)): r=np.linalg.norm(RESTB-HEADS[IDX['upperarm01'+s]]-np.array([dx,dy,dz*sg]),axis=1); x=np.clip((r1-r)/(r1-r0),0,1); q=np.maximum(q,x*x*(3-2*x))
        _D['pbdlip']=q[:,None]
    q=_D['pbdlip']
    for _ in range(PBD_LIPN): X=X+.6*q*(nbr(X)-X); X=X-.45*q*(nbr(X)-X)
    return X
PBD_LIPN=60
_pbd_df=deform
def deform(D,P):
    X=_pbd_df(D,P); return su_fingers(D,P,pbd_back(X)) if 'pbd' in D else X      # and whole fingers (sumo.py)
PBD_CREASE=(-8.,-10.5,-1.,5.5,10.5,450)      # the scan's own crease behind each armpit, which a bent arm pinches into a crumpled ridge: where it is from the shoulder joint, cm (ahead, up, out), all of it within the first distance and none past the second, and how many passes it is smoothed
def pbd_smooth(o):      # that crease, smoothed on the finished skin (o): it is finer than the points deform moves
    if 'pbdcrease' not in _co:
        'rest' in _co or course('lats'); q=np.zeros(NV); dx,dy,dz,r0,r1,n=PBD_CREASE
        for s,sg in(('.R',1.),('.L',-1.)): x=np.clip((r1-np.linalg.norm(_co['rest']-head('upperarm01'+s)-np.array([dx,dy,dz*sg]),axis=1))/(r1-r0),0,1); q=np.maximum(q,x*x*(3-2*x))
        k=q>0; e=E3[k[E3].any(1)]; j=np.unique(e); m=np.full(NV,-1); m[j]=np.arange(len(j)); _co['pbdcrease']=j,m[e],q[j][:,None]
    j,e,q=_co['pbdcrease']; c=np.empty(3*NV,'f4'); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3); x=c[j].astype('f8'); d=np.maximum(np.bincount(e.ravel(),minlength=len(j)),1)
    for _ in range(PBD_CREASE[5]): x=x+.6*q*(np.stack([(np.bincount(e[:,0],x[e[:,1],i],len(j))+np.bincount(e[:,1],x[e[:,0],i],len(j)))/d for i in range(3)],1)-x)
    c[j]=x; o.data.vertices.foreach_set('co',c.ravel()); o.data.update()
    v=np.empty(NV,'f4'); g=o.data.attributes['margin'].data; g.foreach_get('value',v); v[j]+=q[:,0]*np.maximum(0,1-v[j]); g.foreach_set('value',v)      # and the lines between the muscles there, which crowd into a small triangle that reads as a fold
def pbd_spots(D,P,p):      # places the marks need, whatever he pushes: his line from head to heels, his arms and hands, and the middles of the muscles. p: what the line's own places are called
    X=POSED['X']; big=np.argmax(WB,1); near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; r={}; m=lambda b:pbd_mid(P,b)
    for s,n,sg in(('.R','R',1.),('.L','L',-1.)):
        f=big==IDX['foot'+s]; a_,e_=(HEADS[IDX[b+s]] for b in('upperarm01','lowerarm01')); r.update({'sho'+n:P[IDX['upperarm01'+s]],'elb'+n:P[IDX['lowerarm01'+s]],'wri'+n:P[IDX['wrist'+s]],'hand'+n:(P[IDX['wrist'+s]]+P[IDX['finger3-1'+s]])/2,'heel'+n:X[f][np.argmin(RESTB[f][:,0])],'toe'+n:X[f][np.argmax(RESTB[f][:,0])],'ank'+n:P[IDX['foot'+s]],'tri'+n:near(a_+(e_-a_)*.5+np.array([-9.,0,0])),'delt'+n:near(a_+np.array([8.,0.,sg*3.])),'chest'+n:near(np.array([a_[0]+12.,a_[1]-7.,sg*9.]))})
    r.update({p+'head':P[IDX['head']]+D['head']@np.array([1.,6.,0]),p+'sho':m('upperarm01'),p+'hip':m('upperleg01'),p+'knee':m('lowerleg01'),p+'ank':m('foot'),p+'heel':(r['heelR']+r['heelL'])/2,p+'belly':P[IDX['spine04']]+D['spine04']@np.array([11.,0,0]),p+'bum':P[IDX['upperleg01.R']]+D['root']@np.array([-11.,-4.,0]),'chest':near(np.array([HEADS[IDX['upperarm01.R']][0]+13.,HEADS[IDX['upperarm01.R']][1]-8.,2.]))}); return r
PBD_TRI=((8.,6.2,-40.,14.6),(23.4,4.2,48.))      # the triceps' red, as floorpr.py's FPN_TRI, its elbow end rounder: these films see it square on, where a straight cut across the arm showed
def pbd_red(o):      # the chest and the triceps, one calm shape each (fpn_red), with that end
    global FPN_TRI
    was=FPN_TRI,_co.pop('fpnred',None); FPN_TRI=PBD_TRI
    if 'pbdred' in _co: _co['fpnred']=_co['pbdred']
    fpn_red(o); _co['pbdred']=_co.pop('fpnred'); FPN_TRI=was[0]
    if was[1] is not None: _co['fpnred']=was[1]
