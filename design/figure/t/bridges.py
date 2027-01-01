# bridges.py: the two glute bridges' finish, the dumbbell one ('dg') and the plain one ('pn'). Read at the end of moves.py, whose bridge functions pose him (the floor press and the single-leg bridge lie down with the same ones, so those stay as they are); here are his hands, his skin, the red and the places the lessons point at.
_DG={}
PNMAT,DGMAT=('mat',-118,108,46),MAT+(34,)      # the plain bridge's mat, wide enough for both hands; the dumbbell one's, as wide as before but standing clear of the shadow floor, which had darkened it
def dg_grip(s):      # one hand shut round the handle: the palm where moves.py's grasp puts it, the fingers and thumb laid round as the sumo deadlift's are
    if s not in _DG: G_,wr=grasp(s); G_={n:m.copy() for n,m in G_.items()}; su_shut(s,G_); _DG[s]=(G_,wr+.05*(G_['wrist']@HAND[s]['pn']))      # a hair closer, as shut fingers reach further round than the open ones it was fitted with and would dig in behind
    return _DG[s]
def dg_way(u):      # where the weight lies on him all through the lift, in the frame of his hips: found where his skin lets it rest (moves.py's laid), step by step, then drawn as one smooth path, since skin folding under it makes each found place jump a little
    if 'way' not in _DG:
        x=np.linspace(0,1,25); q=[]
        for v in x: D,P=bridge_at(float(v)); db=laid(D,P); o=(P[IDX['upperleg01.L']]+P[IDX['upperleg01.R']])/2; o[2]=0; q.append(((db[1]-o)@weight_frame(D))[:2])
        w=np.ones(25); w[[0,-1]]=60.; _DG['way']=np.polyfit(x,np.array(q),5,w=w); d=np.stack([np.polyval(_DG['way'][:,i],x) for i in(0,1)],1)-np.array(q); print('LOG the weight on his hips: its smooth path is off the found places by',np.abs(d).max(0).round(2),'cm')
    return np.array([np.polyval(_DG['way'][:,i],u) for i in(0,1)]+[0.])
def dg_lift(u):      # the dumbbell bridge, from the floor (0) to the straight line (1)
    D,P=bridge_at(u); db=laid(D,P); F_=weight_frame(D); o=(P[IDX['upperleg01.L']]+P[IDX['upperleg01.R']])/2; o[2]=0; c=o+F_@dg_way(u); D['press']=np.vstack([c,F_]); db=(db[0],c)+db[2:]; return D,held(D,P,db),[db,MAT]
MOVES['bridge']=dg_lift
def dg_tagged(f,tag):
    def g(u): D,P,pr=f(u); D=dict(D); D[tag]=np.ones(1); return D,P,[DGMAT if p==MAT else p for p in pr]
    return g
MOVES.update({n:dg_tagged(MOVES[n],'dg') for n in('bridge','bridgesit','bridgelift','bridgetowel','bridgefeet','toohigh')}); MOVES.update({n:dg_tagged(f,'pn') for n,f in MOVES.items() if n.startswith('gb')})
_dg_df=deform
def deform(D,P): X=_dg_df(D,P); return su_fingers(D,P,X) if 'dg' in D or 'pn' in D else X
DG_SOFT=60      # how far the red's edges are softened
def dg_red(o,mains):      # joints.py's paint: the same muscle, its edges soft and its tendon left out, so that it is one clear shape and not a patch with corners
    k=tuple(mains)
    if k not in _DG:
        st=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); b=bulk(list(mains)).astype('f8')
        for _ in range(DG_SOFT): b=.35*b+.65*nbf(b)
        _DG[k]=st((b-.1)/.8)
    for n in('main','bulk'): o.data.attributes[n].data.foreach_set('value',_DG[k].astype('f4'))
    o.data.attributes['tendon'].data.foreach_set('value',np.zeros(NV,'f4'))
def dg_spots(D,P):      # places the lessons point at: between his hands, the skin just above his navel (higher still, clear of his hands, where he holds the weight), the lowest of his near buttock's middle, and the near ends of the towel and the weight
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; h=HEADS[IDX['upperleg01.R']]; b=HEADS[IDX['spine04']]; r={'dgbelly':near(b+np.array([14.,2.,0])),'dgglu':near(h+np.array([-14.,-4.,1.])),'dgham':P[IDX['upperleg01.R']]+D['upperleg02.R']@np.array([-7.,-24.,0])}
    if 'dg' in D: r['dghands']=(P[IDX['finger3-1.R']]+P[IDX['finger3-1.L']])/2; r['dgtowel']=r['dghands']+np.array([-1.,-5.,20.]); r['dgend']=r['dghands']+np.array([0,0,15.]); r['dgbelly']=near(b+np.array([14.,13.,0]))
    return r
