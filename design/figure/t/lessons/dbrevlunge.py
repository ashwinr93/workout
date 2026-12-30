# The reverse lunge with dumbbells. Read by lesson.py, which says what B, C, REPS, REMIND and the marks' m are. down and other: from stood tall (0), one foot back on its ball (LAND), to both knees bent (1). In 'other' the foot nearest you steps back, so the step and the back knee are taught there; in 'down' it stays, and the working leg is nearest.
LAND,DEEP=.68,.9375      # how far down he is when the back foot has landed; and while the front knee's mistake is shown (dbrevlunge.py)
BEATS=[
 B([('next',.3),('name',1.3),('works',3.)],[('down','real',0,0,.3),('down','real',0,1,2.3),('down','real',1,1,1.9),('down','real',1,0,1.6),('down','real',0,0,.3)],[C(3.3,4.25,'Quads'),('point',3.35,4.25,'dlquad',.5,-1.),C(4.3,5.4,'Glutes'),('point',4.35,5.35,'dlglute',-1.,-.3)]),
 B([('kit',.3),('setup0',2.25)],[('face','plain',0,0,.45),('face','plain',0,1,1.2),('face','plain',1,1,3.4)],[C(.35,2.15,'Dumbbells','only if you like'),C(2.25,4.95,'Stand tall','feet hip-width apart'),('feet',2.6,4.95)]),
 B([('setup1',.2)],[('face','plain',1,1,4.35),('face','plain',1,0,1.2)],[C(.2,2.55,'Arms long','by your sides'),('long',.4,2.55),C(2.65,4.3,'Palms','facing in')]),
 B([('move0',.2)],[('other','plain',0,0,.4),('other','plain',0,LAND,2.2),('other','plain',LAND,LAND,3.9)],[C(.2,2.3,'Step back','with one foot'),('track',.3,2.6),C(2.4,4.05,'Ball of the foot','heel stays up'),('heel',2.6,4.05),C(4.15,6.35,'Gentler','than a forward lunge')]),
 B([('move1',.2)],[('other','plain',LAND,1,1.7),('other','plain',1,1,2.5)],[C(.2,1.9,'Bend both knees'),C(1.95,4.15,'Back knee','just above the floor'),('gap',2.,4.15)]),
 B([('move2',.3)],[('other','plain',1,1,1.35),('other','plain',1,0,2.1),('other','plain',0,0,.4)],[C(.3,1.25,'Breathe out'),C(1.3,3.5,'Push','through the front foot'),('press',1.1,2.7)]),
 B([('rep',.3)],[('swing','plain',0,1,1.1),('turnA','plain',0,1,1.4),('turnA','plain',1,1,.15),('turnA','plain',1,0,1.3),('turnB','plain',0,0,.15),('turnB','plain',0,1,1.4),('turnB','plain',1,1,.15),('turnB','plain',1,0,1.3),('swing','plain',1,0,1.1)],[C(.4,3.85,'Take turns','one leg at a time'),C(4.,6.9,'Then switch','to the other leg')]),
 B([('feel0',.3)],[('down','real',0,0,.45),('down','real',0,DEEP,1.35),('down','real',DEEP,DEEP,2.5)],[C(.4,2.5,'Front thigh'),('point',1.1,2.5,'dlquad',.5,-1.),C(2.55,4.25,'Glute','on the front leg'),('point',2.6,4.25,'dlglute',-1.,-.3)]),
 B([('watch0',.6)],[('down','plain',DEEP,DEEP,.5),('round','plain',0,1,1.3),('cave','plain',0,0,.1),('cave','plain',0,.5,1.2),('cave','plain',.5,.5,1.),('cave','plain',.5,1,1.2),('cave','plain',1,1,1.8)],[('fault',1.85,7.),C(1.95,4.3,'Not this','front knee caving in',True),C(4.75,7.,'This','knee over your ankle')]),
 B([('remember',1.95),('key',2.95)],[('round','plain',1,0,1.3),('down','plain',DEEP,0,1.4),('down','plain',0,0,.25),('other','plain',0,1,2.3),('other','plain',1,1,.5),('other','plain',1,0,1.7),('other','plain',0,0,.35)],[C(2.95,5.75,'Step back','never forward'),('track',3.,5.6)]),
]
# one leg, then the other, starting and ending stood tall, so each joins the next, the lesson and itself. The red comes up on the leg about to work and goes again while he stands still, or it would jump from one leg to the other
REPS=[[(p,'plain',0,0,.05),(p,'real',0,0,.45),(p,'real',0,1,1.9),(p,'real',1,1,.35),(p,'real',1,0,1.7),(p,'real',0,0,.1),(q,'plain',0,0,.5)] for p,q in(('down','other'),('other','down'))]
REMIND=[('Push','through the front foot',2.3,3.85,'press',2.35),('Step back','never forward',.4,3.2,'track',.45),('Front knee','over your ankle',1.,4.,None,99),('Back knee','just above the floor',1.4,3.6,'gap',1.9),('Then switch','to the other leg',2.9,4.9,None,99),None]
SAME={'Push':'move2','Step back':'key','Front knee':'watch0','Back knee':'move1','Then switch':'rep'}
def feet(m):      # on the floor in front of his toes, from one foot's middle to the other's
    a,b=m.at('dlwideA'),m.at('dlwideB'); c=(a+b)/2-[0,.002]; a[1]=b[1]=c[1]; g=max(.1,m.grow()); m.arrow([c,c+(a-c)*g]); m.arrow([c,c+(b-c)*g])
def long(m):      # beside each arm, straight down from the shoulder to the hand
    o=(m.at('dlhip')[0]+m.at('dlhipB')[0])/2
    for n,w in(('dlshoF','dlwF'),('dlshoB','dlwB')): h,w=m.at(n),m.at(w); x=w[0]+np.sign(w[0]-o)*.075; m.arrow([[x,h[1]+.02],[x,h[1]+.02+(w[1]-h[1]-.02)*max(.3,m.grow())]])
def track(m): a,b=m.at('dltrack0'),m.at('dltrack8'); y=(a[1]+b[1])/2+.022; m.arrow([[a[0],y],[a[0]+(b[0]-a[0])*max(.6,m.grow(.8)),y]])      # from where the back foot stood, straight back along the floor
def heel(m): c=m.at('dlheelB')-[.045,0]; m.arrow([c+[0,.035],c+[0,.005-.075*m.grow(.9)]])      # up, beside the back heel
def gap(m): a=m.at('dlkneeF'); m.line([a-[.075,0],a+[.075,0]]); m.dot(m.at('dlkneeL')-[0,.012],.011)      # the floor under his back knee, and the knee
def press(m): c=m.at('dlpress')-[0,.02]; m.arrow([c-[0,.12],c-[0,.055-.055*m.grow()]])      # down on to the front foot
def fault(m):      # the line from his ankle up to where the front knee belongs stays; the knee leaves it
    k,n,t=m.at('dlkneeT'),m.at('dlknee'),m.at('dlankle'); d=min(1.,abs(n[0]-k[0])/.03); m.line([k,t]); m.dot(k,.012)
    if d>.3: m.line([n,t],AMBER,.0095,d); m.dot(n,.012,AMBER,d)
MARKS.update({None:lambda m:None}); MARKS.update(feet=feet,long=long,track=track,heel=heel,gap=gap,press=press,fault=fault); ON.update(fault='b',gap='b')
