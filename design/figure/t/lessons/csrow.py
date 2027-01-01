# The chest-supported dumbbell row. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work', 'side' and 'behind' parts go from his arms hanging long (0) to the top of the row (1).
# He starts on the bench with the dumbbells in his hands: how he gets on and off isn't in the text, so it isn't shown.
BEATS=[
 B([('next',.3),('name',1.3),('works',3.26)],[('work','real',0,0,.5),('work','real',0,1,2.),('work','real',1,1,.7),('work','real',1,0,2.8),('work','real',0,0,.5)],[C(4.15,5.2,'Upper back'),('land',4.25,5.2,'backL',-.55,-1.),C(5.25,6.5,'Lats'),('land',5.35,6.45,'lats2',-1.,.35)]),
 B([('kit',.35),('setup0',5.5)],[('hands','plain',1,1,1.6),('hands','plain',1,0,1.2),('hands','plain',0,0,8.)],[C(.35,1.7,'Two dumbbells'),('pair',.45,1.7),C(1.75,5.3,'Bench','raised about halfway'),('tilt',2.9,5.3),C(5.5,7.9,'Chest down','head above the pad'),('point',5.9,7.9,'top',.5,1.),C(8.1,10.6,'The bench','holds you up'),('press',8.2,10.6)]),
 B([('setup1',.5)],[('feet','plain',0,1,1.),('feet','plain',1,1,2.5)],[C(.5,3.3,'Feet behind you','heels up'),('balls',1.1,3.3)]),
 B([('setup2',.6)],[('feet','plain',1,0,.9),('side','plain',0,0,1.5),('hands','plain',0,1,1.1),('hands','plain',1,1,2.1)],[C(.6,2.5,'Arms long','straight down'),('hang',1.,2.3),C(2.9,5.4,'Handles','turned halfway in'),('turned',3.6,5.4)]),
 B([('move0',.3)],[('behind','plain',0,0,.5),('behind','plain',0,1,2.),('behind','plain',1,1,2.9)],[C(.3,2.6,'Breathe out','elbows back'),C(2.7,5.3,'Elbows','halfway to the side'),('angle',2.8,5.3)]),
 B([('move1',.3)],[('side','plain',1,1,2.35),('blades','plain',0,1,1.),('blades','plain',1,1,2.05)],[C(.3,2.55,'Upper arms','in line with your body'),('inline',.7,2.3),C(3.75,5.1,'Shoulder blades','squeezed together'),('squeeze',3.8,5.1)]),
 B([('move2',.3)],[('work','plain',1,1,.4),('work','plain',1,0,3.2),('work','plain',0,0,.7)],[C(.3,4.1,'Lower','slowly, breathing in'),('lower',.5,3.4)]),
 B([('feel0',.5)],[('work','real',0,0,.5),('work','real',0,1,1.5),('work','real',1,1,1.6),('work','real',1,0,2.),('work','real',0,0,.2)],[C(.8,2.35,'Upper back'),('land',.95,2.35,'backL',-.55,-1.),C(2.4,4.8,'Shoulders','the backs of them'),('delts',2.5,3.9)]),
 B([('watch0',.4)],[('side','plain',0,0,1.2),('heave','plain',0,1,1.6),('heave','plain',1,1,1.),('heave','plain',1,0,1.2),('side','plain',0,1,1.7),('side','plain',1,1,.5)],[C(1.3,4.6,'Not this','chest off the pad',True),('gap',1.9,4.4),C(5.,7.2,'This','chest stays down'),('press',5.1,7.2)]),
 B([('remember',.1),('key',1.)],[('side','plain',1,0,2.9),('side','plain',0,0,.3),('home','plain',0,1,1.),('work','real',0,0,.5)],[C(1.,3.2,'Chest','glued to the bench'),('press',1.1,3.2)]),
]
REP=[('work','real',0,0,.7),('work','real',0,1,1.6),('work','real',1,1,.8),('work','real',1,0,3.),('work','real',0,0,.3)]      # hanging, up, a short squeeze at the top, slowly down; starts and ends hanging, so it joins the lesson and itself
REMIND=[('Chest','glued to the bench',1.3,4.3,'press',1.8),('Elbows back','halfway to the side',.4,3.2,'elbow',.7),('Shoulder blades','squeezed together',1.6,3.6,'squeeze',2.2),('Lower','slowly',3.0,6.1,'lower',3.1),None]
SAME={'Chest':'key','Elbows back':'move0','Shoulder blades':'move1','Lower':'move2'}
def elbow(m):      # behind the near elbow, pushing it along its own path, gone as it gets there: ahead of it the arrow would lie on his back and seem to point at a muscle
    q=np.array(A(m.p)['elbR']); c=m.at('elbR'); d=(q[-1]-q[0])*m.z; d/=np.linalg.norm(d); left=np.linalg.norm((q[-1]-c)*m.z)
    if left>.008: m.arrow([c-d*.155/m.z,c-d*.045/m.z],a=min(1.,(left-.008)/.015))
def lower(m):
    c=m.at('wR'); left=m.i/m.last; left>0 and m.arrow([c+[.095,-.09],c+[.095,.005]],a=min(1.,left/.2))      # straight down beside the near dumbbell, on clear ground, while it has some way to go (the other goes out of sight behind him)
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.15/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def delts(m): c=m.at('deltR')+[-.006,-.012]; v=np.array([-.28,-1.])/np.hypot(.28,1.); m.arrow([c+v*.15/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # onto the back of the near shoulder, from behind him: from below his face it named the front
def pair(m):      # a ring round each dumbbell
    for s in'RL': c=m.at('w'+s); m.line([c+np.array([np.cos(g),np.sin(g)])*.075*(1.25-.25*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,50)])
def tilt(m):      # how far the bench's back is raised: level, the pad's own line, and the angle between them, drawn just under the pad
    v=m.at('crv'); m.line([v,m.at('crh')],a=.75); m.line([v,m.at('crp')]); m.line([v+(m.at(f'cra{i}')-v)*.5 for i in range(9)],w=.006); m.P.text(v+(m.at('cra2')-v)*.80+[0,-.02],'45°',size=.04,anchor='m',a=m.a)
def press(m):      # where his chest and stomach lie on the pad
    a,b=m.at('padA'),m.at('padB'); a,b=(b,a) if a[1]>b[1] else (a,b); g=m.grow(.5)
    if m.p!='work': b=a+(b-a)*.62; c=(a+b)/2; m.line([c+(a-c)*g,c+(b-c)*g],w=.011); return
    a,b,s,e,h=(x*m.z for x in(a,a+(b-a)*.76,m.at('shoR'),m.at('elbR'),m.at('wR'))); u=b-a; l=np.linalg.norm(u); o=.05/l; X=lambda p,q:p[0]*q[1]-p[1]*q[0]
    if X(u,s-a)*X(u,e-a)>0: s,e=e,h      # his forearm crosses it, not his upper arm
    k=X(s-a,e-s)/X(u,e-s)      # the near arm hangs in front of it, so only the stretch past the arm is marked, at his chest: it shows from halfway up
    x=min(1.,k-o)
    if x*l>.045: m.line([a/m.z,(a+u*x*g)/m.z],w=.011,a=min(1.,(x*l-.045)/.02))
def balls(m):
    for s in'RL': m.dot(m.at('ball'+s))
def hang(m): a,b=m.at('shoR'),m.at('wR'); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)      # his arm straight down from its shoulder
def turned(m):      # which way each handle points: halfway between across him and along him
    for s in'RL': c=m.at('w'+s); m.line([c+(m.at('hd5'+s)-c)*x*m.grow(.5) for x in(-1.,1.)],w=.0095)
def angle(m):      # the line of his side, and the line of his upper arm
    for s in'RL': a,b,e=m.at('sho'+s),m.at('side'+s),m.at('elb'+s); m.line([a,a+(b-a)*.8],a=.75); m.line([a,e],w=.0095); m.dot(a,.010); m.dot(e,.012)
def inline(m):      # his upper arm, and its line running on down his body
    a,e=m.at('shoR'),m.at('elbR'); m.line([e,a+(e-a)*2.7],a=.75); m.line([a,e],w=.0095); m.dot(a,.010); m.dot(e,.012)
def squeeze(m):      # each shoulder blade towards the other
    a,b=m.at('backR'),m.at('backL'); c=(a+b)/2
    if m.p=='work': v=(b-a)*m.z; v/=np.linalg.norm(v); [m.arrow([c+v*k*.115/m.z,c+v*k*(.035-.015*m.grow(.5))/m.z],size=.022) for k in(-1.,1.)]; return      # from his side they are too close together for the arrows to be drawn from blade to blade
    for p in(a,b): d=p-c; m.arrow([c+d*1.25,c+d*(.62-.17*m.grow(.5))],size=.022)
def gap(m):      # from the pad to his chest, as far apart as they are
    a,b=m.at('chest'),m.at('chestS'); l=np.linalg.norm((b-a)*m.z)
    if m.p=='heave' and l>.03: [m.arrow([(a+b)/2,p],AMBER,a=min(1,(l-.03)/.02),size=.017) for p in(a+(b-a)*.04,b+(a-b)*.04)]
MARKS.update({None:lambda m:None,'land':land,'delts':delts,'elbow':elbow,'lower':lower,'pair':pair,'tilt':tilt,'press':press,'balls':balls,'hang':hang,'turned':turned,'angle':angle,'inline':inline,'squeeze':squeeze,'gap':gap}); ON.update(elbow='bk',lower='bk',pair='bk',tilt='bk',land='bk',delts='bk',press='bk',balls='b',hang='bk',turned='bk',angle='bk',inline='bk',squeeze='b',gap='bk')
