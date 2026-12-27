# contacts.py: do the parts that should rest on something do so all through the rep, and does nothing else sink in? (cm above the floor; the couch's knee above its cushion)
exec(open(__import__('os').environ['FIG']+'/t/render.py').read().split("if __name__=='__main__'")[0])
def part(X,*b): a=np.argmax(WB,1); return X[np.isin(a,[i for n,i in IDX.items() if n.startswith(b)])]
bad=0
def say(ex,u,**k):
    global bad; lim=lambda n,v:-3<=v<=0 if n in('right','left') else -1.6<=v<=.8 if n not in('hips','elbow') else v>-1.6; w=[n for n,v in k.items() if not lim(n,v)]; bad+=len(w); print('LOG',ex,round(u,2),{n:round(float(v),1) for n,v in k.items()},'OFF: '+', '.join(w) if w else '')
for u in np.linspace(0,1,9):
    D,P,pr=pose('bridge',u); X=deform(D,P); y=lambda *b:part(X,*b)[:,1].min()-FL
    say('bridge',u,head=y('head'),back=y('spine03','spine02','spine01','shoulder'),hips=y('root','pelvis','spine05','upperleg01'),feet=y('foot'),elbow=y('upperarm','lowerarm'))
for u in np.linspace(0,1,5):
    D,P,pr=pose('couch',u); X=deform(D,P); seat=pr[0][2]; k=P[IDX['lowerleg01.R']]
    say('couch',u,knee=X[np.linalg.norm(X-k,axis=1)<14][:,1].min()-FL-PADH,backfoot=part(X,'foot.R')[:,1].min()-seat,frontfoot=part(X,'foot.L')[:,1].min()-FL,seatdrift=(seat-(globals().setdefault('S0',seat)))+0.)
for u in np.linspace(0,1,9):      # getting in: the back foot stays on the seat, the knee comes down onto the cushion and not into it, the front foot is down except while it steps
    D,P,pr=pose('couchin',u); X=deform(D,P); seat=pr[0][2]; k=P[IDX['lowerleg01.R']]; kn=X[np.linalg.norm(X-k,axis=1)<14][:,1].min()-FL-PADH; ff=part(X,'foot.L')[:,1].min()-FL
    if u<.6: h=part(X,'meta','finger','wrist.L'); c_=pr[2]; h=h[(np.abs(h[:,2]-c_[2])<1.7)&(np.abs(h[:,0]-c_[1])<21)]; say('hand on chair',u,hand=h[:,1].min()-c_[3] if len(h) else 99.)
    say('couchin',u,backfoot=part(X,'foot.R')[:,1].min()-seat,**({'knee':kn} if u>.55 else {'hips':kn}),**({'frontfoot':ff} if u<.5 or u>.98 else {'elbow':ff}))
for k in(40,37,34,31,28,25,22,19,16,13,10,7,4,1):      # deadlift: both weights slide down within 3 cm of the legs (minus = clear of them), never into them; feet flat
    D,P,pr=pose('rdl',mixF('rdl',k)); X=deform(D,P); G_=leg_skin(D,P); say('rdl',k/40,right=-db_gap(G_,*pr[0][1:3]),left=-db_gap(G_,*pr[1][1:3]),feet=part(X,'foot')[:,1].min()-FL)
for u in np.linspace(0,1,5):      # the mistakes shown before the fix
    D,P,pr=pose('rounded',u); X=deform(D,P); G_=leg_skin(D,P); say('rounded',u,right=-db_gap(G_,*pr[0][1:3]),left=-db_gap(G_,*pr[1][1:3]),feet=part(X,'foot')[:,1].min()-FL)
    D,P,pr=pose('toohigh',u); X=deform(D,P); y=lambda *b:part(X,*b)[:,1].min()-FL; say('toohigh',u,head=y('head'),back=y('spine03','spine02','spine01','shoulder'),feet=y('foot'),elbow=y('upperarm','lowerarm'))
    D,P,pr=pose('arched',u); X=deform(D,P); k=P[IDX['lowerleg01.R']]; say('arched',u,knee=X[np.linalg.norm(X-k,axis=1)<14][:,1].min()-FL-PADH,backfoot=part(X,'foot.R')[:,1].min()-pr[0][2],frontfoot=part(X,'foot.L')[:,1].min()-FL)
print('LOG',bad,'off')
