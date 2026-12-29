# The chest-supported dumbbell row. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work', 'side' and 'behind' parts go from his arms hanging long (0) to the top of the row (1).
# He starts on the bench with the dumbbells in his hands: how he gets on and off isn't in the text, so it isn't shown.
BEATS=[
 B([('next',.3),('name',1.3),('works',3.26)],[('work','real',0,0,.5),('work','real',0,1,2.),('work','real',1,1,.7),('work','real',1,0,2.8),('work','real',0,0,.5)],[C(4.15,5.2,'Upper back'),('point',4.25,5.2,'backR',.55,-1.),C(5.25,6.5,'Lats'),('point',5.35,6.45,'lats2',1.,-.12)]),
 B([('kit',.35),('setup0',5.5)],[('hands','plain',1,1,1.8),('hands','plain',1,0,1.),('hands','plain',0,0,8.)],[C(.35,1.7,'Two dumbbells'),('pair',.45,1.7),C(1.75,5.3,'Bench','set to about 45°'),('tilt',2.9,5.3),C(5.5,7.9,'Chest down','head above the pad'),('point',5.9,7.9,'top',.5,1.),C(8.1,10.6,'The bench','holds you up'),('press',8.2,10.6)]),
 B([('setup1',.5)],[('feet','plain',0,1,1.),('feet','plain',1,1,2.5)],[C(.5,3.3,'Feet behind you','on the balls'),('balls',1.1,3.3)]),
 B([('setup2',.3)],[('hands','plain',1,1,4.6)],[C(.3,2.4,'Arms long','straight down'),('hang',.5,2.4),C(2.45,4.4,'Handles','turned halfway in'),('turned',2.6,4.4)]),
 B([('move0',.3)],[('behind','plain',0,0,.5),('behind','plain',0,1,2.),('behind','plain',1,1,2.9)],[C(.3,2.6,'Breathe out','drive your elbows back'),C(2.7,5.3,'Elbows','about 45° out'),('angle',2.8,5.3)]),
 B([('move1',.3)],[('side','plain',1,1,2.7),('blades','plain',0,1,.9),('blades','plain',1,1,1.8)],[C(.3,2.85,'Upper arms','in line with your body'),('inline',.7,2.6),C(3.2,5.3,'Shoulder blades','squeezed together'),('squeeze',3.7,5.3)]),
 B([('move2',.3)],[('work','plain',1,1,.4),('work','plain',1,0,3.2),('work','plain',0,0,.7)],[C(.3,4.1,'Lower','slowly, breathing in'),('lower',.5,3.4)]),
 B([('feel0',.5)],[('work','real',0,0,.5),('work','real',0,1,1.5),('work','real',1,1,1.6),('work','real',1,0,2.),('work','real',0,0,.2)],[C(.8,2.35,'Upper back'),('point',.95,2.35,'backR',.55,-1.),C(2.4,4.8,'Shoulders','the backs of them'),('point',2.5,3.7,'deltR',1.,-.35)]),
 B([('watch0',.4)],[('side','plain',0,0,1.2),('heave','plain',0,1,1.6),('heave','plain',1,1,1.),('heave','plain',1,0,1.2),('side','plain',0,1,1.7),('side','plain',1,1,.5)],[C(1.3,4.6,'Not this','chest off the pad',True),('gap',1.9,4.4),C(5.,7.2,'This','chest stays down'),('press',5.1,7.2)]),
 B([('remember',.1),('key',1.)],[('side','plain',1,0,2.9),('side','plain',0,0,.3),('home','plain',0,1,1.),('work','real',0,0,.5)],[C(1.,3.2,'Chest','glued to the bench'),('press',1.1,3.2)]),
]
REP=[('work','real',0,0,.7),('work','real',0,1,1.6),('work','real',1,1,.8),('work','real',1,0,3.),('work','real',0,0,.3)]      # hanging, up, a short squeeze at the top, slowly down; starts and ends hanging, so it joins the lesson and itself
REMIND=[('Chest','glued to the bench',.3,3.2,'press',.5),('Elbows back','about 45° out',.4,3.2,'elbow',.7),('Shoulder blades','squeezed together',1.6,3.6,'squeeze',2.2),('Lower','slowly',3.0,6.1,'lower',3.1),None]
SAME={'Chest':'key','Elbows back':'move0','Shoulder blades':'move1','Lower':'move2'}
def way(m,n,to,gap,least=.05):      # an arrow along what is left of its way, from gap in front of it; to: the last step (1) or the first (0)
    q=np.array(A(m.p)[n]); q=q[m.i:] if to else q[:m.i+1][::-1]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q*m.z,axis=0),axis=1))] if len(q)>1 else np.zeros(1)
    if l[-1]-gap<least: return
    m.arrow([[np.interp(x,l,q[:,j]) for j in(0,1)] for x in np.linspace(gap,l[-1],20)],a=min(1.,(l[-1]-gap-least)/.03))
def elbow(m): way(m,'elbR',1,.04)
def lower(m): way(m,'wR',0,.10)
def pair(m):      # a ring round each dumbbell
    for s in'RL': c=m.at('w'+s); m.line([c+np.array([np.cos(g),np.sin(g)])*.075*(1.25-.25*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,50)])
def tilt(m):      # how far the bench's back is raised: level, the pad's own line, and the angle between them, drawn just under the pad
    v=m.at('crv'); m.line([v,m.at('crh')],a=.75); m.line([v,m.at('crp')]); m.line([m.at(f'cra{i}') for i in range(9)],w=.006); m.P.text(m.at('crt')+[0,-.02],'45°',size=.04,anchor='m',a=m.a)
def press(m):      # where his chest and stomach lie on the pad
    a,b=m.at('padA'),m.at('padB'); c=(a+b)/2; g=m.grow(.5); m.line([c+(a-c)*g,c+(b-c)*g],w=.011)
def balls(m):
    for s in'RL': m.dot(m.at('ball'+s))
def hang(m):      # each arm straight down from its shoulder
    for s in'RL': a,b=m.at('sho'+s),m.at('w'+s); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
def turned(m):      # square across him, and where the handle points: halfway round
    for s in'RL': c=m.at('w'+s); m.line([c,m.at('hd0'+s)],a=.6); m.line([m.at('hdb'+s),m.at('hd5'+s)],w=.0095); m.line([c+(m.at(f'hd{i}'+s)-c)*.8 for i in range(6)],w=.006)
def angle(m):      # the line of his side, and the line of his upper arm
    for s in'RL': a,b,e=m.at('sho'+s),m.at('side'+s),m.at('elb'+s); m.line([a,a+(b-a)*.8],a=.75); m.line([a,e],w=.0095); m.dot(a,.010); m.dot(e,.012)
def inline(m):      # the line of his body, and his upper arm on it
    a,b,e=m.at('shoR'),m.at('sideR'),m.at('elbR'); m.line([a,a+(b-a)*1.1],a=.75); m.line([a,e],w=.0095); m.dot(a,.010); m.dot(e,.012)
def squeeze(m):      # each shoulder blade towards the other
    a,b=m.at('backR'),m.at('backL'); c=(a+b)/2
    for p in(a,b): d=p-c; m.arrow([c+d*1.25,c+d*(.62-.17*m.grow(.5))],size=.022)
def gap(m):      # from the pad to his chest, as far apart as they are
    a,b=m.at('chest'),m.at('chestS'); l=np.linalg.norm((b-a)*m.z)
    if m.p=='heave' and l>.05: m.arrow([(a+b)/2,b+(a-b)*.08],AMBER,a=min(1,(l-.05)/.04)); m.arrow([(a+b)/2,a+(b-a)*.08],AMBER,a=min(1,(l-.05)/.04))
MARKS.update({None:lambda m:None,'elbow':elbow,'lower':lower,'pair':pair,'tilt':tilt,'press':press,'balls':balls,'hang':hang,'turned':turned,'angle':angle,'inline':inline,'squeeze':squeeze,'gap':gap}); ON.update(elbow='bk',lower='bk',pair='bk',tilt='k',press='bk',balls='b',hang='bk',turned='bk',angle='bk',inline='bk',squeeze='b',gap='bk')
