# rack.py: a rack for a barbell (barbell.py): two uprights, a hook on each and a safety arm from each, every height given. For the back squat, the bench press and the overhead press. Read by moves.py straight after barbell.py. All cm, true sizes.
# A pose puts it in its props with rck_at(where the bar's middle lies along x when it hangs in the hooks, how high it lies there, how high the safety arms' tops are). He stands on the side the hooks and arms point to: d=-1, he faces +x into the rack; d=1, the other way round. A height of None leaves that pair out. Heights are over the floor.
RCK_Z=58.5      # each upright from the middle: outside his hands, inside the bar's sleeves (which start at 65.5)
RCK_TUBE,RCK_TALL=3.4,178.      # half an upright's width; how tall it stands
RCK_OUT=8.4      # from the bar in the hooks to the middle of the uprights
RCK_LIP=4.6      # how far the front of a hook stands above the bar's underside: the bar must rise this much, and a little, to come out
RCK_ARM=64.      # how far a safety arm reaches from its upright
RCK_COL={'rckframe':('#3a424c',.42),'rckarm':('#aab2bb',.36),'rckhook':('#c9862b',.45),'rckpad':('#1d2126',.6),'rckhole':('#14171b',.8)}
RCK_KINDS=tuple(RCK_COL); BBL_COL.update(RCK_COL)      # made by barbell.py's bbl_mat; tones.py and the masks in joints.py know the rack by RCK_KINDS
def rck_at(x,hook,arm,d=-1,tall=RCK_TALL,reach=RCK_ARM): return('rack',float(x),None if hook is None else float(hook),None if arm is None else float(arm),float(d),float(tall),float(reach))
def rck_parts(p):      # its boxes: two corners and a colour, in cm
    _,x,hook,arm,d,tall,reach=p; T=RCK_TUBE; o=[]; up=x-d*RCK_OUT; X=lambda a,b:(min(up+d*a,up+d*b),max(up+d*a,up+d*b))      # a, b: from the uprights' middle towards him
    for s in(1.,-1.):
        z=s*RCK_Z; B=lambda a,b,y0,y1,w,m,at=z:o.append(((X(a,b)[0],FL+y0,at-w),(X(a,b)[1],FL+y1,at+w),m))
        B(-T,T,5.,tall,T,'rckframe'); B(-42.,30.,0.,5.,T,'rckframe'); B(-T-.3,T+.3,5.,13.,T+.5,'rckframe')
        if hook is not None: c=RCK_OUT; y=hook-BBL_SHAFT; B(T,T+.8,y-7.,y+7.,2.9,'rckhook'); B(T,c+3.4,y-3.4,y-.5,2.4,'rckhook'); B(c+2.2,c+3.6,y-3.4,y+RCK_LIP,2.4,'rckhook'); B(T+.8,c+2.2,y-.5,y,2.3,'rckpad')      # the plate on the upright, the shelf, its lip, a soft lining
        if arm is not None: B(T,T+.8,arm-12.,arm+4.,2.9,'rckarm'); B(T,T+reach,arm-6.6,arm-.9,2.5,'rckarm'); B(T+.8,T+reach-.4,arm-.9,arm,2.2,'rckpad'); B(T+reach-1.2,T+reach,arm-6.6,arm+3.,2.5,'rckarm')
    o.append(((X(-42.,-36.)[0],FL,-RCK_Z+T),(X(-42.,-36.)[1],FL+5.,RCK_Z-T),'rckframe')); return o
def rck_near(X,p):      # how far each point is from it; less than 0 is inside
    q=np.full(len(X),9e9)
    for a,b,_ in rck_parts(p): e=np.maximum(np.array(a)-X,X-np.array(b)); q=np.minimum(q,np.linalg.norm(np.maximum(e,0),axis=1)+np.minimum(e.max(1),0))
    return q
def rck_bar(q,p):      # how far a bar (bbl_bar) is above the safety arms, and above being caught by the lips of the hooks
    c=q[1]; return float(c[1]-BBL_SHAFT-FL-p[3]) if p[3] is not None else None, float(c[1]-BBL_SHAFT-FL-(p[2]-BBL_SHAFT+RCK_LIP)) if p[2] is not None else None
def rck_make(p):
    out=[]
    for a,b,m in rck_parts(p): out+=box(a,b,bbl_mat(m),.25 if m=='rckpad' else .55)
    _,x,_,_,d,tall,_=p; up=x-d*RCK_OUT
    for s in(1.,-1.):      # the holes the hooks and arms pin into: on the sides that face in and out and towards him
        for y in np.arange(26.,tall-4,8.):
            for ax,r in((np.array([0,0,1.]),RCK_TUBE),(np.array([1.,0,0]),RCK_TUBE)): out.append(bbl_turned([(-r-.06,.95),(r+.06,.95)],np.array([up,FL+y,s*RCK_Z]),ax,'rckhole',20))
    return out
def rck_load(c,ax,r,plate,clip): return('rckload',np.array(c,float),unit(np.array(ax,float)),float(r),float(plate),float(clip))      # a bar being loaded: how far out from its place each plate, and each collar, still is (cm; None: not there)
def rck_loadmake(c,ax,r,plate,clip):
    _,pl,l,p=bbl_out(r); e=BBL_LONG/2; o=[bbl_turned([(-BBL_IN,BBL_SHAFT),(BBL_IN,BBL_SHAFT)],c,ax,'bblsteel',48)]; R,W=BBL_LIP; q,w=BBL_CLIP; S_=BBL_SLEEVE
    for s in(1.,-1.):
        a=ax*s; o+=[bbl_turned([(BBL_IN,1.2),(BBL_IN,R-.4),(BBL_IN+.4,R),(l,R),(l,1.2)],c,a,'bblsteel'),bbl_turned([(l-.1,S_),(e-.3,S_),(e,S_-.3)],c,a,'bblsteel',64)]
        if plate is not None: k=c+a*plate; o+=[bbl_turned(pl,k,a,'bblplate',160),bbl_turned([(l-.12,3.),(l-.12,5.),(l+.2,5.3),(p-.2,5.3),(p+.12,5.),(p+.12,2.)],k,a,'bblhub')]
        if clip is not None: o+=[bbl_turned([(p,2.),(p,q-.35),(p+.35,q),(p+w-.35,q),(p+w,q-.35),(p+w,2.)],c+a*clip,a,'bblclip')]
    return o
_rck_make=make
def make(props,iron,chrome,pad):
    out=_rck_make([p for p in props if p[0] not in('rack','rckload')],iron,chrome,pad)
    for p in props: out+=rck_make(p) if p[0]=='rack' else rck_loadmake(*p[1:]) if p[0]=='rckload' else []
    return out
