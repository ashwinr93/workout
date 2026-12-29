# the studio: his surface at full detail, lights, camera, weights, Cycles
import sys, warnings, math; warnings.filterwarnings('ignore'); sys.path.insert(0,__import__('os').environ['FIG']+'/t')
from rig import *
level(3); set_base(RESTB); 
bpy.context.evaluated_depsgraph_get()
sc=bpy.data.scenes.new('T'); bpy.context.window.scene=sc; sc.collection.objects.link(man); man.hide_render=True
for m in man.modifiers: m.levels=m.render_levels=3
E3=None
def nbr3(X):
    o=np.zeros_like(X); np.add.at(o,E3[:,0],X[E3[:,1]]); np.add.at(o,E3[:,1],X[E3[:,0]]); return o/D3[:,None]
def build(name='BODY'):
    global E3,D3
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); m=bpy.data.meshes.new_from_object(man.evaluated_get(dg)); m.transform(man.matrix_world); m.name=name; o=bpy.data.objects.new(name,m); sc.collection.objects.link(o)
    if E3 is None:
        E3=np.empty(len(m.edges)*2,'i4'); m.edges.foreach_get('vertices',E3); E3=E3.reshape(-1,2); D3=np.bincount(E3.ravel(),minlength=len(m.vertices))
    m.shade_smooth(); return o
def attr(o,n,v): a=o.data.attributes.new(n,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(v,'f4'))
def mat_principled(n,col,rough=.5,metal=0,spec=.5):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec; return m
def hexc(h): h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
def vec(o): return Vector(theirs(np.array(o,float)[None])[0])
def area(loc,at,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.size=size/100; l.energy=e; l.color=col; o=bpy.data.objects.new('a',l); o.location=vec(loc); sc.collection.objects.link(o); o.rotation_euler=(vec(at)-o.location).to_track_quat('-Z','Y').to_euler(); return o
def dumbbell(c,ax,r=5.6,L=27,grip=1.5,mat=None,m2=None,up=(0,1,0),h=6.4):   # centre, axis, ours, cm. Six-sided heads with a pale handle and end cap, so an end seen square on is still a dumbbell and not a ball
    ax=unit(np.array(ax,float)); c=np.array(c,float); obs=[]
    def cyl(a,b,rad,m,bev=.0,n=72):
        A,B=vec(a),vec(b); bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=rad/K,depth=(B-A).length,location=(A+B)/2); o=bpy.context.object; q_=(B-A).to_track_quat('Z','Y'); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q_
        if n==6:      # a flat side faces up
            f=np.array(up,float); f=unit(f-(f@ax)*ax); d=q_.inverted()@(vec(f)-vec((0,0,0))); t=math.atan2(d.y,d.x); o.rotation_quaternion=q_@__import__('mathutils').Quaternion((0,0,1),t+math.pi/6-math.pi/2)
        o.data.materials.append(m)
        if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev/K; q.segments=4
        for p in o.data.polygons: p.use_smooth=n>6 and len(p.vertices)==4
        obs.append(o)
    cyl(c-ax*(L/2-h+.5),c+ax*(L/2-h+.5),grip,m2)
    for s in(-1,1): cyl(c+s*ax*(L/2-h),c+s*ax*(L/2),r*1.06,mat,.8,6); cyl(c+s*ax*(L/2-.1),c+s*ax*(L/2+.12),r*.5,m2); cyl(c+s*ax*(L/2-h-.9),c+s*ax*(L/2-h+.1),r*.5,m2)
    return obs
def studio(bg='#e9edf0',floor=-81.9,world=.75,size=(1130,1040),samples=48):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes['Background']; n.inputs[0].default_value=(*hexc(bg),1); n.inputs[1].default_value=world
    # a seamless backdrop
    pts=[(300,-0),(-160,0)]+[(-160-90*math.sin(a),90-90*math.cos(a)) for a in np.linspace(.1,math.pi/2,14)]+[(-250,500)]
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices: d.use=d.type=='METAL'
    sc.render.engine='CYCLES'; sc.cycles.device='GPU'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.denoising_use_gpu=True; sc.cycles.use_adaptive_sampling=True; sc.render.resolution_x,sc.render.resolution_y=size; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    bpy.ops.mesh.primitive_plane_add(size=60,location=vec((0,floor,0))); f=bpy.context.object; m=mat_principled('floor',hexc(bg),.9,0,.1); f.data.materials.append(m); f.is_shadow_catcher=True
    sc.render.film_transparent=True; return f
CAM=None
def camera(at,yaw,pitch,dist,lens=85,shift=(0,0)):   # yaw 0 looks from his front, +90 from his right
    global CAM
    if CAM is None: c=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',c); sc.collection.objects.link(CAM); sc.camera=CAM
    a,b=np.radians(yaw),np.radians(pitch); p=np.array(at,float)+dist*np.array([np.cos(a)*np.cos(b),np.sin(b),np.sin(a)*np.cos(b)]); CAM.location=vec(p); CAM.rotation_euler=(vec(at)-CAM.location).to_track_quat('-Z','Y').to_euler(); CAM.data.lens=lens; CAM.data.shift_x,CAM.data.shift_y=shift
def shot(path): sc.render.filepath=path; bpy.ops.render.render(write_still=True,scene='T'); print('SHOT',path)
