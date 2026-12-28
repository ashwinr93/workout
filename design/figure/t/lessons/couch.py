# The couch stretch, a timed hold: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are. Getting out of it has no source, so it is neither shown nor mentioned.
# Parts: 'stand' (hands free, then a hand on the chair), 'up' (the foot goes up), 'in' (knee down by DOWN, the other foot forward by STEP, hands to the thigh by 1), 'tuck', 'rise' (to the hold), 'hold' and 'work' (one breath in; 'work' with the muscles). 'near' to 'back': the same, close and from the side, with the bones; 'fault' is the mistake and 'lower' the way out of it.
DOWN,STEP=.55,.80
BEATS=[
 B([('next',.4),('name',1.4),('sets',3.2),('target',4.4)],[('rise','plain',0,0,.8),('rise','plain',0,1,2.6),('hold','plain',0,1,1.6),('hold','plain',1,0,1.8)]),
 B([('works',.35)],[('work','real',0,0,.6),('work','real',0,1,1.6),('work','real',1,0,2.2)],[C(.9,2.35,'Quads'),('spot',1.,2.35,'quads'),C(2.4,4.2,'Hip flexors'),('spot',2.4,4.2,'hipflexors')]),
 B([('kit',.35),('setup0',3.1)],[('stand','plain',0,0,1.6),('stand','plain',0,1,1.5),('up','plain',0,1,3.),('up','plain',1,1,1.1)],[C(.35,1.55,'A couch or wall'),C(1.6,2.9,'A cushion','in front of the couch'),('spot',1.65,2.9,'pad'),C(3.1,7.,'Foot up','top of it on the couch'),('spot',5.9,7.,'footTop')]),
 B([('setup1',.3)],[('up','plain',1,1,4.2)],[C(.3,3.9,'Hold on','to a chair or a wall'),('spot',.4,3.9,'fistL')]),
 B([('setup2',.2)],[('in','plain',0,DOWN,3.1),('in','plain',DOWN,DOWN,.9)],[C(.2,3.8,'Knee down','onto the cushion'),('downto',.3,2.6)]),
 B([('setup3',.2)],[('in','plain',DOWN,STEP,1.9),('in','plain',STEP,STEP,2.)],[C(.2,3.7,'Other foot forward','knee over the ankle'),('over',2.,3.7)]),
 B([('setup4',.2)],[('in','plain',STEP,1,1.6),('in','plain',1,1,1.1),('near','plain',0,1,1.)],[C(.2,3.4,'Hands','on your thigh, a chair or the floor'),('spot',1.5,2.7,'palms')]),
 B([('move0',.4)],[('near','bone',1,1,.5),('tuckz','bone',0,0,.4),('tuckz','bone',0,1,2.2),('tuckz','bone',1,1,2.5)],[C(.5,5.4,'Tuck','your tailbone slightly under'),('tilt',.5,5.4),('under',.9,3.4)]),
 B([('move1',.2)],[('risez','bone',0,1,2.4),('risez','bone',1,1,.9)],[C(.2,3.1,'Rise','only while it stays tucked'),('tilt',0.,3.1)]),
 B([('move2',.9)],[('back','plain',0,1,.9),('hold','plain',0,1,1.8),('hold','plain',1,0,2.2)],[C(1.,4.7,'Breathe slowly','ease on each breath out')]),
 B([('feel0',.2)],[('work','real',0,0,.3),('work','real',0,1,1.6),('work','real',1,0,1.9)],[C(.3,3.6,'Feel it here','front of the hip and thigh'),('stretched',.4,3.6)]),
 B([('watch0',.9)],[('back','bone',1,0,.9),('fault','bone',0,0,.4),('fault','bone',0,1,1.9),('fault','bone',1,1,1.2),('lower','bone',0,1,1.8),('lower','bone',1,1,1.7)],[('tilt',.9,7.8),C(2.1,4.4,'Not this','Lower back arched',True),C(5.3,7.8,'This','Stay lower, hips level')]),
 B([('remember',.1),('key',1.)],[('lower','plain',1,1,2.),('risez','plain',0,1,1.3),('back','plain',0,1,.9),('work','real',0,0,1.)],[C(1.,3.1,'Squeeze','the glute of your back leg'),('glute',1.,3.1)]),
]
# getting in, silent: from standing with his hands free to the first picture of the hold, at a pace to follow; no marks, since the app mirrors it
GETIN=[('stand','plain',0,0,.7),('stand','plain',0,1,1.5),('up','plain',0,1,3.3),('up','plain',1,1,.5),('in','plain',0,DOWN,3.7),('in','plain',DOWN,DOWN,.4),('in','plain',DOWN,STEP,1.9),('in','plain',STEP,STEP,.4),('in','plain',STEP,1,1.7),('in','plain',1,1,.3),('tuck','plain',0,1,1.6),('tuck','plain',1,1,.3),('rise','plain',0,1,2.2),('work','real',0,0,1.)]
GETWORDS=[('Hold on','to a chair or a wall',.7,2.2),('Foot up','top of it on the couch',2.4,5.6),('Knee down','onto the cushion',6.,9.8),('Foot forward','knee over the ankle',10.1,12.2),('Hands','on your front thigh',12.5,14.4),('Tuck, then rise','only while it stays tucked',14.6,18.4)]
REP=[('work','real',0,1,2.6),('work','real',1,0,3.2),('work','real',0,0,.2)]      # one breath, a little longer out than in; starts and ends breathed out
REMIND=[('Squeeze','the glute of your back leg',.6,5.4,'glute',.6),None,('Breathe slowly','ease on each breath out',.6,5.4,None,0),None]
SAME={'Squeeze':'key','Breathe slowly':'move2'}
def downto(m): k,c=m.at('knee'),m.at('pad')-[.03,.06]; m.arrow([k+[.0,.055],c]) if c[1]-k[1]>.12 else None      # from under his knee to the cushion
def over(m): a,b=m.at('kneeL'),m.at('ankleL'); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
def tilt(m):      # the line of his hips: level while the tailbone is tucked. In the mistake the level line stays where it was and an amber one tips with his hips; coming out of it that one levels and turns white
    if m.p=='lower': g=1-min(1,m.i/m.last*1.15); m.line([np.array(A('fault')[n][0]) for n in('beltB','beltF')],a=.65*g) if g>.06 else None; m.line([m.at('beltB'),m.at('beltF')],tuple(round(x+(y-x)*g) for x,y in zip(WHITE,AMBER)),.0095); return
    j=0 if m.p=='fault' else None; a,b=m.at('beltB',j),m.at('beltF',j); g=min(1,m.i/m.last*1.6) if m.p=='fault' else 0.; m.line([a,b],a=1-.35*g)
    if g>.06: c=tuple(round(x+(y-x)*g) for x,y in zip(WHITE,AMBER)); m.line([m.at('beltB'),m.at('beltF')],c,.0095,min(1,g*2))
def under(m):      # his tailbone going down and under, close round his buttock: its tip may touch the calf behind
    c=m.at('hip'); r=m.at('beltB')-c; R=np.hypot(*(r*m.z)); f=m.grow(1.6); m.arrow([c+np.array([np.cos(a),np.sin(a)])*.9*R/m.z for a in np.radians(np.linspace(203,203-46*max(.12,f),24))])
def stretched(m):      # in front of the back thigh: pulled long
    a,b=m.at('thighT'),m.at('thighB'); m.arrow([a,b]); m.P.head(a,(a-b)*m.z,WHITE,.026,m.a)
def glute(m): m.dot(m.at('glute')+np.array([.038,-.038] if m.p=='work' else [.032,-.02]))      # on the buttock he squeezes, a little in from its edge; clear of the red in the loop
MARKS.update({None:lambda m:None,'glute':glute,'downto':downto,'over':over,'tilt':tilt,'under':under,'stretched':stretched}); ON.update(over='b',tilt='b',glute='b',under='b')
