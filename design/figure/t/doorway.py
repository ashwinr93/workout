# doorway.py: the doorway chest stretch. Read at the end of moves.py, after calf.py (wc_ankle, wc_reach, the wall), wallslide.py, birddog.py (bd_flat, his hand laid flat), ytw.py (yt_girdle) and bandpulldown.py (the colours of its wall and frame). Every name of its own starts with dw.
# He faces +x, stood behind an open doorway, and goes through it. The back foot's ankle stays over x=0. His forearms stand upright against the face of the frame that is turned to him, and never move; his shoulders come forward between them.
DW_WALL=19.      # the face of the frame that is turned to him, cm
DW_HALF=44.      # half the opening's width, cm: 88 inside
DW_HIGH=203.; DW_DEEP=9.      # how high the opening is, and how thick the wall, cm
DW_TRIM=9.      # how wide the frame is, cm
DW_FADE=(66.,128.)      # the wall each side: all there, and gone into the dark, cm from the middle
DW_FEET=13.      # each foot from the middle, cm
DW_TOE=5.      # his toes point this far out, degrees
DW_FRONT=29.      # the front foot's step, cm
DW_LIFT=5.      # how high it is carried, cm
DW_HIP=(3.,5.,19.)      # his hips ahead of the back ankle, cm: stood, stepped, and leaned in
DW_LEAN=(0.,.3,3.)      # his trunk, degrees forward, in the same three: as good as upright
DW_KNEE=(.993,.9985)      # his legs' length, of the whole: stood, and the back one in the stretch: straight, not locked
DW_ELB=(3.9,0.)      # each elbow joint from the frame's face, and above his shoulder joint as he stands (his shoulders come down as he steps, so level at first is never above them later), cm
DW_OUT=43.6      # his forearms from the middle, cm
DW_PALM=0.      # how far his palms press into the frame, cm
DW_GIRD=.3
DW_BACK=(0.,9.); DW_UP=(3.,3.)      # his collarbones round his ribs, back, and up, degrees: with his forearms just laid there, and in the stretch, the shoulder blades drawn back
DW_WAY=((44.,8.,15.),(-15.,4.,-9.)); DW_ELBOWS=(-.3,-3.,1.3)      # his hands on their way up: in front of him first, then to the frame from behind it (what each pulls the wrist towards, cm: along x, above where it hangs, from the middle; from where it ends); and which way his elbows go meanwhile
DW_BREATH=.9      # how far his hips ease back on each breath in, cm
DW_ROLL=(-40.,8.,-7.5,16.,9.)      # the mistake: his collarbones forward and up, degrees; his hips go back a little, cm; his upper back rounds and his neck pokes forward, degrees
_DW={}
DW_ALL=('dwhands','dwstep','dwlean','dwhold','dwroll')
dw_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
dw_mix=lambda v,t:v[0]+(v[1]-v[0])*t
# ---- his body
def dw_feet(a=0.,pitch=0.,up=0.): return {'.R':(SS_BALL+DW_FRONT*a,DW_FEET,up,pitch,DW_TOE),'.L':(SS_BALL,DW_FEET,0.,0.,DW_TOE)}      # a: the near foot from beside the other (0) to a step in front (1)
def dw_body(x,lean,f,full=DW_KNEE[0]):      # x: his hips; as high as the back leg lets them be, the front knee taking up the rest
    D=ss_trunk(0.,lean); lim=[wc_reach(D,s,f[s],x,full) for s in('.L','.R')]; e=.3; y=-e*np.logaddexp(-lim[0]/e,-lim[1]/e)
    P=fk(D,np.zeros(3)); P=fk(D,np.array([x,y,0.])-ss_mid(P,'upperleg01'))
    for s in('.R','.L'): P=ss_foot(D,P,s,f[s])
    D['dw']=np.zeros(1); return D,P
def dw_step(u):      # the near foot goes through the opening, heel first, and his hips begin to follow
    a=dw_ez((u-.05)/.75); p=12.*dw_ez(u/.25)*(1-dw_ez((u-.25)/.2))-13.*dw_ez((u-.4)/.25)*(1-dw_ez((u-.72)/.26)); w=dw_ez(u)
    return dw_body(dw_mix(DW_HIP[:2],w),dw_mix(DW_LEAN[:2],w),dw_feet(a,p,DW_LIFT*np.sin(np.pi*a)**1.1 if 0<a<1 else 0.))
def dw_in(v): return dw_body(dw_mix(DW_HIP[1:],v),dw_mix(DW_LEAN[1:],v),dw_feet(1.),dw_mix(DW_KNEE,v))      # v: stepped (0), leaned in (1)
# ---- his forearms on the frame
def dw_place(s):      # where an elbow and a wrist stay, and the hand's own turn
    if ('at',s) not in _DW:
        sg=1. if s=='.R' else -1.; y=dw_body(DW_HIP[0],DW_LEAN[0],dw_feet())[1][IDX['upperarm01.R']][1]+DW_ELB[1]; l=np.linalg.norm(HEADS[IDX['wrist'+s]]-HEADS[IDX['lowerarm01'+s]]); _,W0,h=bd_flat(s); w=DW_WALL-h+DW_PALM; e=DW_WALL-DW_ELB[0]
        _DW['at',s]=(np.array([e,y,sg*DW_OUT]),np.array([w,y+np.sqrt(l*l-(w-e)**2),sg*DW_OUT]),rz(90)@W0)
    return _DW['at',s]
def dw_arms(D,P,back,up):
    for s in('.R','.L'):
        E0,W0,W_=dw_place(s)
        for _ in range(16):
            H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); k=ik2(H,W0,np.linalg.norm(E_-H),np.linalg.norm(A-E_),E0-(H+W0)/2); P=arm_set(D,P,s,unit(k-H),unit(W0-k),DW_GIRD); P=yt_girdle(D,P,s,back,up)
        for n,m in bd_flat(s)[0].items(): D[n+s]=W_@m
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
DW_KIT=('dwdoor',DW_WALL)
def dw_done(D,P,v,roll=0.):
    P=dw_arms(D,P,dw_mix(DW_BACK,v)+DW_ROLL[0]*roll,dw_mix(DW_UP,v)+DW_ROLL[1]*roll); D['dw']=np.array([roll]); return D,P,[DW_KIT]
def dwstep(u): return dw_done(*dw_step(u),0.)
def dwlean(u): return dw_done(*dw_in(u),u)
def dwhold(u):      # the stretch itself: breathed out (0), in (1)
    v=1-u*DW_BREATH/(DW_HIP[2]-DW_HIP[1]); D,P=dw_in(v); D['breath']=np.array(float(u)); return dw_done(D,P,1.)
def dwroll(u):
    r=dw_ez(u); D,P=dw_in(1+r*DW_ROLL[2]/(DW_HIP[2]-DW_HIP[1]))
    for n,w,v in(('spine03',.2,0.),('spine02',.6,0.),('spine01',1.,0.),*((n+s,1.,0.) for n in('clavicle','shoulder01') for s in('.R','.L')),('neck01',1.,.4),('neck02',.9,.8),('neck03',.7,1.),('head',.3,.6)): D[n]=rz(-r*(DW_ROLL[3]*w+DW_ROLL[4]*v))@D[n]
    return dw_done(D,fk(D,P[IDX['root']]),1.,r)      # the mistake: his shoulder blades back (0), his shoulders rolled forward (1)
def dwhands(u):      # stood behind the doorway, his arms hanging (0); both forearms on the frame (1)
    D,P=dw_step(0.)
    if u>=1: return dw_done(D,P,0.)
    E={k:v.copy() for k,v in D.items()}; Q=su_hang(E,P,12.); F_={k:v.copy() for k,v in D.items()}; Q1=dw_arms(F_,P,DW_BACK[0],DW_UP[0]); t=dw_ez(u)
    for s,sg in(('.R',1.),('.L',-1.)):
        w0,w1=Q[IDX['wrist'+s]],Q1[IDX['wrist'+s]]; w=w0*(1-t)**3+3*t*(1-t)**2*np.array([DW_WAY[0][0],w0[1]+DW_WAY[0][1],sg*DW_WAY[0][2]])+3*t*t*(1-t)*np.array([w1[0]+DW_WAY[1][0],w1[1]+DW_WAY[1][1],w1[2]+sg*DW_WAY[1][2]])+w1*t**3; W_=slerp(E['wrist'+s],F_['wrist'+s],dw_ez(u/.72)); h={n:slerp(E['wrist'+s].T@E[n+s],F_['wrist'+s].T@F_[n+s],t) for n in SUHA}
        p=lambda q:unit(q[IDX['lowerarm01'+s]]-(q[IDX['upperarm01'+s]]+q[IDX['wrist'+s]])/2); pole=p(Q)*(1-t)**2+2*t*(1-t)*np.array(DW_ELBOWS)*[1,1,sg]+p(Q1)*t*t
        k_=ik2(P[IDX['upperarm01'+s]],w,np.linalg.norm(HEADS[IDX['lowerarm01'+s]]-HEADS[IDX['upperarm01'+s]]),np.linalg.norm(HEADS[IDX['wrist'+s]]-HEADS[IDX['lowerarm01'+s]]),pole); a_,b_=unit(W_@HAND[s]['hd']),unit(w-k_); ax=np.cross(a_,b_); W_=about(unit(ax),min(1.,6*t*(1-t))*np.degrees(np.arctan2(np.linalg.norm(ax),a_@b_)))@W_      # on the way each hand goes on in line with its forearm: turned by itself it hung like a paw
        for n in SUHA: D[n+s]=W_@h[n]
        P=arm_place(D,P,s,w,pole)
        for n in('clavicle','shoulder01','upperarm01','upperarm02'): D[n+s]=slerp(D[n+s],F_[n+s],dw_ez((u-.6)/.4))
        P=fk(D,P[IDX['root']])
    return D,P,[DW_KIT]
_dw_df=deform
def deform(D,P):
    X=_dw_df(D,P)
    return armpit(D,P,su_fingers(D,P,X)) if 'dw' in D else X
def dw_spots(D,P):      # places the marks need: the outside of each elbow; on the floor beside the near foot, where it starts and where it lands; behind his back at chest height, and close to it; behind him, level with his seat and with the top of his head; the outer edge of each half of his chest; behind his shoulder blades
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; H,A_=ss_mid(P,'upperleg01'),ss_mid(P,'upperarm01'); f=P[IDX['foot.R']]; z=DW_FEET+14.
    r={'dwgo0':np.array([19.,FL,z]),'dwgo1':np.array([19.+DW_FRONT,FL,z]),'dwbk0':np.array([A_[0]-40.,A_[1]-18.,0]),'dwbk1':np.array([A_[0]-26.,A_[1]-18.,0]),'dwup0':np.array([H[0]-54.,H[1]-4.,0]),'dwup1':np.array([H[0]-54.,P[IDX['head']][1]+13.,0]),'dwsh':np.array([A_[0]-14.,A_[1]-9.,0])}
    for s,m,sg in(('.R','R',1.),('.L','L',-1.)): r['dwel'+m]=P[IDX['lowerarm01'+s]]+[0,-5.,0]; r['dwch'+m]=near(np.array([9.,44.,sg*13.]))
    return r
MOVES.update(dwhands=dwhands,dwstep=dwstep,dwlean=dwlean,dwhold=dwhold,dwroll=dwroll)
# ---- the doorway, for any exercise that needs an open one: ('dwdoor', where the face turned to him is along x)
def dw_wallmat():      # calf.py's wall, going into the dark on both sides
    if 'dwwall' not in _BP:
        m=_BP['dwwall']=mat_principled('dwwall',hexc(WC_TONE),.85,0,.15); N,K_=m.node_tree.nodes,m.node_tree.links; out=next(n for n in N if n.type=='OUTPUT_MATERIAL'); face=out.inputs['Surface'].links[0].from_socket
        g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); a=N.new('ShaderNodeMath'); a.operation='ABSOLUTE'; r=N.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHERSTEP'; t=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); mid=np.array(vec(np.zeros(3))); v=np.abs(np.array(vec(np.array([0,0,1.])))-mid); ax=int(v.argmax()); c=N.new('ShaderNodeMath'); c.operation='SUBTRACT'; c.inputs[1].default_value=mid[ax]
        r.inputs['From Min'].default_value=DW_FADE[1]*v[ax]; r.inputs['From Max'].default_value=DW_FADE[0]*v[ax]
        K_.new(g.outputs['Position'],s.inputs[0]); K_.new(s.outputs[ax],c.inputs[0]); K_.new(c.outputs[0],a.inputs[0]); K_.new(a.outputs[0],r.inputs['Value']); K_.new(r.outputs['Result'],mx.inputs[0]); K_.new(t.outputs[0],mx.inputs[1]); K_.new(face,mx.inputs[2]); K_.new(mx.outputs[0],out.inputs['Surface'])
    return _BP['dwwall']
_dw_mk=make
def make(props,iron,chrome,pad):
    out=_dw_mk([p for p in props if p[0]!='dwdoor'],iron,chrome,pad)
    for p in props:
        if p[0]=='dwdoor':
            x,T,a,h,y=p[1],DW_DEEP,DW_HALF,DW_HIGH,FL; wl,fr=dw_wallmat(),bp_mat('bpframe'); X=x+1.8; b=a+DW_TRIM; W=DW_FADE[1]+4; q=[]
            for z0,z1 in((-W,-a-2),(a+2,W)): q+=box((X,y,z0),(X+T-3.6,y+265,z1),wl,.05)
            q+=box((X,y+h+2,-a-2),(X+T-3.6,y+265,a+2),wl,.05)
            for o in q: o.modifiers.clear(); o.data.shade_flat()
            for z0,z1 in((-W,-b),(b,W)): q+=box((X-1.2,y,z0),(X+T-2.4,y+8,z1),wl,.3)      # its skirting boards
            for sg in(1,-1): z=sorted((sg*a,sg*b)); q+=box((x,y,z[0]),(x+T,y+h,z[1]),fr,.4)
            q+=box((x,y+h,-b),(x+T,y+h+DW_TRIM,b),fr,.4)
            for o in q: o.visible_shadow=False
            out+=q
    return out
