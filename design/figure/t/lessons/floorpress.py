# The dumbbell floor press. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' part goes from the floor (0) to the top (1).
# Every part is shown mirrored (~): his head to the right, so the dumbbells go up on the right and the words keep their corner. Both sides of him do the same thing, so nothing is lost.
BEATS=[
 B([('next',.4),('name',1.4),('sets',3.2),('target',4.4),('rest',6.)],[('rep~','plain',1,1,1.),('rep~','plain',1,0,3.),('rep~','plain',0,0,.4),('rep~','plain',0,1,1.8),('rep~','plain',1,1,.8),('turn~','plain',0,1,1.2)]),
 B([('works',.35)],[('work~','real',1,1,.6),('work~','real',1,0,1.8),('work~','real',0,0,.3),('work~','real',0,1,1.6),('work~','real',1,1,.5)],[C(.5,2.3,'Chest'),('land',.7,2.3,'chest',.1,-1.),C(2.35,4.7,'Triceps','the backs of your arms'),('land',2.4,4.7,'triR',1.,.3)]),
 B([('kit',.35),('setup0',2.)],[('sit~','plain',0,0,2.),('sit~','plain',0,1,2.9),('sit~','plain',1,1,1.7)],[C(.35,1.9,'Two dumbbells'),C(2.,4.9,'Lie back','knees bent, feet flat'),C(5.,6.5,'One dumbbell','beside each hip'),('pair',5.,6.5)]),
 B([('setup1',.4)],[('take~','plain',0,1,1.),('lift~','plain',0,1,1.4),('rep~','plain',0,0,.3),('rep~','plain',0,1,1.7),('rep~','plain',1,1,1.1)],[C(.3,2.65,'Lift them','to your chest'),C(2.7,5.4,'Press up','over your shoulders'),('over',4.2,5.4)]),
 B([('move0',.3)],[('rep~','plain',1,1,.4),('rep~','plain',1,0,3.2),('rep~','plain',0,0,1.4)],[C(.3,2.7,'Lower','breathing in'),('down',.4,2.7),C(2.8,4.9,'Stop','when your upper arms rest on the floor'),('floor',3.4,4.9)]),
 B([('move1',.3)],[('flare~','plain',0,0,1.9),('flare~','plain',0,1,1.2),('flare~','plain',1,1,1.4),('flare~','plain',1,0,1.),('flare~','plain',0,0,1.)],[C(.3,1.95,'Elbows','tucked in'),('angle',.3,6.4),C(2.,4.6,'Not this','flared wide',True),C(5.1,6.4,'This','tucked in')]),
 B([('move2',.3)],[('rep~','plain',0,0,.4),('rep~','plain',0,1,1.9),('rep~','plain',1,1,1.)],[C(.3,3.2,'Press','breathing out, back over your shoulders'),('up',.4,1.9),('over',2.2,3.2)]),
 B([('feel0',.6)],[('turn~','plain',0,1,1.),('work~','real',1,1,.3),('work~','real',1,0,1.6),('work~','real',0,0,.3),('work~','real',0,1,1.6),('work~','real',1,1,.5)],[C(.9,2.1,'Chest'),('land',1.1,2.1,'chest',.1,-1.),C(2.15,3.4,'Shoulders','the fronts'),('land',2.2,3.4,'deltR',1.,-.35),C(3.45,5.2,'Triceps','the backs of your arms'),('land',3.5,5.2,'triR',1.,.3)]),
 B([('watch0',1.)],[('near~','plain',0,1,1.),('bounce~','plain',0,1,2.8),('touch~','plain',1,1,.3),('touch~','plain',1,0,2.),('touch~','plain',0,0,.7),('touch~','plain',0,1,1.7),('near~','plain',1,0,1.4)],[C(1.2,3.9,'Not this','bouncing off the floor',True),('jolt',1.2,3.9),C(4.2,8.3,'This','touch down lightly'),('floor',5.7,7.)]),
 B([('remember',.1),('key',1.)],[('hands~','plain',0,1,1.),('hands~','plain',1,1,.9),('hands~','plain',1,0,.8),('rep~','plain',1,0,1.8),('rep~','plain',0,0,.8),('rep~','plain',0,1,1.6),('turn~','plain',0,1,1.)],[C(1.,2.3,'Palms in','facing each other'),('palms',1.,1.95),C(2.4,5.2,'The floor','stops you there'),('floor',4.,5.2)]),
]
REP=[('work~','real',1,1,.9),('work~','real',1,0,2.9),('work~','real',0,0,.3),('work~','real',0,1,1.6),('work~','real',1,1,.5)]      # long arms, slowly down, a light touch, up; starts and ends at the top, so it joins the lesson and itself
REMIND=[('Palms in','facing each other',.2,2.7,'palms',.2),('Elbows','tucked in',.9,4.3,'elbows',2.),('Touch down','lightly',2.2,4.7,'floor',3.3),('Press','back over your shoulders',4.1,6.1,'up',4.1),None]
SAME={'Palms in':'key','Elbows':'move1','Touch down':'watch0','Press':'move2'}
def way(m,n,to):      # an arrow beside a dumbbell, on the side of his head, along what is left of its way
    q=np.array(A(m.p)[n]); a,b=m.at(n),q[to]; x=max(a[0],b[0])+.115; d=b[1]-a[1]
    if abs(d)>.085: m.arrow([[x,a[1]+np.sign(d)*.0],[x,b[1]-np.sign(d)*.01]],a=min(1.,(abs(d)-.085)/.03))
def down(m): way(m,'wR',0)
def up(m): way(m,'wR',-1)
def over(m):      # each dumbbell above its shoulder
    for s in'RL': a,b=m.at('sho'+s),m.at('w'+s); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
def ground(m,col=WHITE,a=1.,s='R'): c=m.at('elbF'+s)+[0,.016]; m.line([c-[.055,0],c+[.055,0]],col,.0095,a)
def floor(m): ground(m)      # the floor, just under his elbow
KNOCKS=(.39,1.79)      # when his arms hit the floor, seconds after the mark comes up: press.py's bounced(), FALL of the way into each of its two reps
def jolt(m):      # the floor, which stays where his elbow hits it, and a knock that springs out of both its ends each time
    h=np.array(A(m.p)['elbR'])[:,1]; c=m.at('elbFR',int(h.argmax()))+[0,.016]; t=min((m.x-k for k in KNOCKS if m.x>=k-.04),default=9.); g=sm((t+.04)/.08)*(1-sm((t-.25)/.35)); o=.030*sm(t/.3)
    m.line([c-[.055,0],c+[.055,0]],AMBER,.0095+.004*g)
    for x in(-1,1):
        for d in(-24,0,24): v=np.array([x*np.cos(np.radians(d)),np.sin(np.radians(d))])/m.z; m.line([c+[x*.055,0]+v*(.022+o),c+[x*.055,0]+v*(.050+o*1.5)],AMBER,Z,g)
def angle(m):      # the line of his side, which stays, and the line of his upper arm, which leaves it
    g=sm((m.i/m.last-.3)*2.); col=tuple(round(a+(b-a)*g) for a,b in zip(WHITE,AMBER))
    for s in'RL': a,b,e=m.at('sho'+s),m.at('side'+s),m.at('elb'+s); m.line([a,a+(b-a)*.62],a=.75); m.line([a,e],col,.0095); m.dot(a,.010); m.dot(e,.012,col)
def elbows(m): a,e=m.at('shoR'),m.at('elbR'); m.dot(e,.014)
def pair(m):      # a ring round each dumbbell: of the one half hidden behind his legs, round the half you can see
    for s,dy,k in(('R',0,1.),('L',.032,.72)): c=m.at('w'+s)+[0,dy]; r=np.array([.062,.098])*k*(1.25-.25*m.grow(.4)); m.line([c+np.array([np.cos(g),np.sin(g)])*r for g in np.linspace(0,2*np.pi,50)])
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*(.15)/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def palms(m):      # from each palm towards the other
    a,b=m.at('handR'),m.at('handL'); d=b-a
    for p,v in((a,d),(b,-d)): m.arrow([p+v*.24,p+v*(.36+.09*m.grow(.4))],size=.02)
MARKS.update({None:lambda m:None,'down':down,'up':up,'over':over,'floor':floor,'jolt':jolt,'angle':angle,'elbows':elbows,'pair':pair,'palms':palms,'land':land}); ON.update(over='bk',floor='b',jolt='b',angle='bk',elbows='b',palms='bk',land='bk',pair='bk')
