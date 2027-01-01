# The goblet squat. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work' and 'side' parts go from standing (0) to thighs just past level (1); 'lift' from the dumbbell in one hand by his side (0) to both hands cupping its top (1); 'knees' from just where 'cave' starts (0) to the bottom (1); 'cave', on the way up, from knees over his toes (0) to fallen in (1).
# Parts: 'work' (all of him, nearly side-on: the loop), 'front' (all of him, the dumbbell by his side), 'stance' (hips to feet), 'lift', 'hold' (close on his hands), 'tuck' (his elbows from in front), 'side', 'low' (close on his feet), 'cave' and 'knees' (from in front, low down).
HALF,LEVEL=.5,.965      # how far down he waits while the hips are talked about; where his thighs are level, before he sinks just past it
UP1=.46      # of the lift: the dumbbell is at his chest
BEATS=[
 B([('next',.3),('name',1.3),('works',2.65)],[('work','real',0,0,.3),('work','real',0,1,2.3),('work','real',1,1,.85),('work','real',1,0,1.85),('work','real',0,0,.3)],[C(2.95,4.05,'Quads','front of your thighs'),('point',2.95,4.05,'bqquad',1.,-.3),C(4.1,5.4,'Glutes'),('point',4.15,5.4,'bqglute',-1.,-.25)]),
 B([('kit',.35),('setup0',2.2)],[('front','plain',0,0,2.1),('stance','plain',0,0,3.7)],[C(.35,2.,'One dumbbell'),('one',.45,2.),C(2.2,3.85,'Feet','just past hip width'),('wide',2.4,3.85),C(3.95,5.6,'Toes','turned slightly out'),('toes',4.,5.6)]),
 B([('setup1',.3)],[('lift','plain',0,UP1,1.7),('lift','plain',UP1,1,1.9),('hold','plain',0,0,1.3),('side','plain',0,0,2.2)],[C(.35,2.5,'Hold it upright','against your chest'),C(2.6,4.8,'Under your chin','hands cup the top'),C(5.,7.,'The weight','keeps you upright'),('front',5.05,7.)]),
 B([('setup2',.3)],[('tuck','plain',0,0,1.6),('side','plain',0,0,2.8)],[C(.35,1.5,'Elbows in'),('in_',.4,1.6),C(1.7,4.2,'Brace','steadies your spine'),('core',1.75,4.2)]),
 B([('move0',.3),('move1',3.1)],[('side','plain',0,0,.4),('side','plain',0,HALF,2.),('side','plain',HALF,HALF,.6),('side','plain',HALF,LEVEL,1.5),('side','plain',LEVEL,LEVEL,1.5),('side','plain',LEVEL,1,.7),('side','plain',1,1,1.6)],[C(.35,2.9,'Hips back','and down'),('hips',.4,2.8),C(3.1,5.9,'Thighs level','with the floor'),('thigh',4.4,8.2),C(6.,8.2,'Going deeper','works your glutes more')]),
 B([('move2',.3)],[('low','plain',1,1,1.8),('side','plain',1,0,2.),('side','plain',0,0,.7)],[C(.35,1.8,'Both feet','push into the floor'),('press',.35,1.8),C(1.95,4.3,'Breathe out','and stand tall')]),
 B([('feel0',.3),('feel1',2.95)],[('work','real',0,0,.1),('work','real',0,1,1.3),('work','real',1,1,.2),('work','real',1,0,1.2),('side','plain',0,0,3.)],[C(.35,1.5,'Quads','front of your thighs'),('point',.4,1.5,'bqquad',1.,-.3),C(1.55,2.75,'Glutes'),('point',1.6,2.7,'bqglute',-1.,-.25),C(2.95,3.75,'Core'),('core',2.95,3.75),C(3.8,5.7,'Upper back','holding the weight up'),('point',3.85,5.7,'gsqback',-1.,-.2)]),
 B([('watch0',.4)],[('cave','plain',0,0,.5),('cave','plain',0,1,1.1),('cave','plain',1,1,.9),('cave','plain',1,0,1.1),('cave','plain',0,0,1.6)],[C(.6,2.6,'Not this','knees caving in',True),('fault',.4,5.1),C(2.9,5.1,'This','knees over your toes')]),
 B([('remember',.3),('key',1.3)],[('knees','plain',0,0,.9),('knees','plain',0,1,1.6),('knees','plain',1,1,1.6),('work','plain',1,0,1.7),('work','plain',0,0,.2)],[C(1.25,2.35,'Chest tall'),C(2.4,4.05,'Elbows','inside your knees'),('inside',2.4,4.05)]),
]
REP=[('work','real',0,0,.4),('work','real',0,1,2.3),('work','real',1,1,.2),('work','real',1,0,1.7),('work','real',0,0,.4)]      # down, up; starts and ends standing, so it joins the lesson and itself
REMIND=[('Hips back','and down',.3,2.5,'hips',.4),('Chest tall',None,.6,3.,None,99),('Knees','over your toes',.8,3.2,None,99),('Elbows','inside your knees',.8,3.2,None,99),('Both feet','push into the floor',2.7,4.5,None,99)]
SAME={'Hips back':'move0','Chest tall':'key','Knees':'watch0','Elbows':'key','Both feet':'move2'}
def ring(m,c,rx,ry): m.line([c+np.array([np.cos(g)*rx,np.sin(g)*ry])*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,50)])
def one(m): ring(m,m.at('weight'),.07,.08)
def wide(m):      # straight down from the outside of each hip: his feet are outside it
    for s in('','L'): h,f=m.at('side'+s),m.at('sideF'+s); e=np.array([h[0],f[1]]); m.line([h,h+(e-h)*max(.1,m.grow(.6))]); m.dot(h,.013); m.dot(e,.013)
def toes(m):      # on the floor, the way each foot points
    for s in('','L'): a,b=m.at('toe'+s),m.at('way'+s); m.arrow([a+(b-a)*.6,a+(b-a)*(1.3+.75*m.grow())])
def front(m): ring(m,m.at('weight')+[.004,0],.052,.085)      # the dumbbell itself: an arrow at it said to push it into his chest
def in_(m):      # each elbow, brought in from outside
    for n,v in(('elbow',-1),('elbowL',1)): c=m.reach(m.at(n)-[0,.012],(v,0),.015); m.arrow([c+[v*.11,0],c+[v*.05*(1-m.grow(.4)),0]])
def core(m): c=m.reach(m.at('gsqbelly'),(1,0),.012); m.arrow([c+np.array([.15,0])/m.z,c+np.array([.05*(1-m.grow(.4)),0])/m.z])      # his stomach; it only points, so it doesn't say to suck it in
def hips(m): c=m.reach(m.at('bqglute'),(-1,0),.03); k=max(.35,m.grow()); m.arrow([c-[0,.03],c+np.array([-.09,.0])/m.z*k+[0,.115*k-.03]])      # behind his hips, back and down
def thigh(m): a,b=m.at('hip'),m.at('knee'); y=b[1]; m.behind([a[0]-.14,y],[b[0]+.22,y])      # level, at the height of his knee, behind him
def press(m):      # one under the middle of each foot, down into the floor
    for s in('','L'): a,b=m.at('heel'+s),m.at('toe'+s); c=(a+b)/2+[0,.055]; m.arrow([c,c+[0,.05+.07*m.grow()]])
def fault(m):      # where each knee belongs, over the toes, stays where it was; the knees leave it
    q=A('cave'); d=0.
    for s in('','L'):
        k,t=np.array(q['knee'+s][0]),np.array(q['toe'+s][0]); t=k+(t-k)*.93; m.line([k,t]); n=m.at('knee'+s); d=min(1.,abs(n[0]-k[0])/.03); m.dot(k,.012)
        if d>.15: m.line([n,t],AMBER,.0095,d); m.dot(n,.012,AMBER,d)
def inside(m):      # round each elbow, and nothing at the knees: pointing in from them would say to bring the knees in, the very mistake
    for s in('','L'): ring(m,m.at('elbow'+s)+[0,-.005],.05,.055)
MARKS.update({None:lambda m:None}); MARKS.update(one=one,wide=wide,toes=toes,front=front,in_=in_,core=core,hips=hips,thigh=thigh,press=press,fault=fault,inside=inside)
ON.update(one='bk',front='bk',wide='bk',fault='bk',inside='bk')
