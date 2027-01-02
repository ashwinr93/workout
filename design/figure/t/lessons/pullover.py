# The floor pullover. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work', 'side', 'touch' and 'near' parts go from the weight over his chest (0) to lightly on the floor behind his head (1); 'fault' goes from where he should have stopped (0) to the floor with his back arched (1).
# Every part is shown mirrored (~): his head to the right, so the words keep their corner. Both sides of him do the same, so nothing is lost.
BEATS=[
 B([('next',.3),('name',1.3),('works',2.7)],[('work~','real',0,0,.4),('work~','real',0,1,2.5),('work~','real',1,1,.6),('work~','real',1,0,2.),('work~','real',0,0,.3)],[C(2.9,4.2,'Lats','sides of your back'),('land',2.95,4.2,'pullat',.25,.97),C(4.25,5.6,'Chest'),('land',4.3,5.6,'pulchest',-.5,-.85)]),
 B([('kit',.35),('setup0',1.75)],[('sit~','plain',0,0,1.5),('sit~','plain',0,1,2.6),('sit~','plain',1,1,.4)],[C(.35,1.6,'One dumbbell'),('ring',.45,1.5),C(1.75,4.4,'Lie back','knees bent, feet flat')]),
 B([('setup1',.4)],[('stand~','plain',0,1,1.2),('turn~','plain',0,1,2.5),('turn~','plain',1,1,.9),('up~','plain',0,1,1.5),('up~','plain',1,1,.5)],[C(1.8,4.5,'Cup one end','with both hands'),C(4.7,6.5,'Press up','over your chest')]),
 B([('setup2',.4)],[('flat~','bone',0,0,.9),('flat~','bone',0,1,1.7),('flat~','bone',1,1,3.3)],[C(.4,2.5,'Ribs down'),('ribs',.6,2.5),C(2.7,5.8,'Lower back','flat on the floor'),('ground',2.8,5.8)]),
 B([('move0',.4)],[('work~','plain',0,0,.5),('work~','plain',0,1,3.),('work~','plain',1,1,.4)],[C(.4,3.8,'Lower it','behind your head'),('path',.4,3.1,1)]),
 B([('move1',.4)],[('side~','plain',0,0,.5),('side~','plain',0,1,2.8),('side~','plain',1,0,2.7),('side~','plain',0,0,.3)],[C(.4,6.1,'Elbows','keep the same bend'),('bend',.6,6.1)]),
 B([('move2',.4)],[('touch~','plain',0,0,.3),('touch~','plain',0,1,2.1),('touch~','plain',1,1,4.1)],[C(1.3,3.3,'Touch the floor','lightly'),('touch',2.2,3.3),C(3.4,6.4,'Or stop sooner','if your back lifts')]),
 B([('move3',.4)],[('work~','plain',1,1,.5),('work~','plain',1,0,2.3),('work~','plain',0,0,.7)],[C(.4,3.3,'Pull it back','over your chest'),('path',.5,2.5,0)]),
 B([('feel0',.5)],[('near~','real',0,0,.3),('near~','real',0,1,1.9),('near~','real',1,1,.5),('near~','real',1,0,1.7)],[C(.9,2.2,'Chest'),('land',1.,2.2,'pulchest',-.5,-.85),C(2.3,4.2,'Lats','sides of your back'),('land',2.4,4.2,'pullat',.25,.97)]),
 B([('watch0',.4)],[('fault~','bone',0,0,.6),('fault~','bone',0,1,2.4),('fault~','bone',1,1,1.2),('fault~','bone',1,0,1.5),('fault~','bone',0,0,1.7)],[C(1.2,4.2,'Not this','lower back arches',True),('gap',1.4,4.2),C(5.,7.3,'This','stop before it lifts'),('ground',5.2,7.3)]),
 B([('remember',.1),('key',1.)],[('side~','plain',0,0,.5),('side~','plain',0,.72,1.7),('side~','plain',.72,0,1.6),('side~','plain',0,0,.3)],[C(1.,4.,'Soft elbows','comfortable range'),('bend',1.1,4.)]),
]
REP=[('work~','real',0,0,.5),('work~','real',0,1,2.9),('work~','real',1,1,.3),('work~','real',1,0,1.9),('work~','real',0,0,.4)]      # over his chest, slowly back, over his chest again; starts and ends there, so it joins the lesson and itself
REMIND=[('Soft elbows','keep the same bend',.3,5.5,'elbow',.5),('Lower back','flat on the floor',.3,5.5,'side',.5),('Touch the floor','lightly',.6,4.2,'tap',2.9),('Pull it back','over your chest',3.5,5.7,'path',3.65,0),None]
SAME={'Soft elbows':'key','Lower back':'setup2','Touch the floor':'move2','Pull it back':'move3'}
def path(m,down):      # an arrow along what is left of the weight's way, a little outside it
    a=A(m.p); q=np.array(a['pulw'])*m.z; s=(np.array(a['shoR'])+np.array(a['shoL']))/2*m.z; v=q-s; q=q+v/np.linalg.norm(v,axis=1)[:,None]*np.linspace(.075,.05,len(q))[:,None]; q=q[m.i:] if down else q[:m.i+1][::-1]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))] if len(q)>1 else np.zeros(1); gap,least=.07,.06
    if l[-1]-gap>least: m.arrow([np.array([np.interp(x,l,q[:,j]) for j in(0,1)])/m.z for x in np.linspace(gap,l[-1],24)],a=min(1.,(l[-1]-gap-least)/.03))
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.15/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def circle(m,c,r,col=WHITE): m.line([c+np.array([np.cos(g),np.sin(g)])*r/m.z for g in np.linspace(0,2*np.pi,50)],col)
def ring(m): circle(m,m.at('pulw'),.12*(1.25-.25*m.grow(.4)))
def bend(m): m.line([m.at('shoR'),m.at('elbR'),m.at('wriR')],w=.0105); m.dot(m.at('elbR'),.013)      # his upper arm and forearm: the corner between them never changes
def elbow(m): circle(m,m.at('elbR'),.055*(1.3-.3*m.grow(.4)))      # the near elbow, in the loop: seen from above and the side, lines along his arm would seem to straighten and bend
def ground(m): a,b=m.at('pulAF'),m.at('pulEF'); m.line([a,a+(b-a)*m.grow(.5)],w=.0115)      # the floor his lower back lies on
def ribs(m): c=m.at('pulrib'); m.arrow([c-[0,.19]/m.z,c-[0,.03+.05*(1-m.grow(1.2))]/m.z])      # his ribs, drawn down
def side(m): a,b=m.at('pulG')-[0,.015],m.at('pulH')-[0,.015]; m.line([a,a+(b-a)*m.grow(.5)],w=.0115)      # the same, right along his near side
def gap(m):      # his lower back, off the floor: one curve along its underside
    q=np.array([m.at('pul'+n) for n in'ABCDE']); t=np.linspace(0,4,40); m.line(np.stack([np.polyval(np.polyfit(range(5),q[:,j],4),t) for j in(0,1)],1),AMBER,.0125)
def touch(m):      # a ring lying on the floor, round the place where the weight meets it
    c=m.at('pulfloor'); r=np.array([.105,.032])*(1.25-.25*m.grow(.4)); m.line([c+np.array([np.cos(g),np.sin(g)])*r/m.z for g in np.linspace(0,2*np.pi,60)])
def tap(m): circle(m,m.at('pulfree'),.07*(1.3-.3*m.grow(.4)))      # the end that comes down, in the loop, where his arm is in front of the floor under it
MARKS.update({None:lambda m:None,**{f.__name__:f for f in(path,land,ring,bend,elbow,ground,ribs,side,gap,touch,tap)}}); ON.update(path='bk',land='bk',ring='bk',bend='bk',elbow='bk',ground='bk',ribs='bk',side='bk',gap='bk',touch='bk',tap='bk')
