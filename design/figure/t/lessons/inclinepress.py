# The incline dumbbell press. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. The 'rep' part goes from his chest (0) to over his shoulders (1).
# Every part is shown mirrored (~), like the floor press: his head to the right, so the dumbbells go up on the right and the words keep their corner. Both sides of him do the same thing, so nothing is lost.
BEATS=[
 B([('next',.4),('name',1.4),('sets',3.5),('target',4.7),('rest',6.2)],[('rep~','plain',1,1,1.),('rep~','plain',1,0,3.2),('rep~','plain',0,0,.4),('rep~','plain',0,1,1.9),('rep~','plain',1,1,.6),('close~','plain',0,1,1.2)]),
 B([('works',.35)],[('chest~','real',1,1,.4),('chest~','real',1,0,1.7),('chest~','real',0,0,.3),('front~','real',0,0,1.),('front~','real',0,1,1.6)],[C(.5,2.4,'Chest'),('land',.7,2.4,'chest',-1.,.5),C(2.45,4.6,'Shoulders','the fronts'),('land',2.5,4.6,'delt',.28,-1.)]),
 B([('kit',.35),('setup0',4.7)],[('bench~','plain',1,1,1.4),('bench~','plain',1,0,.9),('bench~','plain',0,0,1.6),('bench~','plain',0,1,.9),('sit~','plain',0,0,2.),('sit~','plain',0,1,3.4),('sit~','plain',1,1,.4)],[C(.35,1.7,'Two dumbbells'),('pair',.35,1.45),C(1.8,4.6,'Low incline','the back raised a little'),('tilt',2.35,3.9),C(4.8,6.7,'One dumbbell','upright on each knee'),('pair',4.9,6.6),C(6.75,10.3,'Lie back','your knees help them up')]),
 B([('setup1',.7)],[('look~','plain',0,1,1.1),('palms~','plain',0,0,.4),('palms~','plain',0,1,1.6),('palms~','plain',1,1,3.)],[C(.7,6.,'Turn your palms','to face each other'),('palms',3.,6.)]),
 B([('setup2',.3)],[('feet~','plain',0,0,.4),('feet~','plain',0,1,2.),('feet~','plain',1,1,2.4)],[C(.3,4.7,'Feet flat','a little wider than your shoulders'),('wide',.5,4.7)]),
 B([('setup3',.4)],[('blades~','plain',0,0,.4),('blades~','bone',0,0,.9),('blades~','bone',0,1,1.6),('blades~','bone',1,1,2.2),('rep~','plain',0,0,.3),('rep~','plain',0,1,1.9),('rep~','plain',1,1,.4)],[C(.4,5.,'Shoulder blades','together, and into the bench'),('blades',1.,5.),C(5.2,7.7,'Press up','over your shoulders')]),
 B([('move0',.3)],[('rep~','plain',1,1,.4),('rep~','plain',1,0,3.2),('rep~','plain',0,0,.5)],[C(.3,4.1,'Lower','breathing in, to the sides of your chest'),('down',.4,3.4)]),
 B([('move1',.7)],[('above~','plain',0,1,1.),('flare~','plain',0,0,2.2),('flare~','plain',0,1,1.1),('flare~','plain',1,1,1.1),('flare~','plain',1,0,.9),('flare~','plain',0,0,.9),('above~','plain',1,0,.9)],[C(.7,3.2,'Elbows','part-way out from your sides'),('angle',1.1,7.1),C(3.25,5.45,'Not this','flared wide',True),C(5.9,7.1,'This','part-way out')]),
 B([('move2',.2)],[('rep~','plain',0,0,.3),('rep~','plain',0,1,2.2),('rep~','plain',1,1,1.7)],[C(.2,4.1,'Press','breathing out, back over your shoulders'),('up',.35,2.3),('over',2.4,4.1)]),
 B([('feel0',.6)],[('close~','plain',0,1,1.),('feel~','real',1,1,.4),('feel~','real',1,0,1.8),('feel~','real',0,0,.3),('feel~','real',0,1,1.6),('feel~','real',1,1,.4)],[C(1.1,5.4,'Upper chest'),('land',1.2,3.4,'upper',.15,-1.)]),
 B([('watch0',.7)],[('side~','plain',0,1,1.),('bounce~','plain',0,1,3.8),('slow~','plain',1,1,.3),('slow~','plain',1,0,2.9),('slow~','plain',0,0,.5),('slow~','plain',0,1,1.7),('slow~','plain',1,1,.2)],[C(1.1,4.8,'Not this','bouncing at the bottom',True),('rush',1.,4.8),C(5.1,8.4,'This','lower with control'),('down',5.2,8.)]),
 B([('remember',.1),('key',1.)],[('slow~','plain',1,1,2.9),('face~','plain',0,1,1.),('face~','plain',1,1,1.5),('home~','plain',0,1,1.)],[C(1.,2.9,'Low incline','the back raised a little'),('tilt',1.,2.9),C(3.2,5.4,'Palms in','facing each other'),('palms',3.95,5.4)]),
]
REP=[('work~','real',1,1,.8),('work~','real',1,0,3.),('work~','real',0,0,.3),('work~','real',0,1,1.7),('work~','real',1,1,.4)]      # long arms, slowly down, up without a bounce; starts and ends at the top, so it joins the lesson and itself
REMIND=[('Low incline','the back raised a little',.2,2.9,'tilt',.2),('Palms in','facing each other',.2,2.9,None,.2),('Lower','with control, no bounce',.7,3.9,'down',.8),('Press','back over your shoulders',3.9,6.1,'up',4.1),None]
SAME={'Low incline':'key','Palms in':'key','Lower':'watch0','Press':'move2'}
def way(m,n,to):      # an arrow beside the dumbbell, along what is left of its way: beyond his head, or seen from the side, above his chest
    q=np.array(A(m.p)[n]); a,b=m.at(n),q[to]; x=min(a[0],b[0])-.105 if m.p.startswith('slow') else max(a[0],b[0])+.105; d=b[1]-a[1]
    if abs(d)>.085: m.arrow([[x,a[1]],[x,b[1]-np.sign(d)*.01]],a=min(1.,(abs(d)-.085)/.03))
def down(m): way(m,'wR',0)
def up(m): way(m,'wR',-1)
def over(m):      # each dumbbell above its shoulder
    for s in'RL': a,b=m.at('sho'+s),m.at('w'+s); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
def tilt(m):      # how far the bench's back is raised: level, the pad's own line, and the angle between them, drawn just under the pad
    v=m.at('ipv'); m.line([v,m.at('iph')],a=.75); m.line([v,v+(m.at('ipp')-v)*.60]); m.line([v+(m.at(f'ipa{i}')-v)*.81 for i in range(9)],w=.006); m.P.text(m.at('ipt')+[.002,0],'30°',size=.04,anchor='m',a=m.a)
def angle(m):      # the line of his side, which stays, and the line of his upper arm, which leaves it
    g=sm((m.i/m.last-.3)*2.) if m.p.startswith('flare') else 0.; col=tuple(round(a+(b-a)*g) for a,b in zip(WHITE,AMBER))
    for s in'RL': a,b,e=m.at('sho'+s),m.at('side'+s),m.at('elb'+s); m.line([a,a+(b-a)*.8],a=.75); m.line([a,e],col,.0095); m.dot(a,.010); m.dot(e,.012,col)
def pair(m):      # a ring round each dumbbell
    for s in'RL': c=m.at('w'+s); r=np.array([.031,.088])*(1.25-.25*m.grow(.4)); m.line([c+np.array([np.cos(g),np.sin(g)])*r for g in np.linspace(0,2*np.pi,50)])
def land(m,n,x,y): c=m.at(n+'L'); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*(.15)/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow onto the muscle itself, on the side away from his face
def palms(m):      # from each palm towards the other
    a,b=m.at('handR'),m.at('handL'); d=b-a
    for p,v in((a,d),(b,-d)): m.arrow([p+v*.10,p+v*(.22+.08*m.grow(.4))],size=.02)
def wide(m):      # how wide his shoulders are, laid on the floor: a lane between his feet, closed in front of them
    a,b=m.at('outR'),m.at('outL'); m.line([a+(m.at('innR')-a)*.4,a,b,b+(m.at('innL')-b)*.4])      # stopping short of his feet
    m.P.text((a+b)/2+[0,.020],'shoulder width',size=.032,anchor='m',a=m.a)
def blades(m):      # each shoulder blade towards the other
    a,b=m.at('bladeR'),m.at('bladeL'); c=(a+b)/2
    for p in(a,b): d=p-c; m.arrow([c+d*.62,c+d*(.34-.12*m.grow(.4))],size=.022)
TRAIL=.42      # how long the trail of a dropped dumbbell stays, seconds
def step_at(t):      # which part and step the film shows at a time
    j=max(i for i,s in enumerate(SHOTS) if s[0]<=t+1e-6); T,d,p,l,u0,u1=SHOTS[j]; return p,at(p,u0+(u1-u0)*sm(min(1.,(t-T)/d)))
def rush(m):      # where the dumbbells have just been, fanned out behind them in amber, and beside them the bounce itself: dropped, and thrown up again
    if not m.p.startswith('bounce'): return
    t=next(o[1] for o in OVER if o[0]=='rush')+m.x; both=lambda p,i:mask(p,i).getchannel('G'); now=Image.fromarray(np.where(taken(m.p,m.i),255,0).astype('u1')); past=Image.new('L',now.size)
    for g in np.arange(TRAIL,.03,-.045):
        p,i=step_at(t-g)
        if p==m.p: past=ImageChops.lighter(ImageChops.multiply(past,Image.new('L',past.size,225)),both(p,i).point(lambda v,k=.62*(1-g/TRAIL)**.7+.10:round(v*k)))
    q=np.array(A(m.p)['wR']); x,lo,hi=q[:,0].min()-.105,q[:,1].max(),q[:,1].max()-.17; m.arrow([[x-.055,hi],[x-.022,lo+.03],[x+.002,hi+.03]],AMBER,a=sm((m.x-.5)/.4))
    keep=ImageChops.multiply(past,ImageChops.invert(now)); m.P.im.paste(Image.new('RGB',now.size,AMBER),(0,0),keep.point(lambda v:round(v*m.a)))
MARKS.update({None:lambda m:None,'down':down,'up':up,'over':over,'tilt':tilt,'angle':angle,'pair':pair,'land':land,'palms':palms,'wide':wide,'blades':blades,'rush':rush}); ON.update(tilt='k',over='bk',angle='bk',pair='bk',land='bk',palms='bk',blades='bk',rush='bk')
