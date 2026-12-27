# measure.py: is every label true of the pose it sits on? b.sh measure.py
exec(open(__import__('os').environ['FIG']+'/t/joints.py').read().split("\nif __name__=='__main__' and")[0])
def at_(ex,k): F=mixF(ex,k); D,P,pr=pose(ex,F); X=deform(D,P); return D,P,pr,X
an=lambda a,b,c:round(float(np.degrees(np.arccos(np.clip(unit(a-b)@unit(c-b),-1,1)))),1)
J=lambda P,b:P[IDX[b+'.R']]
pit=lambda R:round(float(np.degrees(np.arctan2(-R[0,1],R[1,1]))),1)      # lean of a part: + back, - forward
skinof=lambda X,*b:X[np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(b)])]
for k in(0,20,40):
    D,P,pr,X=at_('bridge',k); print('LOG bridge',k,'shoulder-hip-knee from the side',an(*[J(P,b)*np.array([1,1,0]) for b in('upperarm01','upperleg01','lowerleg01')]),'knee',an(J(P,'upperleg01'),J(P,'lowerleg01'),J(P,'foot')),'heel to buttock cm',round(float(skinof(X,'foot.R')[:,0].min()-skinof(X,'root','pelvis','upperleg01')[:,0].max()),1),'low back bend',round(pit(D['spine03'])-pit(D['root']),1),'weight above hip joint cm',round(float(np.linalg.norm(pr[0][1][:2]-J(P,'upperleg01')[:2])),1))
for k in(0,40):      # pushed too high: the line really bends, and the back really arches
    D,P,pr,X=at_('toohigh',k); a,b,c=[J(P,q)*np.array([1,1,0]) for q in('upperarm01','upperleg01','lowerleg01')]; t=unit(c-a); print('LOG too high',k,'shoulder-hip-knee',an(a,b,c),'hip above the line cm',round(float((b-a-((b-a)@t)*t)[1]),1),'low back bend',round(pit(D['spine03'])-pit(D['root']),1))
for k in(40,30,20,1):
    D,P,pr,X=at_('rdl',k); w=next(q for q in pr if q[0]=='db')[1]; kn,a=J(P,'lowerleg01'),J(P,'foot'); shin=kn+(a-kn)*((kn[1]-w[1])/(kn[1]-a[1])); xs=X[(np.abs(X[:,1]-w[1])<1.5)&(X[:,2]>0)&np.isin(np.argmax(WB,1),[i for n,i in IDX.items() if n.startswith(('upperleg','lowerleg'))])][:,0].max()
    print('LOG rdl',k,'knee bend',round(180-an(J(P,'upperleg01'),kn,a),1),'shin lean',round(float(np.degrees(np.arctan2(kn[0]-a[0],kn[1]-a[1]))),1),'hips behind ankle cm',round(float(a[0]-J(P,'upperleg01')[0]),1),'back lean',pit(D['spine01']),'low back bend',round(pit(D['spine03'])-pit(D['root']),1),'weight down the shin %',round(float((kn[1]-w[1])/(kn[1]-a[1])*100)),'weight to leg cm',round(float(w[0]-DB-xs),1))
def fold_way(D,s):      # the way an elbow folds: how the forearm leans off the upper arm at rest, carried along with the upper arm
    a,e,w=(HEADS[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist')); u=unit(e-a); return D['upperarm02'+s]@unit((w-e)-((w-e)@u)*u)
def seen_elbow(P,X,s='.R',way=(1.,0,0)):      # the bend of the arm you can see, from the side: the middle of the flesh above the elbow against below it
    a,c=P[IDX['upperarm01'+s]],P[IDX['wrist'+s]]; line=unit(c-a); L=np.linalg.norm(c-a); fr_=unit(np.array(way)-(np.array(way)@line)*line); Y=X[np.isin(np.argmax(WB,1),[IDX[n+s] for n in('upperarm01','upperarm02','lowerarm01','lowerarm02','wrist')])]; r=[]
    for t in(.3,.36,.42,.62,.75,.88): z=(Y[np.abs((Y-a-line*L*t)@line)<1.2]-a)@fr_; r.append((L*t,(z.max()+z.min())/2))
    r=np.array(r); g=[np.degrees(np.arctan(np.polyfit(*r[q].T,1)[0])) for q in(slice(0,3),slice(3,6))]; return round(float(g[1]-g[0]),1)
def balance(D,P,pr,X,kg=75.,db=10.):      # how far his weight and the dumbbells' together sit in front of the middle of his feet, cm. Shares of body weight and centres: Dempster's, from memory of the textbook table, rounded
    m=lambda b:(P[IDX[b+'.R']]+P[IDX[b+'.L']])/2; hip,kn,an_,sh,el,wr=(m(b) for b in('upperleg01','lowerleg01','foot','upperarm01','lowerarm01','wrist')); hd=P[IDX['head']]+D['head']@np.array([1.,7.,0]); ft=skinof(X,'foot','toe')[:,0]; mid=(ft.min()+ft.max())/2
    q=[(.497,(hip+sh)/2),(.081,hd),(.056,sh+(el-sh)*.44),(.044,el+(wr-el)*.68),(.2,hip+(kn-hip)*.43),(.093,kn+(an_-kn)*.43)]+[(db/kg,w[1]) for w in pr if w[0]=='db']; return round(float((sum(s*c[0] for s,c in q)+.029*mid)/(sum(s for s,_ in q)+.029)-mid),1)
for k in(40,30,20,10,1): D,P,pr,X=at_('rdl',k); g=balance(D,P,pr,X); print('LOG rdl',k,'weight in front of mid-foot cm',g,'OFF: tipping' if abs(g)>6 else '')
for k in(40,30,20,10,1): D,P,pr,X=at_('rdl',k); b=seen_elbow(P,X); print('LOG rdl',k,'elbow bend you can see',b,'OFF: bent backwards' if b<-3 else '')
for ex,ks in(('bridge',(0,10,20,30,40)),('toohigh',(40,)),('bridgesit',(0,20,40)),('bridgefeet',(40,)),('bridgelift',(40,)),('bridgetowel',(0,))):      # the bridge: the weight across the front of the hips (how far up his trunk from the hip joints), both wrists, the elbows you can see, knees over toes, neck
    for k in ks:
        D,P,pr,X=at_(ex,k); h=(P[IDX['upperleg01.L']]+P[IDX['upperleg01.R']])/2; up=float((h-pr[0][1])@weight_frame(D)[:,0]); w=[an(P[IDX['lowerarm01'+s]],P[IDX['wrist'+s]],P[IDX['wrist'+s]]+D['wrist'+s]@HAND[s]['hd']) for s in('.R','.L')]; e=[an(*(P[IDX[b+s]] for b in('upperarm01','lowerarm01','wrist'))) for s in('.R','.L')]
        kt=[]      # how far each knee is to the side of the line from hip to ankle, out +
        for s,sg in(('.R',1),('.L',-1)): a_,b_,c_=P[IDX['upperleg01'+s]],P[IDX['lowerleg01'+s]],P[IDX['foot'+s]]; f=(b_[0]-a_[0])/(c_[0]-a_[0]); kt.append(round(float(sg*(b_[2]-a_[2]-(c_[2]-a_[2])*f)),1))
        o=[n for n,q in(('weight too far up his stomach',up>13.2),('wrist',max(180-x for x in w)>45),('knees',max(map(abs,kt))>4)) if q]; print('LOG',ex,k,'weight above the hip joints cm',round(up,1),'wrists bent',[round(180-x,1) for x in w],'elbows',e,'knees out of line cm',kt,'neck to chest',round(pit(D['head'])-pit(D['spine01']),1),'OFF: '+', '.join(o) if o else '')
for ex,k in(('couchin',22),('couchin',40),('couch',0),('couch',40)):
    D,P,pr,X=at_(ex,k); print('LOG',ex,k,'front knee past ankle cm',round(float(P[IDX['lowerleg01.L']][0]-P[IDX['foot.L']][0]),1),'pelvis lean',pit(D['root']),'low back bend',round(pit(D['spine03'])-pit(D['root']),1),'shoulder-hip-knee',an(J(P,'upperarm01'),J(P,'upperleg01'),J(P,'lowerleg01')))
for ex,ks in(('sarow',(0,10,20,30,40)),('twisted',(0,20,40)),('rowon',(0,4,8,10,12,14,16,20,28,40))):      # the row: arms that never look bent backwards, the wrists, hand under shoulder and knee under hip, back and neck in one line, chest square to the floor until it goes wrong, the elbow close and the weight ending by the hip
    for k in ks:
        D,P,pr,X=at_(ex,k); j=lambda b,s:P[IDX[b+s]]; e=[seen_elbow(P,X,s,fold_way(D,s)) for s in('.R','.L')]; tw=round(float(np.degrees(np.arcsin((D['spine01']@np.array([0,0,1.]))[1]))),1); sup=(j('wrist','.L')+j('finger3-1','.L'))/2-j('upperarm01','.L'); kn=j('lowerleg01','.L')-j('upperleg01','.L'); w=pr[0][1]; wr=round(180-an(j('lowerarm01','.R'),j('wrist','.R'),j('wrist','.R')+D['wrist.R']@HAND['.R']['hd']),1); nk=round(pit(D['head'])-pit(D['spine01']),1); on=ex!='rowon' or k==40
        o=[n for n,q in(('elbow backwards',min(e)<-3),('wrist',wr>25),('hand not under shoulder',on and max(abs(sup[0]),abs(sup[2]))>5),('knee not under hip',on and max(abs(kn[0]),abs(kn[2]))>4),('neck',on and abs(nk)>15),('chest',ex=='sarow' and abs(tw)>3 or ex=='twisted' and k==40 and tw<25),('weight not below shoulder',ex=='sarow' and k==0 and np.abs((w-j('upperarm01','.R'))[[0,2]]).max()>4),('elbow away from his side',ex=='sarow' and j('lowerarm01','.R')[2]-j('upperarm01','.R')[2]>8)) if q]
        print('LOG',ex,k,'elbows you can see',e,'wrist',wr,'chest twist',tw,'back slope',round(90+pit(D['spine03']),1),'neck to back',nk,'hand from under shoulder',sup[[0,2]].round(1),'knee from under hip',kn[[0,2]].round(1),'weight from shoulder',(w-j('upperarm01','.R')).round(1),'from hip',(w-j('upperleg01','.R')).round(1),'elbow out',(j('lowerarm01','.R')-j('upperarm01','.R'))[2].round(1),'OFF: '+', '.join(o) if o else '')
def bones_at(ex,k): D,P,pr,X=at_(ex,k); pose_bones(D,P); return D,P,{o.name:ours(np.array([v.co[:] for v in o.data.vertices])) for o,b in zip(OBJ,BONES) if b[3] in('scapula','patella','tibia') or b[3].startswith('rib') or b[3]=='spine'}
for k in(0,20,40):
    D,P,Q=bones_at('sarow',k); s_=next(v for n,v in Q.items() if 'scapula' in n); sp_=np.concatenate([v for n,v in Q.items() if 'thoracic vertebra' in n]); rb=np.concatenate([v for n,v in Q.items() if n.startswith('right') and 'rib' in n]); T=D['spine01']; loc=(s_-P[IDX['spine01']])@T; sl=(sp_-P[IDX['spine01']])@T
    d=np.array([np.linalg.norm(rb-q,axis=1).min() for q in s_[::15]]); print('LOG row',k,'blade edge to spine cm',round(float(loc[:,2].min()-sl[:,2].mean()),1),'nearest rib cm',d.min().round(1),'chest twist',round(float(np.degrees(np.arcsin((T@np.array([0,0,1.]))[1]))),1),'elbow',an(J(P,'upperarm01'),J(P,'lowerarm01'),J(P,'wrist')))
for ex,k in(('couch',0),('couch',40),('bridge',40),('rdl',1)):
    bones_at(ex,k); print('LOG kneecap',ex,k,'tendon length off by cm',round(float(POSED['cap'][0]),2),'of',round(float(LT),1))
