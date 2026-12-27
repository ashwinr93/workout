exec(open(__import__('os').environ['FIG']+'/t/joints.py').read().split("\nif __name__=='__main__' and")[0])
s='.R'; h,e,w=head('upperarm01'+s),head('lowerarm01'+s),head('wrist'+s)
def look(tag,P,X,D=None):
    a,b,c=(P[IDX[k+s]] for k in('upperarm01','lowerarm01','wrist')) if P is not None else (h,e,w)
    u=unit(b-a); f=unit(c-b); line=unit(c-a); off=(b-a)-((b-a)@line)*line
    print('LOG',tag,'bend',round(float(np.degrees(np.arccos(np.clip(u@f,-1,1)))),1),'elbow off the straight line, cm (front+,up,out+)',off.round(1))
    own_=np.argmax(WB,1); ids=[i for n,i in IDX.items() if n in('upperarm01'+s,'upperarm02'+s,'lowerarm01'+s,'lowerarm02'+s,'wrist'+s)]; Y=X[np.isin(own_,ids)]; r=[]
    L=np.linalg.norm(c-a)
    for t in np.linspace(.25,.95,8):
        q=a+line*L*t; m=np.abs((Y-q)@line)<1.2; z=Y[m]-q
        r.append((round(float(z[:,0].max()),1),round(float(z[:,0].min()),1)))
    print('LOG    front and back edge of the arm beside that line, cm, shoulder to wrist',r)

def seen(tag,P,X):      # the bend of the arm you can see: the middle of the flesh, above the elbow against below it, from the side
    a,b,c=(P[IDX[k+s]] for k in('upperarm01','lowerarm01','wrist')) if P is not None else (h,e,w); line=unit(c-a); L=np.linalg.norm(c-a); fr_=unit(np.array([1.,0,0])-line[0]*line); own_=np.argmax(WB,1); Y=X[np.isin(own_,[i for n,i in IDX.items() if n in('upperarm01'+s,'upperarm02'+s,'lowerarm01'+s,'lowerarm02'+s,'wrist'+s)])]; r=[]
    for t in(.3,.36,.42,.62,.75,.88): m=np.abs((Y-a-line*L*t)@line)<1.2; z=(Y[m]-a)@fr_; r.append((L*t,(z.max()+z.min())/2))
    r=np.array(r); g=[np.degrees(np.arctan(np.polyfit(*r[q].T,1)[0])) for q in(slice(0,3),slice(3,6))]; print('LOG',tag,'skeleton bend',round(float(np.degrees(np.arccos(unit(b-a)@unit(c-b)))),1),'bend you can see (minus = bent backwards)',round(float(g[1]-g[0]),1))
seen('rest',None,RESTB)
for ex in('rdl',):
    for k in(40,30,20,10,1):
        D,P,pr=pose(ex,mixF(ex,k)); X=deform(D,P); seen(f'{ex} {k}',P,X)
