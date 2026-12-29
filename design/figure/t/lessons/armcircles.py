# Arm circles. Read by lesson.py, which says what B, C, REPS, REMIND and the marks' m are. go1 to go4: the four quarters of the loop, each starting and ending still, arms straight out: forward with the palms down; palms turned up, forward again and wider; backward with the palms up; palms turned down, backward again and wider. grow: small to big in one go. All but back (from behind, where the backs of his shoulders show), raise (straight on), palms (one arm, close) and shrug (his neck, close) are seen from in front and to one side.
EVEN={'grow','back','go1','go2','go3','go4'}      # circles keep one pace
BEATS=[
 B([('next',.4),('name',1.4),('target',2.9)],[('grow','plain',0,1,5.6)]),
 B([('works',.3)],[('back','real',0,1,5.)],[C(.6,2.4,'Delts','your shoulders'),('onto',.7,2.4,'acside'),C(2.5,4.6,'Rear delts'),('outto',2.6,4.5)]),
 B([('setup0',.35)],[('raise','plain',0,0,3.3)],[C(.35,1.5,'Stand tall'),C(1.6,3.1,'Feet apart','about shoulder width'),('feet',1.7,3.1)]),
 B([('setup1',.2)],[('raise','plain',0,0,.2),('raise','plain',0,1,2.4),('raise','plain',1,1,.6),('palms','plain',0,0,2.)],[C(.2,3.1,'Arms out','to shoulder height'),('height',.6,3.1),C(3.2,5.,'Palms down')]),
 B([('move0',.25)],[('go1','plain',0,1,6.)],[C(.25,2.3,'Circle forward'),('ring',.4,5.3),C(2.4,5.3,'Small at first','then a little bigger')]),
 B([('move1',.2)],[('palms','plain',0,0,.5),('palms','plain',0,1,1.7),('palms','plain',1,1,1.),('go2','plain',1/6,1,5.)],[C(.2,3.,'Palms up','halfway through'),('flip',.5,2.7),C(3.3,7.4,'Can feel easier','on the shoulder'),('ring',3.6,7.4)]),
 B([('move2',1.7)],[('go3','plain',0,1,5.4),('palms','plain',1,1,.3),('palms','plain',1,0,1.4),('palms','plain',0,0,.5),('go4','plain',1/6,1,4.6)],[C(1.7,5.1,'Circle backward','palms up first'),('ring',.6,5.1,True),C(5.4,7.5,'Palms down','halfway through'),('flip',5.6,7.4,True),C(7.7,11.4,'Still backward','a little bigger'),('ring',7.9,11.3,True)]),
 B([('watch0',.4)],[('shrug','plain',0,0,.6),('shrug','plain',0,1,1.2),('shrug','plain',1,1,1.8),('shrug','plain',1,0,1.3),('shrug','plain',0,0,1.8)],[C(.9,3.6,'Not this','shoulders to the ears',True),('lift',1.5,3.6,True),C(3.9,6.4,'This','down and relaxed'),('lift',4.2,6.4,False)]),
 B([('remember',.2),('key',1.1)],[('grow','plain',0,1,5.6)],[C(1.1,2.3,'Start small'),C(2.4,5.2,'Let them grow'),('ring',.5,4.8)]),
]
# the loop: the whole exercise in four turns, ending on the pose it starts from
REPS=[[(f'go{i}','real',0,1,5.85),(f'go{i}','real',1,1,.15)] for i in(1,2,3,4)]      # a breath of stillness, so that the loop's last picture is its first
REMIND=[('Circle forward','small at first',.2,5.3,'ring',.4),('Palms up','bigger circles forward',.1,5.3,'ring',1.1),('Circle backward','palms still up',.2,5.3,'ring',.4,True),('Palms down','bigger circles backward',.1,5.3,'ring',1.1,True)]
SAME={'Circle forward':'move0','Palms up':'move1','Circle backward':'move2','Palms down':'move2'}
def hoop(m,q,back,n='ac'): r=np.array([m.at(f'{n}{q}{k}') for k in range(13)]); r=r[::-1] if back else r; t=np.linspace(0,12,40); return np.array([np.interp(t,range(13),r[:,j]) for j in(0,1)]).T
def ring(m,back=False):      # which way round: a curved arrow beside the near hand, past where his fingertips ever come
    r=hoop(m,'R',back); m.arrow(r[:max(4,round(len(r)*m.grow(.7)))])
def flip(m,back=False): r=hoop(m,'R',back,'acf'); m.arrow(r[:max(4,round(len(r)*m.grow(1.1)))])      # the way the palm turns, past his fingertips
def onto(m,n):      # from above, its head on the muscle itself, on both shoulders
    for q,x in(('L',-1),('R',1)): c=m.at(n+q); v=np.array([x*.12,-1.]); m.arrow([c+v*.125/m.z,c+v*(.035-.02*m.grow(.4))/m.z])
def outto(m):      # up his back to the back of each shoulder
    for q,x in(('L',-1),('R',1)): c=m.at('acrear'+q); v=np.array([-x*.4,1.]); m.arrow([c+v*.14/m.z,c+v*(.055-.02*m.grow(.4))/m.z])
def feet(m):      # each shoulder over its foot
    for q in 'RL': a,b=m.at('acsho'+q),m.at('acfoot'+q); m.line([a,a+(b-a)*max(.03,m.grow(.6))]); m.dot(a,.012); m.dot(b,.012)
def height(m): y=(m.at('acwriR',-1)[1]+m.at('acshoR',0)[1])/2; g=max(.03,m.grow(.6)); m.behind([.5-.38*g+.03,y],[.5+.38*g+.03,y])      # shoulder height, there for his arms to come up to
def lift(m,bad):      # shoulders going up, or down again
    for q in 'RL': c=m.at('acside'+q); g=.075*max(.2,m.grow(.4)); m.arrow([c-[0,.045],c-[0,.045+g]] if bad else [c-[0,.12],c-[0,.12-g]],AMBER if bad else WHITE)
MARKS.update(ring=ring,flip=flip,onto=onto,outto=outto,feet=feet,height=height,lift=lift); ON.update(onto='b',outto='b',feet='b')
