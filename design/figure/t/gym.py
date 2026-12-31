# gym.py: the parts gym machines are built from, for every lesson done on one. Read by moves.py before the lessons' own files. Every name of its own starts with gym. All cm.
# A machine is a list of plain parts. Each builder below gives such a list; a pose puts them together into its props as ('gym', parts), and make() draws them. gym_near() measures from the same list, so the checks see what the film shows.
# The plain parts: ('box', middle, half its size along its own three directions, those directions as columns, material, how round its edges), ('tube', the points its middle runs through, radius, material), ('turned', outline as (how far along, how thick), start, direction, material).
GYM_COL={'gymframe':('#3f4854',.55),'gympad':('#3f5f86',.6),'gymroll':('#3f5f86',.6),'gymstack':('#a9b1ba',.45),'gymsteel':('#9aa3ad',.35),'gympin':('#f5b81c',.38),'gymcable':('#8a939e',.45),'gymgrip':('#20252c',.7)}
GYM_KINDS=tuple(GYM_COL)      # these keep their own colours whatever the scheme (tones.py); in the masks (joints.py) the pads he sits on are left out, as the benches' are
_GYM={}
GYM_I=np.eye(3)
def gym_mat(n):
    if n not in _GYM: c,r=GYM_COL[n]; _GYM[n]=mat_principled(n,hexc(c),r,0,.3)
    return _GYM[n]
def gym_turn(u,out): u=unit(np.array(u,float)); o=np.array(out,float); o=unit(o-(o@u)*u); return np.stack([u,o,np.cross(u,o)],1)      # three directions: along u, then out as near as it goes
# ---- builders
def gym_box(lo,hi,mat='gymframe',bev=1.): lo,hi=np.array(lo,float),np.array(hi,float); return [('box',(lo+hi)/2,(hi-lo)/2,GYM_I,mat,bev)]
def gym_beam(a,b,w=6.,h=6.,up=(0,1.,0),mat='gymframe',bev=1.):      # a square tube from a to b: h tall towards up, w the other way
    a,b=np.array(a,float),np.array(b,float); return [('box',(a+b)/2,np.array([np.linalg.norm(b-a)/2,h/2,w/2]),gym_turn(b-a,up),mat,bev)]
def gym_pad(at,along,out,long,wide,thick=7.):      # a padded board: at is the middle of the edge it starts from, on its face; it runs along, faces out
    R=gym_turn(along,out); at=np.array(at,float); c=at+R[:,0]*long/2; return [('box',c-R[:,1]*thick/2,np.array([long/2,thick/2,wide/2]),R,'gympad',2.6),('box',c-R[:,1]*(thick+.7),np.array([long/2-1.6,.9,wide/2-1.6]),R,'gymframe',.5)]
def gym_tube(pts,r=2.,mat='gymframe',bend=5.): return [('tube',gym_round(pts,bend),float(r),mat)]
def gym_round(pts,bend):      # a line of points with its corners rounded
    p=[np.array(q,float) for q in pts]; out=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        u,v=unit(a-b),unit(c-b); d=min(bend,.48*np.linalg.norm(a-b),.48*np.linalg.norm(c-b)); s,e=b+u*d,b+v*d; out+=[(1-t)**2*s+2*t*(1-t)*b+t*t*e for t in np.linspace(0,1,9)]
    return np.array(out+[p[-1]])
def gym_cyl(a,b,r,mat='gymsteel',edge=.3): a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=min(edge,r*.9,L*.45); return [('turned',[(0,0.),(0,r-e),(e*.3,r-e*.3),(e,r),(L-e,r),(L-e*.3,r-e*.3),(L,r-e),(L,0.)],a,unit(b-a),mat)]
def gym_roller(c,ax,long,r=5.5):      # a padded roller on its axle
    ax=unit(np.array(ax,float)); c=np.array(c,float); return gym_cyl(c-ax*long/2,c+ax*long/2,r,'gymroll',1.8)+gym_cyl(c-ax*(long/2+.5),c+ax*(long/2+.5),2.6,'gymframe',.4)
def gym_hub(c,ax,r=3.4,long=3.):      # where a lever turns: a round housing with a pale cap, from c outwards along ax
    ax=unit(np.array(ax,float)); c=np.array(c,float); return gym_cyl(c,c+ax*long,r,'gymframe',.5)+gym_cyl(c+ax*(long-.2),c+ax*(long+.5),r*.62,'gymsteel',.35)
def gym_lever(pivot,turn,ax,arm,out,long,r=2.1):      # an arm that turns about a pivot whose axle points along ax. turn: which way it hangs; it leaves the pivot, steps out sideways (towards out) and runs along turn, long from the pivot
    p=np.array(pivot,float); d=unit(np.array(turn,float)); f=np.array(out,float); f=unit(f-(f@d)*d); return gym_tube([p,p+f*arm+d*arm*.55,p+f*arm+d*long],r,bend=5.)
def gym_slide(c,along,out,size=(6.,5.6,5.6)):      # a sleeve that slides along an arm or a rail, with its knob
    R=gym_turn(along,out); c=np.array(c,float); h=np.array(size)/2; return [('box',c,h,R,'gymframe',.9)]+gym_cyl(c+R[:,1]*h[1],c+R[:,1]*(h[1]+1.6),.8,'gymsteel',.2)+gym_cyl(c+R[:,1]*(h[1]+1.4),c+R[:,1]*(h[1]+3.6),1.7,'gymgrip',.6)
def gym_handle(c,ax,long=13.,r=1.6): ax=unit(np.array(ax,float)); c=np.array(c,float); return gym_cyl(c-ax*long/2,c+ax*long/2,r,'gymgrip',.7)      # the part a hand closes round; the tube that carries it is the machine's own
GYM_ST=dict(n=11,thick=3.,gap=.25,half=(14.,6.),shelf=15.,tall=122.,side=20.,rod=9.)      # the weight stack: how many plates, each one's thickness and the crack between two, half its width and depth, how high the lowest stands, the tower's height, its posts and guide rods from its middle
def gym_stack(at,rise,pin=5,wide=(1.,0,0),face=(0,0,1.),tall=None,cable=True):      # at: the middle of its foot on the floor; rise: how far the picked plates are up; pin: how many plates are picked under the top one; face: the side the pin is on; tall: another height for the tower, where the cable has to come from higher up; cable: False where the lesson lays its own over the wheels (gym_reeve)
    g=GYM_ST if tall is None else {**GYM_ST,'tall':tall}; at=np.array(at,float); y=np.array([0,1.,0]); w,f=np.array(wide,float),np.array(face,float); R=np.stack([w,y,np.cross(w,y)],1); p=lambda a,h,b=0.: at+w*a+y*h+f*b; o=[]; t=g['thick']; hw,hd=g['half']; tops=g['shelf']+g['n']*(t+g['gap'])
    for s in(-1,1): o+=gym_beam(p(s*g['side'],2.),p(s*g['side'],g['tall']),5.,5.,up=w)+gym_beam(p(s*g['side'],2.4,-25.),p(s*g['side'],2.4,25.),6.,4.8)
    o+=gym_beam(p(-g['side']-2.5,g['tall']),p(g['side']+2.5,g['tall']),7.,8.,bev=1.6)+gym_beam(p(-g['side'],g['shelf']-4.),p(g['side'],g['shelf']-4.),8.,6.)
    for s in(-1,1): o+=gym_cyl(p(s*g['rod'],g['shelf']-2),p(s*g['rod'],g['tall']-2),.95,'gymsteel',.1)+gym_cyl(p(s*g['rod'],g['shelf']-1.2),p(s*g['rod'],g['shelf']-.05),2.,'gymgrip',.3)
    for i in range(g['n']):      # from the top down
        up=rise if i<=pin else 0.; h=tops-(i+.5)*(t+g['gap'])+up; o+=[('box',p(0,h),np.array([hw,t/2,hd]),R,'gymstack',.45)]
        if i==pin: o+=gym_cyl(p(0,h,hd-1.),p(0,h,hd+2.2),.6,'gymsteel',.1)+gym_cyl(p(0,h,hd+2.),p(0,h,hd+6.),1.9,'gympin',.7)
    o+=gym_cyl(p(0,g['shelf']+.5+rise),p(0,tops+rise+2.2),1.3,'gymsteel',.3)+(gym_cable(p(0,tops+rise+2.),p(0,g['tall']-3.)) if cable else []); return o
def gym_top(at,rise): return np.array(at,float)+np.array([0,GYM_ST['shelf']+GYM_ST['n']*(GYM_ST['thick']+GYM_ST['gap'])+rise+2.,0])      # where a cable is tied to the picked plates
def gym_pin(stack,out):      # the same stack with its pin drawn so far out: the rod shows, and only all the way in does its knob touch the plate
    i=next(j for j,p in enumerate(stack) if p[-1]=='gympin'); _,q,c,ax,m=stack[i]; rod=gym_cyl(c-ax*(2.+GYM_ST['half'][1]),c+ax*.3,.6,'gymsteel',.1); f=lambda p:(p[0],p[1],p[2]+ax*out,p[3],p[4]); return stack[:i-1]+[f(p) for p in rod]+[f(stack[i])]+stack[i+1:]
def gym_cable(a,b,r=.45): return gym_cyl(a,b,r,'gymcable',.05)
# ---- a cable that runs over wheels, and what hangs from it
GYM_WHEEL=(6.5,2.6,1.)      # a pulley's wheel: its radius, how wide it is, how deep the groove the cable lies in, cm
GYM_RUN=GYM_WHEEL[0]-GYM_WHEEL[2]+.45      # how far from the axle the middle of the cable runs
def gym_pulley(c,up=(0,1.,0),hang=11.,ax=(0,0,1.)):      # a grooved wheel in a plain bracket: two cheeks from the axle to whatever it hangs from, hang cm away towards up (more than the wheel's radius)
    r,w,d=GYM_WHEEL; ax=unit(np.array(ax,float)); c=np.array(c,float); u=unit(np.array(up,float)); h=w/2; q=[(0,0.),(0,r-.35),(.3,r),(.55,r),(h-.5,r-d),(h+.5,r-d),(w-.55,r),(w-.3,r),(w,r-.35),(w,0.)]; o=[('turned',q,c-ax*h,ax,'gymsteel')]
    for s in(-1,1): o+=[('box',c+u*(hang-2.6)/2+ax*s*(h+.75),np.array([(hang+2.6)/2,2.5,.45]),gym_turn(u,np.cross(ax,u)),'gymframe',.4)]
    return o+gym_cyl(c-ax*(h+1.9),c+ax*(h+1.9),1.25,'gymsteel',.3)
def gym_reeve(a,wheels,b):      # a taut cable from a, over the wheels, to b, all in one upright plane along x. wheels: (axle, 1 or -1: which way the cable turns round it, seen from his right: -1 is up one side, over the top towards +x and down). Gives the line its middle runs along, and its length
    z=float(a[2]); p,e=np.array(a[:2],float),np.array(b[:2],float); w=[(np.array(c[:2],float),float(s)) for c,s in wheels]; t90=lambda R:np.array([-R[1],R[0]]); at=lambda g:np.array([np.cos(g),np.sin(g)]); r=GYM_RUN; ends=[]
    def tie(q,c,s,to):      # where the straight run between a loose end q and a wheel touches the wheel. to: 1 on its way to the wheel, -1 away from it
        v=q-c; g=np.arctan2(v[1],v[0]); k=np.arccos(r/np.linalg.norm(v)); return max((at(g+j*k) for j in(1,-1)),key=lambda R:(c+r*R-q)@t90(R)*s*to)
    n=len(w); IN,OUT=[None]*n,[None]*n; IN[0]=tie(p,*w[0],1); OUT[-1]=tie(e,*w[-1],-1)
    for i in range(n-1):
        (c,s),(d,u)=w[i],w[i+1]; v=d-c; g=np.arctan2(v[1],v[0]); k=np.arccos((r-s*u*r)/np.linalg.norm(v)); R=max((at(g+j*k) for j in(1,-1)),key=lambda R:v@t90(R)*s); OUT[i],IN[i+1]=R,R*s*u
    L=[p]
    for (c,s),R,Q in zip(w,IN,OUT): g0,g1=(np.arctan2(x[1],x[0]) for x in(R,Q)); g=((g1-g0)*s)%(2*np.pi)*s; L+=[c+r*at(g0+g*f) for f in np.linspace(0,1,max(3,int(abs(g)*12)))]
    L=np.array(L+[e]); return np.c_[L,np.full(len(L),z)],float(np.linalg.norm(np.diff(L,axis=0),axis=1).sum())
def gym_line(C,r=.45): return [('tube',np.asarray(C,float),float(r),'gymcable')]
GYM_BAR=(1.4,41.,17.,24.)      # the wide bar: its radius; from its middle to each bend; how long the turned-down ends are; how far down they turn, degrees
GYM_EYE=8.      # from the bar's middle up to where the cable is tied, cm
def gym_bar(c,up=(0,1.,0),ax=(0,0,1.)):      # the wide bar hanging from a cable that comes from up: c its middle, on its own line; ax: which way it lies
    r,l,e,t=GYM_BAR; c=np.array(c,float); ax=unit(np.array(ax,float)); u=unit(np.array(up,float)); d=np.array([0,-1.,0]); d=unit(d-(d@ax)*ax); t=np.radians(t); tip=lambda s:c+ax*s*l+(ax*s*np.cos(t)+d*np.sin(t))*e; bend=lambda s:c+ax*s*l; o=gym_tube([tip(-1),bend(-1),bend(1),tip(1)],r,'gymsteel',7.)
    for s in(-1,1): v=unit(tip(s)-bend(s)); o+=gym_cyl(tip(s)-v*(e-6.),tip(s)+v*.5,r+.45,'gymgrip',.4)
    return o+gym_cyl(c-ax*2.4,c+ax*2.4,2.3,'gymframe',.5)+gym_cyl(c+u*1.8,c+u*(GYM_EYE-2.6),1.,'gymsteel',.3)+gym_cyl(c+u*(GYM_EYE-3.),c+u*(GYM_EYE+.6),1.5,'gymframe',.4)
# ---- drawing
def gym_sweep(C,r,mat,n=28):
    C=np.asarray(C,float); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; u=unit(np.cross(T[0],[0,1.,0]) if abs(T[0][1])<.9 else np.cross(T[0],[1.,0,0])); a=np.arange(n)*2*np.pi/n; V=[]; e=r*.3
    rings=[(C[0],T[0],r-e)]+[(c+(T[0]*e if i==0 else -T[-1]*e if i==len(C)-1 else 0),t,r) for i,(c,t) in enumerate(zip(C,T))]+[(C[-1],T[-1],r-e)]
    for c,t,q in rings: u=unit(u-(u@t)*t); w=np.cross(t,u); V.append(c+q*(np.outer(np.cos(a),u)+np.outer(np.sin(a),w)))
    m=len(V); V=np.concatenate(V); F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]+[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))]
    me=bpy.data.meshes.new(mat); me.from_pydata([tuple(vec(v)) for v in V],[],F); me.validate(); me.update()
    for p in me.polygons: p.use_smooth=len(p.vertices)==4
    me.set_sharp_from_angle(angle=np.radians(50)); o=bpy.data.objects.new(mat,me); sc.collection.objects.link(o); me.materials.append(gym_mat(mat))
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); return o
def gym_draw(p):
    if p[0]=='box': _,c,h,R,mat,bev=p; return ip_box(c,h,R,gym_mat(mat),min(bev,.98*float(np.min(h))))
    if p[0]=='tube': return [gym_sweep(*p[1:])]
    if p[0]=='turned': _,q,c,ax,mat=p; o=bbl_turned([(z,max(r,.01)) for z,r in q],c,ax,'bblsteel',64); o.data.materials[0]=gym_mat(mat); return [o]
_gym_make=make
def make(props,iron,chrome,pad):
    out=_gym_make([p for p in props if p[0]!='gym'],iron,chrome,pad)
    for p in props:
        if p[0]=='gym':
            for q in p[1]: out+=gym_draw(q)
    return out
# ---- measuring
def gym_near(X,p):      # how far each point is from a part's surface; less than 0 is inside it
    X=np.asarray(X,float)
    if p[0]=='box':
        q=np.abs((X-p[1])@p[3])-p[2]; b=min(p[5],float(np.min(p[2]))); q=q+b; return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-b
    if p[0]=='tube':
        C=p[1]; d=np.full(len(X),9e9)
        for a,b in zip(C,C[1:]): v=b-a; t=np.clip((X-a)@v/(v@v),0,1); d=np.minimum(d,np.linalg.norm(X-a-t[:,None]*v,axis=1))
        return d-p[2]
    _,q,c,ax,_=p; v=X-c; z=v@ax; d=np.linalg.norm(v-np.outer(z,ax),axis=1); L=q[-1][0]; r=max(r for _,r in q); a,b=np.maximum(-z,z-L),d-r; return np.where((a>0)&(b>0),np.hypot(np.maximum(a,0),np.maximum(b,0)),np.maximum(a,b))
