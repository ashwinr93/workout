# Copenhagen plank with the knee on a bench, a timed hold on each side: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are.
# Parts: 'lie' (on his side, up on to the forearm), 'leg' (the top knee lifted on to the bench), 'press' (the hips up, the bottom knee still on the mat), 'low' (the bottom leg up to the bench), 'work' (one breath in, with the muscle), 'feel' (the same, turned so that the inside of the thigh faces us), 'stack' (the mistake, from above his head: the hips rolled forward), 'in' (all of getting in, at its own pace). A ~ after a name: mirrored, his other side.
# Only the first of the two mistakes is taught: the app lets a lesson say one.
EVEN={'lie','leg','press','low','stack','in'}      # their move eases by itself
BEATS=[
 B([('next',.3),('name',1.3),('works',2.9)],[('press','real',0,0,.5),('press','real',0,1,1.8),('low','real',0,1,1.3),('work','real',0,1,1.2)],[C(3.1,4.7,'Adductors','inside of your top thigh'),('add',3.2,4.7)]),
 B([('kit',.3)],[('lie','plain',0,0,2.5)],[C(.2,2.4,'A bench','or a sturdy chair'),('pad',.4,2.4)]),
 B([('setup0',.2)],[('lie','plain',0,0,.3),('lie','plain',0,1,2.6),('lie','plain',1,1,2.3)],[C(.2,5.,'Lie on your side','propped on your forearm'),('plumb',3.1,5.)]),
 B([('setup1',.2)],[('leg','plain',0,0,.2),('leg','plain',0,1,3.),('leg','plain',1,1,1.8)],[C(.2,4.8,'Inside of top knee','on the bench'),('knee',3.3,4.8)]),
 B([('setup2',.2)],[('leg','plain',1,1,2.4)],[C(.1,2.3,'Top arm','along your body'),('arm',.2,2.3)]),
 B([('move0',.4)],[('press','real',0,0,1.2),('press','real',0,1,2.4),('press','real',1,1,2.1)],[C(.4,5.4,'Press the knee down','to lift your hips'),('press',.7,4.2)]),
 B([('move1',.2)],[('low','real',0,0,.4),('low','real',0,1,2.2),('low','real',1,1,1.6)],[C(.2,4.,'Bottom leg up','to meet the bench'),('up',.4,3.9)]),
 B([('move2',.2)],[('low','real',1,0,1.6),('low','real',0,0,3.2)],[C(.2,4.6,'Easier','bottom knee on the floor'),('kneel',1.7,4.6)]),
 B([('move3',.2)],[('low','real',0,1,1.3),('work','real',0,1,1.4),('work','real',1,0,1.7)],[C(.2,4.2,'Breathe steadily','as you hold')]),
 B([('move4',.2)],[('low','real',1,0,1.),('press','real',1,0,1.7),('press~','real',0,0,.4),('press~','real',0,1,1.6)],[C(.2,2.6,'Lower slowly','hips to the floor'),C(2.8,4.5,'Then switch','to your other side')]),
 B([('feel0',.3)],[('feel','real',0,1,2.4),('feel','real',1,0,2.8)],[C(.3,5.,'Feel it here','inside of your top thigh'),('add',.5,5.)]),
 B([('watch0',.3)],[('stack','plain',0,0,.4),('stack','plain',0,1,1.3),('stack','plain',1,1,1.3),('stack','plain',1,0,1.2),('stack','plain',0,0,1.7)],[C(.8,3.,'Not this','hips rolled forward',True),('stack',.5,5.8),C(4.,5.8,'This','one over the other')]),
 B([('remember',.2),('key',1.2)],[('work','real',0,1,1.6),('work','real',1,0,2.6)],[C(1.1,4.1,'Hips up','knee to shoulder straight'),('line',1.2,4.1)]),
 B([],[('work','real',0,1,2.4),('work','real',1,0,3.)]),
]
# getting in, silent: from lying on his side to the first picture of the hold; no marks, since the app mirrors it. A change of sides shows its last 8 s, from where he is up on his forearm
GETIN=[('in','plain',0,1,11.),('work','real',0,0,1.)]
GETWORDS=[('Lie on your side','propped on your forearm',.3,3.4),('Inside of top knee','on the bench',3.7,6.8),('Press the knee down','to lift your hips',7.,9.1),('Bottom leg up','to meet the bench',9.2,11.6)]
REP=[('work','real',0,1,2.6),('work','real',1,0,3.2),('work','real',0,0,.2)]      # one breath, a little longer out than in; starts and ends breathed out
REMIND=[('Hips up','knee to shoulder straight',.6,5.4,'line',.6),None,('Breathe steadily','as you hold',.6,5.4,None,0),None,('Then switch','to your other side',.6,5.4,None,0),None]
SAME={'Hips up':'key','Breathe steadily':'move3','Then switch':'move4','Lie on your side':'setup0','Inside of top knee':'setup1','Press the knee down':'move0','Bottom leg up':'move1'}
def add(m): m.dot(m.at('cgAdd'))      # the middle of the inside of his top thigh
def pad(m): c=m.at('cgPad'); m.arrow([c-[0,.15],c-[0,.15-.11*max(.3,m.grow(.7))]])      # from above, down on to the towel on the bench
def plumb(m):      # an L: down from the shoulder to the elbow, then along the forearm to the wrist
    a,b,c=(m.at(x) for x in('cgShoL','cgElb','cgWristL')); g=m.grow(.9)*2; m.dot(a,.012); m.line([a,a+(b-a)*max(.05,min(1,g))])
    if g>1: m.dot(b,.012); m.line([b,b+(c-b)*(g-1)]); g==2 and m.dot(c,.012)
def knee(m): m.dot(m.at('cgKnee'))
def kneel(m): m.dot(m.at('cgKneeL'))
def arm(m):      # along his top arm, shoulder to hand
    p=[m.at(x) for x in('cgSho','cgElbR','cgHand')]; m.line(p); [m.dot(x,.012) for x in p]
def press(m): c=m.at('cgKneeUp'); m.arrow([c-[0,.16],c-[0,.16-.13*max(.3,m.grow(.8))]])      # from above, down on to the top knee
def up(m): c=m.at('cgLegLow'); m.arrow([c+[0,.13],c+[0,.13-.11*max(.3,m.grow(.7))]])      # under the bottom leg, up, and rising with it
def stack(m):      # from the lower hip to the upper one: amber as he rolls, white when one is over the other
    g=sm(m.i/m.last); a,b=m.at('cgHipLow'),m.at('cgHipUp'); m.line([a,b],tuple(round(x+(y-x)*g) for x,y in zip(WHITE,AMBER)),.0095); [m.dot(x,.012,tuple(round(x_+(y-x_)*g) for x_,y in zip(WHITE,AMBER))) for x in(a,b)]
@functools.lru_cache(None)
def cg_clear(p):      # how far above the line through knee and shoulder a line has to run to be clear of him all along, at every step
    out=0.
    for i in range(len(files(p))):
        a,b=(np.array(A(p)[n][i]) for n in('cgKnee','cgSho')); T=body(p,i); T=np.asarray(T)>128; h,w=T.shape; t=np.linspace(0,1,120); q=a+(b-a)*t[:,None]; ys=[np.argmax(T[:,int(x*w)])/h for x in q[:,0]]; out=max(out,float(max(q[:,1]-ys)))
    return out+.028
def line(m):      # one straight line just clear of him, from over his top knee to over his shoulder
    d=np.array([0,-cg_clear(m.p)]); a,b=m.at('cgKnee')+d,m.at('cgSho')+d; g=max(.05,m.grow(.8)); m.dot(a,.012); m.line([a,a+(b-a)*g]); g>=1 and m.dot(b,.012)
MARKS.update({None:lambda m:None}); MARKS.update(add=add,pad=pad,plumb=plumb,knee=knee,kneel=kneel,arm=arm,press=press,up=up,stack=stack,line=line); ON.update(add='b',pad='k',plumb='b',knee='bk',kneel='bk',arm='b',press='bk',up='bk',stack='b')
