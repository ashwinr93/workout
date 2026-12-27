# lesson.py: one exercise taught to the coach's own recorded voice, then a quiet loop to train beside (the deadlift, the first trial).
# python3 lesson.py lesson.mp4 | loop.mp4 | both.mp4 (the lesson, then ten reps in one file) | <folder> 1,4.5 (single moments) | plan (when each line is said, as json, for page/lesson)
# The picture follows the voice: every beat below is one or two of the coach's lines, and what is shown while they are said. Frames come from joints.py and flex.py (shots.py, 'lesson').
import sys,os,json,subprocess,functools; from multiprocessing import Pool; from backdrop import *; from marks import *
HERE=os.path.dirname(os.path.abspath(__file__)); O=HERE+'/../out/'; ROOT=HERE+'/../../../'; F=30; EX='rdl'
sm=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
CLIP=json.loads(subprocess.run(['node','-e','''const d=require(process.argv[1]+"tools/load.cjs"),m=require(process.argv[1]+"audio/manifest.json"),S=d.SAY,k=process.argv[2],e=d.describe(k,0),z=d.dose(k),t={next:S.nextUp(),name:S.name(k,0),sets:S.sets(z.sets),target:S.target(z),rest:S.restBetween(z.rest),works:S.works(k,0),kit:S.kit(k,0),remember:S.remember(),key:S.key(k,0)};
for(const p of["setup","move","feel","watch"])e[p].forEach((_,i)=>t[p+i]=S.line(k,p,i,0));const o={};for(const n in t){const id=d.clipId(t[n]);if(!(id in m))throw"no recording: "+t[n];o[n]=[t[n],id,m[id]]}console.log(JSON.stringify(o))''',ROOT,EX],capture_output=True,text=True,check=True).stdout)      # words, file, seconds: straight from library.js and speech.js, so nothing here can drift from what the app says
def st(k): return(40-k)/39      # a step of the rep (40 standing, 1 at the bottom) as a share of the 'rep' part
def B(say,shots,over=()): return dict(say=say,shots=shots,over=over)      # say: (clip, at); shots: (part, look, from, to, seconds); over: (kind, from, to, what...), all in seconds from the beat's start
def C(t0,t1,title,sub=None,bad=False): return('say',t0,t1,title,sub,bad)      # words: a bold line and a quieter one, always in the top corner, one at a time
W,D=st(22),st(12)      # where his hips reach the wall; where the weights stray
BEATS=[
 B([('next',.4),('name',1.4),('sets',3.35),('target',4.5),('rest',6.2)],[('rep','plain',0,0,1.2),('rep','plain',0,1,2.7),('rep','plain',1,1,.5),('rep','plain',1,0,2.),('rep','plain',0,0,.9),('behind','plain',0,1,1.)]),
 B([('works',.35)],[('work','real',0,0,1.),('work','real',0,1,2.2),('work','real',1,1,.4),('work','real',1,0,1.6),('work','real',0,0,.3)],[C(1.,2.9,'Hamstrings'),('beside',1.,2.9,'ham'),C(2.9,5.3,'Glutes'),('beside',2.9,5.3,'glu')]),
 B([('kit',.35),('setup0',2.1)],[('turn','plain',0,0,6.9),('turn','plain',0,1,1.2)],[C(.35,1.95,'Two\ndumbbells'),C(2.1,4.1,'Feet','hip-width apart'),('legs',2.1,4.1),C(4.2,6.7,'Weights','against your\nthighs')]),
 B([('setup1',.4)],[('brace','plain',0,0,1.5),('brace','plain',0,1,1.6),('brace','plain',1,1,2.8)],[C(.5,1.6,'Brace','your stomach'),('spot',.5,1.6,'belly'),C(1.7,3.5,'Shoulders','back and down'),('roll',1.7,3.3),C(3.6,5.8,'Back straight'),('stick',3.6,5.8,'tail','neck')]),
 B([('move0',.5)],[('rep','plain',0,0,.4),('rep','plain',0,W,2.8),('rep','plain',W,W,1.2)],[C(.5,4.25,'Hips back','to the wall'),('wall',.5,4.25)]),
 B([('move1',.2)],[('rep','plain',W,D,2.2),('rep','plain',D,D,.25),('stray','plain',0,1,1.2),('stray','plain',1,1,1.6),('stray','plain',1,0,.8)],[C(.4,2.45,'Weights close','to your legs'),('drop',.4,2.45),C(2.75,5.4,'Not this','Weights too far\nforward',True),('stray',2.45,5.95)]),
 B([('move2',.2)],[('rep','plain',D,1,1.9),('rep','plain',1,1,1.9),('rep','plain',1,0,1.6)],[C(.3,3.9,'Down','past your knees'),('level',.3,3.9)]),
 B([('move3',.1)],[('rep','plain',0,1,3.),('rep','plain',1,1,2.3)],[C(.7,2.8,'Eyes','follow the floor'),('gaze',.7,2.8),C(3.,5.2,'Head','in line with your back'),('stick',3.,5.2,'tail','crown')]),
 B([('move4',.2)],[('rep','plain',1,1,.6),('rep','plain',1,0,3.1),('rep','plain',0,0,.8),('behind','plain',0,1,.9)],[C(.6,2.2,'Squeeze','your glutes'),('beside',.6,2.2,'glu'),C(2.2,4.3,'Hips forward'),('push',2.2,3.7)]),
 B([('feel0',.3),('feel1',6.1)],[('work','real',0,0,.4),('work','real',0,1,3.),('work','real',1,1,2.6),('work','real',1,0,2.1),('work','real',0,0,.5)],[C(.4,5.75,'Hamstrings','working as they lengthen'),('stretch',.4,5.75,'ham','longer'),C(6.,8.5,'Glutes','working as they shorten'),('stretch',6.,8.5,'glu','shorter')]),
 B([('watch0',2.)],[('rep','plain',0,1,1.5),('zoom','bone',0,1,.9),('fault','bone',0,0,.5),('fault','bone',0,1,1.6),('fault','bone',1,1,.7),('fault','bone',1,0,1.3),('fault','bone',0,0,1.7),('zoom','bone',1,0,.7)],[('fault',2.4,8.1),C(2.9,5.3,'Not this','Back rounded',True),C(6.4,8.1,'This','Back flat')]),
 B([('remember',.2),('key',1.1)],[('rep','plain',1,1,3.2),('rep','plain',1,0,1.7),('behind','plain',0,1,.9)],[C(1.1,3.2,'Hinge at the hips','with soft knees'),('spot',1.1,3.2,'hip'),('spot',2.,3.2,'knee')]),
]
REP=[('work','real',0,0,1.3),('work','real',0,1,2.6),('work','real',1,1,.4),('work','real',1,0,1.6),('work','real',0,0,.2)]; RL=sum(r[-1] for r in REP)      # a steady rep to train beside, only the main muscles lit; starts and ends standing, so it joins the lesson and itself
# One silent reminder a rep, always in the same corner. It comes up while he stands, before the rep, because at the bottom you should be looking at the floor; its line stays until that part of the rep is done.
REMIND=[('Hips back','to the wall',4.7,'wall',0,()),('Weights close','to your legs',5.7,'drop',0,()),('Back flat',None,5.7,'stick',0,('tail','neck')),('Squeeze','your glutes to stand',6.,'push',4.3,()),None]      # words, until when, the mark, from when; the last rep is clean
LOOP=REP*len(REMIND)
CUES,SHOTS,OVER=[],[],[]; T=0.
for b in BEATS:
    for c,a in b['say']: CUES.append((T+a,c))
    for o in b['over']: OVER.append((o[0],T+o[1],T+o[2])+tuple(o[3:]))
    for p,l,u0,u1,d in b['shots']: SHOTS.append((T,d,p,l,u0,u1)); T+=d
END=T
@functools.lru_cache(None)
def A(p): return json.load(open(f'{O}anchors-lesson-{p}.json'))
@functools.lru_cache(None)
def files(p): return sorted(os.listdir(f'{O}lesson-{p}-{"real" if p=="work" else "plain"}'))
@functools.lru_cache(None)
def bg(size): return backdrop(size,'night')
@functools.lru_cache(40)
def pic(p,l,i):
    x=files(p)[i]; im=Image.open(f'{O}lesson-{p}-{"real" if p=="work" else "plain"}/{x}').convert('RGBA')
    if l=='bone': im=xray(im,Image.open(f'{O}lesson-{p}-bone/{x}').convert('RGBA'))
    s=bg(im.size).copy(); s.alpha_composite(im); return s.convert('RGB')
def at(p,u): i=round(u*(len(files(p))-1)); return i
def spot(p,n,i): return A(p)[n][i]
def picture(shots,t):
    j=max(i for i,s in enumerate(shots) if s[0]<=t+1e-6); T,d,p,l,u0,u1=shots[j]; x=min(1.,(t-T)/d); i=at(p,u0+(u1-u0)*sm(x)); im=pic(p,l,i)
    if j:      # muscles and bones fade in and out of the plain body; other changes of place are straight cuts
        _,_,p0,l0,_,v0=shots[j-1]
        if l0!=l and p0!='work' and t-T<.45: im=Image.blend(pic(p0,l0,at(p0,v0)),im,sm((t-T)/.45))
    return im,p,i
@functools.lru_cache(None)
def alpha(p,i): return Image.open(f'{O}lesson-{p}-{"real" if p=="work" else "plain"}/{files(p)[i]}').convert('RGBA').getchannel('A')
@functools.lru_cache(None)
def traced(p,a,b,side,off,lo,hi,bend,clear=False):      # one line for every step of a part, eased from step to step so it never shivers
    q=A(p); r=np.array([outline(alpha(p,i),q[a][i],q[b][i],side,off,lo,hi,n=24,bend=bend,clear=clear) for i in range(len(files(p)))]); return np.apply_along_axis(lambda z:gf(z,2),0,r) if len(r)>13 else r
def stick(p,i,b='neck',bend=0): return traced(p,'tail',b,1,.013,-.04,1.02 if b=='neck' else .98,bend)[i]
def beside(p,i,n,off=.020): return traced(p,'gmax','ham0',-1,off,.10,.98,1,True)[i] if n=='ham' else traced(p,'tail','knee',-1,off,-.08,.48,1,True)[i]
@functools.lru_cache(None)
def wall():      # in the loop: upright, just touching his hips where they are furthest back
    x=alpha('work',len(files('work'))-1); w,h=x.size; b=x.crop((0,round(h*.35),w,round(h*.62))).point(lambda v:255*(v>128)).getbbox()[0]/w; return [(b-.006,.34),(b-.006,.93)]
def mix(u): return tuple(round(a+(b-a)*u) for a,b in zip(WHITE,AMBER))
def ink(P,k,p,i,a,q=(),x=0.):      # one mark; a: how solid; x: seconds since it came up
    w=.0085; z=np.array([P.w/P.h,1.]); at=lambda n,j=None:np.array(A(p)[n][i if j is None else j])
    if k=='stick': P.stroke(stick(p,i,q[1]),WHITE,w,a)
    elif k=='wall': P.stroke(wall() if p=='work' else [at('wallT'),at('wallB')],WHITE,w,a)
    elif k=='drop': P.stroke([at('weight')+[0,.045],at('pathB')],WHITE,w,a)
    elif k=='beside': P.stroke(beside(p,i,q[0]),WHITE,w,a)
    elif k=='legs':
        for h,f in(('hip','ankle'),('hipL','ankleL')): P.stroke([at(h),at(f)],WHITE,w,a)
    elif k=='spot':
        c=at(q[0]); r=.017; P.stroke([c+np.array([np.cos(g),np.sin(g)])*r/z for g in np.linspace(0,2*np.pi,30)],WHITE,.006,a); P.stroke([c,c+[.0005,0]],WHITE,.012,a)
    elif k in('roll','push'):      # an arrow that draws itself: the shoulder rolling back and down; the hips driven forward
        g=min(1,x/.7); g=g*g*(3-2*g)
        if k=='roll': c=at('shoulder'); e=[c+np.array([np.cos(r)*.085,-np.sin(r)*.085])/z for r in np.radians(np.linspace(35,35+165*max(.05,g),24))]
        else: c=at('glute'); e=[c+np.array([-.20,0])/z,c+np.array([-.20+.125*(.45+.55*g),0])/z]
        P.stroke(e,WHITE,w,a); P.head(e[-1],(np.array(e[-1])-e[-2])*z,WHITE,.026,a)
    elif k=='level': c=at('knee'); P.stroke([c+np.array([.045,0])/z,c+np.array([.20,0])/z],WHITE,w,a)
    elif k=='gaze': e,g=at('eye'),at('gaze'); P.stroke([e+(g-e)*.04,g],WHITE,.0065,a*.9); 0<g[0]<1 and P.head(g,(g-e)*z,WHITE,.022,a*.9)
    elif k=='stray':      # the right path stays where it was; the gap to the weights turns amber as they leave it
        o,f,c=at('weight',0),at('pathB',0),at('weight'); d=abs(c[0]-o[0]); P.stroke([[o[0],o[1]-.10],f],WHITE,w,a*(1 if p=='stray' else 0)); y=c[1]
        if p=='stray' and d>.03: P.stroke([[o[0]+.012,y],[c[0]-.034,y]],AMBER,w,a*min(1,d/.06)); P.head([c[0]-.034,y],(1,0),AMBER,.022,a*min(1,d/.06))
    elif k=='stretch':
        e=np.array(beside(p,i,q[0],.036)); m=len(e)//2; tip=e if q[1]=='longer' else None
        if tip is not None: P.stroke(e,WHITE,w,a); P.head(e[0],(e[0]-e[2])*z,WHITE,.026,a); P.head(e[-1],(e[-1]-e[-3])*z,WHITE,.026,a)
        else:      # pushed together: two arrows meeting in the middle
            v0,v1=e[0]-e[3],e[-1]-e[-4]; e=np.vstack([e[0]+v0*.9,e[0]+v0*.45,e,e[-1]+v1*.45,e[-1]+v1*.9]); m=len(e)//2
            for g in(e[:m-3],e[:m+2:-1]): P.stroke(g,WHITE,w,a); P.head(g[-1],(g[-1]-g[-3])*z,WHITE,.024,a)
    elif k=='fault':      # the stick stays where his flat back was; his back curves away from it
        u=i/(len(files('fault'))-1) if p=='fault' else 0.; P.stroke(stick('fault',0),WHITE,w-.002*u,a*(1-.4*u))
        if u>.04: P.stroke(stick('fault',i,bend=1),mix(min(1,u*1.6)),.0095,a*min(1,u*2.5))
def frame(t):
    im,p,i=picture(SHOTS,min(t,END-1e-3)); P=None
    for o in OVER:
        k,a,b=o[:3]
        if not a<=t<b: continue
        P=P or Pen(im); al=sm(min(1,(t-a)/.25,(b-t)/.25)); q=o[3:]
        if k=='say': P.text((.05,.055),q[0],q[1],.062,AMBER if q[2] else WHITE,a=al)
        else: ink(P,k,p,i,al,q,t-a)
    return P.done() if P else im
_ls=[]; _t=0.
for p,l,u0,u1,d in LOOP: _ls.append((_t,d,p,l,u0,u1)); _t+=d
LEN=_t
def loopframe(t):
    t%=LEN; im,p,i=picture(_ls,t); r=REMIND[int(t/RL+1e-6)]; t%=RL
    if not r or t>=r[2]: return im
    title,sub,end,k,t0,q=r; P=Pen(im); f=lambda a:sm(min(1,(t-a)/.25,(end-t)/.25)); P.text((.05,.055),title,sub,.072,a=f(0))
    if t>t0: ink(P,k,p,i,f(t0),q,t-t0)
    return P.done()
def job(x): w,t=x; return (frame if w=='l' else loopframe)(t).tobytes()
def write(out,js,voice):
    w,h=frame(0).size; a=[]; fl=[]
    if voice:
        for i,(t,c) in enumerate(CUES): a+=['-i',f'{ROOT}audio/{CLIP[c][1]}.m4a']; fl.append(f'[{i+1}:a]aresample=48000,adelay={round(t*1000)}:all=1[a{i}]')
        fl.append(''.join(f'[a{i}]' for i in range(len(CUES)))+f'amix=inputs={len(CUES)}:normalize=0:duration=longest,apad[a]')
    c=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(F),'-i','-']+a+(['-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-c:a','aac','-b:a','128k','-t',str(len(js)/F)] if voice else [])+['-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','slow','-crf','21','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out]
    p=subprocess.Popen(c,stdin=subprocess.PIPE)
    with Pool(6) as P:
        for b in P.imap(job,js,chunksize=15): p.stdin.write(b)
    p.stdin.close(); assert p.wait()==0; print(out,os.path.getsize(out)//1024,'KB',round(len(js)/F,1),'s')
LJ=[('l',i/F) for i in range(round(END*F))]; RJ=[('r',i/F) for i in range(round(LEN*F))]
def check():      # no line starts before the last one is over, and every label is about something in the picture
    e=0.
    for t,c in CUES:
        assert t>=e+.05,f'{c} starts {e-t:.2f}s too soon'; e=t+CLIP[c][2]
    assert e<=END,'the last line runs over the end'
if __name__=='__main__':
    check(); w=sys.argv[1]
    if w=='plan': print(json.dumps(dict(dose=' '.join(CLIP[k][0] for k in('sets','target','rest')),seconds=round(END,2),loop=round(LEN,2),lines=[dict(at=round(t,2),until=round(t+CLIP[c][2],2),clip=c,text=CLIP[c][0]) for t,c in CUES]),indent=1))
    elif len(sys.argv)==3:
        os.makedirs(w,exist_ok=True)
        for t in sys.argv[2].split(','): (loopframe(float(t[1:])) if t[0]=='r' else frame(float(t))).save(f'{w}/{t.zfill(5)}.png')
    else: write(w,{'loop':RJ,'both':LJ+RJ*2}.get(next((k for k in('loop','both') if k in os.path.basename(w)),''),LJ),'loop' not in os.path.basename(w))
