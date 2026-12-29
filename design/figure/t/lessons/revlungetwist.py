# The reverse lunge with a twist. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. down: from standing tall, feet together (0), to one foot back and both knees bent (1); twist: at the bottom, his chest from the middle (0) to turned toward the front leg (1); cave: the mistake, at DEEP of the way down.
# His other leg's turn is the same films mirrored (~). He changes over stood tall, seen from straight in front, where he and his mirror picture are nearly the same, and stays still while one fades into the other.
DEEP=.9375
BEATS=[
 B([('next',.4),('name',1.4),('target',3.3)],[('down','plain',0,0,.2),('down','plain',0,1,1.9),('twist','plain',0,1,1.2),('twist','plain',1,1,.2),('twist','plain',1,0,1.),('down','plain',1,0,1.6),('down','plain',0,0,.3)]),
 B([('works',.35)],[('down','real',0,0,.2),('down','real',0,1,1.8),('down','real',1,1,1.2),('down','real',1,0,1.5),('down','real',0,0,.2)],[C(.6,2.2,'Quads'),('point',.8,2.15,'quad',.8,-1.),C(2.25,4.3,'Glutes'),('point',2.35,4.2,'glute',-1.,-.25)]),
 B([('setup0',.3)],[('hands','plain',1,0,1.2),('hands','plain',0,0,.4),('hands','plain',0,1,1.8),('hands','plain',1,1,.9),('to','plain',0,1,1.1)],[C(.3,2.05,'Stand tall','feet together'),C(2.1,5.2,'Hands','close to your chest')]),
 B([('move0',.2)],[('side','plain',0,0,.3),('side','plain',0,1,3.3),('side','plain',1,1,2.8),('round','plain',0,1,1.1)],[C(.2,2.4,'Step back','one long step'),C(2.45,6.3,'Both knees','bent to a right angle'),('bent',3.2,6.3)]),
 B([('move1',.3)],[('down','plain',1,1,.7),('twist','plain',0,1,3.),('twist','plain',1,1,1.3)],[C(.7,3.5,'Turn your chest','toward the front leg'),('turn',.9,3.7),C(3.55,4.9,'Back tall')]),
 B([('move2',.3)],[('twist','plain',1,1,.2),('twist','plain',1,0,1.7),('down','plain',1,1,.2),('down','plain',1,0,2.3),('down','plain',0,0,.5)],[C(.3,1.95,'Turn back','to the middle'),C(2.,4.5,'Push','through the front foot'),('press',2.,3.9)]),
 B([('rep',.3)],[('down','plain',0,1,1.5),('twist','plain',0,1,.95),('twist','plain',1,1,.1),('twist','plain',1,0,.85),('down','plain',1,0,1.4),('swap','plain',0,1,.7),('swapb~','plain',0,0,.45),('swapb~','plain',0,1,.7),('odown~','plain',0,1,1.5),('otwist~','plain',0,1,.95),('otwist~','plain',1,1,.15),('otwist~','plain',1,0,.85),('odown~','plain',1,0,1.4)],[C(.3,4.7,'Down, turn, up','that counts as one'),C(6.5,11.3,'Switch legs','or take turns')]),
 B([('feel0',.4)],[('down','real',0,0,.3),('down','real',0,DEEP,1.8),('down','real',DEEP,DEEP,2.4)],[C(.5,2.3,'Front thigh'),('point',.8,2.25,'quad',.8,-1.),C(2.35,4.4,'Glute','on the front leg'),('point',2.45,4.35,'glute',-1.,-.25)]),
 B([('watch0',.9)],[('kround','plain',0,1,1.2),('cave','plain',0,0,.3),('cave','plain',0,.5,1.5),('cave','plain',.5,.5,1.),('cave','plain',.5,1,1.2),('cave','plain',1,1,2.1)],[('fault',1.4,7.1),C(1.6,4.4,'Not this','front knee caving in',True),C(4.75,7.1,'This','knee over your ankle')]),
 B([('remember',1.7),('key',2.75)],[('khome','plain',0,1,1.3),('side','plain',DEEP,0,1.4),('side','plain',0,0,.2),('side','plain',0,1,2.2),('side','plain',1,1,1.),('side','plain',1,0,1.6),('to','plain',1,0,.8)],[C(2.75,6.1,'Step back','front shin upright'),('shin',3.8,6.1)]),
]
REP=[('down','real',0,0,.4),('down','real',0,1,1.9),('down','real',1,1,.3),('twist','real',0,1,1.2),('twist','real',1,1,.5),('twist','real',1,0,1.1),('down','real',1,1,.2),('down','real',1,0,1.7),('down','real',0,0,.3)]      # down, turn, back to the middle, up: each its own beat; he starts and ends stood tall, so it joins the lesson and itself
REMIND=[('Step back','front shin upright',.3,3.,'shin',1.3),('Turn your chest','toward the front leg',2.3,4.6,'turn',2.6),('Push','through the front foot',5.2,7.4,'press',5.5),('Front knee','over your ankle',.8,5.4,None,99),('Then switch','to your other side',.3,7.3,None,99)]
SAME={'Step back':'key','Turn your chest':'move1','Push':'move2','Front knee':'watch0','Then switch':'rep'}
def shin(m): a,b=m.at('rlshinA'),m.at('rlshinB'); m.line([a,a+(b-a)*max(.05,m.grow(.6))])      # an upright line from the front ankle: the shin stays on it
def bent(m):      # each leg from hip to knee to ankle: two right angles
    for s in('','L'): h,k,a=m.at('hip'+s),m.at('knee'+s),m.at('ankle'+s); g=max(.05,m.grow(.6)); m.line([k+(h-k)*.8*g,k,k+(a-k)*.85*g]); m.dot(k,.012)
def turn(m):      # over his head, round the way he turns, drawn as he goes
    q=np.array([m.at(f'rlarc{i}') for i in range(9)]); u=m.i/m.last if m.p=='twist' else 0.; n=(.3+.7*u)*8; t=np.linspace(0,n,30); m.arrow([[np.interp(x,range(9),q[:,j]) for j in(0,1)] for x in t])
def press(m): c=m.at('sole')+[0,.03]; m.arrow([c,c+np.array([0,.03+.02*m.grow()])])      # down into the floor under the front foot
def fault(m):      # the line from his ankle up to where the front knee belongs stays; the knee leaves it
    k,n,t=m.at('kneeT'),m.at('knee'),m.at('ankle'); d=min(1.,abs(n[0]-k[0])/.03); m.line([k,t]); m.dot(k,.012)
    if d>.3: m.line([n,t],AMBER,.0095,d); m.dot(n,.012,AMBER,d)
MARKS.update({None:lambda m:None}); MARKS.update(shin=shin,bent=bent,turn=turn,press=press,fault=fault); ON.update(shin='b',bent='b',fault='b')
