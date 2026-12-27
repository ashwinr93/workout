# check/sheet.py: a finished lesson and its loop at a glance. python3 check/sheet.py <exercise> -> out/sheet-<exercise>-lesson.jpg (a frame a second) and -loop.jpg (two a second)
import sys,os,subprocess
H=os.path.dirname(os.path.abspath(__file__))+'/../../'
for n,fps,cols in(('lesson',1,9),('loop',2,9)):
    f,o=f'{H}page/lesson/{sys.argv[1]}/{n}.mp4',f'{H}out/sheet-{sys.argv[1]}-{n}.jpg'; s=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True,check=True).stdout)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-vf',f'fps={fps},scale=300:-1,tile={cols}x{-(-int(s*fps)//cols)}:padding=4','-frames:v','1','-q:v','3',o],check=True); print(os.path.normpath(o))
