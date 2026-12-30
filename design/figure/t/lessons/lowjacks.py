# Low-impact jacks. Read by lesson.py, which says what B, C, REP, REMIND and the marks' m are.
# Parts: 'go' (from in front, both sides once, at the pace of the exercise: one foot and the opposite arm out and back, 0 to .5, then the others, .5 to 1), 'back' (the same from behind), 'set' (arms by his sides, feet apart 0; feet together, hands on his hips 1), 'out' and 'other' (one step to each side: together 0, out 1), 'feet' (the first of them, his legs only), 'arch' (from the side: the arm goes up and his lower back arches with it), 'fix' (the arm still up, his back long again 1).
EVEN={'go','back'}      # these keep the exercise's own pace (lowjacks.py)
BEATS=[
 B([('next',.3),('name',1.3),('works',2.9)],[('go','real',0,0,.3),('go','real',0,.5,2.2),('back','real',.5,.75,1.2),('back','real',.75,.75,.4),('go','real',.75,1,1.1),('go','real',1,1,1.)],[C(2.9,4.05,'Calves'),('point',3.,4.05,'ljcalfL',-1.,.15),C(4.15,6.,'Delts','your shoulders'),('point',4.9,6.,'ljshoL',1.,-.35)]),
 B([('setup0',.2),('setup1',1.95),('setup2',5.3)],[('set','plain',0,0,1.9),('set','plain',0,1,3.5),('set','plain',1,1,1.7)],[C(.2,1.85,'Clear some space','on both sides'),('room',.35,1.85),C(1.95,3.75,'Stand tall','feet together'),C(3.8,5.2,'Hands','on your hips'),C(5.3,7.,'Brace','your stomach'),('here',5.4,7.,'ljbelly')]),
 B([('move0',.3),('move1',2.3)],[('out','plain',0,0,.4),('out','plain',0,1,4.2),('out','plain',1,1,1.5)],[C(.3,2.2,'Step one foot out','to the side'),('way',.5,2.2,'foot'),C(2.3,5.95,'Opposite arm up','over your head'),('way',2.3,4.3,'hand')]),
 B([('move2',.2)],[('out','plain',1,0,1.9),('other','plain',0,1,1.9),('other','plain',1,1,.5),('other','plain',1,0,1.7),('other','plain',0,0,.1)],[C(.2,1.9,'Step back in','arm comes down'),C(2.,5.9,'Now switch','foot and arm'),('pair',2.1,5.8)]),
 B([('move3',.25)],[('feet','plain',0,0,.2),('feet','plain',0,1,1.7),('feet','plain',1,1,.3),('feet','plain',1,0,1.6),('feet','plain',0,0,.2)],[C(.25,3.85,"Step, don't jump",'gentler on your joints'),('way',.4,1.8,'foot')]),
 B([('feel0',.3)],[('go','real',0,1,4.4),('go','real',1,1,.1)],[C(.3,4.3,"You'll feel",'your heart speed up')]),
 B([('watch0',.4)],[('arch','plain',0,0,.4),('arch','plain',0,1,2.1),('arch','plain',1,1,1.6),('fix','plain',0,1,1.2),('fix','plain',1,1,1.9)],[C(1.5,3.95,'Not this','lower back arching',True),('hollow',1.7,7.1),C(4.5,7.1,'This','stomach braced')]),
 B([('remember',.2),('key',1.1)],[('go','plain',0,1,4.4),('go','plain',1,1,.2)],[C(1.1,4.5,'Steady pace','one you can talk through')]),
]
REP=[('go','real',0,1,4.4)]      # both sides once, starting and ending with his feet together
REMIND=[('Opposite arm','as you step',.1,4.2,'pair',.05),None,("Step, don't jump",'easy on joints',.1,4.2,None,99),('Brace','your stomach',.1,4.2,'here',.1,'ljbelly'),('Steady pace','one you can talk through',.1,4.2,None,99),None]
SAME={'Opposite arm':'move1',"Step, don't jump":'move3','Brace':'setup2','Steady pace':'key','Feet together':'setup1','Hands':'setup1'}
GETIN=[('set','plain',0,0,.3),('set','plain',0,1,3.6),('set','plain',1,1,.35),('go','real',0,0,.35)]      # stood easy; feet together, hands on his hips, where the loop starts
GETWORDS=[('Feet together','and stand tall',.2,2.3),('Hands','on your hips',2.4,4.5)]
def ahead(m):      # where the step he is on is furthest out, and which foot and hand it takes
    if m.p in EVEN: h=m.last//4; first=m.i<=2*h; return(h if first else 3*h),('' if first else 'L'),('L' if first else '')
    return m.last,*(('L','') if m.p=='other' else('','L'))
def way(m,which):      # what is left of the foot's way out, ahead of its toes, and of the hand's way up, ahead of its fingertips: gone as they get there, and never on the way back in
    top,f,h=ahead(m); q=A(m.p)
    if m.i>=top: return
    for n,on,gap,least in((('ljtoe'+f),which!='hand',.03,.07),(('ljtip'+h),which!='foot',.045,.12)):
        if not on: continue
        r=np.array(q[n][m.i:top+1]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(r*m.z,axis=0),axis=1))]
        if l[-1]<least: continue
        x=np.linspace(0,1,30)[:,None]; b=r[0]+(r[-1]-r[0])*gap/np.linalg.norm((r[-1]-r[0])*m.z); foot=b+(r[-1]-b)*x-[0,.05]*x*(1-x)      # his toes land at the end of theirs, which turned the arrow's head down: a shallow arc over the floor
        m.arrow(foot if n[2:5]=='toe' else [[np.interp(x,l,r[:,j]) for j in(0,1)] for x in np.linspace(gap,l[-1],30)],a=min(1.,(l[-1]-least)/.04))
def pair(m):      # a ring round the raised hand and one round the foot that has stepped out: these two go together. There while they are out
    top,f,h=ahead(m); g=sm((1-abs(m.i-top)/(m.last/4 if m.p in EVEN else m.last))*5.4-4.3)
    if g>.02:
        for n,r in(('ljhand'+h,.05),('ljfoot'+f,.05)): c=m.at(n); m.line([c+np.array([np.cos(q),np.sin(q)])*r/m.z for q in np.linspace(0,2*np.pi,48)],a=g)
def here(m,n): m.dot(m.at(n),.048-.018*m.grow(.6))      # a ring that closes on the place that tightens
def room(m):      # out to both sides, level with his chest
    for n,x in(('ljelb',-1),('ljelbL',1)): c=m.reach(m.at(n),(x,0),.04); m.arrow([c,c+np.array([x*(.04+.08*m.grow(.6)),0])/m.z])
def hollow(m):      # down the back of his waist, a little behind it: amber while it is hollow, white once it is long
    T=taken(m.p,m.i); h,w=T.shape; a,b=m.at('ljloinC')[1],m.at('ljloinA')[1]; ys=np.linspace(a-.05,b+.005,40); xs=gf(np.array([np.argmax(T[int(y*h)])/w for y in ys]),3); bad=m.p=='arch'; g=sm(m.i/m.last*2.2-.6) if bad else 1.; k=sm(m.i/m.last*1.6-.3) if not bad else 0.
    s=1. if bad else 1-.8*k; line=xs[0]+(xs[-1]-xs[0])*np.linspace(0,1,40); pts=np.stack([line+(xs-line)*s-.03,ys],1)      # and as good as straight then
    if bad or k<1: m.line(pts,AMBER,a=g*(1-k))
    if k>0: m.line(pts,WHITE,a=k)
MARKS.update({None:lambda m:None}); MARKS.update(way=way,pair=pair,here=here,room=room,hollow=hollow); ON.update(here='b',pair='b')
