# The barbell bench press. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'work' part goes from his chest (0) to over his shoulders (1).
# Every part is shown mirrored (~), like the floor press: his head and the rack to the right, so the words keep their corner over his legs. Both sides of him do the same thing, so nothing is lost.
# Parts: 'work' (the rep, all of him, from beyond his feet and to the side), 'kit' (sat on the bench, the bar in the hooks), 'hooks' (the empty hooks sliding up to under his hands), 'arms' (the safety arms, to under the bar at his chest), 'lie' (lying back under the bar), 'feet' (his feet, close), 'grip' (hands going to the bar, from his feet), 'thumb' (one hand, close), 'off' (up out of the hooks and over his shoulders), 'back' (back to the uprights and down), 'inhook' (the same, one hook close), 'touch' (the bar on his chest, close, from above his head), 'low' (the rep, closer, for the red), 'flare' and 'above' (from above his head: elbows out wide; the rep), 'blades' (his shoulder blades squeezed, in bone).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.85)],[('work~','real',1,1,.3),('work~','real',1,0,2.3),('work~','real',0,0,.15),('work~','real',0,1,1.8),('work~','real',1,1,.95)],[C(3.75,4.55,'Chest'),('land',3.75,4.55,'chest'),C(4.6,5.45,'Triceps','backs of your arms'),('land',4.6,5.45,'tri')]),
 B([('kit',.15)],[('kit~','plain',0,0,3.1)],[C(.2,.95,'A bench'),('here',.2,.95,'pad'),C(1.,1.95,'A barbell','with plates'),('here',1.,1.95,'plate'),C(2.,3.05,'A rack','to hold the bar'),('here',2.,3.05,'post')]),
 B([('setup0',.15)],[('hooks~','plain',0,0,.2),('hooks~','plain',0,1,1.6),('hooks~','plain',1,1,1.1),('off~','plain',0,0,.4),('off~','plain',0,.4,1.4),('off~','plain',.4,.4,.55)],[C(.2,2.8,'Hooks','just below your reach'),('below',1.3,2.8),C(2.95,5.2,'So it lifts off','without sitting up'),('up',3.2,5.1)]),
 B([('setup1',.15)],[('arms~','plain',0,0,.3),('arms~','plain',0,1,1.7),('arms~','plain',1,1,3.9)],[C(.2,2.75,'Safety arms','just below your chest'),('under',1.7,2.75),C(2.85,5.85,'They catch it','if you get stuck'),('catch',2.95,5.8)]),
 B([('setup2',.1)],[('lie~','plain',.3,1,1.4),('lie~','plain',1,1,.8),('feet~','plain',1,1,1.35)],[C(.15,2.15,'Eyes','under the bar'),('eyes',1.05,2.17),C(2.25,3.5,'Feet flat','on the floor'),('ring',2.3,3.5)]),
 B([('setup3',.15)],[('grip~','plain',0,1,1.9),('grip~','plain',1,1,.6),('thumb~','plain',0,0,.2),('thumb~','plain',0,1,1.),('thumb~','plain',1,1,1.5)],[C(.2,2.45,'Grip','just past shoulders'),('hands',1.1,2.45),C(2.55,5.15,'Thumbs round','braces your wrists'),('thumb',3.4,5.1)]),
 B([('setup4',.1)],[('off~','plain',0,0,.2),('off~','plain',0,.4,1.5),('off~','plain',.4,1,1.7),('off~','plain',1,1,.8)],[C(.15,1.9,'Straight arms','lift the bar off'),('up',.3,1.85),C(2.,4.15,'Over','your shoulders'),('over',2.9,4.15)]),
 B([('move0',.1)],[('work~','plain',1,1,.2),('work~','plain',1,.3,1.75),('touch~','plain',.3,0,.75),('touch~','plain',0,0,.95)],[C(.15,1.75,'Breathe in','and lower slowly'),('down',.3,1.75),C(1.85,3.6,'Touch','the middle of your chest'),('touch',2.6,3.6)]),
 B([('move1',.1)],[('work~','plain',0,0,.2),('work~','plain',0,1,1.9),('work~','plain',1,1,.9)],[C(.15,1.5,'Breathe out','and press up'),('rise',.3,1.5),C(1.6,2.95,'Over','your shoulders'),('over',2.,2.95)]),
 B([('rep',.15)],[('back~','plain',0,0,.4),('back~','plain',0,.6,2.2),('inhook~','plain',.05,.33,.8),('inhook~','plain',.33,.4,.45),('inhook~','plain',.4,1,1.2),('inhook~','plain',1,1,.8)],[C(.2,3.75,'At the end','back to the uprights'),('home',.5,2.55),('meet',3.1,3.75),C(3.85,5.8,'Then down','onto the hooks'),('down2',3.9,5.3)]),
 B([('feel0',.15)],[('low~','real',1,1,.2),('low~','real',1,0,1.5),('low~','real',0,0,.15),('low~','real',0,1,1.2)],[C(.2,1.35,'Feel it here','across your chest'),('land',.35,1.35,'chest'),C(1.45,2.95,'And here','backs of your arms'),('land',1.5,2.95,'tri')]),
 B([('watch0',.15)],[('flare~','plain',0,0,.5),('flare~','plain',0,1,1.2),('flare~','plain',1,1,1.75),('flare~','plain',1,0,1.1),('above~','plain',0,1,1.5),('above~','plain',1,1,.1)],[C(.6,3.4,'Not this','elbows straight out',True),('angle',.2,5.4),C(3.6,6.1,'This','elbows angled in')]),
 B([('remember',.1),('key',1.)],[('blades~','plain',0,0,.2),('blades~','bone',0,0,.5),('blades~','bone',0,1,1.),('blades~','bone',1,1,.8),('feet~','plain',1,1,1.5),('work~','real',1,1,.8)],[C(.7,2.45,'Squeeze','your shoulder blades'),('blades',.9,2.45),C(2.55,4.,'Feet planted'),('ring',2.6,4.)]),
]
REP=[('work~','real',1,1,.4),('work~','real',1,0,2.6),('work~','real',0,0,.3),('work~','real',0,1,1.9),('work~','real',1,1,.4)]      # slowly down, up a little quicker; starts and ends with his arms straight, so it joins the lesson and itself
REMIND=[('Lower slowly','breathing in',.4,3.1,'down',.5),('Touch','the middle of your chest',1.8,4.,'touch',2.6),('Breathe out','and press up',3.1,5.3,'rise',3.2),('Feet planted',None,.3,3.,'ring',.4),None]
SAME={'Lower slowly':'move0','Touch':'move0','Breathe out':'move1','Feet planted':'key'}
SPOT={'chest':('chestL',(-.75,-.7)),'tri':('triR',(-.2,1.)),'pad':('padR',(-.3,1.)),'plate':('plateR',(-.3,1.)),'post':('lowR',(-1.,.25))}
def tip(m,n,x,y,size=.10,gap=.012,**k): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*(gap+size)/m.z,c+v*(gap+size*.35*(1-m.grow(.4)))/m.z],**k)      # an arrow whose point is on a place, coming from (x right, y down)
def land(m,n): q,v=SPOT[n]; tip(m,q,*v)
def here(m,n): q,v=SPOT[n]; tip(m,q,*v,size=.10)
def below(m):      # a line where his hands reach, out to the near upright, and an arrow up to the hook, which stays under it
    a,b,c=m.at('fistR'),m.at('reachR'),m.at('hookR'); m.line([a,a+(b-a)*1.25*max(.3,m.grow())]); y=c[1]+.045; m.arrow([[c[0],y+.04+.05*m.grow()],[c[0],y]])
def shift(m,n,x,y,size): c=m.at(n)+np.array([x,y]); k=np.array([0,size*(.6+.4*m.grow())]); m.arrow([c+k/2,c-k/2])
def up(m): shift(m,'plateL',-.125,0,.10)
def rise(m): shift(m,'plateL',-.125,0,.12)
def down(m): shift(m,'plateL',-.125,0,-.12)
def down2(m): c=m.at('barin')-[0,.05]; m.arrow([c-[0,.13],c-[0,.13-.12*max(.35,m.grow())]])
def under(m):      # from below, at each safety arm
    for s in'RL': c=m.at('armend'+s)+[0,.075]; m.arrow([c+[0,.03+.05*m.grow()],c])
def catch(m):      # the bar coming down on them
    for s in'RL': c=m.at('arm'+s)-[0,.075]; c=c+[.022*np.sign(c[0]-.5),0]; m.arrow([c-[0,.09],c-[0,.09-.09*max(.3,m.grow())]])
def eyes(m): a,b=m.at('eyes'),m.at('bar'); m.line([a,a+(b-a)*max(.2,m.grow())]); m.dot(a,.010); m.dot(b,.010)
def ring(m):      # a ring on the floor round each foot; what passes behind him is left out
    T=taken(m.p,m.i,4); h,w_=T.shape
    for s in'RL':
        q=np.array([m.at(f'ring{s}{i}') for i in range(25)]); q=np.concatenate([a+(b-a)*np.linspace(0,1,8,endpoint=False)[:,None] for a,b in zip(q,q[1:])]+[q[-1:]]); ok=[0<=x<w_ and 0<=y<h and not T[int(y),int(x)] for x,y in q*[w_,h]]; k=0
        while k<len(q):
            n=k
            while n<len(q) and ok[n]: n+=1
            if n-k>6: m.line(q[k:n])
            k=n+1
def hands(m):      # as wide as his shoulders: a line from the outside of each straight to the bar, his hands just past them
    for s in'RL': a,b=m.at('edge'+s),m.at('wide'+s); m.dot(a,.011); m.line([a,a+(b-a)*max(.2,m.grow())])
def thumb(m): tip(m,'tipR',-1.,.0,gap=.03)
def over(m):      # straight up from the front of each shoulder to the bar
    for s in'RL': a,b=m.at('front'+s),m.at('above'+s); m.line([a,a+(b-a)*max(.2,m.grow())]); m.dot(a,.011); m.dot(b,.011)
def touch(m): circle(m,'mid',.062 if m.p.startswith('touch') else .048)      # smaller from further off
def home(m): c=m.at('plateR'); d=m.at('hung')-m.at('over'); d=d/np.linalg.norm(d*m.z); c=c-[.03,.13]; m.arrow([c-d*.06,c+d*(.01+.05*m.grow())])      # over the near plate, the way the bar goes back
def circle(m,n,r=.062): m.line([m.at(n)+np.array([np.cos(g),np.sin(g)])*r*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,50)])
def meet(m): circle(m,'meet')      # where the bar meets the upright
def angle(m):      # the line of his side, which stays, and the line of his upper arm, which leaves it
    g=sm((m.i/m.last-.3)*2.) if m.p.startswith('flare') else 0.; col=tuple(round(a+(b-a)*g) for a,b in zip(WHITE,AMBER))
    for s in'RL': a,b,e=m.at('sho'+s),m.at('side'+s),m.at('elb'+s); m.line([a,a+(b-a)*.8],a=.75); m.line([a,e],col,.0095); m.dot(a,.010); m.dot(e,.012,col)
def blades(m):      # each shoulder blade towards the other
    a,b=m.at('bladeR'),m.at('bladeL'); c=(a+b)/2
    for p in(a,b): d=p-c; m.arrow([c+d*.62,c+d*(.34-.12*m.grow(.4))],size=.022)
MARKS.update({None:lambda m:None}); MARKS.update(land=land,here=here,below=below,up=up,rise=rise,down=down,down2=down2,under=under,catch=catch,eyes=eyes,ring=ring,hands=hands,thumb=thumb,over=over,touch=touch,home=home,angle=angle,blades=blades,meet=meet)
ON.update(land='bk',here='bk',below='bk',eyes='bk',ring='b',meet='bk',hands='bk',thumb='bk',over='bk',touch='bk',angle='bk',blades='bk')
