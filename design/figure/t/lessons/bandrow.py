# The band seated row: the lesson and one steady rep. Read by lesson.py, which says what B, C, REP, REMIND, SAME and the marks' m are.
# Parts: 'work' (a rep from behind and to the side, arms straight 0, hands at his lower ribs 1: the view he trains beside), 'near' (his back, closer and from further round), 'side' (the same, side on), 'nick' (the band drawn out between his hands), 'sit' (his knees drawn up 0, his legs out 1), 'hook' (he leans in and takes the band over his toes and back on to his arches), 'take' (he comes back up with an end in each hand), 'close' (the band round his feet, close: one still picture), 'round' (the mistake, side on: 1 is a round back).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.7)],[('work','real',0,0,.3),('work','real',0,1,1.9),('work','real',1,1,1.),('work','real',1,0,2.1),('work','real',0,0,.3)],[C(2.7,4.,'Upper back'),('upper',2.75,3.95),C(4.05,5.5,'And lats','sides of your back'),('lats',4.1,5.45)]),
 B([('kit',.3),('setup0',2.3)],[('nick','plain',0,0,2.3),('nick','plain',0,1,1.4),('nick','plain',1,1,2.9)],[C(.4,2.,'A band'),C(2.4,6.4,'Check it','for nicks or tears'),('look',3.1,6.3)]),
 B([('setup1',.3)],[('sit','plain',0,0,.3),('sit','plain',0,1,1.8),('sit','plain',1,1,1.)],[C(.4,3.,'Legs out in front')]),
 B([('setup2',.3)],[('hook','plain',0,1,3.3),('take','plain',0,1,1.6),('take','plain',1,1,.3),('close','plain',0,0,2.6)],[C(.4,3.5,'Fold it in half','loop it over your feet'),C(5.3,7.6,'Round the arches','not the toes'),('arch',5.5,7.6)]),
 B([('setup3',.3)],[('side','plain',0,0,3.1)],[C(.4,3.,'Arms straight','an end in each hand'),('hold',.6,3.)]),
 B([('move0',.4)],[('work','plain',0,0,.4),('work','plain',0,1,2.3),('work','plain',1,1,.7)],[C(.4,3.3,'Pull to your ribs','breathing out'),('path',.5,2.6,1)]),
 B([('move1',.3)],[('near','plain',0,0,.3),('near','plain',0,1,1.9),('near','plain',1,1,1.2)],[C(.4,3.3,'Elbows close','to your sides'),('tuck',2.1,3.3)]),
 B([('move2',.3)],[('near','plain',1,.4,.9),('near','plain',.4,1,1.2),('near','plain',1,1,1.8)],[C(.4,3.8,'Squeeze','your shoulder blades'),('blades',1.2,3.8)]),
 B([('move3',.2)],[('work','plain',1,1,.3),('work','plain',1,0,3.6),('work','plain',0,0,1.)],[C(.3,4.6,'Slowly back','breathing in'),('path',.5,3.6,0)]),
 B([('feel0',.5)],[('near','plain',.5,.5,.2),('near','real',.5,.5,.5),('near','real',.5,1,1.5),('near','real',1,1,1.),('near','real',1,.5,1.4),('near','plain',.5,.5,.5)],[C(.8,4.5,'Feel it here','across your upper back'),('upper',1.,4.4)]),
 B([('watch0',.4)],[('round','plain',0,0,.2),('round','plain',0,1,1.6),('round','plain',1,1,1.2),('round','plain',1,0,1.4),('side','plain',0,1,1.8),('side','plain',1,1,1.)],[C(.4,2.95,'Not this','a round back',True),('curved',.4,3.),C(4.3,7.1,'This','sitting tall'),('upright',4.35,7.1)]),
 B([('remember',.1),('key',1.)],[('work','plain',0,0,.6),('work','plain',0,1,1.9),('work','plain',1,1,.9),('work','plain',1,0,2.1),('work','plain',0,0,.2),('work','real',0,0,.6)],[C(1.,5.4,'Sit tall',"don't lean back"),('upright',1.1,5.4)]),
]
REP=[('work','real',0,1,1.9),('work','real',1,1,.9),('work','real',1,0,2.6),('work','real',0,0,.6)]      # the pull, a moment with his hands at his ribs, slowly back, and a moment with his arms straight
REMIND=[('Sit tall',"don't lean back",.3,5.4,'upright',.4),('Pull to your ribs',None,.3,2.7,'path',.35,1),('Slowly back',None,2.8,5.4,'path',2.9,0),('Sit tall',None,.3,5.4,'upright',.4),None]
SAME={'Sit tall':'key','Pull to your ribs':'move0','Slowly back':'move3'}
def upper(m):      # an arrow up to him from outside, down on to his upper back: one in the main view, on each side from nearer behind
    point(m,'brupL',-.7,-1.); m.p=='near' and point(m,'brupR',.7,-1.)
def lats(m): point(m,'brlatL',-1.,.3)
def look(m):      # a ring that goes along the band, from hand to hand
    a,b=m.at('brn0'),m.at('brn1'); c=a+(b-a)*(.14+.66*sm((m.x-.2)/2.3)); m.line([c+np.array([np.cos(g),np.sin(g)])*.048/m.z for g in np.linspace(0,2*np.pi,50)])
def arch(m): point(m,'bra2',1.,.12)
def hold(m):      # a ring round his hands
    c=(m.at('brhR')+m.at('brhL'))/2; m.line([c+np.array([np.cos(g),np.sin(g)])*(.075+.04*(1-m.grow(.6)))/m.z for g in np.linspace(0,2*np.pi,60)])
def path(m,pull):      # what is left of his near hand's way, stood off below it
    q=np.array(A(m.p)['brhR'])+[0.,.085]; q=q[m.i:] if pull else q[:m.i+1][::-1]; n=np.linalg.norm(np.diff(q,axis=0)*m.z,axis=1).sum(); n>.05 and m.arrow(q[np.round(np.linspace(0,len(q)-1,min(len(q),14))).astype(int)],a=min(1.,(n-.05)/.03))
def tuck(m):      # in to each elbow from outside
    point(m,'breR',1.,.0); point(m,'breL',-1.,.0)
def blades(m):      # on each side of his back: from the shoulder blade in to the spine
    for s in'RL': a,b=m.at('brblade'+s),m.at('brspine'+s); v=(b-a)*m.z; v/=np.linalg.norm(v); e=b-v*.012/m.z; m.arrow([e-v*.085/m.z,e-v*.045*(1-m.grow(.6))/m.z],size=.024)
@functools.lru_cache(None)
def behind_him(p,a,b):      # just clear of the back of him, wherever he is in this part, between two heights
    x=1.
    for i in range(0,len(files(p)),4): T=taken(p,i); h,w=T.shape; y0,y1=(np.array(A(p)[n][i])[1] for n in(a,b)); c=np.where(T[round(y0*h):round(y1*h)].any(0))[0]; x=min(x,c[0]/w)
    return x-.022
def upright(m):      # straight up behind him, from his seat to his head
    p='side' if m.p=='round' else m.p; j=0 if p=='side' else m.i; x=behind_him(p,'brear','brseat'); a,b=np.array(A(p)['brseat'][j]),np.array(A(p)['brear'][j]); g=max(.05,m.grow(.5)); m.line([[x,a[1]],[x,a[1]+(b[1]-.03-a[1])*g]])
def curved(m):      # the line up his back: it bends with him, and turns amber as it leaves upright
    d=np.linalg.norm((m.at('brtop')-m.at('brtop',0))*m.z); k=min(1.,max(0.,(d-.01)/.03)); q=traced(m.p,'brseat','brtop',1,.022,.0,1.,1,True)[m.i]; k<1 and m.line(q,a=1-k); k and m.line(q,AMBER,a=k)
MARKS.update({None:lambda m:None,'upper':upper,'lats':lats,'look':look,'arch':arch,'hold':hold,'path':path,'tuck':tuck,'blades':blades,'upright':upright,'curved':curved}); ON.update(look='bk',hold='bk',blades='b',path='bk')
