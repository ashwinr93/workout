# resume.py: a film that was stopped carries on where it was. A finished picture is kept only if nothing it was made from has changed: these scripts, the data, the settings, the part itself. AGAIN=1 draws everything afresh.
import os,json,glob,hashlib
APART=('lesson','marks','backdrop','reveal','film','flexcut','contacts','measure','turns','angles','fields','reg','labels','w2m','form')      # these never touch a rendered picture (what they write to data/ is counted there); a new script counts until it is named here
SET_=('PX','SPP','STEPS','LOOK','LOOKS','BODY','RED','GAIN','EX','VIEW','NAME','PART')
def made_from(S,what):
    h=hashlib.sha1(repr((what,[(k,os.environ.get(k)) for k in SET_])).encode())
    for p in sorted(glob.glob(S+'t/*.py')+glob.glob(S+'data/*')):
        if os.path.isfile(p) and os.path.basename(p)[:-3] not in APART: h.update(os.path.basename(p).encode()); h.update(open(p,'rb').read())
    return h.hexdigest()
class Resume:
    def __init__(s,S,name,*what):
        s.f=f'{S}out/done-{name}.json'; s.d=dict(sig=made_from(S,what),done={}); s.name=name; s.kept=0
        try: old=json.load(open(s.f))
        except (OSError,ValueError): old={}
        if old.get('sig')==s.d['sig'] and not os.environ.get('AGAIN'): s.d=old
    def __call__(s,i,paths,draw):      # what draw() gives back, from last time if its pictures are still the ones it drew
        q=s.d['done'].get(str(i)); at=lambda:[os.path.getmtime(p) if os.path.exists(p) else None for p in paths]
        if q and q['at']==at(): s.kept+=1; return q['a']
        a=draw(); s.d['done'][str(i)]=dict(at=at(),a=a); json.dump(s.d,open(s.f+'.new','w')); os.replace(s.f+'.new',s.f); return a
    def say(s): s.kept and print('LOG',s.name,'kept',s.kept,'finished pictures from last time',flush=True)
