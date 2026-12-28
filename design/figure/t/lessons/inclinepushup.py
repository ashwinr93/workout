# The incline push-up. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' part goes from the top, his arms long (0), to the bottom, his chest nearly at the edge (1).
CHEST_,TRI_,DELT_=(1.,.12),(-1.,-.35),(.2,-1.)      # the way each muscle's arrow comes in
BEATS=[
 B([('next',.4),('name',1.4),('sets',2.9),('target',4.1),('rest',5.65)],[('rep','plain',0,0,1.),('rep','plain',0,1,2.8),('rep','plain',1,1,.3),('rep','plain',1,0,1.7),('rep','plain',0,0,.8),('turn','plain',0,1,1.3)]),
 B([('works',.35)],[('work','real',0,0,2.6),('work','real',0,1,1.9),('work','real',1,1,.2),('work','real',1,0,1.7),('work','real',0,0,.3)],[C(.5,1.75,'Chest'),('land',.7,1.75,'chest',*CHEST_),C(1.85,3.9,'Triceps','the backs of your arms'),('land',1.9,3.9,'triR',*TRI_)]),
 B([('kit',.35),('setup0',2.6)],[('turn','plain',1,1,4.9),('turn','plain',1,0,1.2)],[C(.4,2.4,'A sturdy table','or a bench, or a counter'),C(2.6,5.8,'Sturdy',"it won't slide"),('stands',3.,4.9)]),
 B([('setup1',.3)],[('rep','plain',0,0,1.9),('low','plain',0,0,2.2),('rep','plain',0,0,1.9)],[C(.3,1.85,'A higher one','to start'),('weight',.7,1.85,.35),C(2.2,4.05,'A lower one','more of your weight'),('weight',2.4,4.05,.49),C(4.4,6.,'A higher one','less of your weight'),('weight',4.55,6.,.35)]),
 B([('setup2',.6)],[('on','plain',0,0,.6),('on','plain',0,1,1.9),('wide','plain',0,0,.8),('wide','plain',0,1,1.2),('wide','plain',1,1,.9),('wide','plain',1,0,1.1),('wide','plain',0,0,.9)],[C(.6,2.2,'Hands','on its edge'),C(2.3,3.3,'Under','your shoulders'),('under',2.4,3.4),C(3.5,5.4,'Not wider','it strains the shoulder',True),('under',4.4,5.5,True),C(5.9,7.3,'Under','your shoulders'),('under',6.4,7.4)]),
 B([('setup3',1.8)],[('side','plain',0,1,1.1),('walk','plain',0,1,2.6),('zoom','plain',0,0,.25),('zoom','plain',0,1,.75),('rise','plain',0,1,1.1),('rise','plain',1,1,.8)],[C(1.2,3.9,'Walk back','a few steps'),('back',1.3,3.5),C(4.1,6.5,'Up','on to your toes'),('heel',4.6,6.5)]),
 B([('setup4',.8)],[('brace','plain',0,1,1.),('brace','plain',1,1,3.),('back','plain',0,1,1.2)],[C(.8,2.1,'Brace','your stomach'),('point',1.,2.1,'iubelly',.75,.65),C(2.2,4.,'Squeeze','your glutes'),('point',2.25,4.,'iubum',-.9,-.45)]),
 B([('move0',.3)],[('rep','plain',0,0,.4),('rep','plain',0,1,2.8),('near','plain',0,1,.9),('near','plain',1,1,1.4)],[C(.3,3.,'Lower','breathing in'),('down',.4,2.9),C(3.3,5.4,'Nearly touching','chest to the edge'),('gap',4.,5.4)]),
 B([('move1',1.)],[('over','plain',0,1,1.3),('flare','plain',0,0,1.1),('flare','plain',0,1,1.),('flare','plain',1,1,1.3),('flare','plain',1,0,1.),('flare','plain',0,0,1.)],[C(1.,2.4,'Elbows','angled back'),('angle',1.35,6.7),C(2.9,4.7,'Not this','flared out',True),C(5.6,6.7,'This','angled back')]),
 B([('move2',.9)],[('down','plain',0,1,1.2),('rep','plain',1,1,.2),('rep','plain',1,0,1.9),('rep','plain',0,0,1.3)],[C(.9,3.1,'Push','breathing out'),('up',1.3,3.1),C(3.2,4.6,'Arms straight','at the top'),('arm',3.2,4.6)]),
 B([('feel0',.5)],[('turn','plain',0,1,.9),('work','real',0,0,2.),('work','real',0,.55,1.1),('work','real',.55,0,1.1),('work','real',0,0,.1)],[C(.8,2.,'Chest'),('land',1.1,2.,'chest',*CHEST_),C(2.05,3.4,'Triceps','the backs of your arms'),('land',2.1,3.4,'triR',*TRI_),C(3.45,5.1,'Shoulders','the fronts'),('land',3.5,5.1,'deltR',*DELT_)]),
 B([('watch0',1.)],[('turn','plain',1,0,1.),('sag','plain',0,0,.7),('sag','plain',0,1,1.2),('sag','plain',1,1,1.5),('sag','plain',1,0,1.3),('sag','plain',0,0,1.4)],[C(2.2,4.4,'Not this','hips sagging',True),('sagging',1.2,7.),C(5.5,7.,'This','squeeze and brace')]),
 B([('remember',.1),('key',1.)],[('rep','plain',0,0,.6),('rep','plain',0,1,2.2),('rep','plain',1,1,.4),('rep','plain',1,0,1.6),('rep','plain',0,0,.8)],[C(1.,5.4,'One straight line','from head to heels'),('straight',1.,5.4)]),
]
REP=[('work','real',0,0,.9),('work','real',0,1,2.9),('work','real',1,1,.3),('work','real',1,0,1.6),('work','real',0,0,.4)]      # long arms, slowly down, up again; starts and ends at the top, so it joins the lesson and itself
REMIND=[('One straight line','from head to heels',.2,4.2,'straight',.3),('Lower','chest near the edge',.8,4.,'down',1.9),('Elbows','angled back',.9,4.6,'elbow',2.),('Push','to straight arms',4.,5.9,'up',4.),None]
SAME={'One straight line':'key','Lower':'move0','Elbows':'move1','Push':'move2'}
UPBACK=(-.62,-.78)      # square to his back, away from him: right and down, so up and to the left
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.15/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def stands(m):      # the floor under the two near legs of the table
    for n in('iufoot','iufar'): c=m.at(n)+[0,.017]; w=.006+.044*m.grow(.4); m.line([c-[w,0],c+[w,0]],w=.0095)
def weight(m,share):      # how much of his weight his hands push, about: the arrow is as long as that share of it (docs/sources.md: hands 61 cm up, 41 per cent; 30 cm, 55)
    c=m.at('iupress')-[0,.012]; m.arrow([c-[0,.55*share],c])
def under(m,bad=False):      # from each shoulder down to its hand
    for s in'RL': a,b=m.at('sho'+s),m.at('hand'+s); col=AMBER if bad else WHITE; m.line([a,b],col); m.dot(a,.012,col); m.dot(b,.012,col)
def back(m): h=[m.at(n) for n in('heelR','heelL')]; c=min(h,key=lambda q:q[0]); y=max(q[1] for q in h)+.035; m.arrow([[c[0]-.01,y],[max(.092,c[0]-.03-.075*m.grow(.4)),y]])      # along the floor behind his feet
def heel(m): c=m.at('heelR')+[-.045,.05]; m.arrow([c,c-[0,.045+.06*m.grow(.5)]])
def down(m): v=np.array(UPBACK); c=m.reach(m.at('shoR'),v,.02); m.arrow([c+v*.12/m.z,c])      # down on to his shoulders, going down with them
def up(m): v=np.array(UPBACK); c=m.reach(m.at('shoR'),v,.02); m.arrow([c,c+v*(.05+.07*m.grow(.4))/m.z])
def gap(m): c=(m.at('iuchest')+m.at('iuedge'))/2; v=np.array([-.32,.95]); m.arrow([c+v*.24/m.z,c+v*(.10-.045*m.grow(.4))/m.z])      # up into the space between his chest and the edge
def arm(m): m.line(traced(m.p,'shoR','wriR',1,.016,.12,.92,0,True)[m.i])      # a straight line beside his arm
def angle(m):      # the line of his side, which stays, and the line of his upper arm, which leaves it
    g=sm((m.i/m.last-.3)*2.) if m.p=='flare' else 0.; col=tuple(round(a+(b-a)*g) for a,b in zip(WHITE,AMBER))
    for s in'RL': a,b,e=m.at('sho'+s),m.at('side'+s),m.at('elb'+s); m.line([a,a+(b-a)*.75],a=.75); m.line([a,e],col,.0095); m.dot(a,.010); m.dot(e,.012,col)
def elbow(m): a,e=m.at('shoR'),m.at('elbR'); m.line([a,e]); m.dot(a,.010); m.dot(e,.014)
def straight(m): a,b=m.at('iuhead'),m.at('iuheel'); m.line([a,b],w=.0095); m.dot(a,.012); m.dot(b,.012)
def sagging(m):      # the straight line stays where it was; his hips leave it
    j=0 if m.p=='sag' else m.i; a,b=m.at('iuhead',j),m.at('iuheel',j); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
    if m.p=='sag':
        g=sm((m.i/m.last-.25)*2.5); h=m.at('iuhip')
        if g>0: m.line([m.at('iusho'),h,m.at('iuank')],AMBER,.0095,g); m.dot(h,.013,AMBER,g)
MARKS.update(land=land,stands=stands,weight=weight,under=under,back=back,heel=heel,down=down,up=up,gap=gap,arm=arm,angle=angle,elbow=elbow,straight=straight,sagging=sagging); MARKS[None]=lambda m:None
ON.update(land='bk',stands='k',weight='k',under='bk',gap='bk',arm='bk',angle='bk',elbow='bk',straight='bk',sagging='bk')
