# lesson.py: one exercise taught to the coach's own recorded voice, then a quiet loop to train beside (the deadlift, the first trial).
# python3 lesson.py lesson.mp4 | loop.mp4 | both.mp4 (the lesson, then ten reps in one file) | <folder> 1,4.5 (single moments) | plan (when each line is said, as json, for page/lesson)
# The picture follows the voice: every beat below is one or two of the coach's lines, and what is shown while they are said. Frames come from joints.py and flex.py (shots.py, 'lesson').
import sys,os,json,subprocess,functools; from multiprocessing import Pool; import names as nm; from names import names; from backdrop import *; from reveal import grow
HERE=os.path.dirname(os.path.abspath(__file__)); O=HERE+'/../out/'; ROOT=HERE+'/../../../'; F=30; EX='rdl'
sm=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
CLIP=json.loads(subprocess.run(['node','-e','''const d=require(process.argv[1]+"tools/load.cjs"),m=require(process.argv[1]+"audio/manifest.json"),S=d.SAY,k=process.argv[2],e=d.describe(k,0),z=d.dose(k),t={next:S.nextUp(),name:S.name(k,0),sets:S.sets(z.sets),target:S.target(z),rest:S.restBetween(z.rest),works:S.works(k,0),kit:S.kit(k,0),remember:S.remember(),key:S.key(k,0)};
for(const p of["setup","move","feel","watch"])e[p].forEach((_,i)=>t[p+i]=S.line(k,p,i,0));const o={};for(const n in t){const id=d.clipId(t[n]);if(!(id in m))throw"no recording: "+t[n];o[n]=[t[n],id,m[id]]}console.log(JSON.stringify(o))''',ROOT,EX],capture_output=True,text=True,check=True).stdout)      # words, file, seconds: straight from library.js and speech.js, so nothing here can drift from what the app says
def st(k): return(40-k)/39      # a step of the rep (40 standing, 1 at the bottom) as a share of the 'rep' part
def B(say,shots,over=()): return dict(say=say,shots=shots,over=over)      # say: (clip, at); shots: (part, look, from, to, seconds); over: (kind, from, to, what...), all in seconds from the beat's start
def L(t0,t1,spot,where,words): return('label',t0,t1,spot,where,words)
D1='Down: working\nas they lengthen'; U1='Up: working\nas they shorten'; W,D=st(22),st(12)      # where his hips reach the wall; where the weights stray
BEATS=[
 B([('next',.4),('name',1.4),('sets',3.35),('target',4.5),('rest',6.2)],[('rep','plain',0,0,1.2),('rep','plain',0,1,2.7),('rep','plain',1,1,.5),('rep','plain',1,0,2.),('rep','plain',0,0,.9),('behind','plain',0,1,1.)]),
 B([('works',.35)],[('work','real',0,0,1.),('work','real',0,1,2.2),('work','real',1,1,.4),('work','real',1,0,1.6),('work','real',0,0,.3)],[L(1.3,5.3,'hams',(.17,.84),'Hamstrings'),L(2.,5.3,'gmax',(.17,.40),'Glutes')]),
 B([('kit',.35),('setup0',2.1)],[('turn','plain',0,0,6.9),('turn','plain',0,1,1.2)],[L(.35,1.9,'weight',(.82,.36),'Two\ndumbbells'),('line',2.1,4.,('hip','ankle')),('line',2.1,4.,('hipL','ankleL')),L(2.1,4.,'ankleL',(.82,.74),'Feet\nhip-width'),L(4.2,6.7,'weight',(.82,.36),'Against\nyour thighs')]),
 B([('setup1',.4)],[('brace','plain',0,0,1.5),('brace','plain',0,1,1.6),('brace','plain',1,1,2.8)],[L(.5,1.6,'belly',(.82,.62),'Brace your\nstomach'),L(1.75,3.5,'shoulder',(.82,.30),'Shoulders\nback and down'),('fixed',3.7,5.8,'brace',-1,('tail','neck')),L(3.7,5.8,'back',(.17,.50),'Back\nstraight')]),
 B([('move0',.5)],[('rep','plain',0,0,.4),('rep','plain',0,W,2.8),('rep','plain',W,W,1.2)],[('fixed',.6,4.2,'rep',0,('wallT','wallB')),L(1.1,4.2,'glute',(.15,.60),'Hips back')]),
 B([('move1',.2)],[('rep','plain',W,D,2.2),('rep','plain',D,D,.25),('stray','plain',0,1,1.2),('stray','plain',1,1,1.6),('stray','plain',1,0,.8)],[('fixed',.6,2.3,'stray',0,('pathT','pathB')),('off',2.5,5.95,'stray',0,('pathT','weight','pathB')),L(.6,2.3,'weight',(.82,.74),'Close to\nyour legs'),L(3.3,5.1,'weight',(.84,.88),'Too far\nforward')]),
 B([('move2',.2)],[('rep','plain',D,1,1.9),('rep','plain',1,1,1.9),('rep','plain',1,0,1.6)],[L(2.2,3.8,'weight',(.20,.90),'Down past\nyour knees')]),
 B([('move3',.1)],[('rep','plain',0,1,3.),('rep','plain',1,1,2.3)],[('line',.8,2.8,('eye','gaze')),L(.8,2.8,'eye',(.84,.07),'Eyes follow\nthe floor'),('line',3.,5.2,('tail','neck','crown')),L(3.,5.2,'crown',(.80,.22),'Head in line')]),
 B([('move4',.2)],[('rep','plain',1,1,.6),('rep','plain',1,0,3.1),('rep','plain',0,0,.8),('behind','plain',0,1,.9)],[L(.7,2.1,'glute',(.15,.30),'Squeeze\nyour glutes'),L(2.3,4.3,'hip',(.15,.40),'Hips\nforward')]),
 B([('feel0',.3),('feel1',6.1)],[('work','real',0,0,.4),('work','real',0,1,3.),('work','real',1,1,2.6),('work','real',1,0,2.1),('work','real',0,0,.5)],[('head',.4,5.7,D1),('arrow',.4,5.7,('longer','ham0','ham1',-.13)),L(.4,5.7,'hams',(.17,.84),'Hamstrings'),('head',6.1,8.5,U1),('arrow',6.1,8.5,('shorter','ham0','ham1',-.13)),L(6.1,8.5,'gmax',(.17,.40),'Glutes'),L(6.1,8.5,'hams',(.17,.84),'Hamstrings')]),
 B([('watch0',2.)],[('rep','plain',0,1,1.5),('zoom','bone',0,1,.9),('fault','bone',0,0,.5),('fault','bone',0,1,1.6),('fault','bone',1,1,.7),('fault','bone',1,0,1.3),('fault','bone',0,0,1.7),('zoom','bone',1,0,.7)],[('fixed',2.3,8.1,'fault',0,('tail','neck')),('head',2.9,5.2,'Not this: back rounded'),('head',6.4,8.1,'This: back flat'),L(3.9,5.2,'bend',(.40,.16),'Rounded')]),
 B([('remember',.2),('key',1.1)],[('rep','plain',1,1,3.2),('rep','plain',1,0,1.7),('behind','plain',0,1,.9)],[L(1.1,3.1,'hip',(.15,.62),'Hinge at\nthe hips'),L(2.0,3.1,'knee',(.17,.80),'Soft\nknees')]),
]
REP=[('work','real',0,0,1.3),('work','real',0,1,2.6),('work','real',1,1,.4),('work','real',1,0,1.6),('work','real',0,0,.2)]; RL=sum(r[-1] for r in REP)      # a steady rep to train beside, only the main muscles lit; starts and ends standing, so it joins the lesson and itself
# One silent reminder a rep, always in the same corner. It comes up while he stands, before the rep, because at the bottom you should be looking at the floor; its line stays until that part of the rep is done.
REMIND=[('Hips back\nto the wall',4.7,('wall',)),('Weights close\nto your legs',5.7,('weight',)),('Keep your\nback flat',5.7,('line','tail','neck')),('Squeeze your\nglutes to stand',6.,('glutes',)),None]      # words, until when, what is drawn; the last rep is clean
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
        if (l0!=l) and t-T<.45: im=Image.blend(pic(p0,l0,at(p0,v0)),im,sm((t-T)/.45))
    return im,p,i
def frame(t):
    im,p,i=picture(SHOTS,min(t,END-1e-3)); here={n:q[i] for n,q in A(p).items()}
    for o in OVER:
        k,a,b=o[:3]
        if not a<=t<b: continue
        al=min(1,(t-a)/.25,(b-t)/.25); q=o[3:]
        if k=='label': im=names(im,here,{q[0]:(q[1],q[2])},al)
        elif k=='head': im=names(im,here,{},al,q[0])
        elif k=='line': im=names(im,here,{},al,None,q[0])
        elif k in('fixed','off'):      # the right line stays where it is and the body leaves it
            f={n:v[q[1]] for n,v in A(q[0]).items()}; f['weight']=here.get('weight',f.get('weight')); im=names(im,f,{},al,None,(('=',) if k=='off' else ())+q[2])
        elif k=='arrow': im=names(im,here,{},al,None,None,q[0]+(grow('deadlift',A('work'),i),))
    return im
_ls=[]; _t=0.
for p,l,u0,u1,d in LOOP: _ls.append((_t,d,p,l,u0,u1)); _t+=d
LEN=_t
@functools.lru_cache(None)
def wall():      # upright, just touching his hips where they are furthest back
    x=Image.open(f'{O}lesson-work-real/{files("work")[-1]}').convert('RGBA').getchannel('A'); w,h=x.size; b=x.crop((0,round(h*.35),w,round(h*.62))).point(lambda v:255*(v>128)).getbbox()[0]/w; return {'a':[b-.006,.34],'b':[b-.006,.93]}
def loopframe(t):
    t%=LEN; im,p,i=picture(_ls,t); r=REMIND[int(t/RL+1e-6)]; t%=RL
    if not r or t>=r[1]: return im
    here={n:q[i] for n,q in A(p).items()}; words,end,(kind,*q)=r; al=min(1,t/.25,(end-t)/.25)
    if kind=='wall': return names(im,wall(),{},al,words,('a','b'),size=.072)
    if kind=='line': return names(im,here,{},al,words,tuple(q),size=.072)
    if kind=='weight': return names(im,here,{},al,words,('weight','pathB'),size=.072)
    im=names(im,here,{},al,words,size=.072); u=min(1,(t-4.3)/.25,(end-t)/.25)      # the arrow only on the way up: they drive his hips forward
    return names(im,here,{},u,None,None,('glute',(-.21,.0),(-.14,.0),(-.075,.0))) if u>0 else im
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
