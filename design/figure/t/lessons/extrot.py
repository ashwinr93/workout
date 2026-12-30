# The side-lying external rotation. Read by lesson.py, which says what B, C, REP, REMIND, SAME and the marks' m are.
# Parts: 'work' (a rep, all of him, the forearm in front of his stomach 0, a little above level 1: the view he trains beside), 'high' (the same from his feet's end and low, where the turn is an arc), 'near' (the same close to), 'back' (from behind, for the red), 'lie' (ready, no towel yet, the camera coming in), 'tuck' (the elbow comes down on the towel), 'bend' (to a right angle), 'ease' (the mistake: at the top, the forearm still, shoulder down 0, by his ear 1).
BEATS=[
 B([('next',.3),('name',1.3),('works',3.5)],[('work','plain',0,0,.3),('work','plain',0,1,2.),('work','plain',1,1,.9),('back','real',.85,.85,1.),('back','real',.85,.45,1.6)],[C(3.55,5.6,'Rear delts','back of the shoulder'),('onto',3.6,5.6,'xrDelt',-.35,-.95)]),
 B([('kit',.3),('setup0',3.4)],[('near','plain',0,0,3.2),('lie','plain',0,1,4.),('lie','plain',1,1,.8)],[C(.35,3.1,'Dumbbell','cushion and small towel'),('ring',.45,1.25,'xrDb',.115),('ring',1.3,2.15,'xrPil',.095,.105,-.055),('ring',2.2,3.1,'xrTow',.085,.01,.0),C(3.4,5.5,'Lie on your side','working arm on top'),C(5.6,7.9,'Head on a cushion','knees bent')]),
 B([('setup1',.3)],[('tuck','plain',0,0,.9),('tuck','plain',0,1,1.9),('tuck','plain',1,1,3.7)],[C(.4,3.4,'Tuck in a towel','between elbow and side'),('ring',.9,3.4,'xrTow',.1,.055,.01),C(3.6,6.4,'It helps your arm','turn, not lift away')]),
 B([('setup2',.3)],[('bend','plain',0,0,.2),('bend','plain',0,1,1.9),('bend','plain',1,1,2.8)],[C(.4,3.1,'Bend your elbow','to a right angle'),('corner',2.1,3.1),C(3.2,4.8,'Dumbbell','in front of your stomach'),('ring',3.3,4.8,'xrDb',.115)]),
 B([('move0',.4)],[('high','plain',0,0,.6),('high','plain',0,1,3.),('high','plain',1,1,1.)],[C(.5,2.5,'Forearm up','slowly, breathing out'),('arc',.5,3.5,1),C(2.6,4.5,'Elbow stays put','on the towel'),('hinge',2.6,4.5)]),
 B([('move1',.2)],[('high','plain',1,1,3.2)],[C(.2,3.1,'Stop about here','sooner if it feels loose')]),
 B([('move2',.2)],[('high','plain',1,1,.3),('high','plain',1,0,2.8),('high','plain',0,0,.4),('work','plain',0,0,.4),('work','plain',0,1,2.),('work','plain',1,1,.5)],[C(.2,3.2,'Lower slowly','breathing in'),('arc',.4,3.1,0),C(4.,6.3,'And up again','breathing out')]),
 B([('feel0',.4)],[('back','real',.85,.85,.4),('back','real',.85,.45,2.),('back','real',.45,.85,2.),('back','real',.85,.85,.4)],[C(.5,2.4,'Back of the shoulder'),('onto',.7,2.4,'xrDelt',-.35,-.95),C(2.5,4.6,'Upper back'),('onto',2.6,4.6,'xrBlade',-.35,-.95)]),
 B([('watch0',.5)],[('ease','plain',0,0,.8),('ease','plain',0,1,1.4),('ease','plain',1,1,1.5),('ease','plain',1,0,1.4),('ease','plain',0,0,1.5)],[C(1.1,3.6,'Not this','shoulder up by the ear',True),('gap',1.2,3.6,True),C(4.3,6.3,'This','shoulder away from ear'),('gap',4.5,6.3,False)]),
 B([('remember',.2),('key',1.1)],[('near','plain',0,0,.3),('near','plain',0,1,1.8),('near','plain',1,0,2.),('work','plain',0,0,.9)],[C(1.1,4.,'Elbow tucked in','against the towel'),('ring',1.2,4.,'xrElb',.062,.006,.012)]),
]
REP=[('work','plain',0,1,2.),('work','plain',1,1,.7),('work','plain',1,0,2.9),('work','plain',0,0,.5)]      # up, still for a moment, slowly down
REMIND=[('Elbow tucked in','against the towel',.3,5.6,'ring',.5,'xrElb',.048,.02,.012),('Lower slowly','breathing in',2.7,5.8,None,0),('Then switch','same on your other side',.3,5.6,None,0)]
SAME={'Elbow tucked in':'key','Lower slowly':'move2'}
def onto(m,n,x,y): c=m.at(n); c=c+(m.at('xrElb')-c)*(.2 if n=='xrDelt' else 0); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.17/m.z,c+v*(.05-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def ring(m,n,R,x=0,y=0): c=m.at(n)+np.array([x,y])/m.z; m.line([c+np.array([np.cos(g),np.sin(g)])*R*(1.25-.25*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)])      # round a thing: the dumbbell and the hand on it, the cushion, the towel under his arm, his elbow
def arcs(m,up):      # what is left of the forearm's way, on an arc of its own beyond the hand and clear of his face; its lowest part is left out, where it would point at his other arm
    c=m.at('xrElb'); q=np.array([c+(m.at(f'xrarc{n}')-c)*1.23 for n in range(13)]); u=m.i/m.last; t=np.linspace(max(u*12,7.),12,30) if up else np.linspace(max(u*12-1.,7.),7.,30); return np.array([[np.interp(x,range(13),q[:,j]) for j in(0,1)] for x in t])
def arc(m,up):
    q=arcs(m,up); l=np.linalg.norm(np.diff(q*m.z,axis=0),axis=1).sum(); l>.05 and m.arrow(q,a=min(1.,(l-.05)/.04))
def hinge(m): c=m.at('xrElb'); m.dot(c,.013); m.line([c+np.array([np.cos(g),np.sin(g)])*(.028+.02*m.grow(.5))/m.z for g in np.linspace(0,2*np.pi,40)])
def corner(m):      # the right angle, along the middle of the two parts of his arm
    s,e,w=(m.at(n) for n in('xrSho','xrElb','xrWri')); a,b=s-e,w-e; c=e+a*.13+b*.1; m.line([c+a*.55,c,c+b*.6],w=.0105)
def gap(m,bad):      # the room between his ear and his shoulder: amber as it closes, white with the shoulder down
    a,b=m.at('xrEar'),m.at('xrNck'); d=(b-a)*m.z; d/=np.linalg.norm(d); o=np.array([0,-.05]); p,q=a+o+d*.03/m.z,b+o; m.arrow([q,p] if bad else [p,q],AMBER if bad else WHITE)
MARKS.update({None:lambda m:None,'onto':onto,'ring':ring,'arc':arc,'hinge':hinge,'corner':corner,'gap':gap}); ON.update(onto='bk',ring='bk',hinge='bk',corner='bk')
