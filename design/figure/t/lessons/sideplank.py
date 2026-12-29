# Kneeling side plank, a timed hold on the floor: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are.
# Parts: 'in' (all of getting in, at its own pace), 'lie' (the top leg laid on the other), 'prop' (up on the forearm), 'hand' (the top hand to the hip), 'lift' (the hips up into the hold), 'up' (its last two thirds: from sagging to straight), 'feel' (one breath in, near and low), 'roll' (the mistake, from his feet's end: forward, back, and stacked again), 'work' (one breath in, with the muscle).
# Only the first of the two mistakes is taught: the app lets a lesson say one.
EVEN={'lie','prop','hand','lift','in'}      # their move eases by itself
BEATS=[
 B([('next',.3),('name',1.3),('works',2.9)],[('lift','real',0,0,.6),('lift','real',0,1,2.7),('work','real',0,1,1.4),('work','real',1,0,1.5)],[C(3.3,6.1,'Obliques','the side of your waist'),('waist',3.4,6.1)]),
 B([('setup0',.3)],[('lie','plain',0,0,.6),('lie','plain',0,1,1.8),('lie','plain',1,1,2.3)],[C(.3,4.5,'Lie on your side','knees bent and stacked')]),
 B([('setup1',.3)],[('prop','plain',0,1,2.8),('prop','plain',1,1,1.4)],[C(.3,4.,'On your forearm','elbow under shoulder'),('plumb',2.5,4.1)]),
 B([('setup2',.3)],[('hand','plain',0,1,1.5),('hand','plain',1,1,.7)],[C(.3,2.1,'Top hand on hip')]),
 B([('setup3',.2)],[('hand','plain',1,1,3.)],[C(.2,2.9,'Stomach braced','for a steady spine'),('spot',.3,2.9,'kpAbs')]),
 B([('move0',.3)],[('lift','plain',0,1,2.7),('lift','plain',1,1,1.4)],[C(.3,4.,'Lift your hips','straight, knees to head'),('one',2.5,4.1)]),
 B([('move1',.3)],[('work','plain',0,1,2.2),('work','plain',1,0,2.6)],[C(.3,4.7,'Breathe steadily','as you hold')]),
 B([('move2',.3)],[('work','plain',0,0,2.5)],[C(.3,2.4,'Head in line','with your spine'),('neck',.3,2.5)]),
 B([('feel0',.3)],[('feel','real',0,1,2.),('feel','real',1,0,2.2)],[C(.3,4.1,'Feel it here','waist and hip'),('both',.5,4.1)]),
 B([('watch0',.4)],[('roll','plain',0,0,.7),('roll','plain',0,.25,1.),('roll','plain',.25,.25,.4),('roll','plain',.25,.75,1.4),('roll','plain',.75,.75,.3),('roll','plain',.75,1,1.),('roll','plain',1,1,2.3)],[C(1.2,3.8,'Not this','rolling forward or back',True),('stack',.7,7.),C(4.4,7.,'This','hips, shoulders stacked')]),
 B([('remember',.3),('key',1.3)],[('up','real',0,0,1.1),('up','real',0,1,1.9),('up','real',1,1,1.2)],[C(1.3,3.9,'Hips up','and forward'),('raise',1.3,3.9)]),
 B([],[('work','real',0,1,2.4),('work','real',1,0,3.)]),
]
# getting in, silent: from lying on his side to the first picture of the hold; no marks, since the app mirrors it. A change of sides shows its last 8 s, from where he lies still
GETIN=[('in','plain',0,1,9.),('work','real',0,0,1.)]
GETWORDS=[('Lie on your side','knees bent and stacked',.2,2.2),('On your forearm','elbow under shoulder',2.4,4.8),('Top hand on hip','',5.,6.3),('Lift your hips','straight, knees to head',6.5,9.6)]
REP=[('work','real',0,1,2.6),('work','real',1,0,3.2),('work','real',0,0,.2)]      # one breath, a little longer out than in; starts and ends breathed out
REMIND=[('Hips up','and forward',.6,5.4,'raise',.6),None,('Breathe steadily','as you hold',.6,5.4,None,0),None]
SAME={'Hips up':'key','Breathe steadily':'move1','Lie on your side':'setup0','On your forearm':'setup1','Top hand on hip':'setup2','Lift your hips':'move0'}
def waist(m): m.dot(m.at('kpWaist'))
def plumb(m):      # straight down from the shoulder to the elbow
    a,b=m.at('kpShoL'),m.at('kpElb'); m.dot(a,.012); m.line([a,a+(b-a)*max(.05,m.grow(.5))]); m.grow(.5)==1 and m.dot(b,.012)
def through(m,a,s):      # a straight line up to his neck and on again past the crown of his head, never over his face
    a=m.at(a); g=m.grow(s); m.line([a,a+(m.at('kpNeck')-a)*max(.05,g)]); g==1 and m.line([m.at('kpCrown'),m.at('kpBeyond')])
def one(m): through(m,'kpKnee',.7); m.dot(m.at('kpKnee'),.012)      # knees, hips, shoulders, head: one straight line
def neck(m): through(m,'kpHip',.5)
def both(m): m.dot(m.at('kpWaist')); m.dot(m.at('kpHipS'))      # the waist, and the hip
def stack(m):      # from the hip nearest the floor up to the top shoulder: amber as he rolls, white when they are stacked
    i=m.i/m.last; g=min(1,abs(np.sin(2*np.pi*i))*1.3); a,b=m.at('kpHipLow'),m.at('kpShoUp'); m.line([a,b],tuple(round(x+(y-x)*g) for x,y in zip(WHITE,AMBER)),.0095)
def raise_(m): c=m.at('kpHipLow'); d=np.array([0,.085]); m.arrow([c+d,c+d*(1-.9*max(.3,m.grow(.7)))])      # under his lower hip, up
MARKS.update({None:lambda m:None,'waist':waist,'plumb':plumb,'one':one,'neck':neck,'both':both,'stack':stack,'raise':raise_}); ON.update(plumb='b',one='b',neck='b',both='b',stack='b',waist='b')
