# The barbell deadlift. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work' (from behind, muscles in red), 'side' and 'close' parts go from standing with the bar (0) to the plates on the floor (1); 'reach' goes from standing empty-handed to his hands just above the bar, 'grip' from a little before that (.18 is where 'reach' ends) to both hands shut round it, 'set' is the slack coming out.
BEATS=[
 B([('next',.3),('name',1.3),('works',2.6)],[('work','real',0,0,.3),('work','real',0,1,2.1),('work','real',1,1,.4),('work','real',1,0,3.1),('work','real',0,0,.05)],[C(3.35,4.05,'Glutes'),('from_',3.35,4.05,'glu',-1.,-.6),C(4.1,4.75,'Hamstrings'),('from_',4.15,4.75,'ham',-1.,.6),C(4.8,5.9,'Lower back'),('from_',4.8,5.55,'loin',-1.,-.8)]),
 B([('kit',.35),('setup0',2.2)],[('step','plain',0,0,2.),('step','plain',0,1,2.4),('step','plain',1,1,1.5)],[C(.35,2.,'A barbell','with plates'),C(2.25,4.0,'Step in','up to the bar'),C(4.1,5.8,'Bar over mid-foot','shins close to it'),('mid',4.4,5.8)]),
 B([('setup1',.25)],[('feet','plain',0,0,3.6)],[C(.3,1.75,'Feet','hip-width apart'),('hipwide',.45,1.75),C(1.85,3.5,'Toes','turned slightly out'),('toes',1.9,3.5)]),
 B([('setup2',.3)],[('reach','plain',0,0,.35),('reach','plain',0,1,2.6),('reach','plain',1,1,.4)],[C(.35,3.25,'Hips back','and bend your knees'),('hips',.6,2.9)]),
 B([('setup3',.2)],[('grip','plain',.18,.18,.3),('grip','plain',.18,1,2.),('grip','plain',1,1,.6),('palm','plain',0,0,3.7)],[C(.3,2.8,'Hold the bar','just outside your legs'),('hands',1.6,2.8),C(2.95,4.4,'Palms facing you','both hands'),C(4.5,6.45,'Not underhand','safer for your biceps')]),
 B([('setup4',.2)],[('set','plain',0,0,3.6)],[C(.25,1.75,'Hips','just above your knees'),('above',.4,1.75),C(1.85,3.5,'Shoulders','over the bar'),('over',1.95,3.5)]),
 B([('setup5',.15)],[('set','plain',0,0,.25),('set','plain',0,1,1.7),('set','plain',1,1,3.95)],[C(.2,2.1,'Chest up','shoulders down'),('lift',.3,2.1),C(2.2,3.6,'Arms pulled tight','the bar stays down'),('arms',2.3,3.6),C(3.7,5.8,'Back held firm','before you lift'),('stick',3.8,5.8)]),
 B([('move0',.3),('move1',3.05),('move2',5.35)],[('side','plain',1,1,1.4),('side','plain',1,0,4.3),('side','plain',0,0,2.6)],[C(.35,1.35,'Breathe in, brace'),C(1.45,2.95,'Push','the floor away'),('push',1.5,2.95),C(3.05,5.2,'Rise together','hips and shoulders'),('rise',3.1,4.8),C(5.35,6.5,'Breathe out'),C(6.6,8.2,'Stand tall','squeeze your glutes')]),
 B([('move3',.15)],[('side','plain',0,0,.25),('side','plain',0,1,3.7),('side','plain',1,1,.15)],[C(.2,2.3,'Hips back first'),('hips',.35,2.3),C(2.4,4.05,'Then bend','your knees')]),
 B([('move4',.15)],[('side','plain',1,1,3.7)],[C(.2,1.4,'Pause','plates on the floor'),C(1.5,3.6,'Brace again','before you lift again'),('stick',1.6,3.6)]),
 B([('feel0',.4),('feel1',3.35)],[('work','real',1,1,.4),('work','real',1,0,2.6),('grip','plain',.55,.55,.2),('grip','plain',.55,1,1.),('grip','plain',1,1,1.7)],[C(.45,2.9,'Glutes','and backs of thighs'),('from_',.55,1.45,'glu',-1.,-.6),('from_',1.5,2.3,'ham',-1.,.6),C(3.3,5.8,'Your grip','forearms hold the bar'),('fore',3.5,5.8)]),
 B([('watch0',.3)],[('fault','plain',0,0,.6),('fault','plain',0,1,1.6),('fault','plain',1,1,1.2),('fault','plain',1,0,.7),('side','plain',1,1,.2),('side','plain',1,0,2.2),('side','plain',0,0,.3)],[('fault',.7,4.),C(1.1,3.4,'Not this','hips shooting up first',True),C(4.1,6.6,'This','chest and hips together'),('rise',4.3,6.)]),
 B([('remember',.1),('key',1.05)],[('side','plain',0,0,.4),('side','plain',0,1,1.8),('close','plain',1,1,.2),('close','plain',1,0,2.2),('close','plain',0,0,.4)],[C(1.05,2.15,'Back flat'),('stick',1.05,2.15),C(2.25,4.8,'Bar close','to your legs')]),
]
REP=[('work','real',1,1,.7),('work','real',1,0,2.1),('work','real',0,0,.5),('work','real',0,1,2.3),('work','real',1,1,.4)]      # up, down; starts and ends with the plates on the floor, as every rep does
REMIND=[('Push','the floor away',.3,2.4,'push',.6),('Rise together','hips and shoulders',.4,2.9,'rise',.8),('Hips back first','then bend your knees',2.9,5.6,'hips',3.3),('Back flat','all the way',.3,5.6,'flat',.4),None]
SAME={'Push':'move0','Rise together':'move1','Hips back first':'move3','Back flat':'key'}
def from_(m,n,x,y): point(m,n,x,y,.10)
def mid(m):      # from the bar straight down to the middle of each foot
    for s in('','L'): a,b=m.at('barO'+s),m.at('mid'+s); m.line([a,b]); m.dot(b,.012)
def hipwide(m):      # each foot under its hip
    for s in('','L'): a,b=m.at('hipj'+s),m.at('ank'+s); m.line([a,b]); m.dot(a,.012)
def toes(m):
    for s in('','L'): a,b=m.at('toe'+s),m.at('way'+s); m.arrow([a+(b-a)*.55,a+(b-a)*(1.3+.5*m.grow())])
def low(m,a=.24,b=.36): u=m.i/m.last if m.p in('work','side','close') else 1.; return float(np.clip((u-a)/(b-a),0,1))      # gone while he stands with the bar: its far plate is then where the mark would be
def hips(m):      # a little higher in the loop, whose far plate comes nearer
    c=m.reach(m.at('glu'),(-1,-.1))-[0,.035*(m.p=='work')]; m.arrow([c,c+np.array([-.05-.06*m.grow(),0])/m.z],a=low(m,.4,.52) if m.p=='work' else low(m))
def flat(m): m.line(traced(m.p,'tail','neck',1,.013,-.04,1.02,0,True)[m.i],a=low(m))
def hands(m):
    for s in('','L'): c=m.at('grip'+s); m.line([c+np.array([np.cos(g),np.sin(g)])*.066/m.z for g in np.linspace(0,2*np.pi,60)],w=.0065)
def above(m):      # a level line at the height of his hip, and how far his knee is below it
    a,b=m.at('hipj'),m.at('knee'); c=np.array([b[0],a[1]]); m.line([a,c],a=.6); m.line([c,b]); m.dot(a,.013); m.dot(b,.013)
def over(m):      # from his shoulder, clear of his chin, down to the bar
    a,b=m.at('sho')+[-.012,.024],m.at('grip'); m.line([a,[a[0],b[1]]]); m.dot(a,.013)
def lift(m): c=m.reach(m.at('chest'),(1,0),.05)+[0,.035]; k=.05+.04*m.grow(); m.arrow([c+[0,k/2],c-[0,k/2]])
def arms(m): a,b=m.at('sho'),m.at('grip'); m.line([a,a+(b-a)*.93])
def push(m):      # into the floor, under his near foot
    c=m.at('heel')+[.035,.03]; m.arrow([c,c+[0,.045+.025*m.grow()]])
def rise(m):      # hips and chest, up together
    k=.05+.03*m.grow()
    for n,d,o,e in(('glu',-1,.035,-.02-k),('chest',1,.065,0)): c=m.reach(m.at(n),(d,0),o)+[0,e]; m.arrow([c+[0,k],c-[0,k]],a=low(m,.3,.42))
def fore(m): point(m,'fore',-1.,-.1,.10); point(m,'foreL',.8,-1.,.10)
def fault(m):      # the white line, where his back was, goes as the amber one comes; his hips shoot up and his back tips over
    u=m.i/m.last if m.p=='fault' else 0.
    if m.p!='fault': return
    B_=traced('fault','tail','neck',1,.013,-.04,1.02,0,True); g=min(1,u*1.6); m.line(B_[0],a=max(0.,1-2.2*u))
    if u>.15: m.line(B_[m.i],tuple(round(a+(b-a)*g) for a,b in zip(WHITE,AMBER)),.0095,min(1,u*3-.45))
    a,b=m.at('glu',0),m.at('glu')
    if a[1]-b[1]>.05: T=taken(m.p,m.i); h,w=T.shape; x=np.argmax(T[int(b[1]*h-.06*h):int(a[1]*h)].any(0))/w-.035; m.arrow([[x,a[1]],[x,b[1]]],AMBER,.0095,min(1,u*2.5))
MARKS.update(from_=from_,mid=mid,hipwide=hipwide,toes=toes,hips=hips,hands=hands,above=above,over=over,lift=lift,arms=arms,push=push,rise=rise,flat=flat,fore=fore,fault=fault)
ON.update(mid='bk',hipwide='bk',toes='b',hands='bk',above='b',over='bk',arms='bk',fault='b')
