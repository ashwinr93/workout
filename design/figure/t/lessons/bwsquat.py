# The bodyweight squat. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
# Parts: 'set' (from the front, his feet stepped out to a shoulder's width), 'turn' (round from there to his side), 'work' (all of him, nearly side-on: stood tall 0, thighs level 1), 'side' (the same, square from the side), 'low' (his feet, close, from the bottom), 'cave' (from the front, at the bottom: knees over his toes 0, fallen in 1).
PART_WAY=.6      # how far down he waits while the arms are talked about
BEATS=[
 B([('next',.3),('name',1.3),('works',2.65)],[('work','real',0,0,.35),('work','real',0,1,2.3),('work','real',1,1,.9),('work','real',1,0,1.95),('work','real',0,0,.4)],[C(2.95,4.1,'Quads'),('point',3.,4.1,'quad',.35,-1.),C(4.15,5.5,'Glutes'),('point',4.2,5.45,'bqglute',-1.,-.25)]),
 B([('setup0',.3)],[('set','plain',0,0,.2),('set','plain',0,1,2.7),('set','plain',1,1,2.6)],[C(.35,3.2,'Feet apart','about shoulder width'),('wide',2.1,3.2),C(3.3,5.4,'Toes','turned slightly out'),('toes',3.35,5.4)]),
 B([('setup1',.4),('setup2',3.5)],[('turn','plain',0,1,1.7),('side','plain',0,0,4.6)],[C(.45,3.3,'Brace your stomach','keeps your spine steady'),('core',1.8,3.3),C(3.4,6.2,'Chest up','eyes straight ahead'),('gaze',3.6,6.2)]),
 B([('move0',.3)],[('work','plain',0,0,.3),('work','plain',0,PART_WAY,3.2),('work','plain',PART_WAY,PART_WAY,1.)],[C(.35,1.7,'Breathe in','and lower'),C(1.8,4.4,'Arms forward','they help you balance'),('reach',1.9,4.4)]),
 B([('move1',.2)],[('side','plain',PART_WAY,PART_WAY,.2),('side','plain',PART_WAY,1,1.9),('side','plain',1,1,1.9)],[C(.3,3.9,'Thighs about level','with the floor'),('thigh',2.,3.9)]),
 B([('move2',.2)],[('low','plain',1,1,1.9),('work','plain',1,1,.2),('work','plain',1,0,1.9),('work','plain',0,0,.6)],[C(.25,1.9,'Push','through your whole foot'),('press',.3,1.85),C(2.05,4.5,'Breathe out','and stand tall')]),
 B([('feel0',.3)],[('work','real',0,0,.2),('work','real',0,1,1.6),('work','real',1,1,1.5),('work','real',1,0,1.8),('work','real',0,0,.3)],[C(.9,2.4,'Front thighs'),('point',1.2,2.4,'quad',.35,-1.),C(2.5,4.3,'Glutes'),('point',2.55,4.2,'bqglute',-1.,-.25)]),
 B([('watch0',.4)],[('cave','plain',0,0,.8),('cave','plain',0,1,1.3),('cave','plain',1,1,1.2),('cave','plain',1,0,1.4),('cave','plain',0,0,1.9)],[C(.8,3.3,'Not this','knees caving in',True),('fault',.5,4.6),C(3.6,6.5,'This','knees over your toes')]),
 B([('remember',.3),('key',1.3)],[('work','plain',0,0,.9),('work','plain',0,1,2.2),('work','plain',1,1,1.2),('work','plain',1,0,1.8),('work','plain',0,0,.3)],[C(1.,2.7,'Sit back','and down'),('hips',1.,2.7),C(2.8,4.4,'Knees','follow your toes'),('over',3.,4.35)]),
]
REP=[('work','real',0,0,.2),('work','real',0,1,2.3),('work','real',1,1,.25),('work','real',1,0,1.75),('work','real',0,0,.3)]      # starts and ends stood tall, in the view the lesson ends on
REMIND=[('Arms forward','for balance',.3,2.6,'reach',.4),('Sit back','and down',.3,2.4,'hips',.4),('Push','through your whole foot',2.7,4.5,None,99),('Knees','follow your toes',.8,3.,None,99),None]
SAME={'Arms forward':'move0','Sit back':'key','Push':'move2','Knees':'key'}
def wide(m):      # on the floor in front of his toes, from the middle out to each foot
    a,b=m.at('way'),m.at('wayL'); a,b=[m.at(n)+(m.at(n)-m.at('toe'+n[3:]))*.35 for n in('way','wayL')]; c=(a+b)/2; a[1]=b[1]=c[1]; g=max(.15,m.grow()); m.arrow([c,c+(a-c)*g]); m.arrow([c,c+(b-c)*g])
def toes(m):
    for s in('','L'): a,b=m.at('toe'+s),m.at('way'+s); m.arrow([a+(b-a)*.7,a+(b-a)*(1.6+.5*m.grow())])
def core(m): c=m.reach(m.at('stomach')+[0,.02],(1,0)); m.arrow([c+[.11,0],c+[.03*(1-m.grow(.4)),0]])      # it only points, so it doesn't say to suck it in
def gaze(m): c=m.reach(m.at('eye'),(1,0),.03); m.arrow([c,c+[.05+.13*m.grow(),0]])      # from his eyes, level, straight ahead
def reach(m):      # the way his hands go, outside them, from his thighs forward and up
    q=np.array(A(m.p)['bqtip']); k=np.linspace(.12*m.last,.86*m.last,40); e=np.stack([np.interp(k,np.arange(len(q)),q[:,c]) for c in(0,1)],1); v=np.gradient(e,axis=0)*m.z; n=np.stack([-v[:,1],v[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]; e=e+n*.05/m.z; m.arrow(e[:max(6,round(40*m.grow(.9)))])
def thigh(m): a,b=m.at('hip'),m.at('knee'); y=(a[1]+b[1])/2; m.line([[a[0]-.1*m.grow(),y],[b[0]+.12*m.grow(),y]])      # level, along his thigh
def press(m):      # from under the heel and under the ball of the foot, down into the floor
    a,b=m.at('heel'),m.at('toe'); g=.05*m.grow()
    for f in(.18,.72): c=a+(b-a)*f+[0,.03]; m.arrow([c,c+[0,.015+g]])
def hips(m):      # behind his hips, back and down
    c=m.reach(m.at('bqglute'),(-1,0),.03); m.arrow([c-[.0,.03],c+np.array([-.035,.03])/m.z*m.grow()+[0,.05*m.grow()]])
def fault(m):      # where each knee belongs, over the toes, stays where it was; the knees leave it
    q=A('cave'); d=0.
    for s in('','L'):
        k,t=np.array(q['knee'+s][0]),np.array(q['toe'+s][0]); m.line([k,t]); n=m.at('knee'+s); d=min(1.,abs(n[0]-k[0])/.03); m.dot(k,.012)
        if d>.15: m.line([n,t],AMBER,.0095,d); m.dot(n,.012,AMBER,d)
def over(m):      # from each knee down to the toes under it
    for s in('','L'): k,t=m.at('knee'+s),m.at('toe'+s); m.line([k,k+(t-k)*m.grow()]); m.dot(k,.012)
MARKS.update({None:lambda m:None}); MARKS.update(wide=wide,toes=toes,core=core,gaze=gaze,reach=reach,thigh=thigh,press=press,hips=hips,fault=fault,over=over); ON.update(wide='bk',fault='bk',thigh='b')
