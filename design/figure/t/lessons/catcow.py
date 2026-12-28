# Cat-cow, then child's pose. Read by lesson.py, which says what B, C, REPS, REMIND and the marks' m are. rep and work: his back from the whole dip (0) through flat (.5) to the whole round (1); sit and worksit: from flat on all fours (0) back to child's pose (1). rep is seen from the side; work and worksit from a little behind it and above, where the muscles along his spine show and, in child's pose, his head between his arms. (Child's pose from the side: the near arm hides his head.)
BEATS=[
 B([('next',.4),('name',1.4),('target',3.45)],[('work','plain',.5,0,1.2),('work','plain',0,1,1.9),('work','plain',1,.5,1.),('worksit','plain',0,1,1.7),('worksit','plain',1,1,.4)]),
 B([('works',.35)],[('work','real',.5,.5,.4),('work','real',.5,1,1.6),('work','real',1,0,2.2)],[C(.45,1.55,'Lower back'),('onto',.6,1.55,'bdwaist'),C(1.65,3.7,'Upper back'),('onto',1.75,3.4,'bdtop')]),
 B([('setup0',.7)],[('on','plain',0,0,.4),('on','plain',0,1,2.3),('on','plain',1,1,3.)],[C(.5,2.4,'On all fours','on a mat'),C(2.45,3.7,'Hands','under your shoulders'),('above',2.75,3.7,'sho','wri'),C(3.8,5.5,'Knees','under your hips'),('above',3.85,5.5,'hip','knee')]),
 B([('setup1',.4)],[('in','plain',0,1,1.),('set','real',0,0,1.),('set','plain',0,1,1.),('set','plain',1,1,2.5)],[C(.4,2.1,'Tighten','your stomach, gently'),('under',1.1,2.1),C(2.2,5.3,'Back flat','neither sagging nor arched'),('flat',2.5,5.3)]),
 B([('setup2',.35)],[('pad','plain',0,0,3.1)],[C(.3,2.9,'Sore knees?','kneel on a cushion'),('cushion',.9,2.9)]),
 B([('move0',.4)],[('rep','plain',.5,.5,.5),('rep','plain',.5,0,3.2),('rep','plain',0,0,1.1)],[C(.4,2.6,'Breathe in','belly drops'),('belly',.7,2.5),C(2.7,4.7,'Tailbone up','chest lifts too'),('tail',2.8,4.6,1)]),
 B([('move1',.2)],[('rep','plain',0,1,3.3),('rep','plain',1,1,1.)],[C(.2,2.2,'Breathe out','round your back up'),('round',.5,2.1),C(2.3,4.2,'Tuck','chin and tailbone'),('tail',2.4,4.1,-1)]),
 B([('move2',.9)],[('rep','plain',1,.5,1.),('rep','plain',.5,.28,1.3),('rep','plain',.28,.72,1.7),('rep','plain',.72,0,2.1),('rep','plain',0,1,2.4)],[C(1.,4.,'Start small','small dip, small round'),C(4.1,8.3,'Then go further','if it feels good')]),
 B([('move3',.3)],[('work','plain',1,.5,1.),('worksit','plain',0,1,2.5),('worksit','plain',1,1,1.),('worksit','plain',1,0,2.2),('worksit','plain',0,0,.3)],[C(.9,2.9,'Sit back','hips toward your heels'),('back',1.,2.9),C(3.,4.5,'Arms long'),('long',3.1,4.4),C(4.6,6.8,'Come back up')]),
 B([('rep',.3)],[('rep','plain',.5,0,1.8),('rep','plain',0,1,2.3),('rep','plain',1,.5,1.2)],[C(.3,4.9,'Dip, then round','always as a pair'),('belly',.4,1.6),('round',2.2,3.7)]),
 B([('feel0',.4)],[('work','plain',.5,0,2.2),('work','plain',0,1,2.8)],[C(.4,4.7,'Easy movement','not a hard stretch')]),
 B([('feel1',.3)],[('hands','plain',0,0,2.7),('fist','plain',0,0,2.7)],[C(.3,2.6,'Wrists comfortable','spread your weight'),('wrist',.5,2.5),C(2.8,5.2,'Wrists ache?','use your fists')]),
 B([('watch0',.5)],[('throw','plain',0,0,.4),('throw','plain',0,1,1.4),('throw','plain',1,1,1.5),('throw','plain',1,0,1.3),('throw','plain',0,0,2.1)],[C(.7,3.2,'Not this','head thrown back',True),('thrown',.6,6.5),C(4.,6.5,'This','neck long, in line')]),
 B([('remember',.2),('key',1.1)],[('rep','plain',.5,0,3.),('rep','plain',0,1,3.2),('rep','plain',1,.5,1.6)],[C(1.1,3.,'Breathe in','slowly'),C(3.1,6.2,'Breathe out','slowly')]),
]
# the loop: a small dip and round, two whole ones, then child's pose and back up. Each turn is one breath in or one breath out, all as long as each other
HALF=3.45
def _on(u,v,still=.25,p='work'): return[(p,'real',u,v,HALF-still),(p,'real',v,v,still)]
REPS=[_on(.5,.26),_on(.26,.74),_on(.74,0),_on(0,1),_on(1,0),_on(0,1),[('work','real',1,.5,1.15),('worksit','real',0,1,2.3)],[('worksit','real',1,1,1.15),('worksit','real',1,0,2.3)]]
REMIND=[('Breathe in','a small dip first',.2,3.2,'belly',.4),('Breathe out','a small round',.2,3.2,'round',.4),('Breathe in','belly drops, chest lifts',.2,3.2,'belly',.4),('Breathe out','round your back up',.2,3.2,'round',.4),('Breathe in','tailbone up, neck long',.2,3.2,'tail',.5,1),('Breathe out','tuck chin and tailbone',.2,3.2,'tail',.5,-1),('Sit back','hips toward your heels',1.,3.2,'back',1.2),('Come back up','slowly',.9,3.2,None,0)]
SAME={'Breathe in':'move0','Breathe out':'move1','Sit back':'move3','Come back up':'move3'}
def edge_at(m,x,side):      # where his outline is above (-1) or below (1) a place in the picture
    b=np.asarray(body(m.p,m.i))>128; h,w=b.shape; c=b[:,max(0,round(x*w)-3):round(x*w)+4].any(1); y=np.where(c)[0]; return y.min()/h
def onto(m,n): c=m.at(n); c=c+(m.at('bdtop')-c)*.2 if n=='bdwaist' else c; m.arrow([c-[0,.17],c-[0,.045-.03*m.grow(.4)]])      # from above, its head on the muscle itself
def above(m,a,b): p,q=m.at(a+'R'),m.at(b+'R'); m.line([p,q]); m.dot(p,.012); m.dot(q,.012)      # the near shoulder over its hand, the near hip over its knee
def under(m): c=m.at('abs'); m.arrow([c+[0,.16],c+[0,.05-.02*m.grow(.4)]])      # up at his stomach
def flat(m): q=np.array(traced(m.p,'bdtail','bdtop',1,.010,.0,1.0,0,True)[m.i]); a,b=q[0],q[-1]; g=max(.03,m.grow(.7)); m.line([a,a+(b-a)*g],w=.0095)      # one straight line laid along his back
def cushion(m): k=m.at('kneeR'); m.arrow([k+[-.02,.25],k+[-.02,.17-.03*m.grow(.4)]])
def belly(m): c=m.at('abs')+[0,.035]; m.arrow([c,c+[0,.03+.09*m.grow(.8)]])      # down from under his stomach
def round_(m): x=(m.at('bdwaist')[0]+m.at('bdtop')[0])/2; c=np.array([x,edge_at(m,x,-1)-.03]); m.arrow([c,c-[0,.03+.08*m.grow(.8)]])      # up from the top of his back
def tail(m,way):      # round behind his seat: his tailbone tipping up (1) or tucking under (-1)
    c=m.at('hipR'); g=m.grow(.9); a=np.radians(np.linspace(-20,-20+75*max(.15,g),24)); a=a if way>0 else np.radians(35)-a; r=.148; m.arrow([c+np.array([-np.cos(t),-np.sin(t)])*r/m.z for t in a])
def back(m):      # along what is left of the way his seat goes back
    q=np.array(A(m.p)['bdtail'])[m.i:]+[-.035,.0]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q*m.z,axis=0),axis=1))] if len(q)>1 else np.zeros(1)
    if l[-1]>.05: m.arrow([[np.interp(x,l,q[:,j]) for j in(0,1)] for x in np.linspace(0,l[-1],24)],a=min(1.,(l[-1]-.05)/.03))
def long(m): p,q=m.at('shoR'),m.at('wriR'); v=(q-p)*m.z; n=np.array([-v[1],v[0]])/np.linalg.norm(v)/m.z; a,b=p+(q-p)*.2+n*.078,q+n*.044; m.line([a,a+(b-a)*max(.03,m.grow(.5))],w=.0095)      # along the underside of his near arm, which is thicker at the shoulder
def wrist(m): c=m.at('wriL'); r=.075*(1.3-.3*m.grow(.4)); m.line([c+np.array([np.cos(g),np.sin(g)])*r/m.z for g in np.linspace(0,2*np.pi,50)])
@functools.lru_cache(None)
def neckline(p):      # the straight line resting on his upper back and the back of his head, as they are in the part's first picture; and how far his head ever reaches from where the line starts
    b=np.asarray(body(p,0))>128; h,w=b.shape; q=A(p); x0,x1=(int(q[n][0][0]*w) for n in('bdtop','bdhead')); H=[]
    for x in range(max(0,x0-w//8),w):
        if b[:,x].any():
            c=(x,int(b[:,x].argmax()))
            while len(H)>1 and (H[-1][0]-H[-2][0])*(c[1]-H[-2][1])-(H[-1][1]-H[-2][1])*(c[0]-H[-2][0])<=0: H.pop()
            H.append(c)
    a,e=(np.array(v,float) for v in max(zip(H,H[1:]),key=lambda v:v[1][0]-v[0][0])); v=(e-a)/np.linalg.norm(e-a); up=np.array([v[1],-v[0]])*.014*h; a,e=a-v*.05*h+up,e+up; r=0
    for i in range(len(files(p))): y,x=np.nonzero(np.asarray(body(p,i))[:int(a[1]+.12*h),x1-w//10:]>128); r=max(r,np.hypot(x+x1-w//10-a[0],y-a[1]).max())
    return a/[w,h],e/[w,h],r/h
def thrown(m):      # the line stays where it was: with his neck long he lies along it, thrown back his head breaks through it
    a,e,r=neckline(m.p); m.behind(a,a+(e-a)*max(.03,m.grow(.5)),w=.0095,off=.004)
    q=np.array(A(m.p)['bdhead']); an=lambda v:np.arctan2(*(v*m.z)[::-1]); t0=an(e-a); t1=t0+an(q[m.i]-a)-an(q[0]-a); r+=.035
    if abs(t1-t0)>.12: m.arrow([a+np.array([np.cos(t),np.sin(t)])*r/m.z for t in np.linspace(t0,t1,24)],AMBER,.0095,min(1.,(abs(t1-t0)-.12)/.1))
MARKS.update({None:lambda m:None,'round':round_}); MARKS.update(onto=onto,above=above,under=under,flat=flat,cushion=cushion,belly=belly,tail=tail,back=back,long=long,wrist=wrist,thrown=thrown); ON.update(onto='b',above='b',under='b',long='b',wrist='b',thrown='b',cushion='k')
