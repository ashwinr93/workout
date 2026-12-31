# The table row: the lesson and one steady rep. Read by lesson.py, which says what B, C, REP, REMIND, SAME and the marks' m are.
# Parts: 'work' (a rep, arms straight 0, his chest at the table's edge 1: the view he trains beside), 'dip' (at the top, the camera goes down to look up at his back from beneath), 'back' (from there: from part of the way up 0 to the top 1), 'look' (he lies under the table, seen from beyond his head round to his side), 'lie' (on his back under the table, his hands beside him 0, holding the edge 1), 'grip' (a hand on the edge, close: one still picture), 'knees' (his feet drawn in until they are flat), 'hips' (his hips lifted into the straight line, 1: where the rep starts), 'sag' (the mistake, part of the way up: 1 is hips hanging).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.7)],[('work','real',0,0,.3),('work','real',0,1,1.8),('dip','real',0,1,1.3),('dip','real',1,1,2.3)],[C(2.7,4.2,'Upper back'),('upper',3.4,4.2),C(4.3,5.6,'And lats','sides of your back'),('lats',4.3,5.6)]),
 B([('kit',.3),('setup0',2.2)],[('look','plain',0,1,3.4),('look','plain',1,1,3.6)],[C(.4,1.9,'A sturdy table'),C(2.2,6.9,'Heavy and solid',"so it can't tip over")]),
 B([('setup1',.3)],[('lie','plain',0,0,3.3)],[C(.4,3.3,'Lie under it','chest below the edge'),('below',.9,3.3)]),
 B([('setup2',.3)],[('lie','plain',0,1,2.8),('lie','plain',1,1,.3),('grip','plain',0,0,1.6)],[C(.4,3.,'Grip the edge','shoulder-width apart'),C(3.2,4.7,'Fingers on top','thumbs under')]),
 B([('setup3',.3)],[('knees','plain',0,0,.2),('knees','plain',0,1,2.6),('knees','plain',1,1,2.4)],[C(.4,5.1,'Bend your knees','feet flat')]),
 B([('setup4',.3)],[('hips','plain',0,0,.3),('hips','plain',0,1,1.6),('hips','plain',1,1,2.4)],[C(.4,2.,'Hips up','squeeze your glutes'),('lift',.5,2.),C(2.1,4.2,'One straight line','from knee to shoulder'),('straight',2.2,4.2)]),
 B([('move0',.3)],[('work','plain',0,0,.3),('work','plain',0,1,2.2),('work','plain',1,1,1.7)],[C(.4,2.5,'Pull up','breathing out'),('rise',.5,2.5),C(2.6,4.1,'Chest to the edge')]),
 B([('move1',.3)],[('back','plain',0,1,1.6),('back','plain',1,1,1.6)],[C(.4,3.2,'Squeeze','your shoulder blades'),('blades',1.2,3.2)]),
 B([('move2',.2)],[('work','plain',1,1,.3),('work','plain',1,0,3.),('work','plain',0,0,.6)],[C(.3,3.8,'Lower slowly','breathing in'),('sink',.4,3.2)]),
 B([('feel0',.4)],[('back','plain',.1,.1,.2),('back','real',.1,.1,.5),('back','real',.1,1,1.5),('back','real',1,1,1.),('back','real',1,.1,1.5),('back','real',.1,.1,.2)],[C(.7,4.5,'Feel it here','upper back and sides')]),
 B([('watch0',.4)],[('sag','plain',0,0,.3),('sag','plain',0,1,1.5),('sag','plain',1,1,1.5),('sag','plain',1,0,1.4),('sag','plain',0,0,1.6)],[C(.4,3.2,'Not this','hips sagging',True),('sagging',.4,6.2),C(4.4,6.2,'This','squeeze your glutes')]),
 B([('remember',.1),('key',1.)],[('work','plain',0,0,.6),('work','plain',0,1,1.9),('work','plain',1,1,.9),('work','plain',1,0,2.1),('work','plain',0,0,.2),('work','real',0,0,.6)],[C(1.,5.5,'Body straight','chest to the table'),('straight',1.1,5.5)]),
]
REP=[('work','real',0,1,1.9),('work','real',1,1,.9),('work','real',1,0,2.6),('work','real',0,0,.7)]      # the pull, a moment with his chest at the edge, slowly down, and a moment with his arms straight
REMIND=[('Body straight','chest to the table',.3,5.6,'straight',.4),('Pull up',None,.3,2.7,'rise',.35),('Lower slowly',None,2.8,5.6,'sink',2.9),('Body straight',None,.3,5.6,'straight',.4),None]
SAME={'Body straight':'key','Pull up':'move0','Lower slowly':'move2'}
def rings(m,n):      # a ring on each side of his back, on the muscle itself
    for s in'RL': c=m.at(n+s); r=.022+.03*(1-m.grow(.5)); m.line([c+np.array([np.cos(g),np.sin(g)])*r/m.z for g in np.linspace(0,2*np.pi,40)])
def upper(m): rings(m,'twup')
def lats(m): rings(m,'twlat')
def below(m):      # from the table's edge straight down to his chest
    a,b=m.at('twedge'),m.at('twchest')-[0,.03]; m.dot(a,.012); m.arrow([a+[0,.02],a+[0,.02]+(b-a-[0,.02])*max(.1,m.grow(.7))])
def under_(m,n,f):      # from the floor to just clear of the underside of him
    a=m.at(f); c=m.at(n); c=np.array([a[0],c[1]]); e=m.reach(c,np.array([0.,1.]),.02); return a-[0,.01],np.array([a[0],e[1]])
def up_(m,n,f,down=False):
    a,b=under_(m,n,f); L=a[1]-b[1]; q=[b,a] if down else [a,b]; L>.05 and m.arrow(q,a=min(1.,(L-.05)/.03))
def lift(m): up_(m,'twseat','twfloor')
def rise(m): up_(m,'tws','twfall')
def sink(m): up_(m,'tws','twfall',True)
def straight(m): a,b=m.at('twk'),m.at('tws'); g=m.grow(.5); m.line([b,b+(a-b)*max(.02,g)],w=.0095); m.dot(b,.012); g>.98 and m.dot(a,.012)
def blades(m):      # on each side of his back: from the shoulder blade in to the spine
    for s in'RL': a,b=m.at('twblade'+s),m.at('twspine'+s); v=(b-a)*m.z; v/=np.linalg.norm(v); e=b-v*.012/m.z; m.arrow([e-v*.085/m.z,e-v*.045*(1-m.grow(.6))/m.z],size=.024)
def sagging(m):      # the straight line from his shoulder to his knee; his hips leave it
    a,b,h=m.at('twk'),m.at('tws'),m.at('twh'); g=sm((m.i/m.last-.15)*2.5); m.line([a,b],w=.0095)
    if g>0: m.line([b,h,a],AMBER,.0095,g); m.dot(h,.014,AMBER,g)
    m.dot(a,.012); m.dot(b,.012)
MARKS.update({None:lambda m:None,'upper':upper,'lats':lats,'below':below,'lift':lift,'rise':rise,'sink':sink,'straight':straight,'blades':blades,'sagging':sagging}); ON.update(upper='b',lats='b',straight='bk',sagging='bk',blades='b',below='bk')
