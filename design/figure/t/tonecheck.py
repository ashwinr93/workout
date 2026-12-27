# tonecheck.py <views> <scheme=backdrop,...>: along every line where two things meet, how different are the colours either side?
# Seen four ways: as is, on a TV in a bright room (a tenth of white washed over it), and by the two common kinds of red-green colour blindness.
import sys; from backdrop import *; O=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../out/'
CV={'deutan':[[.367322,.860646,-.227968],[.280085,.672501,.047413],[-.01182,.04294,.968881]],'protan':[[.152286,1.052583,-.204868],[.114503,.786281,.099216],[-.003882,-.048116,1.051998]]}
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def lab(L): L=np.clip(L,0,None); m=np.cbrt(L@np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]]).T); return m@np.array([[.2104542553,.793617785,-.0040720468],[1.9779984951,-2.428592205,.4505937099],[.0259040371,.0782717662,-.8086757660]]).T
def box(a,r):
    for ax in(0,1):
        c=np.cumsum(np.pad(a,[(r+1,r) if i==ax else (0,0) for i in range(a.ndim)],mode='edge' if 0 else 'constant'),axis=ax); a=np.take(c,range(2*r+1,c.shape[ax]),ax)-np.take(c,range(0,c.shape[ax]-2*r-1),ax)
    return a
PAIR=(('body','back'),('kit','back'),('kit','body'),('main','body'),('help','body'),('main','help'),('main','back'),('help','back'),('kit','help'))
def classes(v):
    i=np.asarray(Image.open(f'{O}tone-{v}-id.png').convert('RGBA')).astype(int); a=i[...,3]>250; c={n:a&(np.abs(i[...,:3]-q).max(-1)<40) for n,q in(('body',(255,255,255)),('main',(255,0,0)),('help',(0,255,0)),('kit',(0,0,255)))}; c['back']=~box((a&(i[...,:3].max(-1)>60)).astype(float),1).astype(bool); return c
def look(f):
    L=lin(np.asarray(f)/255.); return {'as is':L,'bright room':(L+.1)/1.1,**{k:L@np.array(m).T for k,m in CV.items()}}
def check(v,s,t,r=5):
    C=classes(v); W={n:box(m.astype(float),r) for n,m in C.items()}; out={}
    for k,L in look(lay(Image.open(f'{O}tone-{v}-{s}.png'),t)).items():
        M={n:box(L*C[n][...,None],r) for n in C}
        for a,b in PAIR:
            q=(W[a]>12)&(W[b]>12)
            if q.sum()<150: continue
            d=np.linalg.norm(lab(M[a][q]/W[a][q][:,None])-lab(M[b][q]/W[b][q][:,None]),axis=1); out[a,b,k]=(np.median(d),np.percentile(d,15))
    return out
if __name__=='__main__':
    vs=sys.argv[1].split(','); print(f'{"":14}'+''.join(f'{a+"/"+b:>12}' for a,b in PAIR)+'   (median difference x100 / weakest stretch)')
    for st in sys.argv[2].split(','):
        s,t=st.split('='); R=[check(v,s,t) for v in vs]; print(s,'on',t)
        for k in('as is','bright room','deutan','protan'):
            row=''
            for a,b in PAIR: z=[x[a,b,k] for x in R if(a,b,k) in x]; row+=f'{(f"{100*np.mean([q[0] for q in z]):.0f}/{100*min(q[1] for q in z):.0f}" if z else "-"):>12}'
            print(f'  {k:12}'+row)
