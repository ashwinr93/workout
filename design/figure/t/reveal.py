# reveal.py <view> <out.mp4>: one rep plain (how to move), one with the working muscles named, one with the joints named; the words fade with the picture they belong to
import sys,os,subprocess; from names import *
F=30; e=lambda x:x*x*(3-2*x)
# reps: seconds to the far end, held there, back, held here; first: which end the frames start from. show: heading and words for the muscles, then the joints
SHOW={
 'r':dict(rep=(2,.4,1.4,.7),start=1,muscles=('Muscles working',{'glutes':((.17,.40),'Glutes'),'hams':((.17,.60),'Hamstrings')}),joints=('How to do it',{'back':((.25,.15),"Don't round here"),'hip':((.17,.44),'Hips bend')})),
 'b':dict(rep=(1.3,.9,2,.6),start=0,muscles=('Muscles working',{'glutes':((.40,.87),'Glutes')}),joints=('How to do it',{'back':((.33,.87),"Don't arch here"),'hip':((.64,.89),'Hips lift')})),
 'c':dict(rep=(2.2,2.6,1.6,.5),start=0,muscles=('Muscles stretching',{'quads':((.75,.89),'Quads'),'hipflexors':((.80,.36),'Hip flexors')}),joints=('How to hold it',{'back':((.80,.34),"Don't arch here"),'tail':((.74,.90),'Tailbone tucks under')})),
}
def load(v,l): d=f'{O}film-m-{v}-{l}/'; return [Image.open(d+x).convert('RGBA') for x in sorted(os.listdir(d))]
def frames(v):
    s=SHOW[v]; lo,ho,ba,to=s['rep']; T=lo+ho+ba+to; pl,mu,bo=(load(v,l) for l in('plain','real','bone')); n=len(pl); A=json.load(open(f'{O}anchors-{v}.json'))
    P=[lay(x,'night') for x in pl]; M=[lay(x,'night') for x in mu]; B=[lay(xray(x,y),'night') for x,y in zip(pl,bo)]
    def step(t): t%=T; u=e(t/lo) if t<lo else 1 if t<lo+ho else 1-e((t-lo-ho)/ba) if t<lo+ho+ba else 0; return (1-u if s['start'] else u)*(n-1)
    up=lambda t,a: e(min(1,max(0,(t-a)/.5)))
    for f in range(round(3*T*F)):
        t=f/F; x=step(t); i=round(x); m=up(t,T-.45)*(1-up(t,2*T-.45)); j=up(t,2*T-.45)*(1-up(t,3*T-.5)); im=P[i]
        if m: im=Image.blend(im,M[i],m)
        if j: im=Image.blend(im,B[i],j)
        at={a:q[i] for a,q in A.items()}
        for k,q in((m,'muscles'),(j,'joints')):
            z=max(0,k*2-1)      # words come after their picture and go before it, so two sets never overlap
            if z: im=names(im,at,s[q][1],z,s[q][0])
        yield im
if __name__=='__main__':
    v,out=sys.argv[1:]; p=None; N=0
    for im in frames(v):
        if p is None: w,h=im.size; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(F),'-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','slow','-crf','22','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out],stdin=subprocess.PIPE)
        p.stdin.write(im.tobytes()); N+=1
    p.stdin.close(); p.wait(); print(out,os.path.getsize(out)//1024,'KB',round(N/F,1),'s')
