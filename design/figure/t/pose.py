# whole poses: his own proportions, the app's joint rotations, hands and feet put exactly where they belong
FL=float(RESTB[:,1].min()); AY=HEADS[IDX['foot.L']][1]-FL; HAND={}
for s,sg in(('.R',1),('.L',-1)):
    w=head('wrist'+s); i,l,m=head('finger2-1'+s),head('finger5-1'+s),head('finger3-1'+s); hd=unit(m-w); kn=unit((i-l)-((i-l)@hd)*hd); pn=np.cross(hd,kn)*sg; 
    th=head('finger1-3'+s)-w; 
    if pn@(tail('finger3-3'+s)-m-((tail('finger3-3'+s)-m)@hd)*hd)<0: pn=-pn
    HAND[s]=dict(hd=hd,kn=kn,pn=pn,len=np.linalg.norm(m-w))
def basis(h,p): h=unit(np.array(h,float)); p=np.array(p,float); p=unit(p-(p@h)*h); return np.stack([h,p,np.cross(h,p)],1)
def set_hand(D,s,hd,pn):
    old=D['wrist'+s]; new=basis(hd,pn)@basis(HAND[s]['hd'],HAND[s]['pn']).T; X=new@old.T
    for b in['wrist']+[f'metacarpal{i}' for i in range(1,5)]+FING: D[b+s]=X@D[b+s]
def settle(D,P,s):       # the forearm's twist shared along it, between the elbow and the hand
    a=unit(head('wrist'+s)-head('lowerarm01'+s)); now=unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]]); W_=D['wrist'+s]; tw=aim(W_,W_@a,now); e=aim(D['lowerarm01'+s],D['lowerarm01'+s]@a,now)
    u=D['upperarm02'+s]; ue=aim(u,u@a,now); D['lowerarm01'+s]=slerp(ue,tw,.3); D['lowerarm02'+s]=slerp(ue,tw,.75)
def about(ax,d): x,y,z=ax; K_=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); t=np.radians(d); return np.eye(3)+np.sin(t)*K_+(1-np.cos(t))*K_@K_      # a turn of d degrees round an axis
def curlset(D,s,mcp,pip,dip,th=0.,splay=0.):
    H=HAND[s]; W_=D['wrist'+s]; ax=np.cross(H['hd'],H['pn'])
    for i in range(2,6):
        sp=about(H['pn'],splay*(i-3.5)); a=np.cumsum([mcp,pip,dip])
        for j in(1,2,3): D[f'finger{i}-{j}{s}']=W_@sp@about(ax,a[j-1])
    for j in(1,2,3): D[f'finger1-{j}{s}']=W_@about(ax,th*j/2)
def palm(D,P,s,out=3.,along=.92): H=HAND[s]; return P[IDX['wrist'+s]]+D['wrist'+s]@(H['hd']*H['len']*along+H['pn']*out)
db_axis=lambda D,s:np.cross(D['wrist'+s]@HAND[s]['hd'],D['wrist'+s]@HAND[s]['pn'])
def leg_skin(D,P): return deform(D,P)[np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('upperleg','lowerleg','root','pelvis','spine05','spine04'))])]
def db_gap(X,c,ax):      # how far forward of the legs a dumbbell is, in cm: less than 0 is sunk in
    v=X-c; ax=unit(ax); t=v@ax; L=26 if BODY=='man' else 23; r=np.where(np.abs(t)<L/2-8,1.6,DB); m=(np.abs(t)<L/2)&(np.abs(v[:,1])<r); return float((-v[m,0]-np.sqrt(np.maximum(r[m]**2-v[m,1]**2,0))).min()) if m.any() else 5.
BENT={'root':20.,'pelvis.L':20.,'pelvis.R':20.,'spine05':14.,'spine04':5.,'spine03':-8.,'spine02':-24.,'spine01':-34.,'neck01':-36.,'neck02':-36.,'neck03':-36.,'head':-36.}
LOOSE={'spine02':-5.,'spine01':-11.,'neck01':-14.,'neck02':-9.,'neck03':-4.}
CHEST=None; DB=5.8 if BODY=='man' else 4.9; L_DB=26 if BODY=='man' else 23
def db_depth(X,c,ax,up,r,L=L_DB,h=6.4):      # how far each point is from a dumbbell's surface, cm: less than 0 is inside it. Its heads are six-sided, a flat side towards up
    v=X-c; a=np.abs(v@ax); p=v@up; q=v@np.cross(ax,up); six=np.max([np.abs(p),np.abs(p*.5+q*.866),np.abs(p*.5-q*.866)],0)-r*1.06*.866; return np.minimum(np.maximum(six,np.abs(a-(L-h)/2)-h/2),np.maximum(np.hypot(p,q)-1.5,a-L/2))
def pose(ex,F):
    if ex in MOVES: return MOVES[ex](F)
    D=rotations(F['R'],None); P=fk(D,np.zeros(3)); props=[]
    if ex=='gobletsquat':
        P=P+np.array([-np.mean([P[IDX['foot'+s]][0] for s in('.L','.R')]),FL+AY-np.mean([P[IDX['foot'+s]][1] for s in('.L','.R')]),0])
        global CHEST
        if CHEST is None:
            sh=head('upperarm01.R')[1]; m=(np.abs(RESTB[:,1]-(sh-9))<1.5)&(np.abs(RESTB[:,2])<2); CHEST=RESTB[m][np.argmax(RESTB[m][:,0])]
        b=IDX['spine01']; c=P[b]+D['spine01']@(CHEST-HEADS[b]); T=c+np.array([DB+.7,3.,0]); T[2]=0
        for s,sg in(('.R',1),('.L',-1)):
            hd,pn=np.array([.12,1,.30*sg]),np.array([-.05,.32,-sg]); set_hand(D,s,hd,pn); H=HAND[s]; h=unit(hd); 
            pc=T+np.array([.6,-1.2,sg*(DB-.1)]); wr=pc-(D['wrist'+s]@(H['hd']*H['len']*.80+H['pn']*1.7)); sh=P[IDX['upperarm01'+s]]
            arm_to(D,P,s,wr,pole=np.array([-.15,-1.,.28*sg])); P=fk(D,P[IDX['root']]); settle(D,P,s); curlset(D,s,8,22,14,10,3)
        P=fk(D,P[IDX['root']]); props=[('db',T-np.array([0,10.,0]),(0,1,0))]
    return D,P,props
EY=[]
for s in('L','R'):
    e=bpy.data.objects[('GEO-body_male_realistic.eye.' if BODY=='man' else 'GEO-body_female_realistic.eye.')+s]; m=bpy.data.meshes.new_from_object(e); m.transform(e.matrix_world); v=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',v); o=bpy.data.objects.new('eye',m); sc.collection.objects.link(o); m.shade_smooth(); EY.append((o,ours(v.reshape(-1,3).astype('f8'))))
def eyes(D,P,mat):
    b=IDX['head']
    for o,v in EY: x=theirs((v-HEADS[b])@D['head'].T+P[b]); o.data.vertices.foreach_set('co',x.astype('f4').ravel()); o.data.update(); o.data.materials.clear(); o.data.materials.append(mat)
def box(lo,hi,mat,bev=1.5):
    a,b=np.array(lo,float),np.array(hi,float); bpy.ops.mesh.primitive_cube_add(size=1,location=vec((a+b)/2)); o=bpy.context.object; o.scale=((b-a)[2]/K,(b-a)[0]/K,(b-a)[1]/K); bpy.ops.object.transform_apply(location=False,scale=True,rotation=False); q=o.modifiers.new('b','BEVEL'); q.width=bev/K; q.segments=5; o.data.materials.append(mat); o.data.shade_smooth(); return [o]
def make(props,iron,chrome,pad):
    out=[]
    for p in props:
        if p[0]=='db': out+=dumbbell(p[1],p[2],r=p[4] if len(p)>4 else DB,L=p[5] if len(p)>5 else L_DB,h=p[6] if len(p)>6 else 6.4,mat=iron,m2=chrome,up=p[3] if len(p)>3 else(0,1,0))
        elif p[0]=='bench':
            x0,x1,z0,z1=p[1:]; z=(z0+z1)/2; out+=box((x0,FL+35.5,z0),(x1,FL+43,z1),pad,2.4)+box((x0+9,FL+30,z-2.4),(x1-9,FL+35,z+2.4),iron,.6)      # a flat bench: the pad on a steel beam, two posts, a foot across under each
            for x in(x0+14,x1-14): out+=box((x-2.5,FL+3,z-2.5),(x+2.5,FL+31,z+2.5),iron,.6)+box((x-2.6,FL,z0+.5),(x+2.6,FL+4.6,z1-.5),iron,1.)
        elif p[0]=='seat':
            for lo_,hi_,w_ in seat_parts(p): out+=box(lo_,hi_,pad if w_=='pad' else iron,2.4 if w_=='pad' else .6)
        elif p[0]=='mat': w,h=(p[3],.12) if len(p)>3 else (34,0); out+=box((p[1],FL-1.2,-w),(p[2],FL+h,w),pad,.5)      # a mat given its own half width also stands clear of the shadow floor (scene.py), which is .6 mm above FL and otherwise shows on it as a patch
        elif p[0]=='couch': out+=couch_make(p[1],p[2],pad)
        elif p[0]=='chair':      # beside him, its back towards him, the top rail where a hand can rest
            x,z,t=p[1:]
            for a in(-19,19): out+=box((x+a-1.7,FL,z-1.7),(x+a+1.7,t-1,z+1.7),pad,.8)+box((x+a-1.7,FL,z-41.7),(x+a+1.7,FL+44,z-38.3),pad,.8)
            out+=box((x-21,FL+43,z-42),(x+21,FL+47,z+1),pad,1.2)+box((x-21,t-8,z-1.6),(x+21,t,z+1.6),pad,1.2)+box((x-19,t-22,z-1.2),(x+19,t-16,z+1.2),pad,1)
        elif p[0]=='towel':
            for V,F_ in p[1]: m=bpy.data.meshes.new('towel'); m.from_pydata(theirs(V).tolist(),[],F_); m.shade_smooth(); o=bpy.data.objects.new('towel',m); sc.collection.objects.link(o); m.materials.append(cloth); out.append(o)
        elif p[0]=='cushion': out+=cushion_make(p[1],p[2],iron)
    return out
exec(open(S+'t/moves.py').read())
