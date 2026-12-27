# reveal.py <film> <out.mp4>: cuts a film's parts (shots.py) together and adds the words. reveal.py <film> <still folder> <seconds,...>: single moments, for showing to people.
# First how to do it, on the plain body, with how far to go; then the working muscles, named; then the bones, only where the mistake to avoid is in the back or a joint and can't be seen from outside.
import sys,os,subprocess; from names import *; from shots import PARTS
F=30; e=lambda x:x*x*(3-2*x)
def S(part,a,b,t,look='plain',head=None,put={},line=None,arrow=None): return dict(part=part,a=a,b=b,t=t,look=look,head=head,put=put,line=line,arrow=arrow)
def move(part,look,head,t,hold,back,rest,put={},end={},line=None):      # a rep: there, held, back, rest; put: words all through; end: words at the far end only
    return[S(part,0,1,t,look,head,put),S(part,1,1,hold,look,head,{**put,**end},line),S(part,1,0,back,look,head,put),S(part,0,0,rest,look,head,put)]
def wrong(no,noput,yes,yesput,arrow=None): return[S('fault',0,1,.9,'bone',no),S('fault',1,1,1.6,'bone',no,noput),S('fault',1,0,1.1,'bone',yes),S('fault',0,0,2.4,'bone',yes,yesput,arrow=arrow)]      # the mistake, then the fix, in one place: 'don't' alone meant little to people who couldn't see what it looks like
GL={'gmax':((.60,.88),'Glutes')}; HG={'gmax':((.17,.40),'Glutes'),'hams':((.17,.62),'Hamstrings')}; QH={'quads':((.80,.90),'Quads'),'hipflexors':((.82,.34),'Hip flexors')}
FILMS={
 'bridge':[S('rep',0,0,1.8,head='How to do it',put={'weight':((.40,.24),'Weight across your hips'),'ankle':((.70,.90),'Feet close to your hips')}),S('rep',0,1,1.3,head='How to do it'),S('rep',1,1,2.4,head='How to do it',put={'hip':((.42,.90),'Shoulders, hips, knees in line')},line=('shoulder','hip','knee')),S('rep',1,0,2,head='How to do it'),S('rep',0,0,.4,head='How to do it')]
   +move('rep','real','Muscles working',1.3,1.2,2,.8,GL),
 'deadlift':[S('front',0,0,1.7,head='How to do it',put={'weight':((.80,.36),'A dumbbell\nin each hand')}),S('front',0,1,2,head='How to do it'),S('front',1,1,2.4,head='How to do it',put={'weight':((.22,.90),'Down to\nmid-shin'),'knee':((.17,.55),'Knees\nslightly bent')}),S('front',1,0,1.4,head='How to do it'),S('turn',0,1,1.3)]
   +move('rep','real','Muscles working',2,.8,1.4,.5,HG)+[S('rep',0,1,1.8,'bone','Protect your back'),S('rep',1,1,.5,'bone','Protect your back')]+wrong('Not this: back rounded',{'back':((.27,.22),'Rounded')},'This: back flat',{'hip':((.15,.55),'Bend at\nthe hips')})+[S('rep',1,0,1.4,'bone','This: back flat')]+[S('rep',0,0,.5),S('turn',1,0,1.1)],
 'couch':[S('in',0,0,1.6,head='1. Foot up behind you'),S('in',0,.55,1.9,head='2. Knee down on a cushion'),S('in',.55,.55,.7,head='2. Knee down on a cushion'),S('in',.55,1,1.1,head='3. Other foot forward'),S('in',1,1,1.4,head='3. Other foot forward',put={'ankleL':((.80,.93),'Knee over ankle')},line=('kneeL','ankleL')),
   S('rep',0,1,2.2,'plain','4. Rise up and hold'),S('rep',1,1,3.2,'real','Muscles stretching',QH),S('zoom',0,1,1.6,'bone','Protect your back')]+wrong('Not this: back arched',{'back':((.24,.30),'Arched')},'This: tailbone tucked under',{'glute':((.17,.88),'Squeeze\nthis glute')},('tail',(-.13,-.08),(-.15,.05),(-.055,.075)))+[S('zoom',1,0,1.2,'plain')],
 'row':[S('rep',0,0,.8,head='How to do it')]+move('rep','plain','How to do it',1.4,.6,2,.4)+move('rep','real','Muscles working',1.4,.8,2,.5,{'lats':((.13,.27),'Lats'),'upperback':((.66,.10),'Upper back')})+move('rep','bone','What moves',1.4,1.2,2,.5,{'blade':((.20,.25),'Shoulder blade\nslides in')}),
}
_C={}
def pics(f,p,l):
    if (f,p,l) not in _C:
        d=f'{O}{f}-{p}-'; r=[Image.open(f'{d}{"real" if l=="real" else "plain"}/{x}').convert('RGBA') for x in sorted(os.listdir(d+'plain'))]
        if l=='bone': r=[xray(x,Image.open(f'{d}bone/{y}').convert('RGBA')) for x,y in zip(r,sorted(os.listdir(d+'bone')))]
        _C[f,p,l]=[lay(x,'night') for x in r]
    return _C[f,p,l]
def still(f,s,x,mix=None):
    p=pics(f,s['part'],s['look']); i=round(x*(len(p)-1)); return p[i],i
def frame(f,t):
    A={p[0]:json.load(open(f'{O}anchors-{f}-{p[0]}.json')) for p in PARTS[f]}; sg=FILMS[f]; T=0
    for j,s in enumerate(sg):
        if t<T+s['t'] or j==len(sg)-1: break
        T+=s['t']
    x=min(1,(t-T)/s['t']); u=s['a']+(s['b']-s['a'])*e(x); im,i=still(f,s,u); pv=sg[j-1]; nx=sg[(j+1)%len(sg)]; el,left=t-T,T+s['t']-t
    if (pv['look']!=s['look'] or (pv['part'],s['part'])==('rep','in')) and el<.5 and (j or pv['part']!=s['part']): im=Image.blend(still(f,pv,pv['b'])[0],im,e(el/.5))
    at={n:q[i] for n,q in A[s['part']].items()}; fade=lambda same_p,same_n:min(1 if same_p else max(0,(el-.15)/.35),1 if same_n else max(0,left/.3),1)
    if s['head']: im=names(im,at,{},fade(pv['head']==s['head'],nx['head']==s['head']),s['head'])
    for n,w in s['put'].items(): im=names(im,at,{n:w},fade(pv['put'].get(n)==w,nx['put'].get(n)==w))
    if s['arrow']: im=names(im,at,{},fade(0,0),None,None,s['arrow'])
    if s['line']: im=names(im,at,{},fade(0,0),None,s['line'])
    return im
if __name__=='__main__' and len(sys.argv)==4:
    f,d=sys.argv[1:3]; os.makedirs(d,exist_ok=True)
    for t in sys.argv[3].split(','): frame(f,float(t)).save(f'{d}/{f}-{float(t):05.1f}.png')
elif __name__=='__main__':
    f,out=sys.argv[1:]; p=None; N=round(sum(s['t'] for s in FILMS[f])*F)
    for i in range(N):
        im=frame(f,i/F)
        if p is None: w,h=im.size; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(F),'-i','-','-vf','crop=trunc(iw/2)*2:trunc(ih/2)*2,scale=out_color_matrix=bt709','-c:v','libx264','-preset','slow','-crf','22','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out],stdin=subprocess.PIPE)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); print(out,os.path.getsize(out)//1024,'KB',round(N/F,1),'s')
