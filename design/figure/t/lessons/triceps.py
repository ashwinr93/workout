# The floor triceps extension. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work', 'side', 'angle', 'feel' and 'top' parts bend the elbows from long arms (0) to a little past a right angle (1).
# Every part is shown mirrored (~), like the floor press: his head to the right, so the words keep their corner. Both sides of him do the same, so nothing is lost.
BEATS=[
 B([('next',.3),('name',1.3),('works',3.2)],[('work~','real',0,0,.4),('work~','real',0,1,2.2),('work~','real',1,1,.4),('work~','real',1,0,1.8),('work~','real',0,0,1.2)],[C(3.6,5.7,'Triceps','back of your upper arms'),('land',3.8,5.7,'triR',.35,.94)]),
 B([('kit',.35),('setup0',1.9)],[('round~','plain',0,0,1.6),('round~','plain',0,1,1.),('sit~','plain',0,1,2.6),('take~','plain',0,1,1.),('take~','plain',1,1,.5)],[C(.35,1.8,'Two dumbbells'),('pair',.45,1.6),C(1.9,4.6,'Lie back','knees bent, feet flat'),C(4.7,6.5,'One dumbbell','in each hand')]),
 B([('setup1',.4)],[('lift~','plain',0,1,1.3),('up~','plain',0,1,1.7),('palm~','plain',0,1,.9),('palm~','plain',1,1,1.7)],[C(.4,2.8,'Press up','over your chest'),C(2.9,5.4,'Palms','facing each other'),('palms',3.95,5.4)]),
 B([('setup2',.4)],[('back~','plain',0,0,.5),('back~','plain',0,1,1.7),('back~','plain',1,1,2.4)],[C(.4,2.2,'Tip your arms','back a little'),C(2.3,4.4,'Weights','over your eyes'),('eyes',2.4,4.4)]),
 B([('move0',.4)],[('work~','plain',0,0,1.1),('work~','plain',0,1,2.8),('behind~','plain',0,1,1.),('behind~','plain',1,1,1.1)],[C(.4,2.8,'Bend your elbows','upper arms stay still'),('still',.8,2.8),C(2.9,5.9,'Lower','beside your head')]),
 B([('move1',.4)],[('angle~','plain',.45,1,1.7),('angle~','plain',1,1,3.2)],[C(1.5,4.7,'Stop','a little past a right angle'),('corner',1.7,4.7)]),
 B([('move2',.4)],[('work~','plain',1,1,.5),('work~','plain',1,0,2.),('work~','plain',0,0,1.2)],[C(.4,3.5,'Straighten','breathing out'),('path',.5,2.2,0)]),
 B([('feel0',.7)],[('near~','plain',0,1,1.),('feel~','real',0,0,.4),('feel~','real',0,1,1.9),('feel~','real',1,0,1.8),('feel~','real',0,0,.2)],[C(1.1,5.1,'Back of the arms','above the elbow'),('land',1.3,5.1,'triR',.35,.94)]),
 B([('watch0',.4)],[('side~','plain',0,0,.6),('drift~','plain',0,1,2.2),('drift~','plain',1,1,1.2),('drift~','plain',1,0,1.3),('side~','plain',0,1,2.),('side~','plain',1,1,1.1)],[C(.7,4.,'Not this','upper arms drifting back',True),('gap',.8,4.),C(5.2,8.2,'This','upper arms stay still'),('lie',5.2,8.2)]),
 B([('remember',.1),('key',1.)],[('top~','plain',0,0,.4),('top~','plain',0,1,2.2),('top~','plain',1,1,.5),('top~','plain',1,0,1.7),('home~','plain',0,1,1.3),('home~','plain',1,1,.4)],[C(1.,4.1,'Elbows','tucked in'),('tuck',1.8,4.1)]),
]
REP=[('work~','real',0,0,.7),('work~','real',0,1,3.),('work~','real',1,1,.3),('work~','real',1,0,1.8),('work~','real',0,0,.4)]      # long arms, slowly down, up again; starts and ends long, so it joins the lesson and itself
REMIND=[('Elbows','tucked in',.3,5.,'elbows',.6),('Upper arms','keep them still',.3,5.6,'still',.6),('Lower','beside your head',.4,4.,None,0),('Straighten','breathing out',3.9,5.9,'path',4.,0),None]
SAME={'Elbows':'key','Upper arms':'watch0','Lower':'move0','Straighten':'move2'}
def path(m,down):      # an arrow along what is left of the near dumbbell's way
    q=np.array(A(m.p)['wR']); q=q[m.i:] if down else q[:m.i+1][::-1]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q*m.z,axis=0),axis=1))] if len(q)>1 else np.zeros(1); gap,least=.08,.04
    if l[-1]-gap>least: m.arrow([[np.interp(x,l,q[:,j]) for j in(0,1)] for x in np.linspace(gap,l[-1],24)],a=min(1.,(l[-1]-gap-least)/.03))
def bar(m,a,b,col=WHITE,a_=1.): m.line([a,b],col,.0105,a_); m.dot(a,.013,col,a_); m.dot(b,.013,col,a_)
def still(m): bar(m,m.at('shoR'),m.at('elbR'))      # his upper arm, which stays where it is
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*(.15)/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def pair(m):      # a ring round each dumbbell
    for s in'RL': c=m.at('w'+s); r=np.array([.062,.098])*(1.25-.25*m.grow(.4)); m.line([c+np.array([np.cos(g),np.sin(g)])*r for g in np.linspace(0,2*np.pi,50)])
def palms(m):      # the way each palm faces, drawn in the open just above the hand: between the hands there is no room beside the dumbbells, and tips that nearly meet ask him to push the weights together
    a,b=m.at('handR'),m.at('handL'); d=(b-a)*m.z; d/=np.linalg.norm(d); up=np.array([0,-.092])
    for p,v in((a,d),(b,-d)): m.arrow([p+(up-v*.015)/m.z,p+(up+v*(.03+.045*m.grow(.4)))/m.z],size=.024)
def eyes(m):      # straight up from his eyes to between the weights
    e=m.at('eyes'); t=(m.at('wR')+m.at('wL'))/2; m.dot(e,.013); m.line([e+(t-e)*.06,e+(t-e)*(.06+.84*m.grow(.5))])
def corner(m):      # his upper arm and forearm, and where a right angle would have put the forearm: he has gone a little past it
    s,e,w=m.at('shoR'),m.at('elbR'),m.at('wriR'); u=(s-e)*m.z; u/=np.linalg.norm(u); v=(w-e)*m.z; f=v-(v@u)*u; f/=np.linalg.norm(f); q=e+f*.27*m.grow(.5)/m.z; m.line([e,q],w=.007,a=.85); m.line([s,e,w],w=.0105); m.P.text(q+f*.035/m.z+[0,-.012],'90°',size=.045,anchor='l',a=m.a)
def gap(m):      # white: where his upper arm belongs; amber: where it has gone
    a,s,b=np.array(A('side~')['elbR'][0]),m.at('shoR'),m.at('elbR'); bar(m,s,a,WHITE,.8)
    if m.p.startswith('drift'): bar(m,s,b,AMBER,min(1.,np.linalg.norm((b-a)*m.z)/.03))
def lie(m): still(m)
def tuck(m):      # his elbows, held in from both sides
    a,b=m.at('elbR'),m.at('elbL'); d=(b-a)*m.z; d/=np.linalg.norm(d)
    for p,v in((a,d),(b,-d)): m.arrow([p-v*.16/m.z,p-v*(.09-.015*m.grow(.4))/m.z])
def elbows(m):      # a ring on each elbow: from the side he trains beside, arrows pushing them in would lie over his head
    for s in'RL': c=m.at('elb'+s); m.line([c+np.array([np.cos(g),np.sin(g)])*.05*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,50)])
MARKS.update({None:lambda m:None,'path':path,'still':still,'land':land,'pair':pair,'palms':palms,'eyes':eyes,'corner':corner,'gap':gap,'lie':lie,'tuck':tuck,'elbows':elbows}); ON.update(path='bk',still='bk',land='bk',pair='bk',palms='bk',corner='bk',gap='bk',lie='bk',eyes='bk',elbows='bk')
