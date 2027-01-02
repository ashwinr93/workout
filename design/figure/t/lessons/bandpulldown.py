# The kneeling band pulldown: the lesson and one steady rep. Read by lesson.py, which says what B, C, REP, REMIND, SAME and the marks' m are.
# Parts: 'work' (a rep from behind and to the side, arms up 0, elbows at his sides 1: the view he trains beside), 'near' (his back, closer and from further round), 'side' (the same, side on), 'hook' (close on the top of the open door: the strap's stopper drops behind it, and it shuts), 'shut' (the door alone, the band hanging from it: standing open 0, shut 1), 'nick' (the band drawn out between his hands), 'sit' (side on, from sat back to up tall), 'take' (he leans in, takes the band, and comes back upright with it), 'lean' (the mistake, side on: 1 is leaned right back).
BEATS=[
 B([('next',.3),('name',1.3),('works',2.6)],[('work','real',0,0,.4),('work','real',0,1,1.8),('work','real',1,1,1.),('work','real',1,0,1.7),('work','real',0,0,.2)],[C(2.7,4.9,'Lats','sides of your back'),('lats',2.8,4.8)]),
 B([('kit',.3),('setup0',4.)],[('nick','plain',0,0,1.9),('bare','plain',0,0,1.9),('nick','plain',0,0,.4),('nick','plain',0,1,1.4),('nick','plain',1,1,2.4)],[C(.4,1.8,'A band'),C(2.1,3.7,'And a door','with a door anchor'),C(4.1,7.8,'Check it','for nicks or tears'),('look',4.7,7.7)]),
 B([('setup1',.3)],[('hook','plain',0,0,1.),('hook','plain',0,.46,1.1),('hook','plain',.46,1,1.),('hook','plain',1,1,.3),('shut','plain',1,0,1.1),('shut','plain',0,0,.6),('shut','plain',0,1,.9),('shut','plain',1,1,.9)],[C(.3,3.2,'A door anchor','fixed up high'),('stopper',.3,1.5),C(3.5,6.1,'It opens away','from you'),('swing',3.5,5.1)]),
 B([('setup2',.3)],[('sit','plain',0,0,.2),('sit','plain',0,1,1.7),('sit','plain',1,1,2.)],[C(.4,2.3,'Kneel upright','facing the door'),C(2.45,3.8,'A little way back'),('gap',2.5,3.8)]),
 B([('setup3',.3)],[('take','plain',0,.56,2.5),('take','plain',.56,1,1.9),('take','plain',1,1,.7)],[C(.4,2.7,'Reach up','a hand on each side'),C(2.9,5.,'Slightly tight','as you come upright')]),
 B([('setup4',.3)],[('side','plain',0,0,4.4)],[C(.4,2.3,'Stomach braced','glutes squeezed'),('brace',.5,2.3),C(2.5,4.3,'Back upright'),('upright',2.6,4.3)]),
 B([('move0',.4)],[('work','plain',0,0,.4),('work','plain',0,1,2.3),('work','plain',1,1,.5)],[C(.4,3.1,'Straight down','chest up'),('path',.5,2.6,1)]),
 B([('move1',.2)],[('side','plain',0,0,.3),('side','plain',0,1,2.),('side','plain',1,1,2.8)],[C(1.6,5.,'Elbows stop here','at your sides'),('held',2.1,5.)]),
 B([('move2',.3)],[('near','plain',.55,1,1.5),('near','plain',1,1,2.4)],[C(.4,3.8,'Shoulder blades','down and together'),('blades',.6,3.8)]),
 B([('move3',.2)],[('work','plain',1,0,3.),('work','plain',0,0,.4)],[C(.3,3.3,'Rise slowly','breathing in'),('path',.4,2.9,0)]),
 B([('feel0',.4)],[('near','plain',.35,.35,.2),('near','real',.35,.35,.5),('near','real',.35,1,1.5),('near','real',1,1,1.2),('near','real',1,.35,1.4),('near','plain',.35,.35,.5)],[C(.8,4.6,'Feel it here','sides of your back'),('lats',1.,4.5)]),
 B([('watch0',.5)],[('lean','plain',0,0,.3),('lean','plain',0,1,1.8),('lean','plain',1,1,1.3),('lean','plain',1,0,1.1),('side','plain',0,1,1.8),('side','plain',1,1,1.4)],[C(.4,3.4,'Not this','leaning back',True),('leaned',.5,3.4),C(4.5,7.6,'This','upright and still'),('upright',4.5,7.6)]),
 B([('remember',.1),('key',1.)],[('work','plain',0,0,.6),('work','plain',0,1,1.9),('work','plain',1,1,2.3),('work','plain',1,0,1.7),('work','plain',0,0,.2),('work','real',0,0,.6)],[C(1.,2.7,'Elbows down','to your sides'),('elbows',1.,2.6),C(2.9,4.7,'Shoulders down','away from your ears'),('press',3.,4.6)]),
]
REP=[('work','real',0,1,1.9),('work','real',1,1,.9),('work','real',1,0,2.6),('work','real',0,0,.6)]      # down, a moment at the bottom, slowly up, and a moment with the arms up
REMIND=[('Elbows down','to your sides',.3,2.7,'elbows',.3),('Rise slowly',None,2.8,5.4,'path',2.9,0),('Upright and still',None,.3,5.,'upright',.4),('Straight down','chest up',.3,2.8,'path',.35,1),None]
SAME={'Elbows down':'key','Rise slowly':'move3','Straight down':'move0','Upright and still':'watch0'}
def lats(m):      # an arrow up to the muscle on each side of his back
    for s,sg in(('R',1),('L',-1)): c=m.at('bplat'+s); v=np.array([sg*.9,.6]); v/=np.linalg.norm(v); m.arrow([c+v*.17/m.z,c+v*(.055-.02*m.grow(.4))/m.z])
def look(m):      # a ring that goes along the band, from hand to hand
    a,b=m.at('bpn0'),m.at('bpn1'); c=a+(b-a)*(.14+.66*sm((m.x-.2)/2.3)); m.line([c+np.array([np.cos(g),np.sin(g)])*.048/m.z for g in np.linspace(0,2*np.pi,50)])
def stopper(m):      # a ring round the strap's stopper, until it drops behind the door
    c=m.at('bpstop',0); m.line([c+np.array([np.cos(g),np.sin(g)])*(.05+.03*(1-m.grow(.5)))/m.z for g in np.linspace(0,2*np.pi,50)],a=1-sm((m.i/max(1,m.last)-.02)/.1))
def swing(m):      # the way its free edge has come from its frame, away from him
    q=np.array(A(m.p)['bpedge'])[::-1]; q=q[:m.last-m.i+1]; n=np.linalg.norm(np.diff(q,axis=0)*m.z,axis=1).sum() if len(q)>2 else 0.; n>.05 and m.arrow(q,a=min(1.,(n-.05)/.03))
@functools.lru_cache(None)
def behind_him(p,a,b):      # just clear of the back of him, wherever he is in this part, between two heights
    x=1.
    for i in range(0,len(files(p)),4): T=taken(p,i); h,w=T.shape; y0,y1=(np.array(A(p)[n][i])[1] for n in(a,b)); c=np.where(T[round(y0*h):round(y1*h)].any(0))[0]; x=min(x,c[0]/w)
    return x-.022
def upright(m):      # straight up behind him, from his knees to his head
    p='side' if m.p in('lean','sit') else m.p; j=0 if p=='side' else m.i; x=behind_him(p,'bpear','bpseat'); a,b=np.array(A(p)['bpk'][j]),np.array(A(p)['bpear'][j]); g=max(.05,m.grow(.5)); y0=a[1]-.05; m.line([[x,y0],[x,y0+(b[1]-.03-y0)*g]])
def leaned(m):      # the line up his back: it tips over with him, and turns amber as it leaves upright
    p='side'; x=behind_him(p,'bpear','bpseat'); a,b=A(p)['bpk'][0],A(p)['bpear'][0]; d=np.linalg.norm((m.at('bpear')-m.at('bpear',0))*m.z); k=min(1.,max(0.,(d-.008)/.02)); k<1 and m.line([[x,a[1]-.05],[x,b[1]-.03]],a=1-k); k and m.line(traced(m.p,'bpmid','bpear',1,.02,.05,1.05,0,True)[m.i],AMBER,a=k)
def gap(m):      # along the floor, from his knees to the door
    a,b=m.at('bpkf'),m.at('bpdf'); y=max(a[1],b[1])-.012; a,b=np.array([a[0]+.012,y]),np.array([b[0]-.006,y]); g=max(.05,m.grow(.4)); c=np.array([0,.016]); m.line([a,a+(b-a)*g]); m.line([a-c,a+c]); g==1 and m.line([b-c,b+c])
def brace(m):      # in to his stomach from the front, and to his seat from behind
    point(m,'bpbelly',1.,.0); point(m,'bpseat',-1.,.0)
def path(m,down):      # what is left of his near hand's way, stood off to the outside
    q=np.array(A(m.p)['bphR'])+[.055,.0]; q=q[m.i:] if down else q[:m.i+1][::-1]; n=np.linalg.norm(np.diff(q,axis=0)*m.z,axis=1).sum(); n>.05 and m.arrow(q[np.round(np.linspace(0,len(q)-1,min(len(q),14))).astype(int)],a=min(1.,(n-.05)/.03))
def held(m):      # a ring round his near elbow, closing in as it stops
    c=m.at('bpeR',m.last)+[.006,-.009]; m.line([c+np.array([np.cos(g),np.sin(g)])*(.052+.04*(1-m.grow(.6)))/m.z for g in np.linspace(0,2*np.pi,50)])
def blades(m):      # on each side of his back: from the shoulder blade down, and in to the spine
    for s in'RL': a,b=m.at('bpblade'+s),m.at('bpspine'+s); v=(b-a)*m.z; v/=np.linalg.norm(v); e=b-v*.012/m.z; m.arrow([e-v*.085/m.z,e-v*.045*(1-m.grow(.6))/m.z],size=.024)
def elbows(m):      # what is left of the near elbow's way down
    q=np.array(A(m.p)['bpeR'])+[.066,-.015]; q=q[m.i:]; n=np.linalg.norm(np.diff(q,axis=0)*m.z,axis=1).sum(); n>.05 and m.arrow(q[np.round(np.linspace(0,len(q)-1,min(len(q),14))).astype(int)],a=min(1.,(n-.05)/.03))
def press(m):      # down towards his far shoulder, the one with clear wall above it
    c=m.at('bpsL')+[-.03,-.05]; m.arrow([c-[0,.12],c-[0,.09*(1-m.grow(.5))]])
MARKS.update({None:lambda m:None,'lats':lats,'look':look,'stopper':stopper,'swing':swing,'upright':upright,'leaned':leaned,'gap':gap,'brace':brace,'path':path,'held':held,'blades':blades,'elbows':elbows,'press':press}); ON.update(lats='b',look='bk',stopper='k',held='b',blades='b')
