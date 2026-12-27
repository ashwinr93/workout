# names.py: names on the picture, each tied to its place by a line, and one quiet heading saying what is being shown. In the app these would be real text over the film.
from backdrop import *; from PIL import ImageDraw,ImageFont
import json,os
O=os.path.dirname(os.path.abspath(__file__))+'/../out/'; FONT='/System/Library/Fonts/Helvetica.ttc'
def names(im,at,put,alpha=1.,heading=None,line=None,arrow=None,size=.060):      # at: name -> spot on the body (0..1); put: name -> (where the words stand, the words); line: spots to join with a dashed line (how far to go); starting with '=', the line stays straight from first to last and the middle spot shows how far off it is
    w,h=im.size; k=3; L=Image.new('RGBA',(w*k,h*k),(0,0,0,0)); d=ImageDraw.Draw(L); f=ImageFont.truetype(FONT,round(h*k*.054)); a=round(255*alpha)
    if line:
        off=line[0]=='='; p=[(at[q][0]*w*k,at[q][1]*h*k) for q in line[off:]]
        if off: s_,m_,e_=[np.array(q) for q in p]; v=(e_-s_)/np.linalg.norm(e_-s_); foot=s_+v*((m_-s_)@v); p=[p[0],p[2]]; gap=np.linalg.norm(m_-foot)>h*k*.02
        for c_,wd in(((16,24,36,round(a*.75)),.020),((255,255,255,a),.009)):
            for (x0,y0),(x1,y1) in zip(p,p[1:]):
                L_=((x1-x0)**2+(y1-y0)**2)**.5; n=max(1,round(L_/(h*k*.045)))
                for i in range(n): u,v=(i+.2)/n,(i+.8)/n; d.line([(x0+(x1-x0)*u,y0+(y1-y0)*u),(x0+(x1-x0)*v,y0+(y1-y0)*v)],fill=c_,width=round(h*k*wd))
            if off and gap: d.line([tuple(m_),tuple(foot)],fill=c_,width=round(h*k*wd))
            for x,y in p+([tuple(m_)] if off else []): r=h*k*wd*1.25; d.ellipse([x-r,y-r,x+r,y+r],fill=c_)
    if arrow and arrow[0] in('longer','shorter'):      # a muscle between two spots: pulled apart, or pushed together; dx: how far beside it, or (beside, below), in heights of the picture
        way,n0,n1,dx=arrow[:4]; dx,dy=dx if isinstance(dx,tuple) else (dx,0.); z=1.45*(arrow[4] if len(arrow)>4 else 1); p,q=[np.array([at[n][0]*w*k+dx*h*k,at[n][1]*h*k+dy*h*k]) for n in(n0,n1)]; m=(p+q)/2; p,q=m+(p-m)*z,m+(q-m)*z; s=h*k*.044
        for col,g in(((16,24,36,round(a*.75)),h*k*.006),((255,255,255,a),0)):
            for e in(p,q):
                u=(e-m)/np.linalg.norm(e-m); t,b=(e,m+u*h*k*.018) if way=='longer' else (m+u*h*k*.018,e); v=(t-b)/np.linalg.norm(t-b); o=np.array([-v[1],v[0]])
                d.line([tuple(b),tuple(t-v*s*.7)],fill=col,width=round(h*k*.016+2*g)); d.polygon([tuple(t+v*g*1.6),tuple(t-v*(s+g)+o*(s*.7+g*1.3)),tuple(t-v*(s+g)-o*(s*.7+g*1.3))],fill=col)
    elif arrow:      # which way it turns: (spot, then three points to bend through, as steps from the spot in heights of the picture)
        n,*q=arrow; q=[(at[n][0]*w*k+x*h*k,at[n][1]*h*k+y*h*k) for x,y in q]; t=np.linspace(0,1,40)[:,None]; q=np.array(q); c=(1-t)**2*q[0]+2*t*(1-t)*q[1]+t*t*q[2]; e=c[-1]; v=(e-c[-6])/np.linalg.norm(e-c[-6]); s=h*k*.034; o=np.array([-v[1],v[0]])
        for col,wd in(((16,24,36,round(a*.75)),.024),((255,255,255,a),.012)): g=h*k*(wd-.012); d.line([tuple(p) for p in c[:-4]],fill=col,width=round(h*k*wd),joint='curve'); d.polygon([tuple(e+v*g*.9),tuple(e-v*s-v*g*.4+o*(s*.7+g*.8)),tuple(e-v*s-v*g*.4-o*(s*.7+g*.8))],fill=col)
    for n,((x,y),words) in put.items():
        if not at.get(n): continue
        ax,ay=at[n]; b=d.textbbox((0,0),words,font=f); tw,th=b[2],b[3]; X,Y=x*w*k,y*h*k; g=h*k*.014; dx=(ax-x)*w*k
        if abs(dx)<tw/2+g: sx,sy=X,Y+th*.75*(1 if ay>y else -1)
        else: sx,sy=X+(tw/2+g)*(1 if dx>0 else -1),Y
        r=h*k*.0085; dk=(16,24,36,a); d.line([(sx,sy),(ax*w*k,ay*h*k)],fill=(16,24,36,round(a*.8)),width=round(h*k*.0085)); d.ellipse([ax*w*k-r*1.7,ay*h*k-r*1.7,ax*w*k+r*1.7,ay*h*k+r*1.7],fill=dk)      # a dark edge, so it shows on pale bone
        d.line([(sx,sy),(ax*w*k,ay*h*k)],fill=(255,255,255,round(a*.9)),width=max(2,round(h*k*.0028))); d.ellipse([ax*w*k-r,ay*h*k-r,ax*w*k+r,ay*h*k+r],fill=(255,255,255,a)); d.text((X-tw/2,Y-th/2),words,font=f,fill=(255,255,255,a),align='center')
    if heading: d.text((h*k*.045,h*k*.045),heading,font=ImageFont.truetype(FONT,round(h*k*size)),fill=(214,224,236,a))
    im=im.convert('RGBA'); im.alpha_composite(L.resize((w,h),Image.LANCZOS)); return im.convert('RGB')
