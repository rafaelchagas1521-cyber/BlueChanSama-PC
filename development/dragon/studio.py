"""Preview D on the local rig with the texture maps assigned in Unreal."""
import bpy as b
from pathlib import Path
from mathutils import Vector
from math import sin,cos,radians
out=Path(__file__).resolve().parents[1]/'build/dragon'
b.ops.wm.open_mainfile(filepath=str(out/'D-rig.blend'))
scene=b.context.scene
scene.frame_set(2)
b.context.preferences.filepaths.save_version=0
for m in b.data.materials:
    tree=m.node_tree
    if not tree or m.name in ('Glacier','Iridescence'):continue
    p=tree.nodes.get('Principled BSDF')
    if not p:continue
    link=tree.links.new
    for channel,y in [('A',170),('N',-320),('M',-780)]:
        if channel=='A' and m.name in ('Magenta','Portrait','Veil'):continue
        path=out/'surfaces'/('T_'+m.name+'_'+channel+'.tga')
        if not path.is_file():continue
        node=tree.nodes.new('ShaderNodeTexImage')
        node.location=(-1120,y)
        node.image=b.data.images.load(str(path),check_existing=True)
        if channel!='A':node.image.colorspace_settings.name='Non-Color'
        node.image.pack()
        if channel=='A':
            link(node.outputs[0],p.inputs['Base Color'])
            if m.name=='Prism':link(node.outputs[0],p.inputs['Emission Color'])
        elif channel=='N':
            normal=tree.nodes.new('ShaderNodeNormalMap')
            normal.location=(-360,y)
            normal.inputs['Strength'].default_value=.74
            link(node.outputs[0],normal.inputs[1])
            link(normal.outputs[0],p.inputs['Normal'])
        elif channel=='M':
            split=tree.nodes.new('ShaderNodeSeparateXYZ')
            split.location=(-370,y)
            link(node.outputs[0],split.inputs[0])
            link(split.outputs[1],p.inputs['Roughness'])
            link(split.outputs[2],p.inputs['Metallic'])
# A low warm fill and a soft blue rim show the dark embroidery in the studio.
scene.world.color=(.093,.105,.16)
for l in scene.objects:
    if l.type=='LIGHT':
        l.data.energy*=.8 if l.location.y>0 else .83
scene.cycles.samples=20
cam=scene.camera
def render(name,azimuth,z,width,height,scale,tilt,x=0):
    cam.location=(x+480*sin(azimuth),-480*cos(azimuth),z+tilt)
    target=Vector((x,0,z))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    scene.render.resolution_x,scene.render.resolution_y=width,height
    scene.render.filepath=str(out/(name+'.png'))
    b.ops.render.render(write_still=True)
# Frame 2 already rotates the head by six degrees. Keep the comparison
# cameras aligned to the face rather than the sternum.
render('studio-face',radians(-6),161.0,960,1080,45,5)
render('studio-angle',radians(36),160.7,960,1080,44.9,4)
render('studio-profile',radians(84),160.7,960,1080,44.9,4)
render('studio-dress',.145,113,920,1120,99,11)
render('studio-sleeve',.42,112.5,768,1152,64,5,24)
render('studio',.125,91,1024,1536,194,8)
scene.render.filepath='//D-studio.png'
b.ops.wm.save_as_mainfile(filepath=str(out/'D-studio.blend'))
