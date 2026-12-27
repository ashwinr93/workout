import sys; sys.path.insert(0,'/Users/ashwinraghavan/Projects/Workout/design/figure/t'); sys.argv=['x','plan']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from lesson import *
# draw each muscle mark alone and count its solid pixels that fall on him, over every step
for k,q in(('beside',('ham',)),('beside',('glu',)),('stretch',('ham','longer')),('stretch',('glu','shorter'))):
    worst=0; at_=None
    for i in range(0,100,3):
        al=np.asarray(alpha('work',i))>128; b=Image.new('RGB',(al.shape[1],al.shape[0]),(0,0,0)); P=Pen(b); ink(P,k,'work',i,1.,q,1.); m=np.asarray(P.done().convert('L'))>120; n=int((m&al).sum()); tot=int(m.sum()); near=int((m&np.roll(al,-30,1)).sum())
        if n>worst: worst,at_=n,i
    print(k,q,'pixels on his body, worst step:',worst,at_,"| drawn",tot,"| would count if he stood 30 px nearer",near)
