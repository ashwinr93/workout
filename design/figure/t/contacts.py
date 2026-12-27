# contacts.py: do the parts that should rest on something do so all through the rep, and does nothing else sink in? (cm above the floor; the couch's knee above its cushion)
exec(open(__import__('os').environ['FIG']+'/t/render.py').read().split("if __name__=='__main__'")[0])
def part(X,*b): a=np.argmax(WB,1); return X[np.isin(a,[i for n,i in IDX.items() if n.startswith(b)])]
bad=0
def say(ex,u,**k):
    global bad; lim=lambda n,v:-1.6<=v<=.8 if n not in('hips','elbow') else v>-1.6; w=[n for n,v in k.items() if not lim(n,v)]; bad+=len(w); print('LOG',ex,round(u,2),{n:round(float(v),1) for n,v in k.items()},'OFF: '+', '.join(w) if w else '')
for u in np.linspace(0,1,9):
    D,P,pr=pose('bridge',u); X=deform(D,P); y=lambda *b:part(X,*b)[:,1].min()-FL
    say('bridge',u,head=y('head'),back=y('spine03','spine02','spine01','shoulder'),hips=y('root','pelvis','spine05','upperleg01'),feet=y('foot'),elbow=y('upperarm','lowerarm'))
for u in np.linspace(0,1,5):
    D,P,pr=pose('couch',u); X=deform(D,P); seat=pr[0][2]; k=P[IDX['lowerleg01.R']]
    say('couch',u,knee=X[np.linalg.norm(X-k,axis=1)<14][:,1].min()-FL-PADH,backfoot=part(X,'foot.R')[:,1].min()-seat,frontfoot=part(X,'foot.L')[:,1].min()-FL,seatdrift=(seat-(globals().setdefault('S0',seat)))+0.)
print('LOG',bad,'off')
