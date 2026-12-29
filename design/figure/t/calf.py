# calf.py: the wall calf stretch. Read at the end of moves.py, after split.py, whose legs and feet it uses, pushup.py (iu_trunk, his body leaned as one piece) and birddog.py (bd_flat, his hand laid flat). Every name of its own starts with wc, since all the exercises share one space.
# He faces the wall, +x. The back leg is his right one, the near side; its ankle is over x=0 once it has stepped back, and its heel stays on the floor. The front foot never moves; his hands stay where they are on the wall.
WC_FRONT=36.      # the front ankle, cm: about a step ahead of the back one
WC_WIDE=11.      # each foot from the middle, cm: hip-width
WC_LEAN=(14.,22.5)      # how far his back leg and his body, one straight line, lean to the wall: with the foot just stepped back, and in the stretch, degrees
WC_STRAIGHT=.9996      # the back leg's length from hip to ankle, as a part of thigh and shin: straight, not locked
WC_WALL=92.      # the wall's face, cm
WC_SINK=0.      # how far his palms press into it, cm
WC_YAW=3.      # his fingers point up and this much out, degrees
WC_ELB=(-.25,-1.,.45)      # which way his elbows go as they bend: down and a little out
WC_GIRD=.3
WC_NECK=(8.,13.)      # neck and head against the line of his back, degrees back: he looks at the wall in front of him
WC_LIFT=5.      # how high the stepping foot is carried, cm
WC_BREATH=.7      # how far he comes out of the lean on each breath in, and settles back on each breath out, degrees
WC_BOB=(7.5,1.5)      # the mistake: how far each bounce swings, and how much of that is past the stretch, degrees
_WC={}
wc_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
GRP['wcgas']=['gasM','gasL']      # the gastrocnemius: the part of the calf that crosses the knee, which a straight back knee stretches
# ---- the wall, for any exercise that needs one: ('wcwall', where its face is along x, from z, to z, how high). In front of him, facing him; it lets the studio's lights through, so it never darkens him
WC_THICK=12.
WC_TONE='#3a444f'
WC_FADE=(-285.,-110.)      # its far end, along z: gone into the dark, and all there. A hard edge there looked like a door's, or a board's
def wc_wallmat():
    if 'mat' not in _WC:
        m=_WC['mat']=mat_principled('wall',hexc(WC_TONE),.85,0,.15); N,K_=m.node_tree.nodes,m.node_tree.links; out=next(n for n in N if n.type=='OUTPUT_MATERIAL'); face=out.inputs['Surface'].links[0].from_socket
        g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); r=N.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHERSTEP'; t=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader')
        a,b=(vec(np.array([0,0,z])) for z in WC_FADE); ax=int(np.argmax(np.abs(np.array(b)-np.array(a)))); r.inputs['From Min'].default_value=a[ax]; r.inputs['From Max'].default_value=b[ax]
        K_.new(g.outputs['Position'],s.inputs[0]); K_.new(s.outputs[ax],r.inputs['Value']); K_.new(r.outputs['Result'],mx.inputs[0]); K_.new(t.outputs[0],mx.inputs[1]); K_.new(face,mx.inputs[2]); K_.new(mx.outputs[0],out.inputs['Surface'])
    return _WC['mat']
_wc_mk=make
def make(props,iron,chrome,pad):
    out=_wc_mk([p for p in props if p[0]!='wcwall'],iron,chrome,pad)
    for p in props:
        if p[0]=='wcwall':
            _,x,z0,z1,h=p; q=box((x,FL,z0),(x+WC_THICK,FL+h,z1),wc_wallmat(),.4)
            q+=box((x-1.4,FL,z0),(x+1,FL+9,z1),wc_wallmat(),.5)
            for o in q: o.visible_shadow=False
            out+=q
    return out
WC_KIT=('wcwall',WC_WALL,-290.,190.,265.)
# ---- his body
def wc_ankle(D,s,f):      # where an ankle is, for a foot given as split.py's are: (the ball of it along x, from the middle, off the floor, heel up, toes out)
    x,z,up,pitch,out=f; sg=1. if s=='.R' else -1.; a=iu_foot(D,s,pitch,-sg*(out-SS_AXIS)); return np.array([x,iu_ball(s)[1]+up+max(0.,-np.sin(np.radians(pitch))*18.7),sg*z])+a
wc_off=lambda s:(lambda a:a[0])(wc_ankle(iu_trunk(0.),s,(0.,WC_WIDE,0.,0.,0.)))      # the ankle from the ball of the foot, along x
def wc_trunk(lean): return iu_trunk(lean,ne=lean-WC_NECK[0],he=lean-WC_NECK[1])
def wc_body(hip,lean,feet):      # hip: the middle of his hip joints (x,y); the whole body above them leaned as one piece
    D=wc_trunk(lean); P=fk(D,np.zeros(3)); P=fk(D,np.array([hip[0],hip[1],0.])-ss_mid(P,'upperleg01'))
    for s in('.L','.R'): P=ss_foot(D,P,s,feet[s])
    D['wc']=np.ones(1); return D,P
def wc_reach(D,s,f,x,full):      # the highest his hips can be over x with this leg no longer than it goes
    A=wc_ankle(D,s,f); l=(SEG[s]+SEG2[s])*full; h=abs(HEADS[IDX['upperleg01'+s]][2])-abs(A[2]); return A[1]+np.sqrt(max(100.,l*l-(x-A[0])**2-h*h))
def wc_feet(back=0.,pitch=0.,up=0.,): return {'.L':(WC_FRONT-wc_off('.L'),WC_WIDE,0.,0.,0.),'.R':((WC_FRONT*(1-back))-wc_off('.R'),WC_WIDE,up,pitch,0.)}      # back: the near foot from beside the front one (0) to a step behind it (1)
def wc_hip(lean):      # over the planted back foot, that leg straight and leaned this much
    D=wc_trunk(lean); A=wc_ankle(D,'.R',wc_feet(1.)['.R']); r=(SEG['.R']+SEG2['.R'])*WC_STRAIGHT; h=abs(HEADS[IDX['upperleg01.R']][2])-abs(A[2]); r=np.sqrt(r*r-h*h); t=np.radians(lean); return A[0]+r*np.sin(t),A[1]+r*np.cos(t)
def wc_hands(D,P):      # both palms flat on the wall at shoulder height, whatever his body does
    if 'wr' not in _WC:
        S_=wc_stood()[1][IDX['upperarm01.R']]; _WC['wr']={}
        for s,sg in(('.R',1.),('.L',-1.)): _,W0,y=bd_flat(s); W_=rx(WC_YAW*sg)@rz(90)@W0; _WC['wr'][s]=(np.array([WC_WALL-y+WC_SINK,S_[1]-HAND[s]['len']*.75,sg*(abs(S_[2])+1.)]),W_)
    for s,sg in(('.R',1.),('.L',-1.)):
        w,W_=_WC['wr'][s]; P=bd_reach_ik(D,P,s,w,np.array(WC_ELB)*[1,1,sg],WC_GIRD,.25)
        for n,m in bd_flat(s)[0].items(): D[n+s]=W_@m
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return P
WC_UP=(1.5,1.)      # stood in front of the wall: his hips ahead of his ankles, cm, and his lean, degrees
def wc_stood():      # feet together, without his arms
    x=WC_FRONT+WC_UP[0]; f=wc_feet(); D=wc_trunk(0.); return wc_body((x,min(wc_reach(D,s,f[s],x,.995) for s in('.R','.L'))),WC_UP[1],f)
def wc_step(u):      # the near foot from beside the other (0) to a step behind it (1): it lands on its ball, then the heel comes down
    a=wc_ez((u-.08)/.5); p=30.*wc_ez(u/.3)*(1-wc_ez((u-.6)/.34)); f=wc_feet(a,p,WC_LIFT*np.sin(np.pi*a)); w=wc_ez((u-.12)/.86); x1,y1=wc_hip(WC_LEAN[0]); x0=WC_FRONT+WC_UP[0]; x=x0+(x1-x0)*w; D=wc_trunk(0.); lim=[wc_reach(D,'.L',f['.L'],x,.995),wc_reach(D,'.R',f['.R'],x,.995+(WC_STRAIGHT-.995)*u)]; e=max(1e-6,.35*np.sin(np.pi*u)); y=-e*np.logaddexp(-lim[0]/e,-lim[1]/e) if u not in(0.,1.) else min(lim)      # the limit comes in little by little
    return wc_body((x,y),WC_UP[1]+(WC_LEAN[0]-WC_UP[1])*w,f)
def wc_at(lean): return wc_body(wc_hip(lean),lean,wc_feet(1.))      # a step behind, leaned
wc_done=lambda D,P:(D,wc_hands(D,P),[WC_KIT])
def wcstep(u): return wc_done(*wc_step(u))
def wclean(u): return wc_done(*wc_at(WC_LEAN[0]+(WC_LEAN[1]-WC_LEAN[0])*u))      # both feet planted (0), leaned in to the stretch (1)
def wchold(u):      # the hold: breathed out (0) to breathed in (1)
    D,P=wc_at(WC_LEAN[1]-WC_BREATH*u); D['breath']=np.array(float(u)); return wc_done(D,P)
def wcbob(u): return wc_done(*wc_at(WC_LEAN[1]+WC_BOB[1]-WC_BOB[0]*u))      # the bounce: pushed past the stretch (0), the stretch itself (.2), come out of it (1)
def wchands(u):      # stood in front of the wall: his arms hanging (0), then both hands flat on it (1)
    D,P=wc_stood()
    if u>=1: return wc_done(D,P)
    E={k:v.copy() for k,v in D.items()}; Q=su_hang(E,P,12.); F_={k:v.copy() for k,v in D.items()}; Q1=wc_hands(F_,P)
    for s,sg in(('.R',1.),('.L',-1.)):
        t=wc_ez(u); w=Q[IDX['wrist'+s]]*(1-t)+Q1[IDX['wrist'+s]]*t+np.array([-4.,-3.,2.*sg])*np.sin(np.pi*t); W_=slerp(E['wrist'+s],F_['wrist'+s],t); h={n:slerp(E['wrist'+s].T@E[n+s],F_['wrist'+s].T@F_[n+s],t) for n in SUHA}
        p=lambda q:unit(q[IDX['lowerarm01'+s]]-(q[IDX['upperarm01'+s]]+q[IDX['wrist'+s]])/2); pole=p(Q)*(1-t)+p(Q1)*t
        for n in SUHA: D[n+s]=W_@h[n]
        P=arm_place(D,P,s,w,pole)
    return D,P,[WC_KIT]
_wc_df=deform
def deform(D,P): X=_wc_df(D,P); return su_fingers(D,P,X) if 'wc' in D else X      # whole fingers (sumo.py)
def wc_spots(D,P):      # places the lesson points at: ahead of each foot's toes on the floor (the near one a little to the outside, or its arrow runs over the other foot), and further on towards the wall; in front of his stomach, and further on; the same for the front knee; under the back heel, and behind it; down the back of the near leg, a little off it: on the thigh above the knee, behind the knee, at the calf's middle, above the heel
    r={}
    for s,m in(('.R',''),('.L','L')): A_=P[IDX['foot'+s]]; g=np.array([A_[0],FL,A_[2]+(6. if s=='.R' else 0.)]); r.update({'wctoe'+m:g+[23.,0,0],'wcway'+m:g+[42.,0,0]})
    H,K_,A_=(P[IDX[b+'.R']] for b in('upperleg01','lowerleg01','foot')); c=ss_mid(P,'upperleg01'); r['wcgap']=np.array([c[0]+26.,c[1]+7.,0.]); r['wcgapB']=r['wcgap']+[24.,0,0]; r['wcknee']=P[IDX['lowerleg01.L']]+[11.,0,0]; r['wckneeB']=r['wcknee']+[17.,0,0]; r['wcheel']=np.array([A_[0]-4.,FL,A_[2]]); r['wcheelB']=np.array([A_[0]-11.5,FL+3.,A_[2]])
    f,t=D['upperleg02.R'],D['lowerleg01.R']; r.update({'wcA':K_+f@np.array([-14.,9.,0]),'wcB':K_+t@np.array([-14.,-2.,0]),'wcC':K_+t@np.array([-17.,-14.,0]),'wcD':K_+t@np.array([-14.,-29.,0]),'wcE':A_+t@np.array([-10.,3.,0]),'wccalf':K_+t@np.array([-5.,-13.,3.])}); return r
MOVES.update(wcstep=wcstep,wclean=wclean,wchold=wchold,wcbob=wcbob,wchands=wchands)
