# The wall slide with a small towel. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' and 'back' parts go from hands low, feet level (0) to stepped in, hands high (1).
# It is taught from behind him and to one side: both hands, the towel, his shoulders and the wall in front of him all show, and the words keep the open wall over his back.
BEATS=[
 B([('next',.3),('name',1.3),('works',3.)],[('rep','real',0,0,.3),('rep','real',0,1,2.6),('rep','real',1,1,.5),('rep','real',1,0,2.),('rep','real',0,0,.1)],[C(3.2,5.2,'Delts','your shoulders'),('land',3.4,5.2,'wsdelt',.9,.45)]),
 B([('kit',.35),('setup0',2.7)],[('stand','plain',0,1,2.4),('stand','plain',1,0,2.4),('stand','plain',0,1,1.6)],[C(.4,2.5,'A wall','and a small towel'),C(2.7,6.3,'Stand tall','close enough to touch it'),('near',3.2,6.3)]),
 B([('setup1',.4)],[('flat','plain',0,0,.8),('flat','plain',0,1,1.9),('flat','plain',1,0,1.9),('flat','plain',0,0,.8)],[C(.5,5.2,'Small towel','helps your hands slide'),('slides',2.2,5.2)]),
 B([('setup2',.4)],[('roll','plain',0,0,.4),('roll','plain',0,1,1.6),('roll','plain',1,1,1.9),('out','plain',0,1,1.)],[C(.5,3.8,'Thumbs toward you','edges of your hands on the towel'),('little',1.9,3.8)]),
 B([('move0',.4)],[('rep','plain',0,0,.4),('rep','plain',0,1,6.6),('rep','plain',1,1,.9)],[C(.4,2.2,'Step in'),('stepin',.5,2.2),C(2.3,4.1,'Press gently','into the wall'),('press',2.4,4.1),C(4.2,7.7,'Hands slide up','together'),('up',4.3,7.1)]),
 B([('move1',.3)],[('rep','plain',1,0,4.5),('rep','plain',0,0,.6)],[C(.3,4.9,'Slide down slowly','back to where you started'),('down',.4,4.2)]),
 B([('feel0',.7)],[('turn','plain',0,1,1.),('back','real',0,0,.3),('back','real',0,1,2.6),('back','real',1,1,.3),('back','real',1,.3,1.6)],[C(1.2,5.6,'Shoulders','and upper back')]),
 B([('watch0',.3)],[('shrug','plain',0,1,2.6),('shrug','plain',1,1,1.2),('fix','plain',0,1,2.3),('fix','plain',1,1,.8)],[C(.8,3.7,'Not this','shoulders up to your ears',True),('ears',1.4,3.7),C(3.9,6.9,'This','reach through your little fingers'),('reachup',4.2,6.9)]),
 B([('remember',.1),('key',1.)],[('home','plain',0,1,1.),('rep','plain',1,0,4.2),('rep','plain',0,0,.7)],[C(1.1,5.6,'Slowly','only as high as is comfortable')]),
]
REP=[('rep','real',0,0,.3),('rep','real',0,1,3.3),('rep','real',1,1,.4),('rep','real',1,0,3.),('rep','real',0,0,.3)]      # hands low, up as he steps in, slowly down as he steps back; starts and ends low, so it joins the lesson and itself
REMIND=[('Reach','through your little fingers',.3,4.,'up',.6),('Slide down slowly','back to where you started',3.6,7.,'down',4.)]
SAME={'Reach':'watch0','Slide down slowly':'move1'}
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.17/m.z,c+v*(.05-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def near(m):      # along the floor, from his toes to the wall
    a,b=m.at('wstoe'),m.at('wsfoot'); m.line([a,a+(b-a)*m.grow(.6)]); m.dot(a,.012); m.dot(b,.012,WHITE,m.grow(.6))
def wall(m,n,lo,hi): a=np.array(A(m.p)['wslow'][0]); b=np.array(A(m.p)['wstop'][0]); return a+(b-a)*lo,a+(b-a)*hi      # up the open wall beside the towel
def slides(m):      # the towel goes up and down with his hands
    c=m.at('wsnow'); g=.05+.04*m.grow(.5)
    for s in(-1,1): m.arrow([c+[0,s*.02],c+[0,s*g]])
def little(m):      # along the little-finger edge of the near hand
    a,b=m.at('wsheel'),m.at('wstip'); m.line([a,a+(b-a)*m.grow(.5)])
def stepin(m): a,b=m.at('wsgo0',0),m.at('wsgo1',0); m.arrow([a,a+(b-a)*(.4+.6*m.grow(.7))])      # on the floor, beside the foot that steps
def press(m): a,b=m.at('wsair'),m.at('wswall'); m.arrow([a,a+(b-a)*(.4+.6*m.grow(.6))])      # into the wall
def up(m): a,b=wall(m,None,0,1); m.arrow([a,a+(b-a)*(.25+.75*m.grow(1.6))])
def down(m): a,b=wall(m,None,1,0); m.arrow([a,a+(b-a)*(.25+.75*m.grow(1.6))])
def ears(m):      # his shoulders have gone up: on the open wall beside the far one
    c=m.at('wsfar'); m.arrow([c+[-.07,.12],c+[-.07,.12-.14*m.grow(.6)]],AMBER)
def reachup(m): c=m.at('wsnow'); m.arrow([c+[0,.02],c+[0,.02-.13*m.grow(.7)]])
MARKS.update(land=land,near=near,slides=slides,little=little,stepin=stepin,press=press,up=up,down=down,ears=ears,reachup=reachup); ON.update(land='bk',near='bk',little='bk',stepin='bk',ears='bk',up='k',down='k',slides='k',press='k',reachup='k')
