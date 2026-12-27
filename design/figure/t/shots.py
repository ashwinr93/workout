# shots.py: what each film is made of. Read by joints.py (which renders the parts) and reveal.py (which cuts them together and adds the words).
# a part: name, view, from step, to step, how many, camera at its start, at its end (at, yaw, pitch, distance), which pictures. A label must be true of the pose on screen: measure.py says so.
BR=((-20,-52,0),80,8,365); DF,DB_=((8,1,0),52,10,500),((8,1,0),118,8,500); CW,CN,CZ=((-8,-3,0),58,10,650),((-7,-28,0),58,11,510),((4,4,0),66,6,345); RW=((14,-20,0),112,34,470)
PARTS={
 'bridge':[('rep','b',0,40,31,BR,BR,'plain,real')],
 'deadlift':[('front','rf',40,1,31,DF,DF,'plain'),('turn','rf',40,40,16,DF,DB_,'plain'),('rep','r',40,1,31,DB_,DB_,'plain,real,bone'),('fault','rx',0,40,13,DB_,DB_,'plain,bone')],
 'couch':[('in','ci',0,40,41,CW,CN,'plain'),('rep','c',0,40,25,CN,CN,'plain,real'),('zoom','ca',0,0,13,CN,CZ,'plain,bone'),('fault','ca',0,40,13,CZ,CZ,'plain,bone')],
 'row':[('rep','s',0,40,25,RW,RW,'plain,real,bone')],
}
# only the bones the exercise is about
LEGBACK=('spine','disc','pelvis','femur','tibia','patella'); BONESET={'b':LEGBACK,'r':LEGBACK,'rf':LEGBACK,'c':LEGBACK,'ci':LEGBACK,'g':LEGBACK,'rx':LEGBACK,'ca':('spine','disc','pelvis','femur'),'s':('spine','disc','rib','front','clavicle','scapula','humerus','ulna','radius')}
ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
def cam(a,b,u): u=ez(u); return (tuple(p+(q-p)*u for p,q in zip(a[0],b[0])),)+tuple(p+(q-p)*u for p,q in zip(a[1:],b[1:]))
