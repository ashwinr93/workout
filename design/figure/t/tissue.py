# tissue.py: working muscles as real muscle (raised, fibred, pale tendons) instead of paint. b.sh tissue.py <view:step,...> <real|plain>
exec(open(__import__('os').environ['FIG']+'/t/tones.py').read().split("if __name__=='__main__' and")[0])
FO=np.load(S+'data/form.npz'); _f={k:(FO[k][_i] if BODY=='woman' else FO[k]) for k in FO}
CAMS['s']=((16,-34,0),112,38,440); CAMS['rc']=((0,-22,0),122,10,300); SET['rc']=SET['r']
# body, form elsewhere (0..1), muscle dark and light, tendon. The owner's pick, 2026-12-27: red, main muscles only
# rest: how strongly the lines between resting muscles show; .4 read as cracks (the owner's pick, 2026-12-28)
def _red(dark,light,tendon='#b9a79c',**k): return dict(body='#8f949a',rest=.18,dark=dark,light=light,tendon=tendon,**k)
LOOKS={
 'soft':  _red('#8f2a26','#c04a40'),      # clear red
 'muted': _red('#84403d','#b0635c'),      # quieter, a little grey in it
 'deep':  _red('#74202a','#a93a42'),      # darker, towards wine
}
LOOKS['real']=LOOKS[os.environ.get('RED','soft')]; LOOKS['plain']=dict(LOOKS['real'])      # plain: before the muscles show
ALONG=(.12,.08)      # how often the streaks break along the fibres, per cm
def tissue(body,rest,dark,light,tendon,amp=.42):      # the muscle rises out of the body and fades into it: no outline, one swell over neighbours that work together, a quiet seam between them
    m=mat_principled('tissue',hexc(body),.55,0,.35); m.displacement_method='BOTH'; t=m.node_tree; N=t.nodes; K_=t.links; b=N['Principled BSDF']; out=N['Material Output']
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
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'
        if isinstance(f,(int,float)): x.inputs['Factor'].default_value=f
        else: K_.new(f,x.inputs['Factor'])
        for i,v in((6,a),(7,c)):
            if isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
            else: K_.new(v,x.inputs[i])
        return x.outputs[2]
    def streak(across,along,seed):      # long thin noise laid along the fibres
        c=N.new('ShaderNodeCombineXYZ'); K_.new(mth('MULTIPLY',at('phase'),across),c.inputs[0]); K_.new(mth('MULTIPLY',at('along'),along),c.inputs[1]); c.inputs[2].default_value=seed
        q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=1.; q.inputs['Detail'].default_value=2.; K_.new(c.outputs[0],q.inputs['Vector']); return ramp(q.outputs['Fac'],.3,.7)
    d,td,bk=at('dist'),at('tendon'),at('bulk'); fine,coarse=streak(7.,ALONG[0],1.),streak(2.6,ALONG[1],7.); fib=mth('ADD',mth('MULTIPLY',fine,.5),mth('MULTIPLY',coarse,.5)); on=mth('MULTIPLY',ramp(bk,.36,.62),mth('SUBTRACT',1.,ramp(td,.15,.95))); deep_=ramp(bk,.45,.95)
    flesh=mix(mth('ADD',.25,mth('MULTIPLY',fib,.75)),hexc(dark),hexc(light)); flesh=mix(mth('MULTIPLY',td,.35),flesh,hexc(tendon)); flesh=mix(ramp(d,0.,.55,.38,0.),flesh,hexc(dark)); c=mix(on,hexc(body),flesh)
    K_.new(c,b.inputs['Base Color'])
    dome=mth('SUBTRACT',1.,mth('EXPONENT',mth('MULTIPLY',d,-1.1))); grey=mth('MULTIPLY',mth('MULTIPLY',mth('MULTIPLY',dome,amp*rest),at('flesh')),mth('SUBTRACT',1.,on))
    red=mth('ADD',mth('MULTIPLY',deep_,amp*.62),mth('MULTIPLY',mth('MULTIPLY',dome,amp*.38),on)); red=mth('MULTIPLY',red,mth('SUBTRACT',1.,mth('MULTIPLY',td,.45)))
    fibh=mth('MULTIPLY',mth('MULTIPLY',mth('SUBTRACT',fib,.5),deep_),.06); h=mth('ADD',mth('ADD',mth('ADD',grey,red),fibh),at('push'))      # push: thicker or thinner than at rest, in cm (flex.py); nothing where it isn't set
    ds=N.new('ShaderNodeDisplacement'); ds.inputs['Midlevel'].default_value=0; ds.inputs['Scale'].default_value=1/K; K_.new(h,ds.inputs['Height']); K_.new(ds.outputs[0],out.inputs['Displacement'])
    K_.new(mix(mth('MULTIPLY',on,mth('SUBTRACT',1.,td)),(.55,)*3,(.5,)*3),b.inputs['Roughness']); return m
_pt=paint; _bk={}
def bulk(mains,side=0):      # how deep inside the working muscles a point lies, taken together, so two that touch share one swell
    k=(tuple(mains),side)
    if k not in _bk:
        x=mask(mains,side)
        for _ in range(14 if 'frontdelts' in mains else 45): x=.35*x+.65*nbf(x)
        if 'upperchest' in mains: x=np.minimum(1.25*bulk(['chest'],side),.66+np.minimum(0,UPPER_CM)*.032)      # the upper chest in full red, fading over the 9 cm below it: the rest of the chest works too, but less, and a red that stops at the line looks like a strap
        _bk[k]=x
    return _bk[k]
def paint(o,mains,helps,side=0,hside=0):
    _pt(o,[] if PLAIN else mains,[],side,hside)
    for n in _f: attr(o,n,_f[n])
    attr(o,'bulk',np.zeros(NV) if PLAIN else bulk(mains,side))
PLAIN=False
def tmats(n): q=mats('navy'); q['iron']=mat_principled('i',hexc('#2858ac'),.45); q['pad']=mat_principled('p',hexc('#143768'),.6); q['body']=tissue(**LOOKS[n]); q['eye']=mat_principled('e',hexc(LOOKS[n]['body']),.4); return q
def anchors(key,o):      # where each main muscle sits in the picture, for its name (the near side only)
    from bpy_extras.object_utils import world_to_camera_view as wtc
    sc.view_layers[0].update(); v=np.empty(NV*3,'f4'); nn=np.empty(NV*3,'f4'); o.data.vertices.foreach_get('co',v); o.data.vertices.foreach_get('normal',nn); v,nn=v.reshape(-1,3),nn.reshape(-1,3); cl=np.array(CAM.matrix_world.translation); r={}
    for g in SET[key][1][0]:
        x=(mask([g],SET[key][2].get('side',0))>.5)&(np.einsum('ij,ij->i',nn,cl-v)>.35*np.linalg.norm(cl-v,axis=1))&(SIDE>0); q=wtc(sc,CAM,Vector(v[x].mean(0))) if x.sum()>200 else None; r[g]=[round(q.x,4),round(1-q.y,4)] if q else None
    return r
if __name__=='__main__':
    a,names=sys.argv[-2].split(','),sys.argv[-1].split(','); MT={n:tmats(n) for n in names}; rims=RIMS()
    for x in a:
        key,k=x.split(':'); o,ob,slot=stage(key,k)
        for n in names: put(MT[n],o,slot,rims); shot(f'{S}out/tis-{key}{k}-{n}.png')
        for q in[o]+ob: bpy.data.meshes.remove(q.data)
