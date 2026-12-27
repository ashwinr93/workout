# film.py <frames folder> <out.mp4> [lower hold lift top] : one rep from the rendered steps (first = bottom), in the app's tempo
import sys,os,subprocess; from PIL import Image
d,o=sys.argv[1:3]; lo,ho,li,to=[float(x) for x in sys.argv[3:7]] if len(sys.argv)>6 else(2,.3,1.4,.7); n=len(os.listdir(d)); im=[]
for i in range(n):
    a=Image.open(f'{d}/{i:03d}.png').convert('RGBA'); b=Image.new('RGBA',a.size,(233,237,240,255)); b.alpha_composite(a); im.append(b.convert('RGB').tobytes())
e=lambda x:x*x*(3-2*x); T=lo+ho+li+to; F=30; seq=[]
for f in range(round(T*F)):
    t=f/F; u=1-e(t/lo) if t<lo else 0 if t<lo+ho else e((t-lo-ho)/li) if t<lo+ho+li else 1; seq.append(round(u*(n-1)))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{a.width}x{a.height}','-r',str(F),'-i','-','-c:v','libx264','-preset','slow','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart',o],stdin=subprocess.PIPE)
for s in seq: p.stdin.write(im[s])
p.stdin.close(); p.wait(); print(o,os.path.getsize(o)//1024,'KB',len(seq),'frames')
