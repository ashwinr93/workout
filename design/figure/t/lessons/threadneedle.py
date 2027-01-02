# Thread the needle. Read by lesson.py, which says what B, C, REPS, REMIND and the marks' m are. under: from all fours (0) to his right hand through under the other arm (1); work: from there (0) to opened, that hand behind his head and the elbow up (1); drift: the mistake, opened. work and under are seen from in front and low, well round to the side of the arm that moves; side is the same as work from the side, and hips from between the two.
# His other arm's turn is the same films mirrored (~). He changes over on all fours, seen from straight in front, where he and his mirror picture are nearly the same, and stays still while one fades into the other.
BEATS=[
 B([('next',.3),('name',1.3),('works',2.69)],[('work','real',0,0,0.39),('work','real',0,1,2.16),('work','real',1,1,0.29),('work','real',1,0,1.77),('work','real',0,0,0.99)],[C(2.99,5.40,'Upper back'),('land',3.70,5.40,'tnupL',0.35,-1.0)]),
 B([('setup0',.7)],[('on','plain',0,0,.4),('on','plain',0,1,2.3),('on','plain',1,1,3.),('in','plain',0,1,1.2)],[C(.5,2.4,'On all fours','on a mat'),C(2.45,3.75,'Hands','under your shoulders'),('above',2.75,3.75,'sho','wri'),C(3.8,5.6,'Knees','under your hips'),('above',3.85,5.6,'hip','knee')]),
 B([('move0',.2)],[('under','plain',0,0,.4),('under','plain',0,1,3.3),('under','plain',1,1,1.9)],[C(.2,5.4,'Reach under','breathing out'),('reach',.3,3.4)]),
 B([('move1',.2)],[('work','plain',0,0,.2),('work','plain',0,1,2.8),('round','plain',0,1,1.1),('side','plain',1,1,1.7)],[C(.2,2.5,'Hand','behind your head'),C(2.6,5.6,'Elbow up','look up too'),('elbow',1.2,2.8)]),
 B([('move2',.3)],[('round','plain',1,0,1.),('work','plain',1,0,2.4),('work','plain',0,1,2.4),('work','plain',1,1,.2)],[C(.3,1.6,'Move slowly'),C(1.7,5.9,'Stay put','hand and both knees'),('stay',1.8,5.9)]),
 B([('rep',.3)],[('work','plain',1,0,2.),('under','plain',1,0,1.4),('swap','plain',0,1,.75),('swapb~','plain',0,0,.45),('swapb~','plain',0,1,.75),('underb~','plain',0,1,1.55),('other~','plain',0,1,2.1),('other~','plain',1,1,.4)],[C(1.1,3.7,'Under, then up','that counts as one'),C(3.9,8.2,'Then switch','to your other side')]),
 B([('feel0',.4)],[('work','plain',0,0,2.9),('work','plain',0,1,1.9)],[C(.4,3.,'Middle back','most of the turn'),('land',1.,2.8,'mid',-.1,-1.)]),
 B([('watch0',.4)],[('side','plain',1,1,.5),('drift','plain',0,0,.4),('drift','plain',0,1,1.6),('drift','plain',1,1,1.6),('drift','plain',1,0,1.4),('drift','plain',0,0,1.6)],[C(1.2,4.1,'Not this','hips drifting forward',True),('drifted',.9,7.),C(4.3,7.,'This','hips over your knees')]),
 B([('remember',.1),('key',1.)],[('round','plain',1,.4,.6),('hips','plain',1,0,2.3),('hips','plain',0,1,2.1),('round','plain',.4,0,.6),('work','plain',1,0,2.2)],[C(1.,2.4,'Twist','from your upper back'),C(2.5,5.3,'Hips still'),('over',2.5,5.3)]),
]
def _rep(p): return[(p,'real',0,0,.4),(p,'real',0,1,2.5),(p,'real',1,1,.8),(p,'real',1,0,2.4),(p,'real',0,0,.3)]      # through, opened, a moment there, slowly back; he starts and ends threaded, so it joins the lesson and itself
REPS=[_rep('work') for _ in range(5)]; REPS[2]=[('near','real',0,1,.5),('hips','real',0,1,2.4),('hips','real',1,1,.7),('hips','real',1,0,2.3),('near','real',1,0,.5)]      # the third from nearer the side, where hips that stay over the knees show; the camera turns there and back only while he is still
REMIND=[('Elbow up','look up too',.4,3.6,'elbow',.6),('Reach under','breathing out',3.7,6.2,'reach',4.3),('Hips still','over your knees',.3,6.1,'over',.6),('Stay put','hand and both knees',.3,6.1,'stay',.6),('Then switch','to your other side',3.3,6.2,None,0)]
SAME={'Elbow up':'move1','Reach under':'move0','Hips still':'key','Stay put':'move2','Then switch':'rep'}
def ahead(m,n,gap,least=.05,far=9.):      # an arrow along what is left of its way
    q=np.array(A(m.p)[n])[m.i:]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q*m.z,axis=0),axis=1))] if len(q)>1 else np.zeros(1)
    if l[-1]-gap<least: return
    x=np.linspace(max(gap,l[-1]-far),l[-1],24); f=[np.polyfit(x-x[0],np.interp(x,l,q[:,j]),2) for j in(0,1)]      # one easy curve: his elbow's own way wavers a little
    m.arrow([[np.polyval(c,y-x[0]) for c in f] for y in x],a=min(1.,(l[-1]-gap-least)/.03)*sm(np.clip((far+gap+.1-l[-1])/.1,0,1)))
def reach(m):      # where his fingertips are going: one sweep across under him, not their exact way, and broken where it passes behind his other arm; coming down from behind his head, only once they are low, clear of his face
    if m.p=='work' and m.i>.6*m.last: return
    a,b=m.at('tntip'),m.at('tntip',0 if m.p=='work' else -1); v=(b-a)*m.z; L=np.linalg.norm(v); n=np.array([-v[1],v[0]])/max(L,1e-6)/m.z; n=-n*np.sign(n[1] or 1); g=.05/max(L,1e-6)
    if L<=.1: return
    q=np.array([a+(b-a)*t+n*max(0.,min(.03,.2*L-.02))*4*t*(1-t) for t in np.linspace(g,1+.05/L,80)]); T=taken(m.p,m.i,round(.003*m.P.h)); h,w=T.shape; free=[not T[min(h-1,int(y*h)),min(w-1,int(x*w))] for x,y in q]; k=free.index(False) if False in free else len(q); al=min(1.,(L-.1)/.03,np.linalg.norm((q[max(k-1,0)]-q[0])*m.z)/.05); s=None      # it goes as his hand gets to that arm: what is left would seem to start there
    if al<.02: return
    for k,ok in enumerate(free+[False]):
        if ok and s is None: s=k
        if not ok and s is not None:
            if np.linalg.norm((q[k-1]-q[s])*m.z)>.03: (m.arrow if k==len(q) else m.line)(q[s:k:3] if k<len(q) else np.r_[q[s:k-1:3],q[-1:]],a=al)
            s=None
def elbow(m): ahead(m,'tnelb',.07,far=.42)      # only the last of its way, once his elbow is out: before that it would start at his hip, which stays still
def land(m,n,x,y): c=m.at(n) if n!='mid' else .7*m.at('tnmid')+.3*m.at('tnupL'); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*.16/m.z,c+v*(.045-.03*m.grow(.4))/m.z])      # an arrow whose head is on the muscle itself; mid: the middle of his back, as it shows on his outline
def above(m,a,b): p,q=m.at(a+'R'),m.at(b+'R'); m.line([p,q]); m.dot(p,.012); m.dot(q,.012)      # the near shoulder over its hand, the near hip over its knee
def over(m): above(m,'hip','knee')
def stay(m):      # a ring round the hand that stays where it is, and one round both knees, which fades for the moment the moving hand passes in front of them
    r=.05*(1.3-.3*m.grow(.4))
    def ring(c,v,a): u=v/max(1e-6,np.hypot(*v)); n=np.array([-u[1],u[0]]); L=np.hypot(*v)/2; m.line([c+(u*(L+r)*np.cos(g)+n*r*1.1*np.sin(g))/m.z for g in np.linspace(0,2*np.pi,60)],a=a)
    ring((m.at('wriL')+m.at('handL'))/2,np.array([1e-6,0]),1.)
    k,q=m.at('kneeR'),m.at('kneeL'); a=sm(np.clip((armgap(m,q)-.04)/.03,0,1))
    if a>.02: ring((k+q)/2,(q-k)*m.z,a)
def armgap(m,c):      # how far a place is from the bones of the arm that moves, in picture heights
    q=[m.at(n)*m.z for n in('shoR','tnelb','tntip')]; c=c*m.z; d=[]
    for a,b in zip(q,q[1:]): t=np.clip((c-a)@(b-a)/max(1e-9,(b-a)@(b-a)),0,1); d.append(np.linalg.norm(c-a-(b-a)*t))
    return min(d)
def drifted(m):      # the line from his knee up through where his hip belongs stays put; his hip leaves it
    k,h=(np.array(A('drift')[n][0]) for n in('kneeR','hipR')); g=max(.03,m.grow(.5)); m.line([k,k+(h-k)*1.25*g],w=.0095); m.dot(k,.012)
    c=m.at('hipR'); d=c[0]-h[0]
    if d>.03: m.arrow([[h[0]+.012,c[1]],c],AMBER,.0095,min(1.,(d-.03)/.03),.022)
MARKS.update({None:lambda m:None}); MARKS.update(reach=reach,elbow=elbow,land=land,above=above,over=over,stay=stay,drifted=drifted); ON.update(reach='b',elbow='b',land='b',above='b',over='b',stay='b',drifted='b')
