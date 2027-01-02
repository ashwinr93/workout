# The seated leg curl. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
# Every part is shown mirrored (~): he faces the weight stack on the left, under the words' corner. Both his legs do the same, so nothing is lost.
# Parts: 'work' (all of him: legs almost straight and the weights just apart 0, curled under the seat 1), 'first' (the same, from the weights resting), 'fit' (his side: the seat too far back 0, his knee beside the pivot 1), 'pad' (the leg pad half way down his calves 0, just above his ankles 1), 'pin' (the pin half out 0, in 1), 'low' (the thigh pad above his thighs 0, snug on them 1), 'hands' (the first curl, close), 'near' (the backs of his thighs, from below), 'feet' (his lower legs), 'fault' (hips and back coming away from the pads as he curls), 'fix' (away 0, sitting still 1).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.65)],[('work~','real',0,0,.4),('work~','real',0,1,1.9),('work~','real',1,1,.6),('work~','real',1,0,2.),('work~','real',0,0,1.)],[C(2.95,5.6,'Hamstrings','backs of your thighs')]),
 B([('kit',.25),('setup0',2.35)],[('work~','plain',0,0,2.2),('fit~','plain',0,0,.8),('fit~','plain',0,1,1.6),('fit~','plain',1,1,1.4)],[C(.3,2.1,'The machine','a seated leg curl'),C(2.35,3.95,'Seat','slide it to fit you'),('slide',2.5,3.95),C(4.05,5.9,'Knees','in line with the pivot'),('ring',4.4,5.9,'lcpivot',.048)]),
 B([('setup1',.3)],[('pad~','plain',0,0,.5),('pad~','plain',0,1,1.4),('pad~','plain',1,1,1.7)],[C(.3,3.5,'Leg pad','just above your ankles'),('lower',.5,3.4)]),
 B([('setup2',.3)],[('pin~','plain',0,0,.9),('pin~','plain',0,1,1.2),('pin~','plain',1,1,2.8)],[C(.3,4.7,'Start light','pin pushed fully in'),('push',.4,2.2)]),
 B([('setup3',.3)],[('low~','plain',0,0,.7),('low~','plain',0,1,1.8),('low~','plain',1,1,2.6)],[C(.3,4.9,'Thigh pad','lower it until snug'),('press',.5,2.7)]),
 B([('move0',.3),('move1',5.3)],[('hands~','plain',0,0,1.4),('first~','plain',0,0,.2),('first~','plain',0,1,3.1),('first~','plain',1,1,.5),('first~','real',1,1,1.9)],[C(.2,1.35,'Hold','the handles'),('ring',.2,1.35,'lchand',.075),C(1.6,4.8,'Breathe out','curl your heels under'),('down',1.7,4.4),C(5.3,6.9,'Pause','for a moment')]),
 B([('move2',.2),('move3',5.85)],[('work~','plain',1,1,.2),('work~','plain',1,0,2.8),('near~','plain',.35,0,1.1),('near~','plain',0,0,1.6),('feet~','plain',0,0,.5),('feet~','plain',0,.35,1.6),('feet~','plain',.35,0,1.6),('feet~','plain',0,0,.4)],[C(.2,2.9,'Breathe in','and let your legs rise'),('up',.4,2.8),C(3.1,5.6,'Almost straight','knees still a little bent'),('ring',3.5,5.6,'lcknee',.075),C(5.85,9.6,'Feet relaxed',"don't pull your toes up"),('foot',5.9,9.6)]),
 B([('feel0',.3)],[('near~','real',0,0,.3),('near~','real',0,1,2.),('near~','real',1,1,.7),('near~','real',1,0,2.1),('near~','real',0,0,.4)],[C(.3,5.3,'Hamstrings','backs of your thighs')]),
 B([('watch0',.4)],[('fault~','plain',0,1,2.),('fault~','plain',1,1,1.75),('fix~','plain',0,1,1.),('fix~','plain',1,1,2.55)],[C(.5,3.65,'Not this','hips and back moving',True),('away',1.7,3.65),C(4.55,7.1,'This','pad snug, sitting still'),('press',4.1,5.6,.105)]),
 B([('remember',.2),('key',1.1)],[('work~','plain',0,0,.2),('work~','plain',0,1,1.4),('work~','plain',1,1,.3),('work~','plain',1,0,3.3),('work~','plain',0,0,.4)],[C(1.1,5.3,'Slow','on the way back up'),('up',2.,5.1)]),
]
REP=[('work~','real',0,0,.2),('work~','real',0,1,1.6),('work~','real',1,1,.8),('work~','real',1,0,2.9),('work~','real',0,0,.3)]
REMIND=[('Breathe out','curl your heels under',.15,1.9,'down',.2),('Pause','for a moment',1.6,3.,None,1.6),('Breathe in','and let your legs rise',2.6,5.6,'up',2.75),('Slow','on the way back up',2.6,5.6,'up',2.75),None]
SAME={'Breathe out':'move0','Pause':'move1','Breathe in':'move2','Slow':'key'}
def ring(m,n,r,j=None,col=WHITE): c=m.at(n,j); m.line([c+np.array([np.cos(g),np.sin(g)])*r*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)],col)
def slide(m):      # behind the back pad, pushing it the way it is moved
    c=m.at('lcback')+[.04,0]; m.arrow([[min(.905,c[0]+.05+.07*m.grow()),c[1]],c])
def lower(m):      # under the lever, the way the leg pad slides
    q=[np.array(A(m.p)['lcpadout'][i]) for i in(0,-1)]; v=q[1]-q[0]; o=np.array([0,.09]); m.arrow([q[0]+o,q[0]+o+v*max(.25,m.grow(1.4))])
def push(m):      # behind the pin's knob, the way it goes in
    o=m.at('lcpinin'); v=(m.at('lcpin')-o)*m.z; v=v/np.linalg.norm(v)/m.z; c=o-v*.05; m.arrow([c-v*(.06+.05*m.grow(.4)),c])
def press(m,off=.15): c=m.at('lcpost')+[-off,0]; m.arrow([c+[0,-.13],c+[0,-.13+.15*max(.3,m.grow(1.))]])      # ahead of the thigh pad, down
def arc(m,to):      # ahead of his toes, along what is left of their way round
    q=np.array(A(m.p)['lctoe']); c=np.array(A(m.p)['lcpivot'][0]); q=c+(q-c)*1.25; s=q[m.i:] if to else q[:m.i+1][::-1]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s,axis=0)*m.z,axis=1))]
    if L[-1]<.17: return
    t=np.linspace(.1,L[-1],16); m.arrow([(np.interp(x,L,s[:,0]),np.interp(x,L,s[:,1])) for x in t],a=min(1.,(L[-1]-.17)/.05))
def down(m): arc(m,1)
def up(m): arc(m,0)
def foot(m): c=(m.at('lctoe')+m.at('lcheel'))/2; m.line([c+np.array([np.cos(g),np.sin(g)])*.13*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)])
def away(m): ring(m,'lcgap',.08,None,AMBER)      # round the gap that has opened behind his hips
MARKS.update({None:lambda m:None}); MARKS.update(ring=ring,slide=slide,lower=lower,push=push,press=press,up=up,down=down,foot=foot,away=away); ON.update(ring='bk',foot='bk',away='bk')
