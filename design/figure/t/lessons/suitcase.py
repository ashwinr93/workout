# The suitcase carry: he walks, the floor going by under him. Read by lesson.py, which says what B, C, REPS, REMIND and the marks' m are. The dumbbell is in one hand; a part with ~ after it is mirrored: the other hand's turn. A walk part is one stride (STRIDE seconds) that goes round and round, so its shots are laid end to end by W, never eased.
STRIDE=1.6
def W(part,look,secs,at=0.):      # walking on for so many seconds, from that far into a stride
    r=[]; u=at%1.
    while secs>1e-6: d=min(secs,(1-u)*STRIDE); r.append((part,look,u,u+d/STRIDE,d)); secs-=d; u=0.
    return r
BEATS=[
 B([('next',.3),('name',1.3),('works',2.65)],W('walk','real',6.4),[C(3.2,4.3,'Obliques','the side of your waist'),('spot',3.25,4.3,'scside'),C(4.35,5.9,'Forearms','to grip the weight'),('spot',4.4,5.9,'scgrip')]),
 B([('kit',.3),('setup0',2.6)],[('take','plain',0,0,2.5),('take','plain',0,1,2.9),('pick','plain',0,0,.1),('pick','plain',0,1,1.9),('pick','plain',1,1,.5)],[C(.35,2.4,'A dumbbell','and room to walk'),('point',.5,2.4,'scdb',-1.,-.35),C(2.6,5.5,'Squat beside it','back flat'),('flat',4.4,5.5),C(5.6,7.8,'Stand up','weight in one hand')]),
 B([('setup1',.2)],[('free','plain',0,0,3.9)],[C(.2,2.1,'Stand tall','shoulders level'),('level',.5,2.1),C(2.15,3.85,'Weight hanging','at your side'),('hang',2.2,3.85)]),
 B([('setup2',.2)],[('free','plain',0,0,1.),('free','plain',0,1,1.2),('free','plain',1,1,1.3)],[C(.2,1.3,'Other arm','hanging'),C(1.4,3.4,'Or held out','to the side')]),
 B([('setup3',.2)],W('walk','plain',3.2),[C(.2,1.5,'Brace','your stomach'),C(1.55,3.1,'Keep breathing','as you walk')]),
 B([('move0',.2)],W('side','plain',4.8),[C(.2,2.7,'Walk slowly','small, even steps'),C(2.8,4.75,'Small steps','help you stay tall')]),
 B([('move1',.2)],W('front','plain',2.4),[C(.2,2.3,'Straight line'),('way',.25,2.3)]),
 B([('move2',.3)],[('set','plain',1,0,1.6),('grab','plain',1,0,1.6),('grab~','plain',0,1,1.8),('set~','plain',0,1,1.5),('set~','plain',1,1,.3)],[C(.3,2.6,'Halfway','put it down'),C(2.7,6.4,'Switch hands')]),
 B([('rep',.3)],W('front','plain',2.)+W('walk~','plain',2.4,.25),[C(.3,2.,'One carry','the whole distance'),C(2.1,4.2,'Half','with each hand')]),
 B([('feel0',.3)],W('walk','real',5.8),[C(.4,3.1,'Your waist','opposite the weight'),('spot',.6,3.1,'scside'),C(3.2,5.7,'Holds you up','against the pull'),('pull',3.3,5.7)]),
 B([('feel1',.2)],W('walk','real',2.2,5.8/STRIDE),[C(.2,2.1,'Your grip','works hard too'),('spot',.3,2.1,'scgrip')]),
 B([('watch0',.4)],[('shrug','plain',0,0,1.1),('shrug','plain',0,1,1.),('shrug','plain',1,1,1.9),('shrug','plain',1,0,1.),('shrug','plain',0,0,1.6)],[C(1.7,3.95,'Not this','shoulder shrugged',True),('up',1.8,3.95),C(4.6,6.5,'This','shoulder down'),('down',4.6,6.5)]),
 B([('remember',.3),('key',1.3)],W('front','plain',3.2)+W('walk','plain',1.6),[C(1.3,4.6,'Walk tall','without leaning'),('level',1.3,3.15)]),
]
REPS=[W('walk','real',3*STRIDE)]
REMIND=[('Walk tall','without leaning',.5,4.3,None,99),('Small steps','slow and even',.5,4.3,None,99),('Shoulder down','away from your ear',.5,4.3,None,99),('Switch hands','halfway',.5,4.3,None,99),('Brace','and keep breathing',.5,4.3,None,99),None]
SAME={'Walk tall':'key','Small steps':'move0','Shoulder down':'watch0','Switch hands':'move2','Brace':'setup3'}
EVEN=('walk','walk~','side','front')
def level(m): a,b=m.at('sctopR'),m.at('sctopL'); y=(a[1]+b[1])/2-.02; m.behind([a[0]-.12,y],[b[0]+.12,y])      # level, over both shoulders and behind his neck
def hang(m): a,b=m.at('scplumb'),m.at('scdb'); x=b[0]-.085; m.arrow([[x,a[1]+.03],[x,a[1]+.03+(b[1]-a[1]-.03)*max(.3,m.grow())]])      # beside the arm, straight down to the dumbbell
def flat(m):      # along his back
    a,b=m.at('scbackB'),m.at('scbackA'); m.line([a-(b-a)*.2,b+(b-a)*.1])
def way(m):      # the way he walks, on the floor either side of him, from far off to near
    for k in'RL': a,b=m.at('scway'+k+'0'),m.at('scway'+k+'1'); m.line([a,a+(b-a)*max(.3,m.grow(.9))])
def pull(m): c=m.at('scdb')+[0,.075]; m.arrow([c,c+[0,.05+.06*m.grow()]])      # the weight pulls straight down
def up(m): a,b=m.at('sctopR',0),m.at('sctopR'); x=a[0]-.115; m.arrow([[x,a[1]+.06],[x,min(a[1]+.02,b[1]-.005)]],AMBER)      # the shoulder that has gone up
def down(m): a=m.at('sctopR',0); x=a[0]-.115; m.arrow([[x,a[1]-.04],[x,a[1]-.04+.10*max(.3,m.grow())]])
MARKS.update({None:lambda m:None}); MARKS.update(level=level,hang=hang,flat=flat,way=way,pull=pull,up=up,down=down)
