# the backdrop is laid behind the see-through frames afterwards, so changing it needs no new render
import numpy as np; from PIL import Image
TONES={'pale':('#e9edf0','#e9edf0',0),'slate':('#5d6873','#3a434d',0),'night':('#2b333d','#0f1318',.75),'mid':('#7389a0','#53687f',0)}     # middle, edges, light on the floor
def backdrop(size,tone):
    w,h=size; A,B,k=TONES[tone]; a,b=[np.array([int(c[i:i+2],16) for i in(1,3,5)],float) for c in(A,B)]; y,x=np.mgrid[0:h,0:w]; r=np.hypot((x/w-.5)/.62,(y/h-.58)/.62); t=np.clip(r,0,1)[...,None]; t=t*t*(3-2*t); q=a+(b-a)*t
    if k: g=np.exp(-((x/w-.5)/.42)**2-((y/h-.9)/.13)**2)[...,None]; q=q+(np.array([72,84,97.])-q)*g*k      # so the feet cast a shadow
    q=q+np.random.default_rng(1).uniform(-.5,.5,(h,w,1)); return Image.fromarray(np.clip(q.round(),0,255).astype('u1')).convert('RGBA')
def lay(im,tone): im=im.convert('RGBA'); s=backdrop(im.size,tone); s.alpha_composite(im); return s.convert('RGB')
from PIL import ImageFilter
def xray(body,bones,alpha=1.,joint=None,r=.16):      # the bones seen through the body: the skin around them darkens, strongest at the joint
    a=bones.getchannel('A'); w,h=a.size; soft=a.filter(ImageFilter.GaussianBlur(h*.018)).point(lambda v:min(255,int(v*1.7))); dark=Image.new('RGBA',body.size,(24,34,48,255)); out=body.copy()
    m=Image.eval(soft,lambda v:int(v*.80*alpha)); d=Image.composite(dark,body,m); d.putalpha(body.getchannel('A')); b=bones.copy(); b.putalpha(Image.eval(a,lambda v:int(v*alpha))); d.alpha_composite(b); return d
