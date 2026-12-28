# The one-arm dumbbell row. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' part goes from the arm hanging (0) to the top (1). other~: the same thing mirrored, his other arm's turn.
BEATS=[
 B([('next',.4),('name',1.4),('sets',3.25),('target',4.45),('rest',6.55)],[('rep','plain',0,0,1.),('rep','plain',0,1,1.9),('rep','plain',1,1,.7),('rep','plain',1,0,3.2),('rep','plain',0,0,.8),('over','plain',0,1,1.2)]),
 B([('works',.35)],[('work','real',0,0,.4),('work','real',0,1,1.7),('work','real',1,1,.7),('work','real',1,0,2.2),('work','real',0,0,.2)],[C(.5,2.6,'Lats'),('point',.7,2.6,'lats2',-.25),C(2.6,4.8,'Upper back'),('point',2.6,4.8,'upperback4')]),
 B([('kit',.35),('setup0',3.)],[('on','plain',0,0,1.9),('on','plain',0,1,3.3),('on','plain',1,1,3.1)],[C(.35,1.55,'One dumbbell'),C(1.6,2.85,'One bench','set flat'),C(3.,4.95,'One side','hand and knee on the bench'),C(5.,6.5,'Hand','under your shoulder'),('under',5.,6.5,'shoulderL','palmL'),C(6.55,8.1,'Knee','under your hip'),('under',6.55,8.1,'hipL','kneeL')]),
 B([('setup1',.3)],[('foot','plain',0,0,.4),('foot','plain',0,1,1.2),('foot','plain',1,1,1.2)],[C(.3,2.7,'Other foot','flat on the floor'),('point',.5,2.7,'ankle',-1.,-.25)]),
 B([('setup2',.3)],[('side','plain',0,1,1.),('side','plain',1,1,3.9)],[C(.4,4.7,'Brace','your stomach'),('waist',.9,4.7)]),
 B([('setup3',.2)],[('side','plain',1,1,3.3),('side','plain',1,0,.9)],[C(.2,1.35,'Back','flat'),('stick',.2,1.35),C(1.4,3.4,'Eyes','on the floor a little ahead'),('gaze',1.4,3.4)]),
 B([('move0',.2),('move1',3.7)],[('rep','plain',0,0,4.1),('rep','plain',0,1,2.2),('rep','plain',1,1,2.6)],[C(.3,3.5,'Arm long','below your shoulder'),('hang',.3,3.5),C(3.7,8.7,'Elbow up','close to your side, breathing out'),('elbow',4.,8.7)]),
 B([('move2',.3)],[('front','plain',0,1,1.),('front','plain',1,1,3.9)],[C(.9,4.8,'Stop','before your body twists'),('level',1.,4.8)]),
 B([('move3',.3)],[('front','plain',1,0,.8),('rep','plain',1,0,3.6),('rep','plain',0,0,.8)],[C(.8,4.9,'Lower','slowly, breathing in, until your arm is long'),('lower',.8,4.4)]),
 B([('rep',.3)],[('swap','plain',0,0,.2),('swap','plain',0,1,1.2),('swap','plain',1,1,.55),('other~','plain',0,0,.5),('other~','plain',0,1,1.3),('other~','plain',1,1,.3),('other~','plain',1,0,1.9),('other~','plain',0,0,.2),('swap','plain',1,1,.5),('swap','plain',1,0,.9)],[C(.3,1.9,'One arm','finish it first'),C(2.,6.1,'Then switch','to your other arm')]),
 B([('feel0',.4)],[('over','plain',0,1,.8),('work','real',0,0,.3),('work','real',0,1,1.6),('work','real',1,1,1.4),('work','real',1,0,2.2),('work','real',0,0,.2)],[C(.8,2.3,'Upper back'),('point',.9,2.3,'upperback4'),C(2.35,5.6,'Lats','down the side of your back'),('point',2.35,5.6,'lats2',-.25)]),
 B([('watch0',1.9)],[('over','plain',1,0,.8),('rep','plain',0,1,1.5),('front','plain',0,1,.9),('twist','plain',0,1,1.3),('twist','plain',1,1,.9),('twist','plain',1,0,1.2),('twist','plain',0,0,1.4)],[('fault',2.9,7.9),C(3.4,6.3,'Not this','chest twisted open',True),C(6.35,8.,'This','shoulders square to the floor')]),
 B([('remember',2.2),('key',3.1)],[('front','plain',1,0,.8),('rep','plain',1,0,2.),('rep','plain',0,0,.4),('rep','plain',0,1,2.1),('rep','plain',1,1,.8),('rep','plain',1,0,2.9),('rep','plain',0,0,.2),('over','plain',0,1,.9)],[C(3.1,6.,'Pull','toward your hip, not your chest'),('tohip',3.1,6.)]),
]
REP=[('work','real',0,0,.9),('work','real',0,1,1.6),('work','real',1,1,.7),('work','real',1,0,2.9),('work','real',0,0,.2)]      # hanging, up, a moment at the top, slowly down; starts and ends hanging, so it joins the lesson and itself
# each reminder comes up as its own movement starts
REMIND=[('Elbow up','close to your side',.3,3.2,'elbow',.6),('Pull','toward your hip',.3,3.2,'tohip',.6),('Stop','before your body twists',1.5,3.6,None,0),('Lower','slowly',2.9,6.1,'lower',3.2),('Then switch','same on your other arm',.3,5.9,None,0)]
SAME={'Elbow up':'move1','Pull':'key','Stop':'move2','Lower':'move3','Then switch':'rep'}
def path(m,n,off=0.):      # where a thing goes through the whole rep, in the picture
    return np.array(A(m.p)[n])
def ahead(m,n,to,gap,least=.05):      # an arrow along what is left of its way, from gap in front of it; to: the last step or the first
    q=path(m,n); q=q[m.i:] if to else q[:m.i+1][::-1]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q*m.z,axis=0),axis=1))] if len(q)>1 else np.zeros(1)
    if l[-1]-gap<least: return
    m.arrow([[np.interp(x,l,q[:,j]) for j in(0,1)] for x in np.linspace(gap,l[-1],20)],a=min(1.,(l[-1]-gap-least)/.03))
def under(m,a,b): a,b=m.at(a),m.at(b); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
def waist(m): f,s=m.at('flank'),m.at('shoulder'); m.dot(np.array([f[0]+(s[0]-f[0])*.32,f[1]+.012]))      # the side of his waist, clear of the hip
def hang(m): under(m,'shoulder','weight')
def elbow(m): ahead(m,'elbow',1,.05)
def tohip(m): ahead(m,'weight',1,.12)
def lower(m): ahead(m,'weight',0,.125)
def level(m,j=None,col=WHITE,w=Z,a=1.): m.line([m.at('levR',j),m.at('levL',j)],col,w,a)
def gaze(m): e,g=m.at('eye'),m.at('gaze'); g=e+(g-e)*min(1.,(.905-e[0])/max(1e-3,g[0]-e[0])); m.arrow([e+(g-e)*.12,g],w=.0065,a=.9,size=.022)
def fault(m):      # the level line stays where it was; the one across his shoulders tips with them
    if m.p!='twist': return level(m) if m.p=='front' and m.i>m.last*.9 else None
    g=min(1,m.i/m.last*1.6); level(m,0,a=1-.35*g)
    if g>.06: level(m,None,tuple(round(a+(b-a)*g) for a,b in zip(WHITE,AMBER)),.0095,min(1,g*2))
MARKS.update({None:lambda m:None,'waist':waist,'under':under,'hang':hang,'elbow':elbow,'tohip':tohip,'lower':lower,'level':level,'gaze':gaze,'fault':fault}); ON.update(waist='b',fault='b',under='b',hang='bk',elbow='b',tohip='b',lower='k')      # lower crosses the beam under the bench, never the dumbbell
