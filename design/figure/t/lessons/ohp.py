# The barbell overhead press. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work' part goes from his upper chest (0) to overhead (1).
# Parts: 'work' (the rep, all of him, from behind and his side), 'hooks' (the empty hooks sliding up to his upper chest), 'grip' (hands to the bar, from in front; seen only once they rest on it, since on the way his elbows flare), 'palm' (one hand, close), 'in' (stepping in under the bar, knees bending), 'off' (up out of the hooks and a step back), 'feet' (set, from in front), 'waist' (his stomach, from in front), 'ribs' (his lower back hollow, then his ribs down), 'rest' (the bar on his chest, close), 'head' (his head going back as the bar passes, close), 'top' (his arms overhead, from in front), 'side' (the rep, straight from the side), 'drift' (the same view: the bar going forward), 'low' (the rep, closer, for the red), 'tall' (his glutes squeezed), 'under' (the bar on his chest as he steps in, close), 'ears' (his arms overhead, from behind), 'front' (the start of the rep from in front, for the red).
BEATS=[
 B([('next',.3),('name',1.3),('works',3.)],[('work','real',0,0,.3),('work','real',0,1,1.6),('work','real',1,1,.2),('work','real',1,0,1.8),('work','real',0,0,2.)],[C(4.,4.75,'Delts','your shoulders'),('land',4.,4.75,'delt'),C(4.8,5.8,'Triceps','backs of your arms'),('land',4.8,5.8,'tri')]),
 B([('kit',.15)],[('in','plain',0,0,2.6)],[C(.2,1.35,'A barbell','with plates'),('here',.3,1.35,'plate'),C(1.4,2.5,'A rack','to hold the bar'),('here',1.4,2.5,'post')]),
 B([('setup0',.15)],[('hooks','plain',0,0,.3),('hooks','plain',0,1,1.6),('hooks','plain',1,1,1.4)],[C(.2,3.2,'Hooks','at upper-chest height'),('height',1.3,3.2)]),
 B([('setup1',.15)],[('grip','plain',.55,.55,.4),('grip','plain',.55,1,1.1),('grip','plain',1,1,.65),('palm','plain',0,0,.4),('palm','plain',0,1,.9),('palm','plain',1,1,.5)],[C(.2,2.1,'Grip','just past shoulders'),('hands',.9,2.1),C(2.2,3.85,'Palms','facing forward')]),
 B([('setup2',.1)],[('in','plain',0,1,1.5),('under','plain',0,0,1.45),('off','plain',0,.3,.9),('off','plain',.3,1,2.1),('off','plain',1,1,.2)],[C(.15,1.45,'Step in','knees a little bent'),('knee',.7,1.45),C(1.55,2.95,'Bar','on your upper chest'),('chest',1.9,2.95),C(3.,3.9,'Stand up'),('up',3.,3.9),C(3.95,6.1,'Step back'),('back',4.,6.)]),
 B([('setup3',.1)],[('feet','plain',0,0,.1),('feet','plain',0,1,1.6),('feet','plain',1,1,.7)],[C(.2,2.3,'Feet','shoulder-width apart'),('wide',.9,2.3)]),
 B([('setup4',.15)],[('waist','plain',0,0,1.6),('ribs','plain',0,0,.2),('ribs','plain',0,1,1.3),('ribs','plain',1,1,1.4)],[C(.2,1.55,'Brace','your stomach'),('brace',.25,1.55),C(1.7,4.4,'Ribs down','protects your back'),('ribs',1.8,4.2)]),
 B([('move0',.1)],[('rest','plain',0,0,3.1)],[C(.2,3.,'Breathe in','bar on upper chest'),('chest',.4,3.)]),
 B([('move1',.1)],[('work','plain',0,0,.1),('work','plain',0,1,1.8),('head','plain',0,0,.15),('head','plain',0,.68,1.4),('head','plain',.68,.68,.65)],[C(.2,1.8,'Breathe out','and press up'),('up',.3,1.8),C(1.95,4.05,'Head back','out of the way'),('backed',2.1,3.9)]),
 B([('move2',.1)],[('top','plain',0,1,1.3),('top','plain',1,1,.5),('ears','plain',0,0,1.8)],[C(.2,1.75,'Arms straight'),('arms',.9,1.75),C(1.85,3.5,'Biceps','by your ears'),('ears',1.9,3.5)]),
 B([('move3',.1)],[('work','plain',1,1,.1),('work','plain',1,0,2.5),('work','plain',0,0,.4)],[C(.2,2.9,'Breathe in','and lower slowly'),('down',.3,2.7)]),
 B([('move4',.1)],[('side','plain',0,1,1.8),('side','plain',1,1,.2),('side','plain',1,0,2.),('side','plain',0,0,.1)],[C(.2,4.,'Knees still','only your arms move'),('still',.3,4.)]),
 B([('rep',.1)],[('off','plain',1,1,.2),('off','plain',1,0,3.6),('off','plain',0,0,.4)],[C(.2,2.5,'When you finish','walk forward'),('ahead',.3,2.4),C(2.7,4.1,'Set the bar','in the hooks'),('down',2.8,4.1)]),
 B([('feel0',.1)],[('front','real',0,0,.4),('front','real',0,1,1.3),('front','real',1,1,.2),('low','real',1,1,.3),('low','real',1,.86,1.5)],[C(.15,1.9,'Shoulders','front and sides'),('land',.3,1.8,'deltF'),C(2.,3.6,'And here','backs of your arms'),('land',2.05,3.5,'tri')]),
 B([('watch0',.1)],[('drift','plain',0,0,.3),('drift','plain',0,1,1.3),('drift','plain',1,1,.9),('drift','plain',1,0,.8),('side','plain',0,1,2.),('side','plain',1,1,.7)],[('path',.15,5.9),C(.5,2.45,'Not this','bar drifting forward',True),C(3.05,4.5,'This','straight up'),C(4.55,5.9,'Head through','under the bar')]),
 B([('remember',.1),('key',1.)],[('tall','real',0,0,.6),('tall','real',0,1,1.3),('tall','real',1,1,1.6),('work','real',0,0,.4)],[C(1.,2.1,'Squeeze','your glutes'),('glute',1.,2.1),C(2.2,3.5,'Stay tall',"don't lean back"),('tall',2.2,3.45)]),
]
REP=[('work','real',0,0,.4),('work','real',0,1,1.9),('work','real',1,1,.4),('work','real',1,0,2.7),('work','real',0,0,.3)]      # up, still for a moment, slowly down; starts and ends at his chest, so it joins the lesson and itself
REMIND=[('Squeeze','your glutes',.2,2.3,'glute',.3),('Breathe out','and press up',.2,2.4,'up',.4),('Knees still','only arms move',.2,5.2,'still',.4),('Lower slowly','breathing in',2.7,5.4,'down',2.8),None]
SAME={'Squeeze':'key','Breathe out':'move1','Knees still':'move4','Lower slowly':'move3'}
SPOT={'deltF':('deltR',(-1.,.6)),'delt':('deltR',(.15,-1.)),'tri':('triR',(-1.,.7)),'plate':('plateR',(-.55,1.)),'post':('lowR',(-1.,.2))}
def tip(m,n,x,y,size=.10,gap=.012,**k): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*(gap+size)/m.z,c+v*(gap+size*.35*(1-m.grow(.4)))/m.z],**k)      # an arrow whose point is on a place, coming from (x right, y down)
def land(m,n):      # close up, where his red is big, the arrow stops at the edge of him
    q,v=SPOT[n]
    if m.p not in('front','low'): return tip(m,q,*v)
    v=(.45,1.) if m.p=='low' else v; c,k=edge(m,q,v,.014); m.arrow([c+k*.10,c+k*.035*(1-m.grow(.4))])
def here(m,n): q,v=SPOT[n]; tip(m,q,*v,gap=.09 if n=='plate' else .02)
def edge(m,n,way,off=.03,far=.35,who='R'):      # the outside of him alone, coming in to a place from way (x right, y down)
    T=np.asarray(mask(m.p,m.i).getchannel(who))>128; h,w_=T.shape; v=np.array(way,float); v/=np.linalg.norm(v); c=m.at(n)
    for d in np.arange(0,far,.003):
        x,y=(c+v*d/m.z)*[w_,h]
        if not(0<=x<w_ and 0<=y<h) or not T[int(y),int(x)]: return c+v*(d+off)/m.z,v/m.z
    return c+v*off/m.z,v/m.z
def circle(m,c,r,w=.0085): m.line([c+np.array([np.cos(g),np.sin(g)])*r*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,50)],w=w)
def height(m): a,b=m.at('chestF'),m.at('hookR'); y=(a[1]+b[1])/2; x=a[0]+.02; m.line([[x,y],[x+(b[0]-x-.02)*max(.1,m.grow()),y]])      # from his upper chest across to the hooks
def hands(m):      # from the outside of each shoulder up to the bar and past it: his hands are just outside
    for s in'RL': a=m.at('edge'+s); b=m.at('fist'+s); y=(a[1]+b[1])/2; m.line([[a[0],y-.10],[a[0],y-.10+.20*max(.2,m.grow())]])
def knee(m): c,_=edge(m,'kneeFR',(1,.1)); m.arrow([c+np.array([-.022,0])/m.z,c+np.array([.004+.022*m.grow(),0])/m.z])      # the way they bend
def chest(m): c=m.at('bar'); circle(m,c,.06)      # where the bar lies
def shift(m,d):      # the way the bar goes: under the near plate, or beside the far one while the rack stands under the near one
    c=m.at('plateL')-[.13,0] if m.p=='off' else m.at('plateR')+[0,.19]; k=np.array([0,.11*(.6+.4*m.grow())])/2*d; m.arrow([c-k,c+k])
def up(m): shift(m,-1)
def down(m): shift(m,1)
def back(m): c,_=edge(m,'footB',(-1,0),.03); m.arrow([c,c-[.05+.06*m.grow(),0]])      # behind his rear heel
def ahead(m): c,_=edge(m,'footB',(-1,0),.03); m.arrow([c-[.12,0],c-[.07-.06*m.grow(),0]])      # behind his rear heel, the way he walks: the rack's foot is in front of him
def wide(m):      # each foot under its shoulder
    for s in'RL': a,b=m.at('sho'+s),m.at('ank'+s); m.line([a,a+(b-a)*max(.2,m.grow())]); m.dot(a,.012)
def brace(m):      # round his middle, like a belt
    c=m.at('waist'); l,k=edge(m,'waist',(-1,0),-.012)[0][0],edge(m,'waist',(1,0),-.012)[0][0]; x=(l+k)/2; h=(k-l)/2*max(.3,m.grow()); m.line([[x+h*t,c[1]+.016*(1-t*t)] for t in np.linspace(-1,1,16)],w=.013)
def ribs(m): c,_=edge(m,'ribF',(1,0),.04); y=max(c[1]-.04,m.at('hubR')[1]+.20); m.arrow([[c[0],y],[c[0],y+.05+.05*m.grow()]])      # in front of his ribs, down
def backed(m): c,_=edge(m,'crown',(0,-1),.05); m.arrow([c+[.08,0],c+[.03-.07*m.grow(),0]])      # over his head, the way it goes
def arms(m):
    for s in'RL': a,b=m.at('sho'+s),m.at('wri'+s); m.line([a,a+(b-a)*max(.1,m.grow())],w=.011)
def ears(m): circle(m,(m.at('bicR')+m.at('earR'))/2,.075)      # his ear and the arm beside it
def still(m): circle(m,m.at('kneeR') if m.p=='work' else (m.at('kneeR')+m.at('kneeL'))/2,.05)      # both knees, from the side; in the loop the near one
def path(m):      # the line the bar should keep to, and where the bar is
    a,b=m.at('line0R'),m.at('line1R'); m.behind(a,b); c=m.at('hubR'); g=0.
    if m.p=='drift': g=min(1.,max(0.,(abs(c[0]-a[0])-.012)/.03))
    m.dot(c,.014,tuple(round(p+(q-p)*g) for p,q in zip(WHITE,AMBER)))
    if g>.9: m.line([[a[0],c[1]],c],AMBER)
def glute(m): c,v=edge(m,'glute',(-1,.25)); m.arrow([c-np.array([.10,-.03])/m.z,c-np.array([.10,-.03])*(1-m.grow(.4))*.7/m.z])
def tall(m): a,b=m.at('ankM'),m.at('shoM'); a[0]=b[0]=(a[0]+b[0])/2; m.line([a,a+(b-a)*max(.1,m.grow(.4))],w=.011); m.dot(a,.012); m.dot(b,.012)      # ankles to shoulders, one upright line
MARKS.update({None:lambda m:None}); MARKS.update(land=land,here=here,height=height,hands=hands,knee=knee,chest=chest,up=up,down=down,back=back,ahead=ahead,wide=wide,brace=brace,ribs=ribs,backed=backed,arms=arms,ears=ears,still=still,path=path,glute=glute,tall=tall)
ON.update(land='bk',here='bk',height='k',hands='bk',chest='bk',wide='bk',brace='b',arms='bk',ears='b',still='b',path='bk',tall='b')
