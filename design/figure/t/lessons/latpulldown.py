# The lat pulldown: the lesson and one steady rep. Read by lesson.py, which says what B, C, REP, REMIND, SAME and the marks' m are.
# Parts: 'work' (all of him and the machine, from behind and to the side: arms straight up 0, the bar at his chest 1: the view he trains beside), 'near' (his back, closer), 'set' (the thigh rollers above his thighs 0, snug on them 1), 'grip' (stood at the machine, his open hands under the bar 0, shut round it 1), 'arms' (straight from behind, a little into the pull 0, forearms upright at the bottom 1), 'sit' (holding the bar, over the seat 0, sat down with his arms straight 1), 'lean' (sat up tall 0, leaning back a little 1), 'pull' (side on, a rep from there), 'stop' (the same, closer: the last of the pull), 'fault' (the mistake: 1 is thrown right back), 'front' (from in front: the bar past his face to his upper chest).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.65)],[('work','real',0,0,.4),('work','real',0,1,1.9),('work','real',1,1,.7),('work','real',1,0,2.1),('work','real',0,0,.8)],[C(2.75,5.6,'Lats','sides of your back')]),
 B([('kit',.25),('setup0',2.35)],[('work','plain',0,0,2.1),('set','plain',0,0,.6),('set','plain',0,1,1.6),('set','plain',1,1,1.2)],[C(.3,2.,'The machine','a lat pulldown'),C(2.3,5.3,'Thigh pads','snug on your thighs'),('lower',2.5,4.6)]),
 B([('setup1',.3)],[('grip','plain',0,1,2.2),('grip','plain',1,1,.4),('arms','plain',0,1,1.6),('arms','plain',1,1,2.3)],[C(.3,2.5,'Take the bar','hands wide apart'),C(2.8,6.3,'Forearms upright','when the bar is down'),('plumb',3.9,6.3)]),
 B([('setup2',.3)],[('sit','plain',0,1,2.2),('sit','plain',1,1,1.)],[C(.3,1.8,'Sit down','feet flat'),('floor',.4,1.8),C(2.,3.1,'Arms straight')]),
 B([('move0',.3)],[('lean','plain',0,0,.2),('lean','plain',0,1,1.2),('work','plain',0,0,.4),('work','plain',0,1,2.2),('work','plain',1,1,.9)],[C(.3,1.8,'Lean back','just a little'),('tilt',.4,1.8),C(2.,4.8,'Elbows down','as you breathe out'),('elbow',2.1,4.)]),
 B([('move1',.3)],[('stop','plain',0,0,.3),('stop','plain',0,1,1.6),('stop','plain',1,1,3.)],[C(.4,4.8,'Stop here','elbows at your sides'),('held',1.6,4.8)]),
 B([('move2',.2),('move3',2.4)],[('work','plain',1,1,2.4),('work','plain',1,0,3.1),('work','plain',0,0,.7)],[C(.2,2.2,'Hold','for a count'),C(2.45,6.1,'Breathe in','let your arms rise'),('rise',2.6,5.4)]),
 B([('feel0',.3)],[('near','real',.4,.4,.3),('near','real',.4,1,1.4),('near','real',1,1,1.2),('near','real',1,.4,1.3)],[C(.3,4.1,'Feel it here','sides of your back'),('lats',.5,4.1)]),
 B([('watch0',.4)],[('fault','plain',0,1,1.4),('fault','plain',1,1,.6),('fault','plain',1,0,1.1),('pull','plain',0,0,.2),('pull','plain',0,1,1.8),('pull','plain',1,1,1.2)],[C(.4,3.,'Not this','swinging your body',True),('leaned',.4,3.),C(3.2,6.2,'This','body stays still'),('still',3.3,6.2)]),
 B([('remember',.2),('key',1.1)],[('front','plain',0,0,.7),('front','plain',0,1,2.1),('front','plain',1,1,1.7)],[C(1.05,4.4,'To your chest','not behind your neck'),('goal',1.15,4.4)]),
]
REP=[('work','real',0,0,.3),('work','real',0,1,1.8),('work','real',1,1,.9),('work','real',1,0,3.),('work','real',0,0,.3)]      # down, a count at the bottom, slowly up
REMIND=[('Elbows down','as you breathe out',.2,2.1,'elbow',.3),('Hold','for a count',1.8,3.2,None,2.05),('Breathe in','let your arms rise',2.8,6.,'rise',3.),('Body still','only your arms move',.2,3.,None,.3),None]
SAME={'Elbows down':'move0','Hold':'move2','Breathe in':'move3','Body still':'watch0'}
def ring(m,c,r,col=WHITE): m.line([c+np.array([np.cos(g),np.sin(g)])*r*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)],col)
def way(m,q,down,gap=0.):      # an arrow along what is left of a way
    q=np.array(q); q=q[m.i:] if down else q[:m.i+1][::-1]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0)*m.z,axis=1))]
    if L[-1]-gap<.07: return
    t=np.linspace(gap,L[-1],16); m.arrow([(np.interp(x,L,q[:,0]),np.interp(x,L,q[:,1])) for x in t],a=min(1.,(L[-1]-gap-.07)/.05))
def lower(m):      # beside the far roller, down
    c=np.array(A(m.p)['lpdrollfar'])[-1]+[.06,.03]; m.arrow([c+[0,-.12],c+[0,-.12+.13*max(.3,m.grow(1.))]])
def plumb(m):      # straight up beside each forearm
    for n,sg in(('',1),('L',-1)):
        a,b=m.at('lpdelb'+n,-1),m.at('lpdfist'+n,-1); x=(a[0]+b[0])/2+sg*.052; g=max(.05,m.grow(.5)); m.line([[x,a[1]+.02],[x,a[1]+.02+(b[1]+.02-a[1])*g]])
def floor(m):      # along the floor, under his feet
    a=m.at('lpdfoot',-1); g=max(.05,m.grow(.3)); m.line([a+[-.09*g,.035],a+[.09*g,.035]])
def tilt(m):      # behind his shoulders, the way he leans
    q=np.array(A(m.p)['lpdbackB']); c=q[-1]+[-.085,-.0]; m.arrow([c+[.05+.04*(1-m.grow(1.)),-.012],c])
def elbow(m): way(m,np.array(A(m.p)['lpdelbL'])+[-.06,.02],True)      # what is left of the far elbow's way down, outside it
def held(m): ring(m,m.at('lpdelb',-1)+[.008,-.02],.062)
def rise(m): way(m,np.array(A(m.p)['lpdhandL'])+[-.115,0.],False)
def lats(m):      # an arrow to the muscle on each side of his back
    for n,sg in(('',1),('L',-1)): c=m.at('lpdlat'+n); v=np.array([sg*.45,.9]); v/=np.linalg.norm(v); m.arrow([c+v*.15/m.z,c+v*(.055-.02*m.grow(.4))/m.z])
def back(m,col,j=None): a,b=m.at('lpdbackA',j),m.at('lpdbackB',j); d=(b-a)*m.z; d/=np.linalg.norm(d); o=np.array([d[1],-d[0]])*.022/m.z; m.line([a+o,b+o+d*.03/m.z],col)
def leaned(m):      # the line of his back as it was, and as it is now
    back(m,AMBER)
def still(m): back(m,WHITE)
def goal(m): ring(m,m.at('lpdbar',-1),.06)      # where the bar is going: it comes down into the ring
MARKS.update({None:lambda m:None}); MARKS.update(lower=lower,plumb=plumb,floor=floor,tilt=tilt,elbow=elbow,held=held,rise=rise,lats=lats,leaned=leaned,still=still,goal=goal); ON.update(held='bk',lats='bk',plumb='k',goal='bk')
