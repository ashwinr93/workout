# names.py: the working muscles' names on the picture, each tied to its muscle by a line. In the app these would be real text over the film.
from backdrop import *; from PIL import ImageDraw,ImageFont
import json,os
O=os.path.dirname(os.path.abspath(__file__))+'/../out/'; NAME={'glutes':'Glutes','hams':'Hamstrings','quads':'Quads','lats':'Lats','upperback':'Upper back'}
PLACE={'r':{'glutes':(.17,.40),'hams':(.17,.60)},'g':{'quads':(.80,.60),'glutes':(.20,.60)},'s':{'lats':(.27,.12),'upperback':(.60,.07)}}      # where each name stands
AT={('g','quads'):(.605,.688),('g','glutes'):(.415,.70),('s','upperback'):(.70,.215),('s','lats'):(.58,.27)}
def names(im,key,i=0,alpha=1.):
    A=json.load(open(f'{O}anchors-{key}.json')); w,h=im.size; k=3; L=Image.new('RGBA',(w*k,h*k),(0,0,0,0)); d=ImageDraw.Draw(L); f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',round(h*k*.046)); a=round(255*alpha)
    for m,(x,y) in PLACE[key].items():
        n=A[m]; ax,ay=AT.get((key,m)) or n[min(i,len(n)-1)]; b=d.textbbox((0,0),NAME[m],font=f); tw,th=b[2],b[3]; X,Y=x*w*k,y*h*k; left=x<ax; sx=X+tw/2+h*k*.014 if left else X-tw/2-h*k*.014
        if abs(ax-x)*w*k<tw/2: sx,sy=X,Y+th*.75
        else: sy=Y
        d.line([(sx,sy),(ax*w*k,ay*h*k)],fill=(255,255,255,round(a*.75)),width=max(2,round(h*k*.0028))); r=h*k*.0075; d.ellipse([ax*w*k-r,ay*h*k-r,ax*w*k+r,ay*h*k+r],fill=(255,255,255,a)); d.text((X-tw/2,Y-th/2),NAME[m],font=f,fill=(255,255,255,a))
    im=im.convert('RGBA'); im.alpha_composite(L.resize((w,h),Image.LANCZOS)); return im.convert('RGB')
if __name__=='__main__':
    S=Image.new('RGB',(3*565+28,3*534-14+64),'white'); d=ImageDraw.Draw(S)
    for j,(l,t) in enumerate((('real','1   Real muscle'),('green','2   Same muscle, in green'),('warm','3   Warm glow'))):
        d.text((j*579+2,16),t,(20,26,31),ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',30))
        for i,v in enumerate('rsg'): S.paste(names(lay(Image.open(f'{O}tis-{v}-{l}.png'),'night'),v),(j*579,64+i*534))
    S.save(O+'../page/muscle-options.jpg',quality=91)
