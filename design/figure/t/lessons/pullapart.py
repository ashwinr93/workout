# The band pull-apart. Read by lesson.py, which says what B, C, REP, REMIND, SAME and the marks' m are.
# Parts: 'work' (a rep from behind him and to one side, arms ahead 0, pulled apart 1: the view he trains beside), 'near' (the same, his upper back close), 'up' (stood, whole, the band held ahead of his waist 0), 'grip' (the same, his fists and the band, from overhead), 'hold' (his arms raised level with his shoulders 1), 'front' and 'top' (a rep from in front and from overhead), 'shrug' (the mistake: shoulders down 0, up by his ears 1).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.8)],[('work','real',0,0,.3),('work','real',0,1,1.8),('work','real',1,1,.7),('near','real',1,1,2.4),('near','real',1,0,1.6)],[C(3.0,4.,'Rear delts'),('rear',3.05,4.),C(4.1,5.2,'Upper back'),('upper',4.15,5.2)]),
 B([('kit',.35),('setup0',2.1)],[('up','plain',0,0,3.2),('grip','plain',0,0,3.9)],[C(.4,1.9,'Resistance band','a light one'),C(2.1,3.15,'Stand tall'),C(3.25,4.5,'Palms down'),C(4.6,7.,'Hands apart','shoulder-width'),('hands',4.7,7.)]),
 B([('setup1',.2)],[('hold','plain',0,0,.2),('hold','plain',0,1,2.1),('hold','plain',1,1,1.5)],[C(.25,3.7,'Arms straight out','level with shoulders'),('level',.5,3.7)]),
 B([('setup2',.15)],[('hold','plain',1,1,5.1)],[C(.2,1.55,'Brace','your stomach'),('brace',.25,1.55),C(1.7,4.9,'Keep breathing','don’t hold your breath')]),
 B([('move0',.3)],[('front','plain',0,0,.6),('front','plain',0,1,2.5),('front','plain',1,1,1.6)],[C(.4,2.9,'Pull apart','breathing out'),('apart',.5,2.8),C(3.05,4.6,'Arms straight'),('arms',3.15,4.6)]),
 B([('move1',.25)],[('top','plain',.5,1,1.4),('top','plain',1,1,2.)],[C(1.3,3.35,'Stop here','in line with shoulders'),('across',1.4,3.35)]),
 B([('move2',.2)],[('front','plain',1,1,1.7),('front','plain',1,0,2.7),('front','plain',0,0,.4)],[C(.2,1.6,'Hold','a second or two'),C(1.75,4.5,'Slowly back','breathing in'),('back',1.8,4.3)]),
 B([('feel0',.4)],[('near','real',0,1,1.4),('near','real',1,1,3.),('near','real',1,0,1.8)],[C(1.3,2.4,'Feel it here','between the blades'),('blades',1.4,2.4),C(2.5,4.3,'And here','backs of shoulders'),('rear',2.6,4.3)]),
 B([('watch0',.6)],[('shrug','plain',0,0,.8),('shrug','plain',0,1,1.3),('shrug','plain',1,1,1.9),('shrug','plain',1,0,1.1),('shrug','plain',0,0,1.5)],[C(1.7,3.9,'Not this','shoulders to the ears',True),('lift',1.8,3.9,True),C(4.9,6.5,'This','down and back'),('lift',4.9,6.5,False)]),
 B([('remember',.1),('key',1.)],[('near','real',0,0,.5),('near','real',0,1,1.6),('near','real',1,1,1.7),('work','real',1,0,2.5),('work','real',0,0,.5)],[C(1.05,2.,'Light band'),C(2.1,3.75,'Squeeze','your shoulder blades'),('blades',2.2,3.75)]),
]
REP=[('work','real',0,1,1.7),('work','real',1,1,1.2),('work','real',1,0,2.6),('work','real',0,0,.5)]      # apart, held a second, slowly back, and a moment arms ahead
REMIND=[('Arms straight',None,.3,2.6,None,.4),('Squeeze','your shoulder blades',1.5,2.8,'blades',1.6),('Slowly back',None,2.8,5.4,None,2.8)]
SAME={'Arms straight':'move0','Squeeze':'key','Slowly back':'move2'}
def rear(m):      # down on to the back of each shoulder, its head on the muscle itself
    for q,x in(('L',-1),('R',1)): c=m.at('baprear'+q); c=c+(m.at('bape'+q)-c)*.18; v=np.array([x*.25,-1.]); m.arrow([c+v*.13/m.z,c+v*(.04-.025*m.grow(.4))/m.z])
def upper(m):      # up his back to the muscle on each side of his spine
    for q,x in(('L',-1),('R',1)): c=m.at('bapblade'+q); v=np.array([x*.25,1.]); m.arrow([c+v*.17/m.z,c+v*(.07-.03*m.grow(.4))/m.z])
def blades(m):      # on each side of his back: from the shoulder blade in to the spine
    for s in'RL': a,b=m.at('bapblade'+s),m.at('bapspine'+s); b=np.array([b[0],a[1]+.3*(b[1]-a[1])]); v=(b-a)*m.z; v/=np.linalg.norm(v); e=b-v*.012/m.z; m.arrow([e-v*.085/m.z,e-v*.045*(1-m.grow(.6))/m.z],size=.024)
def hands(m):      # how far apart his fists are, from the middle of one to the middle of the other, measured ahead of them
    a,b=m.at('baphR'),m.at('baphL'); o=np.array([0,-.075/m.z[1]]); c=(a+b)/2; g=(.15+.85*m.grow(.5))*1.31; a,b=(c+(q-c)*g+o for q in(a,b)); m.line([a,b]); [m.line([q-[0,.014],q+[0,.014]]) for q in(a,b)]
def level(m):      # shoulder height, there for his arms to come up to
    a,b=(m.at('baps'+s,-1) for s in'RL'); d=(m.at('baphR',-1)-a); g=max(.05,m.grow(.6)); d=d*g*1.35; m.behind(a+[0,0],a+d)
def brace(m):      # round his middle, like a belt
    c=m.at('bapabs'); h=.105/m.z[0]*max(.3,m.grow()); m.line([[c[0]-.02/m.z[0]+h*t,c[1]+.018*(1-t*t)] for t in np.linspace(-1,1,16)],w=.013)
def fists(m,back):      # over the line his arms are pulled out to, the way they go
    for s in'RL': a,b=m.at('baps'+s,-1),m.at('baph'+s,-1); o=np.array([0,-.085/m.z[1]]); g=.06+.34*m.grow(.7); p=lambda t:a+(b-a)*t+o; m.arrow([p(.9),p(.9-g)] if back else [p(.45),p(.45+g)])
def arms(m):      # along each arm, shoulder to fist, over it
    for s in'RL': a,b=m.at('baps'+s),m.at('baph'+s); o=np.array([0,-.075/m.z[1]]); a=a+(b-a)*.28; m.line([a+o,a+(b-a)*max(.1,m.grow())+o])
def across(m):      # from fist to fist, through his shoulders
    a,b=m.at('bapeR'),m.at('bapeL'); c=(a+b)/2; g=max(.1,m.grow()); [m.line([c+(q-c)*.35,c+(q-c)*(.35+1.3*g)]) for q in(a,b)]
def lift(m,bad):      # shoulders going up, or down again
    for q in'RL': c=m.at('acside'+q); g=.075*max(.2,m.grow(.4)); m.arrow([c-[0,.045],c-[0,.045+g]] if bad else [c-[0,.12],c-[0,.12-g]],AMBER if bad else WHITE)
MARKS.update({None:lambda m:None}); MARKS.update(rear=rear,upper=upper,blades=blades,hands=hands,level=level,brace=brace,apart=lambda m:fists(m,False),back=lambda m:fists(m,True),arms=arms,across=across,lift=lift)
ON.update(rear='b',upper='b',blades='b',brace='b',across='b')
