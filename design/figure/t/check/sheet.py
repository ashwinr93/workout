# check/sheet.py: a finished lesson and its loop at a glance, with the words of lesson.json drawn on as the app draws them. python3 check/sheet.py <exercise> -> out/sheet-<exercise>-lesson.jpg (a frame a second) -loop.jpg and a hold's -getin.jpg (two a second)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lesson import *
D=f'{HERE}/../page/lesson/{EX}/'; J=json.load(open(D+'lesson.json')); w,h,cols=452,416,9
for n,fps,ws in(('lesson',1,J['words']),('loop',2,J['loopWords']))+((('getin',2,J['getinWords']),) if 'getinWords' in J else ()):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'{D}{n}.mp4','-vf',f'select=not(mod(n\\,{F//fps})),scale={w}:{h}','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout; k=len(b)//(w*h*3); s=Image.new('RGB',(cols*(w+4),-(-k//cols)*(h+4)))
    for i in range(k):
        P=Pen(Image.frombytes('RGB',(w,h),b[i*w*h*3:(i+1)*w*h*3]))
        for v,a in showing(ws,i/fps): tell(P,v,a)
        s.paste(P.done(),(i%cols*(w+4),i//cols*(h+4)))
    o=os.path.normpath(f'{O}sheet-{EX}-{n}.jpg'); s.save(o,quality=88); print(o)
