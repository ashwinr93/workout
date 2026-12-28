# 90/90 hip swivels. Read by lesson.py, which says what B, C, REPS, REMIND and the marks' m are. over: his knees from his right (0) up and over to his left (1); back: the other way; g0 to g4: smaller swings that grow (hip.py). In every part his feet stay where they are.
BEATS=[
 B([('next',.4),('name',1.4),('target',3.45)],[('back','plain',0,1,2.5),('over','plain',0,1,2.5)]),
 B([('works',.35)],[('back','real',0,0,1.5),('back','real',0,.5,1.9)],[C(.45,1.65,'Glutes'),('point',.6,1.65,'gluR',.15,1.),C(1.75,3.3,'Adductors','your inner thighs'),('onto',2.2,3.3,'addL')]),
 B([('setup0',.5)],[('sit','plain',0,0,.7),('sit','plain',0,1,2.3),('sit','plain',1,1,2.8)],[C(.5,3.9,'Feet wide','sit on the floor'),('pins',2.8,3.9),C(4.,5.7,'Knees bent','to about 90°')]),
 B([('setup1',.4)],[('fall','plain',0,0,.5),('fall','plain',0,1,2.),('fall','plain',1,1,3.2)],[C(.4,2.4,'Knees to one side','both of them'),C(2.5,3.9,'Front leg','turned out'),('turn',2.7,3.9,'R',1),C(4.,5.5,'Back leg','turned in'),('turn',4.1,5.5,'L',1)]),
 B([('setup2',.35)],[('tall','plain',0,0,.3),('tall','plain',0,1,1.3),('tall','plain',1,1,3.1)],[C(.35,1.8,'Sit tall'),('tall',.7,1.8),C(1.9,4.5,'Hands behind','if you need support'),('hands',2.1,4.5)]),
 B([('move0',.35)],[('over','plain',0,0,.35),('over','plain',0,.3,1.5),('over','plain',.3,1,2.4),('over','plain',1,1,.5)],[C(.4,2.,'Back knee first'),('path',.4,2.,'L',.6),C(2.1,4.5,'Then swing both','over to the other side')]),
 B([('move1',.6)],[('g4','plain',0,1,1.5),('g0','plain',0,1,1.6),('g1','plain',0,1,1.7),('g2','plain',0,1,1.8),('g3','plain',0,1,2.)],[C(.6,3.,'Start small','a small swing'),C(3.2,8.4,'Then a little wider','each time')]),
 B([('rep',.3)],[('over','plain',0,1,2.3),('back','plain',0,1,2.4)],[C(.3,2.2,'Over','to the other side'),C(2.35,4.5,'And back','that is one rep')]),
 B([('feel0',.35)],[('feel','plain',0,0,.2),('feel','plain',0,1,1.5),('feel','real',1,1,3.4)],[C(.35,1.7,'Both hips','feel it here'),C(1.8,3.2,'One turns out'),('turn',1.9,3.2,'L',-1),C(3.3,4.9,'The other turns in'),('turn',3.4,4.9,'R',-1)]),
 B([('watch0',.4)],[('force~','plain',0,0,.3),('force~','plain',0,1,2.2),('force~','plain',1,1,1.2),('force~','plain',1,0,1.7),('force~','plain',0,0,2.)],[C(.8,3.6,'Not this','forcing the knee down',True),('push',1.6,3.6),C(4.2,7.3,'This','only as far as is easy')]),
 B([('watch1',.4)],[('slump~','plain',0,0,.3),('slump~','plain',0,1,1.5),('slump~','plain',1,1,1.5),('slump~','plain',1,0,1.3),('slump~','plain',0,0,1.8)],[C(.8,3.2,'Not this','leaning, slumping',True),('square',.9,6.3),C(3.7,6.3,'This','shoulders over hips')]),
 B([('remember',.2),('key',1.1)],[('back','plain',0,1,2.4),('over','plain',0,1,2.4)],[C(1.1,2.3,'Knees move'),C(2.4,4.7,'Feet stay planted'),('pins',2.4,4.7)]),
]
# the loop: a small swing over and back, a wider one, then two whole ones. Each turn is one swing
def _sw(p,d=2.75): return[(p,'real',0,1,d-.2),(p,'real',1,1,.2)]
REPS=[_sw(p) for p in('g0','g1','g2','g3','over','back','over','g4')]
REMIND=[('Start small','a small swing',.1,2.6,None,0),None,('Then a little wider','each time',.1,2.6,None,0),None,('Back knee first','then swing both',.1,2.6,'path',.1,'L',.6),('Feet stay planted','only your knees move',.1,2.6,'pins',.1),('Sit tall','no slumping',.1,2.6,None,0),None]
SAME={'Start small':'move1','Then a little wider':'move1','Back knee first':'move0','Feet stay planted':'key','Sit tall':'setup2'}
def pins(m):      # a ring on the mat round each heel, which never moves; only what his foot does not cover
    g=m.grow(.5); T=taken(m.p,m.i,3); h,w=T.shape
    for n in 'RL':
        q=np.array([m.at(f'pin{n}{i%16}') for i in range(17)]); c=q[:16].mean(0); q=c+(q-c)*(1.9-.5*g); t=np.linspace(0,16,161); q=np.stack([np.interp(t,range(17),q[:,k]) for k in(0,1)],1); free=[0<=x<w and 0<=y<h and not T[int(y),int(x)] for x,y in q*[w,h]]; run=[]
        for p,ok in [*zip(q,free),(None,False)]:
            if ok: run.append(p)
            else: m.line(run) if len(run)>5 else None; run=[]
def turn(m,n,way):      # over the thigh, the way it is turned: 1 towards his right, -1 towards his left
    q=np.array([m.at(f'turn{n}{i}') for i in range(13)])[::way]; k=max(3,round(13*m.grow(.7))); m.arrow(q[:k])
def tall(m):      # up behind his back
    a,b=m.at('seat'),m.at('nape'); x=min(a[0],b[0])-.06; m.arrow([[x,a[1]-.05],[x,a[1]-.05-(a[1]-b[1]+.02)*max(.1,m.grow(.8))]])
def hands(m):      # from behind him, at each hand
    for n in 'RL': c=m.at('hand'+n)-[0,.012]; m.arrow([c-[.15,0],c-[.15-.09*m.grow(.4),0]])
def onto(m,n): c=m.at(n); m.arrow([c+[.03,-.2],c+[.006,-.07+.04*m.grow(.4)]])      # from above, its head on the muscle itself
def path(m,n,to):      # along what is left of the way his knee goes, up to a part of the whole
    q=np.array(A(m.p)['top'+n]); q=q[m.i:max(m.i+1,round(to*(len(q)-1)))]+[0,-.01]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q*m.z,axis=0),axis=1))] if len(q)>1 else np.zeros(1)
    if l[-1]>.05: m.arrow([[np.interp(x,l,q[:,j]) for j in(0,1)] for x in np.linspace(0,l[-1],24)],a=min(1.,(l[-1]-.05)/.03))
def push(m): c=m.at('handR'); m.arrow([c-[.0,.17],c-[.0,.17-.09*m.grow(.4)]],AMBER)      # down on to the hand that pushes
def square(m):      # a line through his shoulders, longer than they are wide: level, or not
    a,b=m.at('shoR'),m.at('shoL'); v=b-a; t=abs(np.degrees(np.arctan2(v[1],abs(v[0]*m.z[0])))); m.line([a-v*.42,a+v*(-.42+1.84*max(.05,m.grow(.5)))],AMBER if t>5 else WHITE,.0095)
MARKS.update({None:lambda m:None}); MARKS.update(pins=pins,turn=turn,tall=tall,hands=hands,onto=onto,path=path,push=push,square=square); ON.update(turn='b',onto='b',path='b',square='b',hands='b')
