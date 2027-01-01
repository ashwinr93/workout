# The sumo deadlift with one dumbbell. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' (near the side), 'front', 'work' (from behind) and 'inner' (between front and side: the loop) parts go from standing (0) to the dumbbell nearly at the floor (1).
# Parts: 'feet' (steps out over the dumbbell), 'toes' (close, from above), 'take' (squats down until his open hands are just above the handle), 'grip' (close on his hands, from there to shut), 'set' (shoulders hanging, then set), 'lift', 'low' (close on a foot and the dumbbell: the last bit of the way down), 'fault' (his hips shooting up). 'glutes', 'inners' and 'hams' are the way up in three pieces, one muscle red in each.
G1,G2=.7,.35      # where on the way up the red passes from the glutes to the inner thighs, and on to the hamstrings
LOW=.85      # where 'low' starts
BEATS=[
 B([('next',.3),('name',1.3),('works',2.75)],[('inner','real',0,0,.2),('inner','real',0,1,1.6),('inner','real',1,0,1.25),('glutes','real',0,0,.3),('glutes','real',0,1,.8),('inners','real',0,.7,.5),('inners','real',.7,0,.5),('hams','real',1,0,1.05),('hams','real',0,0,.2)],[C(3.1,4.1,'Glutes'),('from_',3.15,4.1,'hipL',-1.,-.25),C(4.2,5.1,'Adductors','your inner thighs'),C(5.15,6.4,'Hamstrings','backs of your thighs'),('from_',5.2,6.4,'ham',1.,.15,.015)]),
 B([('kit',.35),('setup0',2.1)],[('feet','plain',0,0,1.8),('feet','plain',0,1,2.67),('toes','plain',0,0,1.63),('feet','plain',1,1,2.4)],[C(.35,1.9,'One dumbbell'),C(2.1,4.35,'Feet wide'),C(4.45,6.05,'Toes','turned slightly out'),('toes',4.5,6.05),C(6.15,8.4,'Wide stance','keeps you more upright'),('wide',6.2,8.4)]),
 B([('setup1',.3)],[('take','plain',0,0,.2),('take','plain',0,1,2.4),('grip','plain',0,1,1.6),('grip','plain',1,1,.8)],[C(.4,2.55,'Squat down','hips back, back flat'),C(2.7,4.9,'Both hands','on the handle')]),
 B([('setup2',.3)],[('set','plain',0,0,1.4),('set','plain',0,1,1.2),('set','plain',1,1,2.3)],[C(.35,1.4,'Brace','your stomach'),C(1.5,2.9,'Shoulders','down and back'),('roll',1.5,2.9),C(3.,4.8,'Held firm','steadies your back'),('stick',3.,4.8)]),
 B([('setup3',.3)],[('lift','plain',0,1,2.2),('lift','plain',1,1,.5)],[C(.35,2.6,'Stand up','arms long')]),
 B([('move0',.3)],[('rep','plain',0,0,.9),('rep','plain',0,.55,2.6),('rep','plain',.55,.55,.5)],[C(.35,1.15,'Breathe in'),C(1.25,3.9,'Hips back','and bend your knees'),('hips',1.35,3.7)]),
 B([('move1',.2)],[('rep','plain',.55,.62,1.2),('front','plain',.62,LOW,2.),('rep','plain',LOW,LOW,2.5)],[C(.25,1.15,'Keep it close'),('close',.25,1.15),C(1.25,3.15,'Straight down','between your legs'),('drop',1.3,3.15),C(3.25,5.6,'Close to you','easier on your back')]),
 B([('move2',.15)],[('low','plain',0,1,1.2),('low','plain',1,1,1.),('rep','plain',1,1,2.4)],[C(.25,2.15,'Lower','nearly to the floor'),('floor',.9,2.15),C(2.25,4.5,'Only as far','as your back stays flat'),('stick',2.3,4.5)]),
 B([('move3',.1)],[('rep','plain',1,1,.9),('low','plain',1,0,1.3),('rep','plain',LOW,0,2.1),('rep','plain',0,0,.7)],[C(.15,.85,'Breathe out'),C(.95,2.15,'Push','through your heels'),('press',.95,2.15),C(2.25,3.5,'Hips forward'),('push',2.3,3.5),C(3.6,4.9,'Stand tall')]),
 B([('feel0',.4),('feel1',5.4)],[('work','real',0,0,.4),('work','real',0,.5,1.7),('work','real',.5,.5,.9),('work','real',.5,0,1.5),('work','real',0,0,.8),('inner','real',0,.6,1.4),('inner','real',.6,.6,.9),('inner','real',.6,0,1.3)],[C(.5,3.1,'Glutes and thighs','do the lifting'),('from_',.7,3.1,'hipL',-1.,-.25),('from_',.7,3.1,'ham',1.,.15,.015),C(3.2,5.2,'Not your back'),C(5.4,8.8,'Inner thighs','work in a wide stance')]),
 B([('watch0',.4)],[('fault','plain',0,0,.5),('fault','plain',0,1,1.5),('fault','plain',1,1,1.2),('fault','plain',1,0,.6),('rep','plain',1,1,.2),('rep','plain',1,0,1.9),('rep','plain',0,0,.4)],[('fault',.5,3.7),C(.6,3.3,'Not this','hips rising first',True),C(3.9,6.2,'This','chest and hips together'),('rise',4.,5.7)]),
 B([('remember',.1),('key',1.05)],[('front','plain',0,0,1.5),('front','plain',0,1,1.9),('front','plain',1,1,.4),('front','plain',1,0,1.7),('front','plain',0,0,.2)],[C(1.05,2.05,'Wide stance'),C(2.15,5.6,'Knees','follow your toes'),('knees',2.2,5.6)]),
]
REP=[('inner','real',0,0,1.1),('inner','real',0,1,2.5),('inner','real',1,1,.2),('inner','real',1,0,1.8),('inner','real',0,0,.3)]      # down, up; starts and ends standing, so it joins the lesson and itself
REMIND=[('Knees','follow your toes',.6,5.3,'knees',1.1),('Straight down','between your legs',.8,3.8,'drop',1.85),('Lower','nearly to the floor',.8,3.9,None,99),('Chest and hips','rise together',3.3,5.3,None,99),None]
SAME={'Knees':'key','Straight down':'move1','Lower':'move2','Chest and hips':'watch0'}
def from_(m,n,x,y,dx=0.): c=m.at(n)+[dx,0]; v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.17/m.z,c+v*.11*(1-m.grow(.4))/m.z])      # its head on the red itself
def wide(m):      # on the floor in front of him, from the outside of one foot to the outside of the other: how wide his feet are
    a,b=m.at('toe'),m.at('toeL'); y=max(a[1],b[1])+.055; c=(a[0]+b[0])/2; r=abs(b[0]-a[0])/2+.02; g=max(.25,m.grow(.6)); q=[[c-r*g,y],[c+r*g,y]]; m.arrow(q); m.P.head(q[0],(-1,0),WHITE,.026,m.a)
def toes(m):      # on the floor, the way each foot points
    for s in('','L'): a,b=m.at('toe'+s),m.at('way'+s); m.arrow([a+(b-a)*.75,a+(b-a)*(1.3+.9*m.grow())])
def roll(m): c=m.at('shoulder'); m.arrow([c+np.array([np.cos(r)*.085,-np.sin(r)*.085])/m.z for r in np.radians(np.linspace(20,20+165*max(.05,m.grow()),24))])
def hips(m): c=m.reach(m.at('glute'),(-1,-.1),.03); m.arrow([c,c+np.array([-.05-.09*m.grow(),.02])/m.z])
def drop(m):      # the way the dumbbell goes, straight down to the floor; gone when there is no room left for an arrow
    a,b=m.at('under'),m.at('pathB'); a=np.array([b[0],a[1]+.02]); b[1]>a[1]+.06 and m.arrow([a,b])
def floor(m): c=(m.at('floor')+m.at('floorL'))/2+[0,.016]; m.line([c+np.array([np.cos(g)*.095,np.sin(g)*.03])/m.z for g in np.linspace(0,2*np.pi,60)])      # the place on the floor right under the dumbbell, with a little left between
def close(m): c=m.reach(m.at('weight'),(1,0),.03); m.arrow([c+[.15,0],c+[.05*(1-m.grow(.4)),0]])
def press(m): c=m.at('heel')*.95+m.at('toe')*.05+[.0,.05]; m.arrow([c,c+[0,.05+.08*m.grow()]])      # under his heel, down into the floor
def push(m): c=m.reach(m.at('glute'),(-1,0),.02); m.arrow([c+np.array([-.16,0])/m.z,c+np.array([-.13+.11*m.grow(),0])/m.z])
def fault(m):      # the white line, where his back was, fades as the amber one leaves it, so that one line is left to read; his hips shoot up and his back tips over
    if m.p!='fault': return
    u=m.i/m.last; B_=traced('fault','tail','neck',1,.013,-.04,1.02,0,True); g=min(1,u*1.6); u<.6 and m.line(B_[0],a=1-u/.6)
    if u>.04: m.line(B_[m.i],tuple(round(a+(b-a)*g) for a,b in zip(WHITE,AMBER)),.0095,min(1,u*2.5))
    a,b=m.at('glute',0),m.at('glute')
    if a[1]-b[1]>.05: x=m.reach(b,(-1,0),.03)[0]; m.arrow([[x,a[1]],[x,b[1]]],AMBER,.0095,min(1,u*2.5))
def rise(m):      # hips and chest, up together
    k=.05+.03*m.grow()
    for n,d,o in(('glute',-1,.035),('chest',1,.065)): c=m.reach(m.at(n),(d,0),o); m.arrow([c+[0,k],c-[0,k]])
def knees(m):      # each knee over its toes
    for s in('','L'): k,t=m.at('knee'+s),m.at('toe'+s); m.line([k,t]); m.dot(k,.014)
MARKS.update({None:lambda m:None}); MARKS.update(from_=from_,wide=wide,toes=toes,roll=roll,hips=hips,drop=drop,floor=floor,close=close,press=press,push=push,fault=fault,rise=rise,knees=knees)
ON.update(from_='b',roll='b',knees='bk',toes='b',wide='bk',floor='b',fault='b')
