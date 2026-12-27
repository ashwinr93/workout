# reveal.py <out.mp4>: a rep on the plain body (how to move), then the working muscles appear with their names (what it works)
import sys,os,subprocess; from backdrop import *; from names import names,O
a,b='r-plain','r-real'; n=len(os.listdir(f'{O}film-m-{b}')); F=30; e=lambda x:x*x*(3-2*x); lo,ho,li,to=2,.3,1.4,.7; T=lo+ho+li+to
A=[lay(Image.open(f'{O}film-m-{a}/{i:03d}.png'),'night') for i in range(n)]; B=[lay(Image.open(f'{O}film-m-{b}/{i:03d}.png'),'night') for i in range(n)]
def step(t):
    t%=T; u=1-e(t/lo) if t<lo else 0 if t<lo+ho else e((t-lo-ho)/li) if t<lo+ho+li else 1; return u*(n-1)
w,h=A[0].size; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(F),'-i','-','-c:v','libx264','-preset','slow','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE); N=round(3*T*F)
for f in range(N):
    t=f/F; i=round(step(t)); m=e(min(1,max(0,(t-T+.5)/.7)))*e(min(1,max(0,(3*T-t)/.4)))      # on as the first rep ends, off as the third does
    im=Image.blend(A[i],B[i],m); im=names(im,'r',i,m) if m>.02 else im; p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print(sys.argv[1],os.path.getsize(sys.argv[1])//1024,'KB',N,'frames')
