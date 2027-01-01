# The incline push-up. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work' (nearly side-on, a little from above: the loop), 'rep' (from the side) and 'over' (from behind and above) parts go from the top, his arms long (0), to the bottom, his chest nearly at the edge (1).
# Parts: 'front' (as 'work', from the top to halfway down, with the fronts of his shoulders red), 'kit' (stood at the table), 'low' (the same at a lower bench), 'on' (his hands come to the edge, from in front), 'walk' (his feet walked back), 'rise' (close on his feet, up on to the toes), 'near' (close on his chest and the edge, from NEAR of the way down), 'sag' (the mistake).
NEAR=.6
CHEST_,TRI_,DELT_=(1.,-.1),(-1.,-.45),(-1.,-.25)      # the way each muscle's arrow comes in
BEATS=[
 B([('next',.3),('name',1.3),('works',2.75)],[('work','real',0,0,.5),('work','real',0,1,2.3),('work','real',1,1,.3),('work','real',1,0,2.),('work','real',0,0,.4)],[C(3.05,4.1,'Chest'),('land',3.1,4.1,'chest',*CHEST_),C(4.15,5.4,'Triceps','the backs of your arms'),('land',4.2,5.4,'triR',*TRI_)]),
 B([('kit',.35),('setup0',2.6)],[('kit','plain',0,0,6.1)],[C(.4,2.4,'A sturdy table','or a bench or counter'),('table',.5,2.4),C(2.6,5.9,'Sturdy',"it won't slide"),]),
 B([('setup1',.3)],[('rep','plain',0,0,1.7),('low','plain',0,0,1.6),('rep','plain',0,0,1.8)],[C(.35,1.6,'A higher one','to start'),('tall',.45,1.6),C(1.75,3.2,'A lower one','is harder'),('tall',1.8,3.2),C(3.35,5.,'A higher one','is easier'),('tall',3.4,5.)]),
 B([('setup2',.5)],[('on','plain',0,0,.4),('on','plain',0,1,1.9),('on','plain',1,1,2.4)],[C(.5,2.2,'Hands','on its edge'),C(2.35,3.45,'Under','your shoulders'),('under',2.4,4.6),C(3.55,4.6,'Not wider','easier on the shoulder')]),
 B([('setup3',.5)],[('walk','plain',0,1,3.5),('rise','plain',0,1,.9),('rise','plain',1,1,.7)],[C(.4,3.3,'Walk back','a few steps'),('back',.45,3.2),C(3.45,5.,'Up','on to your toes'),('heel',3.5,5.)]),
 B([('setup4',.3)],[('rep','plain',0,0,4.5)],[C(.35,1.6,'Brace','your stomach'),('point',.4,1.6,'iubelly',.4,.92),C(1.7,2.85,'Squeeze','your glutes'),('point',1.75,2.85,'iubum',-.9,-.45),C(2.95,4.4,'Held firm','from head to heels'),('straight',3.,4.4)]),
 B([('move0',.3)],[('rep','plain',0,0,.3),('rep','plain',0,NEAR,2.),('near','plain',0,1,1.3),('near','plain',1,1,1.4)],[C(.3,2.2,'Lower','breathing in'),('down',.4,2.2),C(2.4,4.9,'Nearly touching','chest to the edge'),('gap',3.2,4.9)]),
 B([('move1',.3)],[('over','plain',0,1,1.7),('over','plain',1,1,2.4)],[C(.35,1.8,'Elbows','angled back'),('angle',.8,4.),C(1.9,4.,'Angled back','spares your shoulders')]),
 B([('move2',.3)],[('rep','plain',1,1,.4),('rep','plain',1,0,2.2),('rep','plain',0,0,1.6)],[C(.35,2.5,'Push','breathing out'),('up',.5,2.4),C(2.6,4.1,'Arms straight','at the top'),('arm',2.65,4.1)]),
 B([('feel0',.4)],[('work','real',0,0,.4),('work','real',0,.5,1.2),('work','real',.5,0,1.1),('work','real',0,0,.3),('front','real',0,0,.3),('front','real',0,1,1.2),('front','real',1,1,.4)],[C(.5,1.6,'Chest'),('land',.55,1.6,'chest',*CHEST_),C(1.65,2.95,'Triceps','the backs of your arms'),('land',1.7,2.95,'triR',*TRI_),C(3.,4.4,'Shoulders','the fronts'),('land',3.05,4.4,'deltR',*DELT_)]),
 B([('watch0',.4)],[('sag','plain',0,0,.5),('sag','plain',0,1,1.3),('sag','plain',1,1,1.3),('sag','plain',1,0,1.2),('sag','plain',0,0,1.8)],[('sagging',.4,6.),C(.6,3.1,'Not this','hips sagging',True),C(3.4,6.,'This','squeeze and brace')]),
 B([('remember',.1),('key',1.)],[('rep','plain',0,0,.6),('rep','plain',0,1,2.1),('rep','plain',1,1,.4),('rep','plain',1,0,1.6),('rep','plain',0,0,.3)],[C(1.,4.9,'One straight line','from head to heels'),('straight',1.05,4.9)]),
]
REP=[('work','real',0,0,.9),('work','real',0,1,2.9),('work','real',1,1,.3),('work','real',1,0,1.6),('work','real',0,0,.4)]      # long arms, slowly down, up again; starts and ends at the top, so it joins the lesson and itself
REMIND=[('One straight line','from head to heels',.3,4.2,'straight',.4),('Lower','chest near the edge',.9,4.1,None,99),('Elbows','angled back',1.2,4.6,None,99),('Push','to straight arms',4.,5.9,None,99),None]
SAME={'One straight line':'key','Lower':'move0','Elbows':'move1','Push':'move2'}
UPBACK=(-.62,-.78)      # square to his back, away from him: right and down, so up and to the left
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.19/m.z,c+v*(.07-.045*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def table(m): c=m.at('iupress'); v=np.array([.5,-.87]); m.arrow([c+v*.20/m.z,c+v*(.07-.045*m.grow(.4))/m.z])      # at the top of the table
def tall(m):      # how high its edge is, from the floor
    a,b=m.at('iutallF'),m.at('iutall'); g=max(.15,m.grow(.5)); m.line([a-[.03,0],a+[.03,0]]); m.arrow([a,a+(b-a)*g])
def under(m):      # from each shoulder down to its hand
    for s in'RL': a,b=m.at('sho'+s),m.at('hand'+s); m.line([a,a+(b-a)*max(.1,m.grow(.5))],a=.8,w=.007); m.dot(a,.012); m.dot(b,.012)
def back(m): h=[m.at(n) for n in('heelR','heelL')]; c=min(h,key=lambda q:q[0]); y=max(q[1] for q in h)+.06; m.arrow([[c[0]+.05,y],[c[0]-.065*m.grow(.4),y]])      # along the floor, in front of his feet and out behind them
def heel(m): c=m.at('heelR')+[-.05,.05]; m.arrow([c,c-[0,.06+.10*m.grow(.5)]])
def down(m): v=np.array(UPBACK); c=m.reach(m.at('shoR')*.6+m.at('iuhip')*.4,v,.03); m.arrow([c+v*.15/m.z,c])      # down on to his upper back, going down with it
def up(m): v=np.array(UPBACK); c=m.reach(m.at('shoR'),v,.03); m.arrow([c,c+v*(.05+.10*m.grow(.4))/m.z])
def gap(m): c=m.at('chest')+[.006,-.008]; v=np.array([.96,-.27]); m.arrow([c+v*.17/m.z,c+v*.05*(1-m.grow(.4))/m.z])      # on to the front of his chest, from the open ground between his face and his hands: from under the edge it named his stomach
def arm(m): a,b=m.at('shoR'),m.at('wriR'); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)      # a straight line from his shoulder to his wrist
def angle(m):      # along each upper arm, from the shoulder and on past the elbow: back and out, not straight out to the side
    for s in'RL': a,e=m.at('sho'+s),m.at('elb'+s); m.dot(a,.010); m.arrow([a,a+(e-a)*(1+.5*m.grow(.5))])
def straight(m): a,b=m.at('iuhead'),m.at('iuheel'); m.line([a,b],w=.0095); m.dot(a,.012); m.dot(b,.012)
def sagging(m):      # the straight line stays where it was; his hips leave it
    a,b=m.at('iuhead',0),m.at('iuheel',0); m.line([a,b]); m.dot(a,.012); m.dot(b,.012); g=sm((m.i/m.last-.25)*2.5); h=m.at('iuhip')
    if g>0: m.line([m.at('iusho'),h,m.at('iuank')],AMBER,.0095,g); m.dot(h,.013,AMBER,g)
MARKS.update(land=land,table=table,tall=tall,under=under,back=back,heel=heel,down=down,up=up,gap=gap,arm=arm,angle=angle,straight=straight,sagging=sagging); MARKS[None]=lambda m:None
ON.update(land='bk',table='bk',tall='bk',under='bk',gap='bk',arm='bk',angle='bk',straight='bk',sagging='bk')
EVEN=('walk',)      # one pace: eased in and out, the steps in the middle would be hurried
