# shots.py: what each film is made of. Read by joints.py (which renders the parts) and reveal.py (which cuts them together and adds the words).
# a part: name, view, from step, to step, how many, camera at its start, at its end (at, yaw, pitch, distance), which pictures. A label must be true of the pose on screen: measure.py says so.
BR,BZ=((-20,-52,0),76,8,365),((4,-49,0),75,4,250); BF=((-19,-47,0),88,3,350); DF,DB_=((8,1,0),28,10,500),((-4,3,0),106,7,520); DZ=((9,-3,0),98,6,325); DW=((-13,3,0),118,7,475); DS=((2,31,0),100,7,342); CW,CN,CZ=((-8,-3,0),58,10,650),((-7,-28,0),58,11,510),((-12,-6,0),86,3,250); RW=((14,-20,0),86,40,470)
PARTS={
 'bridge':[('rep','b',0,40,31,BR,BR,'plain'),('zoom','b',0,0,13,BR,BZ,'plain'),('work','b',0,40,31,BZ,BZ,'plain'),('turn','b',40,40,13,BR,BF,'plain,bone'),('fault','bh',0,40,13,BF,BF,'plain,bone')],
 'deadlift':[('turn','rf',40,40,16,DF,DB_,'plain'),('rep','r',40,1,31,DB_,DB_,'plain,bone'),('behind','r',40,40,10,DB_,DW,'plain'),('work','r',40,1,31,DW,DW,'plain'),('zoom','rx',0,0,13,DB_,DZ,'plain,bone'),('fault','rx',0,40,13,DZ,DZ,'plain,bone')],
 'lesson':[('turn','rf',40,40,37,DF,DB_,'plain'),('rep','r',40,1,118,DB_,DB_,'plain'),('behind','r',40,40,31,DB_,DW,'plain'),('brace','rs',0,40,37,DS,DS,'plain'),('stray','rw',0,40,25,DB_,DB_,'plain'),('zoom','rx',0,0,25,DB_,DZ,'plain,bone'),('fault','rx',0,40,41,DZ,DZ,'plain,bone')],      # the deadlift again, for lesson.py: more steps, since the coach's pace is slower; its 'work' part comes from flex.py
 'couch':[('up','cu',0,40,25,CW,CW,'plain'),('in','ci',0,40,41,CW,CN,'plain'),('rep','c',0,40,25,CN,CN,'plain'),('hold','c',40,40,2,CN,CN,'plain,real'),('zoom','ca',0,0,13,CN,CZ,'plain,bone'),('fault','ca',0,40,13,CZ,CZ,'plain,bone')],
 'row':[('rep','s',0,40,25,RW,RW,'plain,real,bone')],
}
# only the bones the exercise is about
LEGBACK=('spine','disc','pelvis','femur','tibia','patella'); BONESET={'b':LEGBACK,'bh':LEGBACK,'r':LEGBACK,'rf':LEGBACK,'c':LEGBACK,'ci':LEGBACK,'cu':LEGBACK,'g':LEGBACK,'rx':LEGBACK,'rs':LEGBACK,'rw':LEGBACK,'ca':('spine','disc','pelvis','femur'),'s':('spine','disc','rib','front','clavicle','scapula','humerus','ulna','radius')}
ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
def cam(a,b,u): u=ez(u); return (tuple(p+(q-p)*u for p,q in zip(a[0],b[0])),)+tuple(p+(q-p)*u for p,q in zip(a[1:],b[1:]))
