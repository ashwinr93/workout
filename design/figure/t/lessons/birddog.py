# The bird dog. Read by lesson.py, which says what B, C, REPS, REMIND and the marks' m are. repA and side: one arm and the opposite leg, from the mat (0) to reached out, level with his body (1); repB, sideB and open: the other two. repA and repB are seen from straight behind and above. They take turns, since every rep swaps.
GLU,DELT,ABS=(-1.,-.45),(.35,-1.),(.25,1.)      # the way each muscle's arrow comes in
BEATS=[
 B([('next',.3),('name',1.3),('works',2.57)],[('side','real',0,0,0.36),('side','real',0,1,2.04),('side','real',1,1,0.36),('repA','real',1,1,1.42),('repA','real',1,0,1.42)],[C(2.87,4.05,'Lower back'),('beside',2.97,4.05,'loin'),C(4.10,5.40,'Glutes'),('beside',4.15,4.95,'gluL')]),
 B([('setup0',.7)],[('on','plain',0,0,.4),('on','plain',0,1,2.3),('on','plain',1,1,3.)],[C(.5,2.4,'On all fours','on a mat'),C(2.45,3.75,'Hands','under your shoulders'),('above',2.75,3.75,'sho','wri'),C(3.8,5.5,'Knees','under your hips'),('above',3.8,5.5,'hip','knee')]),
 B([('setup1',.4)],[('brace','plain',0,1,1.),('brace','real',1,1,3.7)],[C(.4,4.5,'Brace','your stomach'),('land',1.4,4.5,'abs',*ABS)]),
 B([('setup2',.4)],[('neck','plain',0,1,1.),('neck','plain',1,1,3.2)],[C(.4,2.2,'Look down','at the floor'),('look',1.1,2.2),C(2.3,4.1,'Neck','in line with your back'),('nape',2.4,4.1)]),
 B([('move0',.3),('move1',4.3)],[('side','plain',0,0,.4),('side','plain',0,1,3.3),('side','plain',1,1,5.4)],[C(.3,4.1,'Reach','opposite arm and leg'),('reach',.5,3.6),C(4.3,9.,'In line','arm, body and leg'),('level',4.5,9.)]),
 B([('move2',.1)],[('side','plain',1,1,1.3),('side','plain',1,0,2.3),('side','plain',0,0,.2)],[C(.1,1.3,'Hold','for a moment'),C(1.4,3.7,'Lower them','slowly')]),
 B([('rep',.3)],[('sideB','plain',0,1,1.8),('sideB','plain',1,1,.4),('sideB','plain',1,0,1.5),('side','plain',0,1,1.8),('side','plain',1,1,.6)],[C(.3,5.9,'Switch','to the other arm and leg each time'),('pair',.4,5.9)]),
 B([('feel0',.4)],[('feel','real',0,0,1.5),('feel','real',0,1,.7),('feel','real',1,1,2.6)],[C(.4,1.7,'Glute'),('land',.5,1.5,'gluL',*GLU),C(1.8,3.,'Shoulder'),('land',2.15,3.,'deltR',*DELT),C(3.1,4.7,'Stomach'),('land',3.15,4.7,'abs',*ABS)]),
 B([('watch0',.6)],[('side','plain',0,1,1.6),('sag','plain',0,0,.1),('sag','plain',0,1,1.5),('sag','plain',1,1,1.7),('sag','plain',1,0,1.2),('sag','plain',0,0,2.6)],[C(2.1,4.9,'Not this','lower back sagging',True),('sagging',1.7,6.),C(5.4,8.6,'This','back still, leg in line'),('level',6.2,8.6)]),
 B([('remember',.1),('key',1.)],[('repB','plain',0,0,.5),('repB','plain',0,1,2.3),('repB','plain',1,1,.9),('repB','plain',1,0,1.9)],[C(1.,5.4,'Hips level',"don't twist"),('hips',1.,5.4)]),
]
def _rep(p): return[(p,'real',0,0,.3),(p,'real',0,1,2.3),(p,'real',1,1,1.3),(p,'real',1,0,2.),(p,'real',0,0,.2)]      # reach, hold for a moment, slowly back
REPS=[_rep(p) for p in('side','sideB','repA','repB','side','sideB')]      # the side leads, since it is the view people copy; two from behind, where level hips show. He is back on the mat each time the view changes, and the loop starts and ends from the side, so it joins
H_=('Hips level',"don't twist",.3,5.7,'hips',.3)
REMIND=[('Reach','opposite arm and leg',.3,2.9,'reach',.4),('Switch','to the other arm and leg each time',.3,5.7,'pair',.4),H_,H_,('In line','arm, body and leg',1.8,4.4,'level',2.2),('Lower them','slowly',3.8,6.,None,0)]
SAME={'Hips level':'key','Reach':'move0','In line':'move1','Lower them':'move2','Switch':'rep'}
def sides(m): return 'RL' if m.p in('repB','sideB','open') else 'LR'      # the arm and the leg that move
def ahead(m,n,gap,least=.05):      # an arrow along what is left of its way out
    q=np.array(A(m.p)[n])[m.i:]; x_=np.abs(q[:,0]-.5)>.39; q=q[:x_.argmax()] if x_.any() else q; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q*m.z,axis=0),axis=1))] if len(q)>1 else np.zeros(1)
    if l[-1]-gap<least: return
    m.arrow([[np.interp(x,l,q[:,j]) for j in(0,1)] for x in np.linspace(gap,l[-1],24)],a=min(1.,(l[-1]-gap-least)/.03))
def reach(m): h,f=sides(m); ahead(m,'hand'+h,.07); ahead(m,'heel'+f,.05)
def beside(m,n):      # an arrow from the left at the height of a muscle, which stops just clear of him: seen from behind, his own shape would hide where its head ends
    c=(m.at('loinL',m.last)+m.at('loinR',m.last))/2+[-.018,.014] if n=='loin' else m.at(n,m.last)
    if n=='loin': g=.03*(1-m.grow(.4)); return m.arrow([[c[0]-.17-g,c[1]],[c[0]-g,c[1]]])      # the lowest of the muscle beside his spine is well inside his shape: the head goes on to it
    b=np.asarray(body(m.p,m.last))>128; h,w=b.shape; y=round(c[1]*h); r=round(.03*h); x=np.where(b[y-r:y+r].any(0))[0].min()/w-.028; g=.03*(1-m.grow(.4)); m.arrow([[x-.14-g,c[1]],[x-g,c[1]]])
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.15/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
def above(m,a,b): p,q=m.at(a+'R'),m.at(b+'R'); m.line([p,q]); m.dot(p,.012); m.dot(q,.012)      # the near shoulder over its hand, the near hip over its knee
def look(m): e,g=m.at('eye'),m.at('gaze'); m.arrow([e+(g-e)*.22,e+(g-e)*(.3+.62*m.grow(.5))])      # from his eyes to the floor
def nape(m): a,b=m.at('hipR'),m.at('bdhead'); g=max(.03,m.grow(.5)); m.line([a,a+(b-a)*g],w=.0095); m.dot(a,.012); m.dot(b,.012,a=g)      # hips, shoulders and head in one line
def level(m): h,f=sides(m); a,b=m.at('ank'+f),m.at('wri'+h); g=max(.03,m.grow(.5)); c=(a+b)/2; m.line([c+(a-c)*g,c+(b-c)*g],w=.0095); m.dot(a,.012,a=g); m.dot(b,.012,a=g)      # arm, back and leg in one line
def hips(m): a,b=m.at('levR'),m.at('levL'); c=(a+b)/2; g=max(.03,m.grow(.5)); m.line([c+(a-c)*g,c+(b-c)*g],w=.0095); m.dot(a,.012,a=g); m.dot(b,.012,a=g)      # a line laid across the back of his hips, which stays level
def pair(m):      # a ring round the hand and the foot that go
    h,f=sides(m)
    for c in(m.at('hand'+h)*1.4-m.at('wri'+h)*.4,m.at('ank'+f)*1.15-m.at('knee'+f)*.15): r=.055*(1.3-.3*m.grow(.4)); c=np.clip(c,.085+r/m.z,.915-r/m.z); m.line([c+np.array([np.cos(g),np.sin(g)])*r/m.z for g in np.linspace(0,2*np.pi,50)])
def sagging(m):      # the straight line of his back stays where it was; his lower back leaves it
    q=[np.array(A('sag')[n]) for n in('bdtail','bdwaist','bdtop')]; i=m.i if m.p=='sag' else 0; up=np.array([0,-.012]); a,b=q[0][0]+up,q[2][0]+up; m.line([a+(a-b)*.1,b])
    g=sm((i/(len(q[0])-1)-.25)*2.5) if m.p=='sag' else 0.
    if g>0: c=q[1][i]; x=(c[0]-a[0])/(b[0]-a[0]); m.arrow([[c[0],a[1]+(b[1]-a[1])*x+.008],c+[0,-.004]],AMBER,.0095,g,.022)
MARKS.update({None:lambda m:None}); MARKS.update(reach=reach,land=land,beside=beside,above=above,look=look,nape=nape,level=level,hips=hips,pair=pair,sagging=sagging); ON.update(beside='b',reach='b',land='b',above='b',look='b',nape='b',level='b',hips='b',pair='b',sagging='b')
