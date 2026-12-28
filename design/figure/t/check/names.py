# check/names.py: is any name at the top of moves.py, press.py or deadbug.py given twice? These files share one space, so the second quietly replaces the first and another exercise's film changes. python3 check/names.py, after adding poses or merging.
import ast,collections,os
T=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; SHARED=('scene','look','rig','render','pose','moves','press','deadbug','birddog','tones','tissue','joints'); OURS=('moves','press','deadbug','birddog')
MEANT={'deform','plant'}      # deform: each wraps the one before; plant: look.py's is only its own
seen=collections.defaultdict(list)
for f in SHARED:
    if not os.path.exists(T+f+'.py'): continue
    for n in ast.parse(open(T+f+'.py').read()).body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)): seen[n.name].append(f'{f}.py:{n.lineno}')
        elif isinstance(n,ast.Assign):
            for t in n.targets:
                for x in(t.elts if isinstance(t,ast.Tuple) else [t]):
                    if isinstance(x,ast.Name): seen[x.id].append(f'{f}.py:{n.lineno}')
off={k:v for k,v in seen.items() if len(v)>1 and k not in MEANT and any(p.startswith(OURS) for p in v)}
for k,v in off.items(): print(k,*v)
print(len(off),'off'); raise SystemExit(bool(off))
