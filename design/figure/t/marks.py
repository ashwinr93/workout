# marks.py: polished lines and words over the picture. Lines are traced from the outline of his body in that very picture, so they follow his back or thigh instead of cutting through it.
import numpy as np; from PIL import Image,ImageChops,ImageDraw,ImageFont,ImageFilter
def gf(r,b,mode=None): k=np.exp(-.5*(np.arange(-3*b,3*b+1)/b)**2); return np.convolve(np.pad(r,3*b,mode='edge'),k/k.sum(),'valid')      # a soft running average
SF='/System/Library/Fonts/SFNS.ttf'; K=3; WHITE=(255,255,255); GREEN=(61,220,151); AMBER=(255,176,84); DARK=(10,14,20)
def font(px,wt):
    f=ImageFont.truetype(SF,round(px)); f.set_variation_by_axes([100,min(96,max(17,px/K)),400,wt]); return f
def wrap(q,f,w,d):      # as a browser breaks a line
    r=['']
    for x in q.split():
        if r[-1] and d.textlength(r[-1]+' '+x,font=f)>w: r.append(x)
        else: r[-1]=(r[-1]+' '+x).strip()
    return '\n'.join(r)
def outline(alpha,p,q,side,off=.012,lo=0.,hi=1.,n=70,soft=5,bend=None,clear=False):      # bend 0: a straight stick laid against him, 1: one even curve, None: his very edge; clear: no part of the line or curve nearer him than off. The body's edge beside the line p to q (0..1): from each point walk outwards (side 1: to the left of p->q as seen) to the last bit of him, then stand off a little
    A=np.asarray(alpha)>110; h,w=A.shape; p,q=[np.array([a[0]*w,a[1]*h]) for a in(p,q)]; v=q-p; L=np.linalg.norm(v); v/=L; o=np.array([v[1],-v[0]])*side; r=[]
    for t in np.linspace(lo,hi,n):
        c=p+v*L*t; s=0; last=0
        while s<h*.30:
            x,y=(c+o*s).astype(int)
            if 0<=x<w and 0<=y<h and A[y,x]: last=s
            elif s-last>h*.02: break
            s+=1
        r.append(last)
    raw=np.array(r,float); r=gf(raw,soft); t_=np.linspace(0,1,n)
    if bend is not None: c=np.polyval(np.polyfit(t_,r,bend+1),t_); r=c+((raw-c).max() if clear else np.percentile(r-c,96) if bend==0 else 0)      # a straight back must look straight: the outline itself is an S
    r=r+off*h
    return [tuple((p+v*L*t+o*d)/np.array([w,h])) for t,d in zip(np.linspace(lo,hi,n),r)]
class Pen:
    def __init__(s,im): s.im=im.convert('RGBA'); s.w,s.h=im.size; s.L=Image.new('RGBA',(s.w*K,s.h*K)); s.G=Image.new('RGBA',(s.w*K,s.h*K)); s.u=s.h*K      # G: what glows or shades, blurred underneath
    def px(s,p): return [(x*s.w*K,y*s.h*K) for x,y in p]
    def stroke(s,pts,col,wd,a=1.,glow=0.,taper=.0,shade=.55):      # one even, round-ended line; taper: how much of each end thins away
        p=np.array(s.px(pts)); n=max(2,int(np.linalg.norm(np.diff(p,axis=0),axis=1).sum()/(s.u*.0012))); c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; t=np.linspace(0,c[-1],n); x,y=np.interp(t,c,p[:,0]),np.interp(t,c,p[:,1]); z=t/c[-1]
        e=np.ones(n) if not taper else np.clip(np.minimum(z,1-z)/taper,0,1)**.6
        for D,cc,m,al in((s.G,DARK,2.6,shade),(s.G,col,3.4,glow),(s.L,col,1.,1.)):
            if not al: continue
            M=Image.new('L',D.size); d=ImageDraw.Draw(M)
            for X,Y,E in zip(x,y,e): r=s.u*wd*m*(.25+.75*E)/2; d.ellipse([X-r,Y-r,X+r,Y+r],fill=round(255*a*al))
            D.alpha_composite(Image.merge('RGBA',[Image.new('L',D.size,v) for v in cc]+[M]))
    def head(s,tip,way,col,size,a=1.):      # an open arrowhead
        X,Y=s.px([tip])[0]; v=np.array(way,float); v/=np.linalg.norm(v); o=np.array([-v[1],v[0]]); g=size*s.h
        s.stroke([((X+(-v+o*z)[0]*g*K)/(s.w*K),(Y+(-v+o*z)[1]*g*K)/(s.h*K)) if z else tip for z in(.85,0,-.85)],col,.0085,a)
    def text(s,xy,title,sub=None,size=.056,col=WHITE,anchor='l',pill=False,dot=None,a=1.,wide=None):      # a bold line and a quieter one beneath it; wide: wrapped at this share of the picture's width
        d=ImageDraw.Draw(s.L); f=font(s.u*size,640); g=font(s.u*size*.70,440); X,Y=s.px([xy])[0]
        if wide: title,sub=(q and wrap(q,k,wide*s.w*K,d) for q,k in((title,f),(sub,g)))
        lines=[(q,f,col,1.) for q in title.split('\n')]+([(q,g,(196,206,219),1.) for q in sub.split('\n')] if sub else [])
        ws=[d.textlength(q,font=k) for q,k,_,_ in lines]; hs=[k.size*1.16 for _,k,_,_ in lines]; W,H=max(ws),sum(hs); dx=s.u*size*.62 if dot else 0; x0=X-(W+dx if anchor=='r' else (W+dx)/2 if anchor=='m' else 0); y0=Y
        if pill:
            m,mv=s.u*size*.50,s.u*size*.30; d.rounded_rectangle([x0-m,y0-mv,x0+W+dx+m,y0+H+mv],radius=min(s.u*size*.62,(H+2*mv)/2),fill=(16,21,29,round(215*a)),outline=(255,255,255,round(34*a)),width=round(s.u*.0014))
        else:
            q=ImageDraw.Draw(s.G); y=y0
            for (t,k,_,_),h_ in zip(lines,hs): q.text((x0+dx,y),t,font=k,fill=DARK+(round(200*a),)); y+=h_
        if dot: r=s.u*size*.17; cy=y0+hs[0]*.52; d.ellipse([x0,cy-r,x0+2*r,cy+r],fill=dot+(round(255*a),))
        y=y0
        for (t,k,c,_),w_,h_ in zip(lines,ws,hs): d.text((x0+dx,y),t,font=k,fill=c+(round(255*a),)); y+=h_
    def done(s):
        for L,b in((s.G,.006),(s.L,0)):
            L=L.resize((s.w,s.h),Image.LANCZOS); s.im.alpha_composite(L.filter(ImageFilter.GaussianBlur(b*s.h)) if b else L)
        return s.im.convert('RGB')
