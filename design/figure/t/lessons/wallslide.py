# The wall slide with a small towel. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' and 'back' parts go from hands low, feet level (0) to stepped in, hands high (1).
# The step and the press are each shown close to, on the way up, because they are too small to see in the whole picture.
# It is taught from behind him and to one side: both hands, the towel, his shoulders and the wall in front of him all show, and the words keep the open wall over his back.
BEATS=[
 B([('next',.3),('name',1.3),('works',3.)],[('rep','real',0,0,.3),('rep','real',0,1,2.6),('rep','real',1,1,1.8),('rep','real',1,0,1.9),('rep','real',0,0,.1)],[C(3.2,5.6,'Delts','your shoulders'),('land',3.4,4.9,'wsdelt',.9,.45)]),
 B([('kit',.35),('setup0',2.7)],[('stand','plain',0,1,2.4),('stand','plain',1,0,2.4),('stand','plain',0,1,1.6)],[C(.4,2.5,'A wall','and a small towel'),C(2.7,6.3,'Stand tall','close to the wall'),('near',3.2,6.3)]),
 B([('setup1',.4)],[('flat','plain',0,0,.8),('flat','plain',0,1,1.9),('flat','plain',1,0,1.9),('flat','plain',0,0,.8)],[C(.5,5.2,'Small towel','helps your hands slide'),('slides',2.2,5.2)]),
 B([('setup2',.4)],[('roll','plain',0,0,.7),('roll','plain',0,1,1.6),('roll','plain',1,1,1.7),('out','plain',0,1,1.)],[C(1.,4.,'Little-finger edge','thumbs toward you'),('little',2.2,4.)]),
 B([('move0',.3)],[('feet','plain',0,0,.3),('feet','plain',0,1,2.2),('press','plain',0,1,1.8),('rep','plain',.7,1,2.3),('rep','plain',1,1,1.1)],[C(.3,2.4,'Step in','one small step'),('stepin',.4,2.4),C(2.6,4.2,'Press gently','into the wall'),('press',2.7,4.2),C(4.4,7.5,'Hands slide up','together'),('up',4.4,6.8)]),
 B([('move1',.3)],[('rep','plain',1,0,4.5),('rep','plain',0,0,.6)],[C(.3,4.9,'Slide down slowly','back to where you started'),('down',.4,4.2)]),
 B([('feel0',.7)],[('turn','plain',0,1,1.),('back','real',0,0,.3),('back','real',0,1,2.6),('back','real',1,1,.3),('back','real',1,.3,1.6)],[C(1.2,5.6,'Shoulders','and upper back')]),
 B([('watch0',.3)],[('shrug','plain',0,1,2.6),('shrug','plain',1,1,1.2),('fix','plain',0,1,3.2),('fix','plain',1,1,.8)],[C(.8,3.8,'Not this','shoulders up to your ears',True),('ears',1.4,3.8),C(5.1,7.8,'This','reach up, shoulders low'),('reachup',5.4,7.8)]),
 B([('remember',.1),('key',1.)],[('home','plain',0,1,1.),('rep','plain',1,0,4.2),('rep','plain',0,0,.7)],[C(1.1,5.6,'Slowly','only as high as is comfortable')]),
]
REP=[('rep','real',0,0,.3),('rep','real',0,1,3.3),('rep','real',1,1,.4),('rep','real',1,0,3.),('rep','real',0,0,.3)]      # hands low, up as he steps in, slowly down as he steps back; starts and ends low, so it joins the lesson and itself
REMIND=[('Reach up','shoulders stay low',.3,4.,'up',.6),('Slide down slowly','back to where you started',3.6,7.,'down',4.)]
SAME={'Reach up':'watch0','Slide down slowly':'move1'}
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.17/m.z,c+v*(.05-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def near(m):      # along the floor, from his toes to the wall
    a,b=m.at('wstoe'),m.at('wsfoot'); m.line([a,a+(b-a)*max(.05,m.grow(.6))]); [m.line([c-[0,.016],c+[0,.016]],a=k) for c,k in((a,1.),(b,m.grow(.6)))]
def wall(m,n,lo,hi): a=np.array(A(m.p)['wslow'][0]); b=np.array(A(m.p)['wstop'][0]); return a+(b-a)*lo,a+(b-a)*hi      # up the open wall beside the towel
def slides(m):      # the towel goes up and down with his hands
    c=m.at('wsnow'); g=.05+.04*m.grow(.5)
    for s in(-1,1): m.arrow([c+[0,s*.02],c+[0,s*g]])
def little(m):      # along the little-finger edge of the near hand
    a,c,b=(m.at('ws'+n)+[.008,0] for n in('heel','mid','tip')); t=np.linspace(0,max(.05,m.grow(.5)),24)[:,None]; m.line(a*(1-t)*(1-2*t)+c*4*t*(1-t)+b*t*(2*t-1))
def stepin(m): a,b=m.at('wsgo0',0),m.at('wsgo1',0); m.arrow([a,a+(b-a)*(.4+.6*m.grow(.7))])      # on the floor, beside the foot that steps
def press(m): a,b=m.at('wsair'),m.at('wswall'); m.arrow([a,a+(b-a)*(.4+.6*m.grow(.6))])      # into the heel of his far hand: the wall
def up(m): a,b=wall(m,None,0,1); m.arrow([a,a+(b-a)*(.25+.75*m.grow(1.6))])
def down(m): a,b=wall(m,None,1,0); m.arrow([a,a+(b-a)*(.25+.75*m.grow(1.6))])
def ears(m):      # his shoulders have gone up: on the open wall beside the far one
    c=m.at('wsfar'); m.arrow([c+[-.07,.12],c+[-.07,.09-.11*m.grow(.6)]],AMBER)
def reachup(m): c=m.at('wsnow')-[.025,0]; m.arrow([c+[0,.02],c+[0,-.01-.10*m.grow(.7)]])
MARKS.update(land=land,near=near,slides=slides,little=little,stepin=stepin,press=press,up=up,down=down,ears=ears,reachup=reachup); ON.update(land='bk',near='bk',little='bk',stepin='bk',ears='bk',up='k',down='k',slides='k',press='k',reachup='k')
