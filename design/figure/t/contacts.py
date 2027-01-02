# contacts.py: do the parts that should rest on something do so all through the rep, and does nothing else sink in? (cm above the floor; the couch's knee above its cushion)
_F={'__name__':'figure'}; exec(open(__import__('os').environ['FIG']+'/t/render.py').read().split("if __name__=='__main__'")[0],_F); globals().update({k:v for k,v in _F.items() if k[:2]!='__'})      # a space of its own, as in measure.py
from mathutils import Vector; from mathutils.bvhtree import BVHTree
def part(X,*b): a=np.argmax(WB,1); return X[np.isin(a,[i for n,i in IDX.items() if n.startswith(b)])]
bad=0
def say(ex,u,**k):
    global bad; lim=lambda n,v:-3<=v<=0 if n in('right','left') else -1.6<=v<=.8 if n.strip() not in('hips','elbow') else v>-1.6; w=[n for n,v in k.items() if not lim(n,v)]; bad+=len(w); print('LOG',ex,round(u,2),{n:round(float(v),1) for n,v in k.items()},'OFF: '+', '.join(w) if w else '')
HANDS=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('wrist','meta','finger'))]); ends_of=lambda s:HANDS&np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.endswith(s)])
def weight(ex,u,X,db,rests=True):      # both hands close on the bridge's dumbbell without sinking in (the pads of his fingers give up to 1.2 cm on the steel, out of sight), and it rests on him without sinking in (cm from its surface)
    global bad; g=db_depth(X,*db[1:]); r={'right hand':g[ends_of('.R')].min(),'left hand':g[ends_of('.L')].min(),'body':g[~HANDS].min()}; w=[n for n,v in r.items() if not(-1.2<=v<=.1 if 'hand' in n else -1.3<=v<=.1 if rests else v>=-1.3)]; bad+=len(w); print('LOG  weight',ex,round(u,2),{n:round(float(v),2) for n,v in r.items()},'OFF: '+', '.join(w) if w else '')
for ex,us in(('bridge',np.linspace(0,1,9)),('bridgefeet',np.linspace(0,1,7)),('bridgelift',(0,1)),('bridgetowel',(0,1)),('bridgesit',np.linspace(0,1,9))):
    for u in us:
        D,P,pr=pose(ex,u); X=deform(D,P); y=lambda *b:part(X,*b)[:,1].min()-FL; lies=ex!='bridgesit' or u==1; step=ex=='bridgefeet' and 0<u<1      # a foot being moved may be off the floor
        say(ex,u,**(dict(head=y('head'),back=y('spine03','spine02','spine01','shoulder')) if lies else {}),hips=y('root','pelvis','spine05','upperleg01'),**{'hips ' if step else 'feet':y('foot')},elbow=y('upperarm','lowerarm')); weight(ex,u,X,pr[0],ex not in('bridgelift','bridgetowel') or(ex=='bridgelift' and u==0))
def on_thigh(X,s):      # each hand on the front thigh: the nearest its palm and its fingers come (cm, minus: in it), and how much of the hand rests there
    a=np.argmax(WB,1); lg=np.isin(a,[IDX[n+'.L'] for n in('upperleg01','upperleg02','lowerleg01','lowerleg02')]); T=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if lg[q].all()]); r=[]
    for x in X[ends_of(s)]: c,n,_,d=T.find_nearest(Vector(x)); r.append(d*np.sign((x-np.array(c))@np.array(n) or 1.))
    r=np.array(r); return float(r.min()),float((r<.6).mean())
def stretch_check(mv,u):
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); k=P[IDX['lowerleg01.R']]; say(mv,u,knee=X[np.linalg.norm(X-k,axis=1)<14][:,1].min()-FL-PADH,backfoot=part(X,'foot.R')[:,1].min()-pr[0][2],frontfoot=part(X,'foot.L')[:,1].min()-FL)
    h={s:on_thigh(X,s) for s in('.R','.L')}; w=[s for s,(g,q) in h.items() if not(-1.<=g<=.2 and q>.08)]; bad+=len(w); print('LOG  hands on the thigh',{s:(round(g,2),round(q,2)) for s,(g,q) in h.items()},'OFF: '+' '.join(w) if w else '')
for mv in('couchtuck','couch','couchhold','arched','lowered'):
    for u in(0,.5,1): stretch_check(mv,u)
def grip(X,c):      # the left palm over the top of the rail (cm), and how deep any finger is in the wood (off from 1 cm)
    a=np.argmax(WB,1); L=lambda *b:X[np.isin(a,[i for n,i in IDX.items() if n.endswith('.L') and n.startswith(b)])]; on=lambda h:(np.abs(h[:,2]-c[2])<1.6)&(np.abs(h[:,0]-c[1])<21); m=L('meta','wrist','finger'); m=m[on(m)&(m[:,1]>c[3]-1.5)]; f=L('finger','meta'); f=f[on(f)&(f[:,1]<c[3])&(f[:,1]>c[3]-8)]
    return (m[:,1].min()-c[3] if len(m) else 99.),(float(np.minimum(1.6-np.abs(f[:,2]-c[2]),c[3]-f[:,1]).max()) if len(f) else 0.)
for u in np.linspace(0,1,9):      # getting in: the back foot stays on the seat, the knee comes down onto the cushion and not into it, the front foot is down except while it steps
    D,P,pr=pose('couchin',u); X=deform(D,P); seat=pr[0][2]; k=P[IDX['lowerleg01.R']]; kn=X[np.linalg.norm(X-k,axis=1)<14][:,1].min()-FL-PADH; ff=part(X,'foot.L')[:,1].min()-FL
    if u<.79: say('hand on chair',u,hand=grip(X,pr[2])[0],elbow=-1.6*grip(X,pr[2])[1])
    say('couchin',u,backfoot=part(X,'foot.R')[:,1].min()-seat,**({'knee':kn} if u>.55 else {'hips':kn}),**({'frontfoot':ff} if u<.5 or u>.8 else {'elbow':ff}))
for u in np.linspace(0,1,13):      # the foot going up: over the floor, the cushion and the edge of the seat, the other foot down, a hand on the chair all the while
    D,P,pr=pose('couchup',u); X=deform(D,P); fr,seat=pr[0][1:3]; cu=pr[1]; c_=pr[2]; L=part(X,'foot.R'); n=X[np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('foot.R','lowerleg'))])&(X[:,2]>0)]; e_=n[n[:,0]<fr]; o_=n[np.abs(n[:,0]-cu[1]-1)<16]; gr,wood=grip(X,c_)
    say('couchup',u,frontfoot=part(X,'foot.L')[:,1].min()-FL,hand=gr,elbow=-1.6*wood,hips=min(L[:,1].min()-FL,(e_[:,1].min()-seat) if len(e_) else 9.,(o_[:,1].min()-FL-PADH) if len(o_) else 9.),**({'backfoot':L[:,1].min()-(FL if u==0 else seat)} if u in(0,1) else {}))
for u in(0,.5,1): D,P,pr=pose('couchstand',u); X=deform(D,P); say('couchstand',u,feet=part(X,'foot.R')[:,1].min()-FL,backfoot=part(X,'foot.L')[:,1].min()-FL,**({'hand':grip(X,pr[2])[0]} if u==1 else {}))
# getting in: his free hand hangs beside the thigh, not in it (cm of clear air; it once sat 3.5 cm inside and nobody saw)
_a=np.argmax(WB,1); own=lambda *b:np.isin(_a,[i for n,i in IDX.items() if n.endswith('.R') and n.startswith(b)]); G_=own('upperleg','lowerleg','foot'); LF=[q for q in quadsB.tolist() if G_[q].all()]
for mv,u in[('couchup',u) for u in(0,.25,.5,.75,1)]+[('couchin',u) for u in(.08,.16)]:
    X=deform(*pose(mv,u)[:2]); T=BVHTree.FromPolygons([tuple(x) for x in X],LF); g=min(T.find_nearest(Vector(x))[3] for x in X[own('wrist','meta','finger','lowerarm')][::3]); bad+=g<1; print('LOG free hand',mv,u,round(g,1),'OFF' if g<1 else '')
for u in np.linspace(0,.75,6): pose('couchin',u); m=_I['miss']; bad+=m>1; print('LOG chair in reach',round(u,2),round(m,1),'OFF' if m>1 else '')
for u in np.linspace(0,1,5):      # the mistake shown before the fix
    D,P,pr=pose('toohigh',u); X=deform(D,P); y=lambda *b:part(X,*b)[:,1].min()-FL; say('toohigh',u,head=y('head'),back=y('spine03','spine02','spine01','shoulder'),feet=y('foot'),elbow=y('upperarm','lowerarm')); weight('toohigh',u,X,pr[0])
def row_check(mv,u):      # the row: knee, shin and flat hand on the pad (they give up to 1.6 cm), all of the hand on it, the standing foot on the floor unless it is stepping, the hand shut on the weight, and the weight clear of him and the bench
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); a=np.argmax(WB,1); db,be=pr[0],pr[1]; top=FL+BENCH[0]; own=lambda *b:np.isin(a,[IDX[n] for n in b]); L=[i for n,i in IDX.items() if n.endswith('.L') and n.startswith(('wrist','meta','finger'))]; hl,hr=np.isin(a,L),ends_of('.R')
    over=(X[:,0]>be[1]+1)&(X[:,0]<be[2]-1)&(X[:,2]>be[3]+1)&(X[:,2]<be[4]-1); gap=lambda m:float(X[m][:,1].min()-top); k=dict(foot=X[own('foot.R')][:,1].min()-FL); w=[]
    on=mv!='rowon' or u==1; hand=mv!='rowon' or u>=.46
    if on: k.update(knee=gap(over&own('lowerleg01.L','upperleg02.L')),shin=gap(over&own('lowerleg02.L')))
    if hand: k['palm']=gap(hl); w+=['hand over the edge']*bool((~over&hl).any())
    if mv=='rowfoot' and 0<u<1: k['hips']=k.pop('foot')
    if mv=='rowon' and .46<u<1: b=over&own('lowerleg01.L','lowerleg02.L','upperleg02.L','foot.L')&(X[:,1]>top-12); w+=['leg in the bench']*(b.any() and gap(b)<-1.6)      # on its way over the edge
    if mv=='rowon' and u<=.46: k['other foot']=X[own('foot.L')][:,1].min()-FL
    in_=over&(X[:,1]<top-1.8)&(X[:,1]>top-9); w+=['in the pad: '+' '.join(sorted({n for n,i in IDX.items() if (a[in_]==i).any()}))]*bool(in_.any())
    g=db_depth(X,*db[1:4],DB); gr,bo=float(g[hr].min()),float(g[~hr].min()); w+=['grip']*(not -1.2<=gr<=.1)+['weight in him']*(bo<0); c=db[1]; w+=['weight in the bench']*(c[2]-DB<be[4] and c[1]-DB<top)
    lim=lambda n,v:-1.6<=v<=.8 if n!='hips' else v>-1.6; w+=[n for n,v in k.items() if not lim(n,v)]; bad+=len(w); print('LOG',mv,round(float(u),2),{n:round(float(v),1) for n,v in k.items()},'hand to weight',round(gr,2),'weight to body',round(bo,1),'OFF: '+', '.join(w) if w else '')
for mv,n in(('sarow',9),('rowon',13),('rowfoot',5),('twisted',5)):
    for u in np.linspace(0,1,n): row_check(mv,u)
def press_check(mv,u):      # the floor press: head, back, hips and feet down; the upper arms on the floor when they should be and never through it (their flesh gives up to 1 cm); hands shut on the dumbbells, which touch nothing else, and stand on the floor until they are lifted
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); y=lambda *b:float(X[np.isin(big,[i for n,i in IDX.items() if n.startswith(b)])][:,1].min()-FL); arm=lambda s:float(X[np.isin(big,[IDX[b+s] for b in ARMB])][:,1].min()-FL); w=[]
    lies=mv!='presssit' or u==1; k=dict(hips=y('root','pelvis','spine05','upperleg01'),feet=y('foot'),**(dict(head=y('head'),back=y('spine03','spine02','spine01')) if lies else {})); w+=[n for n,v in k.items() if not -1.7<=v<=.8]
    a_=[arm(s) for s in('.R','.L')]; down=mv in('presslift','presstake','flared') or mv=='press' and u==0 or mv=='presssit' and u==1; w+=['arm in the floor']*bool(min(a_)<-1)+['arm off the floor']*bool(down and max(a_)>.5); r=[]
    for s,db in zip(('.R','.L'),pr):
        g=db_depth(X,db[1],db[2],np.array(db[3],float),DB); h=ends_of(s); r+=[float(g[h].min()),float(g[~h].min())]; ax=np.array(db[2]); lo=db[1][1]-abs(ax[1])*L_DB/2-np.sqrt(1-ax[1]**2)*DB*1.06-FL; r.append(float(lo)); shut=mv in('press','presslift','flared','bounced') or mv=='presstake' and u==1
        w+=['grip']*bool(shut and not -1.2<=r[-3]<=.1)+['hand in the dumbbell']*bool(not shut and r[-3]<(-1.5 if mv=='presstake' else -1.2))+['dumbbell in him']*bool(r[-2]<0)+['dumbbell in the floor']*bool(lo<-.02)
    w+=['dumbbells meet']*bool(abs(pr[0][1][2]-pr[1][1][2])<2.2*DB); bad+=len(w); print('LOG',mv,round(float(u),2),{n:round(v,1) for n,v in k.items()},'arms',np.round(a_,1),'hand to dumbbell, him to dumbbell, dumbbell to floor',np.round(r,1),'OFF: '+', '.join(w) if w else '')
for mv,n in(('press',21),('presslift',13),('presstake',9),('presssit',21),('flared',5),('bounced',9)):
    for u in np.linspace(0,1,n): press_check(mv,u)
def bug_check(mv,u):      # the dead bug: head, back, lower back and hips on the mat all through; the hand and heel that reach end a few inches above it and never touch it; the other arm and leg stay where they were; no arm through his head
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); y=lambda m:float(X[m][:,1].min()-FL); w=[]; lies=mv!='bugsit' or u==1
    k=dict(hips=y(own('','root','pelvis','spine05','upperleg01')),**(dict(head=y(own('','head')),back=y(own('','spine03','spine02','spine01'))) if lies else {})); w+=[n for n,v in k.items() if not -1.7<=v<=.8]
    if lies: g=[float(X[(np.abs(X[:,0]-x)<1.2)&(np.abs(X[:,2])<13)&own('','root','pelvis','spine')][:,1].min()-FL) for x in np.linspace(P[IDX['spine05']][0],P[IDX['spine03']][0],6)]; k['lower back']=max(g); w+=['lower back off the mat']*bool(max(g)>.8)
    lim={s:(y(own(s,'wrist','meta','finger','lowerarm')),y(own(s,'foot','lowerleg'))) for s in('.R','.L')}
    if mv in('buga','bugb'):
        h,f=('.R','.L') if mv=='buga' else('.L','.R'); q=(lim[h][0],lim[f][1]); w+=['touches the floor']*bool(min(q)<4)+['not hovering']*bool(u==1 and max(abs(v-HOVER) for v in(q[0],y(own(f,'foot'))))>1.5)
        hd=X[own('','head')]; arm=X[own(h,'upperarm','lowerarm','wrist','meta','finger')]; k['arm to head']=float(min(np.linalg.norm(hd-a,axis=1).min() for a in arm)); w+=['arm in his head']*bool(k['arm to head']<.4)
    else: w+=['foot in the floor']*bool(min(lim[s][1] for s in lim)<-1)
    bad+=len(w); print('LOG',mv,round(float(u),2),{n:round(v,1) for n,v in k.items()},'hands and feet above the floor',{s:np.round(v,1).tolist() for s,v in lim.items()},'OFF: '+', '.join(w) if w else '')
for mv,n in(('buga',7),('bugb',4),('bugfeet',7),('bugsit',9)):
    for u in np.linspace(0,1,n): bug_check(mv,u)
def bare(ex,u):      # the bridge without a weight: back, head, feet, palms and forearms on the floor; on the way there his hands touch nothing (cm off his skin)
    global bad; D,P,pr=pose(ex,u); X=deform(D,P); y=lambda *b:part(X,*b)[:,1].min()-FL; lies=ex!='gbsit' or u==1; step=ex in('gbfeet','gbwalk') and 0<u<1; k=dict(head=y('head'),back=y('spine03','spine02','spine01','shoulder')) if lies else {}; k['hips']=y('root','pelvis','spine05','upperleg01'); k['hips ' if step else 'feet']=y('foot')
    if ex not in('gbsit','gbarms') or ex=='gbarms' and u==1:
        for n,b in(('palm',('wrist','meta')),('fingers',('finger2','finger3','finger4')),('thumb',('finger1',)),('forearm',('lowerarm',))): k[n]=y(*b)
    else:
        a=np.argmax(WB,1); own=np.isin(a,[i for n,i in IDX.items() if n.startswith(('root','pelvis','spine','upperleg','lowerleg'))]); T=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if own[q].all()]); g=[]
        for x in X[HANDS][::2]: c,n,_,d=T.find_nearest(Vector(x)); g.append(d if (Vector(x)-c)@n>0 else -d)
        clear=min(g)
        if clear<1: bad+=1; print('LOG OFF',ex,round(u,2),'hand touches him',round(clear,1))
    say(ex,u,**k)
for ex,n in(('gb',5),('gbsit',7),('gbarms',7),('gbfeet',5),('gbfar',4),('gbwalk',4),('gbhigh',3)):
    for u in np.linspace(0,1,n): bare(ex,u)
def squat_check(mv,u):      # a squat: both feet flat on the floor all the way (one at a time while he steps back), his seat just reaching the bench at the bottom and never in it, and his hands and any weight clear of his legs and the bench
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); a=np.argmax(WB,1); own=lambda *b:np.isin(a,[i for n,i in IDX.items() if n.startswith(b)]); f=[float(X[own('foot'+s,'toe')&(X[:,2]*g>0)][:,1].min()-FL) for s,g in(('.R',1),('.L',-1))]; w=[]; step=mv.startswith('bxsstep')
    if min(f)<-1. or max(f)>(5. if step and 0<u<1 else .6) or step and min(f)>.8: w.append('feet')
    hd=own('wrist','meta','finger'); lg=X[own('upperleg','lowerleg')]; h=min(float(np.linalg.norm(lg-x,axis=1).min()) for x in X[hd][::9]); r={'hand to leg':h}
    if h<1.2: w.append('hand in his leg')
    if mv=='gobletsquat': e,k=(P[IDX[b+'.R']][2] for b in('lowerarm01','lowerleg01')); r['elbow inside knee']=float(k-e); w+=['elbow outside his knee']*int(u==1 and k-e<3)
    for q in pr:
        if q[0]=='seat':
            x0,x1,z0,z1,y=q[1:]; m=(X[:,0]>x0)&(X[:,0]<x1)&(np.abs(X[:,2])<z1); g=float(X[m&own('root','pelvis','upperleg','spine')][:,1].min()-y) if (m&own('root','pelvis','upperleg','spine')).any() else 99.; r['seat']=g; low=m&(X[:,1]<y-1)&(X[:,1]>y-7.5)
            if g<-.8 or u==1 and mv in('bxsrep','bxsdb') and g>.1: w.append('seat')
            if low.any(): w.append('in the bench: '+' '.join(sorted({n for n,i in IDX.items() if (a[low]==i).any()})))
        if q[0]=='db':
            g=db_depth(X,*q[1:4],DB) if len(q)>3 else db_depth(X,q[1],unit(q[2]),unit(np.cross(q[2],[0,0,1.])),DB); b=float(g[~hd].min()); r['weight to him']=min(r.get('weight to him',9),b); w+=['weight in him']*(b<-.35)
            if mv.startswith('goblet'):      # both hands close round its top without sinking in, all through the rep; while it is lifted, only never in it
                for s in('.R','.L'): x=float(g[ends_of(s)].min()); r['hand'+s]=x; w+=['hand'+s+' in the weight']*(x<-1.5)+['hand'+s+' off the weight']*(x>.2 and (mv!='gobletup' or u==1))
    if mv in('bxsdb','bxsstepdb'):      # a dumbbell in each hand: each hand shut on its own, not in it
        for q,s in zip([q for q in pr if q[0]=='db'],('.R','.L')): x=float((db_depth(X,*q[1:4],DB) if len(q)>3 else db_depth(X,q[1],unit(q[2]),unit(np.cross(q[2],[0,0,1.])),DB))[ends_of(s)].min()); r['hand'+s]=x; w+=['hand'+s+' in the weight']*(x<-1.5)+['hand'+s+' off the weight']*(x>.2)
    bad+=len(w); print('LOG',mv,round(float(u),2),'feet',np.round(f,1),{n:round(v,1) for n,v in r.items()},'OFF: '+', '.join(w) if w else '')
for mv,n in(('bxsrep',21),('bxsdb',9),('bxsstep',21),('bxsstepdb',5),('bxsseat',7),('bxscave',9),('gobletsquat',21),('gobletup',26),('gobletcave',9)):
    for u in np.linspace(0,1,n): squat_check(mv,u)
def edge_check(mv,u):      # the incline push-up: both hands flat on the table or the bench (their flesh gives up to 1.3 cm), nothing else in it, the balls of his feet or both soles on the floor except the foot that steps, his chest near the edge at the bottom and clear of it
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); e,h=pr[0][1:]; big=np.argmax(WB,1); own=lambda *b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b)]); top=X[:,1]-FL-h; over=(X[:,0]>e)&(np.abs(X[:,2])<IU_TOP[0])&(top>-14); w=[]
    k={'right hand':top[ends_of('.R')&over].min() if (ends_of('.R')&over).any() else 9.,'left hand':top[ends_of('.L')&over].min() if (ends_of('.L')&over).any() else 9.,'rest of him':top[~HANDS&over].min() if (~HANDS&over).any() else 9.,'right foot':X[own('foot.R')][:,1].min()-FL,'left foot':X[own('foot.L')][:,1].min()-FL}; on=not(mv=='iuon' and u<1 or mv=='iuwide' and u not in(0,.5,1))
    for n in('right hand','left hand'): w+=[n]*bool(not -1.3<=k[n]<=.1 if on else k[n]<-1.3)
    w+=['in the table']*bool(k['rest of him']<-.3)+[n for n in('right foot','left foot') if not -.6<=k[n]<=(5.5 if mv=='iuwalk' else .8)]
    if mv in('iupush','iulow','iuflare'):
        k['chest to edge']=iu_front(D,P,iu_place(h)); w+=['chest']*bool(k['chest to edge']<2.5 or (u==1 or mv=='iuflare') and k['chest to edge']>5)
    bad+=len(w); print('LOG',mv,round(float(u),2),{n:round(float(v),1) for n,v in k.items()},'OFF: '+', '.join(w) if w else '')
for mv,n in(('iuon',11),('iuwide',5),('iuwalk',9),('iurise',4),('iupush',7),('iulow',3),('iuflare',5),('iusag',4)):
    for u in np.linspace(0,1,n): edge_check(mv,u)
def sumo_check(mv,u):      # the sumo deadlift: both feet flat (one may be off the floor while it steps), both hands shut on the handle and clear of each other, the dumbbell on the floor, nearly on it or lifted, and never in his legs
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); q=pr[0]; g=db_depth(X,*q[1:]); own=np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('foot','toe'))]); low=float(q[1][1]-SU_SR*1.06*.866-FL)
    r=dict(feet=float(part(X,'foot')[:,1].min()-FL),hands=float(g[HANDS].min()),body=float(g[~HANDS].min()),apart=float(X[ends_of('.R')][:,2].min()-X[ends_of('.L')][:,2].max()),low=low); shut=mv not in('sumofeet',) and not(mv=='sumotake' and u<1); k=np.argmax(WB,1); r['finger']=float(min(g[k==i].min() for n,i in IDX.items() if n.startswith('finger') and (k==i).any()))
    w=[n for n,q_ in(('feet',not -1.6<=r['feet']<=.8),('hands',shut and not -1.2<=r['hands']<=.1 or r['hands']<-1.2),('body',r['body']<-1.3),('a finger in the handle',shut and r['finger']<-.35),('hands in each other',shut and r['apart']<-1),('dumbbell',low<-.1 or mv in('sumofeet','sumotake','sumoset') and low>.5 or mv=='sumodl' and u==1 and not 2<low<7)) if q_]
    bad+=len(w); print('LOG ',mv,round(float(u),2),{n:round(v,1) for n,v in r.items()},'OFF: '+', '.join(w) if w else '')
for mv,n in(('sumofeet',7),('sumotake',9),('sumoset',3),('sumolift',5),('sumodl',7),('sumofault',3)):
    for u in np.linspace(0,1,n): sumo_check(mv,u)
def bird_check(mv,u):      # the bird dog: the hand, knee, shin and foot that stay lie on the mat, not in it and not over it; while the others move they touch nothing; no arm through his head
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); y=lambda m:float(X[m][:,1].min()-FL); w=[]; k={}
    up={'birda':('.L','.R'),'birdb':('.R','.L'),'birdsag':('.L','.R')}.get(mv,('','')); went=mv=='birdsag' or u>.12; X0=_bd_df(D,P); press=float((FL-X0[:,1]).max()); w+=['pressed too far into the mat']*bool(press>1.3)
    for s in('.R','.L'):
        h,n,f=y(own(s,'wrist','meta','finger')),y(own(s,'upperleg02','lowerleg')),y(own(s,'foot')); k[s]=[round(v,1) for v in(h,n,f)]
        if mv=='birdon' and u<.8: w+=['hand in the mat']*bool(h<-.3)
        elif s==up[0] and (mv=='birdsag' or u>.09): w+=['the hand that reaches is on the mat']*bool(h<.5)
        else: w+=['hand']*bool(not -1.<=h<=.3)
        if s==up[1] and went: w+=['the leg that reaches is in the mat']*bool(min(n,f)<-.8)+['the leg that reaches is on the mat']*bool(u>=.5 and min(n,f)<2)
        else: w+=['knee or shin']*bool(not -1.<=n<=.3)+['foot']*bool(not -1.<=f<=.3)
    hd=X[own('','head')]; g=min(float(np.linalg.norm(hd-a,axis=1).min()) for s in('.R','.L') for a in X[own(s,'upperarm','lowerarm','wrist','meta','finger')][::3]); w+=['arm in his head']*bool(g<.4); bad+=len(w); print('LOG',mv,round(float(u),2),'hand, knee and shin, foot above the mat',k,'arm to head',round(g,1),'pressed in',round(press,1),'OFF: '+', '.join(w) if w else '')
for mv,n in(('birda',11),('birdb',5),('birdsag',4),('birdon',11)):
    for u in np.linspace(0,1,n): bird_check(mv,u)
def split_check(mv,u):      # the split squat: the front foot flat and the back toes on the floor (a foot that is stepping may be off it), the back knee just clear of the floor at the bottom, both hands lying on his hips and not in them
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); y=lambda *b:float(part(X,*b)[:,1].min()-FL); r={'front foot':y('foot.R'),'back foot':y('foot.L'),'back knee':min(y('lowerleg01.L'),y('upperleg02.L'))}; steps=(mv=='ssstep' and 0<u<.55,mv=='ssnarrow' and(0<u<SS_IN or SS_OFF<u<1)); low=mv=='splitsquat' and u==1
    w=[n for n,q in(('front foot',not -.6<=r['front foot']<=(12 if steps[0] else .6)),('back foot',not -.6<=r['back foot']<=(6 if steps[1] else .6)),('back knee',r['back knee']<2 or low and r['back knee']>5)) if q]
    tr=np.isin(big,[i for n,i in IDX.items() if n.startswith(('root','pelvis','spine','upperleg','breast'))]); T=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if tr[q].all()])
    for s,n in(('.R','right hand'),('.L','left hand')):
        g=[]
        for x in X[ends_of(s)]: c,m,_,d=T.find_nearest(Vector(x)); g.append(d*np.sign((x-np.array(c))@np.array(m) or 1.))
        g=np.array(g); r[n]=float(g.min()); on=mv in('splitsquat','ssknee') or mv=='sshands' and u==1; r[n+' resting']=float((g<.6).mean()); w+=[n]*bool(g.min()<-1. or on and not(g.min()<=.2 and r[n+' resting']>.1))
    bad+=len(w); print('LOG',mv,round(float(u),2),{n:round(v,2) for n,v in r.items()},'OFF: '+', '.join(w) if w else '')
for mv,n in(('splitsquat',9),('ssstep',15),('ssnarrow',9),('sshands',9),('ssknee',7)):
    for u in np.linspace(0,1,n): split_check(mv,u)
def cat_check(mv,u):      # cat-cow: hands, knees, shins and feet lie on the mat and never move, but for his hands, which glide forward as he sits back; in child's pose his seat is at his heels, his head just off the mat, his calf not in his thigh
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); y=lambda m:float(X[m][:,1].min()-FL); w=[]; k={}; g=bd_places(); pad,fist=mv=='ccpad',mv=='ccfist'
    for s in('.R','.L'):
        h,n,f=y(own(s,'wrist','meta','finger')),y(own(s,'upperleg02','lowerleg01')),y(own(s,'foot')); k[s]=[round(v,1) for v in(h,n,f)]; w+=['hand']*bool(not -1.<=h<=.3)+['knee']*bool(not -1.<=n-(CC_PAD[0]-CC_PAD[1] if pad else 0)<=.3)+['foot']*bool(not -1.<=f<=.3)
        w+=['knee moved']*bool(not pad and np.abs(P[IDX['lowerleg01'+s]]-g['knee'][s]).max()>.2)+['foot moved']*bool(np.abs(P[IDX['foot'+s]]-g['ankle'][s]).max()>.2); d=P[IDX['wrist'+s]]-g['wrist'][s]; w+=['hand moved']*bool(not fist and (np.abs(d[1:]).max()>.35 or not -.2<=d[0]<=(CC_SLIDE*bd_e(u) if mv=='ccsit' else 0)+.35))
    hd=y(own('','head')); w+=['head in the mat']*bool(hd<0); arm=min(float(np.linalg.norm(X[own('','head')]-a,axis=1).min()) for s in('.R','.L') for a in X[own(s,'upperarm','lowerarm','wrist')][::3]); w+=['arm in his head']*bool(arm<.4); r=dict(head=round(hd,1),arm_to_head=round(arm,1))
    if mv=='ccsit' and u==1:
        t,c,f=X[own('.R','upperleg')],X[own('.R','lowerleg')],X[own('.R','foot')]; K_=P[IDX['lowerleg01.R']]; q=[(float(t[(np.abs(t[:,0]-x)<2)&(np.abs(t[:,2]-K_[2])<5)][:,1].min()),float(c[(np.abs(c[:,0]-x)<2)&(np.abs(c[:,2]-K_[2])<5)][:,1].max())) for x in K_[0]-np.array([14.,20.,26.])]; r['calf into thigh']=round(max(b-a for a,b in q),1); seat=X[own('','root','pelvis.R','upperleg01.R')]; r['seat to heel']=round(min(float(np.linalg.norm(seat-a,axis=1).min()) for a in f),1); w+=['calf in his thigh']*bool(r['calf into thigh']>1.5)+['seat off his heels']*bool(r['seat to heel']>5)+['head high']*bool(hd>8)
    bad+=len(w); print('LOG',mv,round(float(u),2),'hand, knee, foot above the mat',k,r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('cccurl',9),('ccsit',7),('ccset',2),('ccthrow',3),('ccpad',1),('ccfist',1)):
    for u in np.linspace(0,1,n): cat_check(mv,u)
def ip_check(mv,u):      # the incline press: head, back and seat on the pads and nothing of him in them, arms least of all; feet flat; hands shut on the dumbbells all the way, which touch nothing else but his thighs while they stand there
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); A=pr[-1][1]; b,n=ip_dir(A); q=X-ip_crease(); s,d=q@b,q@n; own=lambda *k:np.isin(big,[i for m,i in IDX.items() if m.startswith(k)]); w=[]; on=(np.abs(X[:,2])<IP_W)&(s>IP_BACK[0])&(s<IP_BACK[1])
    sunk=lambda p:float(np.minimum(np.minimum(-(p-ip_crease())@n,(p-ip_crease())@n+IP_T),np.minimum(IP_W-np.abs(p[:,2]),np.minimum((p-ip_crease())@b-IP_BACK[0],IP_BACK[1]-(p-ip_crease())@b))).max()); low_=lambda m:float(X[m][:,1].min()-FL)
    k=dict(seat=float(q[own('root','pelvis','upperleg01')&(np.abs(X[:,2])<IP_W)&(q[:,0]>3)&(q[:,0]<IP_SEAT[1])][:,1].min()),feet=[low_(own('foot'+z,'toes'+z)) for z in('.R','.L')]); lies=mv!='ipsit' or u==1
    if lies: k['back']=float(d[on&own('spine','root')].min()); k['head']=float(d[on&own('head')].min()); k['arms in the pad']=sunk(X[own('upperarm','lowerarm')])
    w+=[m for m in('seat','back','head') if m in k and not -1.7<=k[m]<=1.]+['arm in the pad']*bool(k.get('arms in the pad',0)>1.)+['foot in the floor']*bool(min(k['feet'])<-1.7)+['foot off the floor']*bool(mv not in('ipsit','ipstep') and max(k['feet'])>.8 or u in(0,1) and max(k['feet'])>.8); r=[]
    for z,db in zip(('.R','.L'),pr):
        g=db_depth(X,db[1],db[2],np.array(db[3],float),DB); h=ends_of(z); t=np.linspace(-13,13,14)[:,None]*np.array(db[2])+db[1]; r+=[float(g[h].min()),float(g[~h].min())]; stands=mv=='ipsit' and u<=.5
        w+=['grip']*bool(not -1.3<=r[-2]<=.1)+['dumbbell in him']*bool(r[-1]<(-1. if stands else 0))+['dumbbell off his thigh']*bool(stands and r[-1]>.3)+['dumbbell in the pad']*bool(sunk(t)>-DB)
    v=np.array(pr[0][1])-pr[1][1]; gap=min(np.linalg.norm(pr[0][1]+x*np.array(pr[0][2])-pr[1][1]-y*np.array(pr[1][2])) for x in np.linspace(-13,13,9) for y in np.linspace(-13,13,9)); w+=['dumbbells meet']*bool(gap<2.2*DB)
    bad+=len(w); print('LOG',mv,round(float(u),2),{m:np.round(v,1).tolist() for m,v in k.items()},'hand to dumbbell, him to dumbbell',np.round(r,1).tolist(),'between them',round(float(gap),1),'OFF: '+', '.join(w) if w else '')
for mv,n in(('ipsit',17),('ipturn',5),('ipstep',7),('ipsqueeze',3),('ippress',9),('ipflare',5),('ipbounce',9)):
    for u in np.linspace(0,1,n): ip_check(mv,u)
def so_check(mv,u):      # the seated press: his seat on the seat, his back against the pad (his lower back off it only in the mistake), his head by it or on it, feet flat unless a knee is helping; hands shut on the dumbbells all the way, which touch nothing else but his thighs while they stand there; no arm in the pad, his head or his body
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); b,n=ip_dir(SO_DEG); q=X-ip_crease(); s,d=q@b,q@n; own=lambda *k:np.isin(big,[i for m,i in IDX.items() if m.startswith(k)]); on=(np.abs(X[:,2])<IP_W)&(s>IP_BACK[0])&(s<IP_BACK[1]); w=[]; low_=lambda m:float(X[m][:,1].min()-FL); kick=mv=='sokick'; lies=not kick and not(mv=='solay' and u<1)
    sunk=lambda p:float(np.minimum(np.minimum(-(p-ip_crease())@n,(p-ip_crease())@n+IP_T),np.minimum(IP_W-np.abs(p[:,2]),np.minimum((p-ip_crease())@b-IP_BACK[0],IP_BACK[1]-(p-ip_crease())@b))).max())
    k={'seat':float(q[own('root','pelvis','upperleg01')&(np.abs(X[:,2])<IP_W)&(q[:,0]>3)&(q[:,0]<IP_SEAT[1])][:,1].min()),'feet':[low_(own('foot'+z,'toes'+z)|own('toe')&np.array([list(IDX)[i].endswith(z) for i in big])) for z in('.R','.L')],'back':float(d[on&own('spine','root')].min()),'head':float(d[on&own('head')].min()),'arms in the pad':sunk(X[own('upperarm','lowerarm','wrist','meta','finger')])}
    small=on&own('spine','root')&(np.abs(X[:,2])<5); k['hollow of his lower back']=max(float(d[small&(np.abs(s-v)<1.5)].min()) for v in range(12,34,2)); err=mv=='soarch' and u==1 or mv=='sobrace' and u==0
    w+=['seat']*bool(not -1.7<=k['seat']<=1.)+['back']*bool(lies and not -1.7<=k['back']<=1.)+['head']*bool(lies and not -1.7<=k['head']<=6.)+['back in the pad']*bool(k['back']<-1.7)+['arm in the pad']*bool(k['arms in the pad']>1.)+['foot in the floor']*bool(min(k['feet'])<-1.7)+['foot off the floor']*bool((not kick or u in(0,1)) and max(k['feet'])>.8)+['no mistake to see']*bool(err and k['hollow of his lower back']<6); r=[]
    for i,(z,db) in enumerate(zip(('.R','.L'),pr)):
        g=db_depth(X,db[1],db[2],np.array(db[3],float),*SO_DB); h=ends_of(z); t=np.linspace(-SO_DB[1]/2,SO_DB[1]/2,14)[:,None]*np.array(db[2])+db[1]; r+=[float(g[h].min()),float(g[~h].min()),float(g[own('head','neck')].min())]; stands=kick and u<=(.14,.60)[i]; push=kick and u<=(.28,.74)[i]
        w+=['grip']*bool(not -1.3<=r[-3]<=.1)+['dumbbell in him']*bool(r[-2]<(-1. if push else 0))+['dumbbell near his head']*bool(r[-1]<3)+['dumbbell off his thigh']*bool(stands and r[-2]>.3)+['dumbbell in the pad']*bool(sunk(t)>-SO_DB[0])
        arm=X[own('lowerarm')&np.array([list(IDX)[i_].endswith(z) for i_ in big])]; rest_=X[own('head','spine','upperleg','lowerleg','pelvis')]; gap=float(min(np.linalg.norm(rest_-p,axis=1).min() for p in arm[::3])); r.append(gap); w+=['forearm through him']*bool(gap<.4)
    gap=min(np.linalg.norm(pr[0][1]+x*np.array(pr[0][2])-pr[1][1]-y*np.array(pr[1][2])) for x in np.linspace(-10.5,10.5,9) for y in np.linspace(-10.5,10.5,9)); w+=['dumbbells meet']*bool(gap<2.2*SO_DB[0])
    bad+=len(w); print('LOG',mv,round(float(u),3),{m:np.round(v,1).tolist() for m,v in k.items()},'for each hand: hand to dumbbell, him to dumbbell, his head to dumbbell, forearm to the rest of him',np.round(r,1).tolist(),'between them',round(float(gap),1),'OFF: '+', '.join(w) if w else '')
for mv,n in(('sokick',25),('solay',5),('soelbows',5),('sopress',13),('soarch',7),('sobrace',5)):
    for u in np.linspace(0,1,n): so_check(mv,u)
def needle_check(mv,u):      # thread the needle: the supporting hand, both knees and both feet lie on the mat and never move; the working hand meets the mat only where it starts, and passes clear of the other arm, his thighs and his face; behind his head it rests on it and is not in it
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); y=lambda m:float(X[m][:,1].min()-FL); w=[]; r={}; g=bd_places(); on_mat=mv=='tnthread' and u<.05; far=lambda a,b:min(float(np.linalg.norm(X[b]-p,axis=1).min()) for p in X[a][::2]); drift=mv.startswith('tndrift')
    for s in('.R','.L'):
        n,f=y(own(s,'upperleg02','lowerleg01')),y(own(s,'foot')); r['knee, foot'+s]=[round(n,1),round(f,1)]; w+=['knee']*bool(not -1.<=n<=.3)+['foot']*bool(not -1.<=f<=.3)+['knee moved']*bool(np.abs(P[IDX['lowerleg01'+s]]-g['knee'][s]).max()>.2)+['foot moved']*bool(np.abs(P[IDX['foot'+s]]-g['ankle'][s]).max()>.2)
    h=y(own('.L','wrist','meta','finger')); r['supporting hand']=round(h,1); w+=['supporting hand']*bool(not -1.<=h<=.3)+['supporting hand moved']*bool(np.abs(P[IDX['wrist.L']]-g['wrist']['.L']).max()>.35)
    R_=own('.R','wrist','meta','finger'); A_=own('.R','lowerarm','upperarm02'); h=y(R_); a=y(A_); r['working hand, forearm']=[round(h,1),round(a,1)]; w+=['working hand']*bool(not -1.<=h<=(.3 if on_mat else 99))+['forearm in the mat']*bool(a<-.3)+['working hand not low']*bool(mv=='tnturn' and u==0 and h>1.5)
    r['to the other arm']=round(far(R_|A_,own('.L','lowerarm','wrist','meta','finger')),1); r['to his legs']=round(far(R_|A_,own('','upperleg02.R','upperleg02.L','upperleg01.R','upperleg01.L')),1); hd=own('','head'); r['head up']=round(y(hd),1); r['hand to head']=round(far(R_,hd),1); r['forearm to head']=round(far(A_,hd),1); w+=['arm in arm']*bool(r['to the other arm']<.6)+['arm in his leg']*bool(r['to his legs']<.6)+['head low']*bool(r['head up']<1)+['arm in his head']*bool(r['forearm to head']<.5)
    if mv=='tnturn' and u==1 or mv=='tndrift':
        T_=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if (hd|own('','neck01','neck02','neck03'))[q].all()]); c=X[hd].mean(0); d=[]
        for x in X[R_]: p,_,_,e=T_.find_nearest(Vector(x)); d.append(e if np.linalg.norm(x-c)>np.linalg.norm(np.array(p)-c) else -e)
        r['hand on head, deepest and nearest share']=[round(min(d),2),round(float(np.mean(np.array(d)<.6)),2)]; w+=['hand in his head']*bool(min(d)<-.6)+['hand off his head']*bool(np.mean(np.array(d)<.6)<.08)
    elif r['hand to head']<.5: w+=['hand in his face']*bool(mv=='tnthread' or u<.85)
    bad+=len(w); print('LOG',mv,round(float(u),2),r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('tnthread',11),('tnturn',17),('tndrift',3)):
    for u in np.linspace(0,1,n): needle_check(mv,u)
def needle_path(n=49):      # the whole way of his hand from the mat to the back of his head, in small steps: hand and forearm keep a finger's width clear of his face and ears, and come nearer only from behind; nothing on the way jumps
    global bad; big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); R_,A_,hd=own('.R','wrist','meta','finger'),own('.R','lowerarm'),own('','head'); q_=[q for q in quadsB.tolist() if (hd|own('','neck01','neck02','neck03'))[q].all()]; prev=last=None
    for u in np.linspace(0,1,n):
        D,P,pr=pose('tnturn',u); X=deform(D,P); T_=BVHTree.FromPolygons([tuple(x) for x in X],q_); c=X[hd].mean(0); w=[]; d=[]
        for m in(R_,A_):
            e_=[]
            for x in X[m]: p,_,_,e=T_.find_nearest(Vector(x)); e_.append(e if np.linalg.norm(x-c)>np.linalg.norm(np.array(p)-c) else -e)
            d.append(min(e_))
        back=float(((X[R_]-c)@D['head'])[:,0].max()); J=[P[IDX[b+'.R']] for b in('lowerarm01','wrist','finger3-1')]; step=[float(np.linalg.norm(a-b)) for a,b in zip(J,prev)] if prev else [0.]*3; prev=J; jerk=max(abs(a-b) for a,b in zip(step,last)) if last else 0.; last=step
        w+=['hand at his face or ear']*bool(d[0]<1.5 and back>0)+['hand in his head']*bool(d[0]<-.6)+['forearm at his head']*bool(d[1]<1.5)+['jump']*bool(jerk>TN_JERK)
        bad+=len(w); print('LOG tnturn path',round(float(u),3),'hand to head',round(d[0],1),'forearm to head',round(d[1],1),'foremost of the hand, ahead of the middle of his head',round(back,1),'elbow, wrist, knuckle moved',np.round(step,1).tolist(),'OFF: '+', '.join(w) if w else '')
TN_JERK=2.      # how much further, or less far, his elbow, wrist or knuckle may go in one of those steps than in the one before, cm
needle_path()
def hip_check(mv,u):      # the hip swivels: he sits on the mat, each heel stays on its spot and each hand on its own, no foot, knee or thigh goes into the mat or into the other leg, and only a pushed knee nears it
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); y=lambda m:float(X[m][:,1].min()-FL); w=[]; k={}; free=mv=='hnsit'; low_='.R' if P[IDX['upperleg01.R']][1]<=P[IDX['upperleg01.L']][1] else '.L'      # he sits on the buttock his knees lean to; the other comes up a little, as it does on a real hip
    for s in('.R','.L'):
        F=D['foot'+s]; V,h=hn_sole(s); heel=P[IDX['foot'+s]]+F@h; off=float(np.linalg.norm((heel-hn_places()[s])[[0,2]])); f,kn,t,h_=y(own(s,'foot')),y(own(s,'upperleg02','lowerleg01')),y(own(s,'upperleg01','pelvis')),y(own(s,'wrist','meta','finger')); hand=float(np.linalg.norm((P[IDX['wrist'+s]]-hn_wrists()[s])[[0,2]])); push=mv=='hnforce' and s=='.R'
        m=big==IDX['foot'+s]; l=(RESTB[m]-HEADS[IDX['foot'+s]])@hn_y(17.5 if s=='.R' else -17.5); flat_=[float(X[m][q][:,1].min()-FL) for q in(l<0,(l>8)&(l<16))]; k[s]=[round(v,1) for v in(off,f,kn,t,h_,hand)]; w+=['heel moved']*bool(not free and off>.3)+['foot']*bool(not -.2<=f<=(3.5 if free else .3))+['knee in the mat']*bool(kn<1.)+['knee on the mat']*bool(mv!='hnforce' and kn<2.)+['off his seat']*bool(t>(.6 if s==low_ else 3.2))+['hand']*bool(not push and not -.2<=h_<=.3)+['hand moved']*bool(not push and hand>(22. if mv in('hnslump','hnforce') else .3))+['foot not on the mat']*bool(not free and max(flat_)>.4)      # its heel and its ball
    a,b=X[own('.R','upperleg02','lowerleg','foot')],X[own('.L','upperleg02','lowerleg','foot')]; gap=min(float(np.linalg.norm(b-q,axis=1).min()) for q in a[::4]); w+=['leg in leg']*bool(gap<1.5); r=dict(legs_apart=round(gap,1))
    if mv=='hnforce' and u>=.5: q=X[own('.R','upperleg','lowerleg')]; g=min(float(v[1]-c[:,1].max()) for v in X[own('.R','wrist','meta','finger')] for c in[q[np.hypot(q[:,0]-v[0],q[:,2]-v[2])<1.3]] if len(c)); r['palm on his knee']=round(g,1); w+=['palm']*bool(not -1.2<=g<=.4)
    bad+=len(w); print('LOG',mv,round(float(u),2),'heel moved; foot, knee, thigh, hand above the mat; hand moved',k,r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('hnover',9),('hnback',5),('hnfall',5),('hnsit',9),('hnslump',3),('hnforce',7),*((f'hng{i}',3) for i in range(5))):
    for u in np.linspace(0,1,n): hip_check(mv,u)
def arms_check(mv,u,_at={}):      # arm circles: both feet lie flat and never move, his hands and forearms pass clear of his thighs and hips, and his arms of his head
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); far=lambda a,b:round(min(float(np.linalg.norm(X[b]-p,axis=1).min()) for p in X[a][::2]),1); w=[]; r={}
    for s in('.R','.L'):
        f=float(X[own(s,'foot','toe')][:,1].min()-FL); q=_at.setdefault(s,P[IDX['foot'+s]].copy()); r['foot'+s]=round(f,2); w+=['foot']*bool(not -1.7<=f<=.8)+['foot moved']*bool(np.abs(P[IDX['foot'+s]]-q).max()>.1)
        r['hand to thigh'+s]=far(own(s,'wrist','meta','finger'),own('','upperleg')|own('','root')); r['arm to head'+s]=far(own(s,'upperarm02','lowerarm'),own('','head')); w+=['hand in his thigh']*bool(r['hand to thigh'+s]<.6)+['arm at his head']*bool(r['arm to head'+s]<3)
    bad+=len(w); print('LOG',mv,round(float(u),2),r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('acgo',25),('acgrow',9),('acraise',9),('acpalms',3),('acshrug',5)):
    for u in np.linspace(0,1,n): arms_check(mv,u)
def lunge_check(mv,u):      # the reverse lunge: the front foot flat and never moving; the back foot on the floor until it leaves and once it has landed, on the balls of its toes, never sliding along it or through it on the way; the back knee just clear of the floor at the bottom; the hands on his chest and on each other, not in them; no leg in the other
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); y=lambda m:float(X[m][:,1].min()-FL); w=[]; v=u if mv=='rldown' else 0. if mv=='rlhands' else 1.; air=RL_AWAY<v<RL_LAND
    A_=P[IDX['foot.R']]; f=y(own('.R','foot')); b=y(own('.L','foot')); k=y(own('.L','lowerleg01','upperleg02')); q=rl_feet(v)['.L']; near=min(np.hypot(q[0]-e[0],q[1]-e[1]) for e in(rl_feet(0.)['.L'],rl_feet(1.)['.L'])); a,c=X[own('.R','lowerleg','foot')],X[own('.L','lowerleg','foot')]; gap=min(float(np.linalg.norm(c-z,axis=1).min()) for z in a[::4])
    w+=['front foot']*bool(not -.6<=f<=.3)+['front foot moved']*bool(np.linalg.norm(A_-LUNGE0)>.3)+['back foot']*bool(not -.6<=b<=(RL_LIFT+3 if air else .6))+['back foot slides']*bool(near>.6 and b<min(1.,.25*near))+['back knee']*bool(k<2 or mv!='rlcave' and v==1 and k>5)+['leg in leg']*bool(gap<.3)
    body_=np.isin(big,[i for n,i in IDX.items() if n.startswith(('root','pelvis','spine','upperleg','breast','neck','head'))]); hr,hl=ends_of('.R'),ends_of('.L'); r={}
    for n,h,on in(('right hand',hr,body_),('left hand',hl,body_|hr)):
        T=BVHTree.FromPolygons([tuple(x) for x in X],[z for z in quadsB.tolist() if on[z].all()]); g=[]
        for x in X[h]: c_,m,_,d=T.find_nearest(Vector(x)); g.append(d*np.sign((x-np.array(c_))@np.array(m) or 1.))
        g=float(np.min(g)); r[n]=round(g,2); w+=[n]*bool(g<-.6 or (mv!='rlhands' or u==1) and g>.8)
    bad+=len(w); print('LOG',mv,round(float(u),2),'front foot, back foot, back knee above the floor, shin from shin',[round(z,1) for z in(f,b,k,gap)],r,'OFF: '+', '.join(w) if w else '')
LUNGE0=pose('rldown',0.)[1][IDX['foot.R']]
for mv,n in(('rldown',21),('rlturn',5),('rlhands',9),('rlcave',7)):
    for u in np.linspace(0,1,n): lunge_check(mv,u)
def cross_check(mv,u,_at={}):      # the cross-body stretch: the hand that holds touches the outside of the elbow with its palm and every fingertip, and isn't in it; that forearm is clear of the other arm; the arm that is across lies on the chest no deeper than flesh gives, and is clear of his neck and chin; its hand touches nothing, and neither hand goes through him on its way up; both feet lie flat and never move
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if m[q].all()]); w=[]; r={}; A_=T(own('.R','upperarm','lowerarm')); gap=lambda a,t:round(float(xb_near(t,X[a]).min()),1)
    if mv!='xbraise':
        r['forearm to arm']=gap(own('.L','lowerarm'),A_); r['hand in it']=gap(own('.L','wrist','meta','finger'),A_); w+=['forearm in the arm']*bool(r['forearm to arm']<.3)+['hand in the arm']*bool(r['hand in it']<-.6)
        if mv not in('xbtake','xbinto') or u==1: r['fingers']=[gap(own('.L','finger1-2','finger1-3'),A_)]+[gap(v[2],A_) for v in xb_seg('.L').values()]; r['palm']=gap(own('.L','meta'),A_); w+=['a finger off the elbow']*bool(max(r['fingers'])>.5)+['palm off the elbow']*bool(r['palm']>.5)
    body=T(np.isin(big,[i for n,i in IDX.items() if n in('spine01','spine02','spine03','neck01','neck02','neck03','head','clavicle.L','shoulder01.L')])); head=T(np.isin(big,[i for n,i in IDX.items() if n.startswith(('neck','head','jaw'))])); fore=own('.R','lowerarm','wrist','meta','finger')
    def inside(a):      # how deep the arm is in his chest; where the chest's own piece of skin ends, at the shoulder, the nearest of it says nothing
        m=np.isin(big,[i for n,i in IDX.items() if n in('spine01','spine02','spine03','neck01','neck02','neck03','head','clavicle.L','shoulder01.L')]); F=[q for q in quadsB.tolist() if m[q].all()]; rim=set(v for q in quadsB.tolist() if m[q].any() and not m[q].all() for v in q); t=BVHTree.FromPolygons([tuple(x) for x in X],F); g=[0.]
        for y in X[a]:
            c,n,i,d=t.find_nearest(Vector(y)); h=(y-np.array(c))@np.array(n)
            if h<-.7*d and not rim&set(F[i]): g.append(-d)
        return round(float(min(g)),1)
    trunk=T(~(own('.R','upperarm','lowerarm','wrist','meta','finger')|own('.L','upperarm','lowerarm','wrist','meta','finger')))
    if mv in('xbraise','xbtake','xbinto'): c={'xbraise':('.R',),'xbtake':('.L',)}.get(mv,('.R','.L')); r['moving hand to body']=min(gap(own(q,'wrist','meta','finger'),trunk) for q in c); r['its forearm']=min(gap(own(q,'lowerarm'),trunk) for q in c); w+=['a moving hand in him']*bool(min(r['moving hand to body'],r['its forearm'])<-.3)      # all the way from his thigh to the hold
    if mv not in('xbraise','xbinto') or u==1: r['upper arm in the chest']=inside(own('.R','upperarm02')); r['forearm to body']=gap(fore,body); w+=['arm in the chest']*bool(r['upper arm in the chest']<-3.5)+['forearm in him']*bool(r['forearm to body']<.3)
    r['arm to neck and chin']=round(min(float(np.linalg.norm(X[np.isin(big,[i for n,i in IDX.items() if n.startswith(('neck02','neck03','head','jaw'))])]-p,axis=1).min()) for p in X[own('.R','upperarm02','lowerarm','wrist','meta','finger')][::2]),1); w+=['arm at his neck or chin']*bool(r['arm to neck and chin']<2)
    for s in('.R','.L'):
        f=float(X[own(s,'foot','toe')][:,1].min()-FL); q=_at.setdefault(s,P[IDX['foot'+s]].copy()); r['foot'+s]=round(f,2); w+=['foot']*bool(not -1.7<=f<=.8)+['foot moved']*bool(np.abs(P[IDX['foot'+s]]-q).max()>.1)
    bad+=len(w); print('LOG',mv,round(float(u),2),r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('xbraise',17),('xbtake',21),('xbinto',21),('xbpull',5),('xbhold',3),('xbroll',5),('xbshrug',5)):
    for u in np.linspace(0,1,n): cross_check(mv,u)
def tcs_check(mv,u,_at={}):      # the overhead triceps stretch: the hand on his back lies on it, not in it; the other hand is round the arm with its palm and every finger, and not in it; its forearm is clear of his head; the stretched arm is beside his head, not in it; no hand goes through him on its way; both feet flat and still
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:tcs_bones(big,*b,s=s); F=quadsB.tolist(); T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[q for q in F if m[q].all()]); w=[]; r={}; gap=lambda a,t:(lambda g:round(float(g[np.abs(g)<8].min(initial=8.)),1))(xb_near(t,X[a])); on=lambda a,t:[round(float(np.sort(xb_near(t,X[v]))[:3].mean()),1) for v in a]
    head=T(own('','neck','head','jaw')); back=T(own('','spine','neck','clavicle','shoulder01','pelvis','root')); trunk=T(~(own('.R','upperarm','lowerarm','wrist','meta','finger')|own('.L','upperarm','lowerarm','wrist','meta','finger')))
    laid=mv in('tcstake','tcspull','tcshold','tcsribs','tcsshrug') or mv in('tcsfold','tcsinto') and u==1; held=mv in('tcspull','tcshold','tcsribs','tcsshrug') or mv in('tcstake','tcsinto') and u==1
    for s in('.R','.L'):
        r['hand'+s]=min(gap(own(s,'wrist','meta','finger'),head),gap(own(s,'wrist','meta','finger'),back)); r['forearm'+s]=min(gap(own(s,'lowerarm'),head),gap(own(s,'lowerarm'),back)); w+=['a hand in him']*bool(r['hand'+s]<-.8)+['a forearm in him']*bool(r['forearm'+s]<-.3)
    up=own('.R','upperarm')&(((X-P[IDX['upperarm01.R']])@unit(P[IDX['lowerarm01.R']]-P[IDX['upperarm01.R']]))>14); r['upper arm to head']=gap(up,T(own('','head','jaw'))); w+=['upper arm in his head']*bool(r['upper arm to head']<-.6)
    if laid: r['on his back']=on([v[2] for v in xb_seg('.R').values()],back); w+=['a finger off his back']*bool(max(r['on his back'])>(1.2 if mv=='tcsshrug' else .8))
    if held: A_=T(own('.R','upperarm','lowerarm')); r['round the arm']=on([own('.L','finger1-2','finger1-3'),own('.L','meta'),*[v[2] for v in xb_seg('.L').values()]],A_); r['in the arm']=gap(own('.L','wrist','meta','finger'),A_); w+=['a finger off the arm']*bool(max(r['round the arm'])>(1.2 if mv=='tcsshrug' else .8))+['hand in the arm']*bool(r['in the arm']<-.9)+['forearm in the arm']*bool(gap(own('.L','lowerarm'),A_)<-.3)
    for s in('.R','.L'):
        f=float(X[own(s,'foot','toe')][:,1].min()-FL); q=_at.setdefault(s,P[IDX['foot'+s]].copy()); w+=['foot']*bool(not -1.7<=f<=.8)+['foot moved']*bool(np.abs(P[IDX['foot'+s]]-q).max()>.1)
    bad+=len(w); print('LOG',mv,round(float(u),2),r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('tcsstand',2),('tcsraise',13),('tcsfold',13),('tcstake',21),('tcspull',5),('tcshold',5),('tcsribs',4),('tcsshrug',5),('tcsinto',31)):
    for u in np.linspace(0,1,n): tcs_check(mv,u)
def wall_check(mv,u):      # the wall calf stretch: the front foot flat and never moving; the back foot flat, heel and ball, except while it steps; both palms and every finger flat on the wall, never in it, never moving; nothing else of him near it
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; q={}; wall=pr[0][1]
    for s in('.R','.L'):      # the heel and the ball of each foot, off the floor
        m=own(s,'foot'); r=RESTB[:,0]-RESTB[m][:,0].min(); q[s]=[round(float(X[m&k][:,1].min()-FL),2) for k in(r<6,r>14)]
    step=mv=='wcstep' and 0<u<1; w+=['front foot']*bool(max(map(abs,q['.L']))>.3)+['front foot moved']*bool(np.linalg.norm(P[IDX['foot.L']]-CALF0[IDX['foot.L']])>.05)+['back foot']*bool(min(q['.R'])<-.3 or not step and max(q['.R'])>.3)
    h={s:wall-X[ends_of(s)][:,0] for s in('.R','.L')}; near={s:(round(float(d.min()),2),round(float((d<1.2).mean()),2)) for s,d in h.items()}      # the nearest any of it comes, and how much of the hand rests there
    if mv!='wchands' or u==1: w+=['hand '+s for s,(a,b) in near.items() if not(-.7<=a<=.2 and b>.12)]+['hand moved']*bool(max(np.linalg.norm(P[IDX['wrist'+s]]-CALF0[IDX['wrist'+s]]) for s in('.R','.L'))>.1)
    else: w+=['hand in the wall']*bool(min(a for a,b in near.values())<-.7)
    rest=float(wall-X[~HANDS&~np.isin(big,[i for n,i in IDX.items() if n.startswith('lowerarm')])][:,0].max()); w+=['too near the wall']*bool(rest<8)
    legs=lambda s:own(s,'upperleg02','lowerleg','foot'); T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[z for z in quadsB.tolist() if m[z].all()]); path={}      # and the whole way there, not only the two ends: the stepping leg clear of the other and its foot never dragged; the rising hands and forearms clear of him
    def gap(m,t): return min(d*np.sign((x-np.array(c))@np.array(n) or 1.) for x in X[m] for c,n,_,d in[t.find_nearest(Vector(x))])
    if mv=='wcstep':
        path['leg from leg']=round(float(gap(own('.R','lowerleg','foot'),T(legs('.L')))),1); x=P[IDX['foot.R']][0]; drag=min(abs(x-WC_FRONT),abs(x)) if min(q['.R'])<.15 and max(q['.R'])<1 else 0; w+=['leg in the other']*bool(path['leg from leg']<1.5)+['foot dragged']*bool(drag>.6)
    if mv=='wchands':
        trunk=T(~np.isin(big,[i for n,i in IDX.items() if n.startswith(('clavicle','shoulder','upperarm','lowerarm','wrist','meta','finger'))])); path['hands and forearms from him']=[round(float(gap(own(s,'lowerarm','wrist','meta','finger'),trunk)),1) for s in('.R','.L')]; w+=['a hand in him']*bool(min(path['hands and forearms from him'])<.3)
    bad+=len(w)
    print('LOG',mv,round(float(u),2),path,'heel and ball off the floor, back foot, front foot',q['.R'],q['.L'],'hands from the wall, and how much rests on it',near,'the rest of him, but his forearms, from the wall',round(rest,1),'head',round(float(wall-X[big==IDX['head']][:,0].max()),1),'OFF: '+', '.join(w) if w else '')
CALF0=pose('wclean',1.)[1]
for mv,n in(('wchands',9),('wcstep',21),('wclean',11),('wchold',3),('wcbob',5)):
    for u in np.linspace(0,1,n): wall_check(mv,u)
def lying_check(mv,u,_at={}):      # the lying hamstring stretch: his head, his back, his seat and the other leg rest on the mat and never move; nothing is under it; both palms and every fingertip touch the thigh they hold (the near hand's may touch the other hand's fingers instead) and don't sink in; and on the way there neither hand nor forearm goes through him, the mat or the other hand, and the leg that comes up stays clear of the other
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; r={}; HB=('wrist','meta','finger'); trunk=np.isin(big,[i for n,i in IDX.items() if n.startswith(('spine','root','pelvis','breast'))]); low_=lambda m:round(float(X[m][:,1].min()-FL),2)
    def near(a,*parts):      # how near points come to him, cm, less than 0: in him. Where a piece of skin has been cut from the rest, its edge says nothing
        m=np.any(parts,0); t=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if m[q].all()]); g=xb_near(t,X[a]); return g[g>-7]      # deeper than any flesh is the far side of a cut edge
    r['on the mat: head, back, seat, heel']=on=[low_(big==IDX['head']),low_(np.isin(big,[IDX[b] for b in BACK])),low_(np.isin(big,[IDX[b] for b in SEATED])),low_(own('.L','foot'))]; w+=['not on the mat']*bool(max(on)>.4)+['under it']*bool(low_(np.ones(len(X),bool))<-.8)
    q=P[[IDX[b] for b in('head','spine01','root','upperleg01.R','upperleg01.L','lowerleg01.L','foot.L')]]; w+=['his body moved']*bool(np.abs(q-_at.setdefault('body',q)).max()>.02)
    held=mv in('lhlong','lhhold','lhbob') or mv=='lhup' and u==1 or mv=='lhinto' and u>=.6; TH=own('.R','upperleg','lowerleg')|own('.R','pelvis')
    if held:
        for s,n in(('.L','far'),('.R','near')):
            on=[TH]+[own('.L',*HB)]*(s=='.R'); g=[round(float(np.sort(near(own(s,'meta'),TH))[0]),2)]+[round(float(near(v[2],*on).min()),2) for v in xb_seg(s).values()]+[round(float(near(own(s,'finger1-2','finger1-3'),*on).min()),2)]; r[n+' hand: palm, fingertips, thumb']=g; w+=[n+' hand off the thigh']*bool(max(g[:5])>.4 or g[5]>1.5)+[n+' hand in the thigh']*bool(g[0]<-1.4 or min(g[1:])<-.9)
        t=P[IDX['lowerleg01.R']]; w+=['thigh moved']*bool(np.abs(t-_at.setdefault('knee',t)).max()>.02)
    r['hand in hand']=round(float(near(own('.R',*HB),own('.L',*HB)).min()),2); w+=['one hand in the other']*bool(r['hand in hand']<-1.)
    if mv in('lhup','lhinto') and not held:
        r['hands and forearms from him']=g=[round(float(min(near(own(s,*HB,'lowerarm'),trunk).min(),near(own(s,*HB,'lowerarm'),own('.R','upperleg','lowerleg','foot')).min(),near(own(s,*HB,'lowerarm'),own('.L','upperleg','lowerleg','foot')).min())),2) for s in('.R','.L')]; w+=['a hand in him']*bool(min(g)<-1.4)      # as a palm settles into the flesh when it takes hold
    r['leg from leg']=round(float(near(own('.R','lowerleg','foot'),own('.L','lowerleg','foot','upperleg02')).min()),1); r['that foot off the mat']=low_(own('.R','foot')); r['hands off the mat']=[low_(own(s,*HB)) for s in('.R','.L')]; r['elbows']=[low_(own(s,'upperarm','lowerarm')) for s in('.R','.L')]; w+=['arm in the mat']*bool(min(r['elbows'])<-1.); w+=['leg in leg']*bool(r['leg from leg']<.3)+['foot in the mat']*bool(r['that foot off the mat']<-.6)+['hand in the mat']*bool(min(r['hands off the mat'])<-.7)+['foot floats']*bool(mv=='lhslide' and abs(r['that foot off the mat'])>.6)
    bad+=len(w); print('LOG',mv,round(float(u),3),r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('lhslide',9),('lhup',25),('lhlong',7),('lhhold',3),('lhbob',5),('lhinto',7),('lhrest',3)):
    for u in np.linspace(0,1,n): lying_check(mv,u)
def pigeon_check(mv,u,_at={}):      # pigeon pose: the front knee and foot, the back knee and foot, and each hand that is down lie on the mat, none of them in it; a hand, a foot or a knee on its way goes through neither him nor the mat; the two legs keep out of each other, his belly out of the front leg, his head off the mat; what is down stays where it is
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); own=lambda *b:np.isin(pg_big,[i for n,i in IDX.items() if n.startswith(b)]); side=lambda s:np.isin(pg_big,[i for n,i in IDX.items() if n.endswith(s)]); T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if m[q].all()]); gap=lambda a,t:round(float(min(v if v>-9 else 9. for v in xb_near(t,X[a]))),1); w=[]; Y=skin(D,P); low=lambda m:round(float(Y[m][:,1].min()-FL),2)
    hand=lambda s:own('wrist','meta','finger')&side(s); Z=su_fingers(D,P,Y); tips=lambda s:round(float(Z[hand(s)][:,1].min()-FL),2); arms=own('upperarm','lowerarm','wrist','meta','finger','shoulder01','clavicle'); legs={s:own('upperleg','lowerleg','foot')&side(s) for s in('.R','.L')}; shin={s:own('lowerleg','foot')&side(s) for s in legs}; body=T(~arms); t=PG_T*u if mv=='pgin' else 99.; r={}
    for s in('.R','.L'):
        h=hand(s); y=round(float(X[h][:,1].min()-FL),2); away={'pgin':(PG_OFF[0]<t<4.9) if s=='.R' else (PG_OFF[1]<t<7.),'pgwalk':True,'pgtip':s=='.R','pgpad':s=='.R'}.get(mv,False); r['hand'+s]=[y,gap(h,body),tips(s)]; w+=['hand off the mat']*bool(not away and y>.5)+['hand in the mat']*bool(tips(s)<-.8)+['hand in him']*bool(r['hand'+s][1]<-.4)
        r['forearm'+s]=gap(own('lowerarm')&side(s),body); w+=['forearm in him']*bool(r['forearm'+s]<-.4)
        if away: _at.pop((mv,s),None)
        else: q=_at.setdefault((mv,s),P[IDX['wrist'+s]].copy()); w+=['hand slides']*bool(np.linalg.norm(P[IDX['wrist'+s]]-q)>.35)
        r['knee'+s],r['foot'+s]=low(PG_KN[s]),low(PG_FT[s]); w+=['knee in the mat']*bool(r['knee'+s]<-.9)+['foot in the mat']*bool(r['foot'+s]<-.9)+['foot off the mat']*bool(r['foot'+s]>(2.6 if mv=='pgin' and t<9 else .3))
    if t>3: w+=['front knee off the mat']*bool(r['knee.R']>.3)
    if t>9.2: w+=['back knee off the mat']*bool(r['knee.L']>(4.5 if t<11 or mv in('pgtip','pgpad') else 1.6))
    r['legs']=gap(shin['.L'],T(legs['.R'])); w+=['the legs are in each other']*bool(r['legs']<-.3); r['belly to front leg']=gap(own('spine')&~arms,T(shin['.R'])); w+=['belly in the front leg']*bool(r['belly to front leg']<-1.2); r['head']=low(own('head')); w+=['head on the mat']*bool(r['head']<9)
    bad+=len(w); print('LOG',mv,round(float(u),2),r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('pgin',40),('pghold',3),('pgrest',3),('pgwalk',21),('pgtip',5),('pgpad',21)):
    for u in np.linspace(0,1,n): pigeon_check(mv,u)
def cr_check(mv,u):      # the chest-supported row: chest and belly pressed on the pad, a little and no more, unless the chest is thrown up off it; his head above its top edge; nothing of him in the seat, the frame or the pad's sides; the balls of his feet on the floor; hands shut on the dumbbells, which touch nothing else
    global bad; D,P,pr=pose(mv,u); X0=_cr_df(D,P); X=deform(D,P); big=np.argmax(WB,1); own=lambda *k:np.isin(big,[i for n,i in IDX.items() if n.startswith(k)]); U_,n=cr_dir(); o=np.array([0,FL+IP_H,0.]); q=X-o; s,d=q@U_,q@n; z=np.abs(X[:,2]); w=[]
    on=(z<IP_W-2.5)&(s>IP_BACK[0]+1)&(s<IP_BACK[1]-1); chest,belly=(float(d[m&on].min()) for m in(CR_CHEST,CR_BELLY)); raw=float(((X0-o)@n)[on&own('spine','root','pelvis')].min()); head=float(((X[own('head')]-o)@U_).min()-IP_BACK[1]); lift=mv=='crheave' and u>.15
    w+=['chest off the pad']*bool(not lift and not -1.7<=chest<=.3)+['belly off the pad']*bool(not lift and not -1.7<=belly<=.3)+['pressed too deep']*bool(raw<-3.2)+['no gap to see']*bool(mv=='crheave' and u==1 and chest<5)+['head not clear']*bool(not lift and head<(.4 if mv=='ytshrug' else 1.5))
    def box(p,lo,hi): p=p-[0,FL,0]; return float(np.minimum(p-np.array(lo),np.array(hi)-p).min(1).max())      # how deep in a box the deepest point is
    legs=X[own('upperleg','lowerleg','foot','pelvis','root')]; arms=X[own('upperarm','lowerarm','wrist','meta','finger')]; a=arms-o; edge=lambda y:float(np.minimum(np.minimum(-(y@n),y@n+IP_T),np.minimum(IP_W-np.abs(y[:,2]),np.minimum(y@U_-IP_BACK[0],IP_BACK[1]-y@U_))).max())
    k={'legs in the seat':box(legs,(-IP_SEAT[1],IP_H-IP_T,-IP_W),(-IP_SEAT[0],IP_H,IP_W)),'legs in the foot bar':box(legs,(-27.4,0,-19),(-20.6,5.4,19)),'legs in the post':box(legs,(-9.5,8,-3),(-3,IP_H,3)),'arms in the pad':edge(a),'legs in the pad\'s side':edge((X[own('upperleg','lowerleg')&(d<-1.8)]-o)) if (own('upperleg','lowerleg')&(d<-1.8)).any() else -9.}; w+=[m for m,v in k.items() if v>.4]
    foot=[float(X[own('foot'+e)][:,1].min()-FL) for e in('.R','.L')]; w+=['foot']*bool(min(foot)<-1.2 or max(foot)>.5); r=[]; f0,f1=ip_strut(CR_DEG); turn=np.array([-1.,1,-1.])
    for e,db in zip(('.R','.L'),pr):
        rd,ln,hh=db[4:] if len(db)>4 else(DB,L_DB,6.4); g=db_depth(X,db[1],db[2],np.array(db[3],float),rd,ln,hh); h=ends_of(e); t=np.linspace(-ln/2,ln/2,14)[:,None]*np.array(db[2])+db[1]; v=(t-f0*turn)@unit((f1-f0)*turn); near=[float(np.linalg.norm(x-(f0*turn+unit((f1-f0)*turn)*min(max(y,0),IP_STRUT)))) for x,y in zip(t,v)]; r+=[float(g[h].min()),float(g[~h].min()),min(near)-rd-6.6,-edge(t-o)-rd,float(t[:,1].min()-FL-rd)]
        w+=['grip']*bool(not -1.3<=r[-5]<=.1)+['dumbbell in him']*bool(r[-4]<.5)+['dumbbell at the strut']*bool(r[-3]<0)+['dumbbell at the pad']*bool(r[-2]<.5)+['dumbbell at the floor']*bool(r[-1]<9)
    gap=min(np.linalg.norm(pr[0][1]+x*np.array(pr[0][2])-pr[1][1]-y*np.array(pr[1][2])) for x in np.linspace(-ln/2,ln/2,9) for y in np.linspace(-ln/2,ln/2,9))-2*rd; w+=['dumbbells meet']*bool(gap<2)
    bad+=len(w); print('LOG',mv,round(float(u),2),'chest',round(chest,1),'belly',round(belly,1),'before pressing',round(raw,1),'head over the edge',round(head,1),{m:round(v,1) for m,v in k.items()},'feet',np.round(foot,1).tolist(),'hand, him, strut, pad, floor to each dumbbell',np.round(r,1).tolist(),'between them',round(float(gap),1),'OFF: '+', '.join(w) if w else '')
for mv,n in(('crrow',13),('crheave',13)):
    for u in np.linspace(0,1,n): cr_check(mv,u)
def plank_check(mv,u,_at={}):      # the kneeling side plank: the lower knee and foot lie on the mat all the way, and the elbow, forearm and hand that bear him, none of them in it; once he is propped up they stay where they are; in the hold his hip and waist are clear of the mat, before it his hip lies on it; the top leg lies on the lower one and neither is in the other; the top hand touches him and is not in him; his head is out of the arm it lies on
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); Y=skin(D,P); own=lambda *b:np.isin(pg_big,[i for n,i in IDX.items() if n.startswith(b)]); side=lambda s:np.isin(pg_big,[i for n,i in IDX.items() if n.endswith(s)]); T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if m[q].all()]); gap=lambda a,t:round(float(min(v if v>-9 else 9. for v in xb_near(t,X[a]))),1); low=lambda m:round(float(Y[m][:,1].min()-FL),2); w=[]; r={}
    legs={s:own('upperleg','lowerleg','foot')&side(s) for s in('.R','.L')}; arm={s:own('shoulder01','upperarm','lowerarm','wrist','meta','finger')&side(s) for s in legs}; held=mv in('kphold','kproll') or (mv,u)==('kplift',1); down=mv in('kplie','kpprop','kphand')
    for n,m,lo,hi in(('lower knee',PG_KN['.L'],-1.2,.4),('lower foot',PG_FT['.L'],-1.2,.4),('elbow',own('lowerarm')&side('.L'),-1.4,.4),('hand',own('wrist','meta','finger')&side('.L'),-.9,.4)): r[n]=low(m); w+=[n+' in the mat']*bool(r[n]<lo)+[n+' off the mat']*bool(r[n]>hi)
    r['hip']=low(KP_SEAT); r['trunk']=low(own('spine','root')); w+=['hip not clear of the mat']*bool(held and min(r['hip'],r['trunk'])<4)+['hip not on the mat']*bool(down and not -2.6<r['hip']<.4)+['trunk in the mat']*bool(r['trunk']<-2.2)
    r['legs']=gap(own('lowerleg','foot')&side('.R'),T(legs['.L'])); w+=['the legs are in each other']*bool(r['legs']<(-1.4 if mv=='kproll' else -1.1))+['the top leg is not on the lower one']*bool(mv!='kplie' and mv!='kpin' and r['legs']>1.2); h=own('wrist','meta','finger')&side('.R'); r['top hand']=gap(h,T(~arm['.R']&~arm['.L'])); w+=['top hand in him']*bool(r['top hand']<-.7)+['top hand not on him']*bool((held or mv in('kplie','kpprop')) and r['top hand']>.4); r['top forearm']=gap(own('lowerarm')&side('.R'),T(~arm['.R'])); w+=['top forearm in him']*bool(r['top forearm']<-.4)
    r['head']=gap(own('head'),T(arm['.L'])); w+=['his head is in his arm']*bool(r['head']<-.8)+['nothing under his head']*bool((mv,u)==('kpprop',0) and r['head']>1.)
    if mv not in('kplie','kpprop','kpin'): q=np.stack([P[IDX[b]] for b in('lowerarm01.L','wrist.L','lowerleg01.L','foot.L')]); q0=_at.setdefault('q',q); s_=np.linalg.norm(q-q0,axis=1); r['slid']=s_.round(1).tolist(); w+=['what he stands on slides']*bool(np.linalg.norm((q-q0)[:2],axis=1).max()>.2 or np.linalg.norm((q-q0)[2:],axis=1).max()>2)
    bad+=len(w); print('LOG',mv,round(float(u),2),r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('kplie',3),('kpprop',15),('kphand',9),('kplift',9),('kphold',3),('kproll',9),('kpin',19)):
    for u in np.linspace(0,1,n): plank_check(mv,u)
for mv,n in(('yty',17),('ytt',17),('ytw',17),('ytshrug',9),('ytset',13)):      # the Y-T-W raises lie on the same bench: the same checks, with the smaller dumbbells
    for u in np.linspace(0,1,n): cr_check(mv,u)
def hc_check(mv,u,_at={}):      # the incline hammer curl: seat, back and head on the pads and nothing of him in them, arms and dumbbells least of all; feet flat; hands shut on the dumbbells, which touch nothing else; the forearm rests against the upper arm and isn't in it
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); b,n=ip_dir(pr[-1][1]); q=X-ip_crease(); s,d=q@b,q@n; own=lambda *k:np.isin(big,[i for m,i in IDX.items() if m.startswith(k)]); w=[]; on=(np.abs(X[:,2])<IP_W)&(s>IP_BACK[0])&(s<IP_BACK[1]); low_=lambda m:float(X[m][:,1].min()-FL)
    def sunk(p): q=p-ip_crease(); k=lambda t,lo,hi:np.minimum(t-lo,hi-t); z=IP_W-np.abs(p[:,2]); return float(max(np.minimum(np.minimum(k(q@n,-IP_T,0),z),k(q@b,*IP_BACK)).max(),np.minimum(np.minimum(k(q[:,1],-IP_T,0),z),k(q[:,0],*IP_SEAT)).max()))
    k=dict(seat=float(q[own('root','pelvis','upperleg01')&(np.abs(X[:,2])<IP_W)&(q[:,0]>3)&(q[:,0]<IP_SEAT[1])][:,1].min()),back=float(d[on&own('spine','root')].min()),head=float(d[on&own('head')].min()),arms=sunk(X[own('upperarm','lowerarm','wrist','meta','finger')]),feet=[low_(own('foot'+z,'toes'+z)) for z in('.R','.L')]); lies=mv in('hccurl','hcother','hcpress') or (mv=='hcsit' and u==1) or (mv=='hcheave' and u==0)
    w+=['seat']*bool(not -1.7<=k['seat']<=1.)+[m for m in('back','head') if k[m]<-1.7 or lies and k[m]>(1. if m=='back' else 4.)]+['arm in the pad']*bool(k['arms']>.3)+['foot in the floor']*bool(min(k['feet'])<-1.7)+['foot off the floor']*bool(max(k['feet'])>.8); r=[]
    for z,db in zip(('.R','.L'),pr): g=db_depth(X,db[1],db[2],np.array(db[3],float),DB); h=ends_of(z); t=np.linspace(-13,13,14)[:,None]*np.array(db[2])+db[1]; r+=[float(g[h].min()),float(g[~h].min())]; w+=['grip']*bool(not -1.3<=r[-2]<=.1)+['dumbbell in him']*bool(r[-1]<0)+['dumbbell in the pad']*bool(sunk(t)>-DB)
    if mv in('hccurl','hcother'): q_=[np.r_[P[IDX[m+z]],D['upperarm01'+z][:,0]*30] for z in('.R','.L') for m in('upperarm01','lowerarm01')]; q0=_at.setdefault('hc',q_); k['upper arms moved']=float(np.abs(np.array(q_)-q0).max()); w+=['upper arms move']*bool(k['upper arms moved']>.05)
    bad+=len(w); print('LOG',mv,round(float(u),2),{m:np.round(v,1).tolist() for m,v in k.items()},'hand to dumbbell, him to dumbbell',np.round(r,1).tolist(),'OFF: '+', '.join(w) if w else '')
for mv,n in(('hccurl',17),('hcother',9),('hcsit',13),('hcpress',3),('hcheave',13)):
    for u in np.linspace(0,1,n): hc_check(mv,u)
def tr_check(mv,u,_at={}):      # the floor triceps extension: head, back, hips and feet down; hands shut on the dumbbells, which touch nothing else, his head and the floor least of all, and stand on the floor until they are lifted; in a rep the upper arms don't move at all, and are off the floor
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda *b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b)]); y=lambda *b:float(X[own(*b)][:,1].min()-FL); w=[]; air=mv in('trext','trback','trdrift','trup'); lies=mv!='trsit' or u==1
    k=dict(hips=y('root','pelvis','spine05','upperleg01'),feet=y('foot'),**(dict(head=y('head'),back=y('spine03','spine02','spine01')) if lies else {})); w+=[n for n,v in k.items() if not -1.7<=v<=.8]; k['arms']=y('upperarm','lowerarm'); w+=['arm in the floor']*bool(k['arms']<-1)+['upper arms on the floor']*bool(mv in('trext','trback') and k['arms']<3); r=[]
    for s,db in zip(('.R','.L'),pr):
        rd,ln,hh=db[4:]; g=db_depth(X,db[1],db[2],np.array(db[3],float),rd,ln,hh); h=ends_of(s); ax=np.array(db[2]); lo=float(db[1][1]-abs(ax[1])*ln/2-np.sqrt(1-ax[1]**2)*rd*1.06-FL); hd=float(g[own('head','neck')].min()); r+=[float(g[h].min()),float(g[~h].min()),hd,lo]; shut=air or mv=='trlift' or mv=='trtake' and u==1
        w+=['grip']*bool(shut and not -1.3<=r[-4]<=.1)+['hand in the dumbbell']*bool(not shut and r[-4]<-1.3)+['dumbbell in him']*bool(r[-3]<(1.5 if air else 0))+['dumbbell at his head']*bool(hd<2.5)+['dumbbell at the floor']*bool(lo<(3 if air else -.05))
    ln=pr[0][5]; gap=min(np.linalg.norm(pr[0][1]+a*np.array(pr[0][2])-pr[1][1]-b*np.array(pr[1][2])) for a in np.linspace(-ln/2,ln/2,9) for b in np.linspace(-ln/2,ln/2,9))-2*pr[0][4]; w+=['dumbbells meet']*bool(gap<4)
    if mv=='trext': q=[np.r_[P[IDX[m+z]],D['upperarm01'+z][:,0]*30] for z in('.R','.L') for m in('upperarm01','lowerarm01')]; q0=_at.setdefault('q',q); k['upper arms moved']=float(np.abs(np.array(q)-q0).max()); w+=['upper arms move']*bool(k['upper arms moved']>.05)
    bad+=len(w); print('LOG',mv,round(float(u),2),{n:round(v,2) for n,v in k.items()},'hand, him, head, floor to each dumbbell',np.round(r,1).tolist(),'between them',round(float(gap),1),'OFF: '+', '.join(w) if w else '')
for mv,n in(('trext',21),('trback',7),('trdrift',13),('trup',11),('trlift',9),('trtake',7),('trsit',15)):
    for u in np.linspace(0,1,n): tr_check(mv,u)
def pul_check(mv,u,_at={}):      # the floor pullover: head, back, hips and feet down; both hands shut on the one end of the dumbbell, the rest of him clear of it, his face most of all; in a rep the weight only just reaches the floor at its very end, and the elbows never change their bend; in the mistake his lower back leaves the floor, his seat and upper back don't
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda *b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b)]); y=lambda *b:float(X[own(*b)][:,1].min()-FL); w=[]; lies=mv!='pulsit' or u==1; db=pr[0]; ax=np.array(db[2]); ends=[ends_of(s) for s in('.R','.L')]; g=db_depth(X,db[1],db[2],np.array(db[3],float),*db[4:])
    k=dict(hips=y('root','pelvis','spine05','upperleg01'),feet=y('foot'),**(dict(head=y('head'),back=y('spine02','spine01')) if lies else {})); w+=[n for n,v in k.items() if not -1.7<=v<=.8]; k['arms']=y('upperarm','lowerarm','wrist','meta','finger'); w+=['arm in the floor']*bool(k['arms']<1)
    k['hands']=[float(g[h].min()) for h in ends]; k['him']=float(g[~(ends[0]|ends[1])].min()); k['head']=float(g[own('head','neck')].min()); k['floor']=min(float(c[1]-np.sqrt(max(0.,1-ax[1]**2))*db[4]*1.06-FL) for c in(db[1]+ax*db[5]/2,db[1]-ax*db[5]/2))
    w+=['hand in the dumbbell']*bool(min(k['hands'])<(-1.5 if mv=='pulturn' else -1.35))+['grip']*bool((mv!='pulturn' or u in(0,1)) and max(k['hands'])>.1 or min(k['hands'])>.1)+['dumbbell in him']*bool(k['him']<(3 if mv in('pulrep','pulfault','pulflat') else -1.))+['dumbbell at his head']*bool(k['head']<(3 if mv!='pulsit' else 2))+['dumbbell in the floor']*bool(k['floor']<-.7)      # its edges are rounded, so the sharp corner this reckons with goes a little under
    w+=['does not reach the floor']*bool(mv in('pulrep','pulfault') and u==1 and k['floor']>.3)+['on the floor too soon']*bool(mv=='pulrep' and u<.95 and k['floor']<1)
    if mv in('pulrep','pulfault'): b=[180-float(np.degrees(np.arccos(np.clip(unit(P[IDX['upperarm01'+s]]-P[IDX['lowerarm01'+s]])@unit(P[IDX['wrist'+s]]-P[IDX['lowerarm01'+s]]),-1,1)))) for s in('.R','.L')]; k['bend']=b; w+=['the elbows change their bend']*bool(max(abs(v-PUL_BEND) for v in b)>.6)
    bad+=len(w); print('LOG',mv,round(float(u),2),{n:np.round(v,2).tolist() for n,v in k.items()},'OFF: '+', '.join(w) if w else '')
for mv,n in(('pulrep',41),('pulfault',21),('pulflat',11),('pulup',21),('pulturn',31),('pulstand',21),('pulsit',21)):
    for u in np.linspace(0,1,n): pul_check(mv,u)
def ws_check(mv,u,_at={}):      # the wall slide: the far foot flat and never moving, the near one flat but while it steps and never in the wall; the little-finger edge of each hand on the towel, wrist to tip, or its whole palm, and never in the wall; the towel on the wall and moving with his hands; nothing else of him in the wall or the towel, and no arm in his face
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda *b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b)]); end=lambda s:np.isin(big,[i for n,i in IDX.items() if n.endswith(s)]); w=[]; k={}; T=np.array(pr[0][1]); hand=own('wrist','meta','finger'); r=RESTB[:,0]
    for s in('.R','.L'): m=own('foot')&end(s); q=r-r[m].min(); k['foot'+s]=[round(float(X[m&z][:,1].min()-FL),2) for z in(q<6,q>14)]
    st=np.linalg.norm(P[IDX['foot.R']]-_at.setdefault('foot',pose('wsrep',0.)[1][IDX['foot.R']])); k['stepped']=round(float(st),1); going=mv in('wsrep','wsshrug') and 0<D['wsh'][1]<.99; w+=['far foot']*bool(max(map(abs,k['foot.L']))>.3 or np.linalg.norm(P[IDX['foot.L']]-_at.setdefault('far',pose('wsrep',0.)[1][IDX['foot.L']]))>.05)+['near foot']*bool(min(k['foot.R'])<-.3 or not going and max(k['foot.R'])>.3)
    k['toes from the wall']=round(float(WS_WALL-X[own('foot')][:,0].max()),1); w+=['toes in the wall']*bool(k['toes from the wall']<2)
    if mv=='wsstand':
        t_=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if (own('upperleg','lowerleg','root','pelvis')[q]).all()]); g=min(d*np.sign((Vector(x)-c)@n or 1.) for x in T[::3] for c,n,_,d in[t_.find_nearest(Vector(x))]); k['towel from his leg']=round(float(g),1); w+=['towel in his leg']*bool(g<.3)
    else:
        for s in('.R','.L'):
            m=hand&end(s); d=WS_WALL-X[m][:,0]; a=(X[m]-P[IDX['wrist'+s]])@(D['wrist'+s]@HAND[s]['hd']); k['hand'+s]=[round(float(d[z].min()),2) for z in(a<7,a>11)]; w+=['hand'+s]*bool(min(k['hand'+s])<.25 or (max(k['hand'+s])>.95 if mv!='wsroll' or u in(0,1) else min(k['hand'+s])>.95))
        f=T[:len(T)//2]; k['towel']=[round(float(WS_WALL-T[:,0].max()),2),round(float(f[:,1].max()-P[IDX['wrist.R']][1]),2)]; w+=['towel in the wall']*bool(k['towel'][0]<0)+['towel left behind']*bool(abs(k['towel'][1]-_at.setdefault('towel',k['towel'][1]))>.05)
        o=X[~hand]; o=o[o[:,0]>WS_WALL-6]; g=[float(f[np.argmin(((f[:,1:]-x[1:])**2).sum(1))][0]-x[0]) for x in o if f[:,1].min()<x[1]<f[:,1].max() and abs(x[2])<WS_TOWEL[0]]; k['the rest from the towel']=round(min(g),2) if g else 99.; k['and from the wall']=round(float(WS_WALL-X[~hand][:,0].max()),2); w+=['arm in the towel']*bool(k['the rest from the towel']<-.1)+['him in the wall']*bool(k['and from the wall']<.5)
        hd=X[own('head')&(X[:,0]>P[IDX['head']][0]-4)]; am=X[own('lowerarm','wrist','meta','finger')]; k['arms from his face']=round(float(min(np.linalg.norm(am-x,axis=1).min() for x in hd[::9])),1); w+=['an arm in his face']*bool(k['arms from his face']<3)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('wsrep',21),('wsflat',5),('wsroll',9),('wsshrug',9),('wsfix',9),('wsstand',2)):
    for u in np.linspace(0,1,n): ws_check(mv,u)
def cz_check(mv,u,_at={}):      # the standing calf raise: the balls and toes of both feet lie on the step, not in it, and never move; the heels hang free of its edge and of the floor; the hand on the wall lies flat on it and never moves; the other hand hangs clear of him; nothing else near the wall
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; q={}
    for s in('.R','.L'):
        m=own(s,'foot'); r=RESTB[:,0]-RESTB[m][:,0].min(); y=lambda k:X[m&k]; toes,ball=y(r>20.5),y((r>14.5)&(r<18)); top=cz_top(X[m][:,0]); on=X[m][:,0]>CZ_EDGE; q[s]=dict(toes=toes[:,1].min()-FL-CZ_H,ball=ball[:,1].min()-FL-CZ_H,sunk=float((FL+top-X[m][:,1])[on].max()),heel=y(r<4)[:,1].min()-FL-CZ_H,floor=X[m][:,1].min()-FL)
        q[s]['in the edge']=float(np.minimum(X[m][:,0]-CZ_EDGE,FL+CZ_H-CZ_ROUND-X[m][:,1]).max())      # deeper than its front face, below its top
        up=mv=='czback' and 0<u<1
        if not up: k=_at.setdefault((s,(mv,u)==('czback',0)),X[m&(r>21)&(RESTB[:,1]<RESTB[m][:,1].min()+1.)].copy()); q[s]['moved']=float(np.linalg.norm(X[m&(r>21)&(RESTB[:,1]<RESTB[m][:,1].min()+1.)]-k,axis=1).max())
        w+=[f'{n} {s}' for n,x in(('toes off or in the step',not -.35<=q[s]['toes']<=(3 if up else .4)),('ball off or in the step',not -.35<=q[s]['ball']<=(3 if up else .4)),('foot in the step',q[s]['sunk']>.4 or q[s]['in the edge']>.4),('heel by the floor',q[s]['floor']<1.5),('toes moved',q[s].get('moved',0)>.3)) if x]
    legs=[own(s,'lowerleg','foot') for s in('.R','.L')]; T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[z for z in quadsB.tolist() if m[z].all()])
    def gap(m,t): return min(d*np.sign((x-np.array(c))@np.array(n) or 1.) for x in X[m] for c,n,_,d in[t.find_nearest(Vector(x))])
    k=dict(legs=float(gap(legs[0],T(legs[1])))); w+=['legs in each other']*bool(k['legs']<1.)
    trunk=T(~np.isin(big,[i for n,i in IDX.items() if n.startswith(('clavicle','shoulder','upperarm','lowerarm','wrist','meta','finger'))])); k['hands and forearms from him']=[float(gap(own(s,'lowerarm','wrist','meta','finger'),trunk)) for s in('.R','.L')]; w+=['a hand in him']*bool(min(k['hands and forearms from him'])<.3)
    d=CZ_WALL-X[ends_of(CZ_WALLHAND)][:,0]; k['hand to the wall, and how much rests on it']=[float(d.min()),float((d<1.2).mean())]
    if mv in('czrise','czbob') or (mv,u)==('czhand',1): w+=['hand on the wall']*bool(not(-.7<=d.min()<=.2 and (d<1.2).mean()>.12)); a=_at.setdefault('hand',P[IDX['wrist'+CZ_WALLHAND]]); w+=['hand moved']*bool(np.linalg.norm(a-P[IDX['wrist'+CZ_WALLHAND]])>.05)
    else: w+=['hand in the wall']*bool(d.min()<-.7)
    k['the rest from the wall']=float(CZ_WALL-X[~HANDS&~own(CZ_WALLHAND,'lowerarm')][:,0].max()); w+=['too near the wall']*bool(k['the rest from the wall']<6)
    bad+=len(w); print('LOG',mv,round(float(u),2),{s:{n:round(float(v),2) for n,v in x.items()} for s,x in q.items()},{n:np.round(v,2).tolist() for n,v in k.items()},'OFF: '+', '.join(w) if w else '')
for mv,n in(('czrise',17),('czhand',13),('czbob',7),('czback',21)):
    for u in np.linspace(0,1,n): cz_check(mv,float(u))
def fq_check(mv,u,_at={}):      # the bent-over face pull: both feet flat and never moving; hands shut on the dumbbells, which touch nothing else, not each other, and are well clear of his legs and his face; no arm in his head or trunk; in a rep nothing but his arms and shoulders moves
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda *b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b)]); end=lambda s:np.isin(big,[i for n,i in IDX.items() if n.endswith(s)]); w=[]; k={}; r=RESTB[:,0]
    for s in('.R','.L'):
        m=own('foot')&end(s); q=r-r[m].min(); k['foot'+s]=[round(float(X[m&z][:,1].min()-FL),2) for z in(q<6,q>14)]; g=float(np.linalg.norm(P[IDX['foot'+s]]-_at.setdefault('foot'+s,P[IDX['foot'+s]].copy()))); w+=['foot'+s]*bool(max(map(abs,k['foot'+s]))>.6 or g>.05)
    for s,db in zip(('.R','.L'),pr):
        g=db_depth(X,db[1],db[2],np.array(db[3],float),*db[4:]); h=ends_of(s); legs=float(g[own('upperleg','lowerleg','foot','pelvis','root')].min()); face=float(g[own('head','neck')].min()); k['dumbbell'+s]=[round(x,1) for x in(float(g[h].min()),float(g[~h].min()),legs,face)]; w+=['grip']*bool(not -1.3<=k['dumbbell'+s][0]<=.1)+['dumbbell in him']*bool(k['dumbbell'+s][1]<.5)+['dumbbell at his legs']*bool(legs<1.5)+['dumbbell at his face']*bool(face<6)
    ln=pr[0][5]; gap=min(np.linalg.norm(pr[0][1]+a*np.array(pr[0][2])-pr[1][1]-b*np.array(pr[1][2])) for a in np.linspace(-ln/2,ln/2,9) for b in np.linspace(-ln/2,ln/2,9))-2*pr[0][4]; k['between them']=round(float(gap),1); w+=['dumbbells meet']*bool(gap<4)
    hd=X[own('head')]; am=X[own('lowerarm','wrist','meta','finger')]; k['arms from his head']=round(float(min(np.linalg.norm(am-x,axis=1).min() for x in hd[::9])),1); w+=['an arm at his head']*bool(k['arms from his head']<4); tr=X[own('spine','root','pelvis','upperleg','lowerleg')]; k['forearms from the rest']=round(float(min(np.linalg.norm(tr-x,axis=1).min() for x in am[::9])),1); w+=['a forearm at his body']*bool(k['forearms from the rest']<1.5)
    if mv!='fqhinge': q=np.r_[[P[IDX[b]] for b in('root','upperleg01.R','lowerleg01.R','spine03','spine01','head')]].ravel(); k['the rest of him moves']=round(float(np.abs(q-_at.setdefault('q',q)).max()),2); w+=['he moves']*bool(k['the rest of him moves']>.05)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('fqpull',21),('fqpast',9),('fqhinge',13)):
    for u in np.linspace(0,1,n): fq_check(mv,u)
def pk_check(mv,u,_at={}):      # the plank with shoulder taps: a hand that carries him lies flat and never moves; his toes stay on the mat, a foot that steps passes over it; the hand that taps touches nothing on its way and meets the other shoulder with its fingers; nothing else of him near the mat, but his knees while he is on them
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); X0=_pk_df(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); y=lambda m:float(X0[m][:,1].min()-FL); w=[]; r={}
    tap={'pktapa':'.L','pktapb':'.R'}.get(mv); up=tap if tap and pk_lift(u)>0 else None; steps={'pkfeet':((0,.48),(.52,1.)),'pkin':PK_LEGS,'pkon':PK_LEGS}.get(mv); kneel=mv in('pkin','pkon')
    for s,i in(('.R',0),('.L',1)):
        h,f,k=y(pk_hand(s)),y(own(s,'foot')),y(own(s,'upperleg02','lowerleg')); r[s]=[round(v,1) for v in(h,f,k)]; q=_at.setdefault(s,P[IDX['wrist'+s]].copy()); moving=steps and steps[i][0]<u<steps[i][1]; down=kneel and u<=steps[i][0]
        if s==up: w+=['the hand that taps is in the mat']*bool(h<-.7)+['the hand that taps drags']*bool(pk_lift(u)>.25 and h<.8)
        else: w+=['hand']*bool(not -1.<=h<=.1)+['a hand that stays moved']*bool(np.linalg.norm(P[IDX['wrist'+s]]-q)>.05)
        w+=['foot']*bool(f<-.3 or not moving and f>.2)+['knee']*bool(k<-1.4 or down and k>.2 or not kneel and k<8)
    r['trunk']=round(y(own('','spine','root','pelvis')),1); w+=['his trunk near the mat']*bool(r['trunk']<10); hd=X[own('','head')]; r['arm to head']=round(min(float(np.linalg.norm(hd-a,axis=1).min()) for s in('.R','.L') for a in X[own(s,'upperarm','lowerarm','wrist','meta','finger')][::3]),1); w+=['an arm in his head']*bool(r['arm to head']<.5)
    if up:
        mine=own(tap,'upperarm','lowerarm','wrist','meta','finger'); T=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if not mine[q].any()]); g=lambda m:float(xb_near(T,X[m]).min()); r['hand to him']=round(g(pk_hand(tap)),1); r['forearm']=round(g(own(tap,'lowerarm')),1); r['palm and thumb']=round(g(own(tap,'wrist','meta','finger1')),1); w+=['the hand that taps is in him']*bool(r['hand to him']<-.7)+['forearm in him']*bool(r['forearm']<.8)+['palm or thumb in him']*bool(r['palm and thumb']<.1)
        if u==1: r['fingers']=[round(g(v[2]),1) for v in xb_seg(tap).values()]; w+=['fingers not on the shoulder']*bool(sorted(r['fingers'])[2]>.4)
    bad+=len(w); print('LOG',mv,round(float(u),2),'hand, foot, knee above the mat',r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('pktapa',25),('pktapb',25),('pksag',5),('pkfeet',9),('pkin',21),('pkon',11)):
    for u in np.linspace(0,1,n): pk_check(mv,u)
def xr_check(mv,u,_at={}):      # the side-lying external rotation: hip, ribs and lower shoulder, lower arm, knee and foot rest on the mat and never move; his head rests in the cushion, which nothing else goes into; the elbow lies on the towel in every part of the rep and in the mistake, and the arm never goes into it, nor the towel into him; the hand is shut on the dumbbell, which touches nothing else; in a rep nothing moves but the forearm and the hand
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); w=[]; k={}; low=lambda m:round(pg_low(D,P,m),2)
    k['on the mat']={n:low(m) for n,m in dict(hip=KP_SEAT,ribs=pg_own('','spine01','spine02','spine03'),shoulder=pg_own('.L','shoulder','upperarm'),knee=PG_KN['.L'],foot=PG_FT['.L'],forearm=pg_own('.L','lowerarm','wrist','meta','finger')).items()}; w+=[n for n,v in k['on the mat'].items() if not -2.2<=v<=(4. if n=='ribs' else .3)]
    h,top=_XR['pil']; c=XR_PIL; m=~pg_own('','head','neck'); q=X[m]; lo=np.array([h[0]+c['x'][0],FL,h[2]+c['z'][0]]); hi=np.array([h[0]+c['x'][1],FL+top-1.6,h[2]+c['z'][1]]); r=min(c['r'],(hi-lo).min()/2*.98); o=np.clip(q,lo+r,hi-r); k['the rest of him from the cushion']=round(float((np.linalg.norm(q-o,axis=1)-r).min()),2); w+=['in the cushion']*bool(k['the rest of him from the cushion']<-.3); k['cushion under his head']=round(top-pg_low(D,P,pg_own('','head')&(RESTB[:,1]>HEADS[IDX['head']][1]+3)),2); w+=['head not in the cushion']*bool(not 1<=k['cushion under his head']<=2.2)
    if D['xr'][4]:
        V,_=xr_towel(X,P); T=V.reshape(3,2,-1,3); up=T[2,0]; dn=T[0,1]; a=X[XR_ARMS]; near=lambda S,p:S[np.argmin(((S[:,[0,2]]-p[[0,2]])**2).sum(1))]; bx=lambda p:(p[:,0]>up[:,0].min()+.5)&(p[:,0]<up[:,0].max()-.5)&(p[:,2]>up[:,2].min()+.5)&(p[:,2]<up[:,2].max()-.5); a=a[bx(a)]; g=np.array([p[1]-near(up,p)[1] for p in a]) if len(a) else np.array([99.]); b=X[XR_BODY&(X[:,1]>FL+20)]; b=b[bx(b)]; t=np.array([near(dn,p)[1]-p[1] for p in b if p[1]>near(dn,p)[1]-4]); k['arm over the towel']=round(float(g.min()),2); k['towel over his side']=round(float(t.min()),2); w+=['arm in the towel']*bool(g.min()<-.45)+['off the towel']*bool(mv in('xrturn','xrshrug','xrbad','xrbend') and g.min()>.35)+['towel in him']*bool(t.min()<-.4)
    db=[p for p in pr if p[0]=='db'][0]; g=db_depth(X,db[1],db[2],np.array(db[3],float),*db[4:]); hd=ends_of('.R'); ax=np.array(db[2]); k['dumbbell: hand, him, floor']=[round(float(x),2) for x in(g[hd].min(),g[~hd].min(),db[1][1]-abs(ax[1])*db[5]/2-db[4]-FL)]; w+=['grip']*bool(not -1.3<=k['dumbbell: hand, him, floor'][0]<=.1)+['dumbbell in him']*bool(k['dumbbell: hand, him, floor'][1]<.3)+['dumbbell at the floor']*bool(k['dumbbell: hand, him, floor'][2]<3)
    q=np.r_[[P[IDX[b]] for b in('root','upperarm01.L','wrist.L','lowerleg01.R','lowerleg01.L','foot.R','spine01','head')]].ravel(); k['the rest of him moves']=round(float(np.abs(q-_at.setdefault('q',q)).max()),2); w+=['he moves']*bool(k['the rest of him moves']>.05)
    if mv=='xrturn': e=P[IDX['lowerarm01.R']]; k['elbow moves']=round(float(np.abs(e-_at.setdefault('e',e.copy())).max()),2); w+=['elbow moves']*bool(k['elbow moves']>.2)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('xrturn',21),('xrshrug',9),('xrlie',1),('xrtuck',9),('xrbend',13)):
    for u in np.linspace(0,1,n): xr_check(mv,u)
def dl_check(mv,u,_at={}):      # the reverse lunge with dumbbells: the front foot flat and never moving; the back foot on the floor until it leaves and once it has landed, never sliding along it or through it on the way; the back knee just clear of the floor; no leg in the other; each hand shut on its dumbbell; the dumbbells and his arms clear of his body, his legs and the floor all the way
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); f_,b_=('.R','.L') if D['dl'][0]>0 else('.L','.R'); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); y=lambda m:float(X[m][:,1].min()-FL); w=[]; v=DL_DEEP if mv=='dlcave' else u; air=RL_AWAY<v<RL_LAND
    q=dl_as(rl_feet,v)['.L']; near=min(np.hypot(q[0]-e[0],q[1]-e[1]) for e in(dl_as(rl_feet,0.)['.L'],dl_as(rl_feet,1.)['.L'])); f,b,k=y(own(f_,'foot')),y(own(b_,'foot')),y(own(b_,'lowerleg01','upperleg02')); a,c=X[own('.R','upperleg02','lowerleg','foot')],X[own('.L','upperleg02','lowerleg','foot')]; gap=min(float(np.linalg.norm(c-z,axis=1).min()) for z in a[::4]); was=_at.setdefault(f_,P[IDX['foot'+f_]].copy())
    w+=['front foot']*bool(not -.6<=f<=.3)+['front foot moved']*bool(np.linalg.norm(P[IDX['foot'+f_]]-was)>.3)+['back foot']*bool(not -.6<=b<=(DL_AS['RL_LIFT']+3 if air else .6))+['back foot slides']*bool(near>.6 and b<min(1.,.25*near))+['back knee']*bool(k<3 or v==1 and k>9)+['leg in leg']*bool(gap<.3)
    arm=own('','clavicle','shoulder','upperarm','lowerarm','wrist','meta','finger'); T=BVHTree.FromPolygons([tuple(x) for x in X],[z for z in quadsB.tolist() if not arm[z].any()]); r={}
    for s,p in zip((f_,b_),pr):
        g=db_depth(X,*p[1:4],DB); h=float(g[ends_of(s)].min()); him=float(g[~arm].min()); low=float(p[1][1]-DB-FL); near_=float(xb_near(T,X[own(s,'lowerarm','wrist','meta','finger')]).min()); r[s]=[round(z,1) for z in(h,him,low,near_)]; w+=['grip'+s]*bool(not -1.2<=h<=.1)+['weight in him'+s]*bool(him<.8)+['weight at the floor'+s]*bool(low<5)+['arm in him'+s]*bool(near_<.5)
    bad+=len(w); print('LOG',mv,round(float(u),2),'front foot, back foot, back knee above the floor, leg from leg',[round(z,1) for z in(f,b,k,gap)],'hand on its weight, weight from him, from the floor, forearm and hand from him',r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('dldown',25),('dlother',25),('dlcave',9)):
    for u in np.linspace(0,1,n): dl_check(mv,u)
def ep_check(mv,u,_at={}):      # the step-up: a foot that carries him lies on the floor or on the step, not in it, and never moves; a foot on its way passes clear of the step's edge, top and front; the heels are in from the edge and the toes short of the far one; hands shut on the dumbbells, which are clear of him and of the step; legs, hands and forearms clear of each other and of him
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}
    lo,hi=np.array([0.,FL-60,-EP_HALF])+CZ_ROUND,np.array([EP_DEEP,FL+EP_H,EP_HALF])-CZ_ROUND; d=lambda x:np.where(((x>lo)&(x<hi)).all(1),-np.minimum((hi-x).min(1),(x-lo).min(1)),np.linalg.norm(x-np.clip(x,lo,hi),axis=1))-CZ_ROUND
    f=ep_feet(EP_ON if mv=='epbob' else 0. if mv=='epset' else u)
    for s in('.R','.L'):
        m=own(s,'foot'); x=X[m]; up=f[s][2]; low=float(x[:,1].min()-FL); on=mv!='epset' and (s=='.R' and (mv=='epbob' or u>=EP_ON) or mv=='epup' and s=='.L' and u>=EP_LAND); down=mv=='epset' or mv=='epup' and u<=(EP_OFF if s=='.R' else EP_OVER) or mv=='epbob' and s=='.L' and u<=EP_TOES; k['foot'+s]=[round(low-(EP_H if on else 0),2),round(float(d(X[own(s,'foot','lowerleg','upperleg02')]).min()),1)]
        ball=x[(RESTB[m][:,0]-RESTB[m][:,0].min()>16)&(x[:,1]<FL+(EP_H if on else 0)+4)]
        if on or down: w+=['foot off or in what it stands on '+s]*bool(abs(k['foot'+s][0])>.35)
        if on: k['heel in from the edge, toes from the far one'+s]=[round(float(v),1) for v in(x[:,0].min(),EP_DEEP-x[:,0].max())]; w+=['foot not whole on the step '+s]*bool(x[:,0].min()<2 or x[:,0].max()>EP_DEEP-3); g=_at.setdefault(('on',s),P[IDX['foot'+s]].copy()); w+=['the foot on the step moves '+s]*bool(np.linalg.norm(P[IDX['foot'+s]]-g)>.05)
        elif down: w+=['toes at the step '+s]*bool(k['foot'+s][1]<3)
        else: soon=(s=='.R' and u>EP_ON-.045) or (s=='.L' and u>EP_LAND-.07); w+=['foot catches the step '+s]*bool(k['foot'+s][1]<(0. if soon else 1.8))+['foot in the floor '+s]*bool(low<-.1)
    for s,db in zip(('.R','.L'),pr):
        g=db_depth(X,db[1],db[2],np.array(db[3],float),*(db[4:] or (DB,))); h=own(s,'wrist','meta','finger'); k['dumbbell'+s]=[round(float(v),1) for v in(g[h].min(),g[~h].min(),db[1][1]-FL-(EP_H if db[1][0]>-20 else 0)-DB)]; w+=['grip '+s]*bool(not -1.3<=k['dumbbell'+s][0]<=.1)+['dumbbell at him '+s]*bool(k['dumbbell'+s][1]<1.5)+['dumbbell at the step '+s]*bool(k['dumbbell'+s][2]<10)
    legs=[own(s,'lowerleg','foot','upperleg02') for s in('.R','.L')]; T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[z for z in quadsB.tolist() if m[z].all()])
    def gap(m,t): return min((q*np.sign((x-np.array(c))@np.array(n) or 1.) if q<4 else q) for x in X[m] for c,n,_,q in[t.find_nearest(Vector(x))])
    k['between his legs']=round(float(gap(own('.R','lowerleg','foot'),T(own('.L','lowerleg','foot')))),1); w+=['legs in each other']*bool(k['between his legs']<1.5)
    trunk=T(~np.isin(big,[i for n,i in IDX.items() if n.startswith(('clavicle','shoulder','upperarm','lowerarm','wrist','meta','finger'))])); k['hands and forearms from him']=[round(float(gap(own(s,'lowerarm','wrist','meta','finger'),trunk)),1) for s in('.R','.L')]; w+=['a hand in him']*bool(min(k['hands and forearms from him'])<.8)
    bad+=len(w); print('LOG',mv,round(float(u),3),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('epup',49),('epbob',13),('epset',5)):
    for u in np.linspace(0,1,n): ep_check(mv,float(u))
def sb_check(mv,u,_at={}):      # the single-leg bridge: head, shoulders and both arms rest on the mat all through, and the hands on it never move; so does the foot that carries him, flat; the drawn-up leg, the other leg and the arms stay clear of each other and of him; his seat rests on the mat with his hips down and clears it with them up
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); y=lambda m:round(float(X[m][:,1].min()-FL),2); w=[]; lies=mv!='sbsit' or u==1; laid=mv!='sbsit' and (mv!='sbarms' or u==1); k={}
    on=lambda n,v,lo=-1.6,hi=.6:(k.update({n:v}),w.extend(['%s in or off the mat'%n]*bool(not lo<=v<=hi)))
    if lies: on('head',y(own('','head'))); on('shoulders',y(own('','spine01','spine02','shoulder01','clavicle')))
    hips=y(own('','root','pelvis','spine05','upperleg01')); k['hips']=hips; w+=['hips in or off the mat']*bool(not -1.4<=hips<=.6 if mv not in('sblift','sbother','sbhigh') or u==0 and mv!='sbhigh' else hips<-1.4)
    for s in('.R','.L'):
        if laid: on('hand'+s,y(own(s,'wrist','meta','finger')),-.7,.5); on('forearm'+s,y(own(s,'lowerarm')),-.9,.6); on('upper arm'+s,y(own(s,'upperarm')),-1.4,.8); g=_at.setdefault(('hand',s),P[IDX['wrist'+s]].copy()); w+=['the hand moves '+s]*bool(np.linalg.norm(P[IDX['wrist'+s]]-g)>.12)
        up=mv in('sblift','sbhigh','sbslide') and s=='.L' or mv=='sbother' and s=='.R' or mv=='sbdraw' and s=='.L' and u>0 or mv=='sbswap' and (s=='.L' and u<.46 or s=='.R' and u>.54); f=y(own(s,'foot')); k['foot'+s]=f
        if up: w+=['foot in the mat '+s]*bool(f<-.6)
        elif mv=='sbslide' and 0<u<1: w+=['foot in the mat '+s]*bool(not -.6<=f<=2.5)
        else:
            on('foot'+s,f,-.9,.4); x=X[own(s,'foot')]; heel,ball=(float(x[q][:,1].min()-FL) for q in(RESTB[own(s,'foot')][:,0]<RESTB[own(s,'foot')][:,0].min()+7,RESTB[own(s,'foot')][:,0]>RESTB[own(s,'foot')][:,0].max()-10)); k['heel, toes'+s]=[round(heel,1),round(ball,1)]; w+=['foot not flat '+s]*bool(max(heel,ball)>.8)
            if mv in('sblift','sbhigh','sbother'): g=_at.setdefault(('foot',s),P[IDX['foot'+s]].copy()); w+=['the foot moves '+s]*bool(np.linalg.norm(P[IDX['foot'+s]]-g)>.05)
    T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[z for z in quadsB.tolist() if m[z].all()])
    def gap(m,t): return min((q*np.sign((x-np.array(c))@np.array(n) or 1.) if q<4 else q) for x in X[m] for c,n,_,q in[t.find_nearest(Vector(x))])
    leg=lambda s:own(s,'lowerleg','foot'); trunk=own('','root','pelvis','spine','neck','head'); k['legs apart']=round(float(min(gap(leg('.L'),T(own('.R','upperleg','lowerleg','foot'))),gap(leg('.R'),T(own('.L','upperleg','lowerleg','foot'))))),1); k['shins from his trunk']=round(float(min(gap(leg(s),T(trunk)) for s in('.R','.L'))),1); k['hands from him and his legs']=[round(float(gap(own(s,'lowerarm02','wrist','meta','finger'),T(trunk|own('','upperleg','lowerleg','foot')))),1) for s in('.R','.L')]
    w+=['legs meet']*bool(k['legs apart']<.8)+['a shin in him']*bool(k['shins from his trunk']<1)+['a hand at him']*bool(min(k['hands from him and his legs'])<.4)
    bad+=len(w); print('LOG',mv,round(float(u),3),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('sblift',13),('sbother',5),('sbhigh',5),('sbdraw',11),('sbslide',9),('sbswap',15),('sbsit',17),('sbarms',11)):
    for u in np.linspace(0,1,n): sb_check(mv,float(u))
def sc_check(mv,u,_at={}):      # the suitcase carry. Walking: a foot on the floor goes with the floor, to the millimetre, while it is flat and then at the ball of it, and is neither in it nor off it; on its way forward it clears it; no leg in the other. Taking the dumbbell from the floor: both feet flat and still. Always: the hand that carries shut on the dumbbell, which is clear of his body and his leg and never in the floor; both arms clear of him
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); y=lambda m:float(X[m][:,1].min()-FL); w=[]; r={}; walks=mv in SC_WALKS
    a,c=(X[own(s,'lowerleg','foot')] for s in('.R','.L')); gap=min(float(np.linalg.norm(c-z,axis=1).min()) for z in a[::4]); w+=['leg in leg']*bool(gap<.8); th=own('.L','upperleg02','lowerleg','foot'); r['thigh in thigh']=round(float(xb_near(BVHTree.FromPolygons([tuple(x) for x in X],[z for z in quadsB.tolist() if th[z].all()]),X[own('.R','upperleg02','lowerleg','foot')]).min()),2); w+=['thigh in thigh']*bool(-7<r['thigh in thigh']<-.8)
    for s in('.R','.L'):
        ft=own(s,'foot'); lo=y(ft); q=(u+SC_FROM+(0 if s=='.R' else .5))%1; r['foot'+s]=round(lo,2)
        if not walks: was=_at.setdefault(('foot',s),P[IDX['foot'+s]].copy()); w+=['foot'+s]*bool(not -.6<=lo<=.3)+['foot'+s+' moves']*bool(np.linalg.norm(P[IDX['foot'+s]]-was)>.3); continue
        if q<=SC_STANCE:
            w+=['foot'+s]*bool(not -.6<=lo<=.35); b=P[IDX['foot'+s]]+D['foot'+s]@(iu_ball(s)-HEADS[IDX['foot'+s]]); g=b[0]+2*SC_STEP*q
            if q>=.10: was=_at.setdefault(('ball',s),(g,b[2])); r['slides'+s]=round(float(np.hypot(g-was[0],b[2]-was[1])),2); w+=['foot'+s+' slides']*bool(r['slides'+s]>.3)
        else: w+=['foot'+s+' drags']*bool(SC_STANCE+.08<q<.94 and lo<.8)
    arm=own('','clavicle','shoulder','upperarm','lowerarm','wrist','meta','finger'); T=BVHTree.FromPolygons([tuple(x) for x in X],[z for z in quadsB.tolist() if not arm[z].any()]); p=[q for q in pr if q[0]=='db'][0]; g=db_depth(X,p[1],p[2],np.array(p[3],float),DB); hand=float(g[ends_of('.R')].min()); him=float(g[~arm].min()); up=np.array(p[3]); low=float(p[1][1]-FL-max(abs(up[1]*np.cos(t)+np.cross(p[2],up)[1]*np.sin(t)) for t in np.radians(np.arange(30,360,60)))*DB*1.06-abs(p[2][1])*13)
    holds=mv!='sctake' or u>=.99; r.update({'hand on it':round(hand,2),'dumbbell from him':round(him,1),'from the floor':round(low,1)}); w+=['grip']*bool(not -1.3<=hand<=.1 if holds else hand<-1.3)+['dumbbell in him']*bool(him<.8)+['dumbbell in the floor']*bool(low<-.6)
    for s in('.R','.L'): m=own(s,'lowerarm','wrist','meta','finger'); d=float(xb_near(T,X[m]).min()); r['arm from him'+s]=round(d,1); r['hand from the floor'+s]=round(y(m),1); w+=['arm in him'+s]*bool(d<.4)+['hand in the floor'+s]*bool(y(m)<.1)
    bad+=len(w); print('LOG',mv,round(float(u),2),'leg from leg',round(gap,1),r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('scwalk',33),('sctake',21),('scpick',17),('scshrug',5),('scfree',5)):
    for u in np.linspace(0,1,n): sc_check(mv,u)
def tb_check(mv,u,_at={}):      # tibialis raises: the heels stay on their spot of floor and nothing goes under it; both soles flat, or tipped up from the heels; his bottom rests on the wall and nothing else of him is near it (off it only in the mistake); both hands lie on their own thighs, never off them or in them, and stay where they are; legs and arms clear of each other
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}; T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[z for z in quadsB.tolist() if m[z].all()]); wall=pr[0][1]
    def gaps(m,t): return np.array([d*np.sign((x-np.array(c))@np.array(n) or 1.) for x in X[m] for c,n,_,d in[t.find_nearest(Vector(x))]])
    for s in('.R','.L'):
        m=own(s,'foot'); r=RESTB[:,0]-RESTB[m][:,0].min(); heel=X[m&(r<7)]; low_=heel[heel[:,1]<heel[:,1].min()+.3].mean(0); k['foot'+s]=[round(float(v),2) for v in(heel[:,1].min()-FL,X[m&(r>14)][:,1].min()-FL,X[m&(r>21)][:,1].max()-FL,low_[0])]; steps=mv=='tbstep' and 0<u<1; w+=['heel'+s]*bool(not -.05<=k['foot'+s][0]<=(5 if steps else .1))
        if not steps and mv!='tbstep': w+=['heel moved'+s]*bool(abs(low_[0]-_at.setdefault('heel'+s,low_[0]))>3.2)
        if mv in('tbset','tbhinge') or mv=='tbrise' and u==0: w+=['sole off the floor'+s]*bool(k['foot'+s][1]>.3)
        t=T(own(s,'upperleg','lowerleg')); h=ends_of(s)
        if mv in('tbrise','tbstep','tbswing') or (mv,u)==('tbhinge',1): g=gaps(h,t); k['hand'+s]=[round(float(v),2) for v in(g.min(),(g<.6).mean())]; w+=['hand on the thigh'+s]*bool(not(-1.6<=g.min()<=.1 and (g<.6).mean()>.12))
        else: g=gaps(h,t).min(); k['hand'+s]=round(float(g),2); w+=['hand in the leg'+s]*bool(g<-1.6 if mv=='tbhinge' and u>.8 else g<-.6)
    b=X[np.isin(big,[IDX[n] for n in TB_SEAT])][:,0].min()-wall; rest=X[~np.isin(big,[IDX[n] for n in TB_SEAT])][:,0].min()-wall; k['bottom to the wall']=round(float(b),2); k['the rest from the wall']=round(float(rest),2); w+=['nothing on the wall']*bool(mv not in('tbset','tbswing') and not -1.1<=b<=.1 or (mv,u)==('tbset',1) and not -1.1<=b<=.1)+['in the wall']*bool(b<-1.1 or rest<.3)+['no mistake to see']*bool((mv,u)==('tbswing',1) and b<10)
    lg=float(gaps(own('.R','lowerleg','foot'),T(own('.L','upperleg','lowerleg','foot'))).min()); tr_=X[np.isin(big,[i for n,i in IDX.items() if n.startswith(('spine','root','pelvis','head'))])][::3]; ar=float(min(np.linalg.norm(tr_-x,axis=1).min() for x in X[own('.R','lowerarm','wrist','meta','finger')|own('.L','lowerarm','wrist','meta','finger')][::5])); k['legs, arms and trunk apart']=[round(lg,1),round(ar,1)]; w+=['legs in each other']*bool(lg<.5)+['an arm in his trunk']*bool(ar<.5); k['lowest']=round(float(X[:,1].min()-FL),2); w+=['under the floor']*bool(k['lowest']<-.05)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('tbrise',21),('tbset',13),('tbhinge',13),('tbstep',17),('tbswing',9)):
    for u in np.linspace(0,1,n): tb_check(mv,float(u))
def cg_check(mv,u,_at={}):      # the Copenhagen plank: the forearm that bears him lies on the mat and stays; the top knee and shin rest on the bench once they are there, and neither slides; the lower knee and foot lie on the mat until they are lifted, and end against the underside of the bench; hips on the mat to begin with, clear of it in the hold; nothing of him in the bench, its posts or its feet, on the way either; legs, top hand and forearm, and head out of the rest of him
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); Y=skin(D,P); own=lambda *b:np.isin(pg_big,[i for n,i in IDX.items() if n.startswith(b)]); side=lambda s:np.isin(pg_big,[i for n,i in IDX.items() if n.endswith(s)]); T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if m[q].all()]); gap=lambda a,t:round(float(min(v if v>-9 else 9. for v in xb_near(t,X[a]))),1); low=lambda m:round(float(Y[m][:,1].min()-FL),2); w=[]; r={}
    legs={s:own('upperleg','lowerleg','foot')&side(s) for s in('.R','.L')}; arm={s:own('shoulder01','upperarm','lowerarm','wrist','meta','finger')&side(s) for s in legs}; z0=_CG['z0']; top=CG_H; under=CG_H-CG_T; sec=u*CG_CLOCK[-1][2]
    held=mv in('cghold','cgroll') or (mv,u)==('cglow',1) or mv=='cgin' and sec>=10.8; down=mv in('cglie','cgleg') or (mv,u) in(('cgpress',0),('cgdown',1)) or mv=='cgin' and sec<=7.3; on=mv in('cgpress','cglow','cghold','cgroll','cgdown') or (mv,u)==('cgleg',1) or mv=='cgin' and sec>=6.8; lifting=mv=='cglow' and 0<u<1 or mv=='cgdown' and u<.63 or mv=='cgin' and 9.3<sec<10.8
    for n,m,lo,hi in(('elbow',own('lowerarm')&side('.L'),-1.4,.4),('hand',own('wrist','meta','finger')&side('.L'),-.9,.4)): r[n]=low(m); w+=[n+' in the mat']*bool(r[n]<lo)+[n+' off the mat']*bool(r[n]>hi)
    r['hip']=low(KP_SEAT); r['trunk']=low(own('spine','root')); w+=['hip not clear of the mat']*bool(held and min(r['hip'],r['trunk'])<4)+['hip not on the mat']*bool(down and not -2.6<r['hip']<.4)+['trunk in the mat']*bool(r['trunk']<-2.2)
    h=lambda m:Y[cg_over(Y,m)][:,1]-FL
    if on:
        t_=CG_TW['t']*CG_TW['n']; r['top knee to the pad']=round(float(h(PG_KN['.R']).min()-top),1); r['top foot to the pad']=round(float(h(PG_FT['.R']).min()-top),1); w+=['top knee not on the towel']*bool(not -.6<r['top knee to the pad']<t_)+['top foot off the pad']*bool(not -1.3<r['top foot to the pad']<.7)
        q=np.stack([P[IDX[b]] for b in('lowerleg01.R','foot.R')]); s_=np.linalg.norm((q-_at.setdefault('leg',q))[:,[0,2]],axis=1); r['top leg slid']=s_.round(1).tolist(); w+=['top leg slides']*bool(s_.max()>.8)
    if held: r['lower leg to the bench']=round(float(under-h(CG_LEG['.L']).max()),1); w+=['lower leg not against the bench']*bool(not -1.6<r['lower leg to the bench']<.6)
    elif not lifting: r['lower knee'],r['lower foot']=low(PG_KN['.L']),low(PG_FT['.L']); w+=[n+' not on the mat' for n in('lower knee','lower foot') if not -1.2<r[n]<.5]
    else: r['lower leg']=low(legs['.L']); w+=['lower leg in the mat']*bool(r['lower leg']<-1.2)
    y=Y[:,1]-FL; d=1.7; pad_=(Y[:,2]>z0+d)&(Y[:,2]<z0+CG_W-d)&(Y[:,0]>CG_X[0]+d)&(Y[:,0]<CG_X[1]-d)&(y>under+d)&(y<top-d); post=np.zeros(len(Y),bool); foot_=post.copy()
    for x in(CG_X[0]+6,CG_X[1]-6): post|=(np.abs(Y[:,0]-x)<2.3)&(np.abs(Y[:,2]-z0-CG_W/2)<2.5)&(y<under); foot_|=(np.abs(Y[:,0]-x)<2.4)&(Y[:,2]>z0+4.2)&(Y[:,2]<z0+CG_W-1.2)&(y<4.2)
    th=pg_big==IDX['upperleg02.R']; r['thigh into the pad']=round(float((top-y[pad_&th]).max()),1) if (pad_&th).any() else 0; pad_&=~(th&(y>top-4.5)); w+=['in the '+n+': '+' '.join(sorted({k for k,i in IDX.items() if (pg_big[m]==i).any()})) for n,m in(('pad',pad_),('post',post),('foot of the bench',foot_)) if m.any()]
    t_=T(legs['.L']); r['legs']=gap(legs['.R']&own('lowerleg','foot'),t_); w+=['the legs are in each other']*bool(r['legs']<-.6); hd=own('wrist','meta','finger')&side('.R'); r['top hand']=gap(hd,T(~arm['.R']&~arm['.L'])); w+=['top hand in him']*bool(r['top hand']<-.8)+['top hand not on him']*bool((held or down) and mv!='cgin' and r['top hand']>1.); r['top forearm']=gap(own('lowerarm')&side('.R'),T(~arm['.R'])); w+=['top forearm in him']*bool(r['top forearm']<-.4); r['head']=gap(own('head'),T(arm['.L'])); w+=['his head is in his arm']*bool(r['head']<-1.2)+['nothing under his head']*bool((mv,u)==('cglie',0) and r['head']>1.2)
    if on: q=np.stack([P[IDX[b]] for b in('lowerarm01.L','wrist.L')]); s_=np.linalg.norm(q-_at.setdefault('arm',q),axis=1); r['arm slid']=s_.round(1).tolist(); w+=['the bearing arm slides']*bool(s_.max()>.3)
    bad+=len(w); print('LOG',mv,round(float(u),2),r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('cglie',9),('cgleg',25),('cgpress',9),('cglow',9),('cghold',3),('cgroll',9),('cgdown',9),('cgin',23)):
    for u in np.linspace(0,1,n): cg_check(mv,u)
def bq_check(mv,u):      # the bodyweight squat: both soles flat on the floor (one at a time leaves it while he sets his feet), hands and forearms clear of his legs, his thighs clear of each other, a hand never near his face
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); a=np.argmax(WB,1); own=lambda *b:np.isin(a,[i for n,i in IDX.items() if n.startswith(b)]); f=[float(X[own('foot'+s)][:,1].min()-FL) for s in('.R','.L')]; near=lambda p,q:min(float(np.linalg.norm(q-x,axis=1).min()) for x in p[::9]); hd=X[own('wrist','meta','finger')]; arm=X[own('lowerarm')]; lg=X[own('upperleg','lowerleg','pelvis','root')]; r={'hand to leg':near(hd,lg),'forearm to leg':near(arm,lg),'hand to head':near(hd,X[own('head','neck')]),'thighs apart':near(X[own('upperleg02.R')],X[own('upperleg02.L')]),'hands apart':near(X[HANDS&own('wrist.R','metacarpal1.R','metacarpal2.R','metacarpal3.R','metacarpal4.R')|ends_of('.R')],X[ends_of('.L')])}
    steps=mv=='bqset' and 0<u<1; w=[n for n,q in(('feet',min(f)<-1. or (min(f)>.6 if steps else max(f)>.6)),('hand in his leg',r['hand to leg']<1.2),('forearm in his leg',r['forearm to leg']<1.2),('hand by his face',r['hand to head']<15),('thighs touch',r['thighs apart']<.8),('hands touch',r['hands apart']<8)) if q]; bad+=len(w); print('LOG',mv,round(float(u),2),'feet',np.round(f,1),{n:round(v,1) for n,v in r.items()},'OFF: '+', '.join(w) if w else '')
for mv,n in(('bqsquat',21),('bqcave',5),('bqset',13)):
    for u in np.linspace(0,1,n): bq_check(mv,float(u))
def bp_check(mv,u,_at={}):      # the band pulldown: both knees, shins and feet rest on the mat and never move, nothing goes under it; the band runs through both shut hands from the strap at the top of the door, never slack, and clear of his arms, head and trunk and of the door; no arm in his head or trunk, and nothing of him near the door
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda *b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b)]); end=lambda s:np.isin(big,[i for n,i in IDX.items() if n.endswith(s)]); w=[]; k={}; i=_BP['now']; hand=own('wrist','meta','finger'); T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[z for z in quadsB.tolist() if m[z].all()]); gap=lambda Y,t:min((d*np.sign((x-np.array(c))@np.array(n) or 1.) for x in Y for c,n,_,d in[t.find_nearest(Vector(x))]),default=99.)
    if mv in('bpshut','bphook'):      # nobody here: the strap's stopper is out of the leaf and out of the frame over it, and the shut door has it behind it
        S_=np.array(next(p[1] for p in pr if p[0]=='bpstop')); a=_BP['ajar']; c=np.array([BP_DOOR+BP_SET+4,0,BP_LEAF[0]]); L_=(S_-c)@ry(a)+c; top=FL+BP_LEAF[2]; k['stopper from the leaf']=round(float(np.maximum(np.maximum(L_[:,0]-(BP_DOOR+BP_SET+4),BP_DOOR+BP_SET-L_[:,0]),L_[:,1]-top).min()),2); k['stopper from the frame']=round(float(np.maximum(S_[:,0]-(BP_DOOR+WC_THICK),top+1-S_[:,1]).min()),2); k['behind it']=bool((L_[:,1]<top).all()); w+=['the stopper in the door']*bool(min(k['stopper from the leaf'],k['stopper from the frame'])<0)+['the stopper not behind the shut door']*bool(a<1 and not k['behind it']); bad+=len(w)
        b=np.array(pr[0][1]); k['band and strap below the top of the door']=round(float(FL+BP_LEAF[2]-max(b[:,1].max(),np.array(pr[1][1])[:,1].max())),1); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else ''); return
    y=X[:,1]-FL; m=own('foot'); k['knees']=[round(float(y[own('lowerleg')&end(s)&(np.linalg.norm(X-P[IDX['lowerleg01'+s]],axis=1)<14)].min()),2) for s in('.R','.L')]; k['feet']=[round(float(y[m&end(s)].min()),2) for s in('.R','.L')]; k['lowest']=round(float(y.min()),2); a=np.stack([P[IDX[b+s]] for b in('lowerleg01','foot') for s in('.R','.L')]); mvd=float(np.linalg.norm(a-_at.setdefault('at',a),axis=1).max())
    w+=['a knee off the mat']*bool(max(k['knees'])>.6)+['a foot off the mat']*bool(max(k['feet'])>.6)+['under the mat']*bool(k['lowest']<-.05)+['knees or feet move']*bool(mvd>.05)
    trunk=T(~own('clavicle','shoulder','upperarm','lowerarm','wrist','meta','finger')); k['forearms and hands from him']=[round(float(gap(X[(own('lowerarm')|hand)&end(s)][::3],trunk)),1) for s in('.R','.L')]; w+=['an arm in him']*bool(min(k['forearms and hands from him'])<.3)
    if mv!='bpnick': k['him from the door']=round(float(BP_DOOR-1.8-X[~hand][:,0].max()),1); k['hands from the door']=round(float(BP_DOOR+BP_SET-1.1-X[hand][:,0].max()),1); w+=['too near the door']*bool(k['him from the door']<1.5 or k['hands from the door']<0)
    V=np.array(pr[0][1])[:-2]; C=i['C']; held=mv in('bppull','bplean','bpnick') or mv=='bptake' and u>=BP_SHUT[1]
    far=np.min([np.linalg.norm(V-(P[IDX['wrist'+s]]+D['wrist'+s]@ip_shut(s)[1]),axis=1) for s in('.R','.L')],axis=0)>9 if held or mv=='bptake' and u>BP_SHUT[0]-.1 else np.ones(len(V),bool); k['the band from him']=round(float(gap(V[far][::3],T(np.ones(len(X),bool)))),1); w+=['the band in him']*bool(k['the band from him']<.5)
    if held:
        k['stretch']=np.round(i['stretch'],3).tolist(); k['wide']=[round(BP_WIDE/np.sqrt(x),1) for x in i['stretch']]; w+=['slack']*bool(min(i['stretch'])<1.004)
        for s in('.R','.L'):
            G_,m_,a_=ip_shut(s); W_=D['wrist'+s]; c=P[IDX['wrist'+s]]+W_@m_; ax=W_@a_; d=float(np.linalg.norm(C-c,axis=1).min()); F_=X[hand&end(s)]-c; l=F_@ax; r=np.linalg.norm(F_-l[:,None]*ax,axis=1); q=np.abs(l)<3.; al=np.arctan2(F_@np.cross(ax,W_@HAND[s]['hd']),F_@(W_@HAND[s]['hd'])); round_=len(set(np.floor(al[q&(r<2.6)]/(np.pi/6)).astype(int)))/12
            near=V[(np.linalg.norm(V-c,axis=1)>BP_KNUCK+.6)&(np.linalg.norm(V-c,axis=1)<22)]; k['hand'+s]=dict(off_middle=round(d,2),nearest_skin=round(float(r[q].min()),2),shut_round=round(round_,2),band_from_fist=round(float(gap(near[::3],T(hand&end(s)))),2)); w+=['band not in the hand '+s]*bool(d>.3 or round_<.7)+['band in the back of the hand '+s]*bool(k['hand'+s]['band_from_fist']<-.6)
    if mv!='bpnick':
        S_=np.array(pr[1][1])[:-2]; t=BP_TOP; k['strap from the top of the door']=round(float(np.linalg.norm(S_-t,axis=1).min()),2); k['band from the strap']=round(float(np.linalg.norm(S_[:,None]-V[np.linalg.norm(V-i['apex'],axis=1)<4][None],axis=2).min()),2); k['band from the door']=round(float(BP_DOOR+BP_SET-1.1-V[:,0].max()),1); w+=['not at the anchor']*bool(k['strap from the top of the door']>1.5 or k['band from the strap']>.6)+['band in the door']*bool(k['band from the door']<0)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('bppull',21),('bpsit',7),('bptake',25),('bpnick',5),('bplean',9),('bpshut',5),('bphook',13)):
    for u in np.linspace(0,1,n): bp_check(mv,float(u))
def lj_check(mv,u,_at={}):      # the low-impact jacks: a foot on the floor is on it, neither in it nor off it, and stays where it stands; one foot always bears him, so he steps and never jumps; the feet and legs clear of each other; a hand on his hip lies on it; the other goes up and comes back without passing through his body or his head (in the mistake his belly comes forward round the far hand, out of sight behind him)
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); a=np.argmax(WB,1); own=lambda s,*b:np.isin(a,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[f for f in quadsB.tolist() if m[f].all()]); w=[]; r={}
    ft={s:own(s,'foot','toe') for s in('.R','.L')}; f={s:float(X[ft[s]][:,1].min()-FL) for s in ft}; r['feet']=[round(v,1) for v in f.values()]; w+=['a foot in the floor']*bool(min(f.values())<-.5)+['both feet off the floor']*bool(min(f.values())>.3)
    if mv!='ljset':      # which foot steps; the sole and sides of the other never move (the skin round its ankle turns with the shin)
        half=mv=='ljgo' and u>.5; s='.R' if mv in('ljarch','ljfix','ljtwo') or half else '.L'; q=X[ft[s]&(RESTB[:,1]<RESTB[ft[s]][:,1].min()+5)]; q0=_at.setdefault(s,q); d=float(np.linalg.norm(q-q0,axis=1).max()); r['the standing foot moved']=round(d,2); w+=['the standing foot moves']*bool(d>.15)
    leg={s:own(s,'upperleg02','lowerleg','foot','toe') for s in('.R','.L')}; g=min(T(leg['.L']).find_nearest(Vector(x))[3] for x in X[leg['.R']][::15]); r['legs apart']=round(float(g),1); w+=['his legs touch']*bool(g<.3)
    arm={s:own(s,'upperarm','lowerarm','wrist','meta','finger') for s in('.R','.L')}; hd_=T(np.isin(a,[i for n,i in IDX.items() if n.startswith(('head','jaw','neck'))])); body=T(~arm['.R']&~arm['.L'])
    for s in('.R','.L'):
        up=P[IDX['wrist'+s]][1]>P[IDX['spine02']][1]; H=X[own(s,'wrist','meta','finger')]; fore=X[own(s,'lowerarm')]; h,e=(float(xb_near(body,v).min()) for v in(H,fore)); r['hand'+s]=round(h,1); r['forearm'+s]=round(e,1); w+=[f'hand{s} in him']*bool(h<(-3. if mv in('ljarch','ljfix') else -1.3))+[f'forearm{s} in him']*bool(e<.3)
        if up: k=float(xb_near(hd_,np.vstack([H,fore])).min()); r['raised arm to head']=round(k,1); w+=['raised arm by his head']*bool(k<1.5)
        if (mv in('ljone','ljtwo','ljarch','ljfix') and s==('.R' if mv=='ljone' else '.L')) or (mv,u)==('ljset',1): w+=[f'hand{s} off his hip']*bool(h>.2)
    bad+=len(w); print('LOG',mv,round(float(u),3),r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('ljone',21),('ljtwo',9),('ljgo',17),('ljarch',5),('ljfix',3),('ljset',17)):
    for u in np.linspace(0,1,n): lj_check(mv,float(u))
def br_fists(D,X,V,C,c_,hand,end,T,gap,k,w):      # the band in each shut hand: through the middle of it, the fingers round it, and out of it without going back through them (nothing is 6 cm deep in a fist: that is the open wrist end of the hand's skin, seen from the far side)
    for s,c in zip(('.R','.L'),c_):
        G_,m_,a_=ip_shut(s); W_=D['wrist'+s]; ax=W_@a_; d=float(np.linalg.norm(C-c,axis=1).min()); F_=X[hand&end(s)]-c; l=F_@ax; r=np.linalg.norm(F_-l[:,None]*ax,axis=1); q=np.abs(l)<3.; ag=np.arctan2(F_@np.cross(ax,W_@HAND[s]['hd']),F_@(W_@HAND[s]['hd'])); round_=len(set(np.floor(ag[q&(r<2.6)]/(np.pi/6)).astype(int)))/12
        T_=T(hand&end(s)); near=V[(np.linalg.norm(V-c,axis=1)>BP_KNUCK+.6)&(np.linalg.norm(V-c,axis=1)<22)]; k['hand'+s]=dict(off_middle=round(d,2),shut_round=round(round_,2),band_from_fist=round(float(min((g for g in(gap([x],T_) for x in near[::3]) if g>-6),default=99.)),2)); w+=['band not in the hand '+s]*bool(d>.3 or round_<.7)+['band in the back of the hand '+s]*bool(k['hand'+s]['band_from_fist']<-.6)
def br_check(mv,u,_at={}):      # the band seated row: his seat and both heels on the mat, nothing under it, and in the rep nothing below his arms moves; the band runs from one shut hand round the soles of both feet, at the arches, to the other, touching them there and clear of everything else, never slack; no arm in him
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda *b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b)]); end=lambda s:np.isin(big,[i for n,i in IDX.items() if n.endswith(s)]); w=[]; k={}; i=_BP['now']; hand=own('wrist','meta','finger'); T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[z for z in quadsB.tolist() if m[z].all()]); gap=lambda Y,t:min((d*np.sign((x-np.array(c))@np.array(n) or 1.) for x in Y for c,n,_,d in[t.find_nearest(Vector(x))]),default=99.)
    y=X[:,1]-FL; k['seat']=round(float(y[own('pelvis','root','upperleg')].min()),2); k['heels']=[round(float(y[own('foot')&end(s)].min()),2) for s in('.R','.L')]; k['lowest']=round(float(y.min()),2); a=np.stack([P[IDX[b+s]] for b in('upperleg01','lowerleg01','foot') for s in('.R','.L')]+[P[IDX[b]] for b in('spine03','spine01','head')]); w+=['seat off the mat']*bool(k['seat']>.6)+['a heel off the mat']*bool(max(k['heels'])>.6)+['under the mat']*bool(k['lowest']<-.05)
    if mv=='brrow': w+=['his trunk, head or legs move']*bool(float(np.linalg.norm(a-_at.setdefault('at',a),axis=1).max())>.05)
    if mv=='brround': w+=['his legs move']*bool(float(np.linalg.norm((a-_at.setdefault('at',a))[2:6],axis=1).max())>.05)
    trunk=T(~own('clavicle','shoulder','upperarm','lowerarm','wrist','meta','finger')); k['forearms and hands from him']=[round(float(gap(X[(own('lowerarm')|hand)&end(s)][::3],trunk)),1) for s in('.R','.L')]; w+=['an arm in him']*bool(min(k['forearms and hands from him'])<.3)
    V=np.array(pr[0][1])[:-2]; C=i['C']; c_=[P[IDX['wrist'+s]]+D['wrist'+s]@ip_shut(s)[1] for s in('.R','.L')]; far=np.min([np.linalg.norm(V-c,axis=1) for c in c_],axis=0)>9; foot=own('foot','toe')
    k['the band from his feet']=round(float(gap(V[far][::2],T(foot))),2); rest=V[far]; rest=rest[np.linalg.norm(rest[:,None]-X[foot][::2][None],axis=2).min(1)>3][::3]; k['from the rest of him']=round(float(gap(rest,T(np.ones(len(X),bool)))),1); k['above the mat']=round(float(V[:,1].min()-FL),2); w+=['the band in a foot']*bool(k['the band from his feet']<-.12)+['the band in him']*bool(k['from the rest of him']<.4)+['the band in the mat']*bool(k['above the mat']<.05)
    if i['on']:
        near=T(foot&end('.R')),T(foot&end('.L')); B=V[far]; k['from each sole']=[round(float(min(t.find_nearest(Vector(x))[3] for x in B[::2])),2) for t in near]; al=[]
        for s,sg in(('.R',1),('.L',-1)): q=np.array(i['sole']); q=(q[q[:,2]*sg>3]-P[IDX['foot'+s]])@D['foot'+s]; al.append(round(float((q@hn_y(17.5 if s=='.R' else -17.5)).mean()),1))
        k['along the foot from the ankle, cm (heel -6, ball 14)']=al
        if i['on']>11: w+=['not on both soles']*bool(max(k['from each sole'])>.6)+['not at the arches']*bool(min(al)<3 or max(al)>10)
    if mv in('brrow','brround'): k['stretch']=round(i['stretch'][0],2); k['wide']=round(i['wide'],1); w+=['slack']*bool(min(i['stretch'])<1.004)
    br_fists(D,X,V,C,c_,hand,end,T,gap,k,w)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('brrow',21),('brround',9),('brnick',5),('brsit',9),('brhook',25),('brtake',13)):
    for u in np.linspace(0,1,n): br_check(mv,float(u))
def bap_check(mv,u,_at={}):      # the band pull-apart: both feet flat, nothing below his arms moves; the band in both shut hands, never slack, clear of him until it lies across the front of his chest, and then on him, not in him; his arms clear of his head, his trunk and legs
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda *b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b)]); end=lambda s:np.isin(big,[i for n,i in IDX.items() if n.endswith(s)]); w=[]; k={}; i=_BP['now']; hand=own('wrist','meta','finger'); T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[z for z in quadsB.tolist() if m[z].all()]); gap=lambda Y,t:min((d*np.sign((x-np.array(c))@np.array(n) or 1.) for x in Y for c,n,_,d in[t.find_nearest(Vector(x))]),default=99.)
    a=np.stack([P[IDX[b+s]] for b in('upperleg01','lowerleg01','foot') for s in('.R','.L')]); k['feet']=[round(float(X[own('foot','toe')&end(s)][:,1].min()-FL),2) for s in('.R','.L')]; w+=['foot']*bool(not -1.7<=min(k['feet'])<=max(k['feet'])<=.8)+['his legs move']*bool(float(np.linalg.norm(a-_at.setdefault('at',a),axis=1).max())>.3)
    V=np.array(pr[0][1])[:-2]; C=i['C']; c_=[P[IDX['wrist'+s]]+D['wrist'+s]@ip_shut(s)[1] for s in('.R','.L')]; far=np.min([np.linalg.norm(V-c,axis=1) for c in c_],axis=0)>9; k['the band from him']=round(float(gap(V[far][::3],T(~hand))),2); w+=['the band in him']*bool(k['the band from him']<-.12)+['the band not on his chest']*bool((mv,u)==('baprep',1.) and k['the band from him']>.5)
    k['arms from his head']=[round(float(gap(X[own('lowerarm','upperarm02','wrist','meta','finger')&end(s)][::3],T(own('head')))),1) for s in('.R','.L')]; k['forearms and hands from him']=[round(float(gap(X[(own('lowerarm')|hand)&end(s)][::3],T(~own('clavicle','shoulder','upperarm','lowerarm','wrist','meta','finger')))),1) for s in('.R','.L')]; w+=['an arm at his head']*bool(min(k['arms from his head'])<2)+['an arm in him']*bool(min(k['forearms and hands from him'])<1)
    k['stretch']=round(i['stretch'][0],2); k['wide']=round(i['wide'],1); w+=['slack']*bool(min(i['stretch'])<1.004); br_fists(D,X,V,C,c_,hand,end,T,gap,k,w)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('baprep',17),('bapup',9),('bapshrug',9)):
    for u in np.linspace(0,1,n): bap_check(mv,float(u))
def cq_check(mv,u,_at={}):      # the curl-up: his seat, his lower back, his hands and the leg that lies straight never move, whatever his shoulders do; his hands lie flat on the mat under the hollow of his back, in neither; both elbows rest on it; his shoulder blades and head lie on it at the start, have only just left it at the top, and are far off it in the mistake; a straight leg's heel and a bent leg's whole foot on the mat
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); y=lambda m:round(float(X[m][:,1].min()-FL),2); w=[]; k={}; v=lambda x:round(float(x),2)
    on=lambda n,x,lo,hi:(k.update({n:x}),w.extend(['%s in or off the mat'%n]*bool(not lo<=x<=hi))); up=mv in('cqrise','cqriseb','cqpush')
    on('seat',y(own('','root','pelvis','spine05','upperleg01')),-.6,.4); c=1. if mv in('cqhold','cqholdb') else u if up else 0.
    k['shoulder blades']=v(cq_blades(D,P)); k['head']=y(own('','head'))
    if c==0: w+=['shoulders off the mat']*bool(k['shoulder blades']>.3)+['head in or off the mat']*bool(not -.7<=k['head']<=.4)
    if c==1: w+=['shoulder blades not just off it']*bool(not (6.5 if mv=='cqpush' else 1.5)<=k['shoulder blades']<=(20. if mv=='cqpush' else 3.5))
    tr=own('','root','pelvis','spine'); T=lambda m:BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if m[q].all()]); B_=T(tr); still={}
    for s in('.R','.L'):
        on('hand'+s,y(own(s,'wrist','meta','finger')),-.75,.4); on('elbow'+s,y(own(s,'lowerarm','upperarm')),-.6,.5); k['hand from his back'+s]=v(xb_near(B_,X[own(s,'wrist','meta','finger')]).min()); w+=['hand in his back'+s]*bool(k['hand from his back'+s]<-1.); k['forearm from his back'+s]=v(xb_near(B_,X[own(s,'lowerarm')]).min()); w+=['forearm in his back'+s]*bool(k['forearm from his back'+s]<0)
        b=1. if mv in('cqriseb','cqholdb') and s=='.R' or mv not in('cqriseb','cqholdb','cqknee','cqswap') and s=='.L' else {'cqknee':{'.R':0.,'.L':u},'cqswap':{'.R':cq_e((u-.38)/.62),'.L':1.-cq_e(u/.62)}}.get(mv,{}).get(s,0.); on('foot'+s,y(own(s,'foot')),-.7,.3)
        if b==1: x=X[own(s,'foot')]; r=RESTB[own(s,'foot')][:,0]; h=[v(x[q][:,1].min()-FL) for q in(r<r.min()+7,r>r.max()-10)]; k['heel, toes'+s]=h; w+=['foot not flat'+s]*bool(max(h)>.8)
        if up or mv in('cqhold','cqholdb'): still.update({'hand'+s:P[IDX['wrist'+s]],'foot'+s:P[IDX['foot'+s]]})
    if len(still): still.update({'hips':P[IDX['root']],'lower back':P[IDX['spine03']]})
    for n,p in still.items(): g=_at.setdefault((n,mv in('cqriseb','cqholdb')),p.copy()); w+=['%s moves'%n]*bool(np.linalg.norm(p-g)>.05)
    L=T(own('.L','upperleg','lowerleg','foot')); k['legs apart']=v(xb_near(L,X[own('.R','upperleg02','lowerleg','foot')]).min()); w+=['legs meet']*bool(k['legs apart']<-.2)
    k['hands apart']=v(X[own('.R','meta','finger','wrist')][:,2].min()-X[own('.L','meta','finger','wrist')][:,2].max()); w+=['hands meet']*bool(k['hands apart']<.1)
    bad+=len(w); print('LOG',mv,round(float(u),3),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('cqrise',9),('cqriseb',5),('cqhold',3),('cqholdb',2),('cqpush',5),('cqhands',13),('cqknee',9),('cqswap',13)):
    for u in np.linspace(0,1,n): cq_check(mv,float(u))
def dw_check(mv,u,_at={}):      # the doorway stretch: each forearm along the face of the frame, from below the elbow to the hand, and the hand flat on it, none of it in the wood; enough of both over the wood and not over the opening; elbows and wrists never moving; the far foot flat and still, the near one flat but while it steps; nothing else of him in the frame, and no arm in his head or trunk
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}; r=RESTB[:,0]; on=mv!='dwhands' or u==1
    for s in('.R','.L'):
        m=own(s,'foot'); q=r-r[m].min(); k['foot'+s]=[round(float(X[m&z][:,1].min()-FL),2) for z in(q<6,q>14)]; still=s=='.L' or mv!='dwstep' or u in(0,1); w+=['foot'+s]*bool(min(k['foot'+s])<-.3 or still and max(k['foot'+s])>.3); w+=['far foot moved']*bool(s=='.L' and np.linalg.norm(P[IDX['foot.L']]-_at.setdefault('far',pose('dwstep',0.)[1][IDX['foot.L']]))>.05)
        f,h=own(s,'lowerarm'),own(s,'wrist','meta','finger'); a=own(s,'upperarm','lowerarm','wrist','meta','finger'); W=np.abs(X[:,2])>DW_HALF; I=a&W&(X[:,0]>DW_WALL)&(X[:,0]<DW_WALL+DW_DEEP); deep=round(float((X[I][:,0]-DW_WALL).max()),2) if I.any() else 0.; k['in the wood'+s]=deep; w+=['in the wood'+s]*bool(deep>(.5 if on or u>.8 else 0.))      # the pads of his hand give a little
        if on and mv!='dwroll':
            E,A=P[IDX['lowerarm01'+s]],P[IDX['wrist'+s]]; g=[]
            for lo in(1,6,11,16,21): b=f&(X[:,1]>E[1]+lo)&(X[:,1]<E[1]+lo+5); g.append(round(float(DW_WALL-X[b][:,0].max()),1))
            k['forearm'+s]=g; k['hand'+s]=round(float(DW_WALL-X[h][:,0].max()),2); t=h&(X[:,0]>DW_WALL-1.); k['of the hand on wood'+s]=round(float((np.abs(X[t][:,2])>DW_HALF).mean()),2); k['moved'+s]=[round(float(np.linalg.norm(q_-e_)),2) for q_,e_ in zip((E,A),_at.setdefault(s,(E.copy(),A.copy())))]
            w+=['forearm'+s]*bool(min(g)<-.1 or min(g)>.9 or max(g)>2.)+['hand'+s]*bool(not-.45<=k['hand'+s]<=.3)+['off the frame'+s]*bool(k['of the hand on wood'+s]<.2)+['elbow slid'+s]*bool(k['moved'+s][0]>1.6 or k['moved'+s][1]>.3)
    T=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if np.isin(big,[i for n,i in IDX.items() if n in('spine01','spine02','spine03','spine04','head','neck01','neck02','neck03')])[q].all()]); d=9e9
    for x in X[np.isin(big,[i for n,i in IDX.items() if n.startswith(('lowerarm','wrist','meta','finger'))])][::4]: c,n,_,e=T.find_nearest(Vector(x)); d=min(d,e if e>6 else e*np.sign((Vector(x)-c)@n or 1.))      # further off than that, the rim of this piece of skin says nothing of which side he is on
    k['forearms from his trunk and head']=round(float(d),1); w+=['arm in him']*bool(d<.5); o=~np.isin(big,[i for n,i in IDX.items() if n.startswith(('upperarm','lowerarm','wrist','meta','finger'))]); k['the rest of him from the posts']=round(float(DW_HALF-np.abs(X[o&(X[:,0]>DW_WALL-3)][:,2]).max()),1) if (o&(X[:,0]>DW_WALL-3)).any() else None; w+=['in a post']*bool(k['the rest of him from the posts'] is not None and k['the rest of him from the posts']<2); bad+=len(w); print('LOG',mv,round(u,2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('dwhands',13),('dwstep',9),('dwlean',7),('dwhold',3),('dwroll',5)):
    for u in np.linspace(0,1,n): dw_check(mv,float(u))
def tw_check(mv,u,_at={}):      # the table row: both hands shut on the table's edge, flesh sinking into it no more than flesh does and never moving once there; nothing else of him in the wood or its legs, his face well clear of it; in the rep only his hands and feet touch anything; both soles flat and still; nothing in the floor
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); v=lambda x:round(float(x),2); w=[]; k={}; y=X[:,1]-FL; T=tw_out(X); hand=own('','wrist','meta','finger'); on=mv!='twlie' or u>=1; rep=mv in('twrow','twsag'); arm=own('','upperarm','lowerarm')
    k['lowest']=v(y.min()); w+=['in the floor']*bool(y.min()<-.05); k['hands from the wood']=[v(T[hand&own(s,'')].min()) for s in('.R','.L')]; k['body']=v(T[~hand&~arm].min()); k['arms']=v(T[arm].min()); k['head']=v(T[own('','head','neck','jaw')].min()); w+=['body in the table']*bool(k['body']<.1)+['an arm in the table']*bool(k['arms']<.3)+['head at the table']*bool(k['head']<8)+['a hand in the wood']*bool(min(k['hands from the wood'])<(-.45 if on else -.9))
    for a in(TW_E+4.,TW_E+TW_D-4.-TW_LEG):
        for b in(-TW_Z[1]+4.,TW_Z[0]-4.-TW_LEG): q=np.maximum(np.stack([a-X[:,0],X[:,0]-a-TW_LEG,b-X[:,2],X[:,2]-b-TW_LEG],1).max(1),-9); k.setdefault('to its legs',[]).append(v(q.min())); w+=['a leg of the table in him']*bool(q.min()<5)
    if on:
        k['fingers on top, thumb under']=[[v(min(T[q].min() for q in xb_seg(s)[i])) for i in(2,3,4,5)]+[v(T[own(s,'finger1')].min())] for s in('.R','.L')]; w+=['a hand off the edge']*bool(max(max(q) for q in k['fingers on top, thumb under'])>.35)
        for s in('.R','.L'): q=P[IDX['wrist'+s]]; w+=[f'hand{s} moves']*bool(np.linalg.norm(q-_at.setdefault(s,q.copy()))>.15); f=X[own(s,'finger2','finger3','finger4','finger5')]; t=X[own(s,'finger1')]; w+=['fingers not over the top'+s]*bool((f[:,1]>FL+TW_H-.4).mean()<.3)+['thumb not under'+s]*bool(t[:,1].min()>FL+TW_H-TW_T+.3)
    if rep or mv=='twhips' and u==1: k['the rest of him above the floor']=v(y[~own('','foot','toe','lowerleg')].min()); w+=['touches the floor']*bool(k['the rest of him above the floor']<1.)
    if mv=='twrow' and u==1: w+=['chest not at the edge']*bool(k['body']>.6)
    for s in('.R','.L'):
        F_=own(s,'foot'); r=RESTB[F_][:,0]; h=[v(y[F_][q].min()) for q in(r<r.min()+7,r>r.max()-10)]; k['heel, toes'+s]=h; flat=rep or mv=='twhips' or mv=='twknees' and u==1; w+=['foot off the floor'+s]*bool(min(h)>.5)+['foot not flat'+s]*bool(flat and max(h)>.6)
        if flat: q=P[IDX['foot'+s]]; w+=[f'foot{s} moves']*bool(np.linalg.norm(q-_at.setdefault('f'+s,q.copy()))>.05)
    tr=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if own('','root','pelvis','spine','upperleg')[q].all()]); k['forearms from him']=[v(xb_near(tr,X[own(s,'lowerarm','wrist','meta','finger')]).min()) for s in('.R','.L')]; w+=['a forearm in him']*bool(min(k['forearms from him'])<-.3)
    bad+=len(w); print('LOG',mv,round(float(u),3),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('twrow',21),('twsag',9),('twlie',25),('twknees',13),('twhips',9)):
    for u in np.linspace(0,1,n): tw_check(mv,float(u))
def bar_check(mv,u,_at={}):      # the barbell deadlift: the plates stand exactly on the floor or are plainly off it, never in it; the bar level, over the middle of his feet and never off that line; neither it nor a plate in him (his thighs give a little when he stands with it); it stays close to his legs; both hands shut round it (open ones may brush it); both feet flat and still, but while they step; his head and trunk nowhere near his arms' way
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); q=pr[0]; g=bbl_near(X,*q[1:]); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}; held=mv in('dlbpull','dlbset','dlbfault') or mv=='dlbreach' and u==1; down=mv in('dlbreach','dlbstep','dlbset') or u==1 and mv=='dlbpull' or u==0 and mv=='dlbfault'; low=bbl_low(q); r=RESTB[:,0]
    k['plates over the floor']=round(low,3); w+=['plates']*bool(abs(low)>.01 if down else low<.3); w+=['bar not level']*bool(abs(q[2][1])>1e-3 or abs(q[2][0])>1e-3); w+=['bar off its line']*bool(abs(q[1][0]-DLB_X)>.01 or abs(q[1][2])>.01)
    for s in('.R','.L'):
        h=own(s,'wrist','meta','finger'); v=float(g[h].min()); k['hand'+s]=round(v,2); w+=['hand'+s]*bool(v<-.5 or held and v>.1)
        if held: t=[round(float(g[own(s,f'finger{i}')].min()),2) for i in range(1,6)]; k['fingers'+s]=t; w+=['finger off the bar'+s]*bool(max(t[:4])>.3)
        m=own(s,'foot'); z=r-r[m].min(); f=[round(float(X[m&n][:,1].min()-FL),2) for n in(z<6,z>14)]; k['foot'+s]=f; steps=mv=='dlbstep' and u<1; w+=['foot'+s]*bool(min(f)<-.3 or not steps and max(f)>.3); w+=['foot moved'+s]*bool(not steps and np.linalg.norm(P[IDX['foot'+s]]-_at.setdefault(s,pose('dlbpull',0.)[1][IDX['foot'+s]]))>.05)
    b=~HANDS; k['bar to him']=round(float(g[b].min()),2); w+=['bar in him']*bool(k['bar to him']<(-.35 if mv=='dlbpull' and u<.05 else 0)); w+=['bar far from his legs']*bool(mv in('dlbpull','dlbset') and k['bar to him']>2.8); k['plate to him']=round(float(BBL_IN-np.abs(X[:,2]).max()),1); w+=['plate in him']*bool(k['plate to him']<5)
    k['hands to legs']=round(min(float(np.linalg.norm(X[own(s,'upperleg','lowerleg')]-a,axis=1).min()) for s in('.R','.L') for a in X[own(s,'wrist','meta','finger','lowerarm')][::4]),1); w+=['arm in his leg']*bool(k['hands to legs']<.15)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('dlbstep',9),('dlbreach',21),('dlbset',3),('dlbpull',21),('dlbfault',5)):
    for u in np.linspace(0,1,n): bar_check(mv,float(u))
def bbrw_check(mv,u,_at={}):      # the barbell bent-over row: nothing but his arms and shoulder blades moves in the rep; the bar level, both hands shut round it, clear of his knees and thighs all the way and just touching his lower ribs at the top, never in him; the plates off the floor but before he lifts it; both feet flat and still; his arms clear of his sides
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); c,ax,_=pr[0][1:]; g=bbl_near(X,c,ax); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}; low=bbl_low(pr[0]); r=RESTB[:,0]; top=mv in('bbrwrow','bbrwfault') and u==1
    k['plates over the floor']=round(low,2); w+=['plates']*bool(abs(low)>.01 if (mv,u)==('bbrwlift',0.) else low<.3); w+=['bar not level']*bool(abs(ax[1])>1e-3 or abs(ax[0])>1e-3 or abs(c[2])>.01)
    for s in('.R','.L'):
        v=float(g[own(s,'wrist','meta','finger')].min()); f=[round(float(g[own(s,f'finger{i}')].min()),2) for i in range(1,6)]; k['hand'+s]=round(v,2); k['fingers'+s]=f; w+=['hand'+s]*bool(not -.6<=v<=.1); w+=['finger off the bar'+s]*bool(max(f[:4])>.45)
        m=own(s,'foot'); z=r-r[m].min(); f=[round(float(X[m&n][:,1].min()-FL),2) for n in(z<6,z>14)]; k['foot'+s]=f; w+=['foot'+s]*bool(min(f)<-.3 or max(f)>.3); w+=['foot moved'+s]*bool(np.linalg.norm(P[IDX['foot'+s]]-_at.setdefault(s,pose('bbrwrow',0.)[1][IDX['foot'+s]]))>.05)
    b=own('','root','pelvis','spine','upperleg','lowerleg')&~own('','lowerarm'); T=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if b[q].all()]); far=lambda q:(lambda v,n:float(np.linalg.norm(v)*(-1. if v@n<-.7*np.linalg.norm(v) else 1.)))(*(lambda h:(np.array(q)-np.array(h[0]),np.array(h[1])))(T.find_nearest(Vector(q))))
    gap=min(far(c+[0,0,z]) for z in np.arange(-26,26.1,1.))-BBL_SHAFT; k['bar to him']=round(gap,2); w+=['bar in him']*bool(gap<-.4); w+=['bar not at his ribs']*bool(top and gap>.4); w+=['bar far from him']*bool(gap>(10. if mv!='bbrwfault' else 13.)); k['plate to him']=round(float(BBL_IN-np.abs(X[:,2]).max()),1); w+=['plate in him']*bool(k['plate to him']<5)
    a=min(far(x) for s in('.R','.L') for x in X[own(s,'lowerarm','wrist','meta','finger')][::5]); k['forearms to him']=round(a,1); w+=['a forearm in him']*bool(a<-.3)
    if mv=='bbrwrow': still=[n for n in IDX if not n.endswith(('.R','.L')) or n.startswith(('upperleg','lowerleg','foot','toe','pelvis'))]; D0,P0,_=pose(mv,0.); d=max(float(np.abs(P[IDX[n]]-P0[IDX[n]]).max()) for n in still); e=max(float(np.abs(D[n]-D0[n]).max()) for n in still if n in D and n in D0); k['body moves']=round(d,6); w+=['more than his arms moves']*bool(d>1e-6 or e>1e-6)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('bbrwlift',13),('bbrwhinge',9),('bbrwrow',21),('bbrwfault',11)):
    for u in np.linspace(0,1,n): bbrw_check(mv,float(u))
BBSQ_MOVES=(('bbsqrep',21),('bbsqfault',11),('bbsqoff',25),('bbsqset',11),('bbsqduck',41),('bbsqgrip',21),('bbsqsqueeze',5),('bbsqhooks',3),('bbsqarms',5),('bbsqload',5))
def bbsq_check(mv,u,_at={}):      # the barbell back squat: the bar level; on his back it lies on the muscle, never on the bone of his neck, no deeper in than flesh gives, and never leaves the line over the middle of his feet; in the hooks it does not move, and nothing of him is in it on his way under it; every finger round it; both feet flat and still, but while one steps; it clears the lips of the hooks before it leaves them and stays over the safety arms; no part of him, and no plate, in the rack; his forearms and hands clear of his head and trunk
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}; v=lambda x:round(float(x),2); bar=[p for p in pr if p[0]=='bblbar']; rk=[p for p in pr if p[0]=='rack'][0]; T=D['spine01']; xr=BBSQ_X+BBSQ_BACK
    on=mv in('bbsqrep','bbsqfault','bbsqoff','bbsqset','bbsqarms'); held=on or mv in('bbsqsqueeze','bbsqduck') or mv=='bbsqgrip' and u==1
    if bar:
        c,ax,r=bar[0][1:]; g=bbl_near(X,c,ax,r); arm_=own('','wrist','meta','finger','lowerarm'); k['bar to him']=v(g[~arm_].min()); shelf=on or mv=='bbsqduck' and u==1; w+=['bar not on his back']*bool(shelf and not -.05<=k['bar to him']<=.15); w+=['bar in him']*bool(k['bar to him']<-.05); w+=['bar not level']*bool(abs(ax[0])+abs(ax[1])>1e-3)
        if shelf: Y=_bbsq_df(D,P); deep=-bbl_near(armpit(D,P,ws_blades(D,P,su_thin(D,P,su_hips(D,P,Y)))),c,ax,r)[~arm_].min(); neck=(T.T@(P[IDX['neck01']]-c))[1]; k['deep in the muscle']=v(deep); k['below the neck bone']=v(neck); w+=['too deep in him']*bool(deep>2.2); w+=['on his neck']*bool(neck<4)
        if mv in('bbsqrep','bbsqfault','bbsqset','bbsqarms') or mv=='bbsqoff' and u in(0,1): t=xr if (mv,u)==('bbsqoff',0) else BBSQ_X; k['off its line']=v(c[0]-t); w+=['bar off its line']*bool(abs(c[0]-t)>(1.2 if mv=='bbsqset' else .3 if mv!='bbsqfault' else BBSQ_DRIFT+.1))
        if not on: w+=['bar not in the hooks']*bool(np.linalg.norm(c-bbsq_hooked())>.01)
        a,h=rck_bar(bar[0],rk); k['over the safety arms']=v(a); w+=['on the safety arms']*bool(a<3)
        if on and c[0]<xr-.25 and c[0]>xr-3.6-BBL_SHAFT-.3: k['over the hooks\' lips']=v(h); w+=['caught by the hooks']*bool(h<.3)
        for s in('.R','.L'):
            h_=own(s,'wrist','meta','finger'); sk=su_skin(s); vs=sk['v']; far=sk['L'][:,0]>12.5; t=[v(g[own(s,'finger1')].min())]+[v(g[vs][sk['f'][i]['m'][vs]&far].min()) for i in range(2,6)]; m=v(g[h_].min()); k['hand'+s]=m; w+=['bar in the hand'+s]*bool(m<-.6)
            if held: k['fingers'+s]=t; w+=['finger off the bar'+s]*bool(max(t)>.35)
        k['plates to the rack']=v(BBL_IN+BBL_LIP[1]-RCK_Z-RCK_TUBE)
    k['him to the rack']=v(rck_near(X,rk).min()); w+=['in the rack']*bool(k['him to the rack']<1)
    for s in('.R','.L'):
        m=own(s,'foot'); r_=RESTB[:,0]; z=r_-r_[m].min(); f=[v(X[m&n][:,1].min()-FL) for n in(z<6,z>14)]; k['foot'+s]=f; steps=mv in('bbsqoff','bbsqset','bbsqduck') and 0<u<1; w+=['foot'+s]*bool(min(f)<-.3 or not steps and max(f)>.3); w+=['foot moved'+s]*bool(not steps and np.linalg.norm(P[IDX['foot'+s]]-_at.setdefault((mv,s,u if mv in('bbsqoff','bbsqset','bbsqduck') else 0),P[IDX['foot'+s]].copy()))>.05)
    tr=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if own('','root','pelvis','spine','upperleg','neck','head')[q].all()]); k['forearms from him']=[v(xb_near(tr,X[own(s,'lowerarm','wrist','meta','finger')]).min()) for s in('.R','.L')]; w+=['a forearm in him']*bool(min(k['forearms from him'])<-.3)
    bad+=len(w); print('LOG',mv,round(float(u),3),k,'OFF: '+', '.join(w) if w else '')
for mv,n in BBSQ_MOVES:
    for u in np.linspace(0,1,n): bbsq_check(mv,float(u))
def lx_check(mv,u,_at={}):      # the leg extension: his seat, thighs and back on the pads and never deep in them; both knees on the line the lever turns about; the roller just touching both shins, just above the ankles; both hands shut round the handles (or lying on his thighs) and nothing of him in the machine; his feet clear of the floor; the stack up by what the lever has turned, never touching in a rep; nothing but his legs and the lever moves in a rep
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}; q=pr[0][1]; by=lambda m:[p for p in q if p[-1]==m or p[0]=='box' and p[4]==m]; near=lambda m,Y:np.min([gym_near(Y,p) for p in by(m)],0); shift,a,r,bend=D['lx'][:4]; K=lx_pivot(); c,e,m=lx_seat(); b,n=ip_dir(LX_BACK); soft=~HANDSB
    far=max(float(np.linalg.norm((P[IDX['lowerleg01'+s]]-K)[:2])) for s in('.R','.L')); k['knees off the pivot']=round(far,3); w+=['knees off the pivot']*bool(abs(far-abs(shift))>.05)
    Y=X-c; d=near('gympad',X); k['deepest in a pad']=round(float(d.min()),2); w+=['sunk in a pad']*bool(d.min()<-LX_GIVE-.25)
    f=Y@e; on={'seat':soft&(f<12)&own('','root','pelvis','upperleg01'),'thighs':soft&(f>18)&(f<LX_LONG-3)&own('','upperleg'),'back':soft&own('','spine','root')}
    for g,z in on.items(): v=float(near('gympad',X[z]).min()); k[g]=round(v,2); w+=[g+' off its pad']*bool(v>.1)
    for s in('.R','.L'):
        v=float(near('gymroll',X[own(s,'lowerleg','foot','toe')]).min()); k['shin'+s]=round(v,2); w+=['shin'+s]*bool(not -.6<=v<=.15); A,J_=P[IDX['foot'+s]],P[IDX['lowerleg01'+s]]; o=float((A-lx_roller(a,r))@unit(A-J_)); k['pad above the ankle'+s]=round(o,1); w+=['pad not just above the ankle'+s]*bool(mv not in('lxfit','lxpad') and not 6<=o<=12)
        h=own(s,'wrist','meta','finger'); t=min(float(gym_near(X[h],p).min()) for p in by('gymgrip') if p[0]=='turned'); k['hand'+s]=round(t,2); held=mv not in('lxfit','lxpad','lxgrab') or mv=='lxgrab' and u==1; w+=['hand'+s]*bool(t<-1.2 or held and t>.1)
        if held: z=[round(min(float(gym_near(X[own(s,f'finger{i}')],p).min()) for p in by('gymgrip') if p[0]=='turned'),2) for i in range(1,6)]; k['fingers'+s]=z; w+=['finger off the handle'+s]*bool(max(z[:4])>.45)
        T=BVHTree.FromPolygons([tuple(x) for x in X],[g for g in quadsB.tolist() if own('','root','pelvis','spine','upperleg','lowerleg')[g].all()]); z=[]
        for x in X[own(s,'lowerarm','wrist','meta','finger')][::4]: g,nn,_,_=T.find_nearest(Vector(x)); v=x-np.array(g); z.append(float(np.linalg.norm(v)*(-1. if v@np.array(nn)<-.7*np.linalg.norm(v) else 1.)))
        k['arm to him'+s]=round(min(z),2); w+=['arm in him'+s]*bool(min(z)<-.3); w+=['hand off his thigh'+s]*bool((mv in('lxfit','lxpad') or mv=='lxgrab' and u==0) and min(z)>.5)
    v=near('gymgrip',X)>.05; v=min(float(gym_near(X[v],p).min()) for p in q if (p[4] if p[0]=='box' else p[-1]) in('gymframe','gymsteel','gymcable','gymstack')); k['frame to him']=round(v,2); w+=['in the frame']*bool(v<-.15)
    v=float(X[:,1].min()-FL); k['feet over the floor']=round(v,1); w+=['feet on the floor']*bool(v<3)
    y=sorted((p[1][1] for p in q if p[0]=='box' and p[4]=='gymstack'),reverse=True); g=max(p_-n_ for p_,n_ in zip(y,y[1:]))-GYM_ST['thick']-GYM_ST['gap']; k['stack apart']=round(float(g),2); w+=['stack out of step']*bool(abs(g-np.radians(a-LX_TURN[0])*LX_CAM)>.01); w+=['weights touch']*bool(mv in('lxrep','lxout','lxfix') and g<1.5)
    if mv in('lxrep','lxlift'): still=[n for n in IDX if not n.startswith(('upperleg','lowerleg','foot','toe'))]; P0=_at.setdefault(mv,pose(mv,0.)[1]); z=max(float(np.abs(P[IDX[n]]-P0[IDX[n]]).max()) for n in still); k['body moves']=round(z,6); w+=['more than his legs moves']*bool(z>1e-6)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('lxrep',21),('lxlift',5),('lxfit',9),('lxpad',9),('lxgrab',25),('lxout',13),('lxfix',7)):
    for u in np.linspace(0,1,n): lx_check(mv,float(u))
BNP_MOVES=(('bnprep',21),('bnpflare',11),('bnpoff',21),('bnpback',21),('bnpgrip',21),('bnplie',31),('bnphooks',3),('bnparms',3),('bnpblades',5))
def bnp_check(mv,u,_at={}):      # the barbell bench press: the bar level; it touches his chest at the bottom, in the middle, and is in no part of him anywhere on its way; every finger round it; head, shoulder blades and seat on the bench and both feet flat and still through every rep; the bar clears the lips of the hooks both ways, lies on them or touches the uprights but is never in them, and stays over the safety arms; no part of him in the rack or in the bench's side; his forearms and hands clear of his head and trunk
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}; v=lambda x:round(float(x),2); bar=[p for p in pr if p[0]=='bblbar']; rk=[p for p in pr if p[0]=='rack'][0]; a_,b_,wd=BNP_PAD; top=bnp_y()
    lying_=mv!='bnplie' or u==1; held=mv not in('bnplie','bnphooks','bnpgrip') or mv=='bnpgrip' and u==1; hung=mv in('bnpgrip','bnplie')
    if bar:
        c,ax,r=bar[0][1:]; g=bbl_near(X,c,ax,r); k['bar to him']=v(g[~own('','wrist','meta','finger')].min()); w+=['bar in him']*bool(k['bar to him']<-.05); w+=['bar not level']*bool(abs(ax[0])+abs(ax[1])>1e-3); w+=['bar not in the hooks']*bool(hung and np.linalg.norm(c-bnp_hung())>.01)
        if (mv,u)==('bnprep',0) or mv=='bnparms': w+=['bar not on his chest']*bool(k['bar to him']>.12)
        a,h=rck_bar(bar[0],rk); k['over the safety arms']=v(a); w+=['on the safety arms']*bool(a<2.5)
        if BNP_HX+.25<c[0]<BNP_HX+3.6+BBL_SHAFT+.3: k['over the hooks\' lips']=v(h); w+=['caught by the hooks']*bool(h<.3)
        q=np.array([[c[0],c[1],z] for z in np.linspace(RCK_Z-RCK_TUBE,RCK_Z+RCK_TUBE,9)]); k['bar to the rack']=v(rck_near(q,rk).min()-BBL_SHAFT); w+=['bar in the rack']*bool(k['bar to the rack']<-.06)
        if mv=='bnpback' and .56<=u<=.64: k['to the uprights']=v(c[0]-BNP_HX+BNP_TOUCH); w+=['uprights not touched']*bool(abs(k['to the uprights'])>.15)
        for s in('.R','.L'):
            h_=own(s,'wrist','meta','finger'); sk=su_skin(s); vs=sk['v']; far=sk['L'][:,0]>12.5; t=[v(g[own(s,'finger1')].min())]+[v(g[vs][sk['f'][i]['m'][vs]&far].min()) for i in range(2,6)]; m=v(g[h_].min()); k['hand'+s]=m; w+=['bar in the hand'+s]*bool(m<-.6)
            if held: k['fingers'+s]=t; w+=['finger off the bar'+s]*bool(max(t)>.35)
    k['him to the rack']=v(rck_near(X,rk).min()); w+=['in the rack']*bool(k['him to the rack']<1)
    on=(np.abs(X[:,2])<wd)&(X[:,0]>a_)&(X[:,0]<b_)
    for n,b in(('head',('head',)),('upper back',('spine01','spine02')),('seat',('root','pelvis','upperleg01'))):
        d=v(X[own('',*b)&on][:,1].min()-top); k[n]=d; w+=[n+' off the bench']*bool(d>.15 and(lying_ or n=='seat')); w+=[n+' in the bench']*bool(d<-.75)
    q=X[(np.abs(X[:,2])<wd-.5)&(X[:,0]>a_+.5)&(X[:,0]<b_-.5)]; m=int(((q[:,1]<top-1)&(q[:,1]>top-7.5)).sum()); w+=['%d points in the pad'%m]*bool(m)
    for s in('.R','.L'):
        m=own(s,'foot'); r_=RESTB[:,0]; z=r_-r_[m].min(); f=[v(X[m&n][:,1].min()-FL) for n in(z<6,z>14)]; k['foot'+s]=f; w+=['foot'+s]*bool(min(f)<-.3 or max(f)>.3); w+=['foot moved'+s]*bool(np.linalg.norm(P[IDX['foot'+s]]-_at.setdefault(s,P[IDX['foot'+s]].copy()))>.05)
    tr=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if own('','root','pelvis','spine','upperleg','neck','head')[q].all()]); k['forearms from him']=[v(xb_near(tr,X[own(s,'lowerarm','wrist','meta','finger')]).min()) for s in('.R','.L')]; w+=['a hand or forearm in him']*bool(min(k['forearms from him'])<(-1.4 if mv=='bnplie' and u<.4 else -.3))      # sat, his hands rest on his thighs: as a palm settles into the flesh
    bad+=len(w); print('LOG',mv,round(float(u),3),k,'OFF: '+', '.join(w) if w else '')
for mv,n in BNP_MOVES:
    for u in np.linspace(0,1,n): bnp_check(mv,float(u))
def lc_check(mv,u,_at={}):      # the seated leg curl: his seat and back on the pads and never deep in them (but in the mistake, where both come away); both knees on the line the lever turns about; the roller just touching the backs of both legs, just above the ankles, and clear of the seat and the frame; the thigh pad on both thighs once it is lowered, clear of them before; both hands shut round the handles, and nothing of him in the machine; his feet clear of the floor; the stack up by what the lever has turned, never touching in a rep; nothing but his legs moves in a rep
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}; q=pr[0][1]; mat=lambda p:p[4] if p[0]=='box' else p[-1]; by=lambda m:[p for p in q if mat(p)==m]; near=lambda m,Y:np.min([gym_near(Y,p) for p in by(m)],0); shift,a,r,bend,off,lift,_s=D['lc']; K=lc_pivot(); c,e,m=lc_seat(); soft=~HANDSB; tp=max(by('gympad'),key=lambda p:p[1][1] if p[2][2]>16.5 and p[2][0]<9 else -9e9); pads=[p for p in by('gympad') if p is not tp]; v2=lambda x:round(float(x),2); right=mv in('lcrep','lccurl') or mv=='lcfix' and u==1
    far=max(float(np.linalg.norm((P[IDX['lowerleg01'+s]]-K)[:2])) for s in('.R','.L')); k['knees off the pivot']=v2(far); w+=['knees off the pivot']*bool(not off and abs(far-abs(shift))>.05); k['bent']=v2(bend); w+=['knee past straight']*bool(bend<4)
    d=np.min([gym_near(X,p) for p in pads],0); k['deepest in a pad']=v2(d.min()); w+=['sunk in a pad']*bool(d.min()<-LC_GIVE-.3)
    for g,z in{'seat':soft&own('','root','pelvis','upperleg01'),'back':soft&own('','spine','root')}.items(): v=float(np.min([gym_near(X[z],p) for p in(pads[:1] if g=='seat' else pads[1:])],0).min()); k[g]=v2(v); w+=[g+' off its pad']*bool(not off and v>.1); w+=[g+' still on its pad']*bool(mv=='lcout' and u==1 and v<1.5)
    for s in('.R','.L'):
        v=float(gym_near(X[own(s,'upperleg','lowerleg')],tp).min()); k['thigh pad'+s]=v2(v); w+=['thigh pad'+s]*bool(not -LC_GIVE-.35<=v<=.1 if right or mv=='lclow' and u==1 else v<-LC_GIVE-.35)
        v=float(near('gymroll',X[own(s,'lowerleg','foot','toe')]).min()); k['leg on the roller'+s]=v2(v); w+=['leg on the roller'+s]*bool(not -.6<=v<=.15); A,J_=P[IDX['foot'+s]],P[IDX['lowerleg01'+s]]; o=float((A-lc_roller(a,r))@unit(A-J_)); k['roller above the ankle'+s]=round(o,1); w+=['roller not just above the ankle'+s]*bool(mv not in('lcfit','lcpad') and not (1 if off else 4)<=o<=12)
        h=own(s,'wrist','meta','finger'); g_=[p for p in by('gymgrip') if p[0]=='turned']; t=min(float(gym_near(X[h],p).min()) for p in g_); z=[v2(min(float(gym_near(X[own(s,f'finger{i}')],p).min()) for p in g_)) for i in range(1,6)]; k['hand'+s]=v2(t); k['fingers'+s]=z; w+=['hand'+s]*bool(t<-1.2 or t>.1); w+=['finger off the handle'+s]*bool(max(z[:4])>.45)
        T=BVHTree.FromPolygons([tuple(x) for x in X],[g for g in quadsB.tolist() if own('','root','pelvis','spine','upperleg','lowerleg')[g].all()]); z=[]
        for x in X[own(s,'lowerarm','wrist','meta','finger')][::4]: g,nn,_,_=T.find_nearest(Vector(x)); v=x-np.array(g); z.append(float(np.linalg.norm(v)*(-1. if v@np.array(nn)<-.7*np.linalg.norm(v) else 1.)))
        k['arm to him'+s]=v2(min(z)); w+=['arm in him'+s]*bool(min(z)<-.3); v=float(gym_near(X[own('','root','pelvis','spine')],tp).min()); k['belly to the thigh pad']=v2(v); w+=['belly in the thigh pad']*bool(v<-.1 and s=='.R'); v=float(gym_near(X[own(s,'lowerarm','wrist','meta','finger')],tp).min()); k['hand to the thigh pad'+s]=v2(v); w+=['hand in the thigh pad'+s]*bool(v<-.1)
    v=near('gymgrip',X)>.05; v=min(float(gym_near(X[v],p).min()) for p in q if mat(p) in('gymframe','gymsteel','gymcable','gymstack')); k['frame to him']=v2(v); w+=['in the frame']*bool(v<-.15)
    L=np.linspace(-1,1,9)*LC_ROLL[2]/2; g=np.arange(0,2*np.pi,.2); R_=np.array([lc_roller(a,r)+[LC_ROLL[1]*np.cos(t),LC_ROLL[1]*np.sin(t),z] for t in g for z in L]); v=min(float(gym_near(R_,p).min()) for p in q if p[0]=='box'); k['roller to the seat and the frame']=v2(v); w+=['roller in the machine']*bool(v<.3)
    v=float(X[:,1].min()-FL); k['feet over the floor']=round(v,1); w+=['feet on the floor']*bool(v<8)
    y=sorted((p[1][1] for p in q if p[0]=='box' and p[4]=='gymstack'),reverse=True); g=max(p_-n_ for p_,n_ in zip(y,y[1:]))-GYM_ST['thick']-GYM_ST['gap']; k['stack apart']=v2(g); w+=['stack out of step']*bool(abs(g-np.radians(LC_TURN[0]-a)*LC_CAM)>.01); w+=['weights touch']*bool(mv in('lcrep','lcout','lcfix') and g<1.5)
    if mv in('lcrep','lccurl'): still=[n for n in IDX if not n.startswith(('upperleg','lowerleg','foot','toe'))]; P0=_at.setdefault(mv,pose(mv,0.)[1]); z=max(float(np.abs(P[IDX[n]]-P0[IDX[n]]).max()) for n in still); k['body moves']=round(z,6); w+=['more than his legs moves']*bool(z>1e-6)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('lcrep',21),('lccurl',5),('lcfit',9),('lcpad',9),('lcpin',3),('lclow',9),('lcout',13),('lcfix',9)):
    for u in np.linspace(0,1,n): lc_check(mv,float(u))
OBP_MOVES=(('obprep',41),('obpdrift',21),('obpsqueeze',9),('obphooks',5),('obpgrip',21),('obpin',31),('obpoff',31),('obpset',21))
def obp_check(mv,u,_at={}):      # the barbell overhead press: the bar level; at his chest it lies on him and is in no part of him, and everywhere on its way past his face it keeps its distance; every finger round it; both feet flat and still, but while one steps; his knees do not move in a rep; the bar clears the lips of the hooks and lies in them until then; nothing of him, and no plate, in the rack; his forearms and hands clear of his head and trunk
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}; v=lambda x:round(float(x),2); bar=[p for p in pr if p[0]=='bblbar']; rk=[p for p in pr if p[0]=='rack']; hung=mv in('obpgrip','obpin') or (mv,u)==('obpoff',0); step=mv in('obpoff','obpset','obpin')
    if bar:
        c,ax,r=bar[0][1:]; g=bbl_near(X,c,ax,r); hd,bd=(g[own('',*b)].min() for b in(('head','neck'),('spine','shoulder','clavicle','upperarm','lowerarm','pelvis','root','upperleg'))); k['bar to his head']=v(hd); k['bar to him']=v(bd); w+=['bar too near his face']*bool(hd<.9); w+=['bar in him']*bool(bd<-.15); w+=['bar not level']*bool(abs(ax[0])+abs(ax[1])>1e-3); w+=['bar not in the hooks']*bool(hung and np.linalg.norm(c-obp_hung())>.02)
        if mv in('obpoff','obpset','obpsqueeze') or (mv,u) in(('obprep',0),('obpdrift',0),('obpin',1)): w+=['bar not on his chest']*bool(bd>.2)
        if rk:
            h=rck_bar(bar[0],rk[0])[1]; k['over the hooks\' lips']=v(h); w+=['caught by the hooks']*bool(not hung and obp_hung()[0]-3.6-BBL_SHAFT-.3<c[0]<obp_hung()[0]-.25 and h<.3); q=np.array([[c[0],c[1],z] for z in np.linspace(RCK_Z-RCK_TUBE,RCK_Z+RCK_TUBE,9)]); w+=['bar in the rack']*bool(rck_near(q,rk[0]).min()-BBL_SHAFT<-.06)
        for s in('.R','.L'):
            h_=own(s,'wrist','meta','finger'); sk=su_skin(s); vs=sk['v']; far=sk['L'][:,0]>12.5; t=[v(g[own(s,'finger1')].min())]+[v(g[vs][sk['f'][i]['m'][vs]&far].min()) for i in range(2,6)]; m=v(g[h_].min()); k['hand'+s]=m; w+=['bar in the hand'+s]*bool(m<-.6)
            if mv!='obpgrip' or u==1: k['fingers'+s]=t; w+=['finger off the bar'+s]*bool(max(t)>.35)
    if rk: k['him to the rack']=v(rck_near(X,rk[0]).min()); w+=['in the rack']*bool(k['him to the rack']<1)
    f0=[]
    for s in('.R','.L'):
        m=own(s,'foot'); r_=RESTB[:,0]; z=r_-r_[m].min(); f=[v(X[m&n][:,1].min()-FL) for n in(z<6,z>14)]; f0.append(min(f)); k['foot'+s]=f; w+=['foot in the floor'+s]*bool(min(f)<-.4)
        if not step: w+=['foot'+s]*bool(max(f)>.3); w+=['foot moved'+s]*bool(np.linalg.norm(P[IDX['foot'+s]]-_at.setdefault((mv,s),P[IDX['foot'+s]].copy()))>.05)
        if mv in('obprep','obpdrift'): j=P[IDX['lowerleg01'+s]]; d=v(np.linalg.norm(j-_at.setdefault(('knee',s),j.copy()))); k['knee moved'+s]=d; w+=['knee not still'+s]*bool(d>.8)
    w+=['both feet off the floor']*bool(min(f0)>.4)
    tr=BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if own('','root','pelvis','spine','upperleg','neck','head')[q].all()]); k['forearms from him']=[v(xb_near(tr,X[own(s,'lowerarm','wrist','meta','finger')]).min()) for s in('.R','.L')]; w+=['a hand or forearm in him']*bool(min(k['forearms from him'])<-.3)
    bad+=len(w); print('LOG',mv,round(float(u),3),k,'OFF: '+', '.join(w) if w else '')
for mv,n in OBP_MOVES:
    for u in np.linspace(0,1,n): obp_check(mv,float(u))
def lpd_check(mv,u,_at={}):      # the lat pulldown: his seat on the pad, never deep in it; the thigh rollers snug on both thighs once they are down, clear of them before; both hands shut round the bar and nothing else of him in it; the bar past his face, never behind his neck, and just off his upper chest at the bottom; his arms clear of his body; nothing of him in the frame or the cable; both feet flat on the floor; the cable always the same length, the stack up by just as much as it is pulled, never touching in a rep; nothing but his arms moves in a rep
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}; q=pr[0][1]; mat=lambda p:p[4] if p[0]=='box' else p[-1]; by=lambda m:[p for p in q if mat(p)==m]; near=lambda m,Y:np.min([gym_near(Y,p) for p in by(m)],0); v2=lambda x:round(float(x),2); c=D['lpd'][:3]; lift,_u,g=D['lpd'][3:]; soft=~HANDSB; seated=mv not in('lpdgrip','lpdsit') or mv=='lpdsit' and u==1; pull=mv in('lpdrep','lpdswing')
    v=float(near('gympad',X).min()); k['seat']=v2(v); w+=['sunk in the seat']*bool(v<-2*LPD_GIVE-.1); w+=['off the seat']*bool(seated and v>.1)
    for s in('.R','.L'):
        v=float(near('gymroll',X[own(s,'upperleg','lowerleg')]).min()); k['roller'+s]=v2(v); w+=['roller in his thigh'+s]*bool(v<-LPD_GIVE-.3); w+=['roller off his thigh'+s]*bool(seated and lift==0 and v>.1); w+=['roller not clear'+s]*bool(lift>LPD_HIGH-.1 and v<4)
        h=own(s,'wrist','meta','finger'); t=float(near('gymsteel',X[h]).min()); z=[v2(near('gymsteel',X[own(s,f'finger{i}')]).min()) for i in range(1,6)]; k['hand'+s]=v2(t); k['fingers'+s]=z; w+=['hand in the bar'+s]*bool(t<-1.2); w+=['finger off the bar'+s]*bool(g==1 and max(z[:4])>.45)
        T=BVHTree.FromPolygons([tuple(x) for x in X],[f for f in quadsB.tolist() if own('','root','pelvis','spine','neck','head','upperleg','lowerleg')[f].all()]); z=[]
        for x in X[own(s,'lowerarm','wrist','meta','finger')][::4]: n_,nn,_,_=T.find_nearest(Vector(x)); d=x-np.array(n_); z.append(float(np.linalg.norm(d)*(-1. if d@np.array(nn)<-.7*np.linalg.norm(d) else 1.)))
        k['arm to him'+s]=v2(min(z)); w+=['arm in him'+s]*bool(min(z)<-.1); f=X[own(s,'foot','toe')]; v=float(f[:,1].min()-FL); k['sole'+s]=v2(v); w+=['sole'+s]*bool(abs(v)>.35)
    bar=[p for p in by('gymsteel') if p[0]=='tube'] or by('gymsteel'); face=own('','head','neck','eye','jaw','tongue'); v=min(float(gym_near(X[face],p).min()) for p in bar); k['bar to his head']=v2(v); w+=['bar too near his face']*bool(v<2.2); r=own('','root','pelvis','spine','breast','clavicle','shoulder','upperarm'); v=min(float(gym_near(X[r],p).min()) for p in bar); k['bar to his body']=v2(v); w+=['bar in his body']*bool(v<.5); w+=['bar not at his chest']*bool(mv=='lpdrep' and u==1 and v>4); v=float(c[0]-P[IDX['neck01']][0]); k['bar ahead of his neck']=v2(v); w+=['bar behind his neck']*bool(pull and v<5)
    v=min(float(gym_near(X[soft],p).min()) for p in q if mat(p) in('gymframe','gymsteel','gymcable','gymstack')); k['frame to him']=v2(v); w+=['in the frame']*bool(v<-.15)
    C,_d,rise=lpd_cable(c); L=float(np.linalg.norm(np.diff(C,axis=0),axis=1).sum())+GYM_EYE; k['cable']=v2(L); L0=_at.setdefault('cable',L); w+=['cable not the same length']*bool(abs(L-L0)>.25)
    y=sorted((p[1][1] for p in q if p[0]=='box' and p[4]=='gymstack'),reverse=True); v=max(a-b for a,b in zip(y,y[1:]))-GYM_ST['thick']-GYM_ST['gap']; k['stack apart']=v2(v); w+=['stack out of step']*bool(abs(v-rise)>.05); w+=['weights touch']*bool(pull and v<1.5)
    if mv=='lpdrep': still=[n for n in IDX if n.startswith(('root','pelvis','spine','neck','head','upperleg','lowerleg','foot','toe'))]; P0=_at.setdefault(mv,pose(mv,0.)[1]); z=max(float(np.abs(P[IDX[n]]-P0[IDX[n]]).max()) for n in still); k['body moves']=round(z,6); w+=['more than his arms moves']*bool(z>1e-6)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('lpdrep',21),('lpdlean',5),('lpdset',9),('lpdgrip',13),('lpdsit',13),('lpdswing',21)):
    for u in np.linspace(0,1,n): lpd_check(mv,float(u))
def chp_check(mv,u,_at={}):      # the machine chest press: his seat on the seat and his back on the pad, never deep in them (sat up or with his shoulders forward, his back may be off); both hands shut round the handles once he has them, palms not through them, and clear of them before; nothing of him in the machine or in himself; both feet flat and still; the handles level with the middle of his chest once the seat is right; the stack up by what the arms have turned, never touching in a rep; nothing but his arms moves in a rep
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}; q=pr[0][1]; mat=lambda p:p[4] if p[0]=='box' else p[-1]; by=lambda m:[p for p in q if mat(p)==m]; a,dy,back,shrug,g=D['chp']; soft=~HANDSB; pads=by('gympad'); v2=lambda x:round(float(x),2); rep=mv in('chprep','chpfirst','chpshrug','chpdrop','chpset')
    d=np.min([gym_near(X,p) for p in pads],0); k['deepest in a pad']=v2(d.min()); w+=['sunk in a pad']*bool(d.min()<-CHP_GIVE-.3)
    for n,z,p in(('seat',soft&own('','root','pelvis','upperleg01'),pads[0]),('back',soft&own('','spine','root'),pads[1])): v=float(gym_near(X[z],p).min()); k[n]=v2(v); w+=[n+' off its pad']*bool((n=='seat' or back==1) and v>.1)
    grips=[p for p in by('gymgrip') if p[0]=='turned' and p[3][2]**2>.9 and min(np.linalg.norm(p[2]+p[3]*p[1][-1][0]/2-chp_handle(a,s)) for s in('.R','.L'))<.5]; k['handles']=len(grips); w+=['handles not found']*bool(len(grips)!=2); rest=[p for p in q if mat(p) in('gymframe','gymsteel','gymcable','gymstack')]; bars=[p for p in rest if p[0]=='turned' and p[3][2]**2>.9 and abs(max(r for _,r in p[1])-1.1)<.01]; rest=[p for p in rest if not any(p is b for b in bars)]
    for s in('.R','.L'):
        H=X[own(s,'wrist','meta','finger')]; t=min(float(gym_near(H,p).min()) for p in grips); z=[v2(min(float(gym_near(X[own(s,f'finger{i}')],p).min()) for p in grips)) for i in range(1,6)]; k['hand'+s]=v2(t)
        if g==1: k['fingers'+s]=z; w+=['hand'+s]*bool(t<-1.2 or t>.1); w+=['finger off the handle'+s]*bool(max(z[1:])>.45 or z[0]>.9)
        elif mv!='chpgrab': w+=['hand on the handle already'+s]*bool(t<2)
        else: w+=['hand through the handle'+s]*bool(t<-1.2)
        A=X[own(s,'upperarm','lowerarm')&~own(s,'upperarm01')]; v=min(float(gym_near(A,p).min()) for p in grips); k['arm to the handle'+s]=v2(v); w+=['arm in the handle'+s]*bool(v<-.1)
        T=BVHTree.FromPolygons([tuple(x) for x in X],[h for h in quadsB.tolist() if own('','root','pelvis','spine','upperleg','lowerleg')[h].all()]); z=[]
        for x in X[own(s,'lowerarm','wrist','meta','finger')][::4]: h,nn,_,_=T.find_nearest(Vector(x)); v=x-np.array(h); z.append(float(np.linalg.norm(v)*(-1. if v@np.array(nn)<-.7*np.linalg.norm(v) else 1.)))
        k['arm to him'+s]=v2(min(z)); w+=['arm in him'+s]*bool(min(z)<-.4); f=X[own(s,'foot','toe')]; v=float(f[:,1].min()-FL); k['sole'+s]=v2(v); w+=['foot off the floor'+s]*bool(abs(v)>.4); m=P[IDX['foot'+s]]-np.array([CHP_FEET[0],FL+AY,CHP_FEET[1]*(1 if s=='.R' else -1)]); w+=['foot moves'+s]*bool(np.abs(m).max()>.05)
    v=min(float(gym_near(X,p).min()) for p in rest); k['frame to him']=v2(v); w+=['in the frame']*bool(v<-.15); Y=chp_spots(D,P,X)['chpmid'][1]-chp_handle(0.)[1]; k['chest above the handles']=v2(Y); w+=['handles not level with his chest']*bool(dy==0 and back==1 and not shrug and abs(Y)>1.); w+=['level too soon']*bool(mv=='chpfit' and u==0 and Y>-6)
    y=sorted((p[1][1] for p in q if p[0]=='box' and p[4]=='gymstack'),reverse=True); h=max(p_-n_ for p_,n_ in zip(y,y[1:]))-GYM_ST['thick']-GYM_ST['gap']; k['stack apart']=v2(h); w+=['stack out of step']*bool(abs(h-chp_rise(a))>.01); w+=['weights touch']*bool(rep and mv!='chpfirst' and h<1.5)
    if mv in('chprep','chpfirst'): still=[n for n in IDX if not n.startswith(('clavicle','shoulder','upperarm','lowerarm','wrist','meta','finger'))]; P0=_at.setdefault(mv,pose(mv,0.)[1]); z=max(float(np.abs(P[IDX[n]]-P0[IDX[n]]).max()) for n in still); k['body moves']=round(z,6); w+=['more than his arms moves']*bool(z>1e-6)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('chprep',21),('chpfirst',3),('chpfit',7),('chppin',2),('chpback',7),('chpgrab',21),('chpshrug',11),('chpdrop',7),('chpset',7)):
    for u in np.linspace(0,1,n): chp_check(mv,float(u))
def cwr_check(mv,u,_at={}):      # the seated cable row: his seat on the pad, never deep in it; heels and balls of both feet on the plates, not in them, and there they stay; once he has the handle every finger shut round its grip, his hands clear of the rods and of each other; his forearms and hands clear of his body and legs, his hands just off his upper stomach at the end of the pull, his elbows no wider than his shoulders and a little; nothing of him in the frame or the cable; the cable always the same length, the stack up by just as much as it is pulled, never touching in a rep; nothing but his arms moves in a rep
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}; q=pr[0][1]; mat=lambda p:p[4] if p[0]=='box' else p[-1]; near=lambda ps,Y:np.min([gym_near(Y,p) for p in ps],0); v2=lambda x:round(float(x),2); c=D['cwr'][:3]; g=D['cwr'][4]; pull=mv in('cwrrep','cwrshrug','cwrfix'); feet=own('','foot','toe')
    v=float(near([p for p in q if mat(p)=='gympad'],X).min()); k['seat']=v2(v); w+=['sunk in the seat']*bool(v<-2*CWR_GIVE-.1)+['off the seat']*bool(v>.1); _,d,rise=cwr_cable(c); rods=[p for p in q if p[0]=='tube' and p[-1]=='gymsteel' and p[2]<1]; hold=[p for p in q if p[0]=='turned' and p[-1]=='gymgrip' and abs(p[2][0]-c[0])<8 and abs(p[3][2])<.5]; assert len(rods)==2 and len(hold)==2
    for s in('.R','.L'):
        m,t,n=cwr_plate(s); F=X[own(s,'foot','toe')]-m; a,h=F@t,-(F@n); z=[v2(h[a<-7].min()),v2(h[(a>3)&(a<10)].min())]; k['sole'+s]=z; w+=['sole off its plate'+s]*bool(max(z)>.35)+['sole in its plate'+s]*bool(h.min()<-.45); r=float(np.abs(P[IDX['foot'+s]]-cwr_ankle(s)).max()); w+=['foot moves'+s]*bool(r>.05)
        h=own(s,'wrist','meta','finger'); f=[v2(near(hold,X[own(s,f'finger{i}')]).min()) for i in range(1,6)]; k['fingers'+s]=f; w+=['finger off the grip'+s]*bool(g==1 and max(f[:4])>.45); v=float(near(hold,X[h]).min()); w+=['hand in the grip'+s]*bool(v<-1.2); v=float(near(rods,X[h]).min()); k['hand to the rods'+s]=v2(v); w+=['hand in a rod'+s]*bool(v<-.35)
        T=BVHTree.FromPolygons([tuple(x) for x in X],[f for f in quadsB.tolist() if own('','root','pelvis','spine','breast','neck','head','upperleg','lowerleg','foot','toe')[f].all()]); z=[]
        for x in X[own(s,'lowerarm','wrist','meta','finger')][::3]: n_,nn,_,_=T.find_nearest(Vector(x)); e=x-np.array(n_); z.append(float(np.linalg.norm(e)*(-1. if e@np.array(nn)<-.7*np.linalg.norm(e) else 1.)))
        k['arm to him'+s]=v2(min(z)); w+=['arm in him'+s]*bool(min(z)<(-.8 if mv in('cwrsit','cwrpick') else -.1)); v=abs(P[IDX['lowerarm01'+s]][2])-abs(P[IDX['upperarm01'+s]][2]); k['elbow out'+s]=v2(v); w+=['elbow too wide'+s]*bool(pull and v>8.6)
    z=float(X[own('.R','wrist','meta','finger')][:,2].min()-X[own('.L','wrist','meta','finger')][:,2].max()); k['between his hands']=v2(z); w+=['his hands touch']*bool(z<.3); H=X[own('','wrist','meta','finger')]; B=X[own('','spine','breast','root')&(X[:,0]>0)]; v=min(float(np.linalg.norm(B-x,axis=1).min()) for x in H[::4]); k['hands to his stomach']=v2(v); w+=['handle not at his stomach']*bool(mv=='cwrrep' and u==1 and v>3)
    for n,ps,Y in(('frame',[p for p in q if mat(p) in('gymframe','gymsteel','gymcable','gymstack')],X[~HANDSB&~feet]),('his feet to the wheel and handle',rods+hold+[p for p in q if mat(p)=='gymcable'],X[feet|own('','lowerleg','upperleg')])): v=float(near(ps,Y).min()); k[n]=v2(v); w+=[n]*bool(v<-.15)
    C=cwr_cable(c)[0]; L=float(np.linalg.norm(np.diff(C,axis=0),axis=1).sum())+CWR_GRIP[4]+2.; k['cable']=v2(L); L0=_at.setdefault('cable',L); w+=['cable not the same length']*bool(abs(L-L0)>.25)
    y=sorted((p[1][1] for p in q if p[0]=='box' and p[4]=='gymstack'),reverse=True); v=max(a-b for a,b in zip(y,y[1:]))-GYM_ST['thick']-GYM_ST['gap']; k['stack up']=v2(v); w+=['stack out of step']*bool(abs(v-rise)>.05)+['weights touch']*bool(pull and v<1.5)
    if pull and mv!='cwrshrug' and mv!='cwrfix': still=[n for n in IDX if n.startswith(('root','pelvis','spine','neck','head','upperleg','lowerleg','foot','toe'))]; P0=_at.setdefault(mv,pose(mv,0.)[1]); z=max(float(np.abs(P[IDX[n]]-P0[IDX[n]]).max()) for n in still); k['body moves']=round(z,6); w+=['more than his arms moves']*bool(z>1e-6)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('cwrrep',21),('cwrreach',21),('cwrup',11),('cwrtall',9),('cwrshrug',11),('cwrfix',7),('cwrsit',9),('cwrpick',2)):
    for u in np.linspace(0,1,n): cwr_check(mv,float(u))
def lgp_check(mv,u,_at={}):      # the leg press: his seat on the seat, his lower back and (once he has pressed back) his chest and head on the pads, never deep in them; both feet flat on the platform and in their places, heels plainly off it only in the mistake; both hands shut round the handles once he has them; nothing of him in the machine, in the platform or in himself, his thighs never in his belly; the stack up by what the platform has moved, never touching in a rep; nothing but his legs and the platform moves in a rep
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; k={}; q=pr[0][1]; mat=lambda p:p[4] if p[0]=='box' else p[-1]; by=lambda m:[p for p in q if mat(p)==m]; x,sh,back,bend,pin,g=(float(v) for v in D['lgp']); soft=~HANDSB; pads=by('gympad'); v2=lambda x:round(float(x),2)
    d=np.min([gym_near(X,p) for p in pads],0); k['deepest in a pad']=v2(d.min()); w+=['sunk in a pad']*bool(d.min()<-LGP_GIVE-.35)
    for n,z,p in(('seat',own('','root','pelvis','upperleg01'),pads[0]),('lower back',own('','spine05','spine04','root'),pads[1]),('chest',own('','spine01','spine02'),pads[1]),('head',own('','head','neck'),pads[2])): v=float(gym_near(X[soft&z],p).min()); k[n]=v2(v); w+=[n+' off its pad']*bool((n in('seat','lower back') or back==1) and v>.1)
    grips=[p for p in by('gymgrip') if p[0]=='turned' and min(np.linalg.norm(p[2]+p[3]*p[1][-1][0]/2-lgp_grip(s,sh)[0]) for s in('.R','.L'))<.5]; k['handles']=len(grips); w+=['handles not found']*bool(len(grips)!=2); rest=[p for p in q if mat(p) in('gymframe','gymsteel','gymcable','gymstack')]; o=lgp_hip()+np.array([x,0,0])
    for s in('.R','.L'):
        H=X[own(s,'wrist','meta','finger')]; t=min(float(gym_near(H,p).min()) for p in grips); k['hand'+s]=v2(t); on=mv not in('lgpfit','lgppin','lgpplace','lgpgrab') or mv=='lgpgrab' and u==1; w+=['hand'+s]*bool(t<-1.2 or on and t>.1)
        if on: z=[v2(min(float(gym_near(X[own(s,f'finger{i}')],p).min()) for p in grips)) for i in range(1,6)]; k['fingers'+s]=z; w+=['finger off the handle'+s]*bool(max(z[:4])>.45)
        T=BVHTree.FromPolygons([tuple(x) for x in X],[h for h in quadsB.tolist() if own('','root','pelvis','spine','upperleg','lowerleg')[h].all()]); z=[]
        for y in X[own(s,'lowerarm','wrist','meta','finger')][::4]: h,nn,_,_=T.find_nearest(Vector(y)); v=y-np.array(h); z.append(float(np.linalg.norm(v)*(-1. if v@np.array(nn)<-.7*np.linalg.norm(v) else 1.)))
        k['arm to him'+s]=v2(min(z)); w+=['arm in him'+s]*bool(min(z)<-.4); w+=['hand off his knee'+s]*bool((mv in('lgpfit','lgppin','lgpplace') or mv=='lgpgrab' and u==0) and min(z)>1.)
        F=[h for h in quadsB.tolist() if own('','spine','breast')[h].all()]; B=BVHTree.FromPolygons([tuple(x) for x in X],F); e_,n_=np.unique(np.sort(np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]),1),axis=0,return_counts=True); rim=set(e_[n_==1].ravel().tolist()); rim|=set(e_[np.isin(e_,list(rim)).any(1)].ravel().tolist()); z=[]      # his belly is an open piece of skin: past its cut edge there is no inside, so a point nearest to that edge says nothing
        for y in X[own(s,'upperleg02','lowerleg01')][::3]:
            h,nn,f,_=B.find_nearest(Vector(y))
            if rim&set(F[f]): continue
            v=y-np.array(h); z.append(float(np.linalg.norm(v)*(-1. if v@np.array(nn)<-.7*np.linalg.norm(v) else 1.)))
        k['thigh to belly'+s]=v2(min(z)); w+=['thigh in his belly'+s]*bool(min(z)<-.3)
        F=(X[own(s,'foot','toe')]-o)@LGP_M; A=(P[IDX['foot'+s]]-o)@LGP_M; r=F[:,0]-A[0]; heel,ball=float(F[r<0][:,1].min()),float(F[r>7][:,1].min()); k['heel, ball off the platform'+s]=(v2(heel),v2(ball)); lift=mv in('lgpfault','lgpfix','lgpplace'); w+=['foot in the platform'+s]*bool(min(heel,ball)<-.05); w+=['foot not flat'+s]*bool(not lift and max(heel,ball)>.25); w+=['toes off'+s]*bool(mv=='lgpfault' and ball>.6); w+=['no heel lift to see'+s]*bool(mv=='lgpfault' and u==1 and heel<6); w+=['not put down'+s]*bool(mv in('lgpfix','lgpplace') and u==1 and max(heel,ball)>.25); e=(F[:,0].min()-LGP_PLATE[2],LGP_PLATE[2]+LGP_PLATE[1]-F[:,0].max(),LGP_PLATE[0]/2-np.abs(F[:,2]).max()); k['foot to the edges'+s]=[v2(v) for v in e]; w+=['foot over the edge'+s]*bool(min(e)<2.5)
        if not lift and mv!='lgpfit': m=A-_at.setdefault((mv,s),(lambda E,Q:(Q[IDX['foot'+s]]-lgp_hip()-[E['lgp'][0],0,0])@LGP_M)(*pose(mv,0.)[:2])); w+=['foot slides'+s]*bool(np.abs(m).max()>.05)
    c=~np.isin(big,[IDX['foot.R'],IDX['foot.L']])&(np.min([gym_near(X,p) for p in grips],0)>.05); v=min(float(gym_near(X[c],p).min()) for p in rest); k['frame to him']=v2(v); w+=['in the frame']*bool(v<-.15)
    y=sorted((p[1][1] for p in q if p[0]=='box' and p[4]=='gymstack'),reverse=True); h=max(p_-n_ for p_,n_ in zip(y,y[1:]))-GYM_ST['thick']-GYM_ST['gap']; k['stack apart']=v2(h); w+=['stack out of step']*bool(abs(h-lgp_rise(x))>.01); w+=['weights touch']*bool(mv in('lgprep','lgpfault','lgpfix','lgpflat') and h<1.5)
    if mv in('lgprep','lgpfirst','lgpfault','lgpflat'): still=[n for n in IDX if not n.startswith(('upperleg','lowerleg','foot','toe'))]; P0=_at.setdefault(mv,pose(mv,0.)[1]); z=max(float(np.abs(P[IDX[n]]-P0[IDX[n]]).max()) for n in still); k['body moves']=round(z,6); w+=['more than his legs moves']*bool(z>1e-6)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('lgprep',21),('lgpfirst',5),('lgpfit',9),('lgppin',2),('lgpplace',13),('lgpgrab',25),('lgpfault',13),('lgpfix',13),('lgpflat',7)):
    for u in np.linspace(0,1,n): lgp_check(mv,float(u))
def rn_check(mv,u,_at={}):      # the Romanian deadlift: both feet flat and never moving; each hand shut round its handle; the dumbbells close to his legs all the way down (but where they stray), never in them, in him, in each other or in the floor
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); own=lambda *b:np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(b)]); sid=lambda s:np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.endswith(s)]); legs=own('upperleg','lowerleg','foot','toe','root','pelvis','spine05'); k={'feet':[round(float(X[own('foot','toe')&own_s][:,1].min()-FL),2) for own_s in(sid('.R'),sid('.L'))]}; w=['feet']*(not -.6<=min(k['feet'])<=max(k['feet'])<=.5)
    ft=np.array([P[IDX[b+s]] for b in('foot',) for s in('.R','.L')]+[D['foot'+s][0]*20 for s in('.R','.L')]); f0=_at.setdefault('feet',ft); k['feet move']=round(float(np.abs(ft-f0).max()),3); w+=['feet move']*(k['feet move']>.05); k['hand on handle'],k['to his legs'],k['to the rest of him'],k['off the floor']=[],[],[],[]
    for s,db in zip(('.R','.L'),pr):
        g=db_depth(X,db[1],db[2],np.array(db[3],float),DB); h=ends_of(s); q=[float(v) for v in(g[h].min(),g[legs].min(),g[~h&~legs].min(),db[1][1]-DB*1.06-FL)]; [k[n].append(round(v,1)) for n,v in zip(('hand on handle','to his legs','to the rest of him','off the floor'),q)]
        w+=['grip '+s]*(not -1.3<=q[0]<=.1)+['dumbbell in his legs '+s]*(q[1]<-.1)+['dumbbell far from his legs '+s]*(mv!='strayed' and q[1]>(3.5 if mv=='rounded' else 2.5))+['does not stray '+s]*((mv,u)==('strayed',1.) and q[1]<15)+['dumbbell in him '+s]*(q[2]<0)+['dumbbell in the floor '+s]*(q[3]<1)
    k['between them']=round(float(abs(pr[0][1][2]-pr[1][1][2])-L_DB*abs(pr[0][2][2])),1); w+=['dumbbells meet']*(k['between them']<1.5); bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('rdl',21),('rounded',9),('slumped',5),('strayed',7)):
    for u in np.linspace(0,1,n): rn_check(mv,float(u))
def dg_check(mv,u,_at={}):      # both glute bridges, all through each path: feet flat and never moving unless they are walked in; the back of his head and his shoulders down; the dumbbell shut in both hands, never in him, never off him but when it is lifted for the towel; with no weight, both palms on the floor and staying where they were laid
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda *b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b)]); sid=lambda s:np.isin(big,[i for n,i in IDX.items() if n.endswith(s)]); low=lambda q:round(float(X[q][:,1].min()-FL),2); walk=mv in('bridgefeet','gbfeet','gbwalk'); k={'feet':[low(own('foot','toe')&sid(s)) for s in('.R','.L')],'rest':low(~own('foot','toe','wrist','meta','finger'))}; w=['feet in the floor']*(min(k['feet'])<-.6)+['feet off the floor']*(max(k['feet'])>(2.6 if walk and 0<u<1 else .5))+['in the floor']*(k['rest']<-1.6)
    if mv not in('bridgesit','gbsit'): k['head']=low(own('head')); k['shoulders']=low(own('spine01','spine02','shoulder','clav')); w+=['head off the floor']*(k['head']>.4)+['shoulders off the floor']*(k['shoulders']>.3)
    if not walk: q=np.array([P[IDX['foot'+s]] for s in('.R','.L')]+[D['foot'+s][0]*20 for s in('.R','.L')]); k['feet move']=round(float(np.abs(q-_at.setdefault((mv,'feet'),q)).max()),2); w+=['feet move']*(k['feet move']>.05)
    if pr[0][0]=='db':
        g=db_depth(X,*pr[0][1:]); h=[round(float(g[ends_of(s)].min()),2) for s in('.R','.L')]; r=round(float(g[~HANDS].min()),2); k['hands on handle'],k['weight to him']=h,r; free=mv=='bridgetowel' or mv=='bridgelift' and u>0; w+=['grip']*(not -1.3<=min(h)<=max(h)<=.1)+['weight in him']*(r<-1.3)+['weight off him']*(not free and r>.1); tips=[round(float(np.linalg.norm(np.cross(P[IDX['finger3-3'+s]]-pr[0][1],unit(np.array(pr[0][2]))))),1) for s in('.R','.L')]; k['fingertips from the middle of the handle']=tips; w+=['fingers open']*(max(tips)>4.2)
    elif mv in('gb','gbhigh','gbfar','gbfeet','gbwalk') or (mv,u)==('gbarms',1): k['hands']=[low(HANDS&sid(s)) for s in('.R','.L')]; q=np.array([P[IDX['wrist'+s]] for s in('.R','.L')]); k['hands move']=round(float(np.abs(q-_at.setdefault('palms',q)).max()),2); w+=['hands off the floor']*(not -.9<=min(k['hands'])<=max(k['hands'])<=.4)+['hands move']*(k['hands move']>.1)
    bad+=len(w); print('LOG',mv,round(float(u),2),k,'OFF: '+', '.join(w) if w else '')
for mv,n in(('bridge',21),('bridgesit',17),('bridgelift',7),('bridgetowel',5),('bridgefeet',13),('toohigh',9),('gb',21),('gbsit',17),('gbarms',13),('gbfeet',13),('gbfar',9),('gbwalk',9),('gbhigh',5)):
    for u in np.linspace(0,1,n): dg_check(mv,float(u))
def hmd_check(mv,u,_at={}):      # the doorway hamstring stretch: once he lies, his head, back and seat rest on the floor and nothing is under it; both palms are down and stay where they are unless he shuffles; the raised heel rests on the frame, and nothing of him goes into the frame, either wall or the open door; the other heel rests on the floor; no arm or leg goes through another, or through him
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; r={}; low_=lambda m:round(float(X[m][:,1].min()-FL),2); HB=('wrist','meta','finger'); lies=not mv.endswith('move') and not(mv.endswith('sit') and u<1); far=pr[0][2]=='far'; f=(lambda z:2*HMD_EDGE-HMD_OPEN-z) if far else (lambda z:z)
    gap=lambda a,t:round(float(min((v for v in xb_near(BVHTree.FromPolygons([tuple(x) for x in X],[q for q in quadsB.tolist() if t[q].all()]),X[a]) if v>-7),default=9.)),1)
    def box_(lo,hi): q=np.maximum(np.array(lo)-X,X-np.array(hi)); return np.where((q>0).any(1),np.linalg.norm(np.maximum(q,0),axis=1),q.max(1))      # how far each point is from it, less than 0: in it
    x=pr[0][1]; z1,z0=HMD_EDGE,HMD_EDGE-HMD_OPEN; post=box_((x,FL,z1),(x+HMD_DEEP,FL+HMD_HIGH,z1+HMD_TRIM)); others=np.minimum.reduce([box_((x,FL,z0-HMD_TRIM),(x+HMD_DEEP,FL+HMD_HIGH,z0)),box_((x+1.5,FL,z1+HMD_TRIM),(x+HMD_DEEP,FL+260,z1+99)),box_((x+1.5,FL,z0-99),(x+HMD_DEEP,FL+260,z0-HMD_TRIM))]); c=np.array([x+HMD_DEEP+.6,0,f(z0-1.)]); Y=(X-c)@ry(HMD_AJAR if not far else -HMD_AJAR); g=-1. if not far else 1.; door=np.where((Y[:,0]>0)&(Y[:,0]<HMD_OPEN),np.abs(Y[:,2]-g*1.8)-2.8,9.)
    heel=own('.R','foot'); r['his foot, and all else, from the frame']=q=[round(float(post[heel].min()),2),round(float(post[~heel].min()),2)]; r['from the other post and the walls, the door']=o=[round(float(others.min()),1),round(float(door.min()),1)]; w+=['in the doorway']*bool(min(q)<-.6 or min(o)<.5)
    on=mv in('hmdup','hmdhold','hmdfoot','hmdnear','hmdbend','hmdwup','hmdoup') or mv=='hmdrest' and u==1; w+=['heel off the frame']*bool(on and q[0]>.4)+['thigh or calf in the frame']*bool(q[1]<-.3)
    seat=low_(np.isin(big,[IDX[b] for b in SEATED])); r['low: all, head, back, seat']=l=[low_(big>=0),low_(big==IDX['head']),low_(np.isin(big,[IDX[b] for b in BACK])),seat]; w+=['under the floor']*bool(l[0]<(-1. if lies else -1.6))+['not lying on the floor']*bool(lies and max(l[1:])>.4)
    r['palms']=h=[low_(own(s,*HB)) for s in('.R','.L')]; w+=['palm off the floor']*bool(not mv.endswith('move') and max(h)>.5)+['palm in the floor']*bool(min(h)<-.8); r['feet']=k=[low_(own(s,'foot')) for s in('.R','.L')]; w+=['foot off the floor']*bool(not mv.endswith('move') and k[1]>.5)
    r['arms from him, legs from each other']=a=[min(gap(own(s,'lowerarm',*HB),own('','spine','root','pelvis','breast')|own('.R','upperleg','lowerleg','foot')|own('.L','upperleg','lowerleg','foot')) for s in('.R','.L')),gap(own('.R','lowerleg','foot'),own('.L','lowerleg','foot','upperleg02'))]; w+=['arm in him']*bool(a[0]<-.4)+['leg in leg']*bool(a[1]<.3)
    if mv in('hmdup','hmdhold','hmdfoot','hmdbend'): b=P[[IDX[n] for n in('head','root','upperleg01.R','wrist.R','wrist.L')]]; w+=['he moved']*bool(np.abs(b-_at.setdefault('b',b)).max()>.02)
    bad+=len(w); print('LOG',mv,round(float(u),3),r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('hmdsit',13),('hmdslide',9),('hmdshuffle',17),('hmdrest',5),('hmdup',13),('hmdhold',3),('hmdfoot',5),('hmdnear',7),('hmdbend',9),('hmdback',9),('hmdmove',25),('hmdoup',5),('hmdoslide',5),('hmdoback',5)):
    for u in np.linspace(0,1,n): hmd_check(mv,u)
def nrd_check(mv,u,_at={}):      # the Nordic curl: knees sunk a little in the cushion, feet on the floor, the pad lying on both lower legs and pressing them, and none of it ever moving; the bar's plates on the floor; hands flat on the floor and still from the moment they land, clear of it before; chest and face never near it; no arm in him
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); w=[]; r={}; gap=lambda A,B:min(float(np.linalg.norm(X[A][::2]-q,axis=1).min()) for q in X[B][::4]); x,y=nrd_bar(); v=X-np.array([x,y,0]); side=np.abs(X[:,2]); pd=np.hypot(v[:,0],v[:,1])-NRD_PAD[0]; still=own('','lowerleg','foot')
    for s in('.R','.L'):
        kn=own(s,'lowerleg01','upperleg02')&(np.abs(X[:,0])<9); r['knee over floor'+s]=a=round(float(X[kn][:,1].min()-FL),2); w+=['knee not in the cushion']*bool(not 3.5<=a<=NRD_CUSH[3]-.8); r['foot'+s]=f=round(float(X[own(s,'foot')][:,1].min()-FL),2); w+=['foot']*bool(not -.3<=f<=.3); r['pad on leg'+s]=g=round(float(pd[own(s,'lowerleg','foot')&(side<NRD_PAD[1])].min()),2); w+=['pad']*bool(not -1.3<=g<=-.05)
        hd=own(s,'wrist','meta','finger'); h=round(float(X[hd][:,1].min()-FL),2); r['hand'+s]=h; down=mv in('nrdcatch','nrdup') and P[IDX['wrist'+s]][1]<FL+bd_flat(s)[2]-BD_HGIVE+.02; w+=['hand']*bool(h<-.3 or down and h>.3)
        if down: q=P[IDX['wrist'+s]].copy(); w+=['hand slides']*bool(np.linalg.norm(q-_at.setdefault('w'+s,q))>.15)
        a=round(gap(own('','spine','root','pelvis','head')|own(s,'upperleg'),own(s,'lowerarm','wrist','meta','finger')),1); r['arm to him'+s]=a; w+=['arm in him']*bool(a<.5)
    r['thighs to pad']=t=round(float(pd[own('','upperleg','root','pelvis')].min()),1); w+=['thigh in the pad']*bool(t<1.); r['trunk, face up']=t=[round(float(X[m][:,1].min()-FL),1) for m in(own('','spine','pelvis','root','breast'),own('','head'))]; w+=['chest on the floor']*bool(t[0]<3.)+['face']*bool(t[1]<6.)
    q=P[[IDX[b+s] for b in('lowerleg01','foot') for s in('.R','.L')]]; w+=['knees or feet move']*bool(np.abs(q-_at.setdefault('q',q)).max()>.02); r['bar over floor']=round(y-FL,1); bad+=len(w); print('LOG',mv,round(float(u),3),r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('nrdkneel',1),('nrdhands',9),('nrdlean',13),('nrdcatch',15),('nrdup',21),('nrdbend',7)):
    for u in np.linspace(0,1,n): nrd_check(mv,u)
def wpu_check(mv,u):      # the wall push-up: both palms flat on the wall (their flesh gives up to .8 cm) and nothing else in it, his feet flat except the one that steps, his face near the wall at the bottom and clear of it, no hand or arm in his body
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); w_=pr[0][1]; big=np.argmax(WB,1); own=lambda *b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b)]); k={'right hand':w_-X[ends_of('.R')][:,0].max(),'left hand':w_-X[ends_of('.L')][:,0].max(),'rest of him':w_-X[~HANDS][:,0].max(),'right foot':X[own('foot.R')][:,1].min()-FL,'left foot':X[own('foot.L')][:,1].min()-FL}; w=[]
    on=mv!='wpuon' or u==1
    for n in('right hand','left hand'): w+=[n]*bool(not -.8<=k[n]<=.1 if on else k[n]<-.8)
    if on: k['skin of each hand on it']=min(float((X[ends_of(s)][:,0]>w_-.35).mean()) for s in('.R','.L')); w+=['palms not flat']*bool(k['skin of each hand on it']<.1)
    w+=['in the wall']*bool(k['rest of him']<2)+[n for n in('right foot','left foot') if not -.6<=k[n]<=(4.5 if mv=='wpustep' else .8)]+['both feet up']*bool(min(k['right foot'],k['left foot'])>.3)
    k['face']=w_-X[PBD_FACE][:,0].max(); w+=['face']*bool(not 2.5<=k['face']<=(5. if mv=='wpurep' and u==1 else 99))
    k['arm to ribs']=float(np.abs(P[IDX['lowerarm01.R']][2]))      # how far out his elbow is from the middle
    w+=['elbow in his side']*bool(k['arm to ribs']<17); bad+=len(w); print('LOG',mv,round(float(u),2),{n:round(float(v),2) for n,v in k.items()},'OFF: '+', '.join(w) if w else '')
for mv,n in(('wpuon',13),('wpustep',17),('wpurep',13),('wpudip',7)):
    for u in np.linspace(0,1,n): wpu_check(mv,u)
def fpu_check(mv,u,_at={}):      # the push-up: both palms flat on the floor and never moving, the balls of his feet down but for the foot that steps, which passes over the floor; nothing else of him near it but his knees while he is on them; his chest near it at the bottom, his elbows clear of his sides
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); X0=_fpu_df(D,P); big=np.argmax(WB,1); own=lambda s,*b:np.isin(big,[i for n,i in IDX.items() if n.startswith(b) and n.endswith(s)]); y=lambda m:float(X0[m][:,1].min()-FL); w=[]; r={}; into=mv=='fpuin'
    for s,i in(('.R',0),('.L',1)):
        h,f,k=y(pk_hand(s)),y(own(s,'foot')),y(own(s,'upperleg02','lowerleg')); flat=float((X0[pk_hand(s)][:,1]<FL+.5).mean()); r[s]=[round(v,2) for v in(h,f,k,flat)]; q=_at.setdefault(s,P[IDX['wrist'+s]].copy()); a,b=FPU_LEGS[i]; moving=into and a<u<b; down=into and u<=a
        w+=['hand']*bool(not -1.<=h<=.1)+['palm not flat']*bool(flat<.1)+['a hand moved']*bool(np.linalg.norm(P[IDX['wrist'+s]]-q)>.2)+['foot']*bool(f<-.3 or not moving and f>.2)+['knee']*bool(k<-1.4 or down and k>.2 or not into and k<4)
        v=P[IDX['foot'+s]]; r['heel'+s]=round(float(v[1]-FL),1); w+=['heel down']*bool(v[1]-FL<14)
    r['trunk']=round(y(own('','spine','root','pelvis','clavicle','shoulder')),1); r['face']=round(y(PBD_FACE),1); w+=['trunk']*bool(r['trunk']<(3 if mv=='fpurep' else 20))+['face']*bool(r['face']<2.5)+['not low enough']*bool(mv=='fpurep' and u==1 and r['trunk']>7)
    T=D['spine01']; v=T.T@(P[IDX['lowerarm01.R']]-P[IDX['upperarm01.R']]); r['elbow out from his side']=round(float(P[IDX['lowerarm01.R']][2]),1); w+=['elbow in his side']*bool(r['elbow out from his side']<20)
    bad+=len(w); print('LOG',mv,round(float(u),2),'hand, foot, knee above the floor, part of the hand on it',r,'OFF: '+', '.join(w) if w else '')
for mv,n in(('fpurep',17),('fpuin',25),('fpupike',9)):
    for u in np.linspace(0,1,n): fpu_check(mv,u)
print('LOG',bad,'off')
