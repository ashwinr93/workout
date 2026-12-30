# The doorway chest stretch, a timed hold without sides: the lesson, getting in, and the hold itself. Read by lesson.py, which says what B, C, GETIN, REP, REMIND, SAME and the marks' m are.
# Parts, from in front: 'arms' (his arms hanging, then both forearms on the frame), 'foot' (one foot goes through), 'go' (the lean), 'work' (one breath in, in the stretch), 'near' (the same, close on his chest). From behind: 'hands', 'lean', 'held' are 'arms', 'go', 'work'. 'step' is 'foot' from further round. 'roll' is the mistake, from behind and close: his shoulders rolled forward (1); 'open' is a breath in from there, his shoulder blades back.
# The red comes and goes only while the camera stands still.
BEATS=[
 B([('next',.3),('name',1.3),('works',2.95)],[('foot','real',0,1,2.),('go','real',0,1,2.4),('work','real',0,1,1.6),('work','real',1,.6,.6)],[C(3.1,6.1,'Chest','both sides'),('chest',3.3,6.1)]),
 B([('kit',.35),('setup0',2.1)],[('hands','plain',0,0,2.2),('hands','plain',0,1,2.5),('hands','plain',1,1,2.4)],[C(.35,1.9,'A doorway'),C(2.1,6.9,'Forearms flat','elbows shoulder high'),('point',4.6,6.9,'dwelR',.75,1.)]),
 B([('setup1',.3)],[('step','plain',0,0,.4),('step','plain',0,1,2.6),('step','plain',1,1,2.8)],[C(.4,5.6,'One foot in front','your arms stay put'),('stepped',.8,5.4)]),
 B([('move0',.3)],[('lean','plain',0,0,.3),('lean','plain',0,1,3.6),('lean','plain',1,1,1.)],[C(.4,4.7,'Lean gently','until you feel it'),('lean',.5,4.5)]),
 B([('move1',.3)],[('held','plain',0,1,1.5),('held','plain',1,0,1.8)],[C(.3,3.2,'Stay upright','look straight ahead'),('upright',.4,3.2)]),
 B([('feel0',.6)],[('near','plain',0,0,.5),('near','real',0,0,.5),('near','real',0,1,1.7),('near','real',1,0,2.)],[C(.7,4.6,'Feel it here','across your chest'),('chest',.9,4.5)]),
 B([('watch0',.4)],[('open','plain',0,0,.7),('roll','plain',0,1,1.7),('roll','plain',1,1,1.4),('roll','plain',1,0,1.4),('open','plain',0,0,.9),('near','plain',0,0,.3),('near','real',0,1,1.8)],[C(.7,3.8,'Not this','shoulders rolled forward',True),('rolled',.9,3.8),C(4.6,8.,'This','shoulder blades back')]),
 B([('remember',.2),('key',1.1)],[('work','plain',0,0,.7),('work','real',0,1,2.),('work','real',1,0,2.3),('work','real',0,0,.2)],[C(1.1,4.8,'Gentle stretch','no shoulder pain')]),
]
# getting in, silent: from standing with his hands free to the first picture of the hold, at a pace to follow
GETIN=[('arms','plain',0,0,.4),('arms','plain',0,1,2.8),('arms','plain',1,1,.9),('foot','plain',0,1,2.5),('foot','plain',1,1,.5),('go','plain',0,1,3.5),('work','real',0,0,1.4)]
GETWORDS=[('Forearms flat','elbows shoulder high',.4,4.),('One foot in front',None,4.2,6.7),('Lean gently','until you feel it',7.,11.4)]
REP=[('work','real',0,1,2.6),('work','real',1,0,3.2),('work','real',0,0,.2)]      # one breath, a little longer out than in; starts and ends breathed out
REMIND=[('Shoulders back','not rolled forward',.6,5.4,None,0),None,('Gentle stretch','no shoulder pain',.6,5.4,None,0),None]
SAME={'Shoulders back':'watch0','Gentle stretch':'key','Forearms flat':'setup0','One foot in front':'setup1','Lean gently':'move0'}
def chest(m):      # an arrow up to the outer edge of each half of his chest
    for s,sg in(('R',-1),('L',1)): c=m.at('dwch'+s); v=np.array([sg*.75,.9]); v/=np.linalg.norm(v); m.arrow([c+v*.16/m.z,c+v*(.05-.025*m.grow(.4))/m.z])
def stepped(m): a,b=m.at('dwgo0',0),m.at('dwgo1',0); m.arrow([a,a+(b-a)*(.35+.65*m.grow(1.6))])      # on the floor beside the foot that steps
def lean(m): m.arrow([m.at('dwbk0',0),m.at('dwbk1')])      # behind his back, from where he was: it grows as far as he goes
def upright(m): a,b=m.at('dwup0',0),m.at('dwup1',0); m.line([a,a+(b-a)*max(.05,m.grow(.6))])      # straight up behind him
@functools.lru_cache(None)
def clear_of(p):      # level with his shoulder blades: how far across the picture stays open behind his back, whatever he does in the parts the mistake is made of
    y=A('roll')['dwsh'][0][1]; x=1.
    for q in('roll','open'):
        for i in range(len(files(q))): T=taken(q,i); c=np.where(T[round((y-.04)*len(T)):round((y+.04)*len(T))].any(0))[0]; x=min(x,c[0]/T.shape[1]) if len(c) else x
    return x-.03,y
def rolled(m): x,y=clear_of(0); a,b=np.array([[x-.15,y],[x,y]]); m.arrow([a,a+(b-a)*(.35+.65*m.grow(1.2))],AMBER)      # behind his upper back, the way his shoulders go. The way back has no arrow: it read as 'step back' (a fresh viewer)
MARKS.update({None:lambda m:None,'chest':chest,'stepped':stepped,'lean':lean,'upright':upright,'rolled':rolled}); ON.update(chest='b')
