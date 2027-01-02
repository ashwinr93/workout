# The overhead triceps stretch, a timed hold: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are.
# Every part is shown mirrored (~), so that the raised arm is on the right and the corner for the words stays free.
# Parts, from in front and to the side: 'into' (the opening, all of it in one go with the muscle red), 'raise', 'fold', 'over', 'draw' (the last three only in the getting-in film), 'work' (one breath in, with the muscle: the loop), 'close' (that, near). From behind: 'turn' (the camera goes round him with the arm up), 'drop' (the hand goes down his back), 'take' and 'in' (the other hand takes hold; closer), 'slide' (the pull sends the hand further down). 'stand': his shoulders let go, from in front. 'pull': the elbow toward his head, from in front. 'shrug': the mistake, and its way back. 'ribs': his ribs eased down, from the side.
EVEN={'into~'}      # its moves ease by themselves
BEATS=[
 B([('next',.3),('name',1.3),('works',3.2)],[('into~','real',0,1,3.2),('work~','real',0,1,2.2)],[C(3.3,5.2,'Triceps','back of your upper arm'),('onto',3.5,5.2)]),
 B([('setup0',.4)],[('stand~','plain',0,0,1.),('stand~','plain',0,1,1.3),('stand~','plain',1,1,1.7)],[C(.4,3.8,'Stand or sit tall','shoulders relaxed'),('letgo',1.2,3.8)]),
 B([('setup1',.3)],[('raise~','plain',0,1,1.6),('turn~','plain',0,1,1.3),('drop~','plain',0,1,1.7),('drop~','plain',1,1,.9)],[C(.2,2.,'Reach one arm up'),C(2.8,5.3,'Drop your hand','down your upper back')]),
 B([('setup2',.3)],[('take~','plain',0,1,2.),('in~','plain',0,1,.9),('in~','plain',1,1,1.9)],[C(.3,4.6,'Hold that arm','near the elbow, not on it'),('grip',.5,2.)]),
 B([('move0',.3)],[('pull~','plain',0,0,.5),('pull~','plain',0,1,1.7),('pull~','plain',1,1,.4),('slide~','plain',0,0,.2),('slide~','plain',0,1,1.5),('slide~','plain',1,1,.9)],[C(.3,2.4,'Gently pull','toward your head'),('pull',.5,2.4),C(2.7,5.,'The hand slides','down your back'),('slid',3.,5.)]),
 B([('move1',.3)],[('work~','real',0,1,1.9),('work~','real',1,0,2.2)],[C(.3,3.9,'Mild stretch','and breathe freely')]),
 B([('feel0',.4)],[('close~','real',0,1,2.),('close~','real',1,0,2.5)],[C(.5,4.3,'Feel it here','back of your upper arm'),('along',.6,4.3)]),
 B([('watch0',.5)],[('shrug~','plain',0,0,.8),('shrug~','plain',0,1,1.5),('shrug~','plain',1,1,1.4),('shrug~','plain',1,0,1.3),('shrug~','plain',0,0,1.6)],[C(1.2,3.6,'Not this','shoulder by your ear',True),('shrugs',1.4,3.6),C(3.8,6.4,'This','away from your ear'),('lowered',4.,6.4)]),
 B([('remember',.3),('key',1.3)],[('ribs~','plain',0,0,1.4),('ribs~','plain',0,1,1.6),('ribs~','plain',1,1,1.8)],[C(1.3,4.3,'Gentle pressure','and ribs down'),('ribs',1.6,4.3)]),
 B([],[('work~','real',0,1,2.1),('work~','real',1,0,2.6)]),
]
# getting in, silent: from standing with his arms by his sides to the first picture of the hold; no marks, since the app mirrors it
GETIN=[('raise~','plain',0,0,.2),('raise~','plain',0,1,1.5),('fold~','plain',0,1,1.3),('over~','plain',0,1,1.5),('draw~','plain',0,1,.7),('work~','real',0,0,.5)]
GETWORDS=[('One arm up','then bend the elbow',.2,2.9),('Hold that arm','near the elbow, not on it',3.8,5.15)]
REP=[('work~','real',0,1,2.6),('work~','real',1,0,3.2),('work~','real',0,0,.2)]      # one breath, a little longer out than in; the elbow comes in a little with each breath out
REMIND=[('Shoulder down','away from your ear',.6,5.4,'down',.6),None,('Then switch','to your other side',.6,5.4,None,0),None]
SAME={'Shoulder down':'watch0','One arm up':'setup1','Hold that arm':'setup2'}
def onto(m): c=m.at('tcRedA'); v=np.array([.14,-.15]); m.arrow([c+v,c+v*(.72-.3*m.grow(.4))])      # from above, clear of the hand that holds, to the back of that arm
def letgo(m):      # both shoulders down
    for n in('tcTop','tcTopL'): c=m.at(n,-1)+[0,-.02]; m.arrow([c-[0,.075],c-[0,.075-.055*max(.25,m.grow(.6))]])
def grip(m): m.dot(m.at('tcGrip'))      # where that arm is held, below its elbow: marked while it is still bare, and gone once the hand covers it, or it sits on the hand
def pull(m): a,b=m.at('tcElb',0),m.at('tcElb'); y=min(a[1],m.at('tcElb',-1)[1])-.015; x=a[0]+.05; m.arrow([[x,y],[x-.03-.1*m.grow(1.4),y]])      # above the elbow, the way it is drawn in
def slid(m): a,b=m.at('tcTips',0),m.at('tcTips',-1); c=b+[0,.03]; m.arrow([c,c+[0,.04+.06*m.grow(.7)]])      # on from his fingertips, down his back
def along(m):      # pulled long: both ways along the back of that arm
    a,b=m.at('tcRedA',0)+[.045,.085],m.at('tcRedB',0)+[.03,.2]; g=.4+.6*m.grow(.7); c=(a+b)/2; q=[c+(a-b)/2*g,c,c+(b-a)/2*g]; m.arrow(q); m.P.head(q[0],(q[0]-q[1])*m.z,WHITE,.026,m.a)
def shrugs(m): c=m.at('tcSho',0)+[.115,0]; y=m.at('tcSho')[1]; m.arrow([[c[0],c[1]],[c[0],min(c[1]-.03,y-.04)]],AMBER)      # beside that shoulder, up with it
def lowered(m): c=m.at('tcSho',-1)+[.2,.065]; y=m.at('tcSho',0)[1]+.09; m.arrow([c,[c[0],c[1]+max(.03,(y-c[1])*m.grow(.8))]])      # beside that shoulder, below the hand that holds
def down(m): c=m.at('tcSho',0)+[.12,0]; m.arrow([[c[0],c[1]-.05],[c[0],c[1]-.05+.1*max(.3,m.grow(.7))]])      # beside that shoulder, down
def ribs(m): c=m.at('tcRib',-1)-[.07,0]; m.arrow([[c[0],c[1]-.05],[c[0],c[1]-.05+.13*max(.25,m.grow(1.2))]])      # in front of his ribs, down
MARKS.update({None:lambda m:None,'onto':onto,'letgo':letgo,'grip':grip,'pull':pull,'slid':slid,'along':along,'shrugs':shrugs,'lowered':lowered,'down':down,'ribs':ribs}); ON.update(grip='b',slid='b',along='b')
