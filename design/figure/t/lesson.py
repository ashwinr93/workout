# lesson.py: one exercise taught to the coach's own recorded voice, then a quiet loop to train beside. This is the cutting room; what each lesson shows is in lessons/<exercise>.py.
# python3 lesson.py <exercise> -> page/lesson/<exercise>/: lesson.mp4, loop.mp4, a hold's getin.mp4 and lesson.json, as the app uses them; <exercise> words -> only lesson.json, when only words have changed. The films hold the marks but not the words: lesson.json lists those (words, loopWords) and the app draws them. | <exercise> <folder> 1,4.5,r2 (single moments with their words; r: of the loop, g: of getting in). Then check/lesson.py.
# The picture follows the voice: a beat is one or two of the coach's lines, and what is shown while they are said. Frames come from joints.py and flex.py (shots.py, under the exercise's name).
import sys,os,json,subprocess,functools,traceback; from multiprocessing import active_children; from concurrent.futures import ProcessPoolExecutor; from backdrop import *; from marks import *; from PIL import ImageOps; from shots import PARTS
HERE=os.path.dirname(os.path.abspath(__file__)); O=HERE+'/../out/'; ROOT=HERE+'/../../../'; F=30; EX=sys.argv[1]; Z=.0085
sm=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
CLIP=json.loads(subprocess.run(['node','-e','''const d=require(process.argv[1]+"tools/load.cjs"),m=require(process.argv[1]+"audio/manifest.json"),S=d.SAY,k=process.argv[2],e=d.describe(k,0),t={next:S.nextUp(),name:S.name(k,0),works:S.works(k,0),kit:S.kit(k,0),remember:S.remember(),key:S.key(k,0)};
if(e.rep)t.rep=S.line(k,"rep",0,0);
for(const p of["setup","move","feel","watch"])e[p].forEach((_,i)=>t[p+i]=S.line(k,p,i,0));const o={};for(const n in t){if(!t[n])continue;const id=d.clipId(t[n]);if(!(id in m))throw"no recording: "+t[n];o[n]=[t[n],id,m[id]]}console.log(JSON.stringify(o))''',ROOT,EX],capture_output=True,text=True,check=True).stdout)      # words, file, seconds: straight from library.js and speech.js, so nothing here can drift from what the app says

# a part named with ~ after it is that part mirrored: the other arm's turn.
# the pictures: 'real' has the working muscles in red, 'plain' hasn't, 'bone' is the plain one with the bones laid over it
PART={q[0]:q for q in PARTS[EX]}; PART.update({n+'~':q for n,q in PART.items()})
def base(p): return next(l for l in PART[p][7].split(',') if l in('plain','real'))
@functools.lru_cache(None)
def A(p):
    a=json.load(open(f"{O}anchors-{EX}-{p.rstrip('~')}.json")); return {n:[q and [1-q[0],q[1]] for q in v] for n,v in a.items()} if p[-1]=='~' else a
@functools.lru_cache(None)
def files(p):
    p=p.rstrip('~'); return sorted(os.listdir(f'{O}{EX}-{p}-{base(p)}'))
@functools.lru_cache(None)
def bg(size): return backdrop(size,'night')
@functools.lru_cache(40)
def pic(p,l,i):
    if p[-1]=='~': return ImageOps.mirror(pic(p[:-1],l,i))
    x=files(p)[i]; im=Image.open(f"{O}{EX}-{p}-{'real' if l=='real' and 'real' in PART[p][7].split(',') else base(p)}/{x}").convert('RGBA')      # a part can have both looks, plain and red
    if l=='bone': im=xray(im,Image.open(f'{O}{EX}-{p}-bone/{x}').convert('RGBA'))
    s=bg(im.size).copy(); s.alpha_composite(im); return s.convert('RGB')
@functools.lru_cache(None)
def mask(p,i):
    if p[-1]=='~': return ImageOps.mirror(mask(p[:-1],i))
    return Image.open(f'{O}{EX}-{p}-mask/{files(p)[i]}').convert('RGB')
def body(p,i): return mask(p,i).getchannel('R')      # him alone: not the kit, nor what he lies on
@functools.lru_cache(200)
def taken(p,i,grow=0): m=mask(p,i); m=ImageChops.lighter(m.getchannel('R'),m.getchannel('G')); return np.asarray(m.filter(ImageFilter.MaxFilter(2*grow+1)) if grow else m)>128      # him and the kit
def at(p,u): return round(u*(len(files(p))-1))
def view(p,u): a,b=PART[p][5:7]; return np.array([x+(y-x)*u for c,d in zip(a,b) for x,y in zip(np.ravel(c),np.ravel(d))])      # where the camera is
@functools.lru_cache(None)
def carries_on(p0,i0,p,i): return float((np.abs(np.asarray(mask(p0,i0),int)-np.asarray(mask(p,i),int)).max(2)>128).mean())<.0005      # does a part start on the very picture the last one ended on?
def picture(shots,t):
    j=max(i for i,s in enumerate(shots) if s[0]<=t+1e-6); T,d,p,l,u0,u1=shots[j]; x=min(1.,(t-T)/d); i=at(p,u0+(u1-u0)*(x if p in EVEN else sm(x))); im=pic(p,l,i)
    if j and t-T<FADE:      # what changes while the camera stands still (muscles, bones, a towel) fades in; a change of place is a straight cut, and so is a part that carries on from the last one's picture: a fade would leave that picture standing behind him as he moves
        _,_,p0,l0,_,v0=shots[j-1]
        if (p0,l0)!=(p,l) and np.abs(view(p0,v0)-view(p,u0)).max()<.01 and not(l0==l and carries_on(p0,at(p0,v0),p,at(p,u0))): im=Image.blend(pic(p0,l0,at(p0,v0)),im,sm((t-T)/FADE))
    if p.rstrip('~') in globals().get('SHADE',()): m,dark=corner(im.size); im=Image.composite(dark,im,m)
    return im,p,i
FADE=.45
@functools.lru_cache(None)
def corner(size):      # a part named in a lesson's SHADE has something light behind the words (a door frame, a wall): the light falls off there, so that they stand on dark as everywhere else
    w,h=size; y,x=np.mgrid[0:h,0:w]; d=np.hypot(np.maximum(0,x/w-.30)/.26,np.maximum(0,y/h-.10)/.22); g=np.clip(1-d,0,1); g=g*g*(3-2*g); return Image.fromarray((g*.86*255).astype('uint8')),Image.new('RGB',size,(13,20,28))

# the marks: thin lines, one thing at a time. Each is a function of m, the moment it is drawn in; an exercise's own are in its lesson file
@functools.lru_cache(None)
def traced(p,a,b,side,off,lo,hi,bend,clear=False):      # one line for every step of a part, eased from step to step so it never shivers
    q=A(p); r=np.array([outline(body(p,i),q[a][i],q[b][i],side,off,lo,hi,n=24,bend=bend,clear=clear) for i in range(len(files(p)))]); return np.apply_along_axis(lambda z:gf(z,2),0,r) if len(r)>13 else r
class Moment:
    def __init__(m,P,p,i,a,x): m.P,m.p,m.i,m.a,m.x=P,p,i,a,x; m.z=np.array([P.w/P.h,1.]); m.last=len(files(p))-1      # the pen, part and step; a: how solid; x: seconds since it came up; z: so that a length is the same both ways
    def at(m,n,j=None): return np.array(A(m.p)[n][m.i if j is None else j])
    def grow(m,s=.7): return sm(m.x/s)
    def line(m,pts,col=WHITE,w=Z,a=1.): m.P.stroke(pts,col,w,m.a*a)
    def arrow(m,pts,col=WHITE,w=Z,a=1.,size=.026): m.line(pts,col,w,a); m.P.head(pts[-1],(np.array(pts[-1])-pts[-2])*m.z,col,size,m.a*a)
    def dot(m,c,r=.017,col=WHITE,a=1.): m.line([c+np.array([np.cos(g),np.sin(g)])*r/m.z for g in np.linspace(0,2*np.pi,30)],col,.006,a); m.line([c,c+[.0005,0]],col,.012,a)
    def behind(m,a,b,col=WHITE,w=Z,off=.016):      # a straight line that passes behind him and the kit: only its open stretches are drawn
        a,b=np.array(a),np.array(b); T=taken(m.p,m.i,round(off*m.P.h)); h,w_=T.shape; t=np.linspace(0,1,200); q=a+(b-a)*t[:,None]; free=[0<=x<w_ and 0<=y<h and not T[int(y),int(x)] for x,y in q*[w_,h]]; s=None
        for k,ok in enumerate(free+[False]):
            if ok and s is None: s=k
            if not ok and s is not None:
                if np.linalg.norm((q[k-1]-q[s])*m.z)>.03: m.line([q[s],q[k-1]],col,w)
                s=None
    def reach(m,c,way,off=.022,far=.4):      # the last open place on the way in to c, coming from way (x right, y down)
        T=taken(m.p,m.i,0); h,w_=T.shape; v=np.array(way,float); v/=np.linalg.norm(v)
        for d in np.arange(far,0,-.003):
            x,y=(np.array(c)+v*d/m.z)*[w_,h]
            if 0<=x<w_ and 0<=y<h and T[int(y),int(x)]: return np.array(c)+v*(d+off)/m.z
        return np.array(c)+v*off/m.z
def stick(m,a='tail',b='neck'): m.line(traced(m.p,a,b,1,.013,-.04,1.02 if b=='neck' else .98,0,True)[m.i])
ALONG={'ham':('gmax','ham0',.10,.98),'glu':('tail','knee',-.08,.48)}      # each muscle's stretch of his outline
def edge(m,n,off): a,b,lo,hi=ALONG[n]; return traced(m.p,a,b,-1,off,lo,hi,1,True)[m.i]
def beside(m,n): m.line(edge(m,n,.020))
def spot(m,n): m.dot(m.at(n))
def stretch(m,n,way):
    e=np.array(edge(m,n,.036)); k=len(e)//2
    if way=='longer': m.arrow(e); m.P.head(e[0],(e[0]-e[2])*m.z,WHITE,.026,m.a)
    else:      # pushed together: two arrows meeting in the middle
        v0,v1=e[0]-e[3],e[-1]-e[-4]; e=np.vstack([e[0]+v0*.9,e[0]+v0*.45,e,e[-1]+v1*.45,e[-1]+v1*.9]); k=len(e)//2
        for g in(e[:k-3],e[:k+2:-1]): m.arrow(g,size=.024)
def point(m,n,x=0.,y=-1.,size=.11): c=m.reach(m.at(n),(x,y)); v=np.array([x,y])/np.hypot(x,y); m.arrow([c+v*size/m.z,c+v*size*(1-m.grow(.4))*.8/m.z])      # an arrow at a place, coming from (x right, y down)
MARKS=dict(stick=stick,beside=beside,spot=spot,stretch=stretch,point=point); ON=dict(spot='bk')      # ON: marks that may lie over his body (b) or the kit (k); check/lesson.py sees that no other does

# the beats
def B(say,shots,over=()): return dict(say=say,shots=shots,over=over)      # say: (clip, at); shots: (part, look, from, to, seconds); over: (mark, from, to, what...), all in seconds from the beat's start
def C(t0,t1,title,sub=None,bad=False): return('say',t0,t1,title,sub,bad)      # words: a bold line and a quieter one, always in the top corner, one at a time, about 20 letters a line; never the sets or reps, which a plan changes
exec(open(f'{HERE}/lessons/{EX}.py').read())      # BEATS; REP, one steady rep to train beside (or REPS, when they take turns); REMIND, for each rep of the loop its one silent reminder: words, from when, until when, mark, from when, what... (None: a clean rep); SAME, for a reminder's title (or one of GETWORDS'), the coach's line that says the same (its clip's name), which the app lights up; none if no line does
CUES,SHOTS,OVER=[],[],[]; T=0.; SAME=globals().get('SAME',{}); EVEN=globals().get('EVEN',())      # EVEN: parts whose pictures keep one pace, going round and round, instead of easing in and out of each shot
for b in BEATS:
    for c,a in b['say']: CUES.append((T+a,c))
    for o in b['over']: OVER.append((o[0],T+o[1],T+o[2])+tuple(o[3:]))
    for p,l,u0,u1,d in b['shots']: SHOTS.append((T,d,p,l,u0,u1)); T+=d
END=T; REPS=globals().get('REPS') or [REP]; RL=sum(r[-1] for r in REPS[0]); assert all(abs(sum(r[-1] for r in q)-RL)<1e-6 for q in REPS) and len(REMIND)%len(REPS)==0,'every rep as long as the next, and the loop a whole number of turns'; LEN=RL*len(REMIND); _ls=[]; T=0.      # REPS: reps that take turns (the dead bug's sides), instead of one REP
for p,l,u0,u1,d in [r for i in range(len(REMIND)) for r in REPS[i%len(REPS)]]: _ls.append((T,d,p,l,u0,u1)); T+=d
def laid_out(q):      # (start, length, part, look, from, to), one after another
    r,t=[],0.
    for p,l,u0,u1,d in q: r.append((t,d,p,l,u0,u1)); t+=d
    return r,t
GET,GLEN=laid_out(globals().get('GETIN',[]))      # a hold's third film: getting into position, silent, ending on the loop's first picture
def said(at,until,title,sub,bad,line=None): return dict(at=round(at,2),until=round(until,2),title=title,**({'sub':sub} if sub else {}),**({'bad':True} if bad else {}),**({'line':line} if line else {}))
WORDS=[said(*o[1:]) for o in OVER if o[0]=='say']; LOOPWORDS=[said(i*RL+r[2],i*RL+r[3],r[0],r[1],False,SAME.get(r[0])) for i,r in enumerate(REMIND) if r]; GETWORDS_=[said(a,b,t,s,False,SAME.get(t)) for t,s,a,b in globals().get('GETWORDS',[])]; assert set(SAME)<={r[0] for r in REMIND if r}|{w['title'] for w in GETWORDS_} and set(SAME.values())<={c for _,c in CUES},'SAME names a reminder or a line that is not there'
def tell(P,w,a=1.,big=1.): P.text((.035,.045),w['title'],w.get('sub'),.062*big,AMBER if w.get('bad') else WHITE,a=a,wide=.46)      # the words as the app draws them (.film-words in styles.css); big: on a small phone they are larger beside the picture
def marked(im,p,i,todo,words=()):      # todo: (mark, how solid, seconds since it came up, what...); words: (which, how solid)
    P=Pen(im)
    for k,a,x,q in todo: MARKS[k](Moment(P,p,i,a,x),*q)
    for w,a in words: tell(P,w,a)
    return P.done()
def fade(t,a,b): return sm(min(1,(t-a)/.25,(b-t)/.25))
def moment(t):
    im,p,i=picture(SHOTS,min(t,END-1e-3)); return im,p,i,[(o[0],fade(t,o[1],o[2]),t-o[1],o[3:]) for o in OVER if o[0]!='say' and o[1]<=t<o[2]]
def loopmoment(t):
    im,p,i=picture(_ls,t%LEN); r=REMIND[int(t%LEN/RL+1e-6)]; t%=RL
    if not r or not r[5]<t<r[3]: return im,p,i,[]
    _,_,_,end,k,t0,*q=r; return im,p,i,[(k,fade(t,t0,end),t-t0,q)]
def getmoment(t): im,p,i=picture(GET,min(t,GLEN-1e-3)); return im,p,i,[]
LOOK=dict(l=(moment,WORDS),r=(loopmoment,LOOPWORDS),g=(getmoment,GETWORDS_))
def showing(ws,t): return [(w,fade(t,w['at'],w['until'])) for w in ws if w['at']<=t<w['until']]
def frame(x,words=False): w,t=x; look,ws=LOOK[w]; im,p,i,todo=look(t); ws=showing(ws,t) if words else []; return marked(im,p,i,todo,ws) if todo or ws else im
def job(x): return frame(x).tobytes()
def write(out,js,voice):
    w,h=frame(js[0]).size; a=[]; fl=[]
    if voice:
        for i,(t,c) in enumerate(CUES): a+=['-i',f'{ROOT}audio/{CLIP[c][1]}.m4a']; fl.append(f'[{i+1}:a]aresample=48000,adelay={round(t*1000)}:all=1[a{i}]')
        fl.append(''.join(f'[a{i}]' for i in range(len(CUES)))+f'amix=inputs={len(CUES)}:normalize=0:duration=longest,apad[a]')
    c=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(F),'-i','-']+a+(['-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-c:a','aac','-b:a','128k','-t',str(len(js)/F)] if voice else [])+['-vf','crop=trunc(iw/2)*2:trunc(ih/2)*2,scale=out_color_matrix=bt709','-c:v','libx264','-preset','slow','-crf','21','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out]
    p=subprocess.Popen(c,stdin=subprocess.PIPE)
    P=ProcessPoolExecutor(6)
    try:
        for b in P.map(job,js,chunksize=15): p.stdin.write(b)
        P.shutdown(); p.stdin.close(); assert p.wait()==0,'ffmpeg failed: its own message is above'
    except BaseException:      # a picture that can't be drawn, a worker that dies or ffmpeg giving up: say so and stop at once, for a pool left to close by itself can wait for ever
        traceback.print_exc(); p.kill(); [q.kill() for q in active_children()]; sys.stdout.flush(); os._exit(1)
    print(out,os.path.getsize(out)//1024,'KB',round(len(js)/F,1),'s')
e=0.
for t,c in CUES:      # no line starts before the last one is over
    assert t>=e+.05,f'{c} starts {e-t:.2f}s too soon'; e=t+CLIP[c][2]
assert e<=END,'the last line runs over the end'
if __name__=='__main__':
    if len(sys.argv)==4:
        os.makedirs(sys.argv[2],exist_ok=True)
        for t in sys.argv[3].split(','): frame((t[0],float(t[1:])) if t[0] in'rg' else ('l',float(t)),True).save(f'{sys.argv[2]}/{t.zfill(5)}.png')
    else:
        d=f'{HERE}/../page/lesson/{EX}/'; os.makedirs(d,exist_ok=True)
        if sys.argv[2:]!=['words']: write(d+'lesson.mp4',[('l',i/F) for i in range(round(END*F))],True); write(d+'loop.mp4',[('r',i/F) for i in range(round(LEN*F))],False); GET and write(d+'getin.mp4',[('g',i/F) for i in range(round(GLEN*F))],False)
        json.dump(dict(name=CLIP['name'][0].rstrip('.'),seconds=round(END,2),loop=round(LEN,2),**(dict(getin=round(GLEN,2)) if GET else {}),lines=[dict(at=round(t,2),until=round(t+CLIP[c][2],2),clip=c,text=CLIP[c][0]) for t,c in CUES],words=WORDS,**(dict(getinWords=GETWORDS_) if GET else {}),loopWords=LOOPWORDS),open(d+'lesson.json','w'),indent=1)
