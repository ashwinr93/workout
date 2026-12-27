# names.py: names on the picture, each tied to its place by a line, and one quiet heading saying what is being shown. In the app these would be real text over the film.
from backdrop import *; from PIL import ImageDraw,ImageFont
import json,os
O=os.path.dirname(os.path.abspath(__file__))+'/../out/'; FONT='/System/Library/Fonts/Helvetica.ttc'
def names(im,at,put,alpha=1.,heading=None):      # at: name -> spot on the body (0..1); put: name -> (where the words stand, the words)
    w,h=im.size; k=3; L=Image.new('RGBA',(w*k,h*k),(0,0,0,0)); d=ImageDraw.Draw(L); f=ImageFont.truetype(FONT,round(h*k*.046)); a=round(255*alpha)
    for n,((x,y),words) in put.items():
        if not at.get(n): continue
        ax,ay=at[n]; b=d.textbbox((0,0),words,font=f); tw,th=b[2],b[3]; X,Y=x*w*k,y*h*k; g=h*k*.014; dx=(ax-x)*w*k
        if abs(dx)<tw/2+g: sx,sy=X,Y+th*.75*(1 if ay>y else -1)
        else: sx,sy=X+(tw/2+g)*(1 if dx>0 else -1),Y
        r=h*k*.0085; dk=(16,24,36,a); d.line([(sx,sy),(ax*w*k,ay*h*k)],fill=(16,24,36,round(a*.8)),width=round(h*k*.0085)); d.ellipse([ax*w*k-r*1.7,ay*h*k-r*1.7,ax*w*k+r*1.7,ay*h*k+r*1.7],fill=dk)      # a dark edge, so it shows on pale bone
        d.line([(sx,sy),(ax*w*k,ay*h*k)],fill=(255,255,255,round(a*.9)),width=max(2,round(h*k*.0028))); d.ellipse([ax*w*k-r,ay*h*k-r,ax*w*k+r,ay*h*k+r],fill=(255,255,255,a)); d.text((X-tw/2,Y-th/2),words,font=f,fill=(255,255,255,a))
    if heading: d.text((h*k*.045,h*k*.045),heading,font=ImageFont.truetype(FONT,round(h*k*.050)),fill=(214,224,236,a))
    im=im.convert('RGBA'); im.alpha_composite(L.resize((w,h),Image.LANCZOS)); return im.convert('RGB')
