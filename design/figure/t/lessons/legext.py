# The leg extension. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
# Every part is shown mirrored (~): the weight stack to the right, so the words keep their corner. Both his legs do the same, so nothing is lost.
# Parts: 'work' (all of him: the weights just apart 0, legs straight 1), 'lift' (the same, from the weights resting), 'fit' (his side: the back pad too far back 0, his knee beside the pivot 1), 'pad' (his shins: the pad half way down them 0, just above his ankles 1), 'grab' (hands on his thighs 0, on the handles 1), 'knees' (his legs straightening, from in front and above), 'stack' (the weights, close: apart 1, almost touching 0), 'near' (his thighs, from above), 'out' (from in front: legs straightening and rolling out), 'fix' (rolled out 0, kneecaps up 1).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.65)],[('work~','real',0,0,.35),('work~','real',0,1,2.),('work~','real',1,1,1.1),('work~','real',1,0,2.2),('work~','real',0,0,.3)],[C(2.95,5.6,'Quads','front of your thighs'),('muscle',3.,4.6)]),
 B([('kit',.25),('setup0',2.35)],[('lift~','plain',0,0,2.2),('fit~','plain',0,0,.9),('fit~','plain',0,1,1.7),('fit~','plain',1,1,1.8)],[C(.3,2.1,'The machine','a leg extension'),C(2.35,4.1,'Back pad','slide it to fit you'),('slide',2.6,4.1),C(4.2,6.5,'Knees','in line with the pivot'),('ring',4.2,6.5,'lxpivot',.048)]),
 B([('setup1',.3)],[('pad~','plain',0,0,.5),('pad~','plain',0,1,1.4),('pad~','plain',1,1,1.5)],[C(.3,3.3,'Shin pad','just above your ankles'),('lower',.5,3.3)]),
 B([('setup2',.3)],[('grab~','plain',0,0,.7),('grab~','plain',0,1,1.4),('grab~','plain',1,1,2.1)],[C(.3,4.1,'Side handles','to stay in your seat'),('ring',.2,4.1,'lxhand',.08,-1)]),
 B([('setup3',.3)],[('knees~','plain',0,0,.2),('knees~','plain',0,1,1.6),('knees~','plain',1,1,3.)],[C(.3,4.6,'Knees','pointing straight up'),('caps',1.75,4.6)]),
 B([('move0',.3),('move1',3.15)],[('lift~','plain',0,0,.4),('lift~','plain',0,1,2.3),('lift~','plain',1,1,.4),('lift~','real',1,1,2.7)],[C(.3,2.9,'Breathe out','and lift the pad'),('up',.4,2.6),C(3.15,5.6,'Squeeze','your thighs'),('muscle',3.4,5.5)]),
 B([('move2',.2),('move3',2.9)],[('work~','plain',1,1,.2),('work~','plain',1,0,2.4),('stack~','plain',1,0,1.6),('stack~','plain',0,0,1.4)],[C(.2,2.5,'Breathe in','and lower the pad'),('down',.7,2.4),C(2.7,5.4,'Weights','stay apart'),('gap',3.9,5.4)]),
 B([('feel0',.3)],[('near~','real',0,0,.2),('near~','real',0,1,1.6),('near~','real',1,1,.6),('near~','real',1,0,1.6)],[C(.3,3.7,'Quads','front of your thighs')]),
 B([('watch0',.4)],[('out~','plain',0,1,1.9),('out~','plain',1,1,.9),('fix~','plain',0,1,1.),('fix~','plain',1,1,1.8)],[C(.6,2.75,'Not this','legs turning out',True),('feet',1.7,2.8),('caps',3.95,5.4),C(2.95,5.5,'This','knees pointing up')]),
 B([('remember',.2),('key',1.1)],[('work~','plain',0,0,.6),('work~','plain',0,1,1.7),('work~','plain',1,1,.3),('work~','plain',1,0,2.2),('work~','plain',0,0,.2)],[C(1.1,4.7,'Slow and steady','no swinging'),('up',1.1,2.2),('down',3.05,4.5)]),
]
REP=[('work~','real',0,0,.2),('work~','real',0,1,1.6),('work~','real',1,1,.9),('work~','real',1,0,2.5),('work~','real',0,0,.3)]
REMIND=[('Breathe out','and lift the pad',.15,1.8,'up',.2),('Squeeze','your thighs',1.6,3.1,'muscle',1.7),('Breathe in','and lower the pad',2.7,5.2,'down',3.15),('Weights','stay apart',3.3,5.4,'apart',4.5),None]
SAME={'Breathe out':'move0','Squeeze':'move1','Breathe in':'move2','Weights':'move3'}
def ring(m,n,r,j=None): c=m.at(n,j); m.line([c+np.array([np.cos(g),np.sin(g)])*r*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)])
def muscle(m): c=m.at('lxquad'); v=np.array([-.7,-1.])/np.hypot(.7,1.); m.arrow([c+v*.17/m.z,c+v*(.055-.02*m.grow(.4))/m.z])      # from above, onto the near thigh
def slide(m):      # behind the back pad, pushing it the way it is moved
    c=m.at('lxback')+[.03,0]; m.arrow([[min(.915,c[0]+.05+.07*m.grow()),c[1]],c])
def lower(m):      # in front of the shin pad, the way it slides
    q=[np.array(A(m.p)['lxarm'][i]) for i in(0,-1)]; v=q[1]-q[0]; o=np.array([-.1,0]); m.arrow([q[0]+o,q[0]+o+v*max(.25,m.grow(1.4))])
def arc(m,to):      # ahead of his toes, along what is left of their way round
    q=np.array(A(m.p)['lxtoe']); c=np.array(A(m.p)['lxpivot'][0]); q=c+(q-c)*1.16; s=q[m.i:] if to else q[:m.i+1][::-1]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s,axis=0)*m.z,axis=1))]
    if L[-1]<.15: return
    t=np.linspace(.1,L[-1],16); m.arrow([(np.interp(x,L,s[:,0]),np.interp(x,L,s[:,1])) for x in t],a=min(1.,(L[-1]-.15)/.05))
def up(m): arc(m,1)
def down(m): arc(m,0)
def apart(m): ring(m,'lxgap',.062)      # the same gap, seen from the main view
def gap(m):      # one long ring round the gap
    c=m.at('lxgap'); k=1.25-.25*m.grow(.4); m.line([c+np.array([np.cos(g)*.2,np.sin(g)*.055])*k/m.z for g in np.linspace(0,2*np.pi,70)])
def caps(m):      # round each kneecap, which faces up at us
    for n in('lxcap','lxcapL'): ring(m,n,.042)
def feet(m):      # past his toes, on the way they point: out to the sides
    for n in('','L'): a,b=m.at('lxheel'+n),m.at('lxtoe'+n); v=(b-a)*m.z; v=v/np.linalg.norm(v)/m.z; m.arrow([b+v*.055,b+v*(.075+.065*m.grow(.5))],AMBER)
MARKS.update({None:lambda m:None}); MARKS.update(ring=ring,muscle=muscle,slide=slide,lower=lower,apart=apart,up=up,down=down,gap=gap,caps=caps,feet=feet); ON.update(ring='bk',caps='bk',muscle='b',gap='k',apart='k')
