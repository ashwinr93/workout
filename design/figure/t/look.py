import os
exec(open(__import__('os').environ['FIG']+'/t/scene.py').read())
Z=np.load(S+'data/fields.npz'); lab=Z['lab']; KEYS=list(Z['keys']); margin,phase=Z['margin'],Z['phase']; SIDE=np.where(np.load(S+'data/lab2.npz')['H'][:,2]>0,1,-1)
if BODY=='woman': _i=np.load(S+'data/w2m.npy'); lab,margin,phase,SIDE=lab[_i],margin[_i],phase[_i],SIDE[_i]
_H=np.load(S+'data/lab2.npz')['H'].astype('f8'); _H=_H[_i] if BODY=='woman' else _H; CLOTH=np.minimum(91.5-_H[:,1]-.0*_H[:,2],_H[:,1]-(66.+.0*_H[:,0])); CLOTH=np.where(np.abs(_H[:,2])>19.5,-9,CLOTH); CLOTH=np.clip(CLOTH,-9,9)
GRP={'gmax':['gmax'],'quads':['rf','vl','vm'],'hams':['bf','st','sm'],'glutes':['gmax','gmed'],'adductors':['addl','addm','grac'],'lats':['lat','teresMaj'],'upperback':['trapM','trapL','rhom','infra'],'biceps':['biceps','brachialis'],'reardelts':['deltR'],'forearms':['foreExt','foreFlex','brachiorad'],'lowerback':['erector'],'hipflexors':['tfl','sart'],'calves':['gasM','gasL','soleus'],'chest':['pec'],'triceps':['triLong','triLat','triMed'],'abs':['abs'],'shoulders':['deltF','deltM','deltR'],'frontdelts':['deltF'],'sidedelts':['deltM'],'upperchest':['pec']}
UPPER_CM=(lambda h:-.2123*h[:,0]+.1884*h[:,1]+.0354*np.abs(h[:,2])-21.965)(_H)/.286; UPPERPEC=UPPER_CM>0      # the part of the chest that comes from the collarbone. The atlas has it as a piece of its own; this plane parts the skin over it from the rest as the atlas does, 98.9% the same; UPPER_CM: how far above it, cm
NV=len(lab); _m={}
def nbf(x): return (np.bincount(E3[:,0],x[E3[:,1]],NV)+np.bincount(E3[:,1],x[E3[:,0]],NV))/D3
def mask(groups,side=0):
    k=(tuple(groups),side)
    if k not in _m:
        ids=[KEYS.index(q) for g in groups for q in GRP[g] if q in KEYS]; x=(np.isin(lab,ids)&((SIDE*side>=0) if side else True)).astype('f8')
        if 'upperchest' in groups and 'chest' not in groups: x*=~((lab==KEYS.index('pec'))&~UPPERPEC)
        for _ in range(5): x=.35*x+.65*nbf(x)
        _m[k]=x
    return _m[k]
def body_mat(base='#b3b7bc',main='#1fcb7c',main2='#0f9c5c',help_='#7fcfa8',rough=.5,relief=1.,fibre=1.,tint=None,skin=0.,groove='#6e747b'):
    m=mat_principled('body',hexc(base),rough,0,.4); t=m.node_tree; N=t.nodes; K_=t.links; b=N['Principled BSDF']
    def at(n): a=N.new('ShaderNodeAttribute'); a.attribute_name=n; return a.outputs['Fac']
    def mth(op,*v):
        x=N.new('ShaderNodeMath'); x.operation=op
        for i,q in enumerate(v):
            if isinstance(q,(int,float)): x.inputs[i].default_value=q
            else: K_.new(q,x.inputs[i])
        return x.outputs[0]
    def ramp(v,lo,hi,a=0.,c=1.):
        r=N.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; K_.new(v,r.inputs['Value'])
        for n_,q in(('From Min',lo),('From Max',hi),('To Min',a),('To Max',c)): r.inputs[n_].default_value=q
        return r.outputs['Result']
    def mix(f,a,c):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; K_.new(f,x.inputs['Factor'])
        for i,v in((6,a),(7,c)):
            if isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
            else: K_.new(v,x.inputs[i])
        return x.outputs[2]
    fl,mg,ph=at('flesh'),at('margin'),mth('MULTIPLY',at('phase'),1.3); mk,hk=ramp(at('main'),.4,.6),ramp(at('help'),.4,.6)
    gr=ramp(mg,.0,.45,1.,0.); s1=mth('SINE',mth('MULTIPLY',ph,2*math.pi)); s2=mth('SINE',mth('ADD',mth('MULTIPLY',ph,2*math.pi*2.37),1.3)); fb=mth('ADD',mth('MULTIPLY',s1,.34),mth('MULTIPLY',s2,.16)); fb=mth('MULTIPLY',mth('ADD',fb,.5),mth('SUBTRACT',1.,gr))  # 0..1
    on=mth('MAXIMUM',mk,hk)
    bc=mix(mth('MULTIPLY',gr,.30*relief),hexc(base),hexc(groove))
    c=mix(hk,bc,mix(gr,mix(mth('MULTIPLY',fb,.4),hexc(help_),hexc('#5cb489')),hexc('#4b8f6d'))); 
    if skin: c=mix(hk,mix(mth('MULTIPLY',gr,.12),hexc(base),hexc('#8f5f49')),mix(gr,mix(mth('MULTIPLY',fb,.4),hexc(help_),hexc('#5cb489')),hexc('#4b8f6d'))); c=mix(ramp(at('cloth'),-.12,.12),c,hexc('#23282f'))
    c=mix(mk,c,mix(gr,mix(fb,hexc(main2),hexc(main)),hexc('#075a34'))); K_.new(c,b.inputs['Base Color'])
    h=mth('ADD',mth('MULTIPLY',gr,mth('ADD',-.75*relief,mth('MULTIPLY',on,-.7*relief))),mth('MULTIPLY',fb,mth('ADD',mth('MULTIPLY',mk,.38*fibre),mth('MULTIPLY',hk,.22*fibre)))); h=mth('ADD',h,mth('MULTIPLY',mth('MULTIPLY',fb,fl),.12*fibre))
    bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.0016; bp.inputs['Strength'].default_value=1.; K_.new(h,bp.inputs['Height']); K_.new(bp.outputs['Normal'],b.inputs['Normal'])
    if skin: b.inputs['Subsurface Weight'].default_value=skin; b.inputs['Subsurface Radius'].default_value=(1.,.35,.2); b.inputs['Subsurface Scale'].default_value=.012
    K_.new(mix(mk,(rough,)*3,(.38,)*3),b.inputs['Roughness']); return m
def paint(o,mains,helps,side=0,hside=0):
    attr(o,'main',mask(mains,side)); attr(o,'help',mask(helps,hside) if helps else np.zeros(NV)); attr(o,'margin',np.where(lab>=0,margin,1.)); attr(o,'phase',phase); attr(o,'flesh',lab>=0); attr(o,'cloth',CLOTH)
_bd=build
def build(name='BODY'):      # a neutral figure: the finest skin detail eased away at the chest and groin
    o=_bd(name); m=o.data; v=np.empty(NV*3,'f4'); m.vertices.foreach_get('co',v); v=v.reshape(-1,3).astype('f8')
    global SOFT
    if SOFT is None:
        R=ours(v); hc=(head('upperleg01.L')+head('upperleg01.R'))/2; w=np.exp(-(((R[:,1]-hc[1]+5)/8)**2+(R[:,2]/6)**2+((R[:,0]-hc[0]-6)/11)**2))
        sh=head('upperarm01.R')[1]; ch=(R[:,1]<sh-6)&(R[:,1]>sh-26)
        for sg in(1,-1):
            q=ch&(R[:,2]*sg>5)&(R[:,2]*sg<16); t=R[q][np.argmax(R[q][:,0])]; w=np.maximum(w,1.3*np.exp(-(np.linalg.norm(R-t,axis=1)/2.6)**2))
        SOFT=np.clip(w*1.6-.25,0,1)
    global SUB
    if SUB is None:
        i=np.where(SOFT>.01)[0]; near=np.zeros(NV,bool); near[i]=True; e=E3[near[E3[:,0]]|near[E3[:,1]]]; u,inv=np.unique(e,return_inverse=True); SUB=(u,inv.reshape(-1,2),SOFT[u]*near[u],D3[u])
    u,e,w,d=SUB; x=v[u]
    for _ in range(45):
        for a in range(3): q=x[:,a]; x[:,a]=q+w*((np.bincount(e[:,0],q[e[:,1]],len(u))+np.bincount(e[:,1],q[e[:,0]],len(u)))/d-q)
    v[u]=x
    m.vertices.foreach_set('co',v.astype('f4').ravel()); m.update(); return o
SOFT=SUB=None
def lights(k=1.):
    area((190,190,190),(0,0,0),190,80*k,(1,.985,.96)); area((120,60,-240),(0,0,0),200,22*k,(.93,.97,1)); area((-220,170,-130),(0,20,0),130,70*k); area((-150,130,230),(0,10,0),120,45*k)
def plant(D,P,x=8):
    an=np.mean([P[IDX['foot'+s]] for s in('.L','.R')],0); rest=HEADS[IDX['foot.L']]; return P+np.array([x-an[0],rest[1]-an[1],0])

sc_look=('Standard','None',.0)
