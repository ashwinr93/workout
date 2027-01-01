# The box squat to a bench. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work' and 'rep' parts go from standing (0) to touching the seat (1); 'step' from a step in front of the bench (0) to just in front of it (1); 'seat' from a seat below the one that leaves his thighs level (0) to one above it (1); 'cave', on the way up, from knees over his toes (0) to fallen in (1).
# Parts: 'work' (all of him, nearly side-on: the loop), 'step' and 'kit' (further round, with and without dumbbells), 'rep' and 'seat' (from the side), 'front' and 'db' (from in front), 'feet' (his toes, from above), 'low' (close on a heel, as he rises: from .7 to .4 of the way down), 'meet' (close on the seat: from .6 of the way down), 'cave' (from in front).
HALF,LEAN=.5,.75      # how far down he goes while the hips are talked about, and then, starting again, the back: he never rests on the seat, nor waits long in a half squat
OFF,PUSH,NEAR=.7,.4,.6      # where 'low' starts and ends, and where 'meet' starts
BEATS=[
 B([('next',.3),('name',1.3),('works',3.1)],[('work','real',0,0,.15),('work','real',0,1,1.75),('work','real',1,1,.1),('work','real',1,0,1.3),('work','real',0,0,.75),('work','real',0,.5,.6),('work','real',.5,.5,.4),('work','real',.5,0,.55)],[C(3.3,4.15,'Quads','front of your thighs'),('front',3.35,4.05),C(4.25,5.5,'Glutes'),('point',4.5,5.1,'bqglute',-1.,-.25)]),
 B([('kit',.35),('setup0',3.95)],[('step','plain',0,0,1.9),('kit','plain',0,0,1.75),('step','plain',0,0,.5),('step','plain',0,1,2.5),('step','plain',1,1,1.3)],[C(.35,1.85,'Bench','or a sturdy chair'),C(1.95,3.6,'Dumbbells','if you like'),C(4.,7.8,'Stand close','no need to look back')]),
 B([('setup1',.3)],[('rep','plain',0,1,1.7),('rep','plain',1,1,1.75),('seat','plain',.5,1,.8),('seat','plain',1,1,.5),('seat','plain',1,0,.9),('seat','plain',0,0,.75),('seat','plain',0,.5,.6),('rep','plain',1,0,1.4)],[C(.4,3.4,'Thighs level','when you sit'),('thigh',1.7,3.4),C(3.55,4.75,'Higher seat','easier'),('up',3.5,4.75),C(4.85,6.3,'Lower seat','harder'),('down',4.8,6.3)]),
 B([('setup2',.35)],[('front','plain',0,0,1.9),('feet','plain',0,0,2.)],[C(.4,1.85,'Feet','shoulder-width apart'),('feet',.45,1.85),C(1.95,3.85,'Toes','turned slightly out'),('toes',2.,3.85)]),
 B([('setup3',.3)],[('front','plain',0,0,1.9),('db','plain',0,0,2.4)],[C(.35,1.8,'Arms','by your sides'),C(1.95,4.2,'Dumbbells','if you use them')]),
 B([('move0',.3),('move1',5.8)],[('rep','plain',0,0,.7),('rep','plain',0,HALF,2.2),('rep','plain',HALF,HALF,1.),('rep','plain',HALF,0,1.4),('rep','plain',0,0,.35),('rep','plain',0,LEAN,2.3),('rep','plain',LEAN,LEAN,2.75)],[C(.4,4.1,'Hips back','and bend your knees'),('hips',.9,3.9),C(5.85,10.6,'Chest forward','a little, back straight'),('stick',7.4,10.6)]),
 B([('move2',.6)],[('rep','plain',LEAN,1,.8),('rep','plain',1,1,.2),('rep','plain',1,OFF,.6),('low','plain',0,1,1.5),('rep','plain',PUSH,0,1.5),('rep','plain',0,0,.7)],[C(1.65,3.05,'Push','through your heels'),('press',1.65,3.05),C(3.15,5.2,'Up together','hips and shoulders'),('rise',3.15,4.6)]),
 B([('feel0',.4)],[('work','real',0,0,1.9),('work','real',0,.6,.9),('work','real',.6,0,.9),('work','real',0,0,.1)],[C(.5,1.95,'Front thighs'),('front',.55,1.95),C(2.05,3.7,'Buttocks'),('point',2.1,3.6,'bqglute',-1.,-.25)]),
 B([('watch0',.4)],[('cave','plain',0,0,.5),('cave','plain',0,1,1.1),('cave','plain',1,1,.9),('cave','plain',1,0,1.1),('cave','plain',0,0,1.6)],[C(.6,2.6,'Not this','knees caving in',True),('fault',.4,5.1),C(2.9,5.1,'This','knees in line with toes')]),
 B([('remember',.2),('key',1.15)],[('rep','plain',0,NEAR,1.2),('meet','plain',0,1,1.4),('meet','plain',1,1,.25),('meet','plain',1,0,.95),('work','plain',NEAR,0,1.3),('work','plain',0,0,.2)],[C(1.25,3.8,'Touch lightly','then stand'),('meet',1.3,3.3)]),
]
REP=[('work','real',0,0,.7),('work','real',0,1,2.3),('work','real',1,1,.2),('work','real',1,0,1.7),('work','real',0,0,.4)]      # sits back, touches, stands; starts and ends standing, so it joins the lesson and itself
REMIND=[('Hips back','and bend your knees',.5,3.,'hips',.8),('Chest forward','a little, back straight',.6,3.2,None,99),('Knees','in line with your toes',.8,4.6,None,99),('Touch lightly','then stand',1.6,3.9,'meet',2.4),('Push','through your heels',3.1,5.1,None,99)]      # each comes up as its own movement starts
SAME={'Hips back':'move0','Chest forward':'move1','Knees':'watch0','Touch lightly':'key','Push':'move2'}
def ring(m,c,rx,ry): m.line([c+np.array([np.cos(g)*rx,np.sin(g)*ry])*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,50)])
def thigh(m): a,b=m.at('hip'),m.at('knee'); y=b[1]; m.behind([a[0]-.14,y],[b[0]+.22,y])      # level, at the height of his knee, behind him
def seatway(m,up): c=m.at('edge')+np.array([-.06,.02]); v=np.array([0,-.15 if up else .15])*(.5+.5*m.grow()); m.arrow([c-v/2,c+v/2])
def feet(m):      # straight down from each shoulder to the floor: his feet are on it
    for s in('','L'): h,f=m.at('shoulder'+s),m.at('ankle'+s); e=np.array([h[0],f[1]]); m.line([h,h+(e-h)*max(.1,m.grow(.6))],a=.6,w=.006); m.dot(h,.012); m.dot(e,.012)
def toes(m):      # on the floor, the way each foot points
    for s in('','L'): a,b=m.at('toe'+s),m.at('way'+s); v=(b-a)*m.z; v/=np.hypot(*v); m.arrow([a+v*.05/m.z,a+v*(.09+.11*m.grow())/m.z])
def hips(m): c=m.reach(m.at('bqglute'),(-1,0),.03); m.arrow([c,c+np.array([-.05-.09*m.grow(),.03])/m.z])
def press(m): c=m.at('heel')+[.02,.06]; m.arrow([c,c+[0,.05+.10*m.grow()]])      # under his near heel, down into the floor (one under the far heel would lie on the near foot's toes)
def rise(m):      # beside his hips and his shoulders, the same way at the same speed
    for n in('bqglute','shoulder'): c=m.reach(m.at(n),(-1,0),.035); m.arrow([c+[0,.06],c+[0,.04-.11*m.grow()]])
def front(m): c=np.array(m.at('hipL'))*.35+np.array(m.at('kneeL'))*.65; c=m.reach(c,(1.,.3)); v=np.array([1.,.3])/1.044; m.arrow([c+v*.15/m.z,c+v*(.03*(1-m.grow(.4)))/m.z])      # at the front of his far thigh, below his hand, as he stands
def meet(m):      # where his seat meets the bench
    c=m.at('bxsmeet'); k=.075 if m.p=='meet' else .05; ring(m,c,k*1.5,k*.75)
def fault(m):      # where each knee belongs, over the toes, stays where it was; the knees leave it
    q=A('cave'); d=0.
    for s in('','L'):
        k,t=np.array(q['knee'+s][0]),np.array(q['toe'+s][0]); t=k+(t-k)*.93; m.line([k,t]); n=m.at('knee'+s); d=min(1.,abs(n[0]-k[0])/.03); m.dot(k,.012)
        if d>.15: m.line([n,t],AMBER,.0095,d); m.dot(n,.012,AMBER,d)
MARKS.update(front=front,thigh=thigh,up=lambda m:seatway(m,1),down=lambda m:seatway(m,0),feet=feet,toes=toes,hips=hips,press=press,rise=rise,meet=meet,fault=fault)
ON.update(feet='bk',meet='bk',fault='bk')
