# flex.py: the deadlift's working muscles doing their work: longer and thinner on the way down, shorter and thicker on the way up, the fibres sliding with them. Lengths from data/lengths.json (lengths.mjs).
# A lesson's muscles: b.sh flex.py lesson <exercise> (its 'work' part in shots.py); STEPS and LOOKS as in joints.py.
# A squat's quads and glutes: step 0 stood, 40 at the bottom (SQUATS: which exercise, seen in which view).
# EX=bridge: the same for the bridge's glutes (step 0 on the floor, 40 at the top; EX=bridge NAME=bridge PART=work LOOKS=real VIEW=BZ).
# b.sh flex.py <step,...> -> out/st-flex-<step>-<look>.png; b.sh flex.py film -> out/flex-rep-<look>/NNN.png and out/anchors-flex-rep.json. GAIN: how many times true the thickness change is drawn. NAME=rdlreveal PART=work LOOKS=real VIEW=DW: the working muscles of the first Romanian deadlift film itself (after joints.py has made its other pictures).
exec(open(__import__('os').environ['FIG']+'/t/joints.py').read().split("\nSPP=int(")[0])
WORK=next(q for q in PARTS[sys.argv[-1]] if q[0]=='work') if sys.argv[-2]=='lesson' else None
GAIN=float(os.environ.get('GAIN',3)); LEN=json.load(open(S+'data/lengths.json')); HAMS,QUADS=('bf','st','sm'),('rf','vl','vm'); EX=os.environ.get('EX',{'b':'bridge','gb':'gb','r':'rdl'}.get(WORK[1],SET[WORK[1]][0]) if WORK else 'rdl'); SQUAT=EX in SQUATS; VK,LONG,SHORT=({'bridge':'b','gb':'gb'}[EX],0,40) if EX in('bridge','gb') else (WORK[1] if WORK else SQUATS[EX],40,0) if SQUAT else ('r',1,40); LEN=LEN[{'gb':'bridge'}.get(EX,EX)] if EX!='rdl' else LEN; USED=[n for n in HAMS+QUADS if n in LEN]      # LONG: the step where the muscles are longest; SHORT where they are shortest
set_base(RESTB); _o=build(); _v=np.empty(NV*3,'f4'); _o.data.vertices.foreach_get('co',_v); XR=ours(_v.reshape(-1,3).astype('f8')); bpy.data.meshes.remove(_o.data)
Lb={q:lab==KEYS.index(q) for q in HAMS+QUADS+('gmax',)}; ph0,al0=phase.copy(),_f['along'].copy(); ph=phase.copy().astype('f8'); al=_f['along'].copy(); DEPTH=np.zeros(NV)
# glutes: fibres fan in to the back of the thigh bone, 44 (lowest) to 68 degrees (highest) below level, as Delp's three paths run, laid round the hip
for s,sg in(('.R',1),('.L',-1)):
    m=Lb['gmax']&(SIDE*sg>0); q=XR[m]-HEADS[IDX['upperleg01'+s]]; r=np.stack([10*np.arctan2(q[:,2]*sg+4,-q[:,0])-17,q[:,1]+17],1); ph[m]=np.arctan2(r[:,1],-r[:,0])*24/1.05; al[m]=np.linalg.norm(r,axis=1)
    kn_=HEADS[IDX['lowerleg01'+s]][1]
    for n in HAMS+QUADS*SQUAT: m=Lb[n]&(SIDE*sg>0); al[m]=XR[m][:,1]-kn_
phase=ph.astype('f4'); H0=6.; H1=30.      # the hamstrings' flesh: from about 6 cm above the knee up to the fold
hm=np.any([Lb[n] for n in(QUADS if SQUAT else HAMS)],0); t_=np.clip((al-H0)/(H1-H0),0,1); prof=np.where(hm,np.sin(np.pi*(.12+.80*t_))**.8,0.)
# depth of the flesh at its fullest, cm: about the atlas's own (its three hamstrings together 778 cm3 over 35 cm; gluteus maximus 381 cm3)
DEPTH=np.where(hm,3.5*prof,np.where(Lb['gmax'],2.8,0.))
for _ in range(60): DEPTH=.35*DEPTH+.65*nbf(DEPTH)
def flesh(n,k): L=LEN[n]['flesh' if n!='gmax' else 'whole']; return float(np.interp(k,range(41),L))/L[SHORT]      # 1 standing; the glutes by their whole length, since their tendon's share is uncertain
def swell(n,k): f=lambda q:flesh(n,q)**-.5; return f(k)/((f(SHORT)+f(LONG))/2)-1      # thickness for the same volume, against the middle of the rep
_e=E3; _l0=np.linalg.norm(XR[_e[:,0]]-XR[_e[:,1]],axis=1); _al=np.abs(al[_e[:,0]]-al[_e[:,1]])>.85*np.maximum(_l0,1e-6); _E={n:_e[(_l0>.02)&_al&Lb[n][_e[:,0]]&Lb[n][_e[:,1]]] for n in Lb}
def reach(o): v=np.empty(NV*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); return {n:float(np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1).sum()) for n,e in _E.items()}
D_,P_,_=pose(EX,mixF(EX,SHORT)); set_base(deform(D_,P_)); _o=build(); STAND=reach(_o); bpy.data.meshes.remove(_o.data)
def flexed(o,k):      # the skin itself stretches a little (4 to 12 per cent at the bottom): the fibres slide by what is left
    sk={n:x/STAND[n] for n,x in reach(o).items()}
    a=al.copy(); g=np.zeros(NV)
    for n in USED: m=Lb[n]; a[m]=H0+(al[m]-H0)/(flesh(n,k)/sk[n]); g[m]=swell(n,k)
    m=Lb['gmax']; a[m]=al[m]/(flesh('gmax',k)/sk['gmax']); g[m]=swell('gmax',k)
    w=np.where(hm|Lb['gmax'],1.,0.); num=g.copy()
    for _ in range(40): num=.35*num+.65*nbf(num); w=.35*w+.65*nbf(w)
    g=num/np.maximum(w,1e-3); b=bulk(SET[VK][1][0]); b=b*b*(3-2*b); push=GAIN*g*DEPTH*np.clip(b,0,1)
    o.data.attributes['along'].data.foreach_set('value',a.astype('f4')); attr(o,'push',push); return push
SPP=int(os.environ.get('SPP',24)); LOOKS['today']=dict(LOOKS['real']); MT={'today':tmats('today')}; ALONG=(.30,.26); LOOKS['real']=_red('#7c2420','#cc5548')      # the same clear red, its fibres a little plainer, so their slide can be seen
MT.update({n:tmats(n) for n in('plain','real')}); rims=RIMS(); VIEW=eval(os.environ.get('VIEW','((6,-10,0),118,8,345)')); CAMS[VK]=VIEW
def one_(k,path,looks):
    o,ob,slot=stage(VK,k); D,P=POSED['D'],POSED['P']; pose_bones(D,P); a=anchors(VK,o); a.update(spots(D,P)); a.update(ends_(o)); 'rn' in D and (bq_smooth(o),rn_red(o)); ('dg' in D or 'pn' in D) and (bq_smooth(o),dg_red(o,SET[VK][1][0])); push=flexed(o,k); main=np.empty(NV,'f4'); q=o.data.attributes['bulk'].data; q.foreach_get('value',main); pq=o.data.attributes['push'].data
    now=np.empty(NV,'f4'); aq,fq=(o.data.attributes[n].data for n in('along','phase')); aq.foreach_get('value',now)
    for l in looks:      # today: the film as it was, a fixed muscle, for comparing
        if l=='mask': pq.foreach_set('value',push.astype('f4')); o.data.update(); mask_shot(path(l),o,slot); continue
        aq.foreach_set('value',al0 if l=='today' else now); fq.foreach_set('value',(ph0 if l=='today' else phase).astype('f4')); q.foreach_set('value',main*0 if l=='plain' else main); pq.foreach_set('value',(push if l=='real' else push*0).astype('f4')); o.data.update(); put(MT[l],o,slot,rims); shot(path(l))
    print('LOG FLEX',k,'push cm '+('quads' if SQUAT else 'hams'),push[hm][np.argmax(np.abs(push[hm]))].round(2),'glutes',push[Lb['gmax']][np.argmax(np.abs(push[Lb['gmax']]))].round(2))
    for z in[o]+ob: bpy.data.meshes.remove(z.data)
    return a
def ends_(o):      # both ends of the near hamstring and the near glute along their fibres, in the picture, for arrows
    from bpy_extras.object_utils import world_to_camera_view as wtc
    v=np.empty(NV*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); r={}
    for n,g in(('ham','bf'),('glu','gmax')):
        m=Lb[g]&(SIDE>0)
        for e_,(a_,b_) in(('0',(5,15)),('1',(85,95))): lo,hi=np.percentile(al[m],[a_,b_]); x=m&(al>=lo)&(al<=hi); q=wtc(sc,CAM,Vector(v[x].mean(0))); r[n+e_]=[round(q.x,4),round(1-q.y,4)]
    return r
if __name__=='__main__':
    if WORK:
        _,_,lo,hi,n,c0,c1,looks=WORK; looks=os.environ.get('LOOKS',looks).split(','); n=min(n,int(os.environ.get('STEPS',n))); d=f'{S}out/{sys.argv[-1]}-work'; A=[]
        for l in looks:
            os.makedirs(f'{d}-{l}',exist_ok=True)
            for q in os.listdir(f'{d}-{l}'):
                if int(q[:3])>=n: os.remove(f'{d}-{l}/{q}')
        from resume import Resume; had=Resume(S,f'{sys.argv[-1]}-work',n,looks,VK,lo,hi,c0,c1)      # carries on where it stopped
        for i in range(n): CAMS[VK]=cam(c0,c1,i/(n-1)); at=lambda l:f'{d}-{l}/{i:03d}.png'; A.append(had(i,[at(l) for l in looks],lambda:one_(lo+(hi-lo)*i/(n-1),at,looks)))
        had.say()
        json.dump({q:[x[q] for x in A] for q in A[0]},open(f'{S}out/anchors-{sys.argv[-1]}-work.json','w')); sys.exit()
    if sys.argv[-1]=='film':
        n=int(os.environ.get('STEPS',31)); A=[]; NAME,PART=os.environ.get('NAME','flex'),os.environ.get('PART','rep'); d=f'{S}out/{NAME}-'; looks=os.environ.get('LOOKS','real,today').split(',')
        for l in[PART+'-'+l for l in looks]+(['zoom-plain'] if 'today' in looks else []): os.makedirs(d+l,exist_ok=True)
        for i in range(13 if 'today' in looks else 0):      # the camera comes in
            CAMS[VK]=cam(DB_,VIEW,i/12); one_(40,lambda l:f'{d}zoom-{l}/{i:03d}.png',('plain',))
        CAMS[VK]=VIEW
        for i in range(n): A.append(one_(40+(LONG-40)*(i if EX=='rdl' else n-1-i)/(n-1),lambda l:f'{d}{PART}-{l}/{i:03d}.png',looks))
        json.dump({q:[x[q] for x in A] for q in A[0]},open(f'{S}out/anchors-{NAME}-{PART}.json','w'))
    else:
        for k in sys.argv[-1].split(','): one_(float(k),lambda l:f'{S}out/st-flex-{k}-{l}{os.environ.get("TAG","")}.png',('real',))
