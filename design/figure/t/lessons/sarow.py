# The one-arm dumbbell row. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
# Parts: 'work' (from above and a little behind, muscles in red: the view he trains beside), 'side' and 'front' (the same rep from the side and from in front), all from the arm hanging (0) to the top (1); 'on' (stood beside the bench 0, hand and knee on it 1); 'near' (the same from the bench's side, shown mirrored, so that he still faces right and the hand and knee on it are in front); 'foot' (the standing foot on its toes 0, flat 1); 'twist' (from the top 0, his chest turned open 1). front~: the same thing mirrored, his other arm's turn.
BEATS=[
 B([('next',.3),('name',1.3),('works',3.05)],[('work','real',0,0,.5),('work','real',0,1,1.6),('work','real',1,1,.5),('work','real',1,0,1.9),('work','real',0,0,.95)],[C(3.5,4.35,'Lats'),('land',3.5,4.35,'lat'),C(4.4,5.45,'Upper back'),('land',4.4,5.45,'up')]),
 B([('kit',.2),('setup0',2.8)],[('on','plain',0,0,2.25),('on','plain',0,1,2.95),('near~','plain',1,1,3.05)],[C(.25,1.35,'One dumbbell'),C(1.4,2.7,'One bench','set flat'),C(2.85,4.85,'One side','hand and knee on it'),C(5.,6.45,'Hand','under your shoulder'),('under',5.35,6.45,'oashoL','oapalm'),C(6.55,8.1,'Knee','under your hip'),('under',6.6,8.1,'oahipL','oakneeL')]),
 B([('setup1',.2)],[('foot','plain',0,0,.3),('foot','plain',0,1,1.),('foot','plain',1,1,1.2)],[C(.25,2.45,'Other foot','flat on the floor'),('sole',.6,2.45)]),
 B([('setup2',.2),('setup3',4.95)],[('side','plain',0,0,8.8)],[C(.25,4.7,'Brace','your stomach'),('brace',.5,4.7),C(4.95,6.1,'Back flat'),('stick',5.,6.1),C(6.2,8.7,'Eyes down','a little ahead of you'),('gaze',6.25,8.7)]),
 B([('move0',.15),('move1',3.6)],[('side','plain',0,0,3.6),('side','plain',0,1,1.9),('side','plain',1,1,.5),('front','plain',1,0,1.),('front','plain',0,1,1.3),('front','plain',1,1,.6)],[C(.25,3.4,'Arm long','below your shoulder'),('hang',.5,3.4),C(3.65,5.95,'Breathe out','pull your elbow up'),('elbow',3.7,5.95),C(6.05,8.8,'Arm close','to your side'),('close',6.2,8.8)]),
 B([('move2',.15)],[('front','plain',1,1,4.75)],[C(.25,4.6,'Stop','before your body twists'),('level',.4,4.6)]),
 B([('move3',.15)],[('side','plain',1,1,.4),('side','plain',1,0,3.3),('side','plain',0,0,1.2)],[C(.25,2.9,'Breathe in','lower it slowly'),('lower',.3,2.9),C(3.,4.8,'Arm long','again'),('hang',3.3,4.8)]),
 B([('rep',.15)],[('front','plain',0,.8,1.),('front','plain',.8,0,1.),('front~','plain',0,0,.2),('front~','plain',0,1,1.1),('front~','plain',1,0,1.1)],[C(.25,1.95,'One arm','finish it first'),C(2.05,4.3,'Then switch','to your other arm')]),
 B([('feel0',.2)],[('work','real',0,0,.4),('work','real',0,1,1.5),('work','real',1,1,1.),('work','real',1,0,1.9),('work','real',0,0,.5)],[C(.3,1.95,'Upper back'),('land',.35,1.95,'up'),C(2.05,5.2,'Lats','the side of your back'),('land',2.1,5.2,'lat')]),
 B([('watch0',.15)],[('front','plain',0,1,1.1),('twist','plain',0,1,1.3),('twist','plain',1,1,1.),('twist','plain',1,0,1.1),('twist','plain',0,0,1.45)],[('fault',.9,5.9),C(1.3,3.8,'Not this','chest twisted open',True),C(4.,5.9,'This','shoulders stay square')]),
 B([('remember',.15),('key',1.05)],[('side','plain',0,0,1.),('side','plain',0,1,1.7),('side','plain',1,1,.8)],[C(1.05,3.4,'Pull','toward your hip'),('tohip',1.05,3.4)]),
]
REP=[('work','real',0,0,.5),('work','real',0,1,1.6),('work','real',1,1,.7),('work','real',1,0,2.9),('work','real',0,0,.4)]      # hanging, up, a moment at the top, slowly down; starts and ends hanging, so it joins itself
REMIND=[('Pull','toward your hip',.2,2.7,'tohip',.3),('Breathe in','lower it slowly',2.7,5.8,'lower',2.8),('Upper back','does the pulling',.4,3.2,'land',1.,'up'),('Shoulders','square to the floor',1.2,3.6,None,1.4),('Other arm','once this one is done',2.9,5.9,None,.3)]
SAME={'Pull':'key','Breathe in':'move3','Upper back':'feel0','Shoulders':'watch0','Other arm':'rep'}
def ring(m,c,r,col=WHITE): m.line([c+np.array([np.cos(g),np.sin(g)])*r*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)],col)
def tip(m,c,x,y,size=.15,gap=.0,**k): v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*(gap+size)/m.z,c+v*(gap+size*.35*(1-m.grow(.4)))/m.z],**k)      # an arrow whose point is on a place, coming from (x right, y down)
def land(m,n): tip(m,m.at('oalat'),-.75,-1.,.17) if n=='lat' else tip(m,m.at('oaup'),-.35,-1.,.15)
def under(m,a,b): a,b=m.at(a),m.at(b); m.line([a,a+(b-a)*max(.1,m.grow(.5))]); m.dot(a,.012); m.dot(b,.012)
def sole(m): tip(m,m.at('oatoe',-1),1.,-.55,.17,.03)
def brace(m): c=m.at('oabelly')+[0,.022]; m.arrow([c+[0,.15],c+[0,.05*(1-m.grow(.4))]])      # up to his stomach, in the gap between his arm and his thigh
def hang(m):      # straight down from his shoulder to the dumbbell
    a,b=m.at('shoulder'),m.at('weight'); m.line([a,a+(b-a)*max(.1,m.grow(.6))]); m.dot(a,.012); m.dot(b,.012)
def ahead(m,n,to,k=None,least=.075,gap=.05,w=.0095):      # an arrow along what is left of a thing's way to its last place (or its first), or to k; it goes as the thing arrives
    a,b=m.at(n),(m.at(n,-1 if to else 0) if k is None else k); d=(b-a)*m.z; l=np.linalg.norm(d); g=gap+(l-gap)*m.grow(.5)
    if l>gap+least: m.arrow([a+d/l*gap/m.z,a+d/l*max(gap+.05,g)/m.z],w=w,a=min(1.,(l-gap-least)/.03))
def elbow(m): ahead(m,'elbow',1)
def hipat(m): return m.at('belly')+[-.014,.014]      # the fold at the front of his hip, where the dumbbell ends up under
def tohip(m):      # a ring on his hip, and an arrow from the dumbbell to it
    c=hipat(m); ring(m,c,.035); v=(c-m.at('weight'))*m.z; l=np.linalg.norm(v); ahead(m,'weight',1,c-v/l*.045/m.z,gap=.10)
def lower(m):      # under the dumbbell, straight down, as long all the way; it rides with it and goes as it arrives
    c=m.at('weight')+[0,.065]; m.arrow([c,c+[0,.05+.11*m.grow(.4)]],a=min(1.,abs(m.at('weight',0)[1]-m.at('weight')[1])/.03))
def close(m):      # in to his elbow, from outside
    c=m.reach(m.at('elbow'),(-1,0),.018); m.arrow([c-np.array([.15,0])/m.z,c-np.array([.05*(1-m.grow(.4)),0])/m.z])
def level(m,j=None,col=WHITE,w=Z,a=1.):      # the white one is drawn dead level: the camera, a little to one side, tips it by a hair
    p,q=m.at('levR',j),m.at('levL',j)
    if col==WHITE: p[1]=q[1]=(p[1]+q[1])/2
    m.line([p,q],col,w,a)
def gaze(m):      # from his eyes to the place on the floor they rest on
    e,g=m.at('eye'),m.at('gaze'); g=e+(g-e)*min(1.,(.905-e[0])/max(1e-3,g[0]-e[0])); k=m.grow(.6); m.arrow([e+(g-e)*.12,e+(g-e)*(.3+.7*k)],w=.007,size=.024)
def fault(m):      # the level line stays where it was; the one across his shoulders tips with them
    if m.p!='twist': return level(m) if m.p=='front' and m.i>m.last*.9 else None
    g=min(1,m.i/m.last*1.6); level(m,0,a=1-.35*g)
    if g>.06: level(m,None,tuple(round(a+(b-a)*g) for a,b in zip(WHITE,AMBER)),.0095,min(1,g*2))
MARKS.update({None:lambda m:None,'land':land,'under':under,'sole':sole,'brace':brace,'hang':hang,'elbow':elbow,'tohip':tohip,'lower':lower,'close':close,'level':level,'gaze':gaze,'fault':fault}); ON.update(land='b',fault='b',under='b',brace='b',hang='bk',elbow='b',tohip='bk',lower='bk')
