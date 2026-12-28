# 90/90 hip swivels. Read by lesson.py, which says what B, C, REPS, REMIND and the marks' m are. back: his knees from his left (0), away from the camera, up and over to his right (1); over: the other way; g0 to g4: smaller swings that grow (hip.py). In every part his feet stay where they are.
BEATS=[
 B([('next',.4),('name',1.4),('target',3.45)],[('back','plain',0,1,2.5),('over','plain',0,1,2.5)]),
 B([('works',.35)],[('back','real',0,0,1.5),('back','real',0,.5,1.9)],[C(.45,1.65,'Glutes'),('point',.6,1.65,'gluR',.15,1.),C(1.75,3.3,'Adductors','your inner thighs'),('onto',2.2,3.3,'addL')]),
 B([('setup0',.5)],[('sit','plain',0,0,.7),('sit','plain',0,1,2.3),('sit','plain',1,1,2.8)],[C(.5,3.9,'Sit on the floor','feet wide'),('pins',2.8,3.9),C(4.,5.7,'Knees bent','to a right angle')]),
 B([('setup1',.4)],[('fall','plain',0,0,.5),('fall','plain',0,1,2.),('fall','plain',1,1,3.2)],[C(.4,2.4,'Both knees','to one side'),C(2.5,3.9,'Front leg','its knee falls outwards'),('point',2.6,3.9,'kneeL',.15,-1.),C(4.,5.5,'Back leg','its knee falls inwards'),('point',4.1,5.5,'kneeR',1.,.8)]),
 B([('setup2',.35)],[('tall','plain',0,0,.3),('tall','plain',0,1,1.3),('tall','plain',1,1,3.1)],[C(.35,1.8,'Sit tall'),('tall',.7,1.8),C(1.9,4.5,'Hands behind','if you need support'),('hands',2.1,4.5)]),
 B([('move0',.35)],[('back','plain',0,0,.35),('back','plain',0,.3,1.6),('back','plain',.3,1,2.3),('back','plain',1,1,.5)],[C(.4,2.,'Back knee first'),('point',.5,2.,'kneeR',.3,-1.),C(2.1,4.5,'Then swing both','over to the other side')]),
 B([('move1',.6)],[('g4','plain',0,1,1.5),('g0','plain',0,1,1.6),('g1','plain',0,1,1.7),('g2','plain',0,1,1.8),('g3','plain',0,1,2.)],[C(.6,3.,'Start small','a small swing'),C(3.2,8.4,'A little wider','each time')]),
 B([('rep',.3)],[('back','plain',0,1,2.3),('over','plain',0,1,2.4)],[C(.3,2.2,'Over','to the other side'),C(2.35,4.5,'And back','that counts as one')]),
 B([('feel0',.35)],[('back','real',0,1,1.6),('over','real',0,1,1.9),('over','real',1,1,1.6)],[C(.35,1.7,'Both hips','feel it here'),('point',.5,1.7,'gluR',.15,1.),C(1.8,3.2,'One turns out'),('point',1.9,3.2,'kneeL',.3,-1.),C(3.3,4.9,'The other turns in'),('point',3.4,4.9,'kneeR',.3,-1.)]),
 B([('watch0',.4)],[('force~','plain',0,0,.3),('force~','plain',0,1,2.2),('force~','plain',1,1,1.2),('force~','plain',1,0,1.7),('force~','plain',0,0,2.)],[C(.8,3.6,'Not this','forcing the knee down',True),('push',1.6,3.6),C(4.2,7.3,'This','only as far as is easy')]),
 B([('watch1',.4)],[('slump~','plain',0,0,.3),('slump~','plain',0,1,1.5),('slump~','plain',1,1,1.5),('slump~','plain',1,0,1.3),('slump~','plain',0,0,1.8)],[C(.8,3.2,'Not this','leaning, slumping',True),C(3.7,6.3,'This','shoulders over hips'),('tall',4.2,6.3)]),
 B([('remember',.2),('key',1.1)],[('back','plain',0,1,2.4),('over','plain',0,1,2.4)],[C(1.1,2.3,'Knees move'),C(2.4,4.7,'Feet stay planted','heels stay put'),('pins',2.4,4.7)]),
]
# the loop: a small swing over and back, a wider one, then two whole ones. Each turn is one swing
def _sw(p,d=2.75): return[(p,'real',0,1,d-.2),(p,'real',1,1,.2)]
REPS=[_sw(p) for p in('g0','g1','g2','g3','back','over','back','g4')]
REMIND=[('Start small','a small swing',.1,2.6,None,0),None,('A little wider','each time',.1,2.6,None,0),None,('Back knee first','then swing both',.1,2.6,'point',.1,'kneeR',.3,-1.),('Feet stay planted','heels stay put',.1,2.6,'pins',.1),('Sit tall','no slumping',.1,2.6,None,0),None]
SAME={'Start small':'move1','A little wider':'move1','Back knee first':'move0','Feet stay planted':'key','Sit tall':'setup2'}
def pins(m):      # a ring on the mat round the spot each foot keeps to; only what he does not cover
    g=m.grow(.5); T=taken(m.p,m.i,3); h,w=T.shape
    for n in 'RL':
        q=np.array([m.at(f'pin{n}{i%16}') for i in range(17)]); c=q[:16].mean(0); q=c+(q-c)*(1.5-.5*g); t=np.linspace(0,16,161); q=np.stack([np.interp(t,range(17),q[:,k]) for k in(0,1)],1); free=[0<=x<w and 0<=y<h and not T[int(y),int(x)] for x,y in q*[w,h]]; run=[]
        for p,ok in [*zip(q,free),(None,False)]:
            if ok: run.append(p)
            else: m.line(run) if len(run)>5 else None; run=[]
def tall(m):      # up behind his back
    a,b=m.at('seat'),m.at('nape'); x=min(a[0],b[0],m.at('shoR')[0],m.at('shoL')[0])-.09; y=a[1]-.13; m.arrow([[x,y],[x,y-(y-b[1]+.02)*max(.3,m.grow(.8))]])
def hands(m): c=m.at('handR'); m.arrow([c-[.13,.13],c-[.075-.035*m.grow(.4),.085-.035*m.grow(.4)]])      # at the hand you see, on the floor behind him
def onto(m,n): c=m.at(n); m.arrow([c+[.03,-.23],c+[.01,-.13+.045*m.grow(.4)]])      # from above, its head on the muscle itself
def push(m): c=m.at('handR'); m.arrow([c-[.0,.16],c-[.0,.09-.045*m.grow(.4)]],AMBER)      # down on to the hand that pushes
MARKS.update({None:lambda m:None}); MARKS.update(pins=pins,tall=tall,hands=hands,onto=onto,push=push); ON.update(onto='b',hands='b')
