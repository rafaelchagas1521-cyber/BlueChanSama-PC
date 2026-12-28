"""Inspect current skin studies or render the V6.3 Blender accessory."""
from pathlib import Path
from math import sin,cos,radians
import bpy as b
from mathutils import Vector as V

root=Path(__file__).resolve().parents[1]
work=root/'build/face6'
maps=work/'surfaces'
b.ops.wm.open_mainfile(filepath=str(work/'D-attachments.blend'))
if 'Cheek' not in b.context.scene.objects:
    # V6.4 has no accessory to render. Check the new skin studies in place.
    def verify_studies():
        for view in ('frente','angulo','perfil','leve','sorriso','sorriso-angulo','batom'):
            path=work/('study-'+view+'.bmp')
            img=b.data.images.load(str(path),check_existing=False)
            assert tuple(img.size)==(480,480),path
            b.data.images.remove(img)
        print('Seven native skin studies PASS',root/'models/rosto.html')
    verify_studies()
else:
    sc=b.context.scene
    for obj in sc.objects:
        obj.hide_render=obj.name!='Cheek'

    # Show only one side, even at the profile angle where the two cheeks
    # would otherwise overlap without a head between them.
    import bmesh
    mesh=b.data.objects['Cheek'].data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.x<0],context='VERTS')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    material=mesh.materials[0]
    assert material.name=='CheekScale'
    material.use_nodes=True
    nt=material.node_tree
    bs=nt.nodes['Principled BSDF']
    def texture(key):
        node=nt.nodes.new('ShaderNodeTexImage')
        node.image=b.data.images.load(str(maps/('T_CheekScale_'+key+'.tga')))
        if key!='A':node.image.colorspace_settings.name='Non-Color'
        return node.outputs[0]

    nt.links.new(texture('A'),bs.inputs['Base Color'])
    channels=nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(texture('M'),channels.inputs[0])
    nt.links.new(channels.outputs[1],bs.inputs['Roughness'])
    nt.links.new(channels.outputs[2],bs.inputs['Metallic'])
    # Convert the direct-X tangent normal to Blender's green channel convention.
    flip=nt.nodes.new('ShaderNodeVectorMath')
    flip.operation='MULTIPLY_ADD'
    flip.inputs[1].default_value=(1,-1,1)
    flip.inputs[2].default_value=(0,1,0)
    nt.links.new(texture('N'),flip.inputs[0])
    normal=nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(flip.outputs[0],normal.inputs['Color'])
    nt.links.new(normal.outputs[0],bs.inputs['Normal'])

    sc.world.color=(.115,.14,.23)
    center=V((4.31,-7.81,156.63))
    for loc,power,col,size in [((2,-15,162),405,(1,.85,.74),5.3),
                                ((12,-11,161),290,(.60,.79,1),3.6),
                                ((11,-5,156),110,(.68,.58,1),4)]:
        b.ops.object.light_add(type='AREA',location=loc)
        ob=b.context.object
        ob.data.energy=power
        ob.data.color=col
        ob.data.size=size
        ob.rotation_euler=(center-ob.location).to_track_quat('-Z','Y').to_euler()
    b.ops.object.camera_add()
    cam=sc.camera=b.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=4.63
    sc.render.resolution_x=560
    sc.render.resolution_y=640
    sc.cycles.samples=16
    for name,degrees in [('angulo',42),('frente',0),('perfil',86)]:
        a=radians(degrees)
        cam.location=center+V((sin(a),-cos(a),0))*45
        cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str(work/('scale-'+name+'.png'))
        b.ops.render.render(write_still=True)
