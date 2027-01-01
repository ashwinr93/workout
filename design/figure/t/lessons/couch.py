# The couch stretch, a timed hold: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are. Getting out of it has no source, so it is neither shown nor mentioned.
# Parts: 'stand' (hands free, then a hand on the chair), 'up' (the foot goes up; 'foot' the end of that, close), 'in' (from standing until the knee is down, DOWN of the way), 'step' (on from there, nearer: the other foot forward by STEPPED, hands to the thigh by 1; 'hands' the end of that, close), 'tuck', 'rise' (to the hold), 'hold' and 'work' (one breath in; 'work' with the muscles; 'quads' and 'flex' with one of them). 'tuckz' to 'lower': from the side, with the bones; 'fault' is the mistake and 'lower' the way out of it. 'glute': the tuck again from behind, with the muscle that does it.
DOWN=.5; STEPPED=(.80-DOWN)/(1-DOWN)
BEATS=[
 B([('next',.3),('name',1.3),('works',2.69)],[('hold','plain',0,1,1.5),('hold','plain',1,0,1.5),('quads','real',0,0,1.3),('flex','real',0,0,1.9)],[C(3.05,4.3,'Quads'),('land',3.1,4.3,'thighM',.5,.87),C(4.4,6.1,'Hip flexors','front of your hip'),('land',4.45,6.1,'flexor',.75,-.9)]),
 B([('kit',.35),('setup0',2.9)],[('stand','plain',0,0,2.6),('up','plain',0,1,2.5),('foot','plain',1,1,1.6)],[C(.4,1.4,'A couch or wall'),('point',.45,1.4,'seatM',-.25,-.97,.15),C(1.5,2.5,'And a cushion'),('pad',1.55,2.5),C(2.9,6.5,'Top of one foot','on the couch'),('point',5.3,6.5,'footTop',.1,-.99,.15)]),
 B([('setup1',.3)],[('stand','plain',0,0,.3),('stand','plain',0,1,1.5),('stand','plain',1,1,2.2)],[C(.3,3.8,'Hold on','to a chair or a wall'),('point',1.9,3.8,'fistL',.55,-.84,.15)]),
 B([('setup2',.3)],[('in','plain',0,0,.2),('in','plain',0,DOWN,2.6),('in','plain',DOWN,DOWN,1.2)],[C(.3,3.8,'Knee down','on to the cushion'),('downto',.3,2.)]),
 B([('setup3',.3)],[('step','plain',0,0,.3),('step','plain',0,STEPPED,1.7),('step','plain',STEPPED,STEPPED,2.)],[C(.3,3.9,'Foot forward','knee over the ankle'),('over',2.,3.9)]),
 B([('setup4',.3)],[('step','plain',STEPPED,1,1.7),('step','plain',1,1,.3),('hands','plain',1,1,1.9)],[C(.3,1.9,'Hands','on your front thigh'),C(2.05,3.8,'Or a chair','or the floor'),('chair',2.1,3.8)]),
 B([('move0',.4)],[('tuckz','bone',0,0,.9),('tuckz','bone',0,1,2.2),('tuckz','bone',1,1,2.6)],[C(.5,3.,'Tuck','your tailbone under'),('tilt',.5,5.6),C(3.1,5.6,'Hips level','spares your lower back')]),
 B([('move1',.2)],[('risez','bone',0,1,2.2),('risez','bone',1,1,1.)],[C(.2,3.1,'Rise','while it stays tucked'),('tilt',0.,3.1),('height',.3,2.6)]),
 B([('move2',.3)],[('hold','plain',0,1,1.7),('hold','plain',1,0,2.4)],[C(.35,4.,'Breathe slowly','ease on each breath out')]),
 B([('feel0',.3)],[('work','real',0,0,.3),('work','real',0,1,1.5),('work','real',1,0,1.9)],[C(.4,3.6,'Feel it here','front of hip and thigh'),('land',.5,3.6,'thighM',.5,.87)]),
 B([('watch0',.3)],[('risez','bone',1,1,.4),('fault','bone',0,1,1.9),('fault','bone',1,1,1.3),('lower','bone',0,1,1.8),('lower','bone',1,1,1.8)],[('tilt',.3,7.2),C(.6,3.5,'Not this','lower back arched',True),C(3.8,7.2,'This','stay lower, hips level'),('height',3.9,5.8)]),
 B([('remember',.1),('key',1.)],[('glute','real',0,0,1.1),('glute','real',0,1,2.),('glute','real',1,1,1.2)],[C(1.,4.2,'Squeeze','your back glute'),('tucked',1.1,4.2)]),
 B([],[('work','real',0,0,.5)],[]),
]
# getting in, silent: from standing with his hands free to the first picture of the hold, at a pace to follow; no marks, since the app mirrors it
GETIN=[('stand','plain',0,0,.7),('stand','plain',0,1,1.5),('stand','plain',1,1,.3),('up','plain',0,1,3.3),('up','plain',1,1,.5),('in','plain',0,DOWN,3.7),('in','plain',DOWN,DOWN,.5),('step','plain',0,0,.4),('step','plain',0,STEPPED,1.9),('step','plain',STEPPED,STEPPED,.4),('step','plain',STEPPED,1,1.7),('step','plain',1,1,.3),('tuck','plain',0,1,1.6),('tuck','plain',1,1,.3),('rise','plain',0,1,2.2),('work','real',0,0,.7)]
GETWORDS=[('Hold on','to a chair or a wall',.7,2.4),('Foot up','top of it on the couch',2.6,6.1),('Knee down','on to the cushion',6.4,10.4),('Foot forward','knee over the ankle',10.7,13.1),('Hands','on your front thigh',13.3,15.1),('Tuck, then rise','while it stays tucked',15.3,19.3)]
REP=[('work','real',0,1,2.6),('work','real',1,0,3.2),('work','real',0,0,.2)]      # one breath, a little longer out than in; starts and ends breathed out
REMIND=[('Squeeze','your back glute',.6,5.4,'glute',.6),None,('Breathe slowly','ease on each breath out',.6,5.4,None,0),None]
SAME={'Squeeze':'key','Breathe slowly':'move2','Hold on':'setup1','Foot up':'setup0','Knee down':'setup2','Foot forward':'setup3','Hands':'setup4','Tuck, then rise':'move0'}
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.20/m.z,c+v*(.07-.045*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def pad(m): c=m.at('pad')-[.012,.018]; v=np.array([-.4,-.92]); m.arrow([c+v*.18/m.z,c+v*.05*(1-m.grow(.4))/m.z])      # its head on the cushion
def downto(m): k,c=m.at('knee'),m.at('pad')-[.03,.06]; m.arrow([k+[.0,.055],c]) if c[1]-k[1]>.12 else None      # from under his knee to the cushion
def over(m): a,b=m.at('kneeL'),m.at('ankleL'); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
def tilt(m):      # the line of his hips: level while the tailbone is tucked. As he tucks, the tipped line it started from stays behind, faint (an arrow beside his buttock read as one for his foot). In the mistake the level line stays where it was and an amber one tips with his hips; coming out of it that one levels and turns white
    if m.p=='lower': g=1-min(1,m.i/m.last*1.15); m.line([np.array(A('fault')[n][0]) for n in('beltB','beltF')],a=.65*g) if g>.06 else None; m.line([m.at('beltB'),m.at('beltF')],tuple(round(x+(y-x)*g) for x,y in zip(WHITE,AMBER)),.0095); return
    if m.p=='tuckz': m.line([m.at('beltB',0),m.at('beltF',0)],a=.4*min(1,m.i/m.last*2.5))
    j=0 if m.p=='fault' else None; a,b=m.at('beltB',j),m.at('beltF',j); g=min(1,m.i/m.last*1.6) if m.p=='fault' else 0.; m.line([a,b],a=1-.35*g)
    if g>.06: c=tuple(round(x+(y-x)*g) for x,y in zip(WHITE,AMBER)); m.line([m.at('beltB'),m.at('beltF')],c,.0095,min(1,g*2))
def tucked(m): m.line([m.at('beltB'),m.at('beltF')],w=.0095)      # the same line in the last lesson picture: the squeeze levels it
def height(m):      # behind his shoulders: up as he rises, down as he comes lower
    c=m.reach(m.at('shoulder',0),(-1,0),.05); d=1 if m.p=='lower' else -1; k=.065*max(.3,m.grow(.5)); m.arrow([c-[0,d*k],c+[0,d*k]])
def chair(m): c=np.array([.80,.69]); v=np.array([.35,-.94]); m.arrow([c+v*.20/m.z,c+v*(.07-.045*m.grow(.4))/m.z])      # at the seat of the chair (the camera and the chair are still)
def glute(m): c=m.at('glute')-[0,.045]; v=np.array([-.9,-.44]); m.arrow([c+v*.175/m.z,c+v*(.03-.04*m.grow(.4))/m.z])      # at the buttock he squeezes, from behind him, over the foot on the couch
MARKS.update({None:lambda m:None,'land':land,'glute':glute,'pad':pad,'downto':downto,'over':over,'tilt':tilt,'tucked':tucked,'height':height,'chair':chair}); ON.update(land='bk',over='b',tilt='bk',tucked='bk',glute='bk',height='k',chair='bk',downto='k',pad='k')
