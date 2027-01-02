# The bent-over dumbbell face pull. Read by lesson.py, which says what B, C, REP, REMIND, SAME and the marks' m are.
# Parts: 'work' (a rep from in front and above, arms hanging 0, dumbbells at eye level 1: the view he trains beside), 'back' (the same from behind), 'round' (stood with the dumbbells, the camera going round to his side), 'hinge' (from stood to hinged), 'eye' (the rep from in front, level with his eyes), 'past' (the mistake: from eye level on, back past his ears).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.8)],[('work','real',0,0,.3),('work','real',0,1,1.8),('work','real',1,1,.7),('back','real',1,1,2.4),('back','real',1,0,1.6)],[C(3.0,4.,'Rear delts'),('onto',3.05,4.,'deltR',.5,1.),C(4.1,5.2,'Upper back'),('onto',4.15,5.2,'mid',-.45,.9)]),
 B([('kit',.35),('setup0',2.1)],[('round','plain',0,0,4.2),('round','plain',0,1,1.),('round','plain',1,1,1.6)],[C(.4,1.9,'Dumbbells','light ones'),('pair',.45,1.9),C(2.2,4.1,'Feet apart','as wide as your hips'),('feet',2.3,4.1),C(4.4,6.7,'Knees soft'),('knee',5.2,6.7)]),
 B([('setup1',.3)],[('hinge','plain',0,0,.4),('hinge','plain',0,1,2.8),('hinge','plain',1,1,2.4)],[C(.4,3.1,'Hinge forward','from your hips'),C(3.2,5.5,'Back straight','arms hanging'),('stick',3.4,5.5,'hipB','skull')]),
 B([('move0',.4)],[('work','plain',0,0,.6),('work','plain',0,1,2.4),('work','plain',1,1,2.2)],[C(.5,2.8,'Up and out','breathing out'),('way',.6,2.7),C(2.95,5.1,'Elbows high','and wide'),('wide',3.05,5.1)]),
 B([('move1',.1)],[('work','plain',1,0,3.2),('work','plain',0,0,1.2)],[C(.2,4.2,'Lower slowly','until your arms hang')]),
 B([('feel0',.3)],[('back','real',0,0,.4),('back','real',0,1,1.9),('back','real',1,1,2.4),('back','real',1,0,2.2),('back','real',0,0,.3)],[C(2.,3.2,'Feel it here','backs of shoulders'),('onto',2.35,3.2,'deltR',.5,1.),C(3.3,4.7,'And here','between the blades'),('onto',3.4,4.7,'mid',-.45,.9)]),
 B([('watch0',.9)],[('eye','plain',0,0,.2),('eye','plain',0,1,1.3),('past','plain',0,1,1.3),('past','plain',1,1,1.8),('past','plain',1,0,1.4),('past','plain',0,0,1.8)],[('stop',.9,7.7),C(1.9,4.7,'Not this','up past the ears',True),('over',1.9,4.6),C(5.9,7.7,'This','level with your eyes')]),
 B([('remember',.1),('key',1.)],[('eye','plain',1,0,2.2),('eye','plain',0,1,1.8),('eye','plain',1,1,2.),('work','real',1,1,.6),('work','real',1,0,2.7),('work','real',0,0,.8)],[C(1.1,2.2,'Light weight'),C(2.4,5.7,'Stop at eye level'),('stop',2.4,5.7)]),
]
REP=[('work','real',0,1,1.7),('work','real',1,1,1.),('work','real',1,0,2.7),('work','real',0,0,.6)]      # up, still for a moment, slowly down, and a moment hanging
REMIND=[('Elbows high','and wide',.4,2.6,'wide',1.5),('Stop at eye level',None,.6,3.,None,.6),('Lower slowly',None,2.6,5.4,None,2.6)]
SAME={'Elbows high':'move0','Stop at eye level':'key','Lower slowly':'move1'}
def onto(m,n,x,y):      # an arrow whose head is on the muscle itself (for the back of the shoulder, a little out along the arm)
    c=m.at(n); c=c+(m.at('elbR')-c)*.12 if n=='deltR' else c; v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.17/m.z,c+v*(.05-.03*m.grow(.4))/m.z])
def pair(m):      # a ring round each dumbbell
    for s in'RL': c=m.at('w'+s); m.line([c+np.array([np.cos(g),np.sin(g)])*.062*(1.25-.25*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,50)])
def feet(m):      # how far apart his feet are, measured under them
    a,b=m.at('footR'),m.at('footL'); y=max(a[1],b[1])+.045; g=.15+.85*m.grow(.5); c=np.array([(a[0]+b[0])/2,y]); a,b=(c+[(q[0]-c[0])*g,0] for q in(a,b)); m.line([a,b]); [m.line([q-[0,.012],q+[0,.012]]) for q in(a,b)]
def knee(m):      # the bend itself: a line behind his leg, along the thigh, round the knee and down the shin
    h,k,f=(m.at(n+'R') for n in('hip','knee','ankle')); g=.25+.75*m.grow(.5); o=np.array([-.075,0])/m.z; m.line([k+(h-k)*.62*g+o,k+o,k+(f-k)*.72*g+o])
def path(m,s):      # the elbow's own way through a rep, stood off him to the outside
    q=np.array(A(m.p)['elb'+s]); c=np.array(A(m.p)['mid'])[0]; r=q-c; return c+r*(1+.105/np.linalg.norm(r*m.z,axis=1))[:,None]
def way(m):      # what is left of the elbows' way up
    for s in'RL': q=path(m,s)[m.i:]; n=np.linalg.norm(np.diff(q,axis=0)*m.z,axis=1).sum() if len(q)>1 else 0; n>.05 and m.arrow(q,a=min(1.,(n-.05)/.04))
def wide(m):      # each elbow, out to its side and up
    for s in'RL': e=m.at('elb'+s); v=(e-m.at('sho'+s))*m.z; v=v/np.linalg.norm(v)+[0,-.45]; v/=np.linalg.norm(v); a=m.reach(e,v); m.arrow([a,a+v*(.03+.06*m.grow(.5))/m.z])
def stop(m):      # the height of his eyes, dashed so that it can't be taken for a bar he holds: solid in the open, faint where it passes him and the dumbbells, which come up to it
    a,b=m.at('eyeA'),m.at('eyeB'); c=m.at('level'); g=max(.05,m.grow(.6)); a,b=sorted((c+(q-c)*(c[0]-.095 if q[0]<c[0] else .905-c[0])/abs(q[0]-c[0])*g for q in(a,b)),key=lambda q:q[0])
    d=(b-a)/np.linalg.norm((b-a)*m.z); n=int((np.linalg.norm((b-a)*m.z)+.022)//.058); [(m.line([s,s+d*.036],a=.38),m.behind(s,s+d*.036,off=.004)) for k in range(n) for s in[a+d*(.058*k)]]
def over(m):      # how far past it they have gone: the far dumbbell's own way, stood off to the outside
    q=np.array(A(m.p)['wL'])[:m.i+1]; q=q+[.085,0]; q=q[q[:,1]<m.at('eyes')[1]-.012]; len(q)>1 and q[0][1]-q[-1][1]>.05 and m.arrow(q,AMBER)
MARKS.update({None:lambda m:None,'onto':onto,'pair':pair,'feet':feet,'way':way,'knee':knee,'wide':wide,'stop':stop,'over':over}); ON.update(onto='bk',pair='bk',stop='bk')
