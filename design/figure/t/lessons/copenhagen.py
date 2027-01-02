# Copenhagen plank with the knee on a bench, a timed hold on each side: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are.
# Parts: 'lie' (on his side, up on to the forearm), 'leg' (the top knee lifted on to the bench), 'press' (the hips up, the bottom knee still on the mat), 'low' (the bottom leg up to the bench), 'work' (one breath in, with the muscle), 'feel' (the same, turned so that the inside of the thigh faces us), 'stack' (the mistake, from his head's end, a little behind him and above: the hips rolled forward), 'in' (all of getting in, at its own pace). A ~ after a name: mirrored, his other side.
# Only the first of the two mistakes is taught: the app lets a lesson say one.
EVEN={'lie','leg','press','low','stack','in'}      # their move eases by itself
BEATS=[
 B([('next',.3),('name',1.3),('works',2.9)],[('press','real',0,0,.5),('press','real',0,1,1.8),('low','real',0,1,1.3),('work','real',0,1,1.2)],[C(3.1,4.7,'Adductors','inside of your top thigh')]),
 B([('kit',.3)],[('lie','plain',0,0,2.5)],[C(.2,2.4,'A bench','or a sturdy chair'),('pad',.4,2.4)]),
 B([('setup0',.2)],[('lie','plain',0,0,.3),('lie','plain',0,1,2.6),('lie','plain',1,1,2.3)],[C(.2,2.7,'Lie on your side','up on your forearm'),C(2.8,5.1,'Elbow','under your shoulder'),('plumb',2.9,5.1)]),
 B([('setup1',.2)],[('leg','plain',0,0,.2),('leg','plain',0,1,3.),('leg','plain',1,1,2.2)],[C(.2,3.4,'Inside of top knee','on the bench'),('knee',2.6,3.4),C(3.5,5.3,'Folded towel','if the bench is hard'),('towel',3.6,5.3)]),
 B([('setup2',.2)],[('leg','plain',1,1,2.4)],[C(.1,2.3,'Top arm','along your body'),('hand',.2,2.3)]),
 B([('move0',.4)],[('press','real',0,0,1.2),('press','real',0,1,2.4),('press','real',1,1,2.1)],[C(.4,5.4,'Press top knee','down to lift your hips'),('press',.7,4.2)]),
 B([('move1',.2)],[('low','real',0,0,.4),('low','real',0,1,2.2),('low','real',1,1,1.6)],[C(.2,4.,'Bottom leg up','until it meets the bench'),('up',.4,3.9)]),
 B([('move2',.2)],[('low','real',1,0,1.6),('low','real',0,0,3.2)],[C(.2,4.6,'Easier','bottom knee on floor'),('kneel',1.7,4.6)]),
 B([('move3',.2)],[('low','real',0,1,1.3),('work','real',0,1,1.4),('work','real',1,0,1.7)],[C(.2,4.2,'Breathe steadily','as you hold')]),
 B([('move4',.2)],[('low','real',1,0,1.),('press','real',1,0,1.7),('press~','real',0,0,.4),('press~','real',0,1,1.6)],[C(.2,2.6,'Lower slowly','hips to the floor'),C(2.8,4.5,'Then switch','to your other side')]),
 B([('feel0',.3)],[('feel','real',0,1,2.4),('feel','real',1,0,2.8)],[C(.3,5.,'Feel it here','inside of your top thigh'),('add',.5,5.)]),
 B([('watch0',.3)],[('stack','plain',0,0,.4),('stack','plain',0,1,1.3),('stack','plain',1,1,1.3),('stack','plain',1,0,1.2),('stack','plain',0,0,1.7)],[C(.8,3.,'Not this','hips rolled forward',True),('stack',.5,5.8),C(4.,5.8,'This','one hip over the other')]),
 B([('remember',.2),('key',1.2)],[('work','real',0,1,1.6),('work','real',1,0,2.6)],[C(1.1,4.1,'Hips up','in one straight line'),('line',1.2,4.1)]),
 B([],[('work','real',0,1,2.4),('work','real',1,0,3.)]),
]
# getting in, silent: from lying on his side to the first picture of the hold; no marks, since the app mirrors it. A change of sides shows its last 8 s, from where he is up on his forearm
GETIN=[('in','plain',0,1,11.),('work','real',0,0,1.)]
GETWORDS=[('Lie on your side','up on your forearm',.3,3.4),('Inside of top knee','on the bench',3.7,6.8),('Press top knee','down to lift your hips',7.,9.1),('Bottom leg up','until it meets the bench',9.2,11.6)]
REP=[('work','real',0,1,2.6),('work','real',1,0,3.2),('work','real',0,0,.2)]      # one breath, a little longer out than in; starts and ends breathed out
REMIND=[('Hips up','in one straight line',.6,5.4,'line',.6),None,('Breathe steadily','as you hold',.6,5.4,None,0),None,('Then switch','to your other side',.6,5.4,None,0),None]
SAME={'Hips up':'key','Breathe steadily':'move3','Then switch':'move4','Lie on your side':'setup0','Inside of top knee':'setup1','Press top knee':'move0','Bottom leg up':'move1'}
def add(m): m.dot(m.at('cgAdd'))      # the middle of the inside of his top thigh
def pad(m): c=m.at('cgPad'); m.arrow([c-[0,.15],c-[0,.15-.11*max(.3,m.grow(.7))]])      # from above, down on to the towel on the bench
def plumb(m):      # an L: down from the shoulder to the elbow, then along the forearm to the wrist
    a,b,c=(m.at(x) for x in('cgShoL','cgElb','cgWristL')); g=m.grow(.9)*2; m.dot(a,.012); m.line([a,a+(b-a)*max(.05,min(1,g))])
    if g>1: m.dot(b,.012); m.line([b,b+(c-b)*(g-1)]); g==2 and m.dot(c,.012)
def knee(m): m.dot(m.at('cgKneeIn'))      # where the inside of the knee lies on the towel
def towel(m): m.dot(m.at('cgTowel'))
def kneel(m): m.dot(m.at('cgKneeL'))
def hand(m): m.dot(m.at('cgHand'))
def press(m): c=m.at('cgKneeUp'); m.arrow([c-[0,.13],c-[0,.13-.105*max(.3,m.grow(.8))]])      # from above, down on to the top knee
def up(m): c=m.at('cgLegLow'); m.arrow([c+[0,.13],c+[0,.13-.11*max(.3,m.grow(.7))]])      # under the bottom leg, up, and rising with it
def stack(m):      # from the lower hip to the upper one (from a little inside it, or its dot stood beside him on the mat): amber as he rolls, white when one is over the other
    g=sm(m.i/m.last); a,b=m.at('cgHipLow'),m.at('cgHipUp'); a=a+(b-a)*.2; m.line([a,b],tuple(round(x+(y-x)*g) for x,y in zip(WHITE,AMBER)),.0095); [m.dot(x,.012,tuple(round(x_+(y-x_)*g) for x_,y in zip(WHITE,AMBER))) for x in(a,b)]
def line(m):      # knee, hip and on along his trunk to the shoulder: one straight line, a dot at each as it gets there. On him: over him, his arm would hold it so far off that it says nothing
    a,h=m.at('cgKnee'),m.at('cgHip'); b=h+m.at('cgShoMid')-m.at('cgHipMid'); g=max(.05,m.grow(.8)); m.line([a,a+(b-a)*g]); [m.dot(x,.012) for x in(a,h,b) if (x-a)[0]<=g*(b-a)[0]+1e-6]
MARKS.update({None:lambda m:None}); MARKS.update(add=add,pad=pad,plumb=plumb,knee=knee,towel=towel,hand=hand,kneel=kneel,press=press,up=up,stack=stack,line=line); ON.update(add='b',pad='k',plumb='b',knee='bk',towel='k',hand='b',kneel='bk',press='bk',up='bk',stack='b',line='b')
