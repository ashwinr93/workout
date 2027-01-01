# wallpushup.py: the wall push-up. Read at the end of moves.py, after pushbody.py, which does the work, and calf.py, whose wall it stands at. Every name of its own starts with wpu.
# He faces the wall, +x. His ankles are over x=0 once he has stepped back; his feet stay flat and his whole body turns about his ankles as one piece. His palms never move.
WPU_WALL=77.      # the wall's face, cm
WPU_STEP=20.      # the small step back, cm
WPU_Z=11.      # each foot from the middle: hip-width, cm
WPU_OUT=4.      # toes out, degrees
WPU_DOWN=18.      # his wrists are this far below his shoulders as he stands: his palms are at chest height
WPU_NOSE=3.5      # how close his face comes to the wall at the bottom, cm: it gets there before his chest
WPU_NECK=(.45,.62)      # his neck and head back from the line of his back, as a part of how far he leans: he keeps looking at the wall in front of him, and his chest comes nearer it before his face does
WPU_ELB=22.      # how far his elbows point out from his sides, degrees: close to them
WPU_YAW=3.      # his fingers point up and this much out, degrees
WPU_UP=(1.5,1.)      # stood: his hips ahead of his ankles, cm, and his lean, degrees
WPU_TRUE=(1.3,-.7)      # his standing body has his hips a little behind the line from ankles to head: his legs leaned this much more, and his trunk this much less, put them on it, degrees
WPU_KIT=('wcwall',WPU_WALL,-290.,27.5,265.)      # the wall ends just past his near hand, so it never comes between him and the camera
WPU_EDGE=('wcwall',WPU_WALL,-290.,26.3,265.)      # and for the views that look past the edge at his chest, a wall that ends level with the outer edge of his near hand: any further and it hides the thickness of his fingers, which then look sunk into it
WPU_WIDE=('wcwall',WPU_WALL,-290.,290.,265.)      # and for the views from behind, a wall that goes on past both sides of the picture
_WPU={}
def wpu_trunk(lean,pe=None,lu=None,ch=None): ch=lean if ch is None else ch; return iu_trunk(ch,pe if pe is not None else lean,lu if lu is not None else lean,lean*(1-WPU_NECK[0])+IU_NECK[0],lean*(1-WPU_NECK[1])+IU_NECK[1])
def wpu_feet(r=(0.,0.,0.),l=(0.,0.,0.)): return {s:(x-_wpu_off(s),WPU_Z,up,p,WPU_OUT) for s,(x,up,p) in(('.R',r),('.L',l))}      # each foot: its ankle along x, off the floor, heel up
def _wpu_off(s):
    if s not in _WPU: _WPU[s]=wc_ankle(iu_trunk(0.),s,(0.,WPU_Z,0.,0.,WPU_OUT))
    return _WPU[s][0]
def wpu_line(lean):      # one straight line from head to heels, leaned this much about his ankles
    A=wc_ankle(iu_trunk(0.),'.R',wpu_feet()['.R']); D=wpu_trunk(lean+WPU_TRUE[1]); return D,pbd_put(D,pbd_over(lean+WPU_TRUE[0],A,abs(A[2])),wpu_feet())
def wpu_turn(): return {s:rx(WPU_YAW*sg)@rz(90) for s,sg in(('.R',1.),('.L',-1.))}
def wpu_place():      # where his hands are, and how much he leans at the top and the bottom, worked out once
    if 'g' not in _WPU:
        D,P=wpu_stood(); S_=P[IDX['upperarm01.R']]; y=bd_flat('.R')[2]; g=dict(wr={s:np.array([WPU_WALL-y,S_[1]-WPU_DOWN,sg*(abs(HEADS[IDX['upperarm01.R']][2])+PBD_WIDE)]) for s,sg in(('.R',1.),('.L',-1.))},T=wpu_turn()); _WPU['g']=g
        g['top']=halve(-2.,20.,14,lambda a:pbd_far(*wpu_line(a),g['wr'],PBD_BLADE[0])<=0); g['low']=halve(g['top'],32.,14,lambda a:WPU_WALL-quick(*wpu_line(a),PBD_FACE)[:,0].max()<=WPU_NOSE)
        X=quick(*wpu_line(g['low']),PBD_CHEST); print('LOG wall push-up: leans',round(g['top'],1),'to',round(g['low'],1),'chest to wall at the bottom',round(float(WPU_WALL-X[:,0].max()),1),'stood: arms short of long by',round(float(-pbd_far(D,P,g['wr'],0.)),1))
    return _WPU['g']
def wpu_stood(x=None):      # upright, both feet under him, a step nearer the wall; without his arms
    f=wpu_feet((WPU_STEP,0.,0.),(WPU_STEP,0.,0.)); D=wpu_trunk(0.); h=min(wc_reach(D,s,f[s],WPU_STEP+WPU_UP[0],.996) for s in f); D=wpu_trunk(WPU_UP[1]); return D,pbd_put(D,(WPU_STEP+WPU_UP[0],h),f)
def wpu_done(D,P,blade): D['wpu']=np.ones(1); g=wpu_place(); return D,pbd_hands(D,P,g['wr'],g['T'],WPU_ELB,blade),[WPU_KIT]
def wpurep(u): g=wpu_place(); return wpu_done(*wpu_line(g['top']+(g['low']-g['top'])*u),PBD_BLADE[0]+(PBD_BLADE[1]-PBD_BLADE[0])*u)      # the push-up: long arms (0), his face nearly at the wall (1)
def wpu_walk(u):      # getting there, his hands on the wall: one foot steps back and lands on its ball, then the other beside it (1, where the push-up starts). Without his arms
    g=wpu_place(); q=[]
    for a in(.03,.49):
        v=(u-a)/.46; k=pbd_ez((v-.1)/.6); q.append((WPU_STEP*(1-k),WPU_LIFT*np.sin(np.pi*k),20.*pbd_ez(v/.3)*(1-pbd_ez((v-.62)/.36))))
    f=wpu_feet(*q); w=pbd_ez(u); D=wpu_trunk(0.); A=wc_ankle(D,'.R',wpu_feet()['.R']); x1=pbd_over(g['top']+WPU_TRUE[0],A,abs(A[2]))[0]; x0=WPU_STEP+WPU_UP[0]; x=x0+(x1-x0)*w; full=.996+(PBD_FULL-.996)*w
    lim=[wc_reach(D,s,f[s],x,full) for s in('.R','.L')]; e=max(1e-6,.3*np.sin(np.pi*u)); y=-e*np.logaddexp(-lim[0]/e,-lim[1]/e) if 0<u<1 else min(lim)
    D=wpu_trunk(WPU_UP[1]+(g['top']+WPU_TRUE[1]-WPU_UP[1])*w); return D,pbd_put(D,(x,y),f)
WPU_LIFT=3.5      # how high a stepping foot is carried, cm
def wpustep(u): return wpu_done(*wpu_walk(u),PBD_BLADE[0]*pbd_ez(u))
def wpuon(u):      # stood in front of the wall: his arms hanging (0), then both palms flat on it at chest height (1)
    D,P=wpu_stood(); g=wpu_place()
    if u>=1: return wpu_done(D,P,0.)
    E={k:v.copy() for k,v in D.items()}; Q=su_hang(E,P.copy(),12.); F_={k:v.copy() for k,v in D.items()}; Q1=pbd_hands(F_,P.copy(),g['wr'],g['T'],WPU_ELB); t=pbd_ez(u); bz=lambda a,b,c:(1-t)**2*a+2*t*(1-t)*b+t*t*c; D['wpu']=np.ones(1)
    for s,sg in(('.R',1.),('.L',-1.)):
        w0,w1=Q[IDX['wrist'+s]],Q1[IDX['wrist'+s]]; w=bz(w0,np.array([w0[0]+17.,w1[1]-14.,w1[2]+sg*2.]),w1); M_=ry(4.*sg)@bd_flat(s)[1]; W_=slerp(slerp(E['wrist'+s],M_,t),slerp(M_,F_['wrist'+s],t),t)
        p=lambda q:unit(q[IDX['lowerarm01'+s]]-(q[IDX['upperarm01'+s]]+q[IDX['wrist'+s]])/2); P=cc_arm(D,P,s,w,unit(p(Q)*(1-t)+p(Q1)*t),0.,PBD_GIRD)
        for n in SUHA: D[n+s]=W_@slerp(E['wrist'+s].T@E[n+s],F_['wrist'+s].T@F_[n+s],t)
        settle(D,P,s); P=fk(D,P[IDX['root']])
    return D,P,[WPU_KIT]
WPU_DIP=(13.,18.)      # the mistake, his hips dipping to the wall: how much further his legs lean, and how far his pelvis tips back from them, degrees
def wpudip(u):      # at the top of the push-up: in line (0), his hips dipped to the wall (1); his hands and feet stay
    g=wpu_place(); A=wc_ankle(iu_trunk(0.),'.R',wpu_feet()['.R']); t=g['top']+WPU_TRUE[1]; lg=g['top']+WPU_TRUE[0]+WPU_DIP[0]*u; pe=t+(WPU_DIP[0]-WPU_DIP[1])*u; hip=pbd_over(lg,A,abs(A[2]))
    def body(c): D=wpu_trunk(t,pe,pe*.45+c*.55,c); return D,pbd_put(D,hip,wpu_feet())
    if u<=0: return wpurep(0.)
    c=halve(-45.,t+3,14,lambda c:pbd_far(*body(c),g['wr'],PBD_BLADE[0])<=0); return wpu_done(*body(c),PBD_BLADE[0])
def wpu_spots(D,P):      # and the wall: level with his face, with his chest, and the floor in front of his toes and at the wall's foot
    r=pbd_spots(D,P,'wpu'); X=POSED['X']; f=X[PBD_FACE]; f=f[f[:,0].argmax()]; c=X[PBD_CHEST]; c=c[np.where(np.abs(RESTB[PBD_CHEST][:,2])<3,c[:,0],-99.).argmax()]; w=WPU_WALL
    r.update({'chestW':np.array([w,*r['chest'][1:]]),'wpuface':f,'wpufaceW':np.array([w,f[1],f[2]]),'wpufront':c,'wpufrontW':np.array([w,c[1],c[2]]),'wpufoot':np.array([w,FL,0.]),'hipR':P[IDX['upperleg01.R']],'hipL':P[IDX['upperleg01.L']],'wpuarmA':P[IDX['upperarm01.R']]+np.array([11.,0,0]),'wpuarmB':np.array([w,P[IDX['upperarm01.R']][1],P[IDX['upperarm01.R']][2]])}); return r
WPU_ALL=('wpurep','wpustep','wpuon','wpudip','wpurepw','wpuonw','wpurepe')      # w: with the wide wall; e: with the one that ends at his hand
wpu_with=lambda f,kit:lambda u:(*f(u)[:2],[kit])
MOVES.update(wpurep=wpurep,wpustep=wpustep,wpuon=wpuon,wpudip=wpudip,wpurepw=wpu_with(wpurep,WPU_WIDE),wpuonw=wpu_with(wpuon,WPU_WIDE),wpurepe=wpu_with(wpurep,WPU_EDGE))
