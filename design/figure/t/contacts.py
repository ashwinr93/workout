# contacts.py: do the parts that should rest on something do so all through the rep, and does nothing else sink in? (cm above the floor; the couch's knee above its cushion)
exec(open(__import__('os').environ['FIG']+'/t/render.py').read().split("if __name__=='__main__'")[0])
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
for u in np.linspace(0,1,5):
    D,P,pr=pose('couch',u); X=deform(D,P); seat=pr[0][2]; k=P[IDX['lowerleg01.R']]
    say('couch',u,knee=X[np.linalg.norm(X-k,axis=1)<14][:,1].min()-FL-PADH,backfoot=part(X,'foot.R')[:,1].min()-seat,frontfoot=part(X,'foot.L')[:,1].min()-FL,seatdrift=(seat-(globals().setdefault('S0',seat)))+0.)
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
# getting in: his free hand hangs beside the thigh, not in it (cm of clear air; it once sat 3.5 cm inside and nobody saw)
from mathutils import Vector; from mathutils.bvhtree import BVHTree
_a=np.argmax(WB,1); own=lambda *b:np.isin(_a,[i for n,i in IDX.items() if n.endswith('.R') and n.startswith(b)]); G_=own('upperleg','lowerleg','foot'); LF=[q for q in quadsB.tolist() if G_[q].all()]
for mv,u in[('couchup',u) for u in(0,.25,.5,.75,1)]+[('couchin',u) for u in(.12,.25,.38,.5)]:
    X=deform(*pose(mv,u)[:2]); T=BVHTree.FromPolygons([tuple(x) for x in X],LF); g=min(T.find_nearest(Vector(x))[3] for x in X[own('wrist','meta','finger','lowerarm')][::3]); bad+=g<1; print('LOG free hand',mv,u,round(g,1),'OFF' if g<1 else '')
for u in np.linspace(0,.75,6): pose('couchin',u); m=_I['miss']; bad+=m>1; print('LOG chair in reach',round(u,2),round(m,1),'OFF' if m>1 else '')
for k in(40,37,34,31,28,25,22,19,16,13,10,7,4,1):      # deadlift: both weights slide down within 3 cm of the legs (minus = clear of them), never into them; feet flat
    D,P,pr=pose('rdl',mixF('rdl',k)); X=deform(D,P); G_=leg_skin(D,P); say('rdl',k/40,right=-db_gap(G_,*pr[0][1:3]),left=-db_gap(G_,*pr[1][1:3]),feet=part(X,'foot')[:,1].min()-FL)
for u in np.linspace(0,1,5):      # the mistakes shown before the fix
    D,P,pr=pose('rounded',u); X=deform(D,P); G_=leg_skin(D,P); say('rounded',u,right=-db_gap(G_,*pr[0][1:3]),left=-db_gap(G_,*pr[1][1:3]),feet=part(X,'foot')[:,1].min()-FL)
    D,P,pr=pose('toohigh',u); X=deform(D,P); y=lambda *b:part(X,*b)[:,1].min()-FL; say('toohigh',u,head=y('head'),back=y('spine03','spine02','spine01','shoulder'),feet=y('foot'),elbow=y('upperarm','lowerarm')); weight('toohigh',u,X,pr[0])
    D,P,pr=pose('arched',u); X=deform(D,P); k=P[IDX['lowerleg01.R']]; say('arched',u,knee=X[np.linalg.norm(X-k,axis=1)<14][:,1].min()-FL-PADH,backfoot=part(X,'foot.R')[:,1].min()-pr[0][2],frontfoot=part(X,'foot.L')[:,1].min()-FL)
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
def squat_check(mv,u):      # a squat: both feet flat on the floor all the way (one at a time while he steps back), his seat just reaching the bench at the bottom and never in it, and his hands and any weight clear of his legs and the bench
    global bad; D,P,pr=pose(mv,u); X=deform(D,P); a=np.argmax(WB,1); own=lambda *b:np.isin(a,[i for n,i in IDX.items() if n.startswith(b)]); f=[float(X[own('foot'+s,'toe')&(X[:,2]*g>0)][:,1].min()-FL) for s,g in(('.R',1),('.L',-1))]; w=[]; step=mv.startswith('boxstep')
    if min(f)<-1. or max(f)>(5. if step and 0<u<1 else .6) or step and min(f)>.8: w.append('feet')
    hd=own('wrist','meta','finger'); lg=X[own('upperleg','lowerleg')]; h=min(float(np.linalg.norm(lg-x,axis=1).min()) for x in X[hd][::9]); r={'hand to leg':h}
    if h<1.2: w.append('hand in his leg')
    if mv=='gobletsquat': e,k=(P[IDX[b+'.R']][2] for b in('lowerarm01','lowerleg01')); r['elbow inside knee']=float(k-e); w+=['elbow outside his knee']*int(u==1 and k-e<3)
    for q in pr:
        if q[0]=='seat':
            x0,x1,z0,z1,y=q[1:]; m=(X[:,0]>x0)&(X[:,0]<x1)&(np.abs(X[:,2])<z1); g=float(X[m&own('root','pelvis','upperleg','spine')][:,1].min()-y) if (m&own('root','pelvis','upperleg','spine')).any() else 99.; r['seat']=g; low=m&(X[:,1]<y-1)&(X[:,1]>y-7.5)
            if g<-.8 or u==1 and mv=='boxsquat' and g>.1: w.append('seat')
            if low.any(): w.append('in the bench: '+' '.join(sorted({n for n,i in IDX.items() if (a[low]==i).any()})))
        if q[0]=='db':
            g=db_depth(X,*q[1:4],DB) if len(q)>3 else db_depth(X,q[1],unit(q[2]),unit(np.cross(q[2],[0,0,1.])),DB); b=float(g[~hd].min()); r['weight to him']=min(r.get('weight to him',9),b); w+=['weight in him']*(b<-.35)
    bad+=len(w); print('LOG',mv,round(float(u),2),'feet',np.round(f,1),{n:round(v,1) for n,v in r.items()},'OFF: '+', '.join(w) if w else '')
for mv,n in(('boxsquat',11),('boxsquatdb',5),('boxstep',13),('boxseat',5),('boxcave',5),('gobletsquat',11),('gobletup',26),('gobletcave',5)):
    for u in np.linspace(0,1,n): squat_check(mv,u)
print('LOG',bad,'off')
