# The dumbbell glute bridge. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
# Parts: 'work' (muscles in red) and 'rep' go from the floor (0) to the top (1), the same view; 'on' is him sat with the weight, 'sit' his lying back; 'hold', 'lift' and 'towel' his hands from above; 'feet' his feet walked in; 'brace' his stomach; 'fault' from the straight line (0) to his back arched (1).
BEATS=[
 B([('next',.3),('name',1.3),('works',3.07)],[('work','real',0,0,.5),('work','real',0,1,2.4),('work','real',1,1,2.7)],[C(3.37,5.40,'Glutes'),('tip',3.47,5.40,'dgglu',.35,1.)]),
 B([('kit',.35),('setup0',2.1)],[('on','plain',0,0,4.75),('sit','plain',0,1,2.6),('sit','plain',1,1,.5)],[C(.35,1.95,'One dumbbell'),C(2.1,4.5,'Across your hips','not your stomach'),('across',2.4,4.5),C(4.85,7.7,'Lie back','knees bent, feet flat')]),
 B([('setup1',.4)],[('hold','plain',0,0,4.4)],[C(.5,4.2,'Hold it','with both hands'),('grip',.9,4.2)]),
 B([('setup2',.2)],[('lift','plain',0,1,.8),('towel','plain',0,0,.75),('towel','plain',0,1,.9),('towel','plain',1,1,1.95)],[C(.3,4.2,'Folded towel','if it digs in'),('towel',1.3,4.2)]),
 B([('setup3',.3)],[('feet','plain',0,0,.5),('feet','plain',0,1,2.),('feet','plain',1,1,2.6)],[C(.4,4.9,'Feet','close to your hips'),('slide',.5,4.9)]),
 B([('setup4',.3)],[('brace','plain',0,0,4.2)],[C(.4,3.9,'Brace','your stomach'),('ring',.5,3.9)]),
 B([('move0',.2),('move1',3.2)],[('rep','plain',0,0,.9),('rep','plain',0,1,2.3),('rep','plain',1,1,3.9)],[C(.4,3.,'Breathe out','press through your feet'),('press',.4,3.),C(3.2,6.9,'Stop','in a straight line'),('line',3.2,6.9)]),
 B([('move2',.1)],[('rep','plain',1,0,3.3),('rep','plain',0,0,.4)],[C(.1,3.3,'Breathe in','lower slowly'),('lower',.1,2.6)]),
 B([('feel0',.6)],[('work','real',0,0,.4),('work','real',0,1,1.7),('work','real',1,1,1.6),('work','real',1,0,2.4),('work','real',0,0,.2)],[C(.6,4.,'Glutes','the main muscle'),('tip',1.6,4.,'dgglu',.35,1.)]),
 B([('watch0',1.3)],[('rep','plain',0,1,1.8),('fault','plain',0,0,.4),('fault','bone',0,0,.5),('fault','bone',0,1,1.3),('fault','bone',1,1,1.4),('fault','bone',1,0,1.3),('fault','bone',0,0,2.3)],[('fault',2.3,8.9),C(2.9,5.5,'Not this','lower back arched',True),C(6.7,8.9,'This','hips on the line')]),
 B([('remember',.1),('key',1.)],[('work','real',1,1,2.8),('work','real',1,0,3.),('work','real',0,0,.5)],[C(1.,3.2,'Squeeze','your glutes at the top'),('tip',1.,3.,'dgglu',.35,1.)]),
]
REP=[('work','real',0,0,1.4),('work','real',0,1,1.7),('work','real',1,1,.9),('work','real',1,0,3.2),('work','real',0,0,.2)]      # up, a moment to squeeze, slowly down; starts and ends on the floor, so it joins the lesson and itself
# He watches the screen or the ceiling throughout, so each reminder comes up as its own movement starts, never while he is still doing the opposite.
REMIND=[('Press','through your feet',0,3.1,'press',0),('Stop','in a straight line',1.4,4.4,'line',2.8),('Squeeze','your glutes at the top',1.4,4.,'tip',2.4,'dgglu',.35,1.),('Lower','slowly',3.2,6.8,'lower',4.),None]
SAME={'Press':'move0','Stop':'move1','Squeeze':'key','Lower':'move2'}
def tip(m,n,x,y,gap=.02,size=.15): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); c=m.reach(c,(x,y),gap); m.arrow([c+v*size/m.z,c+v*size*.35*(1-m.grow(.4))/m.z])      # an arrow whose point comes up to a place, from (x right, y down)
def towel(m): c=m.at('dgtowel')+[.030,.048]; v=np.array([-.45,1.])/np.hypot(.45,1.); m.arrow([c+v*.17/m.z,c+v*.05*(1-m.grow(.4))/m.z])      # from the mat, its head on the towel's near corner
def oval(m,a,b,more,wide):      # a ring round a long thing, from a to b and a little more
    c=(a+b)/2; d=(b-a)*m.z; t=np.arctan2(d[1],d[0]); l=np.hypot(*d)/2+more; s=1.3-.3*m.grow(.4); p=np.linspace(0,2*np.pi,70); x,y=l*s*np.cos(p),wide*s*np.sin(p); m.line([c+np.array([np.cos(t)*i-np.sin(t)*j,np.sin(t)*i+np.cos(t)*j])/m.z for i,j in zip(x,y)])
def grip(m): oval(m,m.at('fistR')+[0,.006],m.at('fistL')+[0,.006],.055,.058)      # both his hands
def across(m): a,c=m.at('dgend'),m.at('dghands'); oval(m,a,2*c-a,.05,.062)      # the whole weight, lying across him
def ring(m): c=m.at('dgbelly'); m.line([c+np.array([np.cos(g),np.sin(g)])*.05*(1.35-.35*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)])      # his stomach
def sole(m): return m.at('sole')+[.02,.045]      # just under his near foot
def slide(m): a=sole(m); v=(m.at('seatF')-m.at('sole'))*m.z; v/=np.linalg.norm(v); m.arrow([a+v*.02/m.z,a+v*(.08+.09*m.grow())/m.z])      # along the floor under his foot, towards his hips, and moving in with it
def press(m): c=sole(m); m.arrow([c,c+np.array([0,.06+.09*m.grow()])])
def line(m):      # shoulder, hip and knee
    p=[m.at(n) for n in('shoulder','hip','knee')]; m.line(p)
    for q in p: m.dot(q,.012)
def lower(m):      # what is left between him and the floor
    a,b=m.at('seat'),m.at('seatF'); d=b[1]-a[1]
    if d>.07: m.arrow([a+[0,.022],b-[0,.008]])
def fault(m):      # the straight line stays where it was; his hips leave it
    a,b=m.at('shoulder',0),m.at('knee',0); h=m.at('hip'); d=np.interp(h[0],[a[0],b[0]],[a[1],b[1]])-h[1]; g=min(1,max(0,d)/.04); m.line([a,b],a=1-.25*g)
    if g>.2: m.line([a,h,b],AMBER,.0095,g); m.dot(h,.012,AMBER,g)
    for q in(a,b): m.dot(q,.012)
MARKS.update(tip=tip,towel=towel,grip=grip,across=across,ring=ring,slide=slide,press=press,line=line,lower=lower,fault=fault); ON.update(towel='bk',line='b',fault='b',grip='bk',across='bk',ring='b')
