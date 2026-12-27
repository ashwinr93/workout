# check/lesson.py: does a cut lesson keep its promises? python3 check/lesson.py <exercise>. Counts what is OFF and stops with an error if anything is.
# Marks (arrowheads too) and words: whole inside the picture, clear of his body and the kit unless the lesson says a mark belongs on them (ON), on no more than one place at a time.
# Clips: each one heard whole, where lesson.json says it is, in the finished film. Film: full size, the length planned.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lesson import *
bad=0; EDGE=.012
def off(*w):
    global bad; bad+=1; print('OFF',*w)
def alone(p,i,todo,size):      # one mark by itself on black: its solid pixels
    P=Pen(Image.new('RGB',size)); k,a,x,q,z=todo
    if k=='say': P.text(TITLE,q[0],q[1],z)
    else: MARKS[k](Moment(P,p,i,1.,x),*q)
    return np.asarray(P.L.resize(size,Image.BOX).getchannel('A'))>90
seen={}
for w,length,look in(('l',END,moment),('r',LEN,loopmoment)):
    for t in np.arange(0,length,.2):
        im,p,i,todo=look(float(t)); h=im.height
        for q in todo:
            if q[1]<.6: continue
            L=alone(p,i,q,im.size); y,x=np.where(L); n=q[0] if q[0]!='say' else 'words "'+q[3][0].replace('\n',' ')+'"'; where=f'{w} {t:.1f}s {n} ({p} {i})'; r=seen.setdefault((w,n),[0,0,0,1.,t]); r[0]+=1
            if not len(x): r[4]=t; continue
            r[3]=min(r[3],x.min()/im.width,1-(x.max()+1)/im.width,y.min()/h,1-(y.max()+1)/h); m=np.asarray(mask(p,i)); allow=ON.get(q[0],'')
            for j,(c,s) in enumerate((('b',m[...,0]),('k',m[...,1]))): r[1+j]=max(r[1+j],0 if c in allow else int((L&(s>128)).sum()))
for (w,n),(k,b,g,e,t) in seen.items():
    f='lesson' if w=='l' else 'loop'; print(f'{f:6} {n:34} looks {k:3}  on him {b:4} px  on the kit {g:4} px  nearest the edge {e:.3f}')
    if b>6 or g>6: off(f,n,'lies over','him' if b>6 else 'the kit','near',round(t,1),'s')
    if e<EDGE: off(f,n,'reaches the edge of the picture')
D=f'{HERE}/../page/lesson/{EX}/'
def pcm(x): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',x,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True,check=True).stdout,'f4')
def probe(x): r=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,nb_frames','-of','json',x],capture_output=True,text=True,check=True).stdout)['streams']; return next(s for s in r if s['codec_type']=='video'),any(s['codec_type']=='audio' for s in r)
if os.path.exists(D+'lesson.mp4'):
    film=pcm(D+'lesson.mp4'); worst=(1,'',0)
    for t,c in CUES:      # the recording slid along the film's sound: best fit, and how far that is from the plan
        r=pcm(f'{ROOT}audio/{CLIP[c][1]}.m4a'); r=r[:len(np.trim_zeros(np.abs(r)>.002,'b'))]; a=max(0,round((t-.3)*8000)); q=film[a:a+len(r)+4800]
        if len(q)<len(r): off('clip',c,'is cut off by the end'); continue
        n=1<<int(np.ceil(np.log2(len(q)+len(r)))); x=np.fft.irfft(np.fft.rfft(q,n)*np.conj(np.fft.rfft(r,n)),n)[:len(q)-len(r)+1]; e=np.cumsum(np.r_[0,q.astype('f8')**2]); f=x/np.sqrt((e[len(r):]-e[:-len(r)])[:len(x)]*(r.astype('f8')**2).sum()+1e-12); j=int(f.argmax()); late=(a+j)/8000-t; worst=min(worst,(float(f[j]),c,late))
        if f[j]<.95 or abs(late)>.05: off('clip',c,'match',round(float(f[j]),2),'late by',round(late,3),'s')
    print('clips',len(CUES),'worst match',round(worst[0],3),worst[1]); J=json.load(open(D+'lesson.json'))
    if [(l['clip'],l['text']) for l in J['lines']]!=[(c,CLIP[c][0]) for _,c in CUES]: off('lesson.json is not this cut')
    for n,s,voice in(('lesson',END,True),('loop',LEN,False)):
        v,a=probe(f'{D}{n}.mp4'); print(n,v['width'],'x',v['height'],round(int(v['nb_frames'])/F,1),'s',os.path.getsize(f'{D}{n}.mp4')//1024,'KB')
        if v['width']!=904 or abs(int(v['nb_frames'])/F-s)>.05 or a!=voice: off(n,'size, length or sound is not as planned')
else: print('no film yet: only the marks were checked')
print(bad,'off'); sys.exit(bad>0)
