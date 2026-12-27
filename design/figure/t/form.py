# form.py: the shape of each muscle on the dense surface: how far in from its edge (cm), a coordinate along its fibres, and where it turns to tendon
import numpy as np, os, time; S=os.environ.get('FIG',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'; t0=time.time()
z=np.load(S+'data/fields.npz'); lab=z['lab']; KEYS=list(z['keys']); H=np.load(S+'data/lab2.npz')['H'].astype('f8'); E=np.load(S+'data/E3.npy'); n=len(lab); a,b=E[:,0],E[:,1]; deg=np.bincount(E.ravel(),minlength=n)
nb=lambda x:(np.bincount(a,x[b],n)+np.bincount(b,x[a],n))/deg
L=np.linalg.norm(H[a]-H[b],axis=1); d=np.full(n,9.); q=lab[a]!=lab[b]; d[a[q]]=0; d[b[q]]=0
for i in range(60):
    p=d.copy(); np.minimum.at(d,a,p[b]+L); np.minimum.at(d,b,p[a]+L)
    if np.abs(p-d).max()<.01: break
d[lab<0]=0; e=d.copy()
for _ in range(12): e=.4*e+.6*nb(e)
d=np.where(lab>=0,np.minimum(e,np.maximum(d*1.6,.0)),0)
# along the fibres: at right angles to the direction the fibre count grows in
ph=z['phase']; al=np.zeros(n); td=np.zeros(n)
END={'rf':.17,'vl':.10,'vm':.08,'bf':.16,'st':.26,'sm':.20,'gasM':.12,'gasL':.12,'soleus':.35,'biceps':.10,'triLong':.16,'triLat':.12,'triMed':.2,'foreExt':.30,'foreFlex':.30,'brachiorad':.38,'tibA':.4,'fib':.45,'extDig':.45}   # the share at the lower end that is tendon (by eye, from anatomy plates)
for k,key in enumerate(KEYS):
    for sg in(1,-1):
        m=np.where((lab==k)&(H[:,2]*sg>0))[0]
        if len(m)<50: continue
        P=H[m]; c=P.mean(0); A=np.c_[P-c,np.ones(len(m))]; g=np.linalg.lstsq(A,ph[m],rcond=None)[0][:3]; g/=np.linalg.norm(g)+1e-9; U,s,Vt=np.linalg.svd((P-c)[::max(1,len(P)//3000)],full_matrices=False); v=np.cross(Vt[2],g); al[m]=(P-c)@(v/(np.linalg.norm(v)+1e-9))
        if key in END: y=(P[:,1]-np.percentile(P[:,1],.5))/np.ptp(np.percentile(P[:,1],[.5,99.5])); f=END[key]; x=np.clip((y-.55*f)/(.9*f),0,1); td[m]=1-x*x*(3-2*x)
        if key=='lat': x=np.clip((np.abs(P[:,2])-3.5-np.clip(112-P[:,1],0,14)*.42)/2.2,0,1); td[m]=1-x*x*(3-2*x)
        if key in('trapM','trapL','rhom'): x=np.clip((np.abs(P[:,2])-1.0)/1.6,0,1); td[m]=.9*(1-x)
for _ in range(6): td=.4*td+.6*nb(td)
np.savez(S+'data/form.npz',dist=d.astype('f4'),along=al.astype('f4'),tendon=td.astype('f4')); print(i,round(time.time()-t0,1),np.percentile(d[lab>=0],[10,50,90,99]))
