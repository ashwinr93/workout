# The glute bridge, no weight. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. Where the coach says the same as for the dumbbell bridge, the picture and the marks are that one's.
# Parts: 'work' (muscles in red) and 'rep' go from the floor (0) to the top (1), the same view; 'sit' his lying back; 'arms' from above his feet, his arms let down (1); 'feet' his feet walked in; 'brace' his stomach; 'far' the lift with his feet too far away, where the backs of his thighs do the work, 'walk' his feet brought in from there.
BEATS=[
 B([('next',.3),('name',1.3),('works',2.7)],[('work','real',0,0,.4),('work','real',0,1,2.3),('work','real',1,1,1.5),('work','real',1,0,1.9)],[C(2.95,4.5,'Glutes')]),
 B([('setup0',.9)],[('sit','plain',0,0,.4),('sit','plain',0,1,2.4),('arms','plain',0,0,2.5)],[C(.9,2.7,'Lie back','knees bent'),C(2.85,5.2,'Feet flat','hip-width apart'),('width',3.1,5.2)]),
 B([('setup1',.2)],[('arms','plain',0,0,.3),('arms','plain',0,1,1.8),('arms','plain',1,1,2.)],[C(.3,3.9,'Palms down','arms by your sides'),('hands',1.8,3.9)]),
 B([('setup2',.3)],[('feet','plain',0,0,.5),('feet','plain',0,1,2.),('feet','plain',1,1,2.6)],[C(.4,4.9,'Feet','close to your hips'),('slide',.5,4.9)]),
 B([('setup3',.3)],[('brace','plain',0,0,4.2)],[C(.4,3.9,'Brace','your stomach'),('ring',.5,3.9)]),
 B([('move0',.2),('move1',3.2)],[('rep','plain',0,0,.9),('rep','plain',0,1,2.3),('rep','plain',1,1,3.9)],[C(.4,3.,'Breathe out','press through your feet'),('press',.4,3.),C(3.2,6.9,'Stop','in a straight line'),('line',3.2,6.9)]),
 B([('move2',.1)],[('rep','plain',1,0,3.3),('rep','plain',0,0,.4)],[C(.1,3.3,'Breathe in','lower slowly'),('lower',.1,2.6)]),
 B([('feel0',.6)],[('work','real',0,0,.4),('work','real',0,1,1.7),('work','real',1,1,1.6),('work','real',1,0,2.4),('work','real',0,0,.2)],[C(.6,4.,'Glutes','the main muscle')]),
 B([('watch0',.3)],[('far','real',0,0,.5),('far','real',0,1,1.5),('far','real',1,1,1.9),('far','real',1,0,1.3),('walk','plain',0,0,.4),('walk','plain',0,1,1.7),('walk','plain',1,1,.5)],[C(.2,5.,'Not this','feet too far away',True),('apart',.6,5.),C(5.1,7.7,'This','feet closer'),('slide',5.2,7.7)]),
 B([('remember',.1),('key',1.)],[('work','real',0,1,1.5),('work','real',1,1,3.),('work','real',1,0,3.),('work','real',0,0,.5)],[C(1.,2.6,'Squeeze','your glutes at the top'),C(2.65,4.5,'Back straight',"don't arch it"),('line',2.65,4.5)]),
]
REP=[('work','real',0,0,1.4),('work','real',0,1,1.7),('work','real',1,1,.9),('work','real',1,0,3.2),('work','real',0,0,.2)]      # as the dumbbell bridge's: up, a moment to squeeze, slowly down
REMIND=[('Press','through your feet',0,3.1,'press',0),('Stop','in a straight line',1.4,4.4,'line',2.8),('Squeeze','your glutes at the top',1.4,4.,'red',2.4),('Lower','slowly',3.2,6.8,'lower',4.),None]
SAME={'Press':'move0','Stop':'move1','Squeeze':'key','Lower':'move2'}
def red(m): pass      # the red says it: under a raised hip, between his arm and his shin, an arrow has no room
def apart(m):      # how far his feet are from his hips, along the floor, from the seat to the foot
    a=sole(m)+[0,.012]; b=a+[0,.022]+(m.at('seatF')-m.at('sole')); d=np.array([0,.022]); m.line([b-d,b+d],AMBER); m.arrow([b,b+(a-b)*max(.15,m.grow(.9))],AMBER)
def ring(m): c=m.at('dgbelly'); m.line([c+np.array([np.cos(g),np.sin(g)])*.05*(1.35-.35*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)])      # his stomach
def sole(m): return m.at('sole')+[.02,.045]      # just under his near foot
def slide(m): a=sole(m); v=(m.at('seatF')-m.at('sole'))*m.z; v/=np.linalg.norm(v); m.arrow([a+v*.02/m.z,a+v*(.08+.09*m.grow())/m.z])      # along the floor under his foot, towards his hips, and moving in with it
def press(m): c=sole(m); m.arrow([c,c+np.array([0,.06+.09*m.grow()])])
def line(m):      # shoulder, hip and knee
    p=[m.at(n) for n in('shoulder','hip','knee')]; m.line(p)
    for q in p: m.dot(q,.012)
def lower(m): c=m.reach(m.at('hip'),(0,-1.),.03); m.arrow([c-[0,.05+.1*m.grow(.5)],c])      # from above, going down with his hips: under them his arm is in the way
def hands(m):      # an arrow to each hand from outside: a ring on it would hide how it lies
    for n,x in(('fistR',-1.),('fistL',1.)): c=m.reach(m.at(n),(x,.25),.016); v=np.array([x,.25])/1.03; m.arrow([c+v*.13/m.z,c+v*.04*(1-m.grow(.4))/m.z])
def width(m):      # each foot straight down from its hip
    for s in('','L'): a,b=m.at('hip'+s),m.at('ankle'+s); m.line([a,a+(b-a)*max(.1,m.grow(.5))]); m.dot(a,.012); m.dot(b,.012)
MARKS.update(ring=ring,red=red,apart=apart,slide=slide,press=press,line=line,lower=lower,hands=hands,width=width); ON.update(ring='b',line='b',width='b')
