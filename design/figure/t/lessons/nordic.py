# The Nordic hamstring curl. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are. Every part is shown mirrored (~), so that he lies down to the left, under the words, and the bar over his ankles is to the right.
# One repetition is three parts that keep their own clock (EVEN; nordic.py's nrd_clock): 'work' (the slow lean, from behind and to the side, his hamstrings red: the loop), 'catch' (the drop and the landing), 'up'. From his front corner: 'tip' (the end of the lean), 'land', 'push', and 'ready' (his hands come up). From the side: 'side' (the lean), 'line' (kneeling tall), 'bend' (the mistake). Close: 'knee' (the cushion), 'free' and 'ankle' (his lower legs, without and with the bar).
def rep(l,hold=.3): return[('work~',l,0,1,4.3),('catch~',l,0,1,1.1),('catch~',l,1,1,hold),('up~',l,0,1,2.6)]
BEATS=[
 B([('next',.3),('name',1.3),('works',2.95),('kit',6.3)],[('work~','real',0,0,.3),*rep('real'),('up~','real',1,1,2.)],[C(3.1,4.8,'Hamstrings','the backs of your thighs'),('land',3.15,4.5,'hamR',.75,-.66),C(6.7,8.1,'A cushion','under your knees'),('cush',6.8,8.1),C(8.2,10.3,'A heavy anchor','or a partner'),('pad',8.3,10.3)]),
 B([('setup0',.3)],[('knee~','plain',0,0,3.4)],[C(.4,3.1,'Kneel','on a cushion'),('sink',.5,3.1)]),
 B([('setup1',.3)],[('free~','plain',0,0,4.1)],[C(.4,3.9,'A partner','holds you here'),('press',.5,3.9)]),
 B([('setup2',.4)],[('free~','plain',0,0,.5),('ankle~','plain',0,0,4.)],[C(.9,4.3,'No partner?','a heavy, padded bar'),('pad',1.3,4.3)]),
 B([('setup3',.3)],[('line~','plain',0,0,5.8)],[C(.4,2.9,'One straight line','from knees to head'),('hipline',.45,5.5),C(3.,5.5,'No bend','at the hips')]),
 B([('setup4',.3)],[('ready~','plain',0,0,.3),('ready~','plain',0,1,1.2),('ready~','plain',1,1,1.8)],[C(.4,3.1,'Hands ready','in front of your chest')]),
 B([('move0',.3)],[('side~','plain',0,0,.3),('side~','plain',0,1,4.3)],[C(.4,4.3,'Lean slowly','only your knees bend'),('straight',.45,4.3)]),
 B([('move1',.3)],[('tip~','plain',0,1,1.9),('land~','plain',0,1,1.1),('land~','plain',1,1,1.2)],[C(.4,1.85,'Keep resisting','as long as you can'),C(1.95,4.,'Catch yourself','on your hands'),('hands',2.6,4.)]),
 B([('move2',.3)],[('push~','plain',0,0,.4),('push~','plain',0,1,2.6),('push~','plain',1,1,1.3)],[C(.4,2.9,'Push off','for an easier way up'),('rise',.45,1.9)]),
 B([('feel0',.3)],[('work~','real',0,0,.3),('work~','real',0,1,4.4)],[C(.4,2.5,'Hamstrings','working hard'),('land',.45,2.5,'hamR',.75,-.66),C(2.6,4.4,'Core','holding you straight'),('core',2.65,4.4)]),
 B([('watch0',.4)],[('bend~','plain',0,0,.6),('bend~','plain',0,1,1.1),('bend~','plain',1,1,1.),('bend~','plain',1,0,1.1),('bend~','plain',0,0,1.6)],[('bending',.3,5.2),C(1.2,2.9,'Not this','bending at the hips',True),C(3.6,5.2,'This','straight, head to knees')]),
 B([('remember',.1),('key',1.)],[('work~','real',0,0,.3),('work~','real',0,1,4.8),('catch~','real',0,1,1.1),('catch~','real',1,1,.5)],[C(1.,4.9,'Lower','as slowly as you can')]),
]
REP=[('work~','real',0,0,.5),*rep('real',.35),('up~','real',1,1,.45)]      # starts and ends kneeling tall, so it joins the lesson and itself
REMIND=[('Lower','as slowly as you can',.4,4.8,None,99),('Stay straight','from knees to head',.4,4.1,'straight',.5),('Catch yourself','on your hands',5.2,7.,None,99),('Push off','for an easier way up',6.1,8.8,None,99),None]
SAME={'Lower':'key','Stay straight':'setup3','Catch yourself':'move1','Push off':'move2'}
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.19/m.z,c+v*(.07-.045*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def into(m,c,x,y,l=.13,off=.02): v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*(off+l)/m.z,c+v*(off+.03*(1-m.grow(.4)))/m.z])      # an arrow that ends just short of a place
def cush(m): into(m,m.at('nrdcush'),-.8,.6)
def sink(m): into(m,m.at('nrdcush'),-.75,.66,.15)
def pad(m): into(m,m.at('nrdpad'),0,-1,.14)
def press(m):      # down on to the back of each lower leg, where the partner's hands go
    for s in'RL': c=m.at('nrdleg'+s); g=m.grow(.5); m.arrow([c-[0,.20],c-[0,.02+.10*(1-g)]],w=.012,size=.034)
def straight(m): a,b=m.at('nrdknee'),m.at('nrdear'); g=m.grow(.6); m.line([a,a+(b-a)*max(.05,g)],w=.0095); m.dot(a,.012); g>.95 and m.dot(b,.012)
def hipline(m):      # the same line; then the place that mustn't bend
    straight(m); g=sm((m.x-2.5)/.4); h=m.at('nrdhip')
    if g>0: m.dot(h,.020,a=g)
def hands(m): into(m,m.at('handR'),-.45,.89,.13,.03)      # the near hand, where it has landed; a mark on each put one over his face
def rise(m): v=np.array([.5,-.87]); c=m.reach(m.at('nrdsho')*.65+m.at('nrdhip')*.35,v,.035); m.arrow([c,c+v*(.04+.11*m.grow(.5))/m.z])      # off his upper back, going up with it
def core(m): into(m,m.at('belly'),-.9,.45,.13,.03)
def bending(m):      # the line through knees, hips, shoulders and head: it breaks at the hips and comes straight again
    g=sm((m.i/m.last-.04)*9); k,h,s,e=(m.at(n) for n in('nrdknee','nrdhip','nrdsho','nrdear')); m.line([k,h,s,e],w=.0095,a=1-g); m.dot(k,.012,a=1-g); m.dot(e,.012,a=1-g)
    if g>0: m.line([k,h,s,e],AMBER,.0095,g); m.dot(h,.014,AMBER,g)
MARKS.update(land=land,cush=cush,sink=sink,pad=pad,press=press,straight=straight,hipline=hipline,hands=hands,rise=rise,core=core,bending=bending); MARKS[None]=lambda m:None
ON.update(land='bk',cush='bk',sink='bk',pad='bk',press='bk',straight='bk',hipline='bk',hands='bk',rise='bk',core='bk',bending='bk')
EVEN=('work~','catch~','up~','side~','tip~','land~','push~')      # these keep the pace nordic.py gives them
