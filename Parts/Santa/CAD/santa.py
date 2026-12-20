"""Generate Santa with Blender 4.5 bpy, numpy and scipy. Dimensions in mm."""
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
r=profile((0,20),(1,21),(3,21),(4.5,19.5),(5.5,16),(8,15),(14,14),
 (16,18.6),(18,19.3),(20.5,18.1),(22,18.4),(27,18),(32,17),(39,16.6),
 (47,15),(52,13),(56,12),(62,14),(70,15.2),(75,15),(77,17),(79,17.5),
 (82,16.4),(83,15),(86,14.4),(92,12),(94,10),(95,7),(96,5),(100,6.3),(103,5.4),(105,2.4))
r-=.7*g((z-3.6)/.45)
# boots and trim
r+=4.4*oval(u-8,z-9,7.6,4.6,2.5)-1.4*g(u/1.1)*band(z,5,15)
r+=.85*g((z-6.7)/.55)*step(16-u)
r+=.38*np.cos(26*a)*band(z,15,21)-.8*g((z-21)/.65)
r+=.55*np.cos(12*a)*band(z,21,28)*step(u-4)
r+=.8*step(1.7-u)*band(z,21,45)
# belt, framed buckle
r+=1.05*band(z,27,33)-.45*(g((z-27)/.45)+g((z-33)/.45))
d=((u/5)**6+((z-30)/3.7)**6)**(1/6)
r+=1.8*g((d-1)/.2)+.9*g((z-30)/.65)*step(3-u)
for h in [24,36]: r+=1.45*oval(u,z-h,1.4,1.45)
# sleeves and mittens
v=u-21-.27*(z-42)
r+=4.1*oval(v,z-42,7.8,14,2.3)
t=z-37+.35*(u-20)
r+=1.65*band(t,-2,2)*step(6.6-abs(v))-.65*g((t+2.3)/.55)*step(6-abs(v))
r+=3.35*oval(u-17,z-32,5.3,5.8)+1.85*oval(u-13,z-34,2,2.9)
# side hair and beard
r+=band(z,54,76,1.5)*step(u-13)*(1.2+.65*np.cos(18*a+.5*np.sin(z*.7)))
edge=38+.067*u*u
mask=step(z-edge,1.3)*step(65+.36*u-z,.9)*step(19-u,1.2)
base=r.copy()
r+=mask*(3.25+.64*np.cos(1.62*u+.85*np.sin(.39*z+.28*u))+.38*np.cos(.85*u+.27*z))
r+=1.35*oval(u,z-51,5,13)
# cheeks, smile, moustache, eyes and brows
r=np.maximum(r,base+2.25*oval(u-9,z-66,5.2,4.4))
r-=2.2*oval(u,z-59-.11*u*u,3.6,1.42)
r+=.9*oval(u,z-57.5,3.1,1.2)
r=np.maximum(r,base+6.6*oval(u-5.8,z-63+.42*(u-5)-.085*(u-6)**2,6.6,3.45))
r=np.maximum(r,base+8*oval(u,z-66.7,4.6,4.15))
r-=.65*oval(u-6,z-70.6,3.4,2.55)
r+=2.3*oval(u-6,z-70.6,1.65,1.85)
r+=1.85*oval(u-6.6,z-74+.12*(u-6)**2,4.25,1.22)
# fur brim and leaning cap with integrated pom
r+=band(z,76,82)*(.43*np.cos(23*a+.26*(z-79))+.15*np.cos(46*a))
r-=.75*g((z-82.8)/.55)
r+=band(z,83,98,1.5)*(.55*np.cos(9*a+.2*z)+.35*np.cos(5*a-.33*z))
r+=np.sin(a)*band(z,87,94,2)*2.65
r+=.28*np.cos(11*a)*band(z,96,104)
r=gaussian_filter(r,(2.25,1.24),mode=('nearest','wrap'))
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
mesh=bpy.data.meshes.new('Santa')
mesh.from_pydata(verts.tolist(),[],faces)
mesh.update()
obj=bpy.data.objects.new('Santa | 105 mm',mesh)
scene.collection.objects.link(obj)
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
bpy.ops.object.shade_smooth()
for f in mesh.polygons[-2*N:]: f.use_smooth=False
# X along stock, face toward +Z
bpy.ops.wm.stl_export(filepath=str(root/'STL/Santa-X.stl'),forward_axis='NEGATIVE_Z',up_axis='X',export_selected_objects=True)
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
scene.cycles.samples=24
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
    if angle==0: bpy.ops.wm.save_as_mainfile(filepath=str(root/'CAD/Santa.blend'),compress=True,relative_remap=False)
    bpy.ops.render.render(write_still=True)
