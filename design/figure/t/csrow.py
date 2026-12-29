# csrow.py: the chest-supported dumbbell row. Read at the end of moves.py. The bench is the incline press's (incline.py), at 45 degrees and turned round, so that he lies on it face down, still facing +x; his flat back is cat-cow's (catcow.py), his toes are the push-up's (pushup.py). Every name of its own starts with cr.
# The crease between the bench's seat and its back is at x=0; the back rises ahead of him (+x) and the seat sticks out behind him, between his legs.
CR_DEG=45.      # how steep the bench's back is, degrees from flat
CR_SH=86.5      # how far up the pad his shoulder joints are, cm: his chin is just above its top edge
CR_GIVE,CR_SINK=.6,1.5      # how far his skin goes into the pad, and how far it would if it weren't pressed flat there, cm: so that he lies on it and doesn't touch it at a point
CR_FOOT=(-24.,31.,40.,12.)      # his feet: how far behind the crease the balls of them are, how far from the middle (outside the seat), how far the heels are up, toes out, degrees
CR_BL=(-13.,15.)      # how far each collarbone points forward (-) with his arms hanging long, his blades apart, and back at the top, his blades together, degrees
CR_AB,CR_E=45.,2.      # at the top: how far his upper arms are from his sides, and how far behind the line of his chest, degrees
CR_IN=45.      # how far the handles are turned from square across him: halfway to facing each other, degrees
CR_LONG=.8      # his hanging arms look straight but aren't locked: this much short of long_arm, cm
CR_OUT=2.5      # each hand hangs this far outside its shoulder joint, so the arm clears the pad's edge, cm
_CR={}
cr_ez=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
cr_dir=lambda:(np.array([np.cos(np.radians(CR_DEG)),np.sin(np.radians(CR_DEG)),0.]),np.array([-np.sin(np.radians(CR_DEG)),np.cos(np.radians(CR_DEG)),0.]))      # up the pad, and straight out of it, towards him
cr_mid=lambda P,b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2
_cr_mk=make
def make(props,iron,chrome,pad):      # ('crbench', angle): the incline press's bench turned half round about its crease
    out=_cr_mk([p for p in props if p[0]!='crbench'],iron,chrome,pad)
    for p in props:
        if p[0]!='crbench': continue
        o=vec((0,0,0)); M_=Matrix.Translation(o)@Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation(-o); new=_cr_mk([('ipbench',p[1])],iron,chrome,pad)
        for q in new: q.matrix_basis=M_@q.matrix_basis
        out+=new
    return out
from mathutils import Matrix
# ---- his body on it
CR_BODY=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('root','spine','pelvis'))])&(np.abs(RESTB[:,2])<IP_W-2)
CR_CHEST,CR_BELLY=(CR_BODY&(np.abs(RESTB[:,1]-HEADS[IDX[b]][1]-y)<h) for b,y,h in(('spine01',0.,9.),('root',4.,8.)))
def cr_trunk(b,lift=0.):      # lying along the pad, turned b further than the pad; lift: his chest thrown up off it, degrees at his shoulders, most of it from his hips
    j=np.array(CC_FLAT); up=lift*np.array([.52,.10,.13,.13,.12,0.,0.,0.,0.,0.]); D=cc_spine(j-up,b-CR_DEG); D['cr']=np.array([CR_DEG,lift]); return D
def cr_lie():      # his lean and place: chest and belly both on the pad, the shoulder joints CR_SH up it
    if 'lie' not in _CR:
        u,n=cr_dir(); o=np.array([0,FL+IP_H,0.])
        def gap(b): D=cr_trunk(b); P=fk(D,np.zeros(3)); X=cc_belly(_cr_df(D,P))@n; return float(X[CR_CHEST].min()),float(X[CR_BELLY].min()),D,P
        b=halve(-12.,12.,10,lambda b:(lambda g:g[0]<=g[1])(gap(b))); c,e,D,P=gap(b); S_=cr_mid(P,'upperarm01'); at=o+u*CR_SH-n*1.*CR_GIVE; root=u*(at@u-S_@u)+n*(o@n-CR_SINK-min(c,e)); _CR['lie']=(b,root+P[IDX['root']]*[0,0,1]); print('LOG chest-supported row: lean against the pad',round(b,2),'shoulders',np.round(S_+root,1))
    return _CR['lie']
def cr_legs(D,P,f=None):
    f=CR_FOOT if f is None else f
    for s in('.R','.L'): P=ss_foot(D,P,s,(f[0],f[1],0.,f[2],f[3]))
    return P
def cr_body(lift=0.,back=0.):      # his hips stay where they are while his chest comes up
    b,root=cr_lie(); D=cr_trunk(b,lift); D0=cr_trunk(b); h=cr_mid(fk(D0,root),'upperleg01'); P=fk(D,root); P=fk(D,root+h-cr_mid(P,'upperleg01')); return D,cr_legs(D,P)
# ---- his arms
def cr_arm(D,P,s,d1,d2,back):
    sg=1. if s=='.R' else -1.; arm_set(D,P,s,d1,d2,.16); T=D['spine01'].copy(); q=ry(-sg*(CR_BL[0]+(CR_BL[1]-CR_BL[0])*back)); D['clavicle'+s]=T@q; D['shoulder01'+s]=T@q@T.T@D['shoulder01'+s]; return fk(D,P[IDX['root']])
def cr_top(D,s):      # which way the upper arm points at the top: 45 degrees out from his side, in line with his chest
    T=D['spine01']; a,e=np.radians(CR_AB),np.radians(CR_E); u=T@np.array([0,-1.,0]); f=T@np.array([-1.,0,0]); z=np.array([0,0,1. if s=='.R' else -1.]); return unit(np.cos(e)*(np.cos(a)*u+np.sin(a)*z)+np.sin(e)*f)
def cr_hang(back=0.):      # the right arm hanging long, straight down from the shoulder: its two directions
    k=('hang',back)
    if k not in _CR:
        D,P=cr_body(); s='.R'; d1=d2=np.array([0,-1.,0]); pole=cr_top(D,s)*[1,0,1]
        for _ in range(8):
            P=cr_arm(D,P,s,d1,d2,back); H,E_,A=(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); L=long_arm(P,s)-CR_LONG; w=H+np.array([0,-np.sqrt(L*L-CR_OUT**2),CR_OUT]); e=ik2(H,w,np.linalg.norm(E_-H),np.linalg.norm(A-E_),pole); d1,d2=unit(e-H),unit(w-e)
        _CR[k]=(d1,d2)
    return _CR[k]
def cr_mix(a,b,t): w=np.arccos(np.clip(a@b,-1,1)); return a if w<1e-6 else (np.sin((1-t)*w)*a+np.sin(t*w)*b)/np.sin(w)
def cr_hands(D,P,u,back):      # u: his arms hanging (0) to rowed (1). The forearms hang from the elbows all the way
    pr=[]; a1,a2=cr_hang()
    for s,sg in(('.R',1.),('.L',-1.)):
        m=np.array([1,1,sg]); P=cr_arm(D,P,s,cr_mix(a1*m,cr_top(D,s),u),cr_mix(a2*m,np.array([0,-1.,0]),cr_ez(u*1.6)),back); t=np.radians(CR_IN); P,db=ip_hold(D,P,s,np.array([np.cos(t),0,-sg*np.sin(t)])); pr.append(db)
    return P,pr
def cr_row(u):      # his arms hanging long (0); the top of the row (1). His blades come together as the elbows come up, most of it near the top
    D,P=cr_body(); P,pr=cr_hands(D,P,u,.35*u+.65*cr_ez((u-.15)/.85)); return D,P,pr+[('crbench',CR_DEG)]
CR_LIFT=24.      # how far his chest is thrown up, degrees
def cr_heave(u):      # the thing not to do: his chest swings up off the pad and drags the weights with it, ahead of his arms
    l=cr_ez(u/.8); a=cr_ez((u-.12)/.88); D,P=cr_body(CR_LIFT*l); P,pr=cr_hands(D,P,.86*a,.75*a); return D,P,pr+[('crbench',CR_DEG)]
_cr_df=deform
def deform(D,P):      # his fingers' skin swept along their own middle lines (sumo.py); the folds of his stomach eased (catcow.py); what would sink into the pad is pressed flat on it, and rounds off over its two long edges
    X=_cr_df(D,P)
    if 'cr' not in D: return X
    X=su_fingers(D,P,cc_belly(X)); u,n=cr_dir(); q=X-[0,FL+IP_H,0]; s,d=q@u,q@n; z=np.abs(X[:,2]); edge=np.clip(z-(IP_W-2.2),0,2.2); top=-CR_GIVE-(2.2-np.sqrt(np.maximum(0,2.2**2-edge**2)))
    m=~HANDSB&(z<IP_W)&(s>IP_BACK[0])&(s<IP_BACK[1])&(d<top)&(d>-9); return X+(np.where(m,top-d,0.)[:,None])*n
MOVES.update(crrow=cr_row,crheave=cr_heave)
def cr_spots(D,P):      # places the marks need: his shoulders, elbows, hands and dumbbells; the line of each side; the floor under the balls of his feet; the pad's angle, drawn in the plane of its near edge; the pad under his chest; his shoulder blades; the muscles on his skin
    X=POSED['X']; near=lambda q:X[np.argmin(((RESTB-q)**2).sum(1))]; u,n=cr_dir(); T=D['spine01']; o=np.array([0,FL+IP_H,0.]); r={}; V=o-n*IP_T+u*IP_BACK[0]+np.array([0,0,IP_W+.5]); at=lambda g,R:V+R*np.array([np.cos(np.radians(g)),np.sin(np.radians(g)),0.])
    for i in range(9): r[f'cra{i}']=at(CR_DEG*i/8,34.)
    r.update({'crv':V,'crh':at(0.,52.),'crp':at(CR_DEG,52.),'crt':at(CR_DEG/2,46.)})
    for s,m,sg in(('.R','R',1.),('.L','L',-1.)):
        S_,E_,W_,F_=(P[IDX[q+s]] for q in('upperarm01','lowerarm01','wrist','foot')); a_=HEADS[IDX['upperarm01'+s]]; c=P[IDX['finger3-1'+s]]; w=np.array(PROPS['w' if m=='R' else 'w2']); b=near(np.array([HEADS[IDX['spine01']][0]-12.,a_[1]-9.,sg*8.]))
        r.update({'sho'+m:S_,'elb'+m:E_,'wri'+m:W_,'hand'+m:c,'w'+m:w,'side'+m:S_-T[:,1]*40.,'wide'+m:S_+(np.cos(np.pi/4)*-T[:,1]+np.sin(np.pi/4)*np.array([0,0,sg]))*44.,'ank'+m:F_,'ball'+m:np.array([CR_FOOT[0],FL,sg*CR_FOOT[1]]),'heel'+m:near(HEADS[IDX['foot'+s]]+np.array([-6.,-6.,0])),'delt'+m:near(a_+np.array([-6.,0.,sg*2.])),'back'+m:b})
        for i in range(6): g=np.radians(CR_IN*i/5); r[f'hd{i}'+m]=w+21.*np.array([np.sin(g),0,-sg*np.cos(g)])      # from square across him to where the handle points
        r['hdb'+m]=2*w-r['hd5'+m]
    h=cr_mid(P,'upperleg01'); r.update({'lineS':cr_mid(P,'upperarm01')+np.array([0,0,20.]),'lineH':h+np.array([0,0,20.]),'chest':o+u*(CR_SH-8.)+np.array([0,0,IP_W]),'padA':o+u*30.+n*.2+np.array([0,0,IP_W]),'padB':o+u*(CR_SH-2.)+n*.2+np.array([0,0,IP_W]),'chestS':near(np.array([HEADS[IDX['spine01']][0]+11.,HEADS[IDX['upperarm01.R']][1]-10.,8.])),'top':o+u*IP_BACK[1]+np.array([0,0,IP_W]),'midback':near(np.array([HEADS[IDX['spine01']][0]-12.,HEADS[IDX['upperarm01.R']][1]-10.,0.]))}); return r
