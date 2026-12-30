# The McGill curl-up. Read by lesson.py, which says what B, C, REPS, REMIND, SAME and the marks' m are.
# Every part is shown mirrored (~): his head to the right, so that the words keep their corner over his legs.
# Parts: 'work' (all of him: lying 0, curled up 1), 'hold' (a breath, held there), 'rest' (a breath, lying), 'swap' (one leg out, the other knee bent), 'other', 'holdb', 'restb' (the same with the other knee bent); 'knee' (his foot slid in, his hands beside him), 'hands' (under his lower back, close), 'gap' (his shoulders from beside his head: the gap under them), 'side' and 'push' (square on: the curl-up, and pushed up on his elbows).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.9)],[('work~','real',0,0,.3),('work~','real',0,1,2.),('hold~','real',0,1,1.5),('hold~','real',1,0,.9),('work~','real',1,0,1.6)],[C(2.9,4.7,'Abs','the front of your stomach'),('land',2.95,4.65)]),
 B([('setup0',.3)],[('knee~','plain',0,0,.5),('knee~','plain',0,1,2.),('knee~','plain',1,1,2.4)],[C(.4,2.7,'One knee bent','foot flat on the mat'),('bent',2.,2.7),C(2.8,4.85,'Other leg straight'),('straight',2.9,4.85)]),
 B([('setup1',.2)],[('hands~','plain',0,0,.4),('hands~','plain',0,1,2.8),('hands~','plain',1,1,1.4)],[C(.3,2.1,'Palms down','flat on the mat'),C(2.2,4.55,'Under your back','where it curves'),('under',3.,4.55)]),
 B([('setup2',.2)],[('work~','plain',0,0,.8),('work~','real',0,0,2.4),('work~','plain',0,0,.8)],[C(.4,3.8,'Brace','your stomach'),('land',1.1,3.2)]),
 B([('move0',.3)],[('gap~','plain',0,0,.6),('gap~','plain',0,1,2.4),('gap~','plain',1,1,3.2)],[C(.3,2.9,'Curl up','head and shoulders only'),C(3.,6.1,'Only this high','shoulder blades just off the mat'),('gap',3.1,6.1)]),
 B([('move1',.3)],[('side~','plain',0,0,.4),('side~','plain',0,1,2.2),('side~','plain',1,1,1.6)],[C(.3,4.1,'One piece','head in line with your shoulders'),('line',.5,4.1)]),
 B([('move2',.3)],[('hold~','real',0,1,1.7),('hold~','real',1,0,1.7),('hold~','real',0,1,1.5),('hold~','real',1,0,1.4)],[C(.3,3.,'Hold','and keep breathing'),C(3.1,6.1,'Keep holds short','so the muscles don’t tire')]),
 B([('move3',.1)],[('work~','plain',1,0,1.8),('work~','plain',0,0,1.)],[C(.1,2.6,'Lower','and rest a moment')]),
 B([('rep',.2)],[('work~','real',0,1,1.1),('work~','real',1,0,1.),('swap~','real',0,1,2.2),('other~','real',0,1,1.2)],[C(.2,2.1,'Same side','until you finish'),C(2.2,5.4,'Then switch','bend the other knee')]),
 B([('feel0',.2)],[('holdb~','real',0,1,1.6),('holdb~','real',1,0,1.8)],[C(.2,3.3,'Feel it here','the front of your stomach'),('land',.4,3.3)]),
 B([('watch0',.4)],[('side~','plain',0,0,.3),('push~','plain',0,1,1.4),('push~','plain',1,1,1.4),('push~','plain',1,0,.9),('side~','real',0,0,.4),('side~','real',0,1,1.3),('side~','real',1,1,1.5)],[C(1.,3.,'Not this','pushing up on your elbows',True),('post',1.,3.),C(4.1,7.1,'This','your stomach lifts you'),('land',5.6,7.1)]),
 B([('remember',.1),('key',1.1)],[('work~','real',0,0,.3),('work~','real',0,1,2.),('hold~','real',0,1,1.),('hold~','real',1,0,1.),('work~','real',1,0,1.7),('work~','real',0,0,.3)],[C(1.,4.2,'Lift only','your head and shoulders'),('lift',1.,4.)]),
]
def _rep(a,b,c,end): return [(a,'real',0,0,.2),(a,'real',0,1,1.5),(b,'real',0,1,1.7),(b,'real',1,0,1.8),(a,'real',1,0,1.6)]+end      # up, held for a breath, down
def _rest(c): return [(c,'real',0,1,.9),(c,'real',1,0,1.1),(c,'real',0,0,.2)]
REPS=[_rep('work~','hold~','rest~',_rest('rest~')),_rep('work~','hold~','rest~',[('swap~','real',0,1,2.2)]),_rep('other~','holdb~','restb~',_rest('restb~')),_rep('other~','holdb~','restb~',[('swap~','real',1,0,2.2)])]      # two with one knee bent, two with the other, each set of two ending in the change
REMIND=[('Lift only','your head and shoulders',.3,5.2,'lift',.4),('Then switch','bend the other knee',5.5,8.9,None,99),('Keep breathing','while you hold',1.5,5.3,None,99),None]
SAME={'Lift only':'key','Then switch':'rep','Keep breathing':'move2'}
def land(m): c=m.at('abs'); v=np.array([-.25,-1.]); v/=np.hypot(*v); m.arrow([c+v*.16/m.z,c+v*(.05-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def joined(m,ns): 
    p=[m.at(n) for n in ns]; m.line(p)
    for q in p: m.dot(q,.012)
def bent(m): joined(m,('cqhipL','cqkneeL','cqankL'))
def straight(m): joined(m,('cqhipR','cqankR'))
def under(m): point(m,'cqwriR',-.35,1.,.09)
def gap(m): b=m.at('cqgap'); m.arrow([b+[.24,.012],b+[.10-.04*m.grow(.5),.004]])      # along the mat into the dark gap under his shoulders
def line(m): joined(m,('cqribs','cqshoM','cqear'))
def post(m): p=[m.at('cqelbR'),m.at('cqshoR')]; m.line(p,AMBER,.0095); [m.dot(q,.012,AMBER) for q in p]
def lift(m): c=m.at('cqcrown'); m.arrow([c+[.03,.05],c+[.03,-.04-.04*m.grow()]])
MARKS.update({None:lambda m:None}); MARKS.update(land=land,bent=bent,straight=straight,under=under,gap=gap,line=line,post=post,lift=lift); ON.update(land='b',bent='b',straight='b',gap='k',line='b',post='b')
