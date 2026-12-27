import numpy as np,sys
D='/Users/ashwinraghavan/Projects/Workout/design/anatomy/sources/bodyparts3d/obj/'
def obj(id):
    v,f=[],[]
    import os
    p=D+id+'.obj'; p=p if os.path.exists(p) else D+id+'nsn.obj'
    for l in open(p):
        if l.startswith('v '): v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('f '): f.append([int(x.split('/')[0])-1 for x in l.split()[1:4]])
    return np.array(v),np.array(f)
