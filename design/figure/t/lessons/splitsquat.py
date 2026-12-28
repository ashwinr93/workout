# The split squat. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' part goes from standing tall in the stance (0) to the back knee just off the floor (1); 'narrow' from feet hip-width apart, to one straight behind the other, and back. other~: the same thing mirrored, his other leg's turn.
IN,OFF,DOWN=.2,.78,.9      # of 'narrow': the back foot is behind the front one; it leaves again (split.py SS_IN, SS_OFF); how deep he is while the front knee's mistake is shown (ssknee)
BEATS=[
 B([('next',.4),('name',1.4),('sets',2.8),('target',4.),('rest',5.5)],[('rep','plain',0,0,.6),('rep','plain',0,1,1.9),('rep','plain',1,1,.2),('rep','plain',1,0,1.5),('rep','plain',0,0,.4),('rep','plain',0,1,1.8),('rep','plain',1,1,.2),('rep','plain',1,0,1.4)]),
 B([('works',.6)],[('to','plain',0,1,.7),('work','real',0,0,.3),('work','real',0,1,1.9),('work','real',1,1,.4),('work','real',1,0,1.6),('work','real',0,0,.2)],[C(.8,2.25,'Quads'),('point',.9,2.2,'quad',.55,-1.),C(2.3,5.,'Glutes'),('point',2.4,4.9,'glute',-1.,-.25)]),
 B([('kit',.35),('setup0',2.8)],[('step','plain',0,0,2.7),('step','plain',0,1,3.5),('step','plain',1,1,.9)],[C(.4,2.6,'Dumbbells','only if you like'),C(2.85,4.8,'One long step','straight forward'),C(4.85,7.,'Back heel','let it lift'),('heel',5.,7.)]),
 B([('setup1',.4)],[('turn','plain',0,1,1.1),('narrow','plain',0,0,1.2),('narrow','plain',0,OFF,3.5),('narrow','plain',OFF,1,.9),('narrow','plain',1,1,.4)],[('lanes',1.1,7.),C(.5,2.6,'Feet','hip-width apart'),C(3.,5.7,'Not this','in one line: hard to balance',True),C(5.9,7.,'This','hip-width apart')]),
 B([('setup2',.3)],[('hands','plain',0,1,1.6),('hands','plain',1,1,1.7)],[C(.3,1.55,'Hands','on your hips'),C(1.6,3.2,'Chest upright'),('upright',1.7,3.2)]),
 B([('move0',.2)],[('rep','plain',0,0,.3),('rep','plain',0,1,2.7),('rep','plain',1,1,1.8)],[C(.3,1.8,'Bend both knees'),C(1.85,4.7,'Back knee','just above the floor'),('gap',2.2,4.7)]),
 B([('move1',.3)],[('rep','plain',1,1,.6),('rep','plain',1,0,2.3),('rep','plain',0,0,.7)],[C(.4,1.9,'Push','through both feet'),('press',.5,1.9),C(1.95,3.5,'Rise','straighten your legs'),('rise',1.95,3.)]),
 B([('move2',.3)],[('rep','plain',0,1,2.2),('rep','plain',1,1,.3),('rep','plain',1,0,2.),('rep','plain',0,0,.7)],[C(.4,2.5,'Keep breathing','all the way through'),C(2.55,5.,'A held breath','raises your blood pressure most')]),
 B([('rep',.4)],[('face','plain',0,1,1.1),('front','plain',0,0,.95),('other~','plain',0,0,.6),('other~','plain',0,1,1.5),('other~','plain',1,1,.2),('other~','plain',1,0,1.4),('other~','plain',0,0,.2)],[C(.5,2.,'This leg first','until you finish'),C(2.05,5.8,'Then switch','to the other leg')]),
 B([('feel0',.4)],[('work','real',0,0,.3),('work','real',0,1,1.7),('work','real',1,1,.8),('work','real',1,0,1.6),('work','real',0,0,.2)],[C(.4,2.1,'Front thigh'),('point',.6,2.1,'quad',.55,-1.),C(2.15,4.5,'Glute','on the front leg'),('point',2.25,4.4,'glute',-1.,-.25)]),
 B([('watch0',.9)],[('knee','plain',0,0,.9),('knee','plain',0,.5,1.7),('knee','plain',.5,.5,1.),('knee','plain',.5,1,1.2),('knee','plain',1,1,1.2)],[('fault',1.2,6.),C(1.9,3.8,'Not this','front knee caving in',True),C(4.,6.,'This','knee in line with toes')]),
 B([('remember',1.2),('key',2.4)],[('up','plain',DOWN,0,1.3),('kface','plain',1,0,1.),('rep','plain',0,0,.2),('rep','plain',0,1,2.),('rep','plain',1,1,.7),('rep','plain',1,0,1.7),('rep','plain',0,0,.2),('to','plain',0,1,.7)],[C(2.4,5.2,'Straight down','not forward'),('drop',2.4,5.2)]),
]
REP=[('work','real',0,0,.9),('work','real',0,1,2.),('work','real',1,1,.4),('work','real',1,0,1.7),('work','real',0,0,.3)]      # down, a moment just off the floor, up; starts and ends standing, so it joins the lesson and itself
# each reminder comes up as its own movement starts; the last has no mark: the other leg isn't in this picture
REMIND=[('Straight down','not forward',.3,3.3,'drop',.7),('Back knee','just above the floor',.9,3.5,'gap',1.7),('Push','through both feet',3.,5.,'press',3.1),('Front knee','in line with your toes',.3,4.6,None,99),('Then switch','when this leg is done',.3,5.,None,99)]
SAME={'Straight down':'key','Back knee':'move0','Push':'move1','Front knee':'watch0','Then switch':'rep'}
def heel(m): c=m.at('heelB')+[-.045,0]; m.arrow([c+[0,.05],c+[0,.02-.08*m.grow(.9)]])      # up, beside the heel
def lanes(m):      # the line each foot stands on, seen from in front; one amber line when they share it
    u=m.i/m.last if m.p=='narrow' else 0.; g=max(0.,min(1.,u/IN)*(1-max(0.,min(1.,(u-OFF)/(1-OFF))))); r=[m.at('laneR0'),m.at('laneR1')]; l=[m.at('laneL0'),m.at('laneL1')]
    if g<.97: m.a*=1-g; m.behind(*r); m.behind(*l); m.a/=max(1e-6,1-g)
    if g>.03: a=m.a; m.a=a*g; m.behind(*r,AMBER,.0095); m.a=a
def upright(m): m.line([m.at('uprA'),m.at('uprB')])      # a plumb line beside his back
def gap(m): a,b=m.at('gapA'),m.at('gapB'); y=(a[1]+b[1])/2; m.line([[a[0],y],[b[0],y]]); m.dot(m.at('kneeB')-[0,.028],.012)      # his back knee, and the floor just under it
def press(m):
    for n in('sole','soleL'): c=m.at(n)+[0,.03]; m.arrow([c,c+np.array([0,.03+.02*m.grow()])])
def rise(m): a,b=m.at('dropB'),m.at('dropA'); m.arrow([a,a+(b-a)*max(.25,1-m.i/m.last)])
def drop(m): a,b=m.at('dropA'),m.at('dropB'); m.line([a,b],a=.4,w=.006); m.arrow([a,a+(b-a)*max(.18,m.i/m.last)])      # a plumb line behind his back: he goes down along it
def fault(m):      # the line from his toes up to where the front knee belongs stays; the knee leaves it
    k,n,t=m.at('kneeT'),m.at('knee'),m.at('toe'); d=min(1.,abs(n[0]-k[0])/.03); m.line([k,t]); m.dot(k,.012)
    if d>.3: m.line([n,t],AMBER,.0095,d); m.dot(n,.012,AMBER,d)
MARKS.update({None:lambda m:None,'heel':heel,'lanes':lanes,'upright':upright,'gap':gap,'press':press,'rise':rise,'drop':drop,'fault':fault}); ON.update(gap='b',fault='b')
