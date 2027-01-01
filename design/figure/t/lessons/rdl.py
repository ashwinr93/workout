# The dumbbell Romanian deadlift. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
# Parts: 'work' (from behind and to the side, muscles in red) and 'rep' (from the side) go from stood tall (0) to as low as he goes (1); 'on' and 'front' are him stood with the dumbbells; 'belly' and 'brace' his stomach, and his shoulders from hanging (0) to drawn back (1); 'stray' the dumbbells drifting from his legs, part of the way down (STOP); 'fault' his back rounding at the bottom (1).
W,STOP=.5,.68      # how far down he is when his hips reach the wall; where the weights stray (romanian.py's RN_STRAY)
BEATS=[
 B([('next',.3),('name',1.3),('works',3.1)],[('work','real',0,0,.54),('work','real',0,1,2.39),('work','real',1,1,.33),('work','real',1,0,2.07),('work','real',0,0,.54)],[C(3.40,4.62,'Hamstrings'),('tip',3.50,4.62,'rnham',-1.,.25),C(4.67,5.67,'Glutes'),('tip',4.72,5.67,'rnglu',-1.,-.25)]),
 B([('kit',.35),('setup0',2.1)],[('on','plain',0,0,2.05),('front','plain',0,0,2.1),('brace','plain',0,0,2.75)],[C(.35,1.95,'Dumbbells','one in each hand'),C(2.1,4.1,'Feet','hip-width apart'),('legs',2.2,4.1),C(4.2,6.7,'Weights','against your thighs'),('tip',4.4,6.7,'rndb',1.,-.2,.03,.105)]),
 B([('setup1',.4)],[('belly','plain',0,0,1.7),('brace','plain',0,0,.1),('brace','plain',0,1,1.5),('brace','plain',1,1,2.6)],[C(.45,1.65,'Brace','your stomach'),('ring',.5,1.65,'rnbelly',.055),C(1.75,3.5,'Shoulders','back and down'),('roll',1.8,3.4),C(3.6,5.8,'Back','straight'),('dowel',3.6,5.8)]),
 B([('move0',.5)],[('rep','plain',0,0,.4),('rep','plain',0,W,2.8),('rep','plain',W,W,1.2)],[C(.5,4.25,'Hips back','as if to tap a wall'),('wall',.5,4.25)]),
 B([('move1',.2)],[('rep','plain',W,STOP,2.2),('rep','plain',STOP,STOP,.25),('stray','plain',0,1,1.2),('stray','plain',1,1,1.6),('stray','plain',1,0,.8)],[C(.4,2.45,'Weights close','to your legs'),('slide',.4,2.45),C(2.75,5.4,'Further away','strains your lower back',True),('stray',2.5,5.95)]),
 B([('move2',.2)],[('rep','plain',STOP,1,1.9),('rep','plain',1,1,1.9),('rep','plain',1,0,1.6)],[C(.3,3.8,'Lower','to about mid-shin'),('level',.3,3.8)]),
 B([('move3',.1)],[('rep','plain',0,1,3.),('rep','plain',1,1,2.3)],[C(.5,2.9,'Eyes','follow the floor'),('gaze',.6,2.9),C(3.,5.2,'Head','in line with your back'),('stick',3.05,5.2,'tail','crown')]),
 B([('move4',.2)],[('rep','plain',1,1,.25),('rep','plain',1,0,3.1),('rep','plain',0,0,1.65)],[C(.3,2.1,'Breathe out','squeeze your glutes'),('tip',.4,2.1,'rnglu',-1.,-.3),C(2.2,4.7,'Hips forward','stand tall'),('push',2.25,4.4)]),
 B([('feel0',.3),('feel1',6.1)],[('work','real',0,0,.4),('work','real',0,1,3.),('work','real',1,1,2.6),('work','real',1,0,2.1),('work','real',0,0,.5)],[C(.4,5.75,'Hamstrings','stretch as you lower'),('stretch',.4,5.75,'ham','longer'),C(6.,8.5,'Glutes','squeeze as you stand'),('tip',6.2,8.5,'rnglu',-1.,-.25)]),
 B([('watch0',2.)],[('rep','plain',0,1,1.9),('fault','plain',0,0,.35),('fault','bone',0,0,.6),('fault','bone',0,1,1.5),('fault','bone',1,1,1.25),('fault','bone',1,0,1.3),('fault','bone',0,0,2.)],[('fault',2.3,8.8),C(3.2,5.7,'Not this','back rounded',True),C(6.7,8.8,'This','back flat')]),
 B([('remember',.2),('key',1.1)],[('rep','plain',1,1,3.3),('work','real',1,0,2.),('work','real',0,0,.5)],[C(1.1,3.25,'Hinge at the hips','with soft knees'),('ring',1.1,3.25,'rnhip'),('ring',2.1,3.25,'knee')]),
]
REP=[('work','real',0,0,1.3),('work','real',0,1,2.6),('work','real',1,1,.4),('work','real',1,0,1.6),('work','real',0,0,.2)]      # starts and ends standing, so it joins the lesson and itself
# A reminder comes up while he stands, before the rep, because at the bottom you should be looking at the floor; its line stays until that part of the rep is done. Squeezing is for the way up, so that one waits for the bottom.
REMIND=[('Hips back','as if to tap a wall',0,4.7,'wall',0),('Weights close','to your legs',0,4.4,'slide',.3),('Back flat',None,0,5.7,'stick',0),('Squeeze','your glutes to stand',3.5,6.,'push',4.3),None]
SAME={'Hips back':'move0','Weights close':'move1','Back flat':'watch0','Squeeze':'move4'}
def ring(m,n,r=.04): c=m.at(n); m.line([c+np.array([np.cos(g),np.sin(g)])*r*(1.35-.35*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)])
def tip(m,n,x,y,gap=.02,size=.15): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); c=m.reach(c,(x,y),gap); m.arrow([c+v*size/m.z,c+v*size*.35*(1-m.grow(.4))/m.z])      # an arrow whose point comes up to a place, from (x right, y down)
@functools.lru_cache(None)
def back_edge(p,u):      # where his hips are furthest back, in the picture
    m=body(p,at(p,u)); w,h=m.size; return m.crop((0,round(h*.3),w,round(h*.66))).point(lambda v:255*(v>128)).getbbox()[0]/w-.007
def wall(m): x=back_edge(m.p,1. if m.p=='work' else W); m.line([(x,.30),(x,.93)])      # upright; his hips just reach it
def under(m): return np.where(np.asarray(mask(m.p,m.i).getchannel('G')).max(1)>128)[0].max()/m.P.h+.03      # just below the weights
def legs(m):      # each foot straight under its hip
    for s in('','L'): a,b=m.at('rnhip'+s),m.at('rnank'+s); m.line([a,a+(b-a)*max(.1,m.grow(.5))]); m.dot(a,.012); m.dot(b,.012)
def roll(m):      # behind his shoulder, clear of him: back, then down
    c=m.reach(m.at('shoulder'),(-1,0),.02)+np.array([-.035,.045])/m.z; q=[c+np.array([np.cos(r)*.075,-np.sin(r)*.10])/m.z for r in np.radians(np.linspace(75,205,24))]; m.arrow(q[:max(4,round(24*m.grow(.9)))])
def slide(m):      # down, in front of the dumbbells and as long all the way
    c=m.reach(m.at('rndb'),(1,0),.04); k=.15; u=m.i/m.last; m.arrow([c-[0,k/2],c+[0,-k/2+k*max(.35,m.grow())]],a=min(1.,(1-u)/.06) if m.p=='work' else 1.)
def push(m): c=m.reach(m.at('rnglu'),(-1,0),.03); m.arrow([c-np.array([.15,0])/m.z,c-np.array([.07*(1-m.grow()),0])/m.z])
def level(m): c=(m.at('knee')+m.at('ankle'))/2; m.behind(c+np.array([-.17,0])/m.z,c+np.array([.27,0])/m.z)      # half way down his shins, for the weights to reach
def gaze(m): e,g=m.at('eye'),m.at('gaze'); g=e+(g-e)*min(1.,(.895-e[0])/max(1e-3,g[0]-e[0])); m.arrow([e+(g-e)*.12,g],w=.007,size=.024)      # to the floor, or as far as the picture goes
def stray(m):      # the gap to his legs turns amber as the dumbbells leave them
    if m.p!='stray': return
    o,c=m.at('rndb',0),m.at('rndb'); d=c[0]-o[0]; y=under(m)
    if d>.03: m.line([[o[0],y-.012],[o[0],y+.036]],AMBER,a=min(1,d/.06)); m.arrow([[o[0]+.004,y+.012],[c[0],y+.012]],AMBER,a=min(1,d/.06))
def fault(m):      # the stick stays where his flat back was; his back curves away from it
    u=m.i/m.last if m.p=='fault' else 0.; back=lambda i,bend:traced('fault','tail','neck',1,.013,-.04,1.02,bend,True)[i]; m.line(back(0,0),w=Z-.002*u,a=1-.4*u); g=min(1,u*1.6)
    if u>.04: m.line(back(m.i,1),tuple(round(a+(b-a)*g) for a,b in zip(WHITE,AMBER)),.0095,min(1,u*2.5))
def dowel(m):      # upright behind him, touching his shoulder blades and his seat
    a,b=m.reach(m.at('shoulder'),(-1,0),.014),m.reach(m.at('rnglu'),(-1,0),.014); x=min(a[0],b[0]); m.line([np.array([x,a[1]])-np.array([0,.05])/m.z,np.array([x,b[1]])+np.array([0,.04])/m.z])
MARKS.update(dowel=dowel,ring=ring,tip=tip,wall=wall,legs=legs,roll=roll,slide=slide,push=push,level=level,gaze=gaze,stray=stray,fault=fault); ON.update(legs='bk',ring='bk')
