# The box squat to a bench. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' part goes from standing (0) to touching the seat (1).
HALF,LEAN=.5,.75      # how far down he goes while the hips are talked about, and then, starting again, the back: he never rests on the seat, nor waits long in a half squat
BEATS=[
 B([('next',.4),('name',1.4),('sets',3.1),('target',4.3),('rest',5.95)],[('open','plain',0,0,.6),('open','plain',0,1,2.),('open','plain',1,1,.2),('open','plain',1,0,1.4),('open','plain',0,0,.4),('open','plain',0,1,2.),('open','plain',1,1,.2),('open','plain',1,0,1.4),('open','plain',0,0,.2)]),
 B([('works',.35)],[('work','real',0,0,.5),('work','real',0,1,2.),('work','real',1,1,.2),('work','real',1,0,1.6),('work','real',0,0,.3)],[C(.5,2.4,'Quads'),('point',.6,2.4,'quad',1.,-.45),C(2.45,4.5,'Glutes'),('point',2.5,4.4,'glute',-1.,-.4)]),
 B([('kit',.35),('setup0',3.95)],[('step','plain',0,0,1.9),('kit','plain',0,0,1.75),('step','plain',0,0,.55),('step','plain',0,1,2.4),('step','plain',1,1,1.4)],[C(.35,1.85,'Bench','or a sturdy chair'),C(1.95,3.6,'Dumbbells','if you like'),C(4.,7.8,'Stand close','no need to look back')]),
 B([('setup1',.3)],[('rep','plain',0,1,1.7),('rep','plain',1,1,1.75),('seat','plain',.5,1,.8),('seat','plain',1,1,.5),('seat','plain',1,0,.9),('seat','plain',0,0,.75),('seat','plain',0,.5,.6),('rep','plain',1,0,1.4)],[C(.4,3.4,'About level','your thighs when you sit'),('thigh',1.6,6.4),C(3.55,4.75,'Higher seat','easier'),('up',3.55,4.75),C(4.85,6.4,'Lower seat','harder'),('down',4.85,6.4)]),
 B([('setup2',.6)],[('turn','plain',0,1,.9),('turn','plain',1,1,3.4)],[C(.6,2.25,'Feet','shoulder-width apart'),('feet',.95,2.25),C(2.35,4.2,'Toes','turned slightly out'),('toes',2.4,4.2)]),
 B([('setup3',.2)],[('turn','plain',1,1,1.9),('db','plain',0,0,2.3),('turn','plain',1,1,.6)],[C(.2,1.8,'Arms','by your sides'),C(1.95,4.1,'Dumbbells','if you use them')]),
 B([('move0',.3),('move1',5.8)],[('rep','plain',0,0,.7),('rep','plain',0,HALF,2.2),('rep','plain',HALF,HALF,1.),('rep','plain',HALF,0,1.4),('rep','plain',0,0,.35),('rep','plain',0,LEAN,2.3),('rep','plain',LEAN,LEAN,2.75)],[C(.4,4.1,'Hips back','and bend your knees'),('hips',.9,3.9),C(5.85,10.6,'Chest forward','a little, back straight'),('stick',5.9,10.6)]),
 B([('move2',.8)],[('rep','plain',LEAN,1,.9),('rep','plain',1,1,.25),('rep','plain',1,0,3.),('rep','plain',0,0,1.1)],[C(.85,2.95,'Push','through your heels'),('press',.9,2.5),C(3.05,5.1,'Up together','hips and shoulders'),('rise',1.5,4.05)]),
 B([('feel0',.6)],[('to','plain',0,1,.6),('work','real',0,0,.45),('work','real',0,1,1.9),('work','real',1,1,.2),('work','real',1,0,1.6),('work','real',0,0,.3)],[C(.65,2.35,'Front thighs'),('point',1.,2.35,'quad',1.,-.45),C(2.4,4.6,'Buttocks'),('point',2.45,4.5,'glute',-1.,-.4)]),
 B([('watch0',1.5)],[('down','plain',0,1,1.6),('cave','plain',0,0,.6),('cave','plain',0,1,1.),('cave','plain',1,1,.8),('cave','plain',1,0,.9),('cave','plain',0,0,1.3),('down','plain',1,0,1.3)],[('fault',1.7,6.1),C(2.5,3.9,'Not this','Knees caving in',True),C(4.1,6.1,'This','Knees in line with toes')]),
 B([('remember',.2),('key',1.15)],[('rep','plain',0,1,1.9),('rep','plain',1,1,.3),('rep','plain',1,0,1.6),('rep','plain',0,0,.3),('to','plain',0,1,.8)],[C(1.15,3.9,'Touch lightly','then stand'),('touch',1.5,2.6)]),
]
REP=[('work','real',0,0,1.),('work','real',0,1,2.3),('work','real',1,1,.2),('work','real',1,0,1.6),('work','real',0,0,.3)]      # sits back, touches, stands; starts and ends standing, so it joins the lesson and itself
# each reminder comes up as its own movement starts
REMIND=[('Hips back','and bend your knees',.3,3.1,'hips',1.),('Chest forward','a little, back straight',.3,3.5,'stick',1.2),('Knees','in line with your toes',.3,5.,None,99),('Touch lightly','then stand',1.5,4.9,'touch',2.8),('Push','through your heels',3.1,5.2,'press',3.2)]
SAME={'Hips back':'move0','Chest forward':'move1','Knees':'watch0','Touch lightly':'key','Push':'move2'}
def thigh(m): a,b=m.at('hip'),m.at('knee'); m.line([[a[0],b[1]],b],a=.5,w=.006); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)      # his thigh, and level
def seatway(m,up): c=m.at('edge')+np.array([-.045,.02]); v=np.array([0,-.10 if up else .10])*(.5+.5*m.grow()); m.arrow([c-v/2,c+v/2])
def feet(m):      # straight down from each shoulder
    for h,f in(('shoulder','ankle'),('shoulderL','ankleL')): h,f=m.at(h),m.at(f); m.line([h,[h[0],f[1]]]); m.dot(h,.012)
def toes(m):
    for s in('','L'): a,b=m.at('toe'+s),m.at('way'+s); m.arrow([a+(b-a)*.7,a+(b-a)*(1.6+.5*m.grow())])
def hips(m): c=m.reach(m.at('glute'),(-1,-.1)); m.arrow([c,c+np.array([-.05-.06*m.grow(),0])/m.z])
def press(m): c=m.at('heel')+[.012,.03]; m.arrow([c,c+np.array([0,.03+.02*m.grow()])])
def rise(m):
    for n,o in(('glute',.03),('shoulder',.03)): c=m.reach(m.at(n),(-1,0),o); m.arrow([c+[0,.05],c-[0,.05]])
def touch(m): m.dot(m.at('lands')-[0,.017]) if m.i>m.last*.9 else None      # where he meets the seat
def fault(m):      # where each knee belongs, over the toes, stays where it was; the knees leave it
    p,j=('cave',0) if m.p=='cave' else (m.p,m.i); q=A(p); d=0.
    for s in('','L'):
        k,t=np.array(q['knee'+s][j]),np.array(q['toe'+s][j]); m.line([k,t]); n=m.at('knee'+s); d=min(1.,abs(n[0]-k[0])/.03); m.dot(k,.012)
        if d>.15: m.line([n,t],AMBER,.0095,d); m.dot(n,.012,AMBER,d)
MARKS.update(thigh=thigh,up=lambda m:seatway(m,1),down=lambda m:seatway(m,0),feet=feet,toes=toes,hips=hips,press=press,rise=rise,touch=touch,fault=fault)
ON.update(thigh='b',feet='bk',touch='bk',fault='bk')
