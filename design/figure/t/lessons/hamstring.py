# The doorway hamstring stretch, a timed hold with two sides: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are.
# Parts: 'into' (the heel on the frame, the knee straightens), 'work' (one breath in, there), 'down' (sat in front of the doorway, rolled down on to his back), 'slide' (one leg out through it), 'shuffle' (his bottom up to the frame), 'rest' (the heel set on the frame), 'foot' (close: pulled back, let go), 'closer' (MID of the way along is the stretch itself, 0 further from the frame, 1 nearer), 'fault' (one knee bends, then the other), 'low' (a breath, from the floor's height). 'near', 'come' and 'zoom' only bring the view round or in, and 'feel' is a breath seen from there.
# The change of side is seen from behind his head, where the whole doorway shows: the parts with w are this side, those with o~ the other, where he has really gone: they are made at the one side with the doorway turned round, and shown mirrored.
MID=.75; EVEN=('slide','shuffle','wback','wslide','wmove','oback~','oslide~')      # EVEN: these ease by themselves
BEATS=[
 B([('next',.3),('name',1.3),('works',3.05)],[('into','real',0,0,.5),('into','real',0,1,4.),('work','real',0,1,1.9)],[C(3.3,6.2,'Hamstrings'),('point',3.5,6.2,'hmdham',-1.,-.35)]),
 B([('kit',.2),('setup0',1.75)],[('down','plain',0,0,1.5),('down','plain',0,1,2.1),('slide','plain',0,1,1.5),('near','plain',0,1,.9)],[C(.2,1.55,'A doorway'),C(1.8,5.8,'Lie on your back','one leg through it'),('through',4.3,5.1)]),
 B([('setup1',.2)],[('shuffle','plain',0,1,3.5),('come','plain',0,1,.8)],[C(.3,3.9,'Bottom close','shuffle up to the frame'),('go',.5,3.4,0,1)]),
 B([('move0',.2)],[('rest','plain',0,1,.9),('into','plain',0,0,.5),('into','plain',0,1,3.3),('into','plain',1,1,.4)],[C(.3,1.4,'Heel on the frame'),C(1.6,4.9,'Slowly straighten','as you breathe out'),('rise',1.6,4.9)]),
 B([('move1',.2)],[('work','plain',0,1,1.5),('work','plain',1,0,1.9)],[C(.3,3.2,'Other leg straight','heel down'),('along',.5,3.2)]),
 B([('move2',.25)],[('foot','plain',1,1,3.1),('foot','plain',1,0,.7),('foot','plain',0,0,1.3),('foot','plain',0,1,.9),('foot','plain',1,1,.6)],[C(.3,2.9,'Foot relaxed','let it go loose'),C(3.2,5.1,'Not pulled back','it tightens the nerve',True),('pull',3.2,5.1),C(5.3,6.5,'Relaxed')]),
 B([('move3',.2)],[('closer','plain',MID,MID,.3),('closer','plain',MID,1,1.2),('closer','plain',1,1,.4),('closer','plain',1,0,1.6),('closer','plain',0,0,.3),('closer','plain',0,MID,1.1)],[C(.3,1.85,'Closer','for more stretch'),('go',.3,1.85,2,3),C(2.,4.,'Back','if it hurts'),('go',2.,4.,3,2)]),
 B([('move4',.2)],[('wup','plain',1,1,.4),('wup','plain',1,0,.7),('wback','plain',1,0,1.1),('wslide','plain',1,0,.7),('wsit','plain',1,0,1.1),('wmove','plain',0,1,2.4),('osit~','plain',0,1,1.1),('oslide~','plain',0,1,.7),('oback~','plain',0,1,1.1),('oup~','plain',0,1,.9),('oup~','plain',1,1,.7)],[C(.3,6.3,'Then switch sides','across the doorway'),('across',3.9,6.3),C(7.6,10.7,'Other leg up','same stretch')]),
 B([('feel0',.9)],[('work','real',0,0,.5),('zoom','real',0,1,1.),('feel','real',0,1,1.8),('feel','real',1,0,1.6)],[C(1.5,4.7,'Feel it here','the back of your thigh'),('point',1.6,4.7,'hmdham',-1.,-.3)]),
 B([('watch0',.3)],[('fault','plain',0,0,.4),('fault','plain',0,1,1.8),('fault','plain',1,1,.8),('fault','plain',1,0,1.3),('work','plain',0,1,1.3)],[C(.6,2.9,'Not this','the knees bending',True),('kinks',.7,2.9),C(3.1,5.5,'This','both legs straight'),('kinks',3.5,5.5,1)]),
 B([('remember',.3),('key',1.25)],[('low','plain',0,1,1.6),('low','plain',1,0,2.1),('work','real',0,0,.9)],[C(.5,3.6,'Keep these still','hips and lower back'),('loin',.7,3.6)]),
]
# getting in, silent, as long as the app gives to change sides; no marks, since the app mirrors it
GETIN=[('down','plain',0,0,.5),('down','plain',0,1,2.4),('slide','plain',0,1,1.5),('near','plain',0,1,.9),('shuffle','plain',0,1,3.7),('come','plain',0,1,.8),('rest','plain',0,1,.9),('into','plain',0,0,.2),('into','plain',0,1,3.4),('work','real',0,0,.7)]
GETWORDS=[('Lie in the doorway','one leg through it',.4,4.9),('Bottom close','shuffle up to the frame',5.3,9.5),('Slowly straighten','as you breathe out',10.2,14.1)]
REP=[('work','real',0,1,2.6),('work','real',1,0,3.2),('work','real',0,0,.2)]      # one breath, a little longer out than in; starts and ends breathed out
REMIND=[('Keep still','hips and lower back',.6,5.4,None,0),('Both legs straight','the other heel down',.6,5.4,'along',.6),None,('Then switch sides','across the doorway',.6,5.4,None,0)]
SAME={'Keep still':'key','Both legs straight':'move1','Then switch sides':'move4','Lie in the doorway':'setup0','Bottom close':'setup1','Slowly straighten':'move0'}
def through(m): a,b=m.at('hmdoverL'),m.at('hmdheelL'); g=max(.1,m.grow(.5)); d=b-a; m.arrow([a+d*.1,a+d*(.1+1.05*g)])      # over the leg that goes through, the way it went
def go(m,i,j): a,b=m.at(f'hmdgo{i}'),m.at(f'hmdgo{j}'); g=max(.15,m.grow(.7)); m.arrow([a,a+(b-a)*g])      # on the floor beside him, the way he shuffles
def rise(m):      # beside the frame, as high as his heel has come
    q=np.array([m.at('hmdrise',j) for j in range(m.i+1)]) if m.p=='into' else []; len(q)>1 and q[0][1]-q[-1][1]>.05 and m.arrow(q+[.035,0])
def along(m):      # over the leg on the floor, from the frame to the heel
    a,b=m.at('hmdoverL'),m.at('hmdheelL'); g=max(.05,m.grow(.6)); m.line([a,a+(b-a)*g]); m.dot(a,.012); g>=1 and m.dot(b,.012)
def pull(m):      # the way the toes are pulled
    q=np.array([m.at('hmdtoe',j) for j in range(m.last,m.i-1,-1)]); d=q[-1]-q[0]; np.linalg.norm(d*m.z)>.03 and m.arrow(q+[-.05,0],AMBER)
def across(m): a,b=m.at('hmdside0'),m.at('hmdside1'); g=max(.15,m.grow(.8)); m.arrow([a,a+(b-a)*g])      # on the floor, from one side of the doorway to the other
def kinks(m,ok=0):      # hip, knee and ankle of both legs
    g=max(.05,m.grow(.6))
    for s in('','L'): h,k,a=(m.at(n+s) for n in('hmdhip','hmdknee','hmdank')); h=k+(h-k)*(.6 if s else 1.); m.line([k+(h-k)*g,k,k+(a-k)*g],WHITE if ok else AMBER); m.dot(k,.012,WHITE if ok else AMBER)
def loin(m):      # under his hips and lower back, where they rest on the floor
    a,b=m.at('hmdseat'),m.at('hmdloin'); c=(a+b)/2; g=max(.05,m.grow(.6)); p,q=c+(a-c)*g+[0,.024],c+(b-c)*g+[0,.024]; m.line([p,q]); g>=1 and (m.dot(p,.012),m.dot(q,.012))
MARKS.update({None:lambda m:None,'through':through,'go':go,'rise':rise,'along':along,'pull':pull,'across':across,'kinks':kinks,'loin':loin}); ON.update(kinks='b',loin='b',along='b')
