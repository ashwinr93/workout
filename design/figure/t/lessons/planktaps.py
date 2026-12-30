# The plank with shoulder taps. Read by lesson.py, which says what B, C, REPS, REMIND and the marks' m are. tapa, rearA, open and feel: one hand goes from the mat (0) to the other shoulder (1), his weight over the hand that stays; tapb and rearB: the other hand. They take turns, since every tap swaps sides.
ABS_,OBL_,DELT_=(.2,1.),(-1.,.35),(-1.,-.3)      # the way each muscle's arrow comes in
def _tap(p,out=1.6,hold=.3,back=1.6,l='plain'): return[(p,l,0,1,out),(p,l,1,1,hold),(p,l,1,0,back)]
BEATS=[
 B([('next',.3),('name',1.3),('works',2.95)],[('open','real',0,0,.3),('open','real',0,1,2.3),('open','real',1,1,.5),('open','real',1,0,2.3),('open','real',0,0,.8)],[C(3.85,4.85,'Abs'),('land',3.9,4.85,'abs',*ABS_),C(4.9,6.1,'Obliques','the sides of your waist'),('land',4.95,6.1,'oblR',*OBL_)]),
 B([('setup0',.5)],[('on','plain',0,0,.4),('on','plain',0,1,3.5),('on','plain',1,1,2.5)],[C(.5,1.45,'High plank'),C(1.5,3.6,'Hands','under your shoulders'),('above',1.6,6.2),C(3.65,6.2,'Arms straight')]),
 B([('setup1',.5)],[('round','plain',0,1,1.),('feet','plain',0,0,.2),('feet','plain',0,1,2.6),('feet','plain',1,1,2.3)],[C(.5,3.6,'Feet','a little wider than your hips'),('base',1.2,5.9),C(3.65,5.9,'A wider base','keeps you steady')]),
 B([('setup2',.7)],[('home','plain',0,1,1.),('sag','plain',0,0,4.5)],[C(.7,1.85,'Brace','your stomach'),('point',1.05,1.85,'belly',.1,1.),C(1.9,3.1,'Squeeze','your glutes'),('point',1.95,3.1,'seat',-.15,-1.),C(3.15,5.4,'Straight','from head to heels'),('straight',3.3,5.4)]),
 B([('move0',.3)],[('tapa','plain',0,0,.3),('tapa','plain',0,.4,1.3),('tapa','plain',.4,1,2.),('tapa','plain',1,1,.9),('tapa','plain',1,0,1.7),('tapa','plain',0,0,.2)],[C(.3,1.75,'Shift your weight','on to one hand'),('press',.45,1.75),C(1.85,4.4,'Tap','that shoulder'),('tap',1.9,3.6)]),
 B([('move1',.3),('move2',5.1)],[('tapb','plain',0,0,.1),*_tap('tapb'),('tapa','plain',0,0,.1),*_tap('tapa'),('tapa','plain',0,0,.2)],[C(.3,4.8,'Tap slowly','side to side'),('tap',.4,1.6),('tap',4.,4.8),C(5.1,7.2,'Keep breathing','steadily')]),
 B([('feel0',.4)],[('feel','real',0,0,.7),('feel','real',0,1,2.),('feel','real',1,1,3.3)],[C(.4,1.5,'Core'),('land',.6,1.5,'abs',*ABS_),C(1.55,2.7,'Shoulders'),('land',1.6,2.7,'deltR',*DELT_),C(2.75,5.8,'Resist the twist','with a hand up')]),
 B([('watch0',.6)],[('sag','plain',0,0,.9),('sag','plain',0,1,1.4),('sag','plain',1,1,1.4),('sag','plain',1,0,1.4),('sag','plain',0,0,2.)],[C(1.5,3.6,'Not this','hips sagging',True),('sagging',.9,6.9),C(4.3,6.9,'This','glutes tight, ribs down')]),
 B([('remember',.1),('key',1.)],[*_tap('rearB',1.5,.4,1.4),*_tap('rearA',1.5,.4,1.4)],[C(1.,6.4,'Hips square','no rocking'),('hips',1.,6.4)]),
]
EVEN=('on','in')      # these keep their own clock (planktaps.py)
def _rep(p): return[(p,'real',0,0,.15),(p,'real',0,1,1.5),(p,'real',1,1,.3),(p,'real',1,0,1.5),(p,'real',0,0,.15)]      # slowly up to the shoulder, and as slowly back
REPS=[_rep(p) for p in('tapa','tapb','tapa','tapb','rearA','rearB','tapa','tapb')]      # mostly the view he copies; one pair from behind, where square hips show. Both hands are on the mat each time the view or the side changes, and the loop starts and ends there
H_=('Hips square','no rocking',.15,3.45,'hips',.15)
REMIND=[('Shift your weight','then tap',.15,2.6,'press',.2),None,('Tap slowly','side to side',.15,3.2,'tap',.2),None,H_,H_,('Keep breathing','steadily',.2,3.2,None,0),None]
SAME={'Shift your weight':'move0','Tap slowly':'move1','Keep breathing':'move2','Hips square':'key','Hands':'setup0','Feet back':'setup1','Brace':'setup2'}
GETIN=[('in','plain',0,0,.6),('in','plain',0,1,6.4),('in','plain',1,1,.7),('tapa','real',0,0,.8)]      # on hands and knees; one foot back, then the other; steady, where the loop starts
GETWORDS=[('Hands','under your shoulders',.2,1.9),('Feet back','a little wider than your hips',2.,6.),('Brace','straight from head to heels',6.1,8.4)]
def stays(m): return 'L' if m.p in('tapb','rearB') else 'R'      # the hand that carries him
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.15/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def above(m): p,q=m.at('shoR'),m.at('wriR'); m.line([p,q]); m.dot(p,.012); m.dot(q,.012)      # the near shoulder straight over its hand
def base(m):      # on the mat behind his feet: how wide they stand, which grows with them
    a,b=m.at('ballR'),m.at('ballL'); y=max(a[1],b[1])+.045; g=max(.05,m.grow(.4)); c=(a+b)/2
    for q in(a,b): x=c[0]+(q[0]-c[0])*g; m.arrow([[c[0],y],[x,y]])
def straight(m): a,b=m.at('pkheel'),m.at('pkhead'); g=max(.03,m.grow(.6)); m.line([a,a+(b-a)*g],w=.0095); m.dot(a,.012); m.dot(b,.012,a=g)
def press(m):      # down beside the arm that carries him, more as his weight comes on to it
    s=stays(m); g=sm(m.i/m.last/.4); out=-1 if s=='R' else 1; b=m.at('under'+s)+[out*.085,-.03]; m.arrow([b-[0,.05+.13*g],b])
def tap(m):      # along what is left of the hand's way to the other shoulder
    o='R' if stays(m)=='L' else 'L'; q=np.array(A(m.p)['palm'+o])[m.i:]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q*m.z,axis=0),axis=1))] if len(q)>1 else np.zeros(1)
    if l[-1]<.12: return
    m.arrow([[np.interp(x,l,q[:,j]) for j in(0,1)] for x in np.linspace(.07,l[-1]-.02,24)],a=min(1.,(l[-1]-.12)/.03))
def hips(m): a,b=m.at('levR'),m.at('levL'); c=(a+b)/2; g=max(.03,m.grow(.5)); m.line([c+(a-c)*g,c+(b-c)*g],w=.0095); m.dot(a,.012,a=g); m.dot(b,.012,a=g)      # a line laid across the back of his hips, which stays level
def sagging(m):      # the straight line stays where it was; his hips leave it
    a,b=m.at('pkheel',0),m.at('pkhead',0); m.line([a,b]); m.dot(a,.012); m.dot(b,.012); g=sm((m.i/m.last-.25)*2.5); h=m.at('pkhip')
    if g>0: m.line([m.at('pksho'),h,m.at('pkank')],AMBER,.0095,g); m.dot(h,.013,AMBER,g)
MARKS.update({None:lambda m:None}); MARKS.update(land=land,above=above,base=base,straight=straight,press=press,tap=tap,hips=hips,sagging=sagging); ON.update(land='b',above='b',base='b',straight='b',tap='b',hips='b',sagging='b')
