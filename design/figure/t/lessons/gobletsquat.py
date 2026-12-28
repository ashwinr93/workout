# The goblet squat. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' part goes from standing (0) to thighs just past level (1); 'lift' from the dumbbell in one hand by his side (0) to both hands cupping its top (1).
HALF,LEVEL,CAVES=.5,.965,.75      # how far down he waits while the hips are talked about; where his thighs are level, before he sinks just past it; where the knees' fault is shown (moves.py CAVEAT)
UP1,UP2=.46,.62      # of the lift: the dumbbell is at his chest; his other hand has its top
BEATS=[
 B([('next',.4),('name',1.4),('sets',2.8),('target',4.),('rest',5.5)],[('open','plain',0,0,.6),('open','plain',0,1,2.),('open','plain',1,1,.2),('open','plain',1,0,1.4),('open','plain',0,0,.4),('open','plain',0,1,1.8),('open','plain',1,1,.2),('open','plain',1,0,1.3)]),
 B([('works',.35)],[('work','real',0,0,.5),('work','real',0,1,2.),('work','real',1,1,.2),('work','real',1,0,1.6),('work','real',0,0,.3)],[C(.5,2.4,'Quads'),('point',.55,1.75,'quad',1.,-.45),C(2.45,4.5,'Glutes'),('point',2.5,4.4,'glute',-1.,-.4)]),
 B([('kit',.35),('setup0',2.3)],[('front','plain',0,0,1.4),('front','plain',0,1,1.),('front','plain',1,1,3.5)],[C(.4,1.7,'Dumbbell','just one'),C(2.35,3.8,'Feet','a little wider than hips'),('wide',2.5,3.8),C(3.85,5.8,'Toes','turned slightly out'),('toes',3.9,5.8)]),
 B([('setup1',.3)],[('lift','plain',0,UP1,2.),('lift','plain',UP1,UP2,.9),('lift','plain',UP2,1,1.6),('lift','plain',1,1,2.6)],[C(.35,2.65,'Dumbbell upright','against your chest'),C(2.75,4.5,'Under your chin','hands cupping the top'),C(4.6,7.,'Weight in front','helps you stay upright'),('point',4.7,7.,'weight',1.,.35)]),
 B([('setup2',.3)],[('lift','plain',1,1,4.3)],[C(.35,1.5,'Elbows in'),('tuck',.4,1.6),C(1.6,4.2,'Core braced','keeps your spine steady'),('core',1.7,4.2)]),
 B([('move0',1.1),('move1',4.)],[('back','plain',0,1,1.),('rep','plain',0,0,.2),('rep','plain',0,HALF,1.7),('rep','plain',HALF,HALF,.9),('rep','plain',HALF,LEVEL,1.5),('rep','plain',LEVEL,LEVEL,1.7),('rep','plain',LEVEL,1,.8),('rep','plain',1,1,1.6)],[C(1.2,3.7,'Hips back','and down'),('hips',1.3,3.7),C(4.05,6.95,'Thighs level','then just past it'),('thigh',5.4,9.3),C(7.05,9.3,'Going deeper','works your glutes more')]),
 B([('move2',.4)],[('rep','plain',1,1,.9),('rep','plain',1,0,2.4),('rep','plain',0,0,.7)],[C(.95,2.55,'Push both feet','into the floor'),('press',1.,2.5),C(2.65,3.9,'Stand tall'),('rise',1.1,3.1)]),
 B([('feel0',.6),('feel1',3.9)],[('to','plain',0,1,.6),('work','real',0,0,.3),('work','real',0,1,1.4),('work','real',1,1,.15),('work','real',1,0,1.3),('to','plain',1,0,.7),('to','plain',0,0,2.2)],[C(.7,1.85,'Front thighs'),('point',.95,1.85,'quad',1.,-.45),C(1.9,3.6,'Glutes'),('point',1.95,3.5,'glute',-1.,-.4),C(3.95,4.75,'Core'),('core',4.,4.8),C(4.8,6.6,'Upper back','holding the weight up'),('point',4.85,6.6,'blade',-1.,-.3,.075)]),
 B([('watch0',1.4)],[('down','plain',0,CAVES,1.5),('cave','plain',0,0,.6),('cave','plain',0,1,1.),('cave','plain',1,1,.8),('cave','plain',1,0,.9),('cave','plain',0,0,1.3),('down','plain',CAVES,0,1.3)],[('fault',1.6,6.),C(2.4,3.8,'Not this','Knees caving in',True),C(4.,6.,'This','Knees in line with toes')]),
 B([('remember',.2),('key',1.15)],[('down','plain',0,1,1.9),('down','plain',1,1,1.8),('down','plain',1,0,1.5),('to','plain',1,1,.5)],[C(1.15,2.,'Chest tall'),C(2.05,4.1,'Elbows in','inside your knees'),('inside',2.05,3.7)]),
]
REP=[('work','real',0,0,1.),('work','real',0,1,2.3),('work','real',1,1,.2),('work','real',1,0,1.6),('work','real',0,0,.3)]      # down, up; starts and ends standing, so it joins the lesson and itself
# each reminder comes up as its own movement starts; no line on the thigh: seen at this angle a level thigh looks tilted
REMIND=[('Hips back','and down',.3,3.1,'hips',1.),('Thighs level','then just past it',1.5,3.9,None,99),('Knees','in line with your toes',.3,5.,None,99),('Elbows in','inside your knees',.6,4.4,None,99),('Push both feet','into the floor',3.1,5.2,'press',3.2)]
SAME={'Hips back':'move0','Thighs level':'move1','Knees':'watch0','Elbows in':'key','Push both feet':'move2'}
def wide(m):      # straight down from the outside of each hip: his feet are outside it
    for s in('','L'): h,f=m.at('side'+s),m.at('sideF'+s); m.line([h,[h[0],f[1]]]); m.dot(h,.012)
def toes(m):
    for s in('','L'): a,b=m.at('toe'+s),m.at('way'+s); m.arrow([a+(b-a)*.7,a+(b-a)*(1.6+.5*m.grow())])
def tuck(m):      # each elbow, brought in from outside
    for n,v in(('elbow',-1),('elbowL',1)): c=m.reach(m.at(n)-[0,.012],(v,0)); m.arrow([c+[v*.10,0],c+[v*.09*(1-m.grow(.4)),0]])
def core(m): c=m.reach(m.at('stomach')+[0,.075],(1,.1)); m.arrow([c+[.11,.011],c])      # his stomach, from under his elbow; it only points, so it doesn't say to suck it in
def hips(m): c=m.reach(m.at('glute'),(-1,-.1)); m.arrow([c,c+np.array([-.05-.06*m.grow(),0])/m.z])
def thigh(m): a,b=m.at('hip'),m.at('knee'); m.line([[a[0],b[1]],b],a=.5,w=.006); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)      # his thigh, and level
def press(m): c=m.at('sole')+[.012,.03]; m.arrow([c,c+np.array([0,.03+.02*m.grow()])])
def rise(m):
    for n,o in(('glute',.03),('shoulder',.03)): c=m.reach(m.at(n),(-1,0),o); m.arrow([c+[0,.05],c-[0,.05]])
def fault(m):      # where each knee belongs, over the toes, stays where it was; the knees leave it
    p,j=('cave',0) if m.p=='cave' else (m.p,m.i); q=A(p); d=0.
    for s in('','L'):
        k,t=np.array(q['knee'+s][j]),np.array(q['toe'+s][j]); m.line([k,t]); n=m.at('knee'+s); d=min(1.,abs(n[0]-k[0])/.03); m.dot(k,.012)
        if d>.15: m.line([n,t],AMBER,.0095,d); m.dot(n,.012,AMBER,d)
def inside(m):      # his elbows, between a faint line up from each knee; no arrows: pointing in from the knees they said to bring the knees in, the very mistake
    if m.i<m.last*.6: return
    for s in('','L'): k,e=m.at('knee'+s),m.at('elbow'+s); m.line([[k[0],k[1]-.01],[k[0],e[1]-.05]],a=.6,w=.006); m.dot(e)
MARKS.update(wide=wide,toes=toes,tuck=tuck,core=core,hips=hips,thigh=thigh,press=press,rise=rise,fault=fault,inside=inside)
ON.update(wide='bk',thigh='b',fault='bk',inside='bk')
