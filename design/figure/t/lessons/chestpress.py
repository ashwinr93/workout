# The machine chest press. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
# Every part is shown mirrored (~): the weight stack is to the right, so the words keep their corner over the handles. Both sides of him do the same, so nothing is lost.
# Parts: 'work' (all of him: the weights just apart 0, pressed out 1), 'first' (the same, from the weights resting), 'fit' (from in front: the seat too low 0, the handles level with the middle of his chest 1), 'pin' (the pin half out 0, in 1), 'feet' (his feet, close), 'sit' (sat up 0, back against the pad 1), 'grab' (hands from his thighs 0, shut round the handles 1), 'elbows' (from above and in front), 'gap' (the weights, close: up 1, just apart 0), 'near' (his chest and arms, closer, for the red), 'fault' (shoulders climbing as he presses), 'fix' (shrugged 0, down 1), 'set' (part-way through a press: shoulders forward 0, back 1), 'soft' (from his side: pressing to an elbow that stays soft).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.85)],[('work~','real',1,1,.3),('work~','real',1,0,1.9),('work~','real',0,0,.2),('work~','real',0,1,1.5),('work~','real',1,1,1.8)],[C(3.95,4.7,'Chest'),('land',3.95,4.7,'chest'),C(4.75,5.65,'Triceps','backs of your arms'),('land',4.75,5.65,'tri')]),
 B([('kit',.2),('setup0',2.1)],[('work~','plain',1,1,2.),('fit~','plain',0,0,.7),('fit~','plain',0,1,1.8),('fit~','plain',1,1,1.7)],[C(.3,1.9,'The machine','a chest press'),C(2.1,4.25,'Seat','raise or lower it'),('lift',2.5,4.25),C(4.35,6.1,'Handles','level with mid-chest'),('level',4.5,6.1)]),
 B([('setup1',.15)],[('pin~','plain',0,0,.6),('pin~','plain',0,1,1.1),('pin~','plain',1,1,3.)],[C(.2,4.55,'Start light','pin fully in'),('push',.3,1.9)]),
 B([('setup2',.15)],[('feet~','plain',0,0,3.3)],[C(.2,3.15,'Feet flat','on the floor'),('ring',.5,3.15)]),
 B([('setup3',.15)],[('sit~','plain',0,0,.2),('sit~','plain',0,1,1.3),('grab~','plain',0,1,1.9),('grab~','plain',1,1,.8)],[C(.2,1.6,'Sit back','against the pad'),('rear',.2,1.5),C(1.7,4.05,'Grip','in the middle'),('hands',2.9,4.05)]),
 B([('move0',.15)],[('first~','plain',0,0,.3),('first~','plain',0,1,2.2),('first~','plain',1,1,.5)],[C(.2,2.85,'Breathe out','press the handles away'),('away',.4,2.6)]),
 B([('move1',.1)],[('elbows~','plain',0,0,.4),('elbows~','plain',0,1,2.),('elbows~','plain',1,1,.2),('elbows~','real',1,1,1.9)],[C(.2,2.6,'Elbows','closing in'),('inward',.3,2.5),C(2.7,4.4,'Your chest','does the work')]),
 B([('move2',.15),('move3',4.3)],[('work~','plain',1,1,.2),('work~','plain',1,0,3.4),('gap~','plain',1,0,1.6),('gap~','plain',0,0,1.4)],[C(.2,3.5,'Breathe in','bring them back slowly'),('home',.4,3.4),C(3.8,6.5,'Stop','before they touch'),('ring1',5.1,6.5,'chpgapA',.10)]),
 B([('feel0',.15)],[('near~','real',0,0,.2),('near~','real',0,1,1.5),('near~','real',1,1,1.3)],[C(.2,1.4,'Feel it here','across your chest'),('land',.3,1.4,'chest'),C(1.5,2.9,'And here','backs of your arms'),('land',1.6,2.9,'tri')]),
 B([('watch0',.15)],[('fault~','plain',0,0,.4),('fault~','plain',0,1,1.7),('fault~','plain',1,1,.9),('fix~','plain',0,1,1.1),('fix~','plain',1,1,1.6)],[C(.5,2.95,'Not this','shoulders by your ears',True),('hunch',1.,2.95),('drop',3.1,5.),C(4.05,5.6,'This','shoulders down')]),
 B([('remember',.1),('key',1.)],[('set~','plain',0,0,.6),('set~','plain',0,1,1.),('set~','plain',1,1,.3),('soft~','plain',.4,1,1.4),('soft~','plain',1,1,1.3),('work~','real',0,0,.7)],[C(.6,1.85,'Shoulders back'),('nearback',.6,1.85),C(2.,4.5,"Don't lock",'keep your elbows soft'),('ring1',3.,4.5,'chpelbR',.085,.035)]),
]
REP=[('work~','real',0,0,.2),('work~','real',0,1,1.6),('work~','real',1,1,.4),('work~','real',1,0,2.9),('work~','real',0,0,.3)]      # out, and slowly back; starts and ends with the weights just apart, so it joins the lesson and itself
REMIND=[('Breathe out','press the handles away',.15,1.95,'away',.25),('Breathe in','bring them back slowly',2.1,5.1,'home',2.25),("Don't lock",'keep your elbows soft',1.,2.8,'ring1',1.6,'chpelbR',.07),('Shoulders down','keep them low',.2,4.,'sink',.6),None]
SAME={'Breathe out':'move0','Breathe in':'move2',"Don't lock":'key','Shoulders down':'watch0'}
SPOT={'chest':('chpchestL',(-.3,-1.)),'tri':('chptriR',(1.,-.35))}
def edge(m,n,way,off=.024,far=.35):      # just outside him, coming from (x right, y down) to a place on him: an arrow stops there and never lies over him
    T=np.asarray(mask(m.p,m.i).getchannel('R'))>128; h,w_=T.shape; v=np.array(way,float); v/=np.linalg.norm(v); c=m.at(n)
    for d in np.arange(0,far,.003):
        x,y=(c+v*d/m.z)*[w_,h]
        if not(0<=x<w_ and 0<=y<h) or not T[int(y),int(x)]: return c+v*(d+off)/m.z,v/m.z
    return c+v*off/m.z,v/m.z
def land(m,n): c,k=edge(m,*SPOT[n]); m.arrow([c+k*.10,c+k*.035*(1-m.grow(.4))])
def ring1(m,n,r,up=0.): c=m.at(n)-np.array([0.,up])/m.z; m.line([c+np.array([np.cos(g),np.sin(g)])*r*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)])
def hands(m): ring1(m,'chphandR',.07); ring1(m,'chphandL',.07)
def lift(m): x,y=m.at('chpseat',-1); m.arrow([[.705,y+.05],[.705,y+.05-.15*max(.3,m.grow(1.4))]])      # beside the seat, the way it goes up
def level(m): a,b=m.at('chphandR'),m.at('chphandL'); c=(a+b)/2; g=max(.15,m.grow()); m.line([a,a+(c-a)*g]); m.line([b,b+(c-b)*g]); m.dot(c,.013)      # from the middle of each handle to the middle of his chest: one level line
def push(m): o=m.at('chppinin'); v=(m.at('chppin')-o)*m.z; v=v/np.linalg.norm(v)/m.z; c=o-v*.035; m.arrow([c-v*(.05+.03*m.grow(.4)),c])      # behind the pin's knob, the way it goes in
def ring(m):      # a ring on the floor round each foot; what passes behind him is left out
    T=taken(m.p,m.i,4); h,w_=T.shape
    for s in'RL':
        q=np.array([m.at(f'chpring{s}{i}') for i in range(25)]); q=np.concatenate([a+(b-a)*np.linspace(0,1,8,endpoint=False)[:,None] for a,b in zip(q,q[1:])]+[q[-1:]]); ok=[0<=x<w_ and 0<=y<h and not T[int(y),int(x)] for x,y in q*[w_,h]]; k=0
        while k<len(q):
            n=k
            while n<len(q) and ok[n]: n+=1
            if n-k>6: m.line(q[k:n])
            k=n+1
def path(m,back):      # over the far hand, along the way the handles go
    q=np.array(A(m.p)['chphandL']); a,b=q[0]-[0,.10],q[-1]-[0,.10]; d=b-a; a,b=a-d*.25,b+d*.25; a,b=(b,a) if back else (a,b); m.arrow([a,a+(b-a)*max(.4,m.grow(1.2))])
def away(m): path(m,0)
def home(m): path(m,1)
def inward(m):      # from the side of the picture to just outside each elbow: they grow as the elbows close in
    for s in'RL': e=m.at('chpelb'+s); g=np.sign(e[0]-.5); m.arrow([[.5+g*.41,e[1]],[e[0]+g*.06,e[1]]])
def over(m,col,up):      # over each shoulder
    for s in'RL': c=m.at('chptop'+s)-[0,.035]; a,b=c,c-[0,.05+.06*m.grow(.6)]; m.arrow([a,b] if up else [b,a],col)
def hunch(m): over(m,AMBER,1)
def drop(m): over(m,WHITE,0)
def sink(m): c=m.at('chpshoL')-[.04,.045]; m.arrow([c-[0,.045+.03*m.grow(.6)],c])      # over his far shoulder, down
def rear(m): c,k=edge(m,'chptopL',(-1.,0.)); m.arrow([c+k*.17,c+k*(.17-.15*max(.35,m.grow(1.)))])      # from in front of his shoulders, back toward the pad
def nearback(m): c=m.at('chpfrontR')+[.022,-.022]; m.arrow([[.48,c[1]-.012],c])      # its head on the front of his near shoulder, going back with it
MARKS.update({None:lambda m:None}); MARKS.update(land=land,ring1=ring1,hands=hands,lift=lift,level=level,push=push,ring=ring,away=away,home=home,inward=inward,hunch=hunch,drop=drop,sink=sink,rear=rear,nearback=nearback)
ON.update(land='k',ring1='bk',hands='bk',level='bk',ring='k',rear='k',nearback='b')
