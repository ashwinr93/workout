# The leg press. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
# Every part is shown mirrored (~), but for 'pin' and 'gap': the weight stack is to the right, so the words keep their corner over the platform. Both sides of him do the same, so nothing is lost.
# Parts: 'work' (all of him: knees at a right angle, the weights just apart 0, pressed out 1), 'first' (the same, from the weights resting), 'fit' (his side: the seat too near 0, his knees at a right angle 1), 'pin' (the pin half out 0, in 1), 'place' (from above and behind him: feet low and close together 0, in the middle and wider than his hips 1), 'grab' (sat up a little, hands on his thighs 0, pressed back and holding the handles 1), 'soft' (his knee, close: pressing out), 'in' (a rep, closer), 'gap' (the weights, close: just apart 0, up 1), 'near' (his thighs and seat, closer, for the red), 'fault' (feet low, heels lifting as his knees bend), 'fix' (his feet go up a little and flat, one after the other), 'flat' (and stay flat as he presses), 'back' (his lower back, close, seen past his arm).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.65)],[('work~','real',0,0,.4),('work~','real',0,1,1.7),('work~','real',1,1,1.4),('work~','real',1,0,1.3),('work~','real',0,0,1.15)],[C(2.7,4.1,'Quads','fronts of your thighs'),('land',2.7,3.6,'quad'),C(4.2,5.7,'Glutes','your bottom'),('land',4.7,5.7,'under')]),
 B([('kit',.25),('setup0',2.15)],[('work~','plain',0,0,2.),('fit~','plain',0,0,.8),('fit~','plain',0,1,1.9),('fit~','plain',1,1,3.7)],[C(.3,1.9,'The machine','a leg press'),C(2.15,4.65,'Seat','slide it to fit you'),('slide',2.5,4.6),C(4.75,8.2,'Knees','at a right angle'),('angle',4.75,8.2)]),
 B([('setup1',.15)],[('pin','plain',0,0,.6),('pin','plain',0,1,1.1),('pin','plain',1,1,3.)],[C(.2,4.55,'Start light','pin fully in'),('push',.3,1.9)]),
 B([('setup2',.15)],[('place~','plain',0,0,.2),('place~','plain',0,1,2.),('place~','plain',1,1,2.1)],[C(.2,2.2,'Feet flat','in the middle'),C(2.3,4.15,'A little wider','than your hips'),('apart2',2.3,4.15)]),
 B([('setup3',.15)],[('grab~','plain',0,0,.2),('grab~','plain',0,1,2.4),('grab~','plain',1,1,2.5)],[C(.2,2.4,'Back and head','into the pad'),('rear',.2,1.8),C(2.5,4.95,'Hold','the handles'),('ring1',2.7,4.95,'lgphand',.085)]),
 B([('move0',.15)],[('first~','plain',0,0,.3),('first~','plain',0,1,2.),('first~','plain',1,1,.5)],[C(.2,2.7,'Breathe out','push with your heels'),('away',.4,2.5)]),
 B([('move1',.1)],[('soft~','plain',.55,1,1.3),('soft~','plain',1,1,3.)],[C(.2,4.15,'Stop','knees slightly bent'),('bend',1.4,4.15)]),
 B([('move2',.15),('move3',3.7)],[('in~','plain',1,1,.2),('in~','plain',1,0,3.1),('gap','plain',1,0,1.6),('gap','plain',0,0,3.)],[C(.2,3.2,'Breathe in','bring it back slowly'),('home',.4,3.1),C(3.7,7.75,'Stop','before weights touch'),('apart',5.,7.75)]),
 B([('feel0',.15)],[('near~','real',1,1,1.4),('near~','real',1,0,1.),('near~','real',0,0,1.3)],[C(.2,1.7,'Feel it here','fronts of your thighs'),('land',.3,1.4,'quad'),C(1.8,3.6,'And here','your glutes'),('land',2.3,3.6,'under')]),
 B([('watch0',.15)],[('fault~','plain',0,0,.4),('fault~','plain',0,1,1.6),('fault~','plain',1,1,1.2),('fix~','plain',0,1,1.9),('flat~','plain',0,0,.4),('flat~','plain',0,.6,1.3)],[C(.5,3.1,'Not this','heels lifting off',True),('gap',1.5,3.1),C(3.3,6.7,'This','a bit higher, and flat'),('higher',3.35,4.95),('sole',5.2,6.7)]),
 B([('remember',.1),('key',1.)],[('back~','plain',1,1,.4),('back~','plain',1,0,2.2),('back~','plain',0,0,1.),('work~','real',0,0,.5)],[C(.6,3.5,'Lower back','stays on the pad'),('stay',.8,3.5)]),
]
REP=[('work~','real',0,0,.2),('work~','real',0,1,1.6),('work~','real',1,1,.4),('work~','real',1,0,2.9),('work~','real',0,0,.3)]      # out, and slowly back; starts and ends with the weights just apart, so it joins the lesson and itself
REMIND=[('Breathe out','push with your heels',.15,1.95,'away',.25),('Breathe in','bring it back slowly',2.1,5.1,'home',2.25),('Stop','knees slightly bent',1.,2.8,'bend',1.6),('Heels flat','on the platform',2.2,5.2,'ring1',2.4,'lgpheel',.055,.018),None]
SAME={'Breathe out':'move0','Breathe in':'move2','Stop':'move1','Heels flat':'watch0'}
SPOT={'quad':('lgpquad',(0.,-1.)),'under':('lgpglute',(-1.,-.25))}
def edge(m,n,way,off=.024,far=.35):      # just outside him, coming from (x right, y down) to a place on him: an arrow stops there and never lies over him
    T=np.asarray(mask(m.p,m.i).getchannel('R'))>128; h,w_=T.shape; v=np.array(way,float); v/=np.linalg.norm(v); c=m.at(n)
    for d in np.arange(0,far,.003):
        x,y=(c+v*d/m.z)*[w_,h]
        if not(0<=x<w_ and 0<=y<h) or not T[int(y),int(x)]: return c+v*(d+off)/m.z,v/m.z
    return c+v*off/m.z,v/m.z
def land(m,n): c,k=edge(m,*SPOT[n]); m.arrow([c+k*.10,c+k*.035*(1-m.grow(.4))])
def ring1(m,n,r,up=0.,col=WHITE,left=0.): c=m.at(n)-np.array([left,up])/m.z; m.line([c+np.array([np.cos(g),np.sin(g)])*r*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)],col)
def apart(m): c=m.at('lgpgap')*.55+m.at('lgpgapA')*.45; m.line([c+np.array([np.cos(g),np.sin(g)])*.085*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)])      # round the gap between the weights, beside the pin
def slide(m): c=m.at('lgpunder')+[.065,0]; m.arrow([c,c+[.05+.075*m.grow(1.2),0]])      # on the rail, from the seat's own carriage, the way it slides
def angle(m):      # from his knee along his thigh and his shin, and the square corner between them
    h,k,a=(m.at(n) for n in('lgphip','lgpknee','lgpank')); g=max(.2,m.grow()); m.line([k+(h-k)*.8*g,k,k+(a-k)*.8*g]); u,v=((x-k)*m.z/np.linalg.norm((x-k)*m.z)*.045/m.z for x in(h,a)); m.line([k+u,k+u+v,k+v])
def bend(m): h,k,a=(m.at(n) for n in('lgphip','lgpknee','lgpank')); g=max(.3,m.grow()); m.line([k+(h-k)*.8*g,k,k+(a-k)*.8*g])      # along his thigh and his shin: a corner, not a straight line
def push(m): o=m.at('lgppinin'); v=(m.at('lgppin')-o)*m.z; v=v/np.linalg.norm(v)/m.z; c=o-v*.055; m.arrow([c-v*(.05+.03*m.grow(.4)),c])      # behind the pin's knob, the way it goes in
def apart2(m):      # on the platform between his feet, one arrow out toward each
    for k in('','L'): a,b=m.at('lgpwideA'+k),m.at('lgpwideB'+k); m.arrow([a,a+(b-a)*max(.45,m.grow(.7))])
def higher(m): a,b=m.at('lgptoeA'),m.at('lgptoeB'); m.arrow([a,a+(b-a)*max(.4,m.grow(.9))])      # over his toes, up along the platform
def rear(m): c=m.at('lgpeye')+[0,.14]; m.arrow([c+[-.21,0],c+[-.21+.13*max(.35,m.grow(1.)),0]])      # ahead of his shoulders, back toward the pad
def path(m,back):      # over the platform's top edge, along the way it goes
    q=np.array(A(m.p)['lgpplateB']); a,b=q[0]-[0,.075],q[-1]-[0,.075]; d=b-a; a,b=a-d*.25,b; a,b=(b,a) if back else (a,b); m.arrow([a,a+(b-a)*max(.4,m.grow(1.2))])
def away(m): path(m,0)
def home(m): path(m,1)
def gap(m): ring1(m,'lgpheel',.08,.04,AMBER,.035)
def sole(m): ring1(m,'lgpheel',.085,.04)
def stay(m): q=[m.at(f'lgplow{i}') for i in range(8)]; m.line(q[:max(2,round(8*m.grow()))])      # where his lower back meets the pad
MARKS.update({None:lambda m:None}); MARKS.update(land=land,ring1=ring1,apart=apart,slide=slide,angle=angle,bend=bend,push=push,apart2=apart2,higher=higher,rear=rear,away=away,home=home,gap=gap,sole=sole,stay=stay)
ON.update(land='k',ring1='bk',apart='k',angle='bk',bend='bk',apart2='bk',higher='k',gap='bk',sole='bk',stay='bk',slide='k',rear='k')
