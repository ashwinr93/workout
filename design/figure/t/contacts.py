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
print('LOG',bad,'off')
