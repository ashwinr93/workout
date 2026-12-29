# The lying hamstring stretch, a timed hold: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are.
# Every part is shown mirrored (~): his head to the right, so the raised leg stays clear of the words.
# Parts: 'slide' (one leg slides straight, seen from his side), 'rest' (lying, while the view comes round), 'up' (the knee up, both hands behind the thigh), 'long' (the knee straightens, the thigh still), 'work' (one breath in, there), 'bob' (the mistake: STILL of the way along is the stretch itself, 0 pushed past it, 1 dropped back). 'zoom' goes in close and 'feel' is a breath seen from there; 'low' is the knee again, from beside him at the height of the mat.
# The red comes and goes only while the camera stands still, as in the calf stretch.
STILL=.5
BOBS=[(STILL,1,.28),(1,0,.38),(0,1,.38),(1,0,.38),(0,1,.38),(1,0,.38),(0,STILL,.3)]
BEATS=[
 B([('next',.3),('name',1.3),('works',3.1)],[('whole~','real',0,1,5.),('work~','real',0,1,1.3)],[C(3.5,6.1,'Hamstrings'),('point',3.7,6.1,'lhham',-1.,-.15)]),
 B([('setup0',.3)],[('slide~','plain',0,1,2.1),('rest~','plain',0,1,1.1)],[C(.3,2.4,'Lie on your back','legs straight'),('flat',1.2,2.4)]),
 B([('setup1',.2)],[('up~','plain',0,0,.2),('up~','plain',0,1,4.1),('up~','plain',1,1,.8)],[C(.3,2.3,'One knee up','toward your chest'),C(2.5,4.95,'Hold behind the thigh','with both hands'),('point',3.8,4.95,'lhhand',-1.,-.15)]),
 B([('move0',.2)],[('long~','plain',0,0,.4),('long~','plain',0,1,3.6),('long~','plain',1,1,.4)],[C(.3,4.2,'Breathe out','slowly straighten that knee'),('sweep',.6,4.2)]),
 B([('move1',.7)],[('long~','plain',1,.3,1.4),('long~','plain',.3,1,2.2),('long~','plain',1,1,.4)],[C(.5,3.9,'Thigh stays still','only the shin moves'),('still',.5,3.9)]),
 B([('move2',.3)],[('work~','plain',0,1,2.),('work~','plain',1,0,2.6)],[C(.4,2.2,'Stop at a gentle pull'),C(2.4,4.5,'A slight bend','is fine'),('bend',2.4,4.5)]),
 B([('feel0',1.2)],[('work~','real',0,0,.5),('zoom~','real',0,1,1.),('feel~','real',0,1,2.),('feel~','real',1,0,2.6),('feel~','plain',0,0,.6)],[C(1.7,3.6,'Feel it here','the back of your thigh'),('point',1.7,3.6,'lhham',-1.,-.1),C(3.7,6.1,'Often here too','behind the knee'),('point',3.7,6.1,'lhpop',-1.,.1)]),
 B([('watch0',.9)],[('zoom~','plain',1,0,1.),('work~','plain',0,0,.4),*(('bob~','plain',a,b,s) for a,b,s in BOBS),('work~','plain',0,1,1.5),('work~','plain',1,0,1.8)],[C(1.3,3.85,'Not this','bouncing to reach further',True),('bounce',1.4,3.85),C(4.05,7.1,'This','a slow, steady stretch')]),
 B([('remember',.3),('key',1.25)],[('low~','plain',1,.3,1.6),('low~','plain',.3,1,2.3),('low~','plain',1,1,.3),('work~','real',0,0,.9)],[C(1.1,4.1,'Hips and lower back','stay still'),('loin',1.1,4.1)]),
]
# getting in, silent: his last leg slid straight, then, 6 s from the end (the time the app gives to change sides), the knee up, both hands on, and the knee straightened to the first picture of the hold; no marks, since the app mirrors it
GETIN=[('slide~','plain',0,0,.6),('slide~','plain',0,1,2.4),('rest~','plain',0,1,1.5),('up~','plain',0,1,3.1),('long~','plain',0,1,2.2),('work~','real',0,0,.7)]
GETWORDS=[('Lie on your back','legs straight',.3,4.2),('One knee up','both hands behind the thigh',4.5,7.4),('Straighten the knee','slowly, as you breathe out',7.7,10.3)]
REP=[('work~','real',0,1,2.6),('work~','real',1,0,3.2),('work~','real',0,0,.2)]      # one breath, a little longer out than in; starts and ends breathed out
REMIND=[('Hips and lower back','stay still',.6,5.4,None,0),None,('Thigh still','held in both hands',.6,5.4,'still',.6),None]
SAME={'Hips and lower back':'key','Thigh still':'move1','Lie on your back':'setup0','One knee up':'setup1','Straighten the knee':'move0'}
def flat(m): a,b=m.at('lhfoot'),m.at('lhhead'); g=max(.1,m.grow(.7)); c=(a+b)/2; m.line([c+(a-c)*g,c+(b-c)*g])      # a line over him, from head to heels, on the slope he is seen at
def arc(m,j0,j1):      # the way the foot goes, just beyond it: from step j0 to step j1 of this part
    q=np.array([m.at('lhtip',j) for j in range(j0,j1+1)]); return q
def sweep(m):      # drawn as he goes, ahead of nothing: its head is where the foot is
    q=arc(m,0,m.i); len(q)>6 and m.arrow(q)
def still(m):      # the thigh, hip to knee: the line that doesn't move
    h,k=m.at('lhhip'),m.at('lhknee'); g=max(.05,m.grow(.5)); m.line([h,h+(k-h)*g]); m.dot(h,.012); g>=1 and m.dot(k,.012)
def bend(m):      # straight on from the thigh, broken: where a straight knee would put the shin
    a,b=m.at('lhon'),m.at('lhonB'); n=5; g=m.grow(.6)
    for i in range(n):
        if (i+.6)/n<=g+1e-6: m.line([a+(b-a)*i/n,a+(b-a)*(i+.6)/n])
def bounce(m): q=arc(m,0,m.last) if m.p.startswith('bob') else m.at('lhtip')[None]; len(q)>6 and (m.arrow(q,AMBER,.0095),m.P.head(q[0],(q[0]-q[4])*m.z,AMBER,.026,m.a))      # to and fro
def loin(m):      # under his hips and lower back, where they rest on the mat: one calm line
    a,b=m.at('lhseat'),m.at('lhback'); c=(a+b)/2; g=max(.05,m.grow(.6)); m.line([c+(a-c)*g+[0,.022],c+(b-c)*g+[0,.022]],w=.0115)
MARKS.update({None:lambda m:None,'flat':flat,'sweep':sweep,'still':still,'bend':bend,'bounce':bounce,'loin':loin}); ON.update(still='b',loin='b')
