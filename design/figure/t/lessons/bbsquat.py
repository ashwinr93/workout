# The barbell back squat. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
# Parts: 'work' (all of him and the rack, from behind and the side: stood 0, thighs level 1), 'fault' (the same view, from the bottom: his hips up first 1), 'hooks' and 'arms' (the rack's hooks, then its safety arms, sliding up to their places), 'load' (from in front: plates on, then collars), 'grip' and 'blades' (from behind: hands to the bar; shoulder blades squeezed), 'duck' (under the bar), 'off' (up out of the hooks, two steps back; backwards, it is how he puts it back), 'feet' (close, from in front: stepped out to where they stay), 'front' (the rep, from in front).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.75)],[('work','real',0,0,.3),('work','real',0,1,2.2),('work','real',1,1,.5),('work','real',1,0,2.),('work','real',0,0,.3)],[C(3.45,4.25,'Quads'),('point',3.45,4.25,'bqquad',.5,-1.),C(4.3,5.2,'Glutes'),('point',4.3,5.2,'bqglute',-1.,-.25)]),
 B([('kit',.2)],[('load','plain',1,1,2.4)],[C(.3,2.3,'A barbell','with plates, on a rack')]),
 B([('setup0',.15)],[('hooks','plain',0,0,.3),('hooks','plain',0,1,1.9),('hooks','plain',1,1,3.2)],[C(.25,2.9,'Hooks','just below shoulders'),('below',1.9,2.9),C(3.,5.2,'So you lift off','by standing up'),('below',3.,5.2)]),
 B([('setup1',.15)],[('arms','plain',0,0,.3),('arms','plain',0,1,2.),('arms','plain',1,1,3.)],[C(.25,2.7,'Safety arms','just below the bar'),('gap',2.2,5.1),C(2.8,5.1,'They catch it','if you get stuck')]),
 B([('setup2',.15)],[('load','plain',0,0,.2),('load','plain',0,1,3.4),('load','plain',1,1,1.25)],[C(.25,2.2,'Load both sides','evenly'),('sides',.3,1.8),C(2.3,4.7,'Then collars','to hold the plates'),('collars',3.4,4.7)]),
 B([('setup3',.15)],[('grip','plain',.2,.2,.1),('grip','plain',.2,1,1.7),('grip','plain',1,1,.65)],[C(.2,2.35,'Hands','just wider than shoulders'),('hands',1.5,2.35)]),
 B([('setup4',.15)],[('blades','plain',0,0,.3),('blades','plain',0,1,1.4),('blades','plain',1,1,2.55)],[C(.25,2.,'Squeeze','your shoulder blades'),('squeeze',.3,2.),C(2.1,4.1,'A firm shelf','for the bar'),('shelf',2.3,4.1)]),
 B([('setup5',.1)],[('duck','plain',0,1,2.55),('off','plain',0,1,3.1),('off','plain',1,1,.15)],[C(.2,1.4,'Duck under'),C(1.5,2.7,'Bar on the shelf','not on your neck'),C(2.8,3.7,'Stand up'),C(3.8,5.7,'Small steps back')]),
 B([('setup6',.15)],[('feet','plain',0,0,.1),('feet','plain',0,1,1.9),('feet','plain',1,1,1.6)],[C(.2,1.9,'Feet','shoulder-width apart'),C(2.,3.5,'Toes','turned slightly out'),('toes',2.05,3.5)]),
 B([('move0',.15)],[('work','plain',0,0,.9),('work','plain',0,1,2.2),('work','plain',1,1,.1)],[C(.2,1.4,'Breathe in, brace'),C(1.5,3.1,'Hips back','and down'),('hips',1.5,2.9)]),
 B([('move1',.1)],[('work','plain',1,1,.1),('work','plain',1,0,1.9),('work','plain',0,0,.4),('work','plain',0,1,2.9),('work','plain',1,1,.2)],[C(.2,2.4,'Eyes ahead','or slightly up'),('gaze',.3,2.4),C(2.5,5.4,'Head in line','with your back'),('neck',2.6,5.4)]),
 B([('move2',.1)],[('work','plain',1,1,4.9)],[C(.2,2.3,'Thighs level','with the floor'),('thigh',.3,4.8),C(2.4,4.8,'Any deeper','works your glutes more')]),
 B([('move3',.1)],[('work','plain',1,1,.3),('work','plain',1,0,2.3),('work','plain',0,0,.4)],[C(.2,2.9,'Push','through your whole foot'),('press',.25,2.2)]),
 B([('rep',.1)],[('off','plain',1,1,.2),('off','plain',1,0,3.5),('off','plain',0,0,.3)],[C(.2,2.2,'When you finish','walk forward'),C(2.3,3.9,'Set the bar','in the hooks')]),
 B([('feel0',.15),('feel1',2.4)],[('work','real',0,0,.1),('work','real',0,1,1.6),('work','real',1,1,.6),('front','plain',1,1,.2),('front','plain',1,0,1.9),('front','plain',0,0,.4)],[C(.2,1.2,'Front thighs','your quads'),('point',.4,1.2,'bqquad',.5,-1.),C(1.25,2.25,'Glutes'),('point',1.3,2.25,'bqglute',-1.,-.25),C(2.4,4.7,'Inner thighs','the deeper you go'),('inner',2.45,3.6)]),
 B([('watch0',.2)],[('fault','plain',0,0,.4),('fault','plain',0,1,1.3),('fault','plain',1,1,1.4),('fault','plain',1,0,.7),('work','plain',1,1,.2),('work','plain',1,0,2.2),('work','plain',0,0,.4)],[('fault',.4,3.1),C(.7,3.1,'Not this','hips rising first',True),C(3.9,6.5,'This','hips and chest together'),('rise',4.,6.)]),
 B([('remember',.1),('key',1.)],[('front','plain',0,0,.4),('front','plain',0,1,1.9),('front','plain',1,1,.9),('front','plain',1,0,1.7),('front','plain',0,0,.2)],[C(1.,2.1,'Chest up'),('lift',1.,2.1),C(2.2,4.9,'Knees out','over your toes'),('knees',2.3,4.9)]),
]
REP=[('work','real',0,0,.3),('work','real',0,1,2.5),('work','real',1,1,.3),('work','real',1,0,2.),('work','real',0,0,.4)]      # down, up; starts and ends stood
REMIND=[('Chest up','eyes ahead',.3,2.6,'gaze',.5),('Thighs level','with the floor',1.6,3.4,'thigh',2.4),('Push','through your whole foot',2.7,4.6,'press',2.8),('Rise together','hips and chest',2.7,4.8,'rise',2.9),None]
SAME={'Chest up':'key','Thighs level':'move2','Push':'move3','Rise together':'watch0'}
def level_(m,a,b,**k): y=(a[1]+b[1])/2; m.behind([a[0],y],[b[0],y],**k)
def below(m):      # a level line at the top of his shoulder and one where the bar will lie in the hooks
    a,b=m.at('shoT'),m.at('hook'); x=b[0]-.035; m.line([[a[0]+.05,a[1]],[x,a[1]]]); c=[x-.03,b[1]-.004]; g=m.grow(); m.arrow([[c[0],a[1]+.012],[c[0],a[1]+.012+(c[1]-a[1]-.012)*g]],size=.02)
def gap(m):      # between the bar and the safety arm, on the side nobody stands in front of
    a,b=m.at('armBL'),m.at('armTL'); m.line([a+[-.03,0],a+[.03,0]]); m.line([b+[-.03,0],b+[.03,0]])
def sides(m):      # both plates sliding inwards
    for s,d in(('',-1),('L',1)):
        p=m.at('end'+s); d=np.sign(m.at('bar')[0]-p[0]); c=p+np.array([-.0*d,-.13]); m.arrow([c,c+[d*(.03+.05*m.grow()),0]])
def collars(m):
    for s in('','L'): c=m.at('plate'+s); e=m.at('end'+s); d=np.sign(e[0]-c[0]); q=c+(e-c)*.22; m.arrow([q+[0,.13],q+[0,.13-.055*m.grow()]])
def hands(m):      # from the outside of each shoulder out to each hand
    for s in('','L'):
        a,b=m.at('shoB'+s),m.at('grip'+s); y=min(a[1],b[1])-.05; m.line([[a[0],y-.022],[a[0],y+.022]]); m.arrow([[a[0],y],[a[0]+(b[0]-a[0])*max(.3,m.grow()),y]])
def squeeze(m):
    a,b=m.at('edge'),m.at('edgeL'); c=(a+b)/2
    for q in(a,b): v=q-c; m.arrow([c+v*(2.6-.7*m.grow()),c+v*(1.6-.5*m.grow())])
def shelf(m):      # along the muscle the bar will lie on
    a,b=m.at('shoB'),m.at('shoBL'); m.line([a+(b-a)*t+[0,0] for t in np.linspace(.12,.12+.76*m.grow(),12)],w=.012)
def toes(m):
    for s in('','L'): a,b=m.at('toe'+s),m.at('way'+s); m.arrow([a+(b-a)*.5,a+(b-a)*(1.2+.6*m.grow())])
def hips(m): c=m.reach(m.at('bqglute'),(-1,0),.03); m.arrow([c-[.0,.03],c+np.array([-.035,.03])/m.z*m.grow()+[0,.05*m.grow()]])
def gaze(m): c=m.reach(m.at('eye'),(1,0),.03); m.arrow([c,c+[.04+.09*m.grow(),0]])
def neck(m): m.line(traced(m.p,'tail','crown',1,.013,.1,.98,0,True)[m.i])
def thigh(m): a,b=m.at('hip'),m.at('knee'); y=(a[1]+b[1])/2; m.behind([a[0]-.12,y],[b[0]+.16,y])
def press(m):
    a,b=m.at('heel'),m.at('toe'); g=.045*m.grow()
    for f in(.02,.74): c=a+(b-a)*f+[0,.03]; m.arrow([c,c+[0,.015+g]])
def inner(m):
    for s in('',): point(m,'inner',0.,1.,.10)
def lift(m): c=m.reach(m.at('chestF'),(1,0),.05); k=.05+.04*m.grow(); m.arrow([c+[0,k/2],c-[0,k/2]])
def knees(m):      # each knee over the way its toes point
    for s in('','L'): a,b=m.at('bqknee'+s),m.at('toe'+s); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
def rise(m):
    k=.045+.03*m.grow()
    for n,d,o in(('bqglute',-1,.035),('chestF',1,.05)): c=m.reach(m.at(n),(d,0),o); m.arrow([c+[0,k/2],c-[0,k/2]])
def fault(m):      # the white line stays where his back was; his hips shoot up and his back tips over
    if m.p!='fault': return
    u=m.i/m.last; B_=traced('fault','tail','neck',1,.013,-.04,1.02,0,True); g=min(1,u*1.6); m.line(B_[0],a=1-.4*u)
    if u>.15: m.line(B_[m.i],tuple(round(a+(b-a)*g) for a,b in zip(WHITE,AMBER)),.0095,min(1,u*3-.45))
    a,b=m.at('bqglute',0),m.at('bqglute')
    if a[1]-b[1]>.05: T=taken(m.p,m.i); h,w=T.shape; x=np.argmax(T[int(b[1]*h-.06*h):int(a[1]*h)].any(0))/w-.035; m.arrow([[x,a[1]],[x,b[1]]],AMBER,.0095,min(1,u*2.5))
MARKS.update({None:lambda m:None}); MARKS.update(below=below,gap=gap,sides=sides,collars=collars,hands=hands,squeeze=squeeze,shelf=shelf,toes=toes,hips=hips,gaze=gaze,neck=neck,thigh=thigh,press=press,inner=inner,lift=lift,knees=knees,rise=rise,fault=fault)
ON.update(gap='bk',collars='k',hands='bk',squeeze='b',shelf='b',toes='b',neck='bk',knees='b',fault='bk',below='bk')
