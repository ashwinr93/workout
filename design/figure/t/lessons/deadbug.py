# The dead bug. Read by lesson.py, which says what B, C, REPS, REMIND and the marks' m are. repA: one arm and the opposite leg, from straight up (0) to hovering (1); repB: the other two. They take turns all through, since every rep swaps.
# Every part is shown mirrored (~): his head and arms to the right, so the words keep their corner over his feet.
BEATS=[
 B([('next',.4),('name',1.4),('sets',3.2),('target',4.4),('rest',5.95)],[('repB~','plain',0,0,.9),('repB~','plain',0,1,2.),('repB~','plain',1,1,.5),('repB~','plain',1,0,1.6),('repA~','plain',0,1,1.9),('repA~','plain',1,1,.4),('repA~','plain',1,0,1.6)]),
 B([('works',.35)],[('repB~','real',0,0,.5),('repB~','real',0,1,1.8),('repB~','real',1,1,.8),('repB~','real',1,0,1.6)],[C(.5,4.2,'Abs','the front of your stomach'),('land',.9,4.2,'abs',.12,-1.)]),
 B([('setup0',.35)],[('sit~','plain',0,0,.6),('sit~','plain',0,1,2.8),('sit~','plain',1,1,1.5)],[C(.35,2.4,'Lie back','on a mat'),C(2.5,4.8,'Arms up','straight above your shoulders'),('over',3.5,4.8)]),
 B([('setup1',.3)],[('feet~','plain',0,0,.4),('feet~','plain',0,1,2.8),('feet~','plain',1,1,2.4)],[C(.3,2.9,'Feet up','one at a time'),C(3.,5.5,'Knees','over your hips, at a right angle'),('square',3.4,5.5)]),
 B([('setup2',.3)],[('brace~','plain',0,1,1.),('brace~','real',1,1,3.),('brace~','plain',1,0,1.)],[C(.4,4.8,'Brace','your stomach'),('land',1.3,3.9,'abs',.12,-1.)]),
 B([('move0',.3),('move1',5.2)],[('repA~','plain',0,0,.4),('repA~','plain',0,1,4.4),('dip~','plain',0,1,1.),('dip~','plain',1,1,2.7)],[C(.3,5.,'Slowly','one arm back, the opposite leg straight'),('reach',.5,4.6),C(5.2,8.4,'Stop','just above the floor'),('hover',5.9,8.4)]),
 B([('move2',.2)],[('dip~','plain',1,1,1.4),('low~','plain',1,0,2.1),('rise~','plain',0,1,1.)],[C(.2,1.4,'Pause','for a breath'),C(1.5,3.9,'Bring them back')]),
 B([('move3',.3)],[('repB~','plain',0,1,2.3),('repB~','plain',1,1,.6),('repB~','plain',1,0,2.),('repB~','plain',0,0,.2)],[C(.3,4.8,'Keep breathing','all the way through')]),
 B([('rep',.3)],[('repA~','plain',0,1,1.7),('repA~','plain',1,1,.4),('repA~','plain',1,0,1.4),('repB~','plain',0,1,1.9),('repB~','plain',1,1,1.)],[C(.3,6.2,'Switch','to the other arm and leg each time'),('pair',.4,6.2)]),
 B([('feel0',.6)],[('repB~','real',1,1,2.6),('repB~','real',1,0,1.8)],[C(.4,4.1,'Stomach muscles','holding your trunk still'),('land',.7,4.1,'abs',.12,-1.)]),
 B([('watch0',1.)],[('repA~','plain',0,0,1.)]+[(p,'plain',a,b,.36) for p in('repA~','repB~')*2 for a,b in((0,1),(1,0))]+[('repA~','plain',0,0,.5),('repA~','plain',0,1,2.8),('repA~','plain',1,1,.5),('repA~','plain',1,0,2.)],[C(1.1,4.3,'Not this','rushing',True),('rush',1.,4.3),C(4.4,9.5,'This','slowly, in control'),('reach',4.6,7.1)]),
 B([('remember',.1),('key',1.)],[('rise~','plain',1,0,1.),('low~','plain',0,1,2.2),('low~','plain',1,1,1.3),('low~','plain',1,0,1.9),('rise~','plain',0,1,1.)],[C(1.,6.3,'Lower back','stays on the floor'),('loin',1.,6.3)]),
]
def _rep(p): return[(p,'real',0,0,.3),(p,'real',0,1,2.3),(p,'real',1,1,1.4),(p,'real',1,0,1.8),(p,'real',0,0,.2)]      # slowly out, a pause for a breath, back
REPS=[_rep('repB~'),_rep('repA~')]      # an even number of them, so the loop joins itself and the sides still take turns
REMIND=[('Slowly','one arm back, the opposite leg straight',.2,3.,'reach',.4),('Hover','just above the floor',1.6,4.2,'hover',2.5),('Lower back','stays on the floor',.4,5.6,'loin',.4),('Keep breathing','all the way through',.4,5.6,None,0),('Switch','to the other arm and leg each time',.4,5.6,'pair',.4),None]
SAME={'Slowly':'move0','Hover':'move1','Lower back':'key','Keep breathing':'move3','Switch':'rep'}
def sides(m): return 'LR' if m.p.startswith('repB') else 'RL'      # the arm and the leg that move
def ahead(m,n,gap,least=.05):      # an arrow along what is left of its way out
    q=np.array(A(m.p)[n])[m.i:]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q*m.z,axis=0),axis=1))] if len(q)>1 else np.zeros(1)
    if l[-1]-gap<least: return
    m.arrow([[np.interp(x,l,q[:,j]) for j in(0,1)] for x in np.linspace(gap,l[-1],24)],a=min(1.,(l[-1]-gap-least)/.03))
def reach(m): h,f=sides(m); ahead(m,'hand'+h,.10); ahead(m,'ank'+f,.09)
def hover(m):      # the floor under his hand and his heel, and the gap
    h,f=sides(m)
    if m.p.startswith('rep') and m.i<m.last*.93: return
    for a,b in(('low'+h,'lowF'+h),('heel'+f,'heelF'+f)): p,c=m.at(a),m.at(b); m.line([c-[.03,0],c+[.03,0]],w=.0095); m.line([p+[0,.006],c],w=.006)
def loin(m):      # where his lower back meets the mat: a line that follows the under edge of him there
    a,b=m.at('loinA'),m.at('loinB'); him=np.asarray(body(m.p,m.i))>127; H,W=him.shape; c,g=(a+b)/2,max(.05,m.grow(.5)); xs=np.linspace(c[0]-abs(a-b)[0]*.9*g,c[0]+abs(a-b)[0]*.9*g,24); top=int((min(a[1],b[1])-.10)*H); ys=[]
    for x in xs: q=np.where(him[top:int((max(a[1],b[1])+.06)*H),int(x*W)])[0]; ys.append((top+q.max())/H if len(q) else np.nan)
    ys=np.array(ys); ok=~np.isnan(ys); f=np.polyfit(xs[ok]-c[0],ys[ok],2 if g>.5 else 1); m.line([[x,np.polyval(f,x-c[0])+.013] for x in xs],w=.0115)
def over(m):      # each hand above its shoulder
    for s in'RL': a,b=m.at('sho'+s),m.at('wr'+s); m.line([a,b]); m.dot(a,.012); m.dot(b,.012)
def square(m):      # hip, knee, ankle, and the right angle between them
    a,b,c=(m.at(n) for n in('hipR','kneeR','ankR')); m.line([a,b,c]); u,v=(a-b)*.24,(c-b)*.24; m.line([b+u,b+u+v,b+v],w=.006)
    for q in(a,b,c): m.dot(q,.012)
def pair(m):      # a ring round the hand and the foot that go
    h,f=sides(m)
    a,o=m.at('ank'+f),m.at('ank'+f)-m.at('knee'+f)
    for c in(m.at('hand'+h),a+(a-m.at('heel'+f))*.6+o/np.hypot(*o)*.022): r=.06*(1.3-.3*m.grow(.4)); c=np.clip(c,.085+r/m.z,.915-r/m.z); m.line([c+np.array([np.cos(g),np.sin(g)])*r/m.z for g in np.linspace(0,2*np.pi,50)])
def land(m,n,x,y): c=m.at(n); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*(.15)/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself
TRAIL=.5      # how long the trail of a rushed arm and leg stays, seconds: long enough to see
def step_at(t):      # which part and step the film shows at a time
    j=max(i for i,s in enumerate(SHOTS) if s[0]<=t+1e-6); T,d,p,l,u0,u1=SHOTS[j]; return p,at(p,u0+(u1-u0)*sm(min(1.,(t-T)/d)))
def rush(m):      # where his arm and leg have just been, fanned out behind them in amber
    t=next(o[1] for o in OVER if o[0]=='rush')+m.x; now=body(m.p,m.i); past=Image.new('L',now.size); lags=np.arange(TRAIL,.03,-.045)
    for g in lags:
        if m.x-g<0: continue
        p,i=step_at(t-g); past=ImageChops.lighter(ImageChops.multiply(past,Image.new('L',past.size,225)),body(p,i).point(lambda v,k=.62*(1-g/TRAIL)**.7+.10:round(v*k)))
    keep=ImageChops.multiply(past,ImageChops.invert(now)); m.P.im.paste(Image.new('RGB',now.size,AMBER),(0,0),keep.point(lambda v:round(v*m.a)))
MARKS.update({None:lambda m:None,'reach':reach,'hover':hover,'loin':loin,'over':over,'square':square,'pair':pair,'land':land,'rush':rush}); ON.update(reach='b',hover='b',loin='b',over='b',square='b',pair='b',land='b',rush='b')
