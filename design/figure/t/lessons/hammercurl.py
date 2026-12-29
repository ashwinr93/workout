# The incline hammer curl. Read by lesson.py, which says what B, C, REPS, REMIND and the marks' m are. The 'work', 'feel', 'side' and 'face' parts curl the near arm from hanging (0) to the top (1), 'other' the other one; they take turns all through, since one rep is a curl with each.
# Every part is shown mirrored (~), like the incline press: his head to the right, so the words keep their corner. Nothing he does is one-sided, so nothing is lost.
# He starts sat on the bench with the dumbbells in his hands: how he picks them up isn't in the text, so it isn't shown.
BEATS=[
 B([('next',.3),('name',1.3),('works',2.95)],[('work~','real',1,0,1.3),('other~','real',0,1,1.1),('other~','real',1,0,1.2),('work~','real',0,1,1.3),('work~','real',1,1,.15),('work~','real',1,0,1.4),('work~','real',0,0,.55)],[C(3.75,4.75,'Biceps'),('land',3.85,4.75,'biR',.8,-.8),C(4.8,6.75,'Forearms'),('land',5.2,6.75,'foreR',.9,.2)]),
 B([('kit',.35),('setup0',5.1)],[('sit~','plain',0,0,5.3),('sit~','plain',0,1,2.3),('sit~','plain',1,1,.5)],[C(.35,1.7,'Dumbbells','one in each hand'),('pair',.45,1.7),C(1.75,4.9,'Steep bench','raised past halfway'),('tilt',2.6,4.9),C(5.1,7.9,'Sit back','feet flat on the floor'),('soles',6.,7.9)]),
 B([('setup1',.5)],[('go~','plain',0,1,1.),('press~','plain',0,0,.2),('press~','plain',0,1,1.4),('press~','plain',1,1,2.5)],[C(.5,4.9,'Shoulders back','pressed into the bench'),('into',1.2,4.9)]),
 B([('setup2',.4)],[('hang~','plain',0,1,1.),('side~','plain',0,0,4.6)],[C(.4,5.4,'Arms straight','a little behind you'),('plumb',1.2,5.4)]),
 B([('move0',.3),('move1',4.4)],[('work~','plain',0,0,.5),('work~','plain',0,1,2.6),('work~','plain',1,1,1.4),('work~','plain',1,0,4.),('work~','plain',0,0,.8)],[C(.3,4.2,'Curl one arm','breathing out, thumb up'),('path',.6,3.,1),C(4.4,9.1,'Lower slowly','breathing in, until the arm is straight'),('path',4.6,8.2,0)]),
 B([('move2',.2),('rep',2.3)],[('other~','plain',0,1,1.8),('other~','plain',1,1,.4),('other~','plain',1,0,2.2),('other~','plain',0,0,.4)],[C(.2,2.1,'Then the other'),('path',.25,1.7,1),C(2.3,4.6,'Take turns','one curl with each arm')]),
 B([('feel0',.6)],[('close~','plain',0,1,1.),('feel~','real',0,0,.4),('feel~','real',0,.52,1.5),('feel~','real',.52,0,2.3),('feel~','real',0,0,.3)],[C(1.1,2.7,'Upper arm','the front of it'),('land',1.2,2.7,'biR',-.9,-.5),C(2.75,5.3,'Forearm','along the top'),('land',3.1,5.3,'foreR',.9,.2)]),
 B([('watch0',.6)],[('side~','plain',0,0,.8),('heave~','plain',0,1,1.5),('heave~','plain',1,1,1.2),('heave~','plain',1,0,1.3),('side~','plain',0,1,1.8),('side~','plain',1,1,.5)],[C(1.,4.55,'Not this','swinging off the bench',True),('gap',1.4,4.4),C(4.9,7.1,'This','go lighter, back against the bench'),('lie',5.,7.1)]),
 B([('remember',.1),('key',1.)],[('face~','plain',0,0,.3),('face~','plain',0,1,1.6),('face~','plain',1,1,.2),('face~','plain',1,0,2.),('face~','plain',0,0,.2),('home~','plain',0,1,1.),('home~','plain',1,1,.3)],[C(1.,2.45,'Palms in','all the way up'),('palms',1.1,2.45),C(2.5,4.8,'Upper arms','keep them still'),('still',2.55,4.25)]),
]
def _rep(p): return[(p,'plain',0,0,.15),(p,'real',0,0,.55),(p,'real',0,1,1.7),(p,'real',1,1,.5),(p,'real',1,0,2.6),(p,'plain',0,0,.5)]      # its red comes on, which says whose turn it is; up, a moment at the top, slowly down until the arm is straight
REPS=[_rep('work~'),_rep('other~')]      # an even number of them, so the loop joins itself and the arms still take turns
REMIND=[('Upper arms','keep them still',.3,5.6,'still',.5),('Then the other',None,.3,3.,'path',.4,1),('Palms in','all the way up and down',.3,5.6,None,0),('Lower slowly','until the arm is straight',2.9,5.6,'path',3.,0),None,None]
SAME={'Upper arms':'key','Then the other':'move2','Palms in':'key','Lower slowly':'move1'}
def path(m,up):      # an arrow along what is left of the dumbbell's way
    q=np.array(A(m.p)['wL' if m.p.startswith('other') else 'wR']); q=q[m.i:] if up else q[:m.i+1][::-1]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q*m.z,axis=0),axis=1))] if len(q)>1 else np.zeros(1); gap,least=.075,.05
    if l[-1]-gap>least: m.arrow([[np.interp(x,l,q[:,j]) for j in(0,1)] for x in np.linspace(gap,l[-1],24)],a=min(1.,(l[-1]-gap-least)/.03))
def still(m): a,b=m.at('shoR'),m.at('elbR'); m.line([a,b],w=.0105); m.dot(a,.013); m.dot(b,.013)      # his upper arm, which stays where it is
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*(.15)/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def pair(m):      # a ring round each dumbbell; seen from the side they are one behind the other
    c=m.at('wR'); r=.085*(1.25-.25*m.grow(.4)); m.line([c+np.array([np.cos(g),np.sin(g)])*r/m.z for g in np.linspace(0,2*np.pi,60)])
def tilt(m):      # how far the bench's back is raised: level, the pad's own line, and the angle between them, drawn just under the pad
    v=m.at('hcv'); m.line([v,m.at('hch')],a=.75); m.line([v,m.at('hcp')]); m.line([m.at(f'hca{i}') for i in range(9)],w=.006); m.P.text(m.at('hct')+[0,-.02],'60°',size=.04,anchor='m',a=m.a)
def soles(m):      # the floor under his feet; one line, since the far foot's would cross the near foot
    c=m.at('soleR'); g=.01+.065*m.grow(.5); m.line([c-[g,-.008],c+[g,.008]],w=.0095)
def into(m):      # his shoulder and his ribs, back into the pad
    for i in(0,1): a,b=m.at(f'into{i}'),m.at(f'onto{i}'); m.arrow([a,a+(b-a)*(.55+.4*m.grow(.6))])
def plumb(m):      # his arm straight down from the shoulder, and the line of his side in front of it
    a,b,h=m.at('shoR'),m.at('wR'),m.at('hip'); m.line([a,a+(h-a)*.95],a=.7); m.line([a,b],w=.0105); m.dot(a,.013); m.dot(b,.013)
def palms(m): c=m.at('handR'); s=np.sign(m.at('chest')[0]-c[0]); m.arrow([c+[s*.055,0],c+[s*(.10+.045*m.grow(.4)),0]],size=.024)      # the way the palm faces: in, towards the middle of him
def trunk(m,q,col,a=1.): h=m.at('hip'); m.line([h,q],col,a=a); m.dot(q,.013,col,a)      # from his hip to his shoulder
def gap(m):      # white: where that line lies when his back is on the bench; amber: where it is now
    a,b=np.array(A(m.p)['shoR'][0]),m.at('shoR'); trunk(m,a,WHITE,.7)
    if m.p.startswith('heave'): trunk(m,b,AMBER,min(1.,np.linalg.norm((b-a)*m.z)/.03))
def lie(m): trunk(m,m.at('shoR'),WHITE)      # the same line, which now stays where it is
MARKS.update({None:lambda m:None,'path':path,'still':still,'land':land,'pair':pair,'tilt':tilt,'soles':soles,'into':into,'plumb':plumb,'palms':palms,'gap':gap,'lie':lie}); ON.update(path='bk',still='bk',land='bk',pair='bk',tilt='k',soles='b',into='bk',plumb='bk',palms='bk',gap='bk',lie='bk')
