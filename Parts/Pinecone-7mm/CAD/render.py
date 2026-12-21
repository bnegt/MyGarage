"""Blender 4.5 product visualization. Export Pinecone7.obj in mm from SolidCraft first."""
import bpy as b, os
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=int(os.getenv('SAMPLES',24))
s.cycles.use_denoising=True
s.render.resolution_x=1440
s.render.resolution_y=1560
s.render.resolution_percentage=int(os.getenv('SIZE',100))
s.view_settings.look='AgX - Medium High Contrast'
s.world=b.data.worlds.new('Studio')
s.world.color=(.075,.083,.1)
def material(name,color):
    m=b.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    return m
wood=material('Birch',(.7,.44,.2))
n=wood.node_tree.nodes
link=wood.node_tree.links.new
p=n.get('Principled BSDF')
noise=n.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=1
noise.inputs['Detail'].default_value=3
vec=n.new('ShaderNodeVectorMath')
vec.operation='MULTIPLY'
vec.inputs[1].default_value=(.28,.45,.048)
link(n.new('ShaderNodeTexCoord').outputs['Object'],vec.inputs[0])
link(vec.outputs[0],noise.inputs[0])
r=n.new('ShaderNodeValToRGB')
r.color_ramp.elements[0].color=(.42,.206,.083,1)
r.color_ramp.elements[1].color=(.96,.79,.51,1)
link(noise.outputs[0],r.inputs[0])
link(r.outputs[0],p.inputs['Base Color'])
trans=n.new('ShaderNodeBsdfTranslucent')
link(r.outputs[0],trans.inputs[0])
mix=n.new('ShaderNodeMixShader')
mix.inputs[0].default_value=.06
link(p.outputs[0],mix.inputs[1])
link(trans.outputs[0],mix.inputs[2])
link(mix.outputs[0],n.get('Material Output').inputs[0])
b.ops.wm.obj_import(filepath=str(root/'CAD/Pinecone7.obj'),forward_axis='Y',up_axis='Z')
assert len(s.objects)==66
for o in list(s.objects):
    o.scale=(.001,)*3
    o.data.materials.clear()
    o.data.materials.append(wood)
    m=o.modifiers.new('Soft edge','BEVEL')
    m.width=.18
    m.segments=3
    m.harden_normals=True
black=material('Graphite',(.012,.014,.017))
brass=material('Brass',(.5,.26,.073))
brass.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.78
for radius,z,h,mat in [(.023,.0065,.006,black),(.016,.019,.021,brass),(.007,.033,.008,black),(.0027,.24,.42,black)]:
    b.ops.mesh.primitive_cylinder_add(vertices=64,radius=radius,depth=h,location=(0,0,z))
    o=b.context.object
    o.data.materials.append(mat)
    o.modifiers.new('Round','BEVEL').width=.0005
b.ops.mesh.primitive_plane_add(size=5,location=(0,.48,0),rotation=(1.570796,0,0))
b.context.object.data.materials.append(material('Backdrop',(.042,.096,.114)))
def aim(o): o.rotation_euler=(Vector((0,0,-.13))-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,color in [((0,0,-.135),8,.036,(1,.42,.108)),((-.32,-.32,.37),5,.35,(1,.87,.72)),((.38,.16,.17),7,.28,(.82,.9,1)),((.18,-.4,-.17),1,.38,(.85,.94,1))]:
    b.ops.object.light_add(type='AREA' if pos[0] else 'POINT',location=pos)
    o=b.context.object
    o.data.energy=power
    o.data.color=color
    if pos[0]: o.data.size=size; aim(o)
    else: o.data.shadow_soft_size=size
b.ops.object.camera_add(location=(.232,-1.03,.015))
cam=s.camera=b.context.object
cam.data.lens=70
cam.data.clip_start=.01
aim(cam)
s.render.filepath=str(root/'IMG/Birch.png')
s.render.filepath='//../IMG/Birch.png'
b.ops.wm.save_as_mainfile(filepath=str(root/'CAD/Pinecone7.blend'),compress=True,relative_remap=False)
b.ops.render.render(write_still=True)
