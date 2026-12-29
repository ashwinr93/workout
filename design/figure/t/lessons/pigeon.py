# Pigeon pose, a timed hold on the floor: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are.
# Parts: 'in' (all of getting in, at its own pace: the front leg folds, the other leg goes back, then his hips sink), 'lay' (its first part, from more in front), 'back' (the other leg's part, from behind, where the whole of its way round shows), 'go' (all of it, quicker, with the muscle), 'sink' (the hips' part, from behind), 'fold' (hand over hand from tall to folded), 'rest' (one breath in, folded), 'feel' (the same from behind the front leg, with the muscle), 'rise' (back up to tall, from the back leg's side), 'tip' and 'pad' (the mistake, then the cushion, from behind), 'knee' (the front knee, close), 'work' (one breath in, tall, with the muscle).
EVEN={'lay','in','back','go','sink'}      # their move eases by itself
BEATS=[
 B([('next',.3),('name',1.3),('works',3.5)],[('go','real',0,1,3.45),('rear','real',0,1,1.5),('rear','real',1,0,1.8)],[C(3.5,6.6,'Glutes','of your front leg'),('spot',3.6,6.6,'pgMid')]),
 B([('setup0',.4)],[('lay','plain',0,0,.4),('lay','plain',0,1,2.9),('lay','plain',1,1,2.8)],[C(.4,5.9,'One leg folded','shin angled across'),('shin',3.3,5.9)]),
 B([('setup1',.3)],[('back','plain',0,1,4.6),('back','plain',1,1,.9)],[C(.3,5.3,'Other leg back','top of the foot down'),('spot',4.3,5.4,'pgAnkL')]),
 B([('move0',.4)],[('sink','plain',0,0,.7),('sink','plain',0,1,3.3),('sink','plain',1,1,2.2)],[C(.5,6.,'Sink your hips','keep them level'),('level',.5,6.)]),
 B([('move1',.3)],[('fold','plain',0,0,1.1),('fold','plain',0,1,3.5)],[C(.3,4.4,'Tall or folded','walk your hands forward')]),
 B([('move2',.4)],[('rest','plain',0,1,2.),('rest','plain',1,0,2.6)],[C(.4,4.4,'Breathe slowly','ease on each breath out')]),
 B([('feel0',.3)],[('feel','real',0,1,1.9),('feel','real',1,0,2.4),('feel','real',0,1,2.4)],[C(.3,6.5,'Feel it here','buttock and outer hip'),('along',.5,6.5)]),
 B([('feel1',.3)],[('rise','plain',1,0,3.),('rise','plain',0,0,3.4)],[C(.3,6.2,'Also here','front of your back hip'),('front',2.9,6.2)]),
 B([('watch0',.5)],[('tip','plain',0,0,.5),('tip','plain',0,1,1.5),('tip','plain',1,1,.9),('pad','plain',0,1,3.5),('pad','plain',1,1,3.)],[C(.9,4.,'Not this','front hip in the air',True),('tips',.9,4.8),C(5.1,9.2,'This','a cushion under that hip'),('tips',4.8,9.2)]),
 B([('remember',.3),('key',1.3)],[('knee','plain',0,1,1.9),('knee','plain',1,0,2.1)],[C(1.3,3.9,'Gentle stretch','no knee pain'),('spot',1.4,3.9,'pgKneeTop')]),
 B([],[('work','real',0,1,1.9),('work','real',1,0,2.3)]),
]
# getting in, silent, at its own pace, as long as changing sides takes: from sitting to the first picture of the hold; no marks, since the app mirrors it
GETIN=[('in','plain',0,1,13.),('work','real',0,0,1.)]
GETWORDS=[('One leg folded','shin angled across',.2,3.),('Other leg back','top of the foot down',3.3,8.8),('Sink your hips','keep them level',9.1,12.6)]
REP=[('work','real',0,1,2.6),('work','real',1,0,3.2),('work','real',0,0,.2)]      # one breath, a little longer out than in; his hips come down a little with each breath out
REMIND=[('Gentle stretch','no knee pain',.6,5.4,'spot',.6,'pgKneeTop'),None,('Breathe slowly','ease on each breath out',.6,5.4,None,0),None]
SAME={'Gentle stretch':'key','Breathe slowly':'move2','One leg folded':'setup0','Other leg back':'setup1','Sink your hips':'move0'}
def shin(m): a,b=m.at('pgKnee'),m.at('pgAnk'); m.line([a+(b-a)*.12,a+(b-a)*(.12+.8*max(.05,m.grow(.7)))])      # along the front shin: how it lies
def level(m):      # the line of his hips, going down with them; a faint one stays where they were
    m.line([np.array(A('sink')[n][0]) for n in('pgLevL','pgLevR')],a=.28); m.line([m.at('pgLevL'),m.at('pgLevR')])
def tips(m):      # the same line in the mistake: the level one stays where it was, an amber one tips with his hips; coming level on the cushion it turns white
    i=m.i/m.last; g=min(1,i*1.6) if m.p=='tip' else 1-min(1,max(0,(i-.5)/.22)); a,b=m.at('pgLevL'),m.at('pgLevR'); c=(a+b)/2
    if m.p=='tip' and g>.06: m.line([np.array(A('tip')[n][0]) for n in('pgLevL','pgLevR')],a=.5)
    m.line([a,b],tuple(round(x+(y-x)*g) for x,y in zip(WHITE,AMBER)),.0095)
def along(m):      # over the buttock and round to the outer hip: pulled long
    a,b=m.at('pgGlute',0),m.at('pgOuter',0); v=(b-a)*m.z; v=v/np.hypot(*v)*.065*(.5+.5*m.grow(.7))/m.z; c=(a+b)/2; q=np.linspace(c-v,c+v,20); m.arrow(q); m.P.head(q[0],(q[0]-q[1])*m.z,WHITE,.026,m.a)
def front(m): a,b=m.at('pgFront'),m.at('pgThigh'); m.arrow([a,b]); m.P.head(a,(a-b)*m.z,WHITE,.026,m.a)      # down the front of the back hip: pulled long
MARKS.update({None:lambda m:None,'shin':shin,'level':level,'tips':tips,'along':along,'front':front}); ON.update(shin='b',level='b',tips='b',along='b',front='b')
