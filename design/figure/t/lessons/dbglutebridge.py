# The dumbbell glute bridge. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' part goes from the floor (0) to the top (1).
BEATS=[
 B([('next',.4),('name',1.4),('sets',3.2),('target',4.4),('rest',6.)],[('rep','plain',0,0,1.),('rep','plain',0,1,1.9),('rep','plain',1,1,.7),('rep','plain',1,0,3.2),('rep','plain',0,0,1.4)]),
 B([('works',.35)],[('work','real',0,0,.4),('work','real',0,1,1.7),('work','real',1,1,1.),('work','real',1,0,2.3),('work','real',0,0,.2)],[C(.5,4.6,'Glutes'),('beside',1.,4.6,'glu')]),
 B([('kit',.35),('setup0',2.1)],[('sit','plain',0,0,4.75),('sit','plain',0,1,2.6),('sit','plain',1,1,.5)],[C(.35,1.95,'One dumbbell'),C(2.1,4.7,'Across your hips','not on your stomach'),('lap',2.3,4.7),C(4.85,7.7,'Lie back','knees bent, feet flat')]),
 B([('setup1',.4)],[('hold','plain',0,1,1.),('hold','plain',1,1,3.4)],[C(.5,4.2,'Hold it','with both hands'),('spot',1.1,4.2,'fistR'),('spot',1.1,4.2,'fistL')]),
 B([('setup2',.2)],[('lift','plain',0,1,.8),('towel','plain',0,0,.75),('towel','plain',0,1,.9),('towel','plain',1,1,1.95)],[C(.3,4.2,'Folded towel','if it digs in')]),
 B([('setup3',.3)],[('feet','plain',0,0,.5),('feet','plain',0,1,2.),('feet','plain',1,1,2.6)],[C(.4,4.9,'Feet','close to your hips'),('slide',.5,4.9)]),
 B([('setup4',.3)],[('brace','plain',0,0,3.),('brace','plain',0,1,1.2)],[C(.4,2.9,'Brace','your stomach'),('spot',.4,2.9,'stomach')]),
 B([('move0',.2),('move1',3.2)],[('rep','plain',0,0,.9),('rep','plain',0,1,2.3),('rep','plain',1,1,3.9)],[C(.4,3.,'Press','through your feet, breathing out'),('press',.4,3.),C(3.2,6.9,'Stop','in a straight line'),('line',3.2,6.9)]),
 B([('move2',.1)],[('rep','plain',1,0,3.3),('rep','plain',0,0,.4)],[C(.1,3.3,'Lower','slowly, breathing in'),('lower',.1,3.)]),
 B([('feel0',.6)],[('work','real',0,0,.4),('work','real',0,1,1.7),('work','real',1,1,1.6),('work','real',1,0,2.4),('work','real',0,0,.2)],[C(.6,4.,'Glutes','working as they shorten'),('stretch',1.4,4.,'glu','shorter')]),
 B([('watch0',1.3)],[('rep','plain',0,1,1.6),('zoom','bone',0,1,.9),('fault','bone',0,1,1.3),('fault','bone',1,1,1.4),('fault','bone',1,0,1.3),('fault','bone',0,0,1.5),('zoom','bone',1,0,.8)],[('fault',2.3,7.9),C(2.9,5.8,'Not this','lower back arched',True),C(6.2,7.9,'This','hips on the line')]),
 B([('remember',.1),('key',1.)],[('rep','plain',1,1,2.8),('rep','plain',1,0,3.),('rep','plain',0,0,.5)],[C(1.,3.2,'Squeeze','your glutes at the top'),('beside',1.,3.2,'glu')]),
]
REP=[('work','real',0,0,1.4),('work','real',0,1,1.7),('work','real',1,1,.9),('work','real',1,0,3.2),('work','real',0,0,.2)]      # up, a moment to squeeze, slowly down; starts and ends on the floor, so it joins the lesson and itself
# He watches the screen or the ceiling throughout, so each reminder comes up as its own movement starts, never while he is still doing the opposite.
REMIND=[('Press','through your feet',0,3.1,'press',0),('Stop','in a straight line',1.4,4.4,'line',2.8),('Squeeze','your glutes at the top',1.4,4.,'beside',2.,'glu'),('Lower','slowly',3.2,6.8,'lower',4.),None]
SAME={'Press':'move0','Stop':'move1','Squeeze':'key','Lower':'move2'}
def sole(m,j=None,s=''): return m.at('sole'+s,j)+[0,.035]      # just under his foot
def slide(m): a=sole(m); v=(m.at('seatF')-m.at('sole'))*m.z; v/=np.linalg.norm(v); m.arrow([a-v*.05/m.z,a+v*(.03+.09*m.grow())/m.z])      # along the floor under his foot, towards his hips, and moving in with it
def lap(m): c=m.at('lap'); v=np.array([.62,.78]); m.arrow([c+v*.16/m.z,c+v*(.045-.015*m.grow(.4))/m.z])      # over his thigh to the fold of his hip, where the weight lies
def press(m): c=sole(m); m.arrow([c,c+np.array([0,.045+.06*m.grow()])])
def line(m):      # shoulder, hip and knee
    p=[m.at(n) for n in('shoulder','hip','knee')]; m.line(p)
    for q in p: m.dot(q,.012)
def lower(m):      # what is left between him and the floor
    a,b=m.at('seat'),m.at('seatF'); d=b[1]-a[1]
    if d>.07: m.arrow([a+[0,.022],b-[0,.008]])
def fault(m):      # the straight line stays where it was; his hips leave it
    j=0 if m.p=='fault' else m.i; a,b=m.at('shoulder',j),m.at('knee',j); h=m.at('hip'); d=np.interp(h[0],[a[0],b[0]],[a[1],b[1]])-h[1]; g=min(1,d/.05) if m.p=='fault' else 0; m.line([a,b],a=1-.25*g)
    if g>.2: m.line([a,h,b],AMBER,.0095,g); m.dot(h,.012,AMBER,g)
    for q in(a,b): m.dot(q,.012)
MARKS.update(lap=lap,slide=slide,press=press,line=line,lower=lower,fault=fault); ON.update(lap='b',line='b',fault='b')
