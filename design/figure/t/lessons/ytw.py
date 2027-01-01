# The Y-T-W raises. Read by lesson.py, which says what B, C, REPS, REMIND and the marks' m are. The parts 'y', 't', 'w' and their side views go from his arms hanging (0) to the letter (1); 'set' draws his blades back and down first, 'shrug' is the mistake.
# He starts on the bench with the dumbbells in his hands: how he gets on and off isn't in the text, so it isn't shown.
def _up(p,l,a,h,d): return [(p,l,0,1,a),(p,l,1,1,h),(p,l,1,0,d)]
BEATS=[
 B([('next',.3),('name',1.3),('works',3.9)],[('y','real',0,0,.3),*_up('y','real',.8,.35,.65),*_up('t','real',.8,.35,.65),*_up('w','real',.8,1.2,.7),('w','real',0,0,.3)],[C(.35,2.05,'Y'),('letter',.85,1.55),C(2.15,3.85,'T'),('letter',2.65,3.35),C(3.95,5.05,'W'),('letter',4.45,5.05),C(5.1,5.85,'Rear delts'),('delts',5.15,5.85),C(5.95,6.75,'Upper back'),('land',6.,6.7,'lowL',-.9,.5)]),
 B([('kit',.35),('setup0',3.9)],[('hands','plain',1,1,3.7),('hands','plain',1,0,.9),('hands','plain',0,0,3.1)],[C(.35,1.95,'Adjustable bench'),C(2.05,3.7,'Dumbbells','light, if you like'),('pair',2.1,3.7),C(3.95,7.5,'Bench','raised about halfway'),('tilt',4.8,7.5)]),
 B([('setup1',.3)],[('hands','plain',0,0,5.3)],[C(.3,1.75,'Chest down','on the pad'),('press',.4,1.75),C(1.85,3.3,'Balls of your feet','on the floor'),('balls',1.95,3.3),C(3.4,5.2,'Arms hanging','straight down'),('hang',3.5,5.2)]),
 B([('setup2',.3)],[('hands','plain',0,0,3.7)],[C(.3,3.5,'Head in line','chin slightly tucked'),('spine',.5,3.5)]),
 B([('move0',.3)],[('y','plain',0,0,.4),('y','plain',0,1,2.),('y','plain',1,1,.9),('y','real',1,1,2.4),('y','real',1,0,1.4)],[C(.3,3.4,'Y','forward, thumbs up'),('letter',1.7,3.2),C(3.7,6.2,'Lower trapezius','the Y works it most'),('low',3.9,5.8)]),
 B([('move1',.3)],[('t','plain',0,0,.3),('t','plain',0,1,1.9),('t','plain',1,1,.7),('thumb','plain',1,1,3.9)],[C(.3,2.8,'T','sideways, thumbs up'),('letter',1.6,2.8),C(3.3,6.6,'Thumbs up','more shoulder room'),('thumb',3.6,6.6)]),
 B([('move2',.3)],[('w','plain',0,0,.3),('w','plain',0,1,1.9),('w','plain',1,1,1.7),('w','plain',1,0,1.)],[C(.3,3.9,'W','elbows bent and back'),('letter',1.6,3.9)]),
 B([('move3',.3)],[('sidet','plain',0,0,.3),*_up('sidet','plain',1.7,2.2,1.6),('sidet','plain',0,0,.1)],[C(.3,5.7,'Chest','stays on the pad'),('press',.6,5.7)]),
 B([('move4',.3)],[('sidey','plain',0,0,.2),*_up('sidey','plain',1.9,1.2,2.)],[C(.3,1.45,'Breathe out','as you lift'),C(1.55,3.25,'No higher','than level with your body'),('level',1.7,3.25),C(3.35,5.1,'Lower','slowly')]),
 B([('rep',.2)],[*_up('y','plain',.75,.25,.65),*_up('t','plain',.75,.25,.65),*_up('w','plain',.75,.25,.65)],[C(.2,4.5,'Y, then T, then W','one letter at a time')]),
 B([('feel0',.3)],[('t','real',0,0,.2),*_up('t','real',1.2,1.4,.9)],[C(.6,3.3,'Upper back','around the blades'),('round',.9,2.9)]),
 B([('watch0',.3)],[('shrug','plain',0,0,.3),('shrug','plain',0,1,1.5),('shrug','plain',1,1,1.2),('shrug','plain',1,0,.9),('set','plain',0,1,2.4),('set','plain',1,1,.8)],[C(1.,3.5,'Not this','shoulders by the ears',True),('ears',1.5,3.2),C(3.95,6.9,'This','blades back and down'),('down',4.05,5.5)]),
 B([('remember',.1),('key',1.)],[('hands','plain',1,1,2.6),('y','real',0,0,.6)],[C(1.,2.5,'Light dumbbells'),('pair',1.05,2.5)]),
]
def _rep(p): return [(p,'real',0,0,.3),*_up(p,'real',1.4,.8,2.),(p,'real',0,0,.3)]      # hanging, up, still for a moment, slowly down
REPS=[_rep(p) for p in'yyttww']      # two of each letter, in the order he does them; hanging each time the letter changes, so it joins the lesson and itself
REMIND=[('Y','forward, thumbs up',.15,2.8,'letter',1.1),('Y','level with your body',.15,2.8,'letter',1.1),('T','sideways, thumbs up',.15,2.8,'letter',1.1),('T','level with your body',.15,2.8,'letter',1.1),('W','elbows bent and back',.15,2.8,'letter',1.1),('Light dumbbells',None,.15,2.8,'pair',1.4)]
SAME={'Y':'move0','T':'move1','W':'move2','Light dumbbells':'key'}
def letter(m):      # the letter his arms make, drawn over them: hand to spine to hand, and for the Y and the T on down his back; it goes with his arms
    n=m.p[-1] if m.p in('sidey','sidet') else m.p; c=m.at('mid'); r=[]
    if n=='t': c=(m.at('shoR')+m.at('shoL'))/2
    for s in'RL': w=m.at('hand'+s); r.append([c,m.at('elb'+s),w] if n=='w' else [c,m.at('sho'+s),w] if n=='t' else [c,w])
    for q in r: m.line(q,w=.012)
    if n!='w': m.line([c,c+(m.at('tail')-c)],w=.012)
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.15/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def delts(m): c=m.at('deltR'); v=np.array([.75,.66]); m.arrow([c+v*.15/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # onto the back of the near shoulder, from below his arm
def low(m):      # onto the lower part of the red, either side of his spine, from below
    for s,x in(('R',.5),('L',-.35)): c=m.at('low'+s); v=np.array([x,.9]); v/=np.linalg.norm(v); m.arrow([c+v*.13/m.z,c+v*(.030-.03*m.grow(.4))/m.z])
def around(m):      # onto the muscles by each shoulder blade
    for s,x,y in(('R',.75,.66),('L',-.9,.55)): c=m.at('back'+s); v=np.array([x,y]); v/=np.linalg.norm(v); m.arrow([c+v*.17/m.z,c+v*(.05-.03*m.grow(.4))/m.z])
def pair(m):      # a ring round each dumbbell
    for s in'RL': c=m.at('w'+s); m.line([c+np.array([np.cos(g),np.sin(g)])*.062*(1.25-.25*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,50)])
def tilt(m):      # how far the bench's back is raised: level, the pad's own line, and the angle between them, drawn just under the pad
    v=m.at('crv'); m.line([v,m.at('crh')],a=.75); m.line([v,m.at('crp')]); m.line([v+(m.at(f'cra{i}')-v)*.5 for i in range(9)],w=.006); m.P.text(v+(m.at('cra2')-v)*.80+[0,-.02],'45°',size=.04,anchor='m',a=m.a)
def press(m):      # where his chest and stomach lie on the pad
    a,b=m.at('padA'),m.at('padB'); a,b=(b,a) if a[1]>b[1] else (a,b); g=m.grow(.5); b=a+(b-a)*.62; c=(a+b)/2; m.line([c+(a-c)*g,c+(b-c)*g],w=.011)
def balls(m): m.dot(m.at('ballR'))
def hang(m): a,b=m.at('shoR'),m.at('wR'); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)      # his arm straight down from its shoulder
def spine(m):      # one line from his hips along his back and through his head
    a,b,c=m.at('lineH'),m.at('lineS'),m.at('skull'); g=m.grow(.6); m.line([a,a+(b-a)*g]); m.line([b,b+(c-b)*g]) if g>.5 else None; m.dot(a,.010); m.dot(c,.012)
def level(m):      # the line of his body, run on past his head: his arm comes up to it and no further
    a,b=m.at('lineH'),m.at('on'); m.line([a,a+(b-a)*max(.03,m.grow(.7))])
def thumb(m): c=m.at('fistL')+[-.008,-.004]; t=m.at('fistL')+[-.008,-.10]; m.arrow([t,t-[0,.05+.06*m.grow()]]); m.line([c+np.array([np.cos(g),np.sin(g)])*.056*(1.25-.25*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,50)])      # a ring round his hand, the thumb at the top of the handle, and a short arrow up over it
def ears(m):      # his shoulders going up toward his ears
    for s in'RL': a,b=m.at('top'+s),m.at('ear'+s); d=np.array([.028*(1 if s=='R' else -1),0.]); u=(m.at('mid')-m.at('tail'))*m.z; u/=np.linalg.norm(u); m.arrow([a+d+u*.02/m.z,a+d+u*.12/m.z],AMBER)
def down(m):      # each shoulder blade in toward the other and down his back
    c=m.at('mid'); u=(m.at('tail')-c)*m.z; u/=np.linalg.norm(u)
    for s in'RL': p=m.at('back'+s); v=(m.at('back'+('L' if s=='R' else 'R'))-p)*m.z; v/=np.linalg.norm(v); d=v*.55+u*.85; d/=np.linalg.norm(d); q=p-v*.03/m.z; m.arrow([q-d*.05/m.z,q+d*(.02+.05*m.grow(.6))/m.z])
MARKS.update({None:lambda m:None,'letter':letter,'land':land,'delts':delts,'low':low,'round':around,'pair':pair,'tilt':tilt,'press':press,'balls':balls,'hang':hang,'spine':spine,'level':level,'thumb':thumb,'ears':ears,'down':down}); ON.update(thumb='bk',letter='bk',land='bk',delts='bk',low='bk',round='bk',pair='bk',tilt='bk',press='bk',balls='b',hang='bk',spine='bk',level='bk',ears='b',down='b')
