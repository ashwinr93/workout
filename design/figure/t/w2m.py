import sys; sys.path.insert(0,__import__('os').environ['FIG']+'/t')
from rig import *; from mathutils.kdtree import KDTree
o=bpy.data.objects['GEO-body_male_realistic']
def dn(o):
    for m in o.modifiers: m.levels=m.render_levels=3; m.show_viewport=True
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); m=o.evaluated_get(dg).to_mesh(); c=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',c); return c.reshape(-1,3)
a=dn(o); c=np.empty(NB*3,'f4'); o.data.vertices.foreach_get('co',c); me.vertices.foreach_set('co',c); me.update(); b=dn(man)
t=KDTree(len(a)); [t.insert(p,i) for i,p in enumerate(a)]; t.balance(); r=[t.find(p) for p in b]; i=np.array([x[1] for x in r]); print('LOG',len(a),len(b),'worst mm',max(x[2] for x in r)*1000,'median',np.median([x[2] for x in r])*1000,'distinct',len(set(i))); np.save(S+'data/w2m.npy',i)
