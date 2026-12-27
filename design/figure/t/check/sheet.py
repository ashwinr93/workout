# sheet.py <folder> <out.jpg> <cols> <w>
import sys,glob; from PIL import Image,ImageDraw
f=sorted(glob.glob(sys.argv[1]+'/*.png')); c=int(sys.argv[3]); w=int(sys.argv[4]); i=[Image.open(x).convert('RGB') for x in f]; h=round(w*i[0].height/i[0].width)
s=Image.new('RGB',(w*c,h*-(-len(i)//c)))
for n,x in enumerate(i): p=(n%c*w,n//c*h); s.paste(x.resize((w,h),3),p); ImageDraw.Draw(s).text((p[0]+8,p[1]+8),f[n].split('/')[-1][:-4],fill='yellow',font_size=18)
s.save(sys.argv[2])
