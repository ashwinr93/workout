# The seated cable row: the lesson and one steady rep. Read by lesson.py, which says what B, C, REP, REMIND, SAME and the marks' m are.
# Parts: 'work' (all of him and the machine, from behind and to the side: arms straight 0, the handle at his upper stomach 1: the view he trains beside), 'near' (his back, closer), 'feet' (sat well forward, his feet on the plates 0, slid back until his knees are only slightly bent 1), 'pin' (the stack, its pin out 0, in 1), 'reach' (leaning forward from his hips, his hands on their way 0, shut round the handle 1), 'up' (from there 0, sat back up 1), 'tall' (his chest low and his shoulders up 0, chest up and shoulders down 1), 'front' (a rep from in front, for where the handle goes), 'elbows' (a rep from behind and above), 'fault' (the mistake: pulled in with his shoulders up by his ears 1), 'fix' (from there 0, his shoulders down again 1), 'side' (a rep from the side).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.75)],[('work','real',0,0,.4),('work','real',0,1,1.7),('work','real',1,1,.6),('near','real',1,1,2.),('near','real',1,.5,1.6)],[C(3.3,4.45,'Upper back','between the blades'),('land',3.3,4.45,'up'),C(4.5,6.2,'Lats','sides of your back'),('land',4.55,6.2,'lat')]),
 B([('kit',.25),('setup0',2.3)],[('work','plain',0,0,2.1),('feet','plain',0,0,.7),('feet','plain',0,1,1.7),('feet','plain',1,1,2.6)],[C(.3,2.,'The machine','a cable row'),C(2.3,3.9,'Feet on plates','heels too'),('soles',2.4,3.9),C(4.1,7.,'Knees bent','only slightly'),('bent',4.4,7.)]),
 B([('setup1',.25)],[('pin','plain',0,0,.3),('pin','plain',0,1,1.1),('pin','plain',1,1,.9)],[C(.3,2.2,'Light weight','pin near the top'),('pinned',1.1,2.2)]),
 B([('setup2',.25)],[('reach','plain',0,0,.2),('reach','plain',0,1,2.2),('up','plain',0,0,.2),('up','plain',0,1,1.7),('up','plain',1,1,.5)],[C(.3,2.5,'Lean forward','with a flat back'),('flat',.5,2.5),C(2.65,4.7,'Sit back up','arms stay straight'),('flat',2.75,4.7)]),
 B([('setup3',.25)],[('tall','plain',0,0,.3),('tall','plain',0,1,1.4),('tall','plain',1,1,.9)],[C(.3,2.5,'Shoulders','down and back'),('lower',.4,2.5)]),
 B([('move0',.25)],[('front','plain',0,0,.9),('front','plain',0,1,2.1),('front','plain',1,1,1.6)],[C(.3,4.5,'Pull in','to your upper stomach'),('goal',2.5,4.5)]),
 B([('move1',.25)],[('elbows','plain',.25,.25,.2),('elbows','plain',.25,1,1.7),('elbows','plain',1,1,.8)],[C(.3,2.6,'Elbows close','to your sides'),('close',1.2,2.6)]),
 B([('move2',.25)],[('near','plain',.35,.35,.1),('near','plain',.35,1,1.4),('near','plain',1,1,1.6)],[C(.3,3.,'Squeeze','your shoulder blades'),('blades',.5,3.)]),
 B([('move3',.25)],[('work','plain',1,1,.3),('work','plain',1,0,2.7),('work','plain',0,0,.4)],[C(.3,3.3,'Breathe in','straighten arms slowly'),('way',.4,2.9)]),
 B([('feel0',.2)],[('near','real',.4,.4,.2),('near','real',.4,1,1.4),('near','real',1,1,.8),('near','real',1,.5,1.4)],[C(.25,1.95,'Feel it here','between the blades'),('land',.3,1.95,'up'),C(2.,3.7,'And here','sides of your back'),('land',2.05,3.7,'lat')]),
 B([('watch0',.35)],[('fault','plain',0,0,.2),('fault','plain',0,1,1.6),('fault','plain',1,1,.95),('fix','plain',0,1,1.3),('fix','plain',1,1,1.45)],[C(.4,2.7,'Not this','shoulders by your ears',True),('hunched',.8,2.7),C(2.85,5.4,'This','shoulders down'),('down',2.95,5.4)]),
 B([('remember',.2),('key',1.1)],[('side','plain',0,0,.7),('side','plain',0,1,1.6),('side','plain',1,1,.4),('side','plain',1,0,1.9),('side','plain',0,0,.3)],[C(1.05,2.55,'Sit tall'),('still',1.,4.7),C(2.6,4.8,'Arms only','your back stays still')]),
]
REP=[('work','real',0,0,.4),('work','real',0,1,1.6),('work','real',1,1,1.),('work','real',1,0,2.8),('work','real',0,0,.2)]      # in, a pause, slowly out
REMIND=[('Pull','to your upper stomach',.2,2.4,None,.4),('Squeeze','your shoulder blades',1.6,3.2,'pinch',1.8),('Breathe in','straighten arms slowly',2.9,5.8,'way',3.),('Sit tall','only your arms move',.2,5.6,'still',.3),None]
SAME={'Pull':'move0','Squeeze':'move2','Breathe in':'move3','Sit tall':'key'}
def edge(m,n,way,off=.03,far=.35,who='R'):      # the outside of him alone, coming in to a place from way (x right, y down)
    T=np.asarray(mask(m.p,m.i).getchannel(who))>128; h,w_=T.shape; v=np.array(way,float); v/=np.linalg.norm(v); c=m.at(n) if isinstance(n,str) else np.array(n)
    for d in np.arange(far,0,-.003):
        x,y=(c+v*d/m.z)*[w_,h]
        if 0<=x<w_ and 0<=y<h and T[int(y),int(x)]: return c+v*(d+off)/m.z,v/m.z
    return c+v*off/m.z,v/m.z
def tip(m,c,x,y,size=.11,gap=.012,**k): v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*(gap+size)/m.z,c+v*(gap+size*.4*(1-m.grow(.4)))/m.z],**k)      # an arrow whose point is on a place, coming from (x right, y down)
def ring(m,c,r,col=WHITE): m.line([c+np.array([np.cos(g),np.sin(g)])*r*(1.3-.3*m.grow(.4))/m.z for g in np.linspace(0,2*np.pi,60)],col)
def land(m,n):      # to the lat on each side, up and out from the small of his back; to his upper back, down from over each shoulder
    for s,sg in(('R',1),('L',-1)):
        if n=='lat': tip(m,m.at('cwrlat'+s),-sg*.75,1.,.155)
        else: tip(m,m.at('cwrup'+s),sg*.75,-1.,.16)
def soles(m): c=m.at('cwrfootR'); ring(m,c+[.022,-.03],.085)
def bent(m):      # along his near leg: down the thigh to the knee, and on down the shin
    q=[m.at('cwr'+n+'R',-1) for n in('hip','knee','ankle')]; g=max(.1,m.grow(.5)); m.line([q[0],q[0]+(q[1]-q[0])*2*g] if g<.5 else [q[0],q[1],q[1]+(q[2]-q[1])*(2*g-1)])
def pinned(m): ring(m,m.at('cwrpin',-1),.05)
def flat(m):      # the straight line of his back, just clear of it
    a,b=m.at('cwrbackA'),m.at('cwrbackB'); d=(b-a)*m.z; d/=np.linalg.norm(d); o=np.array([d[1],-d[0]]); T=np.asarray(mask(m.p,m.i).getchannel('R'))>128; h,w_=T.shape; far=-.12
    for t in np.linspace(0,1,40):
        for e in np.arange(.06,far,-.002):
            x,y=(a+(b-a)*t+o*e/m.z)*[w_,h]
            if 0<=x<w_ and 0<=y<h and T[int(y),int(x)]: far=e; break
    o=o*(far+.016)/m.z; m.line([a+o,b+o])
def lower(m):      # down to the top of his near shoulder
    c=m.at('cwrtopR',-1)+[-.055,-.035]; m.arrow([c-[0,.17],c-[0,.05*(1-m.grow(1.))]])
def goal(m):      # the way he pulls: in along the cable, just above it, once his arms are out of the way (a ring on his stomach lay on his near forearm)
    g=m.at('cwrgrip',-1); a,b=g+[.335,.033],g+[.17,-.027]; m.arrow([a,a+(b-a)*(.4+.6*m.grow(.6))])
def close(m):      # in to each elbow from outside
    for s,sg in(('R',1),('L',-1)): c,k=edge(m,'cwrelb'+s,(sg,0),.016,.2); m.arrow([c+k*.165,c+k*.04*(1-m.grow(.4))])
def blades(m):      # from each shoulder blade in to the spine
    a,b=m.at('cwrbladeR'),m.at('cwrbladeL'); c=(a+b)/2
    L=.13 if m.p=='work' else .165
    for q in(a,b): v=q-c; u=v/np.linalg.norm(v*m.z); m.arrow([c+v*.75+u*L,c+v*(.75+.5*(1-m.grow(.6)))])
def pinch(m): blades(m)
def way(m):      # the handle's way out to where his arms are straight, drawn just above it, from clear of his shoulder
    q=np.array(A(m.p)['cwrgrip']); o=np.array([.02,-.085]); a,b=q[-1]+o,q[0]+o; a=a+(b-a)*.4; m.arrow([a,a+(b-a)*(.65+.35*m.grow(.8))])
def ears(m,col,up):      # beside his neck on each side: up as his shoulders climb, down as they sink
    for s,sg in(('R',1),('L',-1)):
        c=np.array([m.at('cwrear')[0]*0+(m.at('cwrtopR',0)[0]+m.at('cwrtopL',0)[0])/2+sg*.172,m.at('cwrtop'+s,0 if up else -1)[1]-.095]); g=.165*(.4+.6*m.grow(.8)); m.arrow([c,c-[0,g]] if up else [c-[0,.165],c-[0,.165-g]],col)
def hunched(m): ears(m,AMBER,True)
def down(m): ears(m,WHITE,False)
def still(m):      # upright behind him: it stays where it is while his arms move
    a,b=m.at('cwrbackA',0),m.at('cwrbackB',0); x=min(a[0],b[0])-.03
    if m.p=='work': x=min(edge(m,'cwrbackB',(-1,.2),.03)[0][0],edge(m,'cwrelbL',(-1,0),.03)[0][0])
    m.line([[x,a[1]],[x,a[1]+(b[1]-a[1])*max(.05,m.grow(.6))]])
MARKS.update({None:lambda m:None}); MARKS.update(land=land,soles=soles,bent=bent,pinned=pinned,flat=flat,lower=lower,goal=goal,close=close,blades=blades,pinch=pinch,way=way,hunched=hunched,down=down,still=still); ON.update(land='bk',soles='bk',bent='bk',pinned='k',goal='bk',blades='b',pinch='b',way='bk',lower='bk',hunched='k',down='k')
