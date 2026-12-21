"""Isolated studio check of the authored hair, with alpha and fibre IDs."""
import bpy as b
import sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out=Path(__file__).resolve().parents[1]/'build/face6'
a2='--a2' in sys.argv
addon=a2 or '--noble' in sys.argv
target=out.parent/('A268' if a2 else 'Noble67') if addon else out
b.ops.wm.open_mainfile(filepath=str(target/'D-attachments.blend'))
sc=b.context.scene
o=b.data.objects['Hair']
for obj in sc.objects:obj.hide_render=obj!=o
g=b.context.evaluated_depsgraph_get()
hair=BVHTree.FromObject(o,g)
assert not hair.overlap(BVHTree.FromObject(b.data.objects["Points"],g))
for s in (-1,1):
    for x in (1.81,2.1,2.65,3.18,3.45,3.87,4.12):
        for z in (158.97,159.24,159.63):
            assert hair.ray_cast((s*x,-8.12,z),(0,-1,0))[0] is None,(s,x,z)
sc.render.engine='CYCLES'
sc.cycles.samples=8 if addon else 16
sc.cycles.max_bounces=2
sc.cycles.transparent_max_bounces=16
sc.cycles.use_denoising=True
sc.world=b.data.worlds.new('Fibre studio')
sc.world.color=(.105,.107,.146)
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
image=b.data.images.load(str(out/'surfaces/T_Fibre_M.tga'))
image.colorspace_settings.name='Non-Color'
image.alpha_mode='CHANNEL_PACKED'
image.pack()
for mat in o.data.materials:
    color=tuple(mat.diffuse_color)
    if not mat.node_tree:mat.use_nodes=True
    tree=mat.node_tree
    nodes=tree.nodes
    link=tree.links.new
    p=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=color
    p.inputs['Roughness'].default_value=.43
    if mat.name=='AntiqueGold':p.inputs['Metallic'].default_value=.86
    if mat.name not in ('Ink','IrisSilk'):continue
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=image
    split=nodes.new('ShaderNodeSeparateXYZ')
    link(tex.outputs[0],split.inputs[0])
    link(split.outputs[0],p.inputs['Alpha'])
    ramp=nodes.new('ShaderNodeValToRGB')
    for k,scale in enumerate((.21,2.16)):
        ramp.color_ramp.elements[k].color=tuple(scale*v for v in color[:3])+(1,)
    link(split.outputs[2],ramp.inputs[0])
    link(ramp.outputs[0],p.inputs['Base Color'])
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.017
    bump.inputs['Strength'].default_value=.6
    link(split.outputs[1],bump.inputs['Height'])
    link(bump.outputs[0],p.inputs['Normal'])
    tangent=nodes.new('ShaderNodeTangent')
    tangent.direction_type='UV_MAP'
    link(tangent.outputs[0],p.inputs['Tangent'])
    p.inputs['Anisotropic'].default_value=.54
def aim(obj,pos,z):
    obj.location=pos
    obj.rotation_euler=(Vector((0,0,z))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
for loc,power,c,size in [((-24,-36,191),18700,(1,.83,.83),21),((25,-9,170),10290,(.5,.67,1),16),((-16,20,173),17800,(.94,.6,1),12)]:
    b.ops.object.light_add(type='AREA')
    light=b.context.object
    aim(light,loc,159)
    light.data.energy=power
    light.data.color=c
    light.data.size=size
b.ops.object.camera_add()
cam=sc.camera=b.context.object
cam.data.type='ORTHO'
if addon:
    import numpy as np
    from mathutils.kdtree import KDTree
    neutral=np.load(target/'pose-0.npy')
    tree=KDTree(len(neutral))
    for i,p in enumerate(neutral):tree.insert(p,i)
    tree.balance()
    lookup=[tree.find(v.co) for v in o.data.vertices]
    assert max(d for _,_,d in lookup)<.01
    source=np.array([i for _,i,_ in lookup])
    for loc,power,tint,size in [((-45,63,146),75000,(.75,.82,1),48),
                                ((42,36,90),48000,(.91,.65,1),39),
                                ((-46,-13,116),45000,(.86,.57,.43),24)]:
        b.ops.object.light_add(type='AREA')
        light=b.context.object
        aim(light,loc,117)
        light.data.energy=power
        light.data.color=tint
        light.data.size=size
    aim(cam,(0,195,120),119)
    cam.data.ortho_scale=129
    sc.render.resolution_x,sc.render.resolution_y=500,630
    if '--sequence' in sys.argv:
        sc.cycles.samples=6
        for frame in range(60):
            seq=target/'sequence'
            coords=np.load(seq/f'{frame:03}.npy')[source].reshape(-1)
            o.data.vertices.foreach_set('co',coords)
            o.data.update()
            sc.render.filepath=str(seq/f'{frame:03}.png')
            b.ops.render.render(write_still=True)
    for k in ('0','-1.5','1.5'):
        coords=np.load(target/('pose-'+k+'.npy'))[source].reshape(-1)
        o.data.vertices.foreach_set('co',coords)
        o.data.update()
        sc.render.filepath=str(target/('studio-'+k+'.png'))
        b.ops.render.render(write_still=True)
else:
    for key,loc,z,width in [('franja',(0,-93,165),159,34),('tranca',(82,-42,178),161,32),('comprimento',(41,87,139),122,118)]:
        aim(cam,loc,z)
        cam.data.ortho_scale=width
        sc.render.resolution_x,sc.render.resolution_y=(768,768) if width<50 else (640,920)
        sc.render.filepath=str(out/('studio-'+key+'.png'))
        b.ops.render.render(write_still=True)
