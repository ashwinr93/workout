# tissue.py: working muscles as real muscle (raised, fibred, pale tendons) instead of paint. b.sh tissue.py <view:step,...> <look,...>
exec(open(__import__('os').environ['FIG']+'/t/tones.py').read().split("if __name__=='__main__' and")[0])
FO=np.load(S+'data/form.npz'); _f={k:(FO[k][_i] if BODY=='woman' else FO[k]) for k in FO}
CAMS['s']=((16,-34,0),112,38,440); CAMS['rc']=((0,-22,0),122,10,300); SET['rc']=SET['r']
# look: body, sculpt elsewhere (0..1), muscle dark/light, tendon, how far helpers fade to the body, soft (colour as light, no edge), edge line
LOOKS={
 'real':  dict(body='#8f949a',rest=.4,dark='#4a100f',light='#a8352c',tendon='#a08a7c',helper=.55),
 'green': dict(body='#8f949a',rest=.4,dark='#034a2c',light='#17a566',tendon='#8fa89b',helper=.55),
 'warm':  dict(body='#8f949a',rest=.4,dark='#8f3416',light='#ee7430',tendon='#ffb98a',helper=.6,soft=1),
 'plain': dict(body='#8f949a',rest=.4,dark='#4a100f',light='#a8352c',tendon='#cdb9a4',helper=1.),      # before the muscles show
}
def tissue(body,rest,dark,light,tendon,helper,soft=0,line=0.,amp=.42):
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
    d,td=at('dist'),at('tendon'); mk,hk=at('main'),at('help'); fine,coarse=streak(7.,.16,1.),streak(2.6,.10,7.); fib=mth('ADD',mth('MULTIPLY',fine,.55),mth('MULTIPLY',coarse,.45))
    if soft:
        hot=mth('ADD',mth('MULTIPLY',at('mainS'),1.),mth('MULTIPLY',at('helpS'),1-helper)); hot=mth('MINIMUM',hot,1.); grey=mix(mth('MULTIPLY',at('flesh'),ramp(d,0.,.5,line,0.)),hexc(body),hexc('#4a4f55'))
        c=mix(ramp(hot,.05,.95),grey,mix(ramp(d,0.,.5,.6,0.),mix(mth('MULTIPLY',fib,.5),hexc(light),hexc(dark)),hexc(dark)))
    else:
        flesh=mix(fib,hexc(dark),hexc(light)); flesh=mix(mth('MULTIPLY',td,mth('ADD',mth('MULTIPLY',fib,.3),.5)),flesh,hexc(tendon)); flesh=mix(ramp(d,0.,.35,.75,0.),flesh,hexc(dark))
        grey=mix(mth('MULTIPLY',at('flesh'),ramp(d,0.,.4,line,0.)),hexc(body),hexc('#4a4f55')); mm,hh=ramp(mk,.4,.6),ramp(hk,.4,.6)
        c=mix(mm,mix(hh,grey,mix(helper,flesh,hexc(body))),flesh)
    K_.new(c,b.inputs['Base Color'])
    on=mth('MAXIMUM',ramp(mk,.4,.6),ramp(hk,.4,.6)); k=mth('MAXIMUM',on,rest); k=mth('MULTIPLY',k,at('flesh'))
    dome=mth('SUBTRACT',1.,mth('EXPONENT',mth('MULTIPLY',d,-1.1))); h=mth('MULTIPLY',mth('MULTIPLY',dome,amp),mth('SUBTRACT',1.,mth('MULTIPLY',td,.45)))
    fibh=mth('MULTIPLY',mth('MULTIPLY',mth('SUBTRACT',fib,.5),ramp(d,0.,.6)),mth('ADD',mth('MULTIPLY',on,.075),.02)); h=mth('MULTIPLY',mth('ADD',h,fibh),k)
    ds=N.new('ShaderNodeDisplacement'); ds.inputs['Midlevel'].default_value=0; ds.inputs['Scale'].default_value=1/K; K_.new(h,ds.inputs['Height']); K_.new(ds.outputs[0],out.inputs['Displacement'])
    K_.new(mix(mth('MULTIPLY',on,mth('SUBTRACT',1.,td)),(.55,)*3,(.42,)*3),b.inputs['Roughness']); return m
_pt=paint
def paint(o,mains,helps,side=0,hside=0):
    _pt(o,mains,helps,side,hside)
    for n in _f: attr(o,n,_f[n])
    for n,g,s in(('mainS',mains,side),('helpS',helps,hside)):
        x=mask(g,s).copy()
        for _ in range(160): x=.2*x+.8*nbf(x)
        attr(o,n,x)
_pn=paint
def paint(o,mains,helps,side=0,hside=0): _pn(o,[] if PLAIN else mains,[],side,hside)
PLAIN=False
def tmats(n): q=mats('navy'); q['iron']=mat_principled('i',hexc('#2858ac'),.45); q['pad']=mat_principled('p',hexc('#143768'),.6); q['body']=tissue(**LOOKS[n]); q['eye']=mat_principled('e',hexc(LOOKS[n]['body']),.4); return q
if __name__=='__main__' and sys.argv[-2]=='film':      # tissue.py film <view,look,from,to,steps>
    key,n,lo,hi,c=sys.argv[-1].split(','); PLAIN=n=='plain'; m=tmats(n); rims=RIMS(); d=f'{S}out/film-{BODY[0]}-{key}-{n}'; os.makedirs(d,exist_ok=True)
    for i in range(int(c)):
        o,ob,slot=stage(key,float(lo)+(float(hi)-float(lo))*i/(int(c)-1)); put(m,o,slot,rims); shot(f'{d}/{i:03d}.png')
        for q in[o]+ob: bpy.data.meshes.remove(q.data)
elif __name__=='__main__' and sys.argv[-2]=='anchors':      # tissue.py anchors <view,from,to,steps>: where each muscle sits in the picture, for its name
    from bpy_extras.object_utils import world_to_camera_view as wtc
    key,lo,hi,c=sys.argv[-1].split(','); mains,helps=SET[key][1]; res={g:[] for g in mains+helps}
    for i in range(int(c)):
        o,ob,slot=stage(key,float(lo)+(float(hi)-float(lo))*i/(int(c)-1)); bpy.context.view_layer.update(); sc.view_layers[0].update(); v=np.empty(NV*3,'f4'); nn=np.empty(NV*3,'f4'); o.data.vertices.foreach_get('co',v); o.data.vertices.foreach_get('normal',nn); v,nn=v.reshape(-1,3),nn.reshape(-1,3); cl=np.array(CAM.matrix_world.translation)
        for g in res:
            x=(mask([g],SET[key][2].get('side',0))>.5)&(np.einsum('ij,ij->i',nn,cl-v)>.35*np.linalg.norm(cl-v,axis=1))
            if key[0]=='r': x&=SIDE>0
            q=wtc(sc,CAM,Vector(v[x].mean(0))) if x.sum()>200 else None; res[g].append([round(q.x,4),round(1-q.y,4)] if q else None)
        for q in[o]+ob: bpy.data.meshes.remove(q.data)
    json.dump(res,open(f'{S}out/anchors-{key}.json','w')); print('LOG',{g:(a[0],a[-1]) for g,a in res.items()})
elif __name__=='__main__':
    a,names=sys.argv[-2].split(','),sys.argv[-1].split(','); MT={n:tmats(n) for n in names}; rims=RIMS()
    for x in a:
        key,k=x.split(':'); o,ob,slot=stage(key,k)
        for n in names: put(MT[n],o,slot,rims); shot(f'{S}out/tis-{key}-{n}.png')
        for q in[o]+ob: bpy.data.meshes.remove(q.data)
