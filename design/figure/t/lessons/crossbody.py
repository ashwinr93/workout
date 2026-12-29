# The cross-body shoulder stretch, a timed hold: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are.
# Parts, his whole body: 'stand' (his shoulders let go), 'raise' (one arm across), 'take' (the other hand to its elbow), 'pull', 'hold' and 'work' (one breath in; 'work' with the muscle). 'near': taking hold, close. 'draw': the pull, from the side and above, the only view here in which it doesn't point straight away. 'rear': the hold from behind and to the side, where the muscle is. 'go' and 'into': the opening, all of it in one go with the muscle red, first from in front, then its last part from where 'rear' sees it. 'roll': the mistake, and its way back. 'drop': the shoulder from beside his ear, down.
EVEN={'go','into'}      # their move eases by itself
BEATS=[
 B([('next',.3),('name',1.3),('works',3.35)],[('go','real',0,1,2.35),('into','real',0,1,1.4),('rear','real',0,1,2.1)],[C(3.4,5.7,'Rear delts','back of your shoulder'),('onto',3.7,5.7)]),
 B([('setup0',.4)],[('stand','plain',0,0,1.),('stand','plain',0,1,1.3),('stand','plain',1,1,1.6)],[C(.4,3.7,'Stand or sit tall','shoulders relaxed'),('letgo',1.2,3.7)]),
 B([('move0',.3)],[('raise','plain',0,0,.2),('raise','plain',0,1,2.8),('raise','plain',1,1,1.4)],[C(.3,4.2,'Arm across','about shoulder height'),('height',.7,4.2)]),
 B([('move1',.3)],[('near','plain',0,1,2.3),('near','plain',1,1,.3),('draw','plain',0,0,.4),('draw','plain',0,1,1.7),('draw','plain',1,1,1.2)],[C(.3,2.5,'Hold the elbow','with your other hand'),C(2.7,5.7,'Gently pull','toward your chest'),('pull',2.8,5.7)]),
 B([('feel0',.4)],[('rear','real',0,1,1.9),('rear','real',1,0,2.4)],[C(.5,4.1,'Feel it here','back of the shoulder'),('along',.6,4.1)]),
 B([('watch0',.5)],[('roll','plain',0,0,.8),('roll','plain',0,1,1.5),('roll','plain',1,1,1.4),('roll','plain',1,0,1.3),('roll','plain',0,0,2.6)],[C(1.2,3.6,'Not this','shoulder rolls forward',True),('rolls',1.2,3.6),C(3.8,7.4,'This','shoulder blade back'),('backed',4.,7.4)]),
 B([('remember',.3),('key',1.3)],[('drop','plain',0,0,1.5),('drop','plain',0,1,1.5),('drop','plain',1,1,1.6)],[C(1.3,4.4,'Shoulder down','away from your ear'),('down',1.4,4.4)]),
 B([],[('work','real',0,1,1.9),('work','real',1,0,2.3)]),
]
# getting in, silent, as long as changing sides takes: from standing with his arms by his sides to the first picture of the hold; no marks, since the app mirrors it
GETIN=[('raise','plain',0,0,.2),('raise','plain',0,1,1.9),('take','plain',0,1,1.6),('pull','plain',0,1,.8),('work','real',0,0,.5)]
GETWORDS=[('Arm across','about shoulder height',.2,2.1),('Hold the elbow','then gently pull',2.3,4.7)]
REP=[('work','real',0,1,2.6),('work','real',1,0,3.2),('work','real',0,0,.2)]      # one breath, a little longer out than in; his arm comes in a little with each breath out
REMIND=[('Shoulder down','away from your ear',.6,5.4,'down',.6),None,('Gently pull','toward your chest',.6,5.4,None,0),None]
SAME={'Shoulder down':'key','Gently pull':'move1','Arm across':'move0','Hold the elbow':'move1'}
def onto(m): c=m.at('xbRear'); v=np.array([-.55,1.]); m.arrow([c+v*.17/m.z,c+v*(.075-.025*m.grow(.4))/m.z])      # from under his arm up to the back of that shoulder
def along(m):      # pulled long: from his back round toward the arm
    a,b=m.at('xbLongA',0),m.at('xbLongB',0); g=.35+.65*m.grow(.7); c=(a+b)/2+np.array([.0,.05]); t=np.linspace(-g,g,24)[:,None]; q=c+(b-a)/2*t-np.array([0,.03])*t*t; m.arrow(q); m.P.head(q[0],(q[0]-q[1])*m.z,WHITE,.026,m.a)
def letgo(m):      # both shoulders down
    for n,x in(('xbTop',-1),('xbTopL',1)): c=m.at(n,-1)+[x*.02,-.02]; m.arrow([c-[0,.075],c-[0,.075-.055*max(.25,m.grow(.6))]])
def height(m): y=m.at('xbSho',-1)[1]; x=m.at('xbSho',-1)[0]-.12; g=max(.03,m.grow(.6)); m.behind([x,y],[x+(.915-x)*g,y])      # shoulder height, there for his arm to come up to
def pull(m): a,b=m.at('xbElb0'),m.at('xbElb'); v=(b-a); m.arrow([a,a+v*(.45+.4*m.grow(.6))])      # in front of the elbow, the way it is drawn in
def cap(m,*q): return m.at('xbSho',*q)+[-.012,-.075]      # the point of the shoulder, above where the arm hangs from it
def rolls(m): a,b=cap(m,0),cap(m); m.dot(a,.012,WHITE,.6); np.hypot(*((b-a)*m.z))>.03 and m.arrow([a,b],AMBER)
def backed(m): a,b=cap(m,-1),cap(m); np.hypot(*((b-a)*m.z))>.03 and m.arrow([a,b])
def down(m):      # from beside his ear down to the shoulder, its tip riding on the shoulder as it sinks
    e,s=m.at('xbEar',-1),m.at('xbTop',-1); x=s[0]*.75+e[0]*.25 if m.p=='drop' else s[0]-.012; y0=max(e[1]-.02,s[1]-.192); y1=min(s[1],m.at('xbTop')[1])-.034; m.arrow([[x,y0],[x,y0+max(.03,(y1-y0)*max(.25,m.grow(.8)))]])
MARKS.update({None:lambda m:None,'onto':onto,'along':along,'letgo':letgo,'height':height,'pull':pull,'rolls':rolls,'backed':backed,'down':down}); ON.update(onto='b',along='b',rolls='b',backed='b',pull='b')
