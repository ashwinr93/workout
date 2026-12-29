# The lying hamstring stretch, a timed hold: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are.
# Every part is shown mirrored (~): his head to the right, so the raised leg stays clear of the words.
# Parts: 'slide' (one leg slides straight, seen from his side), 'rest' (lying, while the view comes round), 'up' (the knee up, both hands behind the thigh), 'long' (the knee straightens, the thigh still), 'work' (one breath in, there), 'bob' (the mistake: STILL of the way along is the stretch itself, 0 pushed past it, 1 dropped back). 'zoom' goes in close and 'feel' is a breath seen from there; 'low' is the knee again, from beside him at the height of the mat.
# The red comes and goes only while the camera stands still, as in the calf stretch.
STILL=.5
BOBS=[(STILL,1,.28),(1,0,.38),(0,1,.38),(1,0,.38),(0,1,.38),(1,0,.38),(0,STILL,.3)]
BEATS=[
 B([('next',.3),('name',1.3),('works',3.1)],[('whole~','real',0,1,5.),('work~','real',0,1,1.3)],[C(3.5,6.1,'Hamstrings'),('point',3.7,6.1,'lhham',-1.,-.45)]),
 B([('setup0',.3)],[('slide~','plain',0,1,2.1),('rest~','plain',0,1,1.1)],[C(.3,2.4,'Lie on your back','legs straight'),('flat',1.2,2.4)]),
 B([('setup1',.2)],[('up~','plain',0,0,.2),('up~','plain',0,1,4.1),('up~','plain',1,1,.8)],[C(.3,2.3,'One knee up','toward your chest'),C(2.5,4.95,'Hold that thigh','both hands behind it'),('point',3.8,4.95,'lhhand',-1.,-.1,.075)]),
 B([('move0',.2)],[('long~','plain',0,0,.4),('long~','plain',0,1,3.6),('long~','plain',1,1,.4)],[C(.3,4.2,'Slowly straighten','as you breathe out'),('sweep',.6,4.2)]),
 B([('move1',.7)],[('long~','plain',1,.3,1.4),('long~','plain',.3,1,2.2),('long~','plain',1,1,.4)],[C(.5,3.9,'Thigh stays still','only the shin moves'),('still',.5,3.9)]),
 B([('move2',.3)],[('work~','plain',0,1,2.),('work~','plain',1,0,2.6)],[C(.4,2.2,'Stop there','at a gentle, steady pull'),C(2.4,4.5,'A slight bend','is fine'),('bend',2.4,4.5)]),
 B([('feel0',1.2)],[('work~','real',0,0,.5),('zoom~','real',0,1,1.),('feel~','real',0,1,2.),('feel~','real',1,0,2.6),('feel~','plain',0,0,.6)],[C(1.7,3.6,'Feel it here','the back of your thigh'),('point',1.7,3.6,'lhham',-1.,-.45),C(3.7,6.1,'Often here too','behind the knee'),('point',3.7,6.1,'lhpop',-1.,.1)]),
 B([('watch0',.9)],[('zoom~','plain',1,0,1.),('work~','plain',0,0,.4),*(('bob~','plain',a,b,s) for a,b,s in BOBS),('work~','plain',0,1,1.5),('work~','plain',1,0,1.8)],[C(1.3,3.85,'Not this','bouncing to reach further',True),('bounce',1.4,3.85),C(4.05,7.1,'This','a slow, steady stretch')]),
 B([('remember',.3),('key',1.25)],[('low~','plain',1,.6,1.5),('low~','plain',.6,1,2.4),('low~','plain',1,1,.3),('work~','real',0,0,.9)],[C(1.1,4.1,'Keep these still','hips and lower back'),('loin',1.1,4.1)]),
]
# getting in, silent: his last leg slid straight, then, 6 s from the end (the time the app gives to change sides), the knee up, both hands on, and the knee straightened to the first picture of the hold; no marks, since the app mirrors it
GETIN=[('slide~','plain',0,0,.6),('slide~','plain',0,1,2.4),('rest~','plain',0,1,1.5),('up~','plain',0,1,3.1),('long~','plain',0,1,2.2),('work~','real',0,0,.7)]
GETWORDS=[('Lie on your back','legs straight',.3,4.2),('One knee up','hold behind the thigh',4.5,7.4),('Slowly straighten','as you breathe out',7.7,10.3)]
REP=[('work~','real',0,1,2.6),('work~','real',1,0,3.2),('work~','real',0,0,.2)]      # one breath, a little longer out than in; starts and ends breathed out
REMIND=[('Keep still','hips and lower back',.6,5.4,None,0),None,('Thigh still','held in both hands',.6,5.4,'still',.6),None]
SAME={'Keep still':'key','Thigh still':'move1','Lie on your back':'setup0','One knee up':'setup1','Slowly straighten':'move0'}
def flat(m): a,b=m.at('lhfoot'),m.at('lhhead'); g=max(.1,m.grow(.7)); c=(a+b)/2; m.line([c+(a-c)*g,c+(b-c)*g])      # a line over him, from head to heels, on the slope he is seen at
def arc(m,j1,n='lhtip'): return np.array([m.at(n,j) for j in range(j1+1)])      # the way the foot goes, just beyond it, up to step j1 of this part
def sweep(m):      # drawn as he goes, ahead of nothing: its head is where the foot is
    q=arc(m,m.i); len(q)>1 and np.linalg.norm((q[-1]-q[0])*m.z)>.05 and m.arrow(q)
def still(m):      # the thigh, hip to knee: the line that doesn't move
    h,k=m.at('lhhip'),m.at('lhknee'); g=max(.05,m.grow(.5)); m.line([h,h+(k-h)*g]); m.dot(h,.012); g>=1 and m.dot(k,.012)
def bend(m):      # hip, knee and ankle, a little short of one line; broken, straight on from the thigh: where a straight knee would put the shin
    h,k,a,b=(m.at(n) for n in('lhhip','lhknee','lhankle','lhonB')); g=max(.05,m.grow(.6)); m.line([k+(h-k)*g,k,k+(a-k)*g]); m.dot(k,.012); n=5
    for i in range(1,n):
        if (i+.45)/n<=g: m.line([k+(b-k)*i/n,k+(b-k)*(i+.45)/n],w=.006)
def bounce(m): q=arc(m,m.last,'lhtop') if m.p.startswith('bob') else None; q is None or (m.arrow(q,AMBER,.0095),m.P.head(q[0],(q[0]-q[min(4,m.last)])*m.z,AMBER,.026,m.a))      # to and fro
def loin(m):      # under his hips and lower back, where they rest on the mat: one calm line, drawn as the still thigh's is
    a,b=m.at('lhseat'),m.at('lhback'); c=(a+b)/2; g=max(.05,m.grow(.6)); p,q=c+(a-c)*g+[0,.022],c+(b-c)*g+[0,.022]; m.line([p,q]); g>=1 and (m.dot(p,.012),m.dot(q,.012))
MARKS.update({None:lambda m:None,'flat':flat,'sweep':sweep,'still':still,'bend':bend,'bounce':bounce,'loin':loin}); ON.update(still='b',bend='b',loin='b')
