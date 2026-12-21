"""Generate SantaR4 with Blender 4.5 bpy, numpy and scipy. Dimensions in mm."""
import bpy, numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
from pathlib import Path
root=Path(__file__).resolve().parents[1]
N=400
z=np.linspace(0,105,701)[:,None]
a=np.linspace(-np.pi,np.pi,N,endpoint=False)[None,:]
u=abs(a)*15
def g(x): return np.exp(-x*x)
def step(x,w=.55): return .5+.5*np.tanh(x/w)
def band(x,lo,hi,w=.55): return step(x-lo,w)*step(hi-x,w)
def oval(x,y,w,h,p=2):
    d=(abs(x)/w)**p+(abs(y)/h)**p
    return np.sqrt(np.maximum(0,1-d))
def profile(*pairs): return PchipInterpolator(*zip(*pairs))(z)+a*0
# Turned base, short boots, rounded coat hem, shoulders and head
r=profile((0,20),(2,21),(4,20),(7,15.6),(11,15),(14,16.3),
 (17,19.4),(19,19.7),(22,18.3),(25,18.7),(32,18.2),(42,16.4),
 (49,15),(54,13.7),(60,14.4),(66,14.5),(70,14.4),(76,15),
 (83,13.1),(90,10.1),(95,6),(96,5.8),(100,7.1),(103,6),(105,2.7))
r+=6.1*oval(u-9,z-9.8,7.8,5.5,2.4)
# Sleeves, wide cuffs and one-piece mittens
s=u-22-.24*(z-42)
r+=3.75*oval(s,z-42,7.8,13.5)
r+=1.58*oval(s,z-36+.34*s,7.6,3.8,2.5)
r+=3.8*oval(u-17.5,z-31,6.4,7.2)
# A single beard with five sweeping locks and a rounded tip
edge=28+.073*u*u
beard=step(z-edge,1.8)*step(63-z,1.5)*step(21-u,1.8)
r+=beard*(3.25+1.24*np.cos(.53*u+.7*np.sin(.29*z)*np.tanh(u/4)))
r+=1.15*oval(u,z-49,7,17)
# The rolled brim dips toward the nose. No eye or mouth recesses.
h=z-70+1.6*np.cos(a)
r+=5.5*oval(0,h,1,6.1)
r+=np.sin(a)*band(z,75,95,4)*2.65
r=np.maximum(r,23.9*oval(u,z-59,11.3,8.7))
# Blend tool-scale transitions in both axial and angular directions.
r=gaussian_filter(r,(6.2,3.6),mode=('nearest','wrap'))
r*=21/r.max()
# Close narrow valleys with a 4.65 mm rolling sphere, leaving
# margin for final blending and the 4 mm tool radius.
import ctypes as ct, subprocess, tempfile
with tempfile.TemporaryDirectory() as tmp:
    so=tmp+'/rolling.so'
    subprocess.run(['g++','-O3','-fopenmp','-fPIC','-shared',str(root/'CAD/rolling.cpp'),'-o',so],check=True)
    roll=ct.CDLL(so).roll
    array=np.ctypeslib.ndpointer(dtype=np.float64,ndim=2,flags='C_CONTIGUOUS')
    roll.restype=None
    roll.argtypes=[array,array,ct.c_int,ct.c_int,ct.c_double,ct.c_double,ct.c_int]
    # Extend the tool-center search past the free end of the hat.
    r=np.vstack([r,np.ones((34,N))])
    for sign in [1,-1]:
        out=np.empty_like(r)
        roll(r,out,*r.shape,0.15,4.65,sign)
        r=out
r=r[:-34]
# Continue the tip tangent through the smoothing window to avoid a lip.
r=np.vstack([r,r[-1]+np.arange(1,16)[:,None]*(r[-1]-r[-2])])
r=gaussian_filter(r,(2.8,1.8),mode=('nearest','wrap'))[:-15]
r*=21/r.max()
verts=np.stack([r*np.sin(a),-r*np.cos(a),z+0*a],axis=-1).reshape(-1,3)
i=np.arange(len(verts)-N)
j=i+1-(i%N==N-1)*N
faces=np.stack([i,j,j+N,i+N],axis=1).tolist()
end=len(verts)
verts=np.vstack([verts,[0,0,0],[0,0,105]])
for k in range(N):
    nxt=(k+1)%N
    faces.extend([[end,nxt,k],[end+1,end-N+k,end-N+nxt]])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=.001
scene.unit_settings.length_unit='MILLIMETERS'
mesh=bpy.data.meshes.new('SantaR4')
mesh.from_pydata(verts.tolist(),[],faces)
mesh.update()
obj=bpy.data.objects.new('SantaR4 | 105 mm',mesh)
scene.collection.objects.link(obj)
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
bpy.ops.object.shade_smooth()
for f in mesh.polygons[-2*N:]: f.use_smooth=False
# X along stock, face toward +Z
bpy.ops.wm.stl_export(filepath=str(root/'STL/SantaR4-X.stl'),forward_axis='NEGATIVE_Z',up_axis='X',export_selected_objects=True)
from mathutils import Vector
import os
mat=bpy.data.materials.new('Honey maple')
mat.diffuse_color=(.76,.46,.21,1)
mat.use_nodes=True
nodes=mat.node_tree.nodes
links=mat.node_tree.links
shader=nodes.get('Principled BSDF')
shader.inputs['Roughness'].default_value=.55
tex=nodes.new('ShaderNodeTexCoord')
scale=nodes.new('ShaderNodeVectorMath')
scale.operation='MULTIPLY'
scale.inputs[1].default_value=(26,26,2)
noise=nodes.new('ShaderNodeTexNoise')
noise.inputs['Detail'].default_value=2
ramp=nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color=(.42,.185,.067,1)
ramp.color_ramp.elements[1].color=(.91,.56,.27,1)
links.new(tex.outputs['Generated'],scale.inputs[0])
links.new(scale.outputs[0],noise.inputs[0])
links.new(noise.outputs[0],ramp.inputs[0])
links.new(ramp.outputs[0],shader.inputs[0])
mesh.materials.append(mat)
scene.world=bpy.data.worlds.new('Studio')
scene.world.color=(.24,.27,.32)
scene.render.engine='CYCLES'
scene.cycles.samples=22 if int(os.getenv("SIZE",100))==100 else 5
scene.cycles.use_denoising=True
scene.render.resolution_x=800
scene.render.resolution_y=1400
scene.render.resolution_percentage=int(os.getenv('SIZE',100))
scene.view_settings.look='AgX - Medium High Contrast'
def aim(o): o.rotation_euler=(Vector((0,0,52))-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size in [((-70,-80,150),215000,70),((75,-60,75),49000,70),((40,60,130),230000,60)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    l=bpy.context.object
    l.data.energy=power
    l.data.size=size
    aim(l)
bpy.ops.object.camera_add()
cam=scene.camera=bpy.context.object
cam.data.clip_end=5000
cam.data.type='ORTHO'
cam.data.ortho_scale=119
bpy.ops.mesh.primitive_plane_add(size=40000,location=(0,0,-.02))
floor=bpy.context.object
floor.data.materials.append(bpy.data.materials.new('Slate'))
floor.data.materials[0].diffuse_color=(.027,.058,.068,1)
for item in scene.objects:
    item.select_set(item==obj)
    if item!=obj: item.hide_set(True)
bpy.context.view_layer.objects.active=obj
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        view=area.spaces.active
        view.region_3d.view_distance=180
        view.region_3d.view_location=(0,0,52)
        view.region_3d.view_rotation=Vector((.35,-1,.16)).to_track_quat('Z','Y')
        view.overlay.show_overlays=False
        view.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
for name,angle in [('Front',0),('Quarter',43),('Back',155)]:
    cam.location=(220*np.sin(np.radians(angle)),-220*np.cos(np.radians(angle)),78)
    aim(cam)
    scene.render.filepath='//../IMG/'+name+'.png'
    if angle==0: bpy.ops.wm.save_as_mainfile(filepath=str(root/'CAD/SantaR4.blend'),compress=True,relative_remap=False)
    bpy.ops.render.render(write_still=True)
