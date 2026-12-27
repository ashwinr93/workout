# reveal.py <film> <out.mp4>: cuts a film's parts (shots.py) together and adds the words. reveal.py <film> <still folder> <seconds,...>: single moments, for showing to people.
# First how to do it, on the plain body, with how far to go; then the working muscles, named; then the bones, only where the mistake to avoid is in the back or a joint and can't be seen from outside.
import sys,os,subprocess; from names import *; from shots import PARTS
F=30; RED=os.environ.get('RED','real');      # RED=muted or deep: the other shades, if joints.py has rendered them
e=lambda x:x*x*(3-2*x)
def S(part,a,b,t,look='plain',head=None,put={},line=None,arrow=None): return dict(part=part,a=a,b=b,t=t,look=look,head=head,put=put,line=line,arrow=arrow)
def move(part,look,head,t,hold,back,rest,put={},end={},line=None):      # a rep: there, held, back, rest; put: words all through; end: words at the far end only
    return[S(part,0,1,t,look,head,put),S(part,1,1,hold,look,head,{**put,**end},line),S(part,1,0,back,look,head,put),S(part,0,0,rest,look,head,put)]
def wrong(before,no,noput,fix,yes,yesput,arrow=None,line=None):      # the mistake, then the fix, in one place: 'don't' alone meant little to people who couldn't see what it looks like. 'Not this' warns as the body sets off into the mistake; 'This' waits until it is right
    return[S('zoom',0,0,.6,'bone',before,line=line),S('zoom',0,1,1.6,'bone',before,line=line),S('fault',0,1,1.5,'bone',no,line=line),S('fault',1,1,2.6,'bone',no,noput,line),S('fault',1,0,1.6,'bone',fix,line=line,arrow=arrow),S('fault',0,0,3.,'bone',yes,yesput,line,arrow)]
GL={'gmax':((.16,.92),'Glutes')}; GS,GG=('shorter','glu0','glu1',(.10,.07)),('longer','glu0','glu1',(.10,.07)); SHK=('=','shoulder','hip','knee'); GD,GU='Down: glutes working\nas they lengthen','Up: glutes working\nas they shorten'; ST='Stop at the straight line'; DOWN,UP='Down: working\nas they lengthen','Up: working\nas they shorten'; LG,SH=('longer','ham0','ham1',-.13),('shorter','ham0','ham1',-.13); HG={'gmax':((.17,.40),'Glutes'),'hams':((.17,.84),'Hamstrings')}; HT={'handL':((.80,.20),'Hands on\nyour thigh')}; QH={'quads':((.80,.90),'Quads'),'hipflexors':((.82,.17),'Hip flexors')}
RL={'rail':((.84,.22),'Hold a\nsturdy chair')}; OUT=('To finish:\nlower down','Hold the chair','Front foot back','Stand up,\nstill holding on','Lower your foot')      # the way out is the way in backwards, the chair held before anything else moves
FILMS={
 'bridge':[S('rep',0,0,1.8,head='How to do it',put={'weight':((.40,.24),'Weight across your hips'),'ankle':((.70,.90),'Feet close to your hips')}),S('rep',0,1,1.3,head='How to do it'),S('rep',1,1,2.4,head='How to do it',put={'hip':((.42,.90),'Shoulders, hips, knees in line'),'weight':((.34,.22),'Hold it on your hips')},line=('shoulder','hip','knee')),S('rep',1,0,2,head='How to do it'),S('rep',0,0,.4,head='How to do it')]
   +[S('zoom',0,1,1.1)]+[S('work',0,0,.7,'real',GU,GL,arrow=GS),S('work',0,1,1.9,'real',GU,GL,arrow=GS),S('work',1,1,1.4,'real',GU,GL,arrow=GS),S('work',1,0,2.4,'real',GD,GL,arrow=GG),S('work',0,0,.8,'real',GD,GL,arrow=GG)]+[S('zoom',1,1,.5),S('zoom',1,0,.9)]
   +[S('rep',0,1,1.5,head=ST),S('turn',0,0,.6,'bone',ST,line=SHK),S('turn',0,1,1.2,'bone',ST,line=SHK),S('fault',0,0,.6,'bone',ST,line=SHK),S('fault',0,1,1.5,'bone','Not this: hips too high',line=SHK),S('fault',1,1,2.6,'bone','Not this: hips too high',{'hip':((.60,.20),'Hips above the line'),'back':((.52,.90),'Lower back arched')},SHK),S('fault',1,0,1.6,'bone','Fix: lower to the line',line=SHK),S('fault',0,0,3.,'bone','This: one straight line',{'gmax':((.60,.90),'Squeeze your glutes')},SHK)]
   +[S('turn',1,1,.5),S('turn',1,0,1.),S('rep',1,0,2.),S('rep',0,0,.5)],
 'deadlift':[S('turn',0,0,2.4,head='How to do it',put={'weight':((.80,.36),'A dumbbell\nin each hand')}),S('turn',0,1,1.3,head='How to do it'),S('rep',0,1,2.6,head='How to do it',put={'hip':((.17,.42),'Bend at\nthe hips')}),
   S('rep',1,1,2.8,head='How to do it',put={'weight':((.20,.90),'Down past\nyour knees'),'knee':((.17,.62),'Knees\nslightly bent')}),S('rep',1,0,1.8,head='How to do it'),S('rep',0,0,.5,head='How to do it')]
   +[S('behind',0,1,.9)]+[S('work',0,0,.7,'real',DOWN,HG,arrow=LG),S('work',0,1,2.4,'real',DOWN,HG,arrow=LG),S('work',1,1,1.4,'real',DOWN,HG,arrow=LG),S('work',1,0,2.2,'real',UP,HG,arrow=SH),S('work',0,0,.8,'real',UP,HG,arrow=SH)]+[S('behind',1,1,.5),S('behind',1,0,.8)]
   +[S('rep',0,0,.6,'bone','Keep your\nback flat'),S('rep',0,1,1.8,'bone','Keep your\nback flat')]+wrong('Keep your\nback flat','Not this: back rounded',{'bend':((.40,.16),'Rounded')},'Fix: flatten it','This: back flat',{'hip':((.15,.62),'Bend at\nthe hips')},None,('tail','neck'))+[S('zoom',1,1,.5),S('zoom',1,0,1.),S('rep',1,0,1.6),S('turn',1,0,1.1)],
 'couch':[S('up',0,0,2.2,head='1. Foot up on the couch',put=RL),S('up',0,1,2.6,head='1. Foot up on the couch',put=RL),S('up',1,1,.6,head='1. Foot up on the couch',put=RL),S('in',0,.55,3.6,head='2. Knee down on a cushion'),S('in',.55,.55,.7,head='2. Knee down on a cushion'),
   S('in',.55,.8,1.5,head='3. Other foot forward'),S('in',.8,.8,2.2,head='3. Other foot forward',put={'ankleL':((.80,.93),'Knee over ankle')},line=('kneeL','ankleL')),S('in',.8,1,1.1,head='4. Rise up and hold'),
   S('rep',0,1,2.2,'plain','4. Rise up and hold'),S('rep',1,1,1.8,'plain','4. Rise up and hold',HT),S('hold',1,1,3.2,'real','Muscles stretching',QH,arrow=('longer','thighT','thighB',0))]+wrong('Keep your hips level','Not this: back arched',{'back':((.24,.30),'Arched'),'beltB':((.17,.52),'Hips tip\nforward')},'Fix: tuck under','This: tailbone tucked',{'glute':((.17,.91),'Squeeze\nthis glute'),'beltB':((.17,.52),'Hips level')},('tail',(-.16,-.10),(-.17,.09),(-.045,.10)),('beltB','beltF'))+[S('zoom',1,1,.5),S('zoom',1,0,1.2,'plain')]+[
   S('rep',1,0,1.8,head=OUT[0]),S('in',1,.8,1.4,head=OUT[1]),S('in',.8,.8,.8,head=OUT[1]),S('in',.8,.55,1.5,head=OUT[2]),S('in',.55,0,3.4,head=OUT[3]),S('in',0,0,.5,head=OUT[3]),S('up',1,0,2.6,head=OUT[4]),S('up',0,0,1.,head=OUT[4])],
 'row':[S('rep',0,0,.8,head='How to do it')]+move('rep','plain','How to do it',1.4,.6,2,.4)+move('rep','real','Muscles working',1.4,.8,2,.5,{'lats':((.13,.27),'Lats'),'upperback':((.66,.10),'Upper back')})+move('rep','bone','What moves',1.4,1.2,2,.5,{'blade':((.20,.25),'Shoulder blade\nslides in')}),
}
_L=json.load(open(O+'../data/lengths.json')); FLESH={'deadlift':('ham',_L['bf']['flesh'][40:0:-1],1.),'bridge':('glu',_L['bridge']['gmax']['whole'],1.5)}      # through the 'work' part, and how much bigger than the muscle to draw it
def grow(f,A,i):      # the arrow is as long as the muscle's own flesh (lengths.mjs), not as its ends happen to look from this side
    m,L,z=FLESH[f]; n=len(A[m+'0'])-1; d=lambda j:np.linalg.norm(np.array(A[m+'0'][j])-A[m+'1'][j]); r=int(np.argmin(L)>0)*n; return z*d(r)/d(i)*float(np.interp(i/n*(len(L)-1),range(len(L)),L))/min(L)
_C={}
def pics(f,p,l):
    if (f,p,l) not in _C:
        d=f'{O}{f}-{p}-'; r=[Image.open(f'{d}{RED if l=="real" else "plain"}/{x}').convert('RGBA') for x in sorted(os.listdir(d+'plain'))]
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
    if pv['look']!=s['look'] and el<.5 and (j or pv['part']!=s['part']): im=Image.blend(still(f,pv,pv['b'])[0],im,e(el/.5))
    at={n:q[i] for n,q in A[s['part']].items()}; fade=lambda same_p,same_n:min(1 if same_p else max(0,(el-.15)/.35),1 if same_n else max(0,left/.3),1)
    if s['head']: im=names(im,at,{},fade(pv['head']==s['head'],nx['head']==s['head']),s['head'])
    for n,w in s['put'].items(): im=names(im,at,{n:w},fade(pv['put'].get(n)==w,nx['put'].get(n)==w))
    if s['arrow']: im=names(im,at,{},fade(pv['arrow']==s['arrow'],nx['arrow']==s['arrow']),None,None,s['arrow']+(grow(f,A['work'],i),) if s['part']=='work' else s['arrow'])
    if s['line']: im=names(im,at,{},fade(pv['line']==s['line'],nx['line']==s['line']),None,s['line'])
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
