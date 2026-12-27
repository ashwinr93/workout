# smooth muscle outlines, the grooves between muscles, and which way the fibres run, on the dense surface
import numpy as np, sys, time
import os; S=os.environ.get('FIG',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'; t0=time.time()
z=np.load(S+'data/lab2.npz'); lab=z['lab'].astype(int); H=z['H'].astype('f8'); KEYS=list(z['keys']); E=np.load(S+'data/E3.npy'); n=len(lab); K=len(KEYS)
a,b=E[:,0],E[:,1]; deg=np.bincount(E.ravel(),minlength=n).astype('f4')
def nb(x): return ((np.bincount(a,x[b],n)+np.bincount(b,x[a],n))/deg).astype('f4')
handfoot=(H[:,1]<7.5)|((np.abs(H[:,2])>22)&(H[:,1]<82)); lab[handfoot]=-1
er=(np.abs(H[:,2])<4.6)&(np.abs(H[:,2])>.5)&(H[:,1]>95)&(H[:,1]<121)&(H[:,0]<6)&np.isin(lab,[KEYS.index(q) for q in('lat','trapL','erector')]+[-1]); lab[er]=KEYS.index('erector')
# atlas slips: tendons in hands and feet are left out; small islands go to their neighbours by diffusion
def cls(lab,its,w0=.75):
    best=np.full(n,-1.,'f4'); sec=np.full(n,-1.,'f4'); who=np.full(n,-1)
    for k in range(-1,K):
        x=(lab==k).astype('f4'); 
        if not x.any(): continue
        for _ in range(its): x=.3*x+.7*nb(x)
        if k<0: x=x*w0
        m=x>best; sec=np.where(m,best,np.maximum(sec,x)); who=np.where(m,k,who); best=np.where(m,x,best)
    return who,best-sec
lab1,_=cls(lab,30); print(round(time.time()-t0,1)); lab2,mg=cls(lab1,30,1.); print(round(time.time()-t0,1))
d=(lab2[a]!=lab2[b]); g=np.zeros(n,'f4'); g[a[d]]=1; g[b[d]]=1
for _ in range(3): g=.4*g+.6*nb(g)
# fibres
FAN={'lat':(6,126,17.5),'teresMaj':(6,126,17.5),'pec':(10,125,18.5),'deltF':(8,118.5,20),'deltM':(8,118.5,20),'deltR':(8,118.5,20),'gmed':(8,80,14),'gmax':(6,68,16),'trapU':(5,137,17),'trapM':(5,137,17),'trapL':(5,136,16),'infra':(5,131,19),'tfl':(10,60,14),'serratus':(2,122,9)}
ph=np.zeros(n,'f4'); 
for k,key in enumerate(KEYS):
    for sg in(1,-1):
        m=np.where((lab2==k)&(H[:,2]*sg>0))[0]
        if len(m)<50: continue
        P=H[m]; c=P.mean(0); U,s_,Vt=np.linalg.svd((P-c)[::max(1,len(P)//3000)],full_matrices=False)
        if key=='gmax': ph[m]=(P@np.array([0,.8,.6*sg]))/1.15
        elif key in FAN:
            o=np.array(FAN[key],float); o[2]*=sg; q=P-o; nrm=Vt[2]; e1=c-o; e1-=(e1@nrm)*nrm; e1/=np.linalg.norm(e1); e2=np.cross(nrm,e1); r=np.linalg.norm(q,axis=1); ang=np.arctan2(q@e2,q@e1); R=np.linalg.norm(c-o); ph[m]=ang*R/1.05
        elif key in('abs','oblique'):
            ph[m]=(P@np.array([0,.75,.66*sg]))/1.1 if key=='oblique' else P[:,2]/1.2
        else:
            t=(P-c)@Vt[0]; 
            # round a limb: the angle about the limb's own middle, spread evenly between the muscle's two edges
            x=(P-c)@Vt[1]; bins=np.linspace(t.min(),t.max(),26); bi=np.clip(np.digitize(t,bins)-1,0,24); lo=np.array([np.percentile(x[bi==j],2) if (bi==j).sum()>5 else np.nan for j in range(25)]); hi=np.array([np.percentile(x[bi==j],98) if (bi==j).sum()>5 else np.nan for j in range(25)])
            ok=~np.isnan(lo); jj=np.arange(25); lo=np.interp(jj,jj[ok],lo[ok]); hi=np.interp(jj,jj[ok],hi[ok]); ke=np.array([1,2,3,2,1])/9; lo=np.convolve(np.pad(lo,2,'edge'),ke,'valid'); hi=np.convolve(np.pad(hi,2,'edge'),ke,'valid'); mid=(bins[1:]+bins[:-1])/2
            L,Hh=np.interp(t,mid,lo),np.interp(t,mid,hi); W=np.percentile(Hh-L,75); ph[m]=(x-L)/np.maximum(Hh-L,.5)*max(4,round(W/1.05))
st=.5+.5*np.sin(2*np.pi*ph+.9*np.sin(ph*1.7)); st[lab2<0]=.5; st=nb(nb(st.astype('f4')))
np.savez(S+'data/fields.npz',lab=lab2,groove=g,margin=mg,phase=ph,keys=np.array(KEYS)); print('done',round(time.time()-t0,1),{k:int((lab2==i).sum()) for i,k in enumerate(KEYS)})
