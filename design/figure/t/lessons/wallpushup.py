# The wall push-up. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work' (past the edge of the wall, the muscles red: the loop), 'feel' (the same, close), 'front' (that, with the fronts of his shoulders red), 'rep' (from the side) and 'over' (from behind and above) parts go from the top, his arms long (0), to the bottom, his face nearly at the wall (1).
# Parts: 'on' (stood at arm's length, then his hands on the wall), 'stand' (the start of that, from behind), 'hands' (the end of it, from behind and above), 'step' (one foot back, then the other), 'near' (close on his chest and the wall, from NEAR of the way in), 'dip' (the mistake).
NEAR=.6
CHEST_,TRI_,DELT_=(1.,-.55),(-1.,.25),(-1.,-.6)      # the way each muscle's arrow comes in
BEATS=[
 B([('next',.3),('name',1.3),('works',2.6)],[('work','real',0,0,.5),('work','real',0,1,2.5),('work','real',1,1,.5),('work','real',1,0,1.9),('work','real',0,0,.3)],[C(2.9,4.05,'Chest'),('land',2.95,4.05,'chestR',*CHEST_,.14),C(4.1,5.5,'Triceps','the backs of your arms'),('land',4.15,5.5,'triR',*TRI_)]),
 B([('kit',.35),('setup0',1.75)],[('on','plain',0,0,3.9),('stand','plain',0,0,1.9)],[C(.35,1.65,'A wall','is all you need'),C(1.8,3.8,"Arm's length",'from the wall'),('length',1.9,3.8),C(3.95,5.7,'Feet','hip-width apart'),('hips',4.,5.7)]),
 B([('setup1',.3)],[('on','plain',0,0,.2),('on','plain',0,1,1.6),('on','plain',1,1,.6),('hands','plain',0,0,2.2)],[C(.35,2.3,'Hands flat','at chest height'),C(2.45,4.5,'Hands','shoulder-width apart'),('under',2.5,4.5)]),
 B([('setup2',.3)],[('step','plain',0,0,.2),('step','plain',0,1,2.8),('step','plain',1,1,2.)],[C(.35,2.9,'A small step back','one foot, then the other'),('back',.45,2.9),C(3.05,4.9,'Further back','makes it harder'),('farther',3.1,4.9)]),
 B([('setup3',.3)],[('rep','plain',0,0,4.6)],[C(.35,1.6,'Brace','your stomach'),('point',.4,1.6,'wpubelly',.95,.1),C(1.7,2.85,'Squeeze','your glutes'),('point',1.75,2.85,'wpubum',-1.,-.1),C(2.95,4.5,'Body held firm','from head to heels'),('straight',3.,4.5)]),
 B([('move0',.3)],[('rep','plain',0,0,.3),('rep','plain',0,NEAR,1.8),('near','plain',0,1,1.3),('near','plain',1,1,1.4)],[C(.3,2.,'Bend your arms','breathing in'),('lean',.4,2.),C(2.2,4.7,'Chest close','to the wall'),('gap',2.8,4.7)]),
 B([('move1',.3)],[('over','plain',0,0,.2),('over','plain',0,1,1.8),('over','plain',1,1,2.6)],[C(.35,2.1,'Elbows','close to your sides'),('tuck',1.5,4.5),C(2.2,4.5,'Not out wide','spares the shoulder')]),
 B([('move2',.3)],[('rep','plain',1,1,.4),('rep','plain',1,0,2.2),('rep','plain',0,0,1.5)],[C(.35,2.5,'Push away','breathing out'),('away',.5,2.4),C(2.6,4.,'Arms straight','at the top'),('arm',2.65,4.)]),
 B([('feel0',.4)],[('feel','real',0,0,.2),('feel','real',0,.65,1.6),('feel','real',.65,.35,1.1),('front','real',.35,.65,1.),('front','real',.65,.65,.9)],[C(.5,1.65,'Chest'),('land',.55,1.65,'chestR',*CHEST_),C(1.7,2.95,'Triceps','the backs of your arms'),('land',1.75,2.95,'triR',*TRI_),C(3.05,4.7,'Shoulders','the fronts'),('land',3.1,4.7,'deltR',*DELT_)]),
 B([('watch0',.4)],[('dip','plain',0,0,.6),('dip','plain',0,1,1.4),('dip','plain',1,1,1.3),('dip','plain',1,0,1.3),('dip','plain',0,0,1.8)],[('dipping',.4,6.3),C(.6,3.25,'Not this','hips dipping in',True),C(3.5,6.3,'This','squeeze and brace')]),
 B([('remember',.1),('key',1.)],[('rep','plain',0,0,.6),('rep','plain',0,1,2.1),('rep','plain',1,1,.4),('rep','plain',1,0,1.6),('rep','plain',0,0,.3)],[C(1.,4.9,'One straight line','from head to heels'),('straight',1.05,4.9)]),
]
REP=[('work','real',0,0,.9),('work','real',0,1,2.9),('work','real',1,1,.3),('work','real',1,0,1.6),('work','real',0,0,.4)]      # long arms, slowly in, out again; starts and ends at the top, so it joins the lesson and itself
REMIND=[('One straight line','from head to heels',.3,4.2,'straight',.4),('Chest close','to the wall',.9,4.1,None,99),('Elbows','close to your sides',1.2,4.6,None,99),('Push','to straight arms',4.,5.9,None,99),None]
SAME={'One straight line':'key','Chest close':'move0','Elbows':'move1','Push':'move2'}
SHADE=('stand','hands','over')      # the wall is behind the words
def land(m,n,x,y,far=.19): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*far/m.z,c+v*(.07-.045*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def length(m): a,b=m.at('wpuarmA'),m.at('wpuarmB'); m.arrow([a,a+(b-a)*max(.25,m.grow(.6))])      # from his shoulder straight to the wall: the length of his arm
def hips(m):      # from each hip down to its heel
    for s in'RL': a,b=m.at('hip'+s),m.at('ank'+s); m.line([a,a+(b-a)*max(.1,m.grow(.5))],a=.85,w=.007); m.dot(a,.012); m.dot(b,.012)
def under(m):      # from each shoulder to its hand
    for s in'RL': a,b=m.at('sho'+s),m.at('hand'+s); m.line([a,a+(b-a)*max(.1,m.grow(.5))],a=.85,w=.007); m.dot(a,.012); m.dot(b,.012)
def back(m): h=[m.at(n) for n in('heelR','heelL')]; x=min(q[0] for q in h); y=max(q[1] for q in h)+.045; m.arrow([[x+.10,y],[x+.10-.15*m.grow(.4),y]])      # along the floor, in front of his feet and out behind them
def farther(m): h=[m.at(n) for n in('heelR','heelL')]; x=min(q[0] for q in h); y=max(q[1] for q in h)+.02; m.arrow([[x-.03,y],[x-.03-.13*max(.3,m.grow(.6)),y]])      # on behind his heels: where a bigger step would take him
def lean(m): c=m.reach(m.at('wpusho'),(-1.,.1),.03); v=np.array([-1.,.1]); m.arrow([c+v*.15/m.z,c])      # at his upper back, going in with him
def away(m): c=m.reach(m.at('wpusho'),(-1.,.1),.03); v=np.array([-1.,.1]); m.arrow([c,c+v*(.05+.10*m.grow(.4))/m.z])
def gap(m): a,b=(m.at(n)*.42+m.at(k)*.58 for n,k in(('chest','wpufront'),('chestW','wpufrontW'))); d=b-a; m.arrow([a+d*.1,a+d*(.3+.32*m.grow(.5))],size=.022)      # from the front of his chest toward the wall, in the gap over his forearms
def arm(m): a,b=m.at('shoR'),m.at('wriR'); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
def tuck(m):      # at the outside of each elbow, in toward his side. Not along the upper arms: pointing down and out, that read as elbows going out
    for s in'RL': e=m.at('elb'+s); x=np.sign((e-m.at('wpusho'))[0]); c=m.reach(e,(x,0.),.016); v=np.array([x,0.]); m.arrow([c+v*.086/m.z,c+v*.086*(1-m.grow(.4))*.8/m.z])
def straight(m): a,b=m.at('wpuhead'),m.at('wpuheel'); m.line([a,b],w=.0095); m.dot(a,.012); m.dot(b,.012)
def dipping(m):      # the straight line stays where it was; his hips leave it
    a,b=m.at('wpuhead',0),m.at('wpuheel',0); m.line([a,b]); m.dot(a,.012); m.dot(b,.012); g=sm((m.i/m.last-.25)*2.5); h=m.at('wpuhip')
    if g>0: m.line([m.at('wpusho'),h,m.at('wpuank')],AMBER,.0095,g); m.dot(h,.013,AMBER,g)
MARKS.update(land=land,length=length,hips=hips,under=under,back=back,farther=farther,lean=lean,away=away,gap=gap,arm=arm,tuck=tuck,straight=straight,dipping=dipping); MARKS[None]=lambda m:None
ON.update(land='bk',length='bk',hips='bk',under='bk',gap='bk',arm='bk',straight='bk',dipping='bk')
EVEN=('step',)      # one pace: eased in and out, the steps in the middle would be hurried
