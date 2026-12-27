# shots.py: what each film is made of. Read by joints.py (which renders the parts) and reveal.py (which cuts them together and adds the words).
# a part: name, view, from step, to step, how many, camera at its start, at its end (at, yaw, pitch, distance), which pictures (mask: him in red and the kit in green, for lesson.py's marks to keep clear of). A label must be true of the pose on screen: measure.py says so.
BR,BZ=((-20,-52,0),76,8,365),((4,-49,0),75,4,250); BF=((-19,-47,0),88,3,350); DF,DB_=((8,1,0),28,10,500),((-4,3,0),106,7,520); DZ=((9,-3,0),98,6,325); DW=((-13,3,0),118,7,475); DS=((2,31,0),100,7,342); CW,CN,CZ=((-8,-3,0),58,10,650),((-7,-28,0),58,11,510),((-12,-6,0),86,3,250); RW=((14,-20,0),86,40,470)
GR=((-9,-46,0),70,9,396); GS=((17,-34,0),66,9,525); GL=((7,-46,0),70,9,472); GN=((5,-50,0),62,42,432); GF=((-15,-47,0),84,5,392)      # the bridge lesson: his whole body from the side; sat up; lying with his feet still far out; the weight, both hands and his stomach from above; nearly square on for the back
KW,KN,KZ=((0,-3,0),58,10,650),((0,-24,0),60,10,560),((0,-14,0),84,4,340)      # the couch stretch: stood up; down in the stretch; close, from the side, for the tuck
LM,LB,LF='plain,mask','plain,bone,mask','real,mask'
PARTS={
 'bridge':[('rep','b',0,40,31,BR,BR,'plain'),('zoom','b',0,0,13,BR,BZ,'plain'),('work','b',0,40,31,BZ,BZ,'plain'),('turn','b',40,40,13,BR,BF,'plain,bone'),('fault','bh',0,40,13,BF,BF,'plain,bone')],
 'deadlift':[('turn','rf',40,40,16,DF,DB_,'plain'),('rep','r',40,1,31,DB_,DB_,'plain,bone'),('behind','r',40,40,10,DB_,DW,'plain'),('work','r',40,1,31,DW,DW,'plain'),('zoom','rx',0,0,13,DB_,DZ,'plain,bone'),('fault','rx',0,40,13,DZ,DZ,'plain,bone')],
 'rdl':[('turn','rf',40,40,37,DF,DB_,LM),('rep','r',40,1,118,DB_,DB_,LM),('behind','r',40,40,31,DB_,DW,LM),('brace','rs',0,40,37,DS,DS,LM),('stray','rw',0,40,25,DB_,DB_,LM),('zoom','rx',0,0,25,DB_,DZ,LB),('fault','rx',0,40,41,DZ,DZ,LB),('work','r',40,1,100,DW,DW,LF)],      # the lessons (lesson.py), under the exercise's own name: more steps, since the coach's pace is slower; their 'work' part comes from flex.py
 'dbglutebridge':[('sit','bs',0,40,79,GS,GL,LM),('hold','bs',40,40,31,GL,GN,LM),('lift','bl',0,40,21,GN,GN,LM),('towel','bt',40,0,25,GN,GN,LM),('feet','bf',0,40,61,GL,GR,LM),('brace','b',0,0,31,GN,GR,LM),('rep','b',0,40,97,GR,GR,LM),('zoom','bh',0,0,25,GR,GF,LB),('fault','bh',0,40,41,GF,GF,LB),('work','b',0,40,97,GR,GR,LF)],
 'couch':[('stand','cs',0,40,41,KW,KW,LM),('up','cu',0,40,81,KW,KW,LM),('in','ci',0,40,161,KW,KN,LM),('tuck','ct',0,40,41,KN,KN,LM),('rise','c',0,40,61,KN,KN,LM),('hold','ch',0,40,41,KN,KN,LM),('work','ch',0,40,41,KN,KN,LF),
  ('near','ct',0,0,31,KN,KZ,LB),('tuckz','ct',0,40,41,KZ,KZ,LB),('risez','c',0,40,41,KZ,KZ,LB),('fault','ca',0,40,61,KZ,KZ,LB),('back','c',40,40,31,KZ,KN,LB)],      # the couch stretch: getting in, the tuck, the rise, the hold with its breath; then the tuck, the rise and the mistake again, close and from the side
 'row':[('rep','s',0,40,25,RW,RW,'plain,real,bone')],
}
FLEX=('rdl','dbglutebridge')
# only the bones the exercise is about
LEGBACK=('spine','disc','pelvis','femur','tibia','patella'); BONESET={'b':LEGBACK,'bh':LEGBACK,'r':LEGBACK,'rf':LEGBACK,'ci':LEGBACK,'cu':LEGBACK,'g':LEGBACK,'rx':LEGBACK,'rs':LEGBACK,'rw':LEGBACK,**{k:('spine','disc','pelvis','femur') for k in('ca','c','ct','ch','cs')},'s':('spine','disc','rib','front','clavicle','scapula','humerus','ulna','radius')}
ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
def cam(a,b,u): u=ez(u); return (tuple(p+(q-p)*u for p,q in zip(a[0],b[0])),)+tuple(p+(q-p)*u for p,q in zip(a[1:],b[1:]))
