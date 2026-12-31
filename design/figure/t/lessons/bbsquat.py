# The barbell back squat. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
# Parts: 'stand' (his feet stepping out, all of him from in front), 'toe' (his feet as they end, close), 'close' (the bar settling on the shelf, from behind), 'work' (all of him and the rack, from behind and the side: stood 0, thighs level 1), 'fault' (the same view, from the bottom: his hips up first 1), 'hooks' and 'arms' (the rack's hooks, then its safety arms, sliding up to their places), 'load' (from in front: plates on), 'clip' (a collar going on, close), 'grip' and 'blades' (from behind: hands to the bar; shoulder blades squeezed), 'duck' (under the bar), 'off' (up out of the hooks, two steps back; backwards, it is how he puts it back), 'front' (the rep, from in front).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.75)],[('work','real',0,0,.2),('work','real',0,1,1.75),('work','real',1,1,.15),('work','real',1,0,1.5),('work','real',0,0,1.7)],[C(3.45,4.25,'Quads'),('quad',3.45,4.25),C(4.3,5.2,'Glutes'),('glute',4.3,5.2)]),
 B([('kit',.2)],[('load','plain',1,1,2.4)],[C(.3,2.3,'A barbell','with plates, on a rack')]),
 B([('setup0',.15)],[('hooks','plain',0,0,.2),('hooks','plain',0,1,1.6),('hooks','plain',1,1,1.2),('off','plain',0,0,.3),('off','plain',0,.3,1.4),('off','plain',.3,.3,.7)],[C(.25,2.9,'Hooks','just below shoulders'),('below',1.5,2.9),C(3.05,5.3,'So you lift off','by standing up'),('up',3.3,5.3)]),
 B([('setup1',.15)],[('arms','plain',0,0,.3),('arms','plain',0,1,1.9),('arms','plain',1,1,3.1)],[C(.25,2.7,'Safety arms','just below the bar'),('under',1.75,2.7),C(2.8,5.1,'They catch it','if you get stuck'),('catch',2.9,5.1)]),
 B([('setup2',.15)],[('load','plain',0,0,.2),('load','plain',0,.62,2.05),('clip','plain',0,0,.1),('clip','plain',0,1,1.5),('clip','plain',1,1,1.)],[C(.25,2.15,'Load both sides','evenly'),('sides',.3,2.15),C(2.3,4.7,'Then collars','to hold the plates'),('collar',2.4,4.7)]),
 B([('setup3',.15)],[('grip','plain',.2,.2,.1),('grip','plain',.2,1,1.7),('grip','plain',1,1,.75)],[C(.2,2.4,'Hands','just past shoulders'),('hands',1.2,2.4)]),
 B([('setup4',.15)],[('blades','plain',0,0,.3),('blades','plain',0,1,1.4),('blades','plain',1,1,2.55)],[C(.25,2.,'Squeeze','your shoulder blades'),('squeeze',.3,2.),C(2.1,4.1,'A firm shelf','for the bar'),('shelf',2.3,4.1)]),
 B([('setup5',.1)],[('duck','plain',0,1,1.8),('close','plain',0,1,.6),('close','plain',1,1,1.),('off','plain',0,1,2.75),('off','plain',1,1,.15)],[C(.2,1.4,'Duck under'),C(1.6,3.35,'On the shelf','not on your neck'),('rest',2.,3.35),C(3.45,4.3,'Stand up'),('up',3.45,4.3),C(4.35,6.2,'Small steps back'),('back',4.4,6.)]),
 B([('setup6',.15)],[('stand','plain',0,0,.1),('stand','plain',0,1,1.7),('stand','plain',1,1,.3),('toe','plain',1,1,1.5)],[C(.2,2.,'Feet','shoulder-width apart'),('wide',1.05,2.),C(2.1,3.5,'Toes','slightly out'),('toes',2.15,3.5)]),
 B([('move0',.15)],[('work','plain',0,0,.9),('work','plain',0,1,2.2),('work','plain',1,1,.1)],[C(.2,1.4,'Breathe in, brace'),('brace',.25,1.4),C(1.5,3.1,'Hips back','and down'),('hips',1.7,2.9)]),
 B([('move1',.1)],[('work','plain',1,1,.1),('work','plain',1,0,1.9),('work','plain',0,0,.4),('work','plain',0,1,2.9),('work','plain',1,1,.2)],[C(.2,2.4,'Eyes ahead','or slightly up'),('gaze',.3,2.4),C(2.5,5.4,'Head in line','with your back'),('neck',2.6,5.4)]),
 B([('move2',.1)],[('work','plain',1,1,2.4),('work','real',1,1,2.5)],[C(.2,2.3,'Thighs level','with the floor'),('thigh',.3,2.3),C(2.4,4.8,'Any deeper','works your glutes more'),('glute',2.6,4.7)]),
 B([('move3',.1)],[('work','plain',1,1,.3),('work','plain',1,0,2.3),('work','plain',0,0,.4)],[C(.2,2.9,'Push','with your whole foot'),('press',.25,2.2)]),
 B([('rep',.1)],[('off','plain',1,1,.2),('off','plain',1,0,3.5),('off','plain',0,0,.3)],[C(.2,2.2,'When you finish','walk forward'),('ahead',.3,2.1),C(2.3,3.9,'Set the bar','in the hooks'),('down',2.4,3.9)]),
 B([('feel0',.15),('feel1',2.4)],[('work','real',0,0,1.15),('work','real',0,1,1.05),('work','real',1,1,.2),('front','plain',1,1,1.6),('front','plain',1,0,.8)],[C(.2,1.15,'Front thighs','your quads'),('quad',.35,1.1),C(1.2,2.3,'Glutes'),('glute',1.25,2.3),C(2.45,4.7,'Inner thighs','the deeper you go'),('inner',2.5,4.)]),
 B([('watch0',.2)],[('fault','plain',0,0,.4),('fault','plain',0,1,1.3),('fault','plain',1,1,1.4),('fault','plain',1,0,.7),('work','plain',1,1,.2),('work','plain',1,0,2.2),('work','plain',0,0,.4)],[('fault',.4,3.1),C(.7,3.1,'Not this','hips rising first',True),C(3.9,6.5,'This','hips and chest together'),('rise',4.,6.2)]),
 B([('remember',.1),('key',1.)],[('work','plain',0,0,.2),('work','plain',0,1,1.6),('front','plain',1,1,2.),('front','plain',1,0,1.3),('front','plain',0,0,.4)],[C(1.,1.75,'Chest up'),('neck',1.,1.75),C(1.85,4.7,'Knees out','over your toes'),('knees',1.9,4.)]),
]
REP=[('work','real',0,0,.3),('work','real',0,1,2.5),('work','real',1,1,.3),('work','real',1,0,2.),('work','real',0,0,.4)]      # down, up; starts and ends stood
REMIND=[('Chest up','eyes ahead',.3,2.6,'gaze',.5),('Thighs level','with the floor',1.6,3.4,'thigh',2.4),('Push','with your whole foot',2.7,4.6,'press',2.8),('Rise together','hips and chest',2.7,4.8,'rise',2.9),None]
SAME={'Chest up':'key','Thighs level':'move2','Push':'move3','Rise together':'watch0'}
def edge(m,n,way,off=.03,far=.35,who='R'):      # the outside of him alone, coming in to a place from way (x right, y down): the kit behind him doesn't stop it
    T=np.asarray(mask(m.p,m.i).getchannel(who))>128; h,w_=T.shape; v=np.array(way,float); v/=np.linalg.norm(v); c=m.at(n)
    for d in np.arange(0,far,.003):      # outwards from inside him: the first open place
        x,y=(c+v*d/m.z)*[w_,h]
        if not(0<=x<w_ and 0<=y<h) or not T[int(y),int(x)]: return c+v*(d+off)/m.z,v/m.z
    return c+v*off/m.z,v/m.z
def at_him(m,n,x,y,size=.10,**k): c,v=edge(m,n,(x,y),**k); m.arrow([c+v*size,c+v*size*(1-m.grow(.4))*.8])      # an arrow at a place on him
def quad(m): at_him(m,'bqquad',1.,.6)
def glute(m): at_him(m,'bqglute',-1.,.45)
def below(m):      # a level line at the top of his shoulder and how far under it the hooks are
    a,b=m.at('shoT'),m.at('hook'); x=b[0]-.05; m.line([[a[0]+.06,a[1]],[b[0]+.05,a[1]]]); y=a[1]+.012; m.arrow([[x,y],[x,y+(b[1]-y)*max(.3,m.grow())]],size=.022)
def up(m,d=-1): c=m.at('plate')-[0,.135]; k=(.05+.04*m.grow())/2*d; m.arrow([c-[0,k],c+[0,k]])      # over the near plate: the bar rises
def down(m): up(m,1)
def under(m):      # from below, at each safety arm
    for s in('','L'): c=m.at('armT'+s)+[0,.075]; m.arrow([c+[0,.03+.05*m.grow()],c])
def catch(m):      # the bar coming down on them
    for s in('','L'): c=m.at('armB'+s)-[0,.035]; m.arrow([c-[0,.09],c-[0,.09-.09*max(.3,m.grow())]])
def brace(m):      # round his middle, like a belt
    c=(m.at('stomach')+m.at('belly'))/2; l,k=edge(m,'stomach',(-1,0),-.012)[0][0],edge(m,'stomach',(1,0),-.012)[0][0]; x=(l+k)/2; h=(k-l)/2*max(.3,m.grow()); m.line([[x+h*t,c[1]+.014*(1-t*t)] for t in np.linspace(-1,1,16)],w=.013)
def rest(m): a,b=m.at('bar'),m.at('shoB'); c=a+(b-a)*.62-[0,.03]; m.arrow([c-[0,.13],c-[0,.13-.13*max(.4,m.grow())]])      # where the bar lies: on the muscle beside his neck
def back(m,d=-1): c=m.at('barF')+[.02 if d<0 else -.05,.075]; m.arrow([c-[.01*d,0],c+[(.06+.06*m.grow())*d,0]])
def ahead(m): back(m,1)
def sides(m):      # under both ends, pointing inwards, as the plates go on
    for s in('','L'): b,p,e=m.at('bar'),m.at('plate'+s),m.at('end'+s); d=np.sign(b[0]-p[0]); x=p[0]-d*(.10-.05*m.grow()); y=p[1]+.125; m.arrow([[x,y],[x+d*.07,y]])
def collar(m):      # over the sleeve, the way the collar slides
    a,b=m.at('end'),m.at('plate'); m.arrow([a+(b-a)*.12-[0,.11],a+(b-a)*(.3+.3*m.grow())-[0,.11]])
def hands(m):      # from the outside of each shoulder out to each hand
    y=min(m.at('grip'+s)[1] for s in('','L'))-.075
    for s in('','L'): a,b=m.at('shoB'+s),m.at('grip'+s); m.line([[a[0],y-.02],[a[0],y+.02]]); m.arrow([[a[0],y],[a[0]+(b[0]-a[0])*max(.45,m.grow()),y]])
def squeeze(m):
    a,b=m.at('edge'),m.at('edgeL'); c=(a+b)/2
    for q in(a,b): v=np.array([np.sign((q-c)[0]),0.]); g=m.grow(1.3); m.arrow([c+v*(.20-.05*g),c+v*(.11-.05*g)])
def shelf(m):      # along the muscle the bar will lie on, 8 cm below the bone of his neck
    n,t=m.at('neck'),m.at('tail'); c=n+(t-n)*.15; v=(m.at('shoBL')-m.at('shoB'))*.36*m.grow(); m.line([c-v,c+v],w=.012)
def wide(m):      # each foot under its shoulder
    for s in('','L'): a,b=m.at('shoj'+s),m.at('ank'+s); m.line([a,a+(b-a)*max(.2,m.grow())]); m.dot(a,.012)
def toes(m):
    for s in('','L'): a,b=m.at('toe'+s),m.at('way'+s); m.arrow([a+(b-a)*.35,a+(b-a)*(1.+.4*m.grow())])
def hips(m): c,_=edge(m,'bqglute',(-1,.15)); m.arrow([c-[.0,.03],c+np.array([-.035,.03])/m.z*m.grow()+[0,.05*m.grow()]])
def gaze(m): c,_=edge(m,'eye',(1,0)); m.arrow([c,c+[.04+.065*m.grow(),0]])
def spine(m,col=WHITE,w=.011,a=1.,j=None): t,n,k=(m.at(q,j) for q in('tail','neck','crown')); m.line([t+(n-t)*x for x in np.linspace(0,1,12)],col,w,a)
def neck(m):      # one straight line from his lower back to his head
    t,n,k=(m.at(q) for q in('tail','neck','crown')); m.line([t,n+(k-n)*.6],w=.011)
def thigh(m):      # a level line along his thigh and out past his seat and his knee
    a,b=m.at('hip'),m.at('knee'); y=(a[1]+b[1])/2; l,k=edge(m,'hip',(-1,0))[0][0],edge(m,'knee',(1,0))[0][0]; c=(l+k)/2; h=((k-l)/2+.06)*max(.4,m.grow()); m.line([[c-h,y],[c+h,y]])
def press(m):
    a,b=m.at('heel'),m.at('toe'); g=.035*m.grow()
    for f in(-.05,.95): c=a+(b-a)*f+[0,.028]; m.arrow([c,c+[0,.02+g]])
def inner(m):      # from the open space between his legs, up and out to the inside of each thigh
    a,b=m.at('inner'),m.at('innerL'); c=(a+b)/2+[0,.16]
    for q in(a,b): v=q-c; m.arrow([c+v*.22,c+v*(.5+.32*m.grow())],size=.022)
def knees(m):      # each knee over the way its toes point
    for s in('','L'): a,b=m.at('bqknee'+s),m.at('toe'+s); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
def rise(m): spine(m); c,_=edge(m,'bqglute',(-1,0),.045); k=.05+.04*m.grow(); m.arrow([c+[0,k/2],c-[0,k/2]])      # his back keeps its slope as his hips come up
def fault(m):      # the white line stays where his back was; his hips shoot up and his back tips over
    if m.p!='fault': return
    u=m.i/m.last; g=min(1,u*1.6); spine(m,a=1-.4*u,j=0)
    if u>.15: spine(m,tuple(round(a+(b-a)*g) for a,b in zip(WHITE,AMBER)),.013,min(1,u*3-.45))
    a,b=m.at('bqglute',0),m.at('bqglute')
    if a[1]-b[1]>.04: x=min(edge(m,'bqglute',(-1,0),.045)[0][0],a[0]-.06); m.arrow([[x,a[1]],[x,b[1]]],AMBER,.0095,min(1,u*2.5))
MARKS.update({None:lambda m:None}); MARKS.update(quad=quad,glute=glute,below=below,up=up,down=down,under=under,catch=catch,rest=rest,brace=brace,back=back,ahead=ahead,sides=sides,collar=collar,hands=hands,squeeze=squeeze,shelf=shelf,wide=wide,toes=toes,hips=hips,gaze=gaze,neck=neck,thigh=thigh,press=press,inner=inner,knees=knees,rise=rise,fault=fault)
ON.update(brace='bk',quad='k',rest='bk',thigh='bk',hands='b',squeeze='b',shelf='b',wide='bk',toes='b',gaze='k',neck='bk',inner='b',knees='b',rise='bk',fault='bk',below='k')
