# check/lesson.py: does a cut lesson keep its promises? python3 check/lesson.py <exercise>. Counts what is OFF and stops with an error if anything is.
# Marks, arrowheads too: whole inside the picture and off its outer edges, which the app fades; clear of his body and the kit unless the lesson says a mark belongs on them (ON).
# Words: their corner is free of him, the kit and the marks, even at the largest the app draws them; one at a time; never sets or reps.
# A hold's getin and the loop end on the loop's first picture.
# Clips: each one heard whole, where lesson.json says it is, in the finished film. Film: full size, the length planned.
import sys,os,re; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lesson import *
bad=0; EDGE=.012; SIDE=.08
def off(*w):
    global bad; bad+=1; print('OFF',*w)
def solid(P,size): return np.asarray(P.L.resize(size,Image.BOX).getchannel('A'))>90
def alone(p,i,todo,size): P=Pen(Image.new('RGB',size)); k,a,x,q=todo; MARKS[k](Moment(P,p,i,1.,x),*q); return solid(P,size)      # one mark by itself on black: its solid pixels
@functools.lru_cache(None)
def corner(t,ws,size):      # the block the words fill, and a little round it
    P=Pen(Image.new('RGB',size)); tell(P,json.loads(ws),big=1.17); y,x=np.where(solid(P,size)); m=round(.012*size[1]); return max(0,y.min()-m),y.max()+m,max(0,x.min()-m),x.max()+m
seen={}; full={}
for w,length,look,ws in(('lesson',END,moment,WORDS),('loop',LEN,loopmoment,LOOPWORDS),('getin',GLEN,getmoment,GETWORDS_)):
    for a,b in zip(ws,ws[1:]):
        if b['at']<a['until']: off(w,'words overlap:',a['title'],'/',b['title'])
    for t in np.arange(0,length,.2):
        t=float(t); im,p,i,todo=look(t); h=im.height; m=np.asarray(mask(p,i))[...,:2]>128; drawn=np.zeros(m.shape[:2],bool)
        for q in todo:
            if q[0] is None or q[1]<.6: continue      # None: words with no mark
            L=alone(p,i,q,im.size); drawn|=L; y,x=np.where(L); r=seen.setdefault((w,q[0]),[0,0,0,1.,1.,t]); r[0]+=1
            if not len(x): continue
            r[3]=min(r[3],x.min()/im.width,1-(x.max()+1)/im.width); r[4]=min(r[4],y.min()/h,1-(y.max()+1)/h)
            for j,c in enumerate('bk'):
                n=0 if c in ON.get(q[0],'') else int((L&m[...,j]).sum())
                if n>r[1+j]: r[1+j]=n; r[5]=t
        for v,_ in showing(ws,t):
            y0,y1,x0,x1=corner(v['title'],json.dumps(v),im.size); n=int((m.any(2)|drawn)[y0:y1,x0:x1].sum()); full[w,v['title'],v.get('sub','')]=max(full.get((w,v['title'],v.get('sub','')),(0,0)),(n,t))
for (w,n),(k,b,g,e,v,t) in seen.items():
    print(f'{w:6} {n:9} looks {k:3}  on him {b:4} px  on the kit {g:4} px  nearest the side {e:.3f}, top or bottom {v:.3f}')
    if b>6 or g>6: off(w,n,'lies over','him' if b>6 else 'the kit','near',round(t,1),'s')
    if e<SIDE or v<EDGE: off(w,n,'reaches the edge of the picture')
for (w,a,b),(n,t) in full.items():
    if n>6: off(w,f'the corner for "{a} / {b}" is not free:',n,'px near',round(t,1),'s')
    if re.search(r'\d|\b(sets?|reps?)\b(?! flat)',a+' '+b): off(w,'words name sets or reps:',a,b)
print('words',len(full),'their corner free' if not any(n>6 for n,_ in full.values()) else '')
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
    if (J.get('words'),J.get('loopWords'),J.get('getinWords',[]))!=(WORDS,LOOPWORDS,GETWORDS_): off('the words in lesson.json are not this cut')
    for n,s,voice in(('lesson',END,True),('loop',LEN,False))+((('getin',GLEN,False),) if GET else ()):
        v,a=probe(f'{D}{n}.mp4'); print(n,v['width'],'x',v['height'],round(int(v['nb_frames'])/F,1),'s',os.path.getsize(f'{D}{n}.mp4')//1024,'KB')
        if v['width']!=904 or abs(int(v['nb_frames'])/F-s)>.05 or a!=voice: off(n,'size, length or sound is not as planned')
    def still(x,at): im=subprocess.run(['ffmpeg','-v','error',*at,'-i',D+x,'-frames:v','1','-update','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout; return np.frombuffer(im,'u1').astype(int)
    first=still('loop.mp4',()); ends=[('loop.mp4',LEN)]+([('getin.mp4',GLEN)] if GET else [])      # both end on the loop's first picture
    for x,s in ends:
        d=np.abs(still(x,('-ss',f'{s-1.5/F:.3f}'))-first); print(x,'its end against the first picture of the loop: mean',d.mean().round(2),'most',np.percentile(d,99.9))
        go=np.abs(still('loop.mp4',('-ss',f'{1.5/F:.3f}'))-first) if x=='loop.mp4' else d*0      # a loop that never stands still (a walk) ends one picture short of its first, as far from it as the second is
        if d.mean()>max(1.2,1.3*go.mean()) or np.percentile(d,99.9)>max(14,1.3*np.percentile(go,99.9)): off(x,'does not end where the loop starts')
    if GET:      # no longer than the app gives him to get into position, nor much shorter than it gives him to change sides
        a,b=json.loads(subprocess.run(['node','-e','const d=require(process.argv[1]+"tools/load.cjs"),e=d.EX[process.argv[2]];console.log(JSON.stringify([e.swap||e.getIn,e.getIn]))',ROOT,EX],capture_output=True,text=True,check=True).stdout)
        if not .75*a<=GLEN<=b: off('getin is',round(GLEN,1),'s; it should be',.75*a,'to',b)
else: print('no film yet: only the marks were checked')
print(bad,'off'); sys.exit(bad>0)
