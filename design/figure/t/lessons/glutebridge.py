# The glute bridge, no weight. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' part goes from the floor (0) to the top (1). Where the coach says the same as for the dumbbell bridge, the picture and the marks are that one's.
BEATS=[
 B([('next',.4),('name',1.4),('sets',2.9),('target',4.1),('rest',5.4)],[('rep','plain',0,0,1.),('rep','plain',0,1,1.9),('rep','plain',1,1,.7),('rep','plain',1,0,3.2),('rep','plain',0,0,1.2)]),
 B([('works',.35)],[('work','real',0,0,.4),('work','real',0,1,1.7),('work','real',1,1,1.),('work','real',1,0,2.3),('work','real',0,0,.2)],[C(.5,4.6,'Glutes'),('glutes',1.75,3.2)]),
 B([('setup0',.9)],[('sit','plain',0,0,.4),('sit','plain',0,1,2.4),('wide','plain',0,1,.9),('wide','plain',1,1,1.6)],[C(.9,2.65,'Lie back','knees bent'),C(2.8,5.2,'Feet flat','hip-width apart'),('width',3.5,5.2)]),
 B([('setup1',.2)],[('arms','plain',0,1,2.),('arms','plain',1,1,2.1)],[C(.3,3.9,'Arms','by your sides, palms down'),('hands',1.9,3.9)]),
 B([('setup2',.3)],[('feet','plain',0,0,.5),('feet','plain',0,1,2.),('feet','plain',1,1,2.6)],[C(.4,4.9,'Feet','close to your hips'),('slide',.5,4.9)]),
 B([('setup3',.3)],[('brace','plain',0,0,3.),('brace','plain',0,1,1.2)],[C(.4,2.9,'Brace','your stomach'),('brace',.4,2.9)]),
 B([('move0',.2),('move1',3.2)],[('rep','plain',0,0,.9),('rep','plain',0,1,2.3),('rep','plain',1,1,3.7),('high','bone',0,0,.7),('high','bone',0,1,1.1),('high','bone',1,1,1.1),('high','bone',1,0,1.1),('high','bone',0,0,1.2),('rep','plain',1,1,.5)],[C(.4,3.,'Press','through your feet, breathing out'),('press',.4,3.),C(3.2,6.9,'Stop','in a straight line'),('line',3.2,6.9),('fault',6.9,12.),C(7.9,10.,'Not this','Lower back arched',True),C(10.5,12.,'This','Hips on the line')]),
 B([('move2',.1)],[('rep','plain',1,0,3.3),('rep','plain',0,0,.4)],[C(.1,3.3,'Lower','slowly, breathing in'),('lower',.1,3.)]),
 B([('feel0',.6)],[('work','real',0,0,.4),('work','real',0,1,1.7),('work','real',1,1,1.6),('work','real',1,0,2.4),('work','real',0,0,.2)],[C(.6,4.,'Glutes','working as they shorten'),('squeeze',1.7,3.7)]),
 B([('watch0',.3)],[('walk','plain',1,0,1.4),('far','real',0,1,1.2),('far','real',1,1,1.5),('far','real',1,0,1.2),('walk','plain',0,1,1.7),('walk','plain',1,1,.4)],[C(2.1,4.3,'Feet too far','felt in the backs of your thighs',True),('under',2.7,4.1),C(4.9,7.2,'Closer','to your hips'),('slide',5.4,7.2)]),
 B([('remember',.1),('key',1.)],[('work','real',0,1,1.5),('work','real',1,1,3.),('work','real',1,0,3.),('work','real',0,0,.5)],[C(1.,2.6,'Squeeze','your glutes at the top'),('squeeze',1.4,2.6),C(2.65,4.5,"Don't arch",'your back'),('line',2.65,4.5)]),
]
REP=[('work','real',0,0,1.4),('work','real',0,1,1.7),('work','real',1,1,.9),('work','real',1,0,3.2),('work','real',0,0,.2)]      # as the dumbbell bridge's: up, a moment to squeeze, slowly down
REMIND=[('Press','through your feet',0,3.1,'press',0),('Stop','in a straight line',1.4,4.4,'line',2.8),('Squeeze','your glutes at the top',1.4,4.,'glutes',2.65),('Lower','slowly',3.2,6.8,'lower',4.),None]
SAME={'Press':'move0','Stop':'move1','Squeeze':'key','Lower':'move2'}
def sole(m,j=None,s=''): return m.at('sole'+s,j)+[0,.035]      # just under his foot
def slide(m): a=sole(m); v=(m.at('seatF')-m.at('sole'))*m.z; v/=np.linalg.norm(v); m.arrow([a-v*.05/m.z,a+v*(.03+.09*m.grow())/m.z])      # along the floor under his foot, towards his hips, and moving in with it
def press(m): c=sole(m); m.arrow([c,c+np.array([0,.045+.06*m.grow()])])
def line(m):      # shoulder, hip and knee
    p=[m.at(n) for n in('shoulder','hip','knee')]; m.line(p)
    for q in p: m.dot(q,.012)
def brace(m): m.dot((m.at('stomach')+m.at('belly'))/2)      # just above his navel
def hands(m):      # an arrow to each hand from outside: a ring on it would hide how it lies
    for n,w in(('fistR',(-.5,.87)),('fistL',(.5,-.87))): c=m.reach(m.at(n),w,.016); m.arrow([c+np.array(w)*[.085,.092],c])
def lower(m): c=m.reach(m.at('hip'),(0,-1),.02); m.arrow([c-[0,.10],c])      # down on to his hips from above, going down with them: under him his own arm is in the way
GLU=('tail','knee',-1,.017,.10,.50,1,True)      # the underside of his buttock, short of the arm behind it
def glutes(m): m.line(traced(m.p,*GLU)[m.i])
def squeeze(m):      # two arrows meeting: the muscle shortens
    e=np.array(traced(m.p,*GLU[:3],.032,*GLU[4:])[m.i]); k=len(e)//2
    for g in(e[:k-2],e[:k+1:-1]): m.arrow(g,size=.024)
def fault(m):      # the straight line stays where it was; his hips leave it
    j=0 if m.p=='high' else m.i; a,b=m.at('shoulder',j),m.at('knee',j); h=m.at('hip'); d=np.interp(h[0],[a[0],b[0]],[a[1],b[1]])-h[1]; g=min(1,d/.05) if m.p=='high' else 0; m.line([a,b],a=1-.25*g)
    if g>.2: m.line([a,h,b],AMBER,.0095,g); m.dot(h,.012,AMBER,g)
    for q in(a,b): m.dot(q,.012)
def under(m): m.line(traced(m.p,'hip','knee',-1,.024,.36,.86,1,True)[m.i],AMBER,.0095)      # along the backs of his thighs, where he feels it
def width(m):      # each foot straight down from its hip
    for s in('','L'): a,b=m.at('hip'+s),m.at('ankle'+s); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
MARKS.update(brace=brace,hands=hands,slide=slide,press=press,line=line,lower=lower,fault=fault,glutes=glutes,squeeze=squeeze,under=under,width=width); ON.update(brace='b',line='b',fault='b',width='b')
