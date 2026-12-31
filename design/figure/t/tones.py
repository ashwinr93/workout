# Colour schemes for the figure. In every one, four things that touch must stay apart: backdrop, body, kit, working muscles.
# b.sh tones.py <view:step,...> <scheme,...>  -> out/tone-<view>-<scheme>.png, plus an 'id' picture saying which pixel is what (check with tonecheck.py)
exec(open(__import__('os').environ['FIG']+'/t/render.py').read().split("if __name__=='__main__'")[0])
SCH={ # body, its muscle lines, weights, bench pad, bench frame, edge light, main muscle, helper muscle
 'now':   ('#b3b7bc','#6e747b','#2b2f34','#4a5057','#2b2f34',0,None,None),
 'c':     ('#8d939a','#3b4148','#30363d','#3a4149','#30363d',.35,None,None),      # turned down: the bench sinks into the backdrop
 'mid':   ('#b4b8bd','#5a6068','#020203','#030304','#020203',.12,'#0c9a56','#3fae7b'),      # on 'mid': black kit, light body, backdrop halfway
 'navy':  ('#a1a6ac','#454b52','#1a4488','#1a4488','#7d848c',.25,'#0c9a56','#3fae7b'),      # on 'night': the kit has its own colour
 'pale':  ('#7a8189','#2b3036','#020203','#030304','#020203',0,'#10b868','#3cc486'),      # on 'pale': black kit, mid-grey body
}
SET['gm'],CAMS['gm']=SET['g'],CAMS['g']      # the squat on a mat
def idmat(kit):
    m=bpy.data.materials.new('id'); m.use_nodes=True; t=m.node_tree; N=t.nodes; N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); t.links.new(e.outputs[0],o.inputs[0])
    if kit: e.inputs[0].default_value=(0,0,1,1); return m
    last=(1,1,1,1)
    for n,c in(('help',(0,1,0,1)),('main',(1,0,0,1))):
        a=N.new('ShaderNodeAttribute'); a.attribute_name=n; g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.5; t.links.new(a.outputs['Fac'],g.inputs[0]); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; t.links.new(g.outputs[0],x.inputs['Factor']); x.inputs[7].default_value=c
        if isinstance(last,tuple): x.inputs[6].default_value=last
        else: t.links.new(last,x.inputs[6])
        last=x.outputs[2]
    t.links.new(last,e.inputs[0]); return m
def mats(n):
    if n=='id': k=idmat(1); b=idmat(0); return dict(body=b,eye=b,iron=k,pad=k,frame=k,chrome=k,cloth=k,rim=0)
    b,g,i,p,f,r,m,h=SCH[n]; kw={}; kw.update({'main':m,'main2':'#087040'} if m else {}); kw.update({'help_':h} if h else {})
    return dict(body=body_mat(base=b,groove=g,**kw),eye=mat_principled('e',hexc(b),.4),iron=mat_principled('i',hexc(i),.45),pad=mat_principled('p',hexc(p),.6),frame=mat_principled('f',hexc(f),.45),chrome=chrome,cloth=cloth,rim=r)
def put(m,o,slot,rims):
    o.data.materials[0]=m['body']
    for q,s in slot: q.data.materials[0]=m[s] if s in m else bbl_mat(s) if s in(*BBL_KINDS,*RCK_KINDS) else bp_mat(s) if s in BP_KINDS else gym_mat(s) if s in GYM_KINDS else ws_mat() if s=='wstowel' else sc_floormat() if s=='scfloor' else wc_wallmat()      # the wall (calf.py) and the wall slide's towel (wallslide.py) and the carry's floor lines (suitcase.py) keep their own
    for e_,_ in EY: e_.data.materials[0]=m['eye']
    for l in rims: l.data.energy=60*m['rim']; l.hide_render=m['rim']==0
def stage(key,k):
    ex,g,kw=SET[key]; D,P,pr=pose(ex,mixF(ex,float(k))); set_base(deform(D,P)); o=build(); o.data.materials.clear(); o.data.materials.append(M); paint(o,*g,**kw); eyes(D,P,eye); ob=make(pr,iron,chrome,pad); ob+=box((-55,FL-1.2,-48),(62,FL+.6,48),pad,.5) if key[-1]=='m' else []; camera(*CAMS[key])
    return o,ob,[(q,q.data.materials[0].name if q.data.materials[0].name in(*BP_KINDS,*BBL_KINDS,*RCK_KINDS,*GYM_KINDS) else 'wall' if q.data.materials[0].name.startswith('wall') else 'scfloor' if q.data.materials[0].name.startswith('scfloor') else 'wstowel' if q.data.materials[0].name.startswith('wstowel') else 'pad' if q.data.materials[0]==pad else 'chrome' if q.data.materials[0]==chrome else 'cloth' if q.data.materials[0]==cloth else 'frame' if any(p[0] in('bench','seat','ipbench','crbench','sobench','cgbench') for p in pr) and len(q.data.vertices)<=8 else 'iron') for q in ob]
def film(key,name,lo,hi,n):      # tones.py film <view,scheme,from,to,steps>
    m=mats(name); rims=RIMS(); d=f'{S}out/film-{BODY[0]}-{key}-{name}'; os.makedirs(d,exist_ok=True)
    for i in range(int(n)):
        o,ob,slot=stage(key,float(lo)+(float(hi)-float(lo))*i/(int(n)-1)); put(m,o,slot,rims); shot(f'{d}/{i:03d}.png')
        for q in[o]+ob: bpy.data.meshes.remove(q.data)
def RIMS(): return[area((-150,120,z),(0,10,0),60,1,(.9,.96,1)) for z in(-190,190)]
if __name__=='__main__' and sys.argv[-2]=='film': film(*sys.argv[-1].split(','))
elif __name__=='__main__':
    a,names=sys.argv[-2].split(','),sys.argv[-1].split(','); names=['id']+names; MT={n:mats(n) for n in names}
    rims=RIMS()
    for x in a:
        key,k=x.split(':'); o,ob,slot=stage(key,k)
        for n in names: put(MT[n],o,slot,rims); shot(f'{S}out/tone-{key}-{n}.png')
        for q in[o]+ob: bpy.data.meshes.remove(q.data)
