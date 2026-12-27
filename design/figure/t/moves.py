# moves.py: exercises posed here, not in the app's old data. Each takes u, 0 to 1 (start to end of the rep), and gives joint turns, joint places and kit.
# A bone's turn is rz(d) from standing: a leg bone points (sin d, -cos d), so 0 hangs down, 90 points forward; the trunk's up is (-sin d, cos d).
EYE3=np.eye(3)
def stand(): return {k:np.array(v,float) for k,v in FR['neutral']['R'].items()}
def turn(R,names,M):
    for n in names: R[n]=M@R[n]
ARM=lambda c:[n+c for n in('clavicle','scapula','humerus','forearm','ulna','hand')]
def low(D,P,bones):      # the lowest point of the skin that moves with these bones
    X=deform(D,P); return X[np.isin(np.argmax(WB,1),[IDX[b] for b in bones])][:,1].min()
def foot_flat(D,s,out=8): D['foot'+s]=ry(-out if s=='.R' else out)@EYE3
def hand_on(D,P,s,wr,hd,pn,pole,curlv=(8,14,8,0,4)):
    set_hand(D,s,hd,pn); arm_to(D,P,s,np.array(wr,float),pole=np.array(pole,float)); P=fk(D,P[IDX['root']]); settle(D,P,s); curlset(D,s,*curlv); return fk(D,P[IDX['root']])
_B={}
def bridge_lie(th,hd=0.):
    R=stand(); a=rz(90+th); turn(R,['pelvis','lumbar'],a); up=max(0,min(1,(th+3)/35)); tx=90+.92*th+7*(1-up); turn(R,['thorax']+ARM('R')+ARM('L'),rz(tx)); turn(R,['neck'],rz(90+.3*th+.75*hd+4*(1-up))); turn(R,['head'],rz(90+hd))
    turn(R,['femurR','femurL'],rz(138)); turn(R,['tibiaR','tibiaL'],rz(2)); D=rotations(R,None); D['spine01']=rz(tx-9*up+7*(1-up))
    P=fk(D,np.zeros(3)); P=P+np.array([-P[IDX['spine01']][0]-42,FL-1.1-low(D,P,('spine03','spine02','spine01')),0]); return D,P
def bridge(u):
    if not _B:
        D,P=bridge_lie(0); T=np.linalg.norm(P[IDX['upperleg01.R']]-P[IDX['spine01']]); 
        lo,hi=-14,14                                     # down: the hips just touch the floor
        for _ in range(9):
            m=(lo+hi)/2; D,P=bridge_lie(m); y=low(D,P,('pelvis.L','pelvis.R','root','spine05','upperleg01.L','upperleg01.R')); lo,hi=(m,hi) if y<FL-.6 else (lo,m)
        _B['down']=m; lo,hi=10,40                       # up: shoulders, hips and knees in one line, shins upright
        for _ in range(12):
            m=(lo+hi)/2; D,P=bridge_lie(m); h=P[IDX['upperleg01.R']]; sh=P[IDX['upperarm01.R']]; d=h-sh; d[2]=0; k=h+unit(d)*SEG['.R']; lo,hi=(m,hi) if k[1]<FL+AY+SEG2['.R'] else (lo,m)
        _B['up']=m; _B['ax']=k[0]
        for n in('down','up'):
            lo,hi=-40,40
            for _ in range(9): m=(lo+hi)/2; D,P=bridge_lie(_B[n],m); lo,hi=(lo,m) if low(D,P,('head',))<FL-.3 else (m,hi)
            _B['hd'+n]=m
        print('LOG bridge',{a:round(float(b),1) for a,b in _B.items()})
    D,P=bridge_lie(_B['down']+u*(_B['up']-_B['down']),_B['hddown']+u*(_B['hdup']-_B['hddown']))
    for s,sg in(('.R',1),('.L',-1)): leg_to(D,P,s,np.array([_B['ax'],FL+AY,sg*11.5])); foot_flat(D,s)
    P=fk(D,P[IDX['root']]); b=IDX['root']; hc=(HEADS[IDX['upperleg01.L']]+HEADS[IDX['upperleg01.R']])/2; m=(np.abs(RESTB[:,1]-(hc[1]+6))<1.5)&(np.abs(np.abs(RESTB[:,2])-9)<2); f=np.array([RESTB[m][:,0].max(),hc[1]+6,0.])
    c=P[b]+D['root']@(f-HEADS[b]); up=D['root']@np.array([1.,0,0]); c[2]=0; X=deform(D,P); a_=np.argmax(WB,1); X=X[(np.abs(X[:,2])>4.5)&(np.abs(X[:,2])<15)&np.isin(a_,[i for b_,i in IDX.items() if b_.startswith(('root','spine','pelvis','upperleg'))])][:,:2]
    for h_ in np.arange(-4,16,.2):      # raised off the hips until the plates just rest on belly and thighs
        if np.linalg.norm(X-(c+up*h_)[:2],axis=1).min()>=DB-.3 and h_>0: break
    c=c+up*h_; L=26 if BODY=='man' else 23
    for s,sg in(('.R',1),('.L',-1)):      # a palm over the top of each plate, from the head side, so the weight itself stays in view
        f_=D['root']@np.array([0,-1.,0]); z_=np.array([0,0,1.*sg]); pn=unit(f_*.62-up*.45-z_*.35); hd=unit(f_*.45+up*.75-z_*.15); H=HAND[s]; set_hand(D,s,hd,pn); pc=c-pn*(DB+.4)+z_*(L/2-3.5); wr=pc-D['wrist'+s]@(H['hd']*H['len']*.9+H['pn']*1.6)
        P=hand_on(D,P,s,wr,hd,pn,(-.3,-1.,.45*sg),(22,30,18,14,4))
    return D,P,[('db',c,(0,0,1)),('mat',-112,66)]
SEAT,PADH=43.,5.
def couch(u):
    lean,ext=-(34-31*u),-(1+11*u); R=stand(); turn(R,['pelvis'],rz(.45*lean+7*u)); turn(R,['lumbar'],rz(.75*lean+3*u)); turn(R,['thorax']+ARM('R')+ARM('L'),rz(lean)); turn(R,['neck'],rz(.6*lean)); turn(R,['head'],rz(.35*lean))
    turn(R,['femurR'],rz(ext)); turn(R,['tibiaR'],rz(-152)); turn(R,['footR'],rz(-181)); turn(R,['femurL'],rz(88)); turn(R,['tibiaL'],rz(0)); D=rotations(R,None); P=fk(D,np.zeros(3)); kn=P[IDX['lowerleg01.R']]
    P=P+np.array([0,FL+PADH+5.6,kn[2]])-kn; X=deform(D,P); q=(np.abs(X[:,0]-P[IDX['lowerleg01.R']][0])<14)&(np.linalg.norm(X-P[IDX['lowerleg01.R']],axis=1)<14); P=P+np.array([0,FL+PADH-.8-X[q][:,1].min(),0])
    leg_to(D,P,'.L',np.array([_B.get('front',43.),FL+AY,-11.])); foot_flat(D,'.L',6); P=fk(D,P[IDX['root']])
    k=P[IDX['lowerleg01.L']]; h=P[IDX['upperleg01.L']]; t=unit(k-h)
    for s,q,z in(('.L',.80,-2.5),('.R',.62,3.5)):      # both hands flat on the front thigh
        c=h+q*(k-h)+np.array([0,8.2,z]); H=HAND[s]; hd=unit(t+np.array([0,0,-.35 if s=='.R' else .25])); set_hand(D,s,hd,(0,-1,0)); wr=c-D['wrist'+s]@(H['hd']*H['len']*.9); P=hand_on(D,P,s,wr,hd,(0,-1,0),(-.5,-.2,1.2 if s=='.R' else -1.2),(6,16,10,4,4))
    a=P[IDX['foot.R']]; X=deform(D,P); w=WB[:,IDX['foot.R']]>.6; sh=X[(np.argmax(WB,1)==IDX['lowerleg01.R'])|(np.argmax(WB,1)==IDX['lowerleg02.R'])]; seat=float(X[w][:,1].min()+.5); fr=float(sh[np.abs(sh[:,1]-seat+3)<3][:,0].min()+.5); print('LOG couch seat',round(seat-FL,1),'front',round(fr,1),'knee',P[IDX['lowerleg01.L']].round(1),'ankle',P[IDX['foot.L']].round(1)); return D,P,[('couch',fr,seat),('cushion',P[IDX['lowerleg01.R']][0],P[IDX['lowerleg01.R']][2])]
_df=deform
def deform(D,P):      # a bent knee keeps its size: plain skinning drags the front of it in behind the joint, so that skin is turned round the joint instead
    X=_df(D,P); mv=np.zeros_like(X)
    for s in('.L','.R'):
        k=IDX['lowerleg01'+s]; F,T=D['upperleg02'+s],D['lowerleg01'+s]; bend=np.degrees(np.arccos(np.clip((np.trace(F.T@T)-1)/2,-1,1)))
        if bend<20: continue
        v0=RESTB-HEADS[k]; r0=np.linalg.norm(v0,axis=1); q=np.where((r0<15)&(v0[:,0]>-1))[0]; lo_=WB[q][:,[IDX['lowerleg01'+s],IDX['lowerleg02'+s]]].sum(1); hi_=WB[q][:,[IDX['upperleg01'+s],IDX['upperleg02'+s]]].sum(1); t=lo_/np.maximum(lo_+hi_,1e-6)
        B=np.array([slerp(F,T,x) for x in np.linspace(0,1,21)]); g=t*20; i=np.minimum(g.astype(int),19); f=(g-i)[:,None]; y=(1-f)*np.einsum('nij,nj->ni',B[i],v0[q])+f*np.einsum('nij,nj->ni',B[i+1],v0[q])+P[k]
        w=np.clip((v0[q,0]+1)/4,0,1)*np.clip((15-r0[q])/6,0,1)*min(1,(bend-20)/40); mv[q]=(y-X[q])*w[:,None]
    for _ in range(4): mv=.4*mv+.6*nbr(mv)
    return X+mv
MOVES={'bridge':bridge,'couch':couch}
