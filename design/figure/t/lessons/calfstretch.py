# The wall calf stretch, a timed hold: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are.
# Parts: 'hands' (stood in front of the wall, his arms hanging, then both hands on it), 'step' (one foot back, its heel down last), 'lean' (in to the stretch), 'work' (one breath in, there), 'bob' (the mistake: STILL of the way along is the stretch itself, 0 pushed past it, 1 come out of it). 'near' and 'zoom' go in close on the back leg, before the lean and in it; 'feel' is a breath seen from there.
# The red comes and goes only while the camera stands still: fading on the move, it leaves a double of him.
STILL=.2
BOBS=[(STILL,1,.4),(1,0,.4),(0,1,.4),(1,0,.4),(0,1,.4),(1,0,.4),(0,STILL,.24)]
BEATS=[
 B([('next',.3),('name',1.3),('works',2.95)],[('step','real',0,1,2.1),('lean','real',0,1,2.3),('work','real',0,1,1.2)],[C(3.6,5.3,'Calves'),('point',3.7,5.3,'wccalf',-1.,.1)]),
 B([('kit',.35),('setup0',1.75)],[('hands','plain',0,0,1.9),('hands','plain',0,1,1.9),('hands','plain',1,1,1.3)],[C(.35,1.65,'A wall'),C(1.75,4.9,'Hands on the wall','at shoulder height')]),
 B([('setup1',.3)],[('step','plain',0,0,.3),('step','plain',0,1,2.5),('step','plain',1,1,1.5)],[C(.3,2.1,'One foot back'),C(2.2,4.1,'Both feet','straight ahead'),('ways',2.4,4.1)]),
 B([('setup2',.6)],[('near','plain',0,1,1.),('near','plain',1,1,1.3),('near','real',1,1,3.2),('near','plain',1,1,.5)],[C(.7,2.4,'Back knee straight'),('leg',1.,2.4),C(2.5,5.5,'Gastrocnemius','crosses the knee'),('crosses',2.6,5.5)]),
 B([('move0',.9)],[('near','plain',1,0,1.),('lean','plain',0,0,.2),('lean','plain',0,1,3.6),('lean','plain',1,1,.9)],[C(1.,2.4,'Bend your front knee'),C(2.5,5.5,'Lean in slowly','until the calf stretches'),('knee',1.1,2.4),('into',2.6,5.2)]),
 B([('move1',.3)],[('work','plain',0,1,1.6),('work','plain',1,0,1.9)],[C(.3,3.3,'Hold it there','breathe normally')]),
 B([('feel0',1.2)],[('work','real',0,0,.5),('zoom','real',0,1,1.),('feel','real',0,1,1.4),('feel','real',1,0,1.6),('feel','plain',0,0,.5)],[C(1.3,4.3,'Feel it here','in your back calf'),('pulled',1.5,4.3)]),
 B([('watch0',.9)],[('zoom','plain',1,0,1.),('work','plain',0,0,.5),*(('bob','plain',a,b,s) for a,b,s in BOBS),('work','plain',0,1,1.6),('work','plain',1,0,1.8)],[C(1.4,4.15,'Not this','bouncing in and out',True),('bounce',1.5,4.15),C(4.35,7.3,'This','slow and steady')]),
 B([('remember',.6),('key',1.5)],[('zoom','plain',0,1,1.),('zoom','plain',1,1,2.4),('zoom','plain',1,0,1.),('work','real',0,0,1.)],[C(1.5,3.4,'Back heel','on the floor'),('heel',1.5,3.4)]),
]
# getting in, silent: from standing with his hands free to the first picture of the hold, at a pace to follow; no marks, since the app mirrors it. From hands on the wall, feet together, it is 6 s: the time the app gives to change sides, so that change starts just there
GETIN=[('hands','plain',0,0,.4),('hands','plain',0,1,1.7),('hands','plain',1,1,.9),('step','plain',0,1,2.3),('lean','plain',0,1,2.7),('work','real',0,0,1.)]
GETWORDS=[('Hands on the wall','at shoulder height',.3,2.8),('One foot back','both feet straight ahead',3.,5.2),('Lean in slowly','back heel on the floor',5.4,8.8)]
REP=[('work','real',0,1,2.6),('work','real',1,0,3.2),('work','real',0,0,.2)]      # one breath, a little longer out than in; starts and ends breathed out
REMIND=[('Back heel','on the floor',.6,5.4,'heel',.6),None,('Breathe normally','slow and steady',.6,5.4,None,0),None]
SAME={'Back heel':'key','Breathe normally':'move1','Hands on the wall':'setup0','One foot back':'setup1','Lean in slowly':'move0'}
def ways(m):      # along the floor from the toes of each foot, straight at the wall
    for s in('','L'): a,b=m.at('wctoe'+s),m.at('wcway'+s); m.arrow([a,a+(b-a)*.68*max(.4,m.grow(.5))],size=.024)      # short enough that the near one stops before the far one begins
def leg(m): h,k,a=m.at('hip'),m.at('knee'),m.at('ankle'); g=max(.05,m.grow(.6)); m.line([k+(h-k)*.75*g,k,k+(a-k)*.95*g]); m.dot(k,.012)      # hip to knee to ankle: one straight line
def down_leg(m,*n):      # a smooth line down the back of the near leg, a little off it
    q=np.array([m.at(x) for x in n]); t=np.linspace(0,len(q)-1,30); c=[np.polyfit(range(len(q)),q[:,j],min(3,len(q)-1)) for j in(0,1)]; return np.stack([np.polyval(k,t) for k in c],1)
def crosses(m): e=down_leg(m,'wcA','wcB','wcC','wcD','wcE'); n=max(2,round(len(e)*m.grow(.8))); m.line(e[:n]); m.dot(e[0],.012); n==len(e) and m.dot(e[-1],.012)      # from the thigh bone, past the knee, to the heel
def pulled(m): e=down_leg(m,'wcB','wcC','wcD'); m.arrow(e); m.P.head(e[0],(e[0]-e[2])*m.z,WHITE,.026,m.a)      # beside the calf: pulled long
def into(m): a,b=m.at('wcgap'),m.at('wcgapB'); m.arrow([a,a+(b-a)*max(.3,m.grow(.8))])      # in front of him, towards the wall
def knee(m): a,b=m.at('wcknee'),m.at('wckneeB'); m.arrow([a,a+(b-a)*max(.4,m.grow(.7))])      # ahead of the front knee, the way it bends
def bounce(m): j=round(STILL*m.last) if m.p=='bob' else 0; a,b=m.at('wcgap',j),m.at('wcgapB',j); m.arrow([a,b],AMBER,.0095); m.P.head(a,(a-b)*m.z,AMBER,.026,m.a)      # to and fro
def heel(m): c=m.at('wcheelB'); m.arrow([c-[0,.10],c-[0,.10*(1-m.grow(.5))]])      # down to the floor beside the back heel
MARKS.update({None:lambda m:None,'ways':ways,'leg':leg,'crosses':crosses,'pulled':pulled,'into':into,'knee':knee,'bounce':bounce,'heel':heel}); ON.update(leg='b')
