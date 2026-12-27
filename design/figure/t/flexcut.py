# flexcut.py: the deadlift's muscles at work, cut from flex.py's frames. flexcut.py work <out.mp4>: the new rep; compare <out.mp4>: today's fixed muscle beside it, same camera, same moments; stills <folder> <seconds,...>
import sys,os,subprocess; from names import *
F=30; e=lambda x:x*x*(3-2*x); LEN=json.load(open(O+'../data/lengths.json')); N_=31
L_=lambda i:float(np.interp(40-39*i/(N_-1),range(41),LEN['bf']['flesh']))/LEN['bf']['flesh'][40]      # the hamstring's flesh now against standing
DOWN,UP='Down: working as they lengthen','Up: working as they shorten'
# seconds, from and to (0 standing, 1 bottom), heading, arrow (1 longer, -1 shorter)
REP=[(2.4,0,1,DOWN,1),(.9,1,1,DOWN,1),(2.,1,0,UP,-1),(.9,0,0,UP,-1)]; SEG=[(.5,0,0,None,0)]+REP+REP
_c={}
def pics(d):
    if d not in _c: _c[d]=[lay(Image.open(f'{O}flex-{d}/{x}').convert('RGBA'),'night') for x in sorted(os.listdir(O+'flex-'+d))]
    return _c[d]
A=json.load(open(O+'anchors-flex-rep.json')) if os.path.exists(O+'anchors-flex-rep.json') else None
def arrows(im,i,way,alpha):      # beside the near hamstring, as long as its flesh is: pulled apart as it lengthens, pushed together as it shortens
    w,h=im.size; k=3; L=Image.new('RGBA',(w*k,h*k),(0,0,0,0)); d=ImageDraw.Draw(L); a=round(255*alpha); p,q=(np.array(A[n][i])*[w*k,h*k] for n in('ham0','ham1')); v=(q-p)/np.linalg.norm(q-p); c=(p+q)/2+np.array([-h*k*.165,-h*k*.01]); R=h*k*.105*L_(i); s=h*k*.034; gap=h*k*.018
    for col,wd in(((16,24,36,round(a*.75)),.024),((255,255,255,a),.012)):
        g=h*k*(wd-.012)
        for sg in(1,-1):
            t,b=(c+v*sg*R,c+v*sg*gap) if way>0 else (c+v*sg*gap,c+v*sg*R); u=(t-b)/np.linalg.norm(t-b); n=np.array([-u[1],u[0]]); d.line([tuple(b),tuple(t-u*s*.7)],fill=col,width=round(h*k*wd)); d.polygon([tuple(t+u*g*.9),tuple(t-u*s-u*g*.4+n*(s*.7+g*.8)),tuple(t-u*s-u*g*.4-n*(s*.7+g*.8))],fill=col)
    im=im.convert('RGBA'); im.alpha_composite(L.resize((w,h),Image.LANCZOS)); return im.convert('RGB')
PUT={'gmax':((.13,.30),'Glutes'),'ham':((.17,.88),'Hamstrings')}
def frame(t,look='real',intro=True):
    Z=1.5 if intro else 0.
    if t<Z: p=pics('zoom-plain'); return p[round(e(t/Z)*(len(p)-1))]
    T=Z
    for j,s in enumerate(SEG):
        if t<T+s[0] or j==len(SEG)-1: break
        T+=s[0]
    x=min(1,(t-T)/s[0]); i=round((s[1]+(s[2]-s[1])*e(x))*(N_-1)); im=pics('rep-'+look)[i]; el,left=t-T,T+s[0]-t; at={n:q[i] for n,q in A.items()}; at['ham']=[.72*a+.28*b for a,b in zip(at['ham0'],at['ham1'])]; new=look=='real'
    if t-Z<.5 and intro: im=Image.blend(pics('zoom-plain')[-1],im,e((t-Z)/.5))
    im=names(im,at,PUT,min(1,(t-Z)/.5))
    if not new: return title(im,'Muscles working',min(1,(t-Z)/.5))
    if s[3]:
        pv,nx=SEG[j-1],SEG[(j+1)%len(SEG)]; f=min(1 if pv[3]==s[3] else min(1,el/.3),1 if nx[3]==s[3] and j<len(SEG)-1 else max(0,min(1,left/.25))); im=arrows(title(im,s[3],f),i,s[4],f)
    return im
def title(im,words,alpha):      # the heading on its own dark strip, since the close view puts his back behind it
    w,h=im.size; L=Image.new('RGBA',(w*2,h*2),(0,0,0,0)); d=ImageDraw.Draw(L); f=ImageFont.truetype(FONT,round(h*2*.060)); b=d.textbbox((0,0),words,font=f); x,y=h*2*.045,h*2*.045; g=h*2*.022; d.rounded_rectangle([x-g,y-g*.5,x+b[2]+g,y+b[3]+g],g,fill=(15,20,27,round(225*alpha))); d.text((x,y),words,font=f,fill=(228,235,244,round(255*alpha))); im=im.convert('RGBA'); im.alpha_composite(L.resize((w,h),Image.LANCZOS)); return im.convert('RGB')
def both(t):
    a,b=frame(t,'today',False),frame(t,'real',False); w,h=a.size; top=round(h*.10); g=round(w*.02); s=Image.new('RGB',(2*w+g,h+top),(255,255,255)); d=ImageDraw.Draw(s); f=ImageFont.truetype(FONT,round(h*.058))
    for x,im,n in((0,a,'Today'),(w+g,b,'New')): s.paste(im,(x,top)); d.text((x+w*.02,top*.18),n,font=f,fill=(20,26,34))
    return s
def write(fn,sec,out,scale='trunc(iw/2)*2:trunc(ih/2)*2'):
    p=None; n=round(sec*F)
    for i in range(n):
        im=fn(i/F)
        if p is None: w,h=im.size; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(F),'-i','-','-vf',f'scale={scale}:out_color_matrix=bt709','-c:v','libx264','-preset','slow','-crf','22','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out],stdin=subprocess.PIPE)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); print(out,os.path.getsize(out)//1024,'KB',round(sec,1),'s')
if __name__=='__main__':
    m,out=sys.argv[1:3]; S_=sum(s[0] for s in SEG)
    if m=='work': write(frame,1.5+S_,out)
    elif m=='compare': write(both,S_,out,'1280:-2')
    else:
        os.makedirs(out,exist_ok=True)
        for t in sys.argv[3].split(','): frame(float(t)).save(f'{out}/{float(t):05.1f}.png'); both(max(0,float(t)-1.5)).save(f'{out}/both-{float(t):05.1f}.png')
