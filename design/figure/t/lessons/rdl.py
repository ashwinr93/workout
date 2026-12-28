# The dumbbell Romanian deadlift. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
def st(k): return(40-k)/39      # a step of the rep (40 standing, 1 at the bottom) as a share of the 'rep' part
W,D=st(22),st(12)      # where his hips reach the wall; where the weights stray
BEATS=[
 B([('next',.4),('name',1.4),('sets',3.35),('target',4.5),('rest',6.2)],[('rep','plain',0,0,1.2),('rep','plain',0,1,2.7),('rep','plain',1,1,.5),('rep','plain',1,0,2.),('rep','plain',0,0,.9),('behind','plain',0,1,1.)]),
 B([('works',.35)],[('work','real',0,0,1.),('work','real',0,1,2.2),('work','real',1,1,.4),('work','real',1,0,1.6),('work','real',0,0,.3)],[C(1.,2.9,'Hamstrings'),('beside',1.,2.9,'ham'),C(2.9,5.3,'Glutes'),('beside',2.9,5.3,'glu')]),
 B([('kit',.35),('setup0',2.1)],[('turn','plain',0,0,6.9)],[C(.35,1.95,'Dumbbells','one in each hand'),C(2.1,4.1,'Feet','hip-width apart'),('legs',2.1,4.1),C(4.2,6.7,'Weights','on your thighs')]),
 B([('setup1',.4)],[('turn','plain',0,0,1.65),('brace','plain',0,0,.1),('brace','plain',0,1,1.6),('brace','plain',1,1,2.55)],[C(.5,1.65,'Brace','your stomach'),('spot',.5,1.65,'belly'),C(1.75,3.5,'Shoulders','back and down'),('roll',1.75,3.3),C(3.6,5.8,'Back','straight'),('stick',3.6,5.8)]),
 B([('move0',.5)],[('rep','plain',0,0,.4),('rep','plain',0,W,2.8),('rep','plain',W,W,1.2)],[C(.5,4.25,'Hips back','as if to tap a wall'),('wall',.5,4.25)]),
 B([('move1',.2)],[('rep','plain',W,D,2.2),('rep','plain',D,D,.25),('stray','plain',0,1,1.2),('stray','plain',1,1,1.6),('stray','plain',1,0,.8)],[C(.4,2.45,'Weights close','to your legs'),('drop',.4,2.45),C(2.75,5.4,'Not this','weights too far forward',True),('stray',2.45,5.95)]),
 B([('move2',.2)],[('rep','plain',D,1,1.9),('rep','plain',1,1,1.9),('rep','plain',1,0,1.6)],[C(.3,3.9,'Down','until your hamstrings stop you'),('level',.3,3.9)]),
 B([('move3',.1)],[('rep','plain',0,1,3.),('rep','plain',1,1,2.3)],[C(.7,2.8,'Eyes','follow the floor'),('gaze',.7,2.8),C(3.,5.2,'Head','in line with your back'),('stick',3.,5.2,'tail','crown')]),
 B([('move4',.2)],[('rep','plain',1,1,.6),('rep','plain',1,0,3.1),('rep','plain',0,0,.8),('behind','plain',0,1,.9)],[C(.6,2.2,'Squeeze','your glutes'),('beside',.6,2.2,'glu'),C(2.2,4.3,'Hips forward'),('push',2.2,3.7)]),
 B([('feel0',.3),('feel1',6.1)],[('work','real',0,0,.4),('work','real',0,1,3.),('work','real',1,1,2.6),('work','real',1,0,2.1),('work','real',0,0,.5)],[C(.4,5.75,'Hamstrings','working as they lengthen'),('stretch',.4,5.75,'ham','longer'),C(6.,8.5,'Glutes','working as they shorten'),('stretch',6.,8.5,'glu','shorter')]),
 B([('watch0',2.)],[('rep','plain',0,1,1.5),('zoom','bone',0,1,.9),('fault','bone',0,0,.5),('fault','bone',0,1,1.6),('fault','bone',1,1,.7),('fault','bone',1,0,1.3),('fault','bone',0,0,1.7),('zoom','bone',1,0,.7)],[('fault',2.4,8.1),C(3.4,5.7,'Not this','back rounded',True),C(6.4,8.1,'This','back flat')]),
 B([('remember',.2),('key',1.1)],[('rep','plain',1,1,3.2),('rep','plain',1,0,1.7),('behind','plain',0,1,.9)],[C(1.1,3.2,'Hinge at the hips','with soft knees'),('spot',1.1,3.2,'hip'),('spot',2.,3.2,'knee')]),
]
REP=[('work','real',0,0,1.3),('work','real',0,1,2.6),('work','real',1,1,.4),('work','real',1,0,1.6),('work','real',0,0,.2)]      # starts and ends standing, so it joins the lesson and itself
# A reminder comes up while he stands, before the rep, because at the bottom you should be looking at the floor; its line stays until that part of the rep is done. Squeezing is for the way up, so that one waits for the bottom.
REMIND=[('Hips back','as if to tap a wall',0,4.7,'wall',0),('Weights close','to your legs',0,5.7,'drop',0),('back flat',None,0,5.7,'stick',0),('Squeeze','your glutes to stand',3.5,6.,'push',4.3),None]
SAME={'Hips back':'move0','Weights close':'move1','back flat':'watch0','Squeeze':'move4'}
@functools.lru_cache(None)
def back_edge():      # in the loop's view: upright, just touching his hips where they are furthest back
    m=body('work',len(files('work'))-1); w,h=m.size; return m.crop((0,round(h*.35),w,round(h*.62))).point(lambda v:255*(v>128)).getbbox()[0]/w-.006
def wall(m): x=back_edge() if m.p=='work' else None; m.line([(x,.34),(x,.93)] if x else [m.at('wallT')-[.012,0],m.at('wallB')-[.012,0]])      # his hips just reach it
def drop(m): m.behind(m.at('weight'),m.at('pathB'))      # where the weights should travel
def under(m): return np.where(np.asarray(mask(m.p,m.i).getchannel('G')).max(1)>128)[0].max()/m.P.h+.03      # just below the weights
def legs(m):      # hips over feet, from just under the weights down
    y=under(m)
    for h,f in(('hip','ankle'),('hipL','ankleL')): h,f=m.at(h),m.at(f); m.line([h+(f-h)*(y-h[1])/(f[1]-h[1]),f])
def roll(m): c=m.at('shoulder'); m.arrow([c+np.array([np.cos(r)*.085,-np.sin(r)*.085])/m.z for r in np.radians(np.linspace(35,35+165*max(.05,m.grow()),24))])
def push(m): c=m.at('glute'); m.arrow([c+np.array([-.20,0])/m.z,c+np.array([-.20+.125*(.45+.55*m.grow()),0])/m.z])
def level(m): c=(m.at('knee')+m.at('ankle'))/2; m.behind(c+np.array([-.17,0])/m.z,c+np.array([.25,0])/m.z)      # half way down his shins, for the weights to reach
def gaze(m): e,g=m.at('eye'),m.at('gaze'); g=e+(g-e)*min(1.,(.905-e[0])/(g[0]-e[0])); m.arrow([e+(g-e)*.12,g],w=.0065,a=.9,size=.022)      # to the floor, or as far as the picture goes
def stray(m):      # the right path stays where it was; the gap to the weights turns amber as they leave it
    if m.p!='stray': return
    o,f,c=m.at('weight',0),m.at('pathB',0),m.at('weight'); d=abs(c[0]-o[0]); y=under(m); m.behind([o[0],y],f)
    if d>.03: y+=.012; m.arrow([[o[0]+.012,y],[c[0],y]],AMBER,a=min(1,d/.06),size=.022)
def fault(m):      # the stick stays where his flat back was; his back curves away from it
    u=m.i/m.last if m.p=='fault' else 0.; back=lambda i,bend:traced('fault','tail','neck',1,.013,-.04,1.02,bend,True)[i]; m.line(back(0,0),w=Z-.002*u,a=1-.4*u); g=min(1,u*1.6)
    if u>.04: m.line(back(m.i,1),tuple(round(a+(b-a)*g) for a,b in zip(WHITE,AMBER)),.0095,min(1,u*2.5))
MARKS.update(wall=wall,drop=drop,legs=legs,roll=roll,push=push,level=level,gaze=gaze,stray=stray,fault=fault); ON.update(legs='b',roll='b')
