"""Render both finishes from the original mesh with Blender 4.5 and NumPy."""
import bpy, numpy as np, os
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'CAD/SmoothSanta.blend'))
scene=bpy.context.scene
obj=bpy.data.objects['SmoothSanta | 105 mm']
mesh=obj.data
xyz=np.empty(3*len(mesh.vertices),dtype='f')
mesh.vertices.foreach_get('co',xyz)
x,y,z=xyz.reshape(-1,3).T
a=np.arctan2(x,-y)
u=abs(a)*15
mat=mesh.materials[0]
nodes=mat.node_tree.nodes
links=mat.node_tree.links
shader=nodes.get('Principled BSDF')
attr=mesh.color_attributes.new(name='Enamel',type='FLOAT_COLOR',domain='POINT')
paint=nodes.new('ShaderNodeVertexColor')
paint.layer_name=attr.name
mix=nodes.new('ShaderNodeMixRGB')
mix.blend_type='MULTIPLY'
links.new(paint.outputs[0],mix.inputs[1])
links.new(nodes.get('Color Ramp').outputs[0],mix.inputs[2])
links.new(mix.outputs[0],shader.inputs[0])
bump=nodes.new('ShaderNodeBump')
links.new(nodes.get('Noise Texture').outputs[0],bump.inputs['Height'])
links.new(bump.outputs[0],shader.inputs['Normal'])
bump.inputs['Distance'].default_value=.12
cam=scene.camera
cam.location=(73,-220,79)
cam.rotation_euler=(Vector((0,0,52))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=122
scene.render.resolution_x=1080
scene.render.resolution_y=1560
scene.render.resolution_percentage=int(os.getenv('SIZE',100))
scene.cycles.samples=20 if scene.render.resolution_percentage==100 else 5
scene.view_settings.view_transform='Khronos PBR Neutral'
scene.view_settings.look='None'
scene.view_settings.exposure=-.42
bpy.context.preferences.filepaths.save_version=0
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D': area.spaces.active.shading.color_type='VERTEX'
for name in ['Color','Painted']:
    wood=name=='Painted'
    mat.name=name
    mix.inputs[0].default_value=.55 if wood else 0
    shader.inputs['Roughness'].default_value=.53 if wood else .37
    bump.inputs['Strength'].default_value=.48 if wood else 0
    red,white,boot,glove,nose,base=('ac2021','fff6d8','361e19','145449','ff9366','b47743') if wood else ('cf1529','fff9ef','291e28','801228','ffae86','553232')
    colors=np.empty((len(x),4),dtype='f')
    def fill(where,c):
        colors[where]=[*(np.array(list(bytes.fromhex(c)))/255)**2.2,1]
    fill(slice(None),red)
    h=z-70+1.6*np.cos(a)
    s=u-22-.24*(z-42)
    t=z-36+.34*s
    fill(z<22,white)
    fill(z<14.5,boot)
    fill(z<5,base)
    fill(((u-17.5)/5.8)**2+((z-31)/6.1)**2<1,glove)
    cuff=(abs(s/7.1)**2.8+abs(t/3.2)**2.8<1)
    fill(cuff,white)
    fill((z>=np.minimum(28+.073*u*u,55-1.6*np.cos(a)))&(h<5.9),white)
    fill(z>=95.5,white)
    if wood:
        gold='ffca62'
        fill((abs(z-2.8)<.55)|(abs(z-21.7)<.52)|(abs(h-6)<.54)|(abs(h+5.7)<.42),gold)
        fill(cuff&(abs(t-1.5)<.44),gold)
        # Repeated eight-point folk stars and diamonds around the cap
        dx=((a-.14+np.pi/8)%(np.pi/4)-np.pi/8)*13
        dy=h-12.1
        radius=np.hypot(dx,dy)
        spokes=np.cos(8*np.arctan2(dy,dx))
        fill(radius<2.58+1.03*spokes,'fff4cd')
        fill((radius<.93)|(abs(abs(dx)-5.1)+abs(dy)<1.17),gold)
        fill((abs(h-16.7)<.37)|(abs(h-7.6)<.36),gold)
        fill((abs(z-18)+abs(((a+.14)%(np.pi/10)-np.pi/20)*18)<1.3),red)
    fill((u/6.1)**2+((z-60)/4.85)**2<1,nose)
    attr.data.foreach_set('color',colors.ravel())
    mesh.update()
    scene.render.filepath='//../IMG/'+name+'.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'CAD'/('SmoothSanta-'+name+'.blend')),compress=True,relative_remap=False)
    bpy.ops.render.render(write_still=True)
