# The step-up with dumbbells. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
# Parts: 'work' (all of him, nearly side-on: stood on the floor 0, the foot on the step ON, his weight over it and the back foot leaving OVER, stood on the step 1), 'set' (his shoulders drawn down and back), 'turn' (the camera goes round to 'work'), 'near' ('work' from close, as far as CLOSE of the way), 'behind' (squarely from behind; behind~ is the other leg's turn), 'bob' (the mistake: from ON, down and up off the back foot's toes).
ON_,OVER,HANG,CLOSE=.31,.55,.67,.4      # the foot on the step, his weight just coming on to it; his weight over it; the back foot hanging clear of the floor; how much of the way 'near' shows
LEFT=.74,.5      # of the way down: from where to where the back foot's way is drawn
BEATS=[
 B([('next',.3),('name',1.3),('works',2.6)],[('work','real',0,0,.3),('work','real',0,ON_,1.9),('work','real',ON_,ON_,1.75),('work','real',ON_,1,2.7)],[C(3.05,4.05,'Quads'),('point',3.1,4.05,'epquad',.4,-1.),C(4.1,5.3,'Glutes'),('point',4.15,5.25,'epglute',-1.,-.25)]),
 B([('kit',.25),('setup0',3.85)],[('set','plain',0,0,6.3)],[C(.3,2.1,'A low, solid step','or a sturdy bench'),('point',.5,2.1,'epside',.5,-1.),C(2.15,3.7,'Dumbbells','only if you like'),C(3.8,6.2,'Face the step','it must not slide')]),
 B([('setup1',.2)],[('set','plain',0,0,2.2),('set','plain',0,1,1.2),('set','plain',1,1,1.1),('turn','plain',0,1,1.1)],[C(.25,2.1,'Palms in','arms by your sides'),C(2.2,4.4,'Shoulders','down and back'),('down',2.4,4.3)]),
 B([('move0',.5)],[('near','plain',0,0,.2),('near','plain',0,ON_/CLOSE,2.),('near','plain',ON_/CLOSE,ON_/CLOSE,1.5)],[C(.4,3.6,'Whole foot','heel and toes down'),('sole',2.1,3.6)]),
 B([('move1',.2),('move2',3.75)],[('work','plain',ON_,ON_,.4),('work','plain',ON_,1,5.7),('work','plain',1,1,.5)],[C(.3,3.5,'Push','through the front foot'),('press',.4,3.3),C(3.6,6.3,'Back foot up','then stand tall')]),
 B([('move3',.2)],[('work','plain',1,1,.2),('work','plain',1,0,4.),('work','plain',0,0,.4)],[C(.3,4.3,'Step down slowly','back foot first'),('land',.35,1.75)]),
 B([('rep',.2)],[('behind','real',0,0,.2),('behind','real',0,1,1.9),('behind','real',1,1,.1),('behind','real',1,0,1.9),('behind~','real',0,0,.1),('behind~','real',0,1,1.9),('behind~','real',1,1,.3)],[C(.3,3.9,'Same leg','until you finish'),C(4.05,6.3,'Then switch','to the other leg')]),
 B([('feel0',.3)],[('work','real',1,1,.2),('work','real',1,OVER,1.7),('work','real',OVER,OVER,1.3),('work','real',OVER,ON_,.9),('work','real',ON_,ON_,1.8)],[C(1.1,3.,'Glute','of the leg on the step'),('point',1.7,3.,'epglute',-1.,-.25),C(3.15,5.7,'Front thigh','of the same leg'),('point',4.,5.6,'epquad',.4,-1.)]),
 B([('watch0',.6)],[('work','plain',ON_,ON_,.7),('bob','plain',0,1,.95),('bob','plain',1,0,.75),('bob','plain',0,1,.95),('bob','plain',1,0,.75),('work','plain',ON_,ON_,.3),('work','plain',ON_,HANG,2.),('work','plain',HANG,HANG,.8),('work','plain',HANG,1,1.3),('work','plain',1,1,.3)],[C(.8,3.9,'Not this','the back foot pushes',True),('spring',.9,2.1),('spring',2.5,3.7),C(4.2,8.4,'This','the front leg lifts'),('press',4.3,6.9)]),
 B([('remember',.2),('key',1.2)],[('near','plain',0,0,.2),('near','plain',0,ON_/CLOSE,1.6),('near','plain',ON_/CLOSE,ON_/CLOSE,3.3),('work','plain',ON_,0,1.6),('work','plain',0,0,.4)],[C(1.2,2.7,'A low step'),C(2.8,5.,'Front knee','a right angle at most'),('knee',2.6,5.)]),
]
REP=[('work','real',0,0,.3),('work','real',0,1,3.),('work','real',1,1,.4),('work','real',1,0,3.),('work','real',0,0,.4)]      # up, stood tall, slowly down; starts and ends stood before the step, so it joins the lesson and itself
REMIND=[('Push','through the front foot',1.,2.9,'press',1.2),('Step down slowly','back foot first',2.9,5.2,'land',3.),('Front knee','a right angle at most',1.,3.2,None,99),('Then switch','to the other leg',3.2,5.9,None,99),None]
SAME={'Push':'move1','Step down slowly':'move3','Front knee':'key','Then switch':'rep'}
def down(m):      # outside each shoulder, down
    a,b=m.at('epshoR'),m.at('epshoL')
    for p,o in((a,b),(b,a)): x=p[0]+np.sign(p[0]-o[0])*.085; m.arrow([[x,p[1]-.045],[x,p[1]-.045+.09*max(.3,m.grow())]])
def sole(m):      # from under the heel and from under the toes, down into the step
    a,b=m.at('epheelR')+[.022,0],m.at('epballR')+[.02,0]; y=(a[1]+b[1])/2+.03; g=.045*m.grow()
    for x in(a[0],b[0]): m.arrow([[x,y],[x,y+.012+g]])
def press(m): c=(m.at('epheelR')+m.at('eptoeR'))/2; m.arrow([c+[0,.027],c+[0,.037+.045*m.grow()]])      # from the sole down into the step
def land(m):      # the way the back foot goes, off the step and down to the floor, outside it
    q=np.array(A(m.p)['epbackL']); k=np.linspace(LEFT[0]*m.last,LEFT[1]*m.last,40); e=np.stack([np.interp(k,np.arange(len(q)),q[:,c]) for c in(0,1)],1); v=np.gradient(e,axis=0)*m.z; n=np.stack([v[:,1],-v[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]; e=e+n*.075/m.z*(1 if n[20,0]<0 else -1); m.arrow(e[:max(6,round(40*m.grow(.9)))])
def spring(m): c=m.at('epbackL')-[.05,0]; m.arrow([c+[0,.03],c+[0,.02-.08*m.grow(.6)]],AMBER,.0095)      # up, behind the back heel
def knee(m):      # along the thigh and the shin
    h,k,a=(m.at(n) for n in('ephipR','epkneeR','epankR')); g=m.grow(); m.line([k,k+(h-k)*g]); m.line([k,k+(a-k)*g]); m.dot(k,.014)
MARKS.update({None:lambda m:None}); MARKS.update(down=down,sole=sole,press=press,land=land,spring=spring,knee=knee); ON.update(knee='bk',press='k',sole='k')
