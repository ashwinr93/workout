# Tibialis raises, his bottom against a wall: the lesson and one steady rep. Read by lesson.py, which says what B, C, REP, REMIND, SAME and the marks' m are.
# Parts: 'work' (one rise, all of him: 0 feet flat, 1 toes up), 'near' (the same from closer, his hands, shins and feet), and side on, along the wall's face: 'set' (stood a step in front of the wall, then his bottom back on it), 'hinge' (forward a little, hands to his thighs), 'step' (closer; one foot after the other nearer the wall), 'swing' (the mistake: 1 is his hips off the wall and his toes flung up), 'right' (one rise from there). 'into' and 'turn' move the camera while he stands still.
FLING=[(0,1,.3),(1,0,.3),(0,1,.3),(1,0,.3),(0,1,.3),(1,1,.9),(1,0,.35)]
BEATS=[
 B([('next',.3),('name',1.3),('works',2.95)],[('work','real',0,0,.5),('work','real',0,1,1.6),('work','real',1,1,1.4),('work','real',1,0,1.9),('work','real',0,0,.5)],[C(3.1,5.5,'Shins'),('point',3.2,5.4,'tbshinL',-1.,-.35)]),
 B([('kit',.3),('setup0',2.)],[('set','plain',0,0,1.8),('set','plain',0,1,2.2),('set','plain',1,1,2.8)],[C(.4,1.8,'A wall','behind you'),C(2.1,4.2,'Bottom back','against the wall'),('back',3.2,4.2),C(4.4,6.6,'Feet a step out','from the wall'),('out',4.5,6.6)]),
 B([('setup1',.3)],[('hinge','plain',0,1,2.8),('hinge','plain',1,1,1.1)],[C(.5,2.,'Hinge','forward a little'),C(2.2,3.9,'Hands rest','above the knees'),('point',2.7,3.8,'tbhandL',-1.,.35)]),
 B([('setup2',.3)],[('hinge','plain',1,1,2.6)],[C(.4,2.5,'Legs straight','or nearly'),('point',.6,2.5,'tbknee',-1.,.45)]),
 B([('setup3',1.)],[('into','plain',0,1,1.2),('step','plain',0,1,2.2),('step','plain',1,1,.7),('step','plain',1,0,2.2),('step','plain',0,0,.7)],[C(1.2,3.8,'Nearer','is easier'),('out',1.4,3.8),C(4.1,6.7,'Further out','is a bigger range'),('out',4.3,6.7)]),
 B([('move0',.9)],[('turn','plain',0,1,1.3),('near','plain',0,0,1.4),('near','plain',0,1,1.9),('near','plain',1,1,.9)],[C(1.3,2.6,'Heels down'),('point',1.4,2.5,'tbheel',1.,-.6),C(2.8,5.4,'Toes up','toward your shins'),('path',2.7,4.5,1)]),
 B([('move1',.2)],[('near','plain',1,0,1.4),('near','plain',0,1,1.5),('near','plain',1,1,.7)],[C(.4,3.4,'Only ankles','knees, hips still'),('point',.5,3.4,'tbankL',-1.,-.6)]),
 B([('move2',.2)],[('near','plain',1,1,1.4),('near','plain',1,0,2.1),('near','plain',0,0,.4)],[C(.3,1.5,'Pause','at the top'),('held',.3,1.4),C(1.7,3.8,'Back down','to the floor'),('path',1.4,3.5,0)]),
 B([('feel0',.6)],[('near','plain',0,0,.2),('near','real',0,0,.4),('near','real',0,1,1.5),('near','real',1,1,1.2),('near','real',1,0,1.3),('near','plain',0,0,.4)],[C(.8,2.6,'Front of shins'),('point',.9,2.6,'tbshinL',-1.,-.35),C(2.8,4.4,'Tops of feet'),('point',2.8,4.2,'tbtopL',-.6,-1.)]),
 B([('watch0',.4)],[('right','plain',0,0,.35),*(('swing','plain',a,b,s) for a,b,s in FLING),('right','plain',0,0,.45),('right','plain',0,1,2.1),('right','plain',1,1,1.3)],[C(.3,3.3,'Not this','from the hips',True),('gap',.4,3.1),C(3.4,6.9,'This','hips stay still'),('there',3.5,6.8)]),
 B([('remember',.1),('key',1.)],[('near','plain',0,0,.7),('near','plain',0,1,1.6),('near','plain',1,1,.7),('near','plain',1,0,2.2),('near','plain',0,0,.5)],[C(1.,2.7,'Toes high'),('path',.8,2.6,1),C(2.9,5.3,'Lower slowly'),('path',3.,5.2,0)]),
]
REP=[('near','real',0,1,1.7),('near','real',1,1,1.3),('near','real',1,0,2.3),('near','real',0,0,.7)]      # up, a pause at the top, slowly down, and a moment with the feet flat, so nothing swings
REMIND=[('Toes high',None,.3,2.9,'path',.2,1),None,('Pause','at the top',1.6,3.3,'held',1.7),None]
SAME={'Toes high':'key','Pause':'move2'}
EVEN=('step',)
def way(m): q=np.array(A(m.p)['tbtoeL']); return q      # where the far foot's toes go, a little beyond them, over the whole part
def path(m,up):      # what is left of the toes' way, up or down
    q=way(m); q=q[m.i:] if up else q[:m.i+1][::-1]; n=np.linalg.norm(np.diff(q,axis=0)*m.z,axis=1).sum(); n>.05 and m.arrow(q[np.round(np.linspace(0,len(q)-1,min(len(q),14))).astype(int)],a=min(1.,(n-.05)/.03))
def out(m):      # level along the floor, from his heel to the foot of the wall
    a,b=m.at('tbbase'),m.at('tbheel'); a=np.array([a[0],b[1]]); d=(b-a)*m.z; d=d/np.linalg.norm(d); a,b=a+d*.012/m.z,b-d*.016/m.z; g=m.grow(.3); m.line([b,b+(a-b)*max(.05,g)]); c=np.array([-d[1],d[0]])*.018/m.z; m.line([b-c,b+c]); g==1 and m.line([a-c,a+c])
def gap(m):      # between his bottom and the wall: how far he has come off it
    a,b=m.at('tbbum')+[.016,0],m.at('tbwall')-[.008,0]
    if b[0]-a[0]>.02: b=np.array([b[0],a[1]]); c=np.array([0,.02])/m.z; m.line([a,b],AMBER); m.line([a-c,a+c],AMBER); m.line([b-c,b+c],AMBER)
def back(m): c=m.at('tbbum')-[.012,0]; m.arrow([c-[.15,0],c-[.06*(1-m.grow(.5)),0]])      # through his hips, back to the wall
def there(m): c=m.at('tbbum')-[.012,0]; m.line([c+np.array([np.cos(g),np.sin(g)])*.045*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)])      # a ring where his bottom meets the wall, which stays there
def held(m):      # a ring that closes while he stays up
    c=np.array([.27,.50]); r=.045; p=lambda g:c+np.array([np.sin(g),-np.cos(g)])*r/m.z; m.line([p(g) for g in np.linspace(0,2*np.pi,60)],a=.28); k=min(1.,m.x/1.1); k>.01 and m.line([p(g) for g in np.linspace(0,2*np.pi*k,60)],w=.0125)
MARKS.update({None:lambda m:None,'path':path,'out':out,'gap':gap,'held':held,'back':back,'there':there}); ON.update(back='bk',there='bk')
