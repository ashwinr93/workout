# The push-up, on the floor. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work' (low, from his front corner, the muscles red: the loop), 'feel' (the same, close), 'front' (from ahead, the fronts of his shoulders red: from his front corner they were a thin strip), 'arms' (from behind his near side, where the backs of his arms are whole: from in front they were a small triangle by the elbow), 'rep' (from the side) and 'over' (from above, his head to the right as in every other view: from above his head he was upside down) parts go from the top, his arms long (0), to the bottom, his chest nearly at the floor (1).
# Parts: 'fours' (on hands and knees, from his front corner), 'back' (one foot back, then the other), 'head' (close on his head at the top), 'near' (close on his chest and the floor, from NEAR of the way down), 'pike' (the mistake).
NEAR=.6
CHEST_,TRI_,DELT_=(.25,1.),(1.,.42),(-1.,-.45)      # the way each muscle's arrow comes in
BEATS=[
 B([('next',.3),('name',1.3),('works',2.5)],[('work','real',1,1,.5),('work','real',1,0,2.1),('work','real',0,0,1.35),('arms','real',0,0,.15),('arms','real',0,.7,1.7)],[C(2.8,3.95,'Chest'),('land',2.85,3.95,'chest',*CHEST_),C(4.,5.6,'Triceps','the backs of your arms'),('land',4.05,5.6,'triR',*TRI_,.155)]),
 B([('setup0',.3)],[('fours','plain',0,0,5.)],[C(.35,1.35,'On all fours'),C(1.4,2.75,'Hands','under your shoulders'),('under',1.45,4.8),C(2.85,4.8,'Not wider','easier on the shoulder')]),
 B([('setup1',.3)],[('back','plain',0,0,.2),('back','plain',0,1,3.2),('back','plain',1,1,1.9)],[C(.35,3.2,'Step back','one foot, then the other'),('back',.45,3.1),C(3.35,5.2,'Straight','from head to heels'),('straight',3.4,5.2)]),
 B([('setup2',.3)],[('rep','plain',0,0,4.6)],[C(.35,1.6,'Brace','your stomach'),('point',.4,1.6,'fpubelly',.1,1.),C(1.7,2.85,'Squeeze','your glutes'),('point',1.75,2.85,'fpubum',-.1,-1.),C(2.95,4.5,'Body held firm','from head to heels'),('straight',3.,4.5)]),
 B([('setup3',.3)],[('head','plain',0,0,4.)],[C(.35,1.75,'Head','in line with your body'),('inline',.4,1.75),C(1.85,3.9,'Eyes','on the floor'),('gaze',1.9,3.9)]),
 B([('move0',.3)],[('rep','plain',0,0,.3),('rep','plain',0,NEAR,1.8),('near','plain',0,1,1.4),('near','plain',1,1,1.4)],[C(.3,2.,'Lower','breathing in'),('down',.4,2.),C(2.2,4.8,'As low as you can','with good form'),('down',2.3,4.8)]),
 B([('move1',.3)],[('over','plain',0,0,.2),('over','plain',0,1,1.8),('over','plain',1,1,2.6)],[C(.35,2.1,'Elbows','angled back'),('tuck',1.5,4.5),C(2.2,4.5,'Not flared out','spares the shoulder')]),
 B([('move2',.3)],[('rep','plain',1,1,.4),('rep','plain',1,0,2.2),('rep','plain',0,0,1.5)],[C(.35,2.5,'Push','breathing out'),('up',.5,2.4),C(2.6,4.,'Arms straight','at the top'),('arm',2.65,4.)]),
 B([('feel0',.4)],[('feel','real',0,0,.2),('feel','real',0,.5,1.5),('arms','real',.5,0,1.3),('front','real',0,.4,1.3),('front','real',.4,.4,.6)],[C(.5,1.65,'Chest'),('land',.55,1.65,'chest',*CHEST_),C(1.7,2.95,'Triceps','the backs of your arms'),('land',1.75,2.95,'triR',*TRI_,.155),C(3.05,4.7,'Shoulders','the fronts'),('land',3.1,4.7,'deltR',*DELT_),('land',3.1,4.7,'deltL',-DELT_[0],DELT_[1])]),
 B([('watch0',.4)],[('pike','plain',0,0,.6),('pike','plain',0,1,1.5),('pike','plain',1,1,1.2),('pike','plain',1,0,1.4),('pike','plain',0,0,1.6)],[('piking',.4,6.3),C(.6,3.25,'Not this','hips piking up',True),C(3.5,6.3,'This','in line with shoulders')]),
 B([('remember',.1),('key',1.)],[('rep','plain',0,0,.6),('rep','plain',0,1,2.1),('rep','plain',1,1,.4),('rep','plain',1,0,1.6),('rep','plain',0,0,.3)],[C(1.,4.9,'Hips in line',"don't let them sag"),('straight',1.05,4.9)]),
]
REP=[('work','real',0,0,.9),('work','real',0,1,2.9),('work','real',1,1,.3),('work','real',1,0,1.6),('work','real',0,0,.4)]      # long arms, slowly down, up again; starts and ends at the top, so it joins the lesson and itself
REMIND=[('Hips in line',"don't let them sag",.3,4.2,'straight',.4),('As low as you can','with good form',.9,4.1,None,99),('Elbows','angled back',1.2,4.6,None,99),('Push','to straight arms',4.,5.9,None,99),None]
SAME={'Hips in line':'key','As low as you can':'move0','Elbows':'move1','Push':'move2'}
def land(m,n,x,y,far=.19): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*far/m.z,c+v*(.07-.045*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def under(m):      # from each shoulder straight down to its hand
    for s in'RL': a,b=m.at('sho'+s),m.at('hand'+s); m.line([a,a+(b-a)*max(.1,m.grow(.5))],a=.85,w=.007); m.dot(a,.012); m.dot(b,.012)
def back(m): h=[m.at(n) for n in('heelR','heelL')]; x=min(q[0] for q in h); y=max(q[1] for q in h)+.13; m.arrow([[x+.15,y],[x+.15-.15*m.grow(.4),y]])      # along the floor in front of his feet, the way they go
def straight(m): a,b=m.at('fpuhead'),m.at('fpuheel'); m.line([a,b],w=.0095); m.dot(a,.012); m.dot(b,.012)
def inline(m): a,b=m.at('fpuhead'),m.at('fpuheel'); b=a+(b-a)*.38; m.line([b,b+(a-b)*max(.1,m.grow(.5))],w=.0095); m.dot(a,.012); m.dot(b,.012)      # the top of that line: his back, and on through his head
def gaze(m): a,b=m.at('fpueye'),m.at('fpueyeF'); m.arrow([a+(b-a)*.12,a+(b-a)*(.2+.72*m.grow(.5))])      # from his eyes to the floor
def down(m): c=m.reach(m.at('fpusho'),(0.,-1.),.03); v=np.array([0.,1.]); m.arrow([c-v*.15/m.z,c])      # at his upper back, going down with him
def up(m): c=m.reach(m.at('fpusho'),(0.,-1.),.03); v=np.array([0.,1.]); m.arrow([c,c-v*(.05+.10*m.grow(.4))/m.z])
def arm(m): a,b=m.at('shoR'),m.at('wriR'); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
def tuck(m):      # at the outside of each elbow, in and back toward his side. Not along the upper arms: that read as elbows going out (the wall push-up)
    h=m.at('fpuhead')-m.at('fpuhip'); h=h/np.hypot(*h)
    for s,o in('RL','LR'): e=m.at('elb'+s); x=e-m.at('elb'+o); x=x/np.hypot(*x); v=x*.85+h*.55; v=v/np.hypot(*v); c=m.reach(e,v,.016); m.arrow([c+v*.11/m.z,c+v*.11*(1-m.grow(.4))*.8/m.z])
def piking(m):      # the straight line stays where it was; his hips leave it
    a,b=m.at('fpuhead',0),m.at('fpuheel',0); m.line([a,b]); m.dot(a,.012); m.dot(b,.012); g=sm((m.i/m.last-.25)*2.5); h=m.at('fpuhip')
    if g>0: m.line([m.at('fpusho'),h,m.at('fpuank')],AMBER,.0095,g); m.dot(h,.013,AMBER,g)
MARKS.update(land=land,under=under,back=back,straight=straight,inline=inline,gaze=gaze,down=down,up=up,arm=arm,tuck=tuck,piking=piking); MARKS[None]=lambda m:None
ON.update(land='bk',under='bk',gaze='bk',arm='bk',straight='bk',inline='bk',piking='bk')
EVEN=('back',)      # one pace: eased in and out, the steps in the middle would be hurried
