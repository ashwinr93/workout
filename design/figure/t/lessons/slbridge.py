# The single-leg glute bridge. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
# Parts: 'work' (all of him, from the side of the leg that lifts: hips on the mat 0, up 1), 'sit' (sat, then rolled down on to his back), 'arms' (laid on the mat), 'draw' (one knee up), 'slide' (the other foot in close), 'brace' (from his stomach out to 'work'), 'line' and 'high' (square on: the lift, and the lower back arched past it), 'one', 'swap', 'two' (from beyond his feet: this leg, the change, the other leg).
BEATS=[
 B([('next',.3),('name',1.3),('works',3.1)],[('work','real',0,0,.3),('work','real',0,1,2.),('work','real',1,1,2.4),('work','real',1,0,1.5)],[C(3.1,4.7,'Glute','of the leg on the mat'),('glutes',3.15,4.6)]),
 B([('setup0',.4)],[('sit','plain',0,0,.2),('sit','plain',0,1,2.7),('arms','plain',0,1,1.6),('arms','plain',1,1,1.4)],[C(.4,3.2,'Lie back','knees bent'),C(3.3,5.8,'Arms flat','by your sides')]),
 B([('setup1',.2)],[('draw','plain',0,0,.3),('draw','plain',0,1,1.9),('draw','plain',1,1,1.7)],[C(.3,3.8,'One knee up','and keep it there'),('up',.5,2.7)]),
 B([('setup2',.2)],[('slide','plain',0,0,.4),('slide','plain',0,1,1.9),('slide','plain',1,1,3.)],[C(.3,5.1,'Other foot','close to your hips'),('slide',.5,4.6)]),
 B([('setup3',.2)],[('brace','plain',0,0,3.),('brace','plain',0,1,1.3)],[C(.3,2.95,'Brace','your stomach'),('brace',.4,2.95)]),
 B([('move0',.2),('move1',3.2)],[('work','plain',0,0,.9),('work','plain',0,1,2.4),('work','plain',1,1,3.8)],[C(.3,3.,'Breathe out','push through your foot'),('press',.5,2.9),C(3.3,7.,'Straight line','shoulder, hip, knee'),('line',3.5,7.)]),
 B([('move2',.1)],[('work','plain',1,0,3.2),('work','plain',0,0,.3)],[C(.1,3.3,'Lower slowly','breathing in')]),
 B([('rep',.2)],[('one','real',0,0,.15),('one','real',0,1,1.4),('one','real',1,0,1.4),('swap','plain',0,0,.3),('swap','plain',0,1,2.5),('two','plain',0,0,.35),('two','plain',0,1,1.5),('two','plain',1,1,.7)],[C(.2,2.8,'Same leg','until you finish'),C(2.95,8.1,'Then switch','to your other leg')]),
 B([('feel0',.4)],[('work','real',0,0,.2),('work','real',0,1,1.8),('work','real',1,1,3.2)],[C(.5,5.,'Glute','of the leg on the mat'),('glutes',2.,4.9)]),
 B([('watch0',.3)],[('line','plain',1,1,.6),('high','plain',0,1,1.2),('high','plain',1,1,1.8),('high','plain',1,0,1.1),('line','plain',1,1,.5),('line','real',1,1,2.)],[('fault',.3,7.),C(1.,3.7,'Not this','lower back arched',True),C(4.4,7.,'This','stop at the straight line')]),
 B([('remember',.1),('key',1.1)],[('work','real',1,1,2.9),('work','real',1,0,2.4),('work','real',0,0,.4)],[C(1.,3.1,'Squeeze','your glute at the top'),('squeeze',1.2,2.9)]),
]
REP=[('work','real',0,0,1.3),('work','real',0,1,1.8),('work','real',1,1,1.),('work','real',1,0,3.1),('work','real',0,0,.2)]      # as the bridge's: up, a moment to squeeze, slowly down; starts and ends on the mat
REMIND=[('Push','through your foot',0,2.9,'press',.2),('Straight line','shoulder, hip, knee',1.4,4.4,'line',2.8),('Squeeze','your glute at the top',1.4,4.2,'squeeze',2.75),('Lower slowly','to the mat',3.3,7.,None,99),('Then switch','to your other leg',2.9,7.1,None,99),None]
SAME={'Push':'move0','Straight line':'move1','Squeeze':'key','Lower slowly':'move2','Then switch':'rep'}
def up(m): c=m.at('sbcapL'); d=(m.at('sbshoL')-c)*m.z; d=d/np.linalg.norm(d)+[0,-.62]; d/=np.linalg.norm(d); m.arrow([c+d*.05/m.z,c+d*(.08+.07*m.grow())/m.z])      # from his knee towards his chest, and moving with it
def slide(m): a=(m.at('sbheelR')+m.at('sbtoeR'))/2+[0,.04]; v=(m.at('seatF')-m.at('sole'))*m.z; v/=np.linalg.norm(v); m.arrow([a-v*.075/m.z,a+v*(-.02+.06*m.grow())/m.z])      # along the mat under his foot, towards his hips, and moving in with it
def press(m): c=(m.at('sbheelR')+m.at('sbtoeR'))/2; m.arrow([c+[0,.03],c+[0,.04+.045*m.grow()]])      # from his sole down into the mat
def line(m):      # shoulder, hip and knee
    p=[m.at(n) for n in('sblS','sblH','sblK')]; m.line(p)
    for q in p: m.dot(q,.012)
def brace(m): c=m.at('sbbelly')+[-.036,-.033]; m.line([c+np.array([np.cos(g),np.sin(g)])*.036*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,50)])      # a ring on the middle of his stomach, clear of the fold of his hip
def glutes(m): c=m.at('gmax')+[.022,-.005]; v=np.array([.75,.66]); m.arrow([c+v*.16/m.z,c+v*.10*(1-m.grow(.4))/m.z])      # from the open ground under his thigh, its head on the red
def squeeze(m):      # two arrows meeting on the red: the muscle shortens
    c=m.at('gmax')+[.002,-.005]; v=np.array([1.,-.5])/np.hypot(1.,.5); g=m.grow(.5)
    for s in(-1,1): m.arrow([c+v*s*.125/m.z,c+v*s*(.06-.034*g)/m.z],size=.022)
def fault(m):      # the straight line stays where it was; his hips leave it
    j=0 if m.p=='high' else m.i; a,b=m.at('sblS',j),m.at('sblK',j); h=m.at('sblH'); d=np.interp(h[0],[a[0],b[0]],[a[1],b[1]])-h[1]; g=min(1,max(0,d)/.03) if m.p=='high' else 0; m.line([a,b],a=1-.25*g)
    if g>.2: m.line([m.at('sblS'),h,m.at('sblK')],AMBER,.0095,g); m.dot(h,.012,AMBER,g)
    for q in(a,b): m.dot(q,.012)
MARKS.update({None:lambda m:None}); MARKS.update(up=up,slide=slide,press=press,line=line,brace=brace,glutes=glutes,squeeze=squeeze,fault=fault); ON.update(glutes='b',squeeze='b',brace='b',line='b',fault='b',slide='k',press='k')
