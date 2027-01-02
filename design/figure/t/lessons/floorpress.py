# The dumbbell floor press. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work', 'rep', 'tuck' and 'touch' parts go from the floor (0) to the top (1).
# Every part is shown mirrored (~): his head to the right, so the dumbbells go up on the right and the words keep their corner. Both sides of him do the same thing, so nothing is lost.
# Parts: 'work' (the rep, all of him, from above: the loop), 'sit' (sat between the dumbbells, rolling down), 'take' (his hands closing on them), 'lift' (up to his chest), 'rep' (the rep, lower), 'tuck' (from above his head), 'touch' (low, close to the floor), 'bounce' (the mistake, the same view).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.95)],[('work~','real',1,1,.2),('work~','real',1,0,1.7),('work~','real',0,0,.1),('work~','real',0,1,1.35),('work~','real',1,1,2.45)],[C(3.3,4.25,'Chest'),('land',3.35,4.25,'fpnCL',-.8,-.75),C(4.3,5.6,'Triceps','backs of your arms'),('land',4.35,5.6,'fpnTR',.15,1.)]),
 B([('kit',.35),('setup0',1.95)],[('sit~','plain',0,0,1.9),('sit~','plain',0,1,2.8),('sit~','plain',1,1,1.8)],[C(.35,1.8,'Two dumbbells'),('pair',.45,1.75),C(1.95,4.75,'Lie back','knees bent, feet flat'),C(4.85,6.4,'One dumbbell','beside each hip'),('pair',4.95,6.4)]),
 B([('setup1',.4)],[('take~','plain',0,1,.9),('lift~','plain',0,1,1.5),('rep~','plain',0,1,1.8),('rep~','plain',1,1,1.2)],[C(.3,2.4,'Lift them','to your chest'),C(2.5,5.3,'Press up','over your shoulders'),('up',2.5,3.9),('over',4.1,5.3)]),
 B([('move0',.3)],[('rep~','plain',1,1,.3),('rep~','plain',1,0,2.8),('touch~','plain',0,0,1.9)],[C(.3,2.95,'Lower slowly','breathing in'),('down',.4,2.8),C(3.15,4.9,'Stop here','upper arms on the floor'),('floor',3.3,4.9)]),
 B([('move1',.3)],[('tuck~','plain',0,0,3.1),('tuck~','plain',0,1,1.4),('tuck~','plain',1,0,1.6),('tuck~','plain',0,0,.2)],[C(.3,3.,'Elbows','near your sides'),('tuckin',.4,5.9),C(3.1,6.1,'Tucked in','spares your shoulders')]),
 B([('move2',.3)],[('rep~','plain',0,0,.3),('rep~','plain',0,1,1.9),('rep~','plain',1,1,1.)],[C(.3,2.1,'Press up','breathing out'),('up',.35,1.9),C(2.2,3.1,'Dumbbells','over your shoulders'),('over',2.25,3.1)]),
 B([('rep',.3)],[('rep~','plain',1,0,2.),('rep~','plain',0,0,.7),('lift~','plain',1,0,1.8),('take~','plain',1,0,1.),('take~','plain',0,0,.8)],[C(.3,2.9,'When you finish','arms to the floor'),('down',.35,1.9),C(3.1,6.2,'Dumbbells down','beside your hips'),('pair',4.7,6.2)]),
 B([('feel0',.4)],[('work~','real',1,1,1.4),('work~','real',1,0,1.1),('work~','real',0,0,.1),('work~','real',0,1,1.),('work~','real',1,1,.9)],[C(.4,1.55,'Chest'),('land',.5,1.5,'fpnCL',-.8,-.75),C(1.6,2.95,'Shoulders','the fronts'),('land',1.65,2.5,'fpnDR',.9,.45),C(3.05,4.4,'Triceps','backs of your arms'),('land',3.1,4.4,'fpnTR',.15,1.)]),
 B([('watch0',.5)],[('bounce~','plain',0,1,2.8),('touch~','plain',1,1,.3),('touch~','plain',1,0,2.),('touch~','plain',0,0,.9),('touch~','plain',0,1,1.5)],[C(.3,2.75,'Not this','bouncing off the floor',True),('jolt',0.,2.8),C(2.9,7.3,'This','touch down lightly'),('floor',4.9,6.2)]),
 B([('remember',.1),('key',1.)],[('tuck~','plain',0,0,2.4),('touch~','plain',1,0,1.6),('touch~','plain',0,0,1.1)],[C(1.,2.35,'Palms in','facing each other'),('palms',1.,2.35),C(2.5,5.1,'The floor','is your limit'),('floor',4.,5.1)]),
]
REP=[('work~','real',1,1,.9),('work~','real',1,0,2.9),('work~','real',0,0,.3),('work~','real',0,1,1.6),('work~','real',1,1,.5)]      # long arms, slowly down, a light touch, up; starts and ends at the top, so it joins the lesson and itself
REMIND=[('Lower slowly','breathing in',.5,3.6,'down',.7),('Elbows','tucked in',.9,4.4,None,0),('Touch down','lightly',2.4,4.7,None,0),('Press up','breathing out',4.05,6.,'up',4.1),None]
SAME={'Lower slowly':'move0','Elbows':'move1','Touch down':'watch0','Press up':'move2'}
def beside(m,sgn):      # an arrow that rides beside the dumbbells, on the side of his head, as long all the way
    c=(m.at('wR')+m.at('wL'))/2; x=max(m.at('wR')[0],m.at('wL')[0])+.125; h=.15*max(.45,m.grow(.4)); y=min(c[1],(m.at('shoR')[1]+m.at('shoL')[1])/2-.2); m.arrow([[x,y-sgn*h/2],[x,y+sgn*h/2]])      # and never down over his face
def down(m): beside(m,1)
def up(m): beside(m,-1)
def over(m):      # each dumbbell above its shoulder
    for s in'RL': a,b=m.at('sho'+s),m.at('w'+s); m.line([a,a+(b-a)*max(.2,m.grow(.5))]); m.dot(a,.012); m.dot(b,.012)
def ground(m,col=WHITE,w=.0115):      # the floor under his upper arm where it lies at the bottom, dead level; it stays there while the arm is up
    q=A('touch~'); a,b=(np.array([q[n][0][0],(q['fpnAR'][0][1]+q['fpnBR'][0][1])/2]) for n in('fpnAR','fpnBR')); m.line([a,b],col,w); return a,b
def floor(m): ground(m)      # the floor all along under his upper arm; no arrow: one from below reads as 'go up'
KNOCKS=(.39,1.79)      # when his arms hit the floor, seconds after the bounce starts: press.py's bounced(), FALL of the way into each of its two reps
def jolt(m):      # the floor, and a knock that springs out of both its ends each time his arms hit it
    t=min((m.x-k for k in KNOCKS if m.x>=k-.04),default=9.); g=sm((t+.04)/.08)*(1-sm((t-.35)/.4)); o=.030*sm(t/.3); a,b=ground(m,AMBER,.0115+.004*g)
    for c,x in((a,1),(b,-1)):
        for d in(-24,0,24): v=np.array([x*np.cos(np.radians(d)),np.sin(np.radians(d))])/m.z; m.line([c+v*(.022+o),c+v*(.065+o*1.8)],AMBER,Z*1.2,g)
def tuckin(m):      # from outside, each elbow brought in to his side
    for s in'RL': c=m.at('elb'+s); v=np.sign(c[0]-.5)*np.array([1.,0]); m.arrow([c+v*.19/m.z,c+v*(.10-.03*m.grow(.4))/m.z])
def pair(m):      # a ring round each dumbbell
    for s in'RL': c=m.at('w'+s); r=np.array([.058,.092])*(1.25-.25*m.grow(.4)); m.line([c+np.array([np.cos(g),np.sin(g)])*r for g in np.linspace(0,2*np.pi,50)])
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.16/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def palms(m):      # from each palm towards the other
    a,b=m.at('handR'),m.at('handL'); d=(b-a)*m.z; d/=np.linalg.norm(d)
    for p,v in((a,d),(b,-d)): m.arrow([p+v*.05/m.z,p+v*(.08+.07*m.grow(.4))/m.z])
MARKS.update({None:lambda m:None,'down':down,'up':up,'over':over,'floor':floor,'jolt':jolt,'tuckin':tuckin,'pair':pair,'palms':palms,'land':land}); ON.update(over='bk',floor='b',jolt='b',tuckin='bk',palms='bk',land='bk',pair='bk')
