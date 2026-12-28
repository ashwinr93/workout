# The sumo deadlift with one dumbbell. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' (from the side), 'front', 'work' (from behind) and 'inner' (front, muscles in red) parts go from standing (0) to the dumbbell nearly at the floor (1).
HOVER=.6      # of the 'take' part: his open hands are just above the handle
BEATS=[
 B([('next',.4),('name',1.4),('sets',3.35),('target',4.5),('rest',6.2)],[('front','plain',0,0,1.1),('front','plain',0,1,2.3),('front','plain',1,1,.3),('front','plain',1,0,1.9),('front','plain',0,0,.6),('back','plain',0,0,.5),('back','plain',0,1,1.3),('back','plain',1,1,.4)]),
 B([('works',.35)],[('work','real',0,0,.3),('work','real',0,.7,1.45),('inner','real',.5,.6,1.1),('work','real',.75,0,1.9)],[C(.6,1.7,'Glutes'),('from_',.7,1.75,'glute',-1.,-.25),C(1.8,2.8,'Adductors','your inner thighs'),C(2.9,4.5,'Hamstrings'),('from_',2.95,4.3,'ham',1.,.15)]),
 B([('kit',.35),('setup0',2.1)],[('feet','plain',0,0,1.8),('feet','plain',0,1,2.3),('feet','plain',1,1,4.3)],[C(.35,1.9,'One dumbbell'),C(2.1,4.1,'Feet wide'),('wide',3.6,4.6),C(4.2,6.,'Toes','turned slightly out'),('toes',4.7,6.),C(6.1,8.2,'Wide stance','keeps you more upright'),('wide',6.1,8.2)]),
 B([('setup1',.3)],[('take','plain',0,0,.2),('take','plain',0,HOVER,2.5),('take','plain',HOVER,1,1.9),('take','plain',1,1,.4)],[C(.4,2.65,'Squat down','hips back, back flat'),C(2.8,4.9,'Both hands','on the handle')]),
 B([('setup2',.2)],[('round','plain',0,0,.35),('round','plain',0,1,.8),('set','plain',0,0,.35),('set','plain',0,1,1.3),('set','plain',1,1,2.)],[C(.3,1.45,'Brace','your stomach'),C(1.55,2.95,'Shoulders','down and back'),('roll',1.6,2.95),C(3.05,4.7,'Held firm','it steadies your lower back'),('stick',3.05,4.7)]),
 B([('setup3',.2)],[('lift','plain',0,1,2.1),('lift','plain',1,1,.6)],[C(.3,2.6,'Stand up','arms long'),('arms',.9,2.6)]),
 B([('move0',.3)],[('rep','plain',0,0,1.),('rep','plain',0,.55,2.6),('rep','plain',.55,.55,.5)],[C(.35,1.15,'Breathe in'),C(1.25,4.,'Hips back','and bend your knees'),('hips',1.35,3.7)]),
 B([('move1',.2)],[('rep','plain',.55,.75,1.3),('front','plain',.55,.85,2.3),('front','plain',.85,.85,2.2)],[C(.25,1.25,'Keep it close'),('close',.25,1.25),C(1.4,3.4,'Straight down','between your legs'),('drop',1.4,5.6),C(3.5,5.6,'Close to you','easier on your back')]),
 B([('move2',.15)],[('front','plain',.85,1,1.3),('front','plain',1,1,1.),('rep','plain',1,1,2.3)],[C(.25,2.3,'Lower','nearly to the floor'),('floor',.9,2.25),C(2.4,4.4,'Only as far','as your back stays flat'),('stick',2.4,4.4)]),
 B([('move3',.1)],[('rep','plain',1,1,.9),('rep','plain',1,0,3.),('rep','plain',0,0,.7)],[C(.15,.95,'Breathe out'),C(1.,2.1,'Push','through your heels'),('heel',1.,2.1),C(2.2,3.25,'Hips forward'),('push',2.2,3.25),C(3.35,4.5,'Stand tall')]),
 B([('feel0',.5),('feel1',5.45)],[('back','plain',0,1,.9),('work','real',0,0,.2),('work','real',0,1,1.9),('work','real',1,1,.6),('work','real',1,0,1.7),('inner','real',0,.6,1.5),('inner','real',.6,.6,1.3),('inner','real',.6,0,1.2)],[C(.9,3.2,'Glutes and thighs','do the lifting'),('from_',1.2,3.2,'glute',-1.,-.25),('from_',1.2,3.2,'ham',1.,.15),C(3.3,5.2,'Not your back'),C(5.5,8.8,'Inner thighs','work in a wide stance')]),
 B([('watch0',1.3)],[('rep','plain',0,1,1.3),('fault','plain',0,0,.2),('fault','plain',0,1,1.6),('fault','plain',1,1,1.4),('fault','plain',1,0,.7),('rep','plain',1,1,.3),('rep','plain',1,0,1.9),('rep','plain',0,0,.3)],[('fault',1.4,4.9),C(2.,4.5,'Not this','hips rising first',True),C(5.05,7.3,'This','chest and hips together'),('rise',5.05,6.9)]),
 B([('remember',.1),('key',1.05)],[('front','plain',0,0,1.9),('front','plain',0,1,2.),('front','plain',1,1,.4),('front','plain',1,0,1.7),('front','plain',0,0,.2)],[C(1.05,2.05,'Wide stance'),('wide',1.05,2.05),C(2.15,5.7,'Knees','follow your toes'),('knees',2.2,5.7)]),
]
REP=[('inner','real',0,0,1.1),('inner','real',0,1,2.5),('inner','real',1,1,.2),('inner','real',1,0,1.8),('inner','real',0,0,.3)]      # down, up; starts and ends standing, so it joins the lesson and itself; from in front, where his knees and his toes show
REMIND=[('Knees','follow your toes',.3,5.5,'knees',1.),('Straight down','between your legs',.3,3.8,'drop',.5),('Lower','nearly to the floor',.3,3.9,'floor',2.8),('Chest and hips','rise together',3.3,5.15,'together',3.6),None]
SAME={'Knees':'key','Straight down':'move1','Lower':'move2','Chest and hips':'watch0'}
def from_(m,n,x,y): point(m,n,x,y,.10)
def wide(m):      # straight down from the outside of each shoulder: his feet are outside it
    for s in('','L'): h,f=m.at('side'+s),m.at('sideF'+s); m.line([h,[h[0],f[1]]]); m.dot(h,.012)
def toes(m):
    for s in('','L'): a,b=m.at('toe'+s),m.at('way'+s); m.arrow([a+(b-a)*.55,a+(b-a)*(1.3+.5*m.grow())])
def roll(m): c=m.at('shoulder'); m.arrow([c+np.array([np.cos(r)*.085,-np.sin(r)*.085])/m.z for r in np.radians(np.linspace(20,20+165*max(.05,m.grow()),24))])
def arms(m): a,b=m.at('shoulder'),m.at('weight'); m.line([a,a+(b-a)*.93])
def hips(m): c=m.reach(m.at('glute'),(-1,-.1)); m.arrow([c,c+np.array([-.05-.06*m.grow(),0])/m.z])
def drop(m):      # the way the dumbbell goes, straight down to the floor; gone when there is no room left for an arrow
    a,b=m.at('under'),m.at('pathB'); a=np.array([b[0],a[1]+.02]); b[1]>a[1]+.05 and m.arrow([a,b])
def floor(m): a,b=m.at('floor'),m.at('floorL'); m.line([a+(b-a)*k for k in(-.12,1.12)])      # the floor under the dumbbell, with a little left between
def close(m): c=m.reach(m.at('weight'),(1,0)); m.arrow([c+[.11,0],c+[.09*(1-m.grow(.4)),0]])
def heel(m): c=m.at('heel')+[.004,.022]; m.arrow([c,c+np.array([0,.03+.018*m.grow()])])
def push(m): c=m.reach(m.at('glute'),(-1,0)); m.arrow([c+np.array([-.12,0])/m.z,c+np.array([-.12+.115*m.grow(),0])/m.z])
def fault(m):      # the white line stays where his back was; his hips shoot up and his back tips over
    u=m.i/m.last if m.p=='fault' else 0.
    if m.p!='fault': return
    B_=traced('fault','tail','neck',1,.013,-.04,1.02,0,True); g=min(1,u*1.6); m.line(B_[0],a=1-.4*u)
    if u>.04: m.line(B_[m.i],tuple(round(a+(b-a)*g) for a,b in zip(WHITE,AMBER)),.0095,min(1,u*2.5))
    a,b=m.at('glute',0),m.at('glute')
    if a[1]-b[1]>.05: x=m.reach(b,(-1,0),.03)[0]; m.arrow([[x,a[1]],[x,b[1]]],AMBER,.0095,min(1,u*2.5))
def rise(m):      # hips and chest, up together
    k=.05+.03*m.grow()
    for n,d,o in(('glute',-1,.035),('chest',1,.065)): c=m.reach(m.at(n),(d,0),o); m.arrow([c+[0,k],c-[0,k]])
def together(m):      # from in front: one arrow beside his shoulder and one beside his hip, the same side and the same length, clear of him (the hip's stands outside his knee, which is wider), going up as one
    k=.055+.02*m.grow(); s=m.at('sideL'); h=[m.at('kneeL')[0]+.05,m.at('hipL')[1]]
    for x,y in((s[0]+.04,s[1]+.005),(h[0],h[1]+.02)): m.arrow([[x,y],[x,y-k]])
def knees(m):      # each knee over its toes
    for s in('','L'): k,t=m.at('knee'+s),m.at('toe'+s); m.line([k,t]); m.dot(k,.014)
MARKS.update(from_=from_,wide=wide,toes=toes,roll=roll,arms=arms,hips=hips,drop=drop,floor=floor,close=close,heel=heel,push=push,fault=fault,rise=rise,together=together,knees=knees)
ON.update(roll='b',arms='bk',knees='bk',toes='b',wide='bk',floor='b',fault='b')
