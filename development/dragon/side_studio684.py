"""Side view of the two actual D attachments against the same oval test surface."""
import sys
import bpy as b
crown="--crown" in sys.argv
from mathutils import Vector as V
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out_dir=root/'build/Flux684'
b.ops.wm.open_mainfile(filepath=str(out_dir/'D-attachments.blend'),load_ui=False)
sc=b.context.scene
for obj in sc.objects:obj.hide_render=True
aim=V((3.4,3.,166.5)) if crown else V((7.2,1.43,159.52))
look=V((36.,34.,16.)) if crown else V((44,13.7,3.5))
step=V((-look.y,look.x,0)).normalized()*(11.5 if crown else 7.16)
source=root/'build/face6/surfaces/T_Fibre_M.tga'
atlas=b.data.images.load(str(source))
atlas.colorspace_settings.name='Non-Color'
atlas.alpha_mode='CHANNEL_PACKED'
for prev in [True,False]:
    if prev:
        with b.data.libraries.load(str(root/'build/Flux683/D-attachments.blend')) as (src,dst):
            dst.objects=['Hair','Points']
        o,ear=dst.objects
        for ob in dst.objects:sc.collection.objects.link(ob)
    else:o,ear=b.data.objects['Hair'],b.data.objects['Points']
    offset=(-step if prev else step)
    for ob in (o,ear):
        ob.hide_render=False
        ob.location+=offset
    b.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,location=V((0,-1,161.12))+offset)
    oval=b.context.object
    oval.scale=(6.86,7.24,9.17)
    b.ops.object.shade_smooth()
    m=b.data.materials.new('Test contour')
    m.diffuse_color=(.52,.264,.19,1)
    oval.data.materials.append(m)
    for m in ear.data.materials:
        bsdf=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        slot='NobleAuricle' if m.name.startswith('Auricle') else 'Porcelain'
        source=out_dir/'surfaces' if slot=='NobleAuricle' else root/'build/dragon/surfaces'
        nodes=m.node_tree.nodes
        link=m.node_tree.links.new
        bsdf.inputs['Roughness'].default_value=.54
        diffuse=nodes.new('ShaderNodeTexImage')
        diffuse.image=b.data.images.load(str(source/('T_'+slot+'_A.tga')))
        diffuse.image.colorspace_settings.name='sRGB'
        link(diffuse.outputs[0],bsdf.inputs['Base Color'])
        raw=nodes.new('ShaderNodeTexImage')
        raw.image=b.data.images.load(str(source/('T_'+slot+'_N.tga')))
        raw.image.colorspace_settings.name='Non-Color'
        raw.image.alpha_mode='CHANNEL_PACKED'
        split=nodes.new('ShaderNodeSeparateXYZ')
        link(raw.outputs[0],split.inputs[0])
        invert=nodes.new('ShaderNodeMath')
        invert.operation='SUBTRACT'
        invert.inputs[0].default_value=1.
        link(split.outputs['Y'],invert.inputs[1])
        rgb=nodes.new('ShaderNodeCombineXYZ')
        link(split.outputs['X'],rgb.inputs['X'])
        link(invert.outputs[0],rgb.inputs['Y'])
        link(split.outputs['Z'],rgb.inputs['Z'])
        normal=nodes.new('ShaderNodeNormalMap')
        normal.space='TANGENT'
        normal.uv_map=ear.data.uv_layers.active.name
        normal.inputs['Strength'].default_value=.78 if slot=='NobleAuricle' else .65
        link(rgb.outputs[0],normal.inputs['Color'])
        link(normal.outputs['Normal'],bsdf.inputs['Normal'])

    # Use the D strand preview atlas as a proxy for the game shader.
    mesh=o.data
    for face in mesh.polygons:
        if not mesh.materials[face.material_index].name.startswith(('DFringe','DLayer')):continue
        uv=mesh.uv_layers.active.data
        for j in face.loop_indices:
            a=uv[j].uv.x
            lo,hi,band=(.678,.792,2) if .675<a<.80 else (.426,.478,5) if a<.481 else (.483,.522,6) if a<.7 else (.818,.981,3)
            uv[j].uv.x=(band+.03+.94*min(1,max(0,(a-lo)/(hi-lo))))/8
    image=atlas
    for mat in o.data.materials:
        color=(.015,.010,.027,1)
        if not mat.node_tree:mat.use_nodes=True
        tree=mat.node_tree
        nodes=tree.nodes
        link=tree.links.new
        p=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        p.inputs['Base Color'].default_value=color
        p.inputs['Roughness'].default_value=.43
        if mat.name=='AntiqueGold':p.inputs['Metallic'].default_value=.86
        if not mat.name.startswith(('Ink','IrisSilk','DLayer','DFringe')):continue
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


sc.render.engine='CYCLES'
sc.cycles.samples=20
sc.cycles.max_bounces=4
sc.cycles.transparent_max_bounces=24
sc.cycles.use_denoising=True
sc.world=b.data.worlds.new('Lateral')
sc.world.color=(.34,.32,.31)
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
for pos,power,size,color in ([((3,8,199),14120,20,(1.,.94,.88))] if crown else [])+[((45,-26,181),27000,33,(1,.81,.67)),((40,23,165),21400,23,(.72,.84,1)),((20,5,139),8570,27,(1,.81,.73))]:
    b.ops.object.light_add(type='AREA',location=pos)
    l=b.context.object
    l.rotation_euler=(aim-l.location).to_track_quat('-Z','Y').to_euler()
    l.data.energy=power
    l.data.color=color
    l.data.size=size
b.ops.object.camera_add()
cam=sc.camera=b.context.object
cam.data.type='ORTHO'
cam.data.ortho_scale=46 if crown else 28.5
sc.render.resolution_x,sc.render.resolution_y=(1500,720) if crown else (1320,602)
cam.location=aim+look
cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=str(out_dir/('Topo-683-684.png' if crown else 'Lateral-683-684.png'))
b.ops.render.render(write_still=True)
