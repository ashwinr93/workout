# strip.sh film out.jpg every(s) cols width [start] [len]
ffmpeg -v error -y -ss ${6:-0} ${7:+-t $7} -i $1 -vf "fps=1/$3,scale=$5:-1,tile=$4x20:padding=4" -frames:v 1 $2.png && python3 - $2 <<'P'
import sys; from PIL import Image,ImageChops
i=Image.open(sys.argv[1]+'.png').convert('RGB'); b=i.point(lambda v:255*(v>6)).getbbox(); i.crop((0,0,i.width,b[3])).save(sys.argv[1],quality=88); print(i.width,b[3])
P
