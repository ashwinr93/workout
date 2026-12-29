# The standing calf raise, on a step: the lesson and one steady rep. Read by lesson.py, which says what B, C, REP, REMIND, SAME and the marks' m are.
# Parts: 'work' (one rise, all of him: 0 heels below the step, LEVEL soles level, 1 as high as he goes), 'near' (the same from closer, his legs and the step), 'gas' (soles level, only the big calf muscle red), 'back' (from standing with whole feet on the step to its edge, one foot after the other), 'hand' (one hand to the wall), 'bob' (the mistake: 0 the lowest, 1 the highest of each bounce). 'out', 'into' and 'home' move the camera while he stands still.
LEVEL=.3
BOBS=[(1,0,.38),(0,1,.38),(1,0,.38),(0,1,.38),(1,0,.38),(0,1,.38),(1,0,.38)]
BEATS=[
 B([('next',.3),('name',1.3),('works',2.95)],[('work','real',0,0,.5),('work','real',0,1,1.7),('work','real',1,1,1.4),('work','real',1,0,1.9),('work','real',0,0,.4)],[C(3.7,5.4,'Calves'),('point',3.8,5.4,'czcalfL',-1.,.1)]),
 B([('kit',.35),('setup0',3.2)],[('back','plain',0,0,2.9),('back','plain',0,1,3.6),('back','plain',1,1,1.4)],[C(.4,2.9,'A step','that will not slide'),('point',1.,2.9,'czstep',-1.,.75),C(3.1,5.4,'Balls of your feet','on the edge'),C(5.5,7.7,'Heels hang free','feet hip-width apart'),('point',5.7,7.7,'czheelL',-1.,.35)]),
 B([('setup1',.9)],[('out','plain',0,1,1.),('hand','plain',0,1,1.7),('hand','plain',1,1,2.3)],[C(1.,4.8,'One hand','on a wall or a rail'),('point',2.7,4.7,'czhand',.9,-.7)]),
 B([('setup2',.9)],[('into','plain',0,1,1.),('into','plain',1,1,1.4),('gas','real',0,0,3.4),('into','plain',1,1,.5)],[C(1.,2.5,'Knees straight'),('leg',1.1,2.4),C(2.7,5.7,'Gastrocnemius','crosses the knee'),('crosses',2.9,5.7)]),
 B([('move0',1.4)],[('near','plain',LEVEL,0,1.3),('near','plain',0,1,2.2),('near','plain',1,1,1.6)],[C(1.5,4.9,'Rise high','breathing out'),('path',1.5,3.4,1)]),
 B([('move1',.1)],[('near','plain',1,0,3.2),('near','plain',0,0,2.)],[C(.2,2.5,'Lower slowly','breathing in'),('path',.3,2.6,0),C(2.7,5.,'Heels below','the edge of the step'),('under',2.9,5.)]),
 B([('feel0',1.5)],[('near','real',0,0,.4),('near','real',0,1,1.6),('near','real',1,1,1.1),('near','real',1,0,1.4),('near','real',0,0,1.),('near','plain',0,0,.4)],[C(1.8,3.1,'Squeeze','at the top'),('tight',2.,3.1),C(3.6,5.4,'Stretch','at the bottom'),('long',4.1,5.4)]),
 B([('watch0',.6)],[('near','plain',0,0,.4),('bob','plain',.1,1,.3),*(('bob','plain',a,b,s) for a,b,s in BOBS),('bob','plain',0,.1,.2),('near','plain',0,0,1.4),('near','plain',0,1,2.),('near','plain',1,1,.6)],[C(.8,3.3,'Not this','bouncing at the bottom',True),('bounce',.9,3.3),C(3.7,7.2,'This','pause, then rise slowly')]),
 B([('remember',.1),('key',1.)],[('near','plain',1,0,1.9),('near','plain',0,1,1.6),('near','plain',1,1,2.3),('near','plain',1,0,2.4),('home','plain',0,1,1.),('home','plain',1,1,.4)],[C(1.1,3.2,'Go slowly'),C(3.4,5.9,'Hold the top','for two seconds'),('held',3.6,5.8)]),
]
REP=[('near','real',0,1,1.7),('near','real',1,1,2.2),('near','real',1,0,2.7),('near','real',0,0,.8)]      # up, two whole seconds at the top, slowly down, and a moment there, so nothing bounces
REMIND=[('Hold the top','for two seconds',1.5,4.1,'held',1.8),None,('Heels below','the edge of the step',4.6,7.2,'under',5.6),None]
SAME={'Hold the top':'key','Heels below':'move1'}
def side(m,*n): return smooth([m.at(x) for x in n])
def smooth(q): q=np.array(q); t=np.linspace(0,len(q)-1,30); c=[np.polyfit(range(len(q)),q[:,j],min(3,len(q)-1)) for j in(0,1)]; return np.stack([np.polyval(k,t) for k in c],1)
def way(m,a,b): q=np.array(A(m.p)['czbackL']); return q[round(a*m.last)],q[round(b*m.last)]      # where the heel is, a little behind it, at two moments of a part
def path(m,up):      # what is left of the heel's way, up or down
    lo,hi=way(m,0,1); y=m.at('czbackL')[1]; to=hi if up else lo; x=min(lo[0],hi[0])-.012; a,b=np.array([x,y]),np.array([x,to[1]]); n=abs(b[1]-a[1]); n>.05 and m.arrow([a,b],a=min(1.,(n-.05)/.03))
def under(m): lo,_=way(m,0,1); y=m.at('czedgeL')[1]-.03; a=np.array([lo[0]-.012,y]); b=np.array([a[0],lo[1]]); m.line([a-[.03,0],a+[.03,0]],a=.8); m.arrow([a,a+(b-a)*max(.35,m.grow(.6))])      # from the height of the step's top down to the heel
def leg(m): a,b=m.at('czSL'),m.at('czTL'); m.line([a,a+(b-a)*max(.05,m.grow(.7))]); m.dot(a,.011); m.grow(.7)==1 and m.dot(b,.011)      # straight, from the thigh to the heel, beside the leg
def crosses(m): e=side(m,'czAL','czBL','czCL','czDL'); n=max(2,round(len(e)*m.grow(.8))); m.line(e[:n]); m.dot(e[0],.011); n==len(e) and m.dot(e[-1],.011)      # from the thigh, past the knee, down the calf
def tight(m):      # beside the calf: pushed together
    e=side(m,'czBL','czCL','czDL'); k=len(e)//2; g=round(3*(1-m.grow(.5))); m.arrow(e[:k-2-g]); m.arrow(e[:k+2+g:-1])
def long(m): e=side(m,'czBL','czCL','czDL'); m.arrow(e); m.P.head(e[0],(e[0]-e[2])*m.z,WHITE,.026,m.a)      # and pulled long
def bounce(m): q=np.array(A('bob')['czbackL']); x=q[:,0].min()-.012; a,b=np.array([x,q[0][1]]),np.array([x,q[-1][1]]); m.arrow([a,b],AMBER,.0095); m.P.head(a,(a-b)*m.z,AMBER,.026,m.a)
def held(m):      # a ring that closes in the two seconds he stays up
    c=np.array([.27,.42]); r=.052; p=lambda g:c+np.array([np.sin(g),-np.cos(g)])*r/m.z; m.line([p(g) for g in np.linspace(0,2*np.pi,60)],a=.28); k=min(1.,m.x/2.); k>.01 and m.line([p(g) for g in np.linspace(0,2*np.pi*k,60)],w=.0125)
MARKS.update({None:lambda m:None,'path':path,'under':under,'leg':leg,'crosses':crosses,'tight':tight,'long':long,'bounce':bounce,'held':held})
