# lay his surface over the anatomy atlas's own skin (same person as the atlas's muscles): limbs turned to the atlas's bones,
# then drawn on smoothly, so every muscle of the atlas can be read straight off under each point of him
import sys; sys.path.insert(0,__import__('os').environ['FIG']+'/t')
from rig import *; from bp import obj
import time
t0=time.time()
def at(v): return np.stack([-v[:,1],v[:,2],-v[:,0]],1)/10
sv,sf=obj('FMA7163'); sv=at(sv)
fn=np.cross(sv[sf[:,1]]-sv[sf[:,0]],sv[sf[:,2]]-sv[sf[:,0]]); vn=np.zeros_like(sv)
for i in range(3): np.add.at(vn,sf[:,i],fn)
vn=unit(vn); print('LOG skin',sv.min(0).round(1),sv.max(0).round(1),'outward?',float(((sv-sv.mean(0))*vn).sum(1).mean()))
B=lambda id: at(obj(id)[0])
def ends(id,frac=.06):
    v=B(id); o=np.argsort(v[:,1]); n=max(8,int(len(v)*frac)); return v[o[-n:]].mean(0),v[o[:n]].mean(0)
P={}
for s,fe,ti,ta,hu,ul,ra in(('.R','FMA24474','FMA24477','FMA24482','FMA23130','FMA23467','FMA23464'),('.L','FMA24475','FMA24478','FMA24483','FMA23131','FMA23468','FMA23465')):
    f=B(fe); top=f[f[:,1]>f[:,1].max()-5]; m=np.argmin(np.abs(top[:,2])); hd=top[np.abs(top[:,2])<np.abs(top[:,2]).min()+4.6].mean(0)
    kn=(ends(fe)[1]+ends(ti)[0])/2; an=B(ta).mean(0); h=B(hu); tp=h[h[:,1]>h[:,1].max()-4.5]; sh=tp.mean(0); el=ends(hu)[1]; wr=(ends(ul)[1]+ends(ra)[1])/2
    P[s]=dict(hip=hd,knee=kn,ank=an,sh=sh,el=el,wr=wr); print('LOG',s,{k:v.round(1).tolist() for k,v in P[s].items()})
# his joints
I=np.eye(3); seg={}
def swing(a,b): return aim(I,a,b)
def st(b,h,hE,A,axis,k,g=1.): a=unit(axis); seg[b]=(h,hE,A@(g*(I-np.outer(a,a))+k*np.outer(a,a)))
hc=(head('upperleg01.L')+head('upperleg01.R'))/2; sc=(head('upperarm01.L')+head('upperarm01.R'))/2; hE=(P['.L']['hip']+P['.R']['hip'])/2; sE=(P['.L']['sh']+P['.R']['sh'])/2
hisH=RESTB[:,1].max()-RESTB[:,1].min(); G=(sv[:,1].max()-sv[:,1].min())/hisH; print('LOG size',G)
ky=(sE[1]-hE[1])/(sc[1]-hc[1])
for b in KEEP:
    s=b[-2:]
    if b.startswith(('upperleg','lowerleg','foot')):
        h0,k0,a0=head('upperleg01'+s),head('lowerleg01'+s),head('foot'+s); q_=P[s]
        if b.startswith('upperleg'): st(b,h0,q_['hip'],swing(k0-h0,q_['knee']-q_['hip']),k0-h0,np.linalg.norm(q_['knee']-q_['hip'])/np.linalg.norm(k0-h0),G)
        elif b.startswith('lowerleg'): st(b,k0,q_['knee'],swing(a0-k0,q_['ank']-q_['knee']),a0-k0,np.linalg.norm(q_['ank']-q_['knee'])/np.linalg.norm(k0-a0),G)
        else: seg[b]=(a0,q_['ank'],G*I)
    elif b.startswith(('shoulder01','upperarm','lowerarm','wrist','meta','finger')):
        h0,k0,a0=head('upperarm01'+s),head('lowerarm01'+s),head('wrist'+s); q_=P[s]; A1=swing(k0-h0,q_['el']-q_['sh']); A2=swing(a0-k0,q_['wr']-q_['el'])
        if b.startswith('shoulder'): st(b,h0,q_['sh'],slerp(I,A1,.5),k0-h0,G,G)
        elif b.startswith('upperarm'): st(b,h0,q_['sh'],A1,k0-h0,np.linalg.norm(q_['el']-q_['sh'])/np.linalg.norm(k0-h0),G)
        elif b.startswith('lowerarm'): st(b,k0,q_['el'],A2,a0-k0,np.linalg.norm(q_['el']-q_['wr'])/np.linalg.norm(k0-a0),G)
        else: seg[b]=(a0,q_['wr'],G*A2)
    elif b.startswith(('root','pelvis','spine05')): seg[b]=(hc,hE,np.diag([G,ky,G]))
    elif b.startswith(('neck','head')): seg[b]=(sc,sE,np.diag([G,G,G]))
    else: seg[b]=(sc,sE,np.diag([G,ky,G]))
X=np.zeros_like(RESTB)
for k,b in enumerate(KEEP): h,e,M=seg[b]; X+=WB[:,k][:,None]*((RESTB-h)@M.T+e)
X0=X.copy(); bvh=BVHTree.FromPolygons([tuple(v) for v in sv],sf.tolist())
def nrm(X):
    n=np.zeros_like(X); fn=np.cross(X[quadsB[:,2]]-X[quadsB[:,0]],X[quadsB[:,3]]-X[quadsB[:,1]])
    for i in range(4): np.add.at(n,quadsB[:,i],fn)
    return unit(n)
handw=sum(WB[:,IDX[b]] for b in KEEP if b.startswith(('finger','metac','wrist'))); hdw=WB[:,IDX['head']]
sfn=unit(fn)
for it,(r,sm) in enumerate([(6,150),(5,100),(5,70),(4,50),(4,35),(3,25),(3,15),(3,10),(2,6),(2,4),(2,3)]):
    n=nrm(X); d=np.zeros_like(X); w=np.zeros(len(X))
    for i in range(len(X)):
        if handw[i]>.5: continue
        best=None; c,nn_,t,ds=bvh.find_nearest(Vector(X[i]),r)
        if c is not None and abs(np.array(nn_)@n[i])>.5: best=np.array(c)
        if best is not None: d[i]=best-X[i]; w[i]=1
    w=w[:,None]; D_=d*w; 
    for _ in range(sm): D_=nbr(D_); w=nbr(w)
    X=X+np.where(w>.02,D_/np.maximum(w,.02),0)*np.clip(w*2,0,1); print('LOG',it,'missed',int((np.linalg.norm(d,axis=1)==0).sum()),'gap',np.percentile(np.linalg.norm(d,axis=1),[50,90,99]).round(2),round(time.time()-t0,1))
np.save(S+'data/reg.npy',X); np.save(S+'data/reg0.npy',X0)
