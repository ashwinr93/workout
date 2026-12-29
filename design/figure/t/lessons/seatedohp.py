# The seated dumbbell overhead press, palms facing. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' part goes from his shoulders (0) to overhead (1).
# Every part is shown mirrored (~), like the floor and incline presses: the bench to the right, so the words keep their corner. Both sides of him do the same thing, so nothing is lost.
BEATS=[
 B([('next',.3),('name',1.3),('works',3.5)],[('rep~','real',0,0,.25),('rep~','real',0,1,1.35),('rep~','real',1,1,.25),('rep~','real',1,0,1.4),('delt~','real',0,0,.45),('delt~','real',0,.62,1.9)],[C(3.4,5.4,'Delts','your shoulders'),('land',3.5,5.0,'side',.12,1.)]),
 B([('kit',.35),('setup0',4.1)],[('kick~','plain',0,0,5.5),('kick~','plain',0,1,3.2),('kick~','plain',1,1,.25)],[C(.35,1.85,'Dumbbells'),('pair',.4,1.85),C(1.95,4.,'Bench','its back upright'),('tall',2.05,3.9),C(4.1,5.5,'Sit','a dumbbell on each knee'),('pair',4.2,5.4),C(5.6,8.8,'Kick them up','one knee, then the other')]),
 B([('setup1',.2)],[('lay~','plain',0,0,.1),('lay~','plain',0,1,1.3),('lay~','plain',1,1,3.4)],[C(.2,1.95,'Back','against the bench'),C(2.05,4.6,'Feet flat','to steady your body'),('soles',2.15,4.5)]),
 B([('setup2',.4)],[('above~','plain',0,1,1.),('elbows~','plain',0,0,1.),('elbows~','plain',0,1,1.5),('elbows~','plain',1,1,2.2)],[C(.4,2.,'Palms','facing each other'),('palms',1.,1.95),C(2.1,5.5,'Elbows','a little forward'),('ahead',2.1,5.5)]),
 B([('move0',.6)],[('home~','plain',0,1,.9),('rep~','plain',0,1,2.),('rep~','plain',1,1,1.1)],[C(.6,2.5,'Press up','breathing out'),('up',1.,2.6),C(2.6,3.9,'Arms','almost straight')]),
 B([('move1',.2)],[('rep~','plain',1,1,.2),('rep~','plain',1,0,3.8),('rep~','plain',0,0,1.9)],[C(.2,3.2,'Lower slowly','breathing in'),('down',.4,3.2),C(3.3,5.8,'To your shoulders','with control')]),
 B([('feel0',.3)],[('feel~','real',0,0,.2),('feel~','real',0,1,1.6),('feel~','real',1,1,.4),('feel~','real',1,0,1.7)],[C(.3,1.9,'Delts','your shoulders'),('land',.4,1.3,'side',.12,1.),C(2.,3.7,'Triceps','backs of your arms'),('land',2.05,3.,'tri',-.95,.35)]),
 B([('watch0',.7)],[('side~','plain',0,1,.9),('arch~','plain',0,0,.1),('arch~','plain',0,1,1.7),('arch~','plain',1,1,1.2),('brace~','plain',0,1,.9),('brace~','plain',1,1,.9),('down~','plain',1,0,1.6)],[C(1.1,3.9,'Not this','lower back arching',True),('hollow',2.4,3.9),C(4.05,7.2,'This','stomach braced'),('flat',4.5,6.6)]),
 B([('remember',.1),('key',1.)],[('over~','plain',0,1,.9),('elbows~','plain',1,1,2.6),('home~','plain',0,1,.9)],[C(1.,3.4,'Elbows forward','not out to the sides'),('ahead',1.,3.4)]),
]
REP=[('rep~','real',0,0,.4),('rep~','real',0,1,1.9),('rep~','real',1,1,.4),('rep~','real',1,0,2.8),('rep~','real',0,0,.3)]      # up, still for a moment, slowly down; starts and ends at his shoulders, so it joins the lesson and itself
REMIND=[('Elbows forward','not out to the sides',.15,2.4,'front',.2),('Press up','breathing out',.2,2.5,'up',.45),('Lower slowly','breathing in',2.6,5.4,'down',2.8),('Stomach braced','back on the bench',.2,5.2,None,.2),None]
SAME={'Elbows forward':'key','Press up':'move0','Lower slowly':'move1','Stomach braced':'watch0'}
def way(m,to):      # an arrow beside the near dumbbell, along what is left of its way
    q=np.array(A(m.p)['wR']); a,b=m.at('wR'),q[to]; x=max(a[0],b[0])+.105; d=b[1]-a[1]
    if abs(d)>.085: m.arrow([[x,a[1]],[x,b[1]-np.sign(d)*.01]],a=min(1.,(abs(d)-.085)/.03))
def up(m): way(m,-1)
def down(m): way(m,0)
def land(m,n,x,y): c=m.at(n+'R'); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.13/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow onto the muscle itself
def pair(m):      # a ring round each dumbbell, stood on end
    for s in'RL': c=m.at('w'+s); m.line([c+np.array([np.cos(g),np.sin(g)])*[.027,.056]*(1.25-.25*m.grow(.4)) for g in np.linspace(0,2*np.pi,50)])
def tall(m): a,b=m.at('padA'),m.at('padB'); m.line([a,a+(b-a)*max(.03,m.grow(.7))],w=.011)      # up the edge of the bench's back
def soles(m):      # each foot, down on the floor
    for s in'RL': c=m.at('sole'+s); m.arrow([c-[0,.17],c-[0,.075-.015*m.grow(.4)]],size=.022)
def palms(m):      # from each palm towards the other
    a,b=m.at('handR'),m.at('handL'); d=b-a
    for p,v in((a,d),(b,-d)): m.arrow([p+v*.12,p+v*(.20+.08*m.grow(.4))],size=.02)
def ahead(m):      # one curved arrow outside each elbow: from straight out to the side to where it points now
    g=m.grow(.6)
    for s in'RL':
        r=m.at('root'+s); q=[r+(m.at(f'arc{i}{s}')-r)*1.22 for i in range(7)]
        if np.linalg.norm((q[6]-q[0])*m.z)>.05: m.arrow(q[:max(3,round(7*g))],size=.024)
def front(m):      # in the calm loop, seen from in front: from the far elbow, clear of his body, the way he faces (from the near one it would lie across his chest)
    g=m.grow(.4); m.a*=1-sm(min(1.,max(0.,(m.at('shoL')[1]-m.at('elbL')[1]-.01)/.05)))      # gone once his elbows pass his shoulders: by then it would point at his face
    e=max((m.at('elb'+s) for s in'RL'),key=lambda q:-q[0]); s='R' if np.allclose(e,m.at('elbR')) else 'L'; v=m.at('fwd'+s)-e; m.arrow([e+v*.33,e+v*(.7+.9*g)])
def spine(m): q=np.array([m.at(f'back{i}') for i in(12,20,28,36,44)]); t=np.linspace(0,1,24); return np.array([np.polyval(np.polyfit(np.linspace(0,1,5),q[:,j],2),t) for j in(0,1)]).T
def hollow(m):      # the curve of his lower back, and which way it has gone from the pad
    q=spine(m); m.line(q,AMBER,w=.011); a,b=m.at('back20'),m.at('pad20'); m.arrow([b+(b-a)*.9,b+(a-b)*(.05+.45*m.grow(.5))],AMBER)
def flat(m): a,b=m.at('back12'),m.at('back44'); m.line([a,a+(b-a)*max(.03,m.grow(.6))],w=.011)      # his back along the pad again
MARKS.update({None:lambda m:None,'up':up,'down':down,'land':land,'pair':pair,'tall':tall,'soles':soles,'palms':palms,'ahead':ahead,'front':front,'hollow':hollow,'flat':flat}); ON.update(land='bk',pair='bk',tall='bk',soles='b',palms='bk',ahead='bk',front='bk',hollow='bk',flat='bk')
