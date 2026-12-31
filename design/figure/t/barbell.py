# barbell.py: a full-size barbell and a hand shut round it, for every lesson that uses one. Read by moves.py before the lessons' own files. All cm, true sizes: a 220 cm bar whose 28 mm shaft runs 131 cm between its shoulders, 50 mm sleeves, one 45 cm plate and a collar at each end, so on the floor its middle is 22.5 cm up.
# A pose puts it in its props with bbl_at(where his right hand holds it, where his left does), or bbl_bar(its middle, which way it runs); bbl_floor() is how high its middle is when the plates stand on the floor.
BBL_LONG,BBL_IN,BBL_SHAFT,BBL_SLEEVE=220.,65.5,1.4,2.5      # its length; from its middle to each sleeve's shoulder; the shaft's radius, the sleeve's
BBL_R,BBL_THICK=22.5,5.4      # a plate's radius and how thick it is
BBL_LIP=(3.7,3.)      # the shoulder the plate stands against: its radius, how wide
BBL_CLIP=(4.1,3.2)      # the collar outside the plate: the same
BBL_COL={'bblsteel':('#b4bac2',.32),'bblplate':('#234a82',.5),'bblhub':('#8f98a3',.38),'bblclip':('#4b5563',.45)}
BBL_KINDS=tuple(BBL_COL)      # these keep their own colours whatever the scheme (tones.py), and are kit in the masks (joints.py)
_BBL={}
def bbl_mat(n):
    if n not in _BBL: c,r=BBL_COL[n]; _BBL[n]=mat_principled(n,hexc(c),r,0,.3)
    return _BBL[n]
def bbl_bar(c,ax=(0,0,1.),r=BBL_R): return('bblbar',np.array(c,float),unit(np.array(ax,float)),float(r))      # r: a smaller plate, for a press
def bbl_at(right,left,r=BBL_R): a,b=np.array(right,float),np.array(left,float); return bbl_bar((a+b)/2,a-b,r)      # held at these two places
def bbl_floor(r=BBL_R): return FL+r
def bbl_out(r=BBL_R):      # its outline from the middle outwards: how far out, how thick there. The plate has a raised rim and a raised middle
    z=BBL_IN; l=z+BBL_LIP[1]; p=l+BBL_THICK; k=r/BBL_R; q=[(0,BBL_SHAFT),(z,BBL_SHAFT)]; plate=[(l,3.),(l,r-.5),(l+.15,r-.15),(l+.5,r),(p-.5,r),(p-.15,r-.15),(p,r-.5),(p,18.9*k),(p-.25,18.4*k),(p-1.1,17.8*k),(p-1.2,17.4*k),(p-1.2,8.6*k),(p-1.1,8.2*k),(p-.2,7.6*k),(p,7.2*k),(p,3.)]
    plate=[(l,3.),(l,7.2*k),(l+.2,7.6*k),(l+1.1,8.2*k),(l+1.2,8.6*k),(l+1.2,17.4*k),(l+1.1,17.8*k),(l+.25,18.4*k),(l,18.9*k)]+plate[1:]      # the same on its inner face
    return q,plate,l,p
def bbl_near(X,c,ax,r=BBL_R):      # how far each point is from its surface; less than 0 is inside it (the plates as plain discs)
    v=np.asarray(X)-c; z=v@ax; a=np.abs(z); d=np.linalg.norm(v-np.outer(z,ax),axis=1); _,_,l,p=bbl_out(r); q=np.full(len(a),9e9)
    for z0,z1,R in((0,BBL_IN,BBL_SHAFT),(BBL_IN,l,BBL_LIP[0]),(l,p,r),(p,p+BBL_CLIP[1],BBL_CLIP[0]),(p,BBL_LONG/2,BBL_SLEEVE)):
        dz=np.maximum(z0-a if z0 else -9e9,a-z1); dr=d-R; q=np.minimum(q,np.where((dz>0)&(dr>0),np.hypot(np.maximum(dz,0),np.maximum(dr,0)),np.maximum(dz,dr)))
    return q
def bbl_low(p): c,ax,r=p[1:]; return float(c[1]-abs(ax[1])*(BBL_IN+BBL_LIP[1]+BBL_THICK)-r*np.sqrt(max(0,1-ax[1]**2))-FL)      # how far its lowest plate is off the floor
def bbl_turned(prof,c,ax,mat,n=96):      # a round thing turned from its outline (how far along, how thick)
    u=unit(np.cross(ax,[0,1.,0]) if abs(ax[1])<.9 else np.cross(ax,[1.,0,0])); w=np.cross(ax,u); t=np.arange(n)*2*np.pi/n; ring=np.outer(np.cos(t),u)+np.outer(np.sin(t),w); V=np.concatenate([c+ax*z+ring*r for z,r in prof]); m=len(prof)
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]+[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))]
    me=bpy.data.meshes.new(mat); me.from_pydata([tuple(vec(v)) for v in V],[],F); me.validate(); me.update()
    for p in me.polygons: p.use_smooth=len(p.vertices)==4
    me.set_sharp_from_angle(angle=np.radians(32)); o=bpy.data.objects.new(mat,me); sc.collection.objects.link(o); me.materials.append(bbl_mat(mat))
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); return o
def bbl_make(c,ax,r=BBL_R):
    _,plate,l,p=bbl_out(r); e=BBL_LONG/2; o=[bbl_turned([(-BBL_IN,BBL_SHAFT),(BBL_IN,BBL_SHAFT)],c,ax,'bblsteel',48)]; R,W=BBL_LIP; q,w=BBL_CLIP; S_=BBL_SLEEVE
    for s in(1.,-1.):
        a=ax*s; o+=[bbl_turned([(BBL_IN,1.2),(BBL_IN,R-.4),(BBL_IN+.4,R),(l,R),(l,1.2)],c,a,'bblsteel'),bbl_turned([(l-.1,S_),(e-.3,S_),(e,S_-.3)],c,a,'bblsteel',64),bbl_turned(plate,c,a,'bblplate',160),bbl_turned([(l-.12,3.),(l-.12,5.),(l+.2,5.3),(p-.2,5.3),(p+.12,5.),(p+.12,2.)],c,a,'bblhub'),bbl_turned([(p,2.),(p,q-.35),(p+.35,q),(p+w-.35,q),(p+w,q-.35),(p+w,2.)],c,a,'bblclip')]
    return o
_bbl_make=make
def make(props,iron,chrome,pad):
    out=_bbl_make([p for p in props if p[0]!='bblbar'],iron,chrome,pad)
    for p in props:
        if p[0]=='bblbar': out+=bbl_make(*p[1:])
    return out
# ---- a hand shut round it: the palm lies on the bar, the fingers go round it and the thumb over them (the bridge's grasp and the sumo deadlift's fingers, fitted to a thinner bar)
BBL_SHUT={2:(52.5,53.8,46.4),3:(79.8,44.,58.4),4:(68.,50.,32.),5:(43.9,46.4,63.1)}      # how far each finger bends at its three joints for its pads to lie on the bar (fitted with bbl_near, none more than .3 cm into it)
BBL_THUMB=(46.,38.,72.,0.,5.)      # the thumb, as SU_THUMB
BBL_SEAT=np.array([.2,-.5,0.])      # how much deeper in the bar the palm sits than the bridge's grasp puts it, in the bar's frame
def bbl_grip(s,lean=0.,over=0.):      # each bone's turn and the wrist's place in the bar's own frame (down his palm, out from it, along the bar to his right), measured from where the middle of his fist is on the bar. lean: how far his fingers point in towards the middle, degrees (his forearm the other way); over: as GRASP
    global BDB,BL,BH,GRASP,SU_SHUT,SU_THUMB
    if('grip',s,lean,over) not in _BBL:
        was,keep=(BDB,BL,BH,GRASP,SU_SHUT,SU_THUMB),{k:_B.pop(k) for k in('.R','.L','close') if k in _B}; BDB,BL,BH,GRASP,SU_SHUT,SU_THUMB=1.4,400.,1.,(over,lean,0.),BBL_SHUT,BBL_THUMB
        G_,wr=grasp(s); G_={n:m.copy() for n,m in G_.items()}; su_shut(s,G_); wr=wr+BBL_SEAT; BDB,BL,BH,GRASP,SU_SHUT,SU_THUMB=was; [_B.pop(k,None) for k in('.R','.L','close')]; _B.update(keep); _BBL['grip',s,lean,over]=(G_,wr)
    return _BBL['grip',s,lean,over]
BBL_CURL=(14.,28.,18.)      # an open hand on its way to the bar: a little bent, wide enough to go round it
def bbl_open(s,g,lean=0.,over=0.):      # that hand part-way open (0) to shut (1), as the wrist sees it
    if('open',s) not in _BBL: Q={'wrist'+s:EYE3}; keep=dict(SU_REST); SU_REST.update(curl={i:BBL_CURL for i in range(2,6)},shut=1.7); su_rest(Q,s); SU_REST.update(keep); _BBL['open',s]={n[:-2]:m for n,m in Q.items()}
    O_=_BBL['open',s]; G_=bbl_grip(s,lean,over)[0]; W_=G_['wrist'].T; r={f'metacarpal{i}':EYE3 for i in range(1,5)}
    for i in range(1,6):
        a=b=c=EYE3
        for j in(1,2,3): n=f'finger{i}-{j}'; q=W_@G_[n]; c=c@slerp(a.T@O_[n],b.T@q,g); a,b=O_[n],q; r[n]=c
    return r
_bbl_df=deform
def deform(D,P): X=_bbl_df(D,P); return su_fingers(D,P,X) if 'bbl' in D and 'sumo' not in D else X      # a pose that holds it sets D['bbl'], so that his fingers keep their shape
