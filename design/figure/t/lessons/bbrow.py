# The barbell bent-over row. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work' (from behind, muscles in red), 'side' and 'rib' (from in front, close) parts go from the bar hanging from long arms (0) to the bar at his lower ribs (1); 'lift' from the plates on the floor to standing with it, 'hinge' from standing to the lean, 'fault' is 'side' with his chest coming up as he pulls.
BEATS=[
 B([('next',.3),('name',1.3),('works',2.85)],[('work','real',0,0,.4),('work','real',0,1,1.6),('work','real',1,1,.6),('work','real',1,0,2.6),('work','real',0,0,.7)],[C(3.5,4.4,'Upper back'),('land',3.6,4.4,'bldR',-.5,-1.),C(4.45,5.7,'Lats'),('land',4.55,5.7,'latR',.5,.9)]),
 B([('kit',.35),('setup0',2.2)],[('lift','plain',0,0,2.3),('lift','plain',0,1,2.9),('lift','plain',1,1,1.)],[C(.35,2.05,'A barbell','with plates'),C(2.2,5.9,'Lift the bar','from rack or floor')]),
 B([('setup1',.3)],[('feet','plain',0,0,3.45),('palm','plain',0,0,1.85)],[C(.35,1.65,'Feet','hip-width apart'),('hipwide',.45,1.65),C(1.75,3.35,'Hands','just wider than hips'),('hands',1.85,3.35),C(3.55,5.1,'Palms','facing you')]),
 B([('setup2',.3)],[('hinge','plain',0,0,.1),('hinge','plain',0,1,2.7),('hinge','plain',1,1,.8)],[C(.35,1.4,'Knees','bent a little'),C(1.5,3.4,'Hips back','lean forward'),('hips',1.5,3.2)]),
 B([('setup3',.2),('setup4',4.85)],[('look','plain',0,0,2.15),('side','plain',0,0,2.55),('rib','plain',0,0,2.3)],[C(.3,2.1,'Eyes','on the floor ahead'),('gaze',.4,2.1),C(2.2,4.55,'Head','in line with your back'),('stick',2.3,4.55,'tail','crown'),C(4.9,6.8,'Brace','your stomach'),('brace',5.,6.8)]),
 B([('move0',.25)],[('side','plain',0,0,.35),('side','plain',0,1,2.2),('side','plain',1,1,1.55)],[C(.3,1.4,'Breathe out','and pull'),C(1.5,3.95,'Elbows back','toward your hips'),('trail',1.9,3.95)]),
 B([('move1',.25)],[('side','plain',1,1,.3),('side','plain',1,0,2.9),('side','plain',0,0,1.2)],[C(.3,2.5,'Breathe in','lower slowly'),C(2.6,4.25,'Arms','straight again'),('arms',3.1,4.25)]),
 B([('feel0',.4)],[('blade','real',0,0,.3),('blade','real',0,1,1.4),('blade','real',1,1,1.),('arm','real',1,1,1.6)],[C(.6,2.65,'Shoulder blades','squeezing together'),('squeeze',1.2,2.65),C(2.75,4.2,'Biceps','help to pull'),('biceps',2.85,4.2)]),
 B([('watch0',.3)],[('fault','plain',0,0,.6),('fault','plain',0,1,1.6),('fault','plain',1,1,1.3),('fault','plain',1,0,.8),('side','plain',0,0,.2),('side','plain',0,1,1.7),('side','plain',1,1,.9)],[('fault',.4,4.1),C(1.,3.6,'Not this','standing up more',True),C(4.2,7.,'This','hold your lean'),('held',4.35,7.)]),
 B([('remember',.15),('key',1.05)],[('side','plain',0,0,2.05),('rib','plain',0,0,.1),('rib','plain',0,1,1.6),('rib','plain',1,1,1.1)],[C(.3,1.95,'Flat back'),('held',.45,1.95),C(2.1,4.75,'Pull','to your lower ribs'),('ribs',2.3,4.75)]),
]
REP=[('work','real',0,0,.5),('work','real',0,1,1.5),('work','real',1,1,.5),('work','real',1,0,2.6),('work','real',0,0,.4)]      # the bar hanging, up, a moment at his ribs, slowly down; starts and ends hanging, so it joins itself
REMIND=[('Elbows back','toward your hips',.3,2.6,'trail',1.1),('Hold your lean','back flat',.3,5.2,'held',.4),('Shoulder blades','squeeze together',1.,3.,'squeeze',1.5),('Lower','slowly',2.5,5.1,None,2.6),None]
SAME={'Elbows back':'move0','Hold your lean':'watch0','Shoulder blades':'feel0','Lower':'move1'}
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.15/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def ring(m,c,r): m.line([c+np.array([np.cos(g),np.sin(g)])*r/m.z for g in np.linspace(0,2*np.pi,60)],w=.0065)
def hipwide(m):      # each foot under its hip
    for s in'RL': a,b=m.at('hipj'+s),m.at('ankle' if s=='R' else 'ankleL'); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
def hands(m): [ring(m,m.at('fist'+s),.055) for s in'RL']
def hips(m): c=m.reach(m.at('glute'),(-1,-.1)); m.arrow([c,c+np.array([-.05-.06*m.grow(),0])/m.z])
def gaze(m):      # from his eyes to the place on the floor they rest on
    e,g=m.at('eyes'),m.at('sees'); k=m.grow(.5); m.arrow([e+(g-e)*.12,e+(g-e)*(.35+.57*k)],w=.007,size=.024)
    if k>.9: m.line([g+np.array([np.cos(a)*.045,np.sin(a)*.016])/m.z for a in np.linspace(0,2*np.pi,50)],w=.0065)
def brace(m): m.dot(m.at('rib')*.8+m.at('waist')*.2)
def trail(m):      # on from his far elbow, back over his hips, the way it goes: the near one is end on and hidden against his back
    a=m.at('elbL')+np.array([-.022,-.020])/m.z; m.arrow([a,a+np.array([-1.,-.16])*(.03+.07*m.grow(.6))/m.z])
def arms(m): a,b=m.at('shoR'),m.at('fistR'); m.line([a,a+(b-a)*.93]); m.dot(a,.013)
def squeeze(m):      # each shoulder blade towards the other
    a,b=m.at('bldR'),m.at('bldL'); c=(a+b)/2
    for p in(a,b): d=p-c; m.arrow([c+d*2.1,c+d*(1.2-.6*m.grow(.5))],size=.022)
def biceps(m): land(m,'bicR',.3,1.)
def held(m): m.line(traced(m.p,'tail','neck',1,.018,-.04,1.02,0,True)[0])      # along his back where it was before the pull: his back stays on it
def ribs(m): m.dot(m.at('bar',m.last))      # where the bar will touch him: it comes up to meet the ring
def fault(m):      # the white line stays where his back was; the amber one is the same line, carried up by his hips and neck
    if m.p!='fault': return
    c=lambda q:complex(*(np.array(q)*m.z)); u=m.i/m.last; L=traced('fault','tail','neck',1,.018,-.04,1.02,0,True)[0]; a0,b0,a,b=(c(m.at(n,j)) for j in(0,m.i) for n in('tail','neck')); g=min(1,u*1.6); m.line(L,a=1-.3*u)
    if u>.12: q=[a+(c(x)-a0)*(b-a)/(b0-a0) for x in L]; m.line([np.array([x.real,x.imag])/m.z for x in q],tuple(round(x+(y-x)*g) for x,y in zip(WHITE,AMBER)),.0095,min(1,u*3-.36))
MARKS.update({None:lambda m:None,'land':land,'hipwide':hipwide,'hands':hands,'hips':hips,'gaze':gaze,'brace':brace,'trail':trail,'arms':arms,'squeeze':squeeze,'biceps':biceps,'held':held,'ribs':ribs,'fault':fault})
ON.update(land='bk',hipwide='bk',hands='bk',gaze='bk',trail='bk',arms='bk',squeeze='b',ribs='bk',fault='bk',brace='bk',biceps='bk',held='bk')
