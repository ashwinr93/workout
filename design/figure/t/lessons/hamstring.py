# The doorway hamstring stretch, a timed hold with two sides: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are.
# Parts: 'into' (the heel on the frame, the knee straightens), 'work' (one breath in, there), 'shuffle' (his bottom up to the frame), 'rest' (the heel set on the frame), 'foot' (close: pulled back, let go), 'closer' (MID of the way along is the stretch itself, 0 further from the frame, 1 nearer), 'fault' (one knee bends, then the other), 'low' (a breath, from the floor's height). 'come' and 'zoom' only bring the view round or in, and 'feel' is a breath seen from there.
# Lying down and changing sides are seen from behind and above his head, well to one side, where both his legs and both posts show; the view comes round to the other side as he walks across ('wmove'): the parts with w are his first side ('wsit': sat, rolled down; 'wslide': one leg out through the doorway; 'wback': up to the frame in one slide; 'wup': the knee straightened; 'wmove': across, sat), those with o~ the other, where he has really gone: they are made at the first side with the doorway turned round, and shown mirrored.
# The change of side comes where the text says it, after the step about closer and back; the feel, the mistake and the Focus are then shown on the other leg (~), where he has gone, so that it never goes back to the first.
MID=15/18; EVEN=('shuffle','wback','wslide','wmove','oback~','oslide~')      # EVEN: these ease by themselves
SHADE=('wsit','wslide','wback','wup','wmove','osit~','oslide~','oback~','oup~','low~','work~','zoom~','feel~','fault~')      # the door frame or the door stands behind the words in these: dimmed there
BEATS=[
 B([('next',.3),('name',1.3),('works',3.05)],[('into','real',0,0,.5),('into','real',0,1,4.),('work','real',0,1,1.9)],[C(3.3,6.2,'Hamstrings'),('felt',3.5,6.2)]),
 B([('kit',.2),('setup0',1.75)],[('wsit','plain',0,0,1.6),('wsit','plain',0,1,2.2),('wslide','plain',0,1,1.5),('wslide','plain',1,1,.6)],[C(.2,1.55,'A doorway'),C(1.8,5.7,'Lie on your back','one leg through it')]),
 B([('setup1',.2)],[('shuffle','plain',0,1,3.5),('come','plain',0,1,.8)],[C(.3,3.9,'Shuffle up','bottom near the frame'),('go',.5,3.4,0,1)]),
 B([('move0',.2)],[('rest','plain',0,1,.9),('into','plain',0,0,.5),('into','plain',0,1,3.3),('into','plain',1,1,.4)],[C(.3,1.4,'Heel on the frame'),C(1.6,4.9,'Slowly straighten','as you breathe out'),('rise',1.6,4.9)]),
 B([('move1',.2)],[('work','plain',0,1,1.5),('work','plain',1,0,1.9)],[C(.3,3.2,'Other leg straight','heel down'),('along',.5,3.2)]),
 B([('move2',.25)],[('foot','plain',1,1,3.1),('foot','plain',1,0,.7),('foot','plain',0,0,1.3),('foot','plain',0,1,.9),('foot','plain',1,1,.6)],[C(.3,2.9,'Foot relaxed','let it go loose'),C(3.2,5.1,'Not this','toes pulled back',True),('pull',3.2,5.1),C(5.3,6.5,'Relaxed')]),
 B([('move3',.2)],[('closer','plain',MID,MID,.3),('closer','plain',MID,1,1.2),('closer','plain',1,1,.4),('closer','plain',1,0,1.6),('closer','plain',0,0,.3),('closer','plain',0,MID,1.1)],[C(.3,1.85,'Closer','for more stretch'),('go',.3,1.85,2,3),C(2.,4.,'Back','if it hurts'),('go',2.,4.,3,2)]),
 B([('move4',.2)],[('wup','plain',1,1,.4),('wup','plain',1,0,.7),('wback','plain',1,0,1.1),('wslide','plain',1,0,.7),('wsit','plain',1,0,1.1),('wmove','plain',0,1,2.4),('osit~','plain',0,1,1.1),('oslide~','plain',0,1,.7),('oback~','plain',0,1,1.1),('oup~','plain',0,1,.9),('oup~','plain',1,1,1.2)],[C(.3,6.3,'Then switch','across the doorway'),('across',3.9,6.3),C(6.7,8.5,'Lie down again','by the other side'),C(8.8,11.3,'Other leg up','same stretch')]),
 B([('feel0',1.1)],[('work~','plain',0,0,.6),('work~','real',0,0,.6),('zoom~','real',0,1,1.),('feel~','real',0,1,1.8),('feel~','real',1,0,1.6)],[C(1.9,5.3,'Feel it here','back of your thigh'),('felt',2.2,5.3)]),
 B([('watch0',.3)],[('fault~','plain',0,0,.4),('fault~','plain',0,1,1.8),('fault~','plain',1,1,.8),('fault~','plain',1,0,1.3),('work~','plain',0,1,1.3)],[C(.6,2.9,'Not this','the knees bending',True),('kinks',.7,2.9),C(3.1,5.5,'This','both legs straight'),('kinks',3.5,5.5,1)]),
 B([('remember',.3),('key',1.25)],[('low~','plain',0,1,1.6),('low~','bone',1,0,2.1),('low~','bone',0,0,.3)],[C(.5,3.8,'Keep these still','hips and lower back')]),
]
# getting in, silent, as long as the app gives to change sides; no marks, since the app mirrors it
GETIN=[('wsit','plain',0,0,.7),('wsit','plain',0,1,2.5),('wslide','plain',0,1,1.6),('wslide','plain',1,1,.3),('shuffle','plain',0,1,3.7),('come','plain',0,1,.8),('rest','plain',0,1,.9),('into','plain',0,0,.2),('into','plain',0,1,3.4),('work','real',0,0,.9)]
GETWORDS=[('Lie on your back','one leg through it',.4,4.7),('Shuffle up','bottom near the frame',5.,9.2),('Slowly straighten','as you breathe out',10.2,14.1)]
REP=[('work','real',0,1,2.6),('work','real',1,0,3.2),('work','real',0,0,.2)]      # one breath, a little longer out than in; starts and ends breathed out
REMIND=[('Keep still','hips and lower back',.6,5.4,None,0),('Legs straight','other heel down',.6,5.4,'along',.6),None,('Then switch','to the other leg',.6,5.4,None,0)]
SAME={'Keep still':'key','Legs straight':'move1','Then switch':'move4','Lie on your back':'setup0','Shuffle up':'setup1','Slowly straighten':'move0'}
def felt(m):      # its head on the red itself: the frame stands close behind the thigh, so it comes over the front, and short of the red it named the front
    c=m.at('hmdham')+[0,.02]; v=np.array([-1. if c[0]<.48 else 1.,-.55]); v/=np.hypot(*v); m.arrow([c+v*.155/m.z,c+v*.10*(1-m.grow(.4))/m.z])
def go(m,i,j): a,b=m.at(f'hmdgo{i}'),m.at(f'hmdgo{j}'); g=max(.15,m.grow(.7)); m.arrow([a,a+(b-a)*g])      # on the floor beside him, the way he shuffles
def rise(m):      # beside the frame, as high as his heel has come
    q=np.array([m.at('hmdrise',j) for j in range(m.i+1)]) if m.p=='into' else []; len(q)>1 and q[0][1]-q[-1][1]>.05 and m.arrow(q+[.035,0])
def along(m):      # the leg on the floor, from the frame to the heel
    h,k,b=(m.at(n+'L') for n in('hmdhip','hmdknee','hmdank')); a=k+(h-k)*.55; g=max(.05,m.grow(.6)); m.line([a,a+(k-a)*min(1,2*g)]); g>.5 and m.line([k,k+(b-k)*(2*g-1)]); m.dot(a,.012); g>=1 and m.dot(b,.012)
def pull(m):      # the way the toes are pulled, just above them
    q=np.array([m.at('hmdtoe',j) for j in range(m.last,m.i-1,-1)]); d=q[-1]-q[0]; np.linalg.norm(d*m.z)>.03 and m.arrow(q+[0,-.045],AMBER)
def across(m): a,b=m.at('hmdside0'),m.at('hmdside1'); g=max(.15,m.grow(.8)); m.arrow([a,a+(b-a)*g])      # on the floor, from one side of the doorway to the other
def kinks(m,ok=0):      # hip, knee and ankle of both legs
    g=max(.05,m.grow(.6))
    for s in('','L'): h,k,a=(m.at(n+s) for n in('hmdhip','hmdknee','hmdank')); h=k+(h-k)*(.6 if s else 1.); m.line([k+(h-k)*g,k,k+(a-k)*g],WHITE if ok else AMBER); m.dot(k,.012,WHITE if ok else AMBER)
MARKS.update({None:lambda m:None,'felt':felt,'go':go,'rise':rise,'along':along,'pull':pull,'across':across,'kinks':kinks}); ON.update(felt='b',kinks='b',along='b')
