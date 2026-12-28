"""Render D's outfit comparisons in Blender. Run in the project root.
Only render copies of the two local meshes. The scenes on disk stay unchanged.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'dragon'))
from geometry import *
work=root/'build/Outfit690'
spec=json.loads((root/'build/Outfit683/exports.json').read_text())
b.ops.wm.open_mainfile(filepath=str(work/'D-attachments.blend'))
sc=b.context.scene
for ob in list(sc.objects):
    ob.hide_render=ob.name not in spec['outfit']
latest=[b.data.objects[n] for n in spec['outfit']]
with b.data.libraries.load(str(root/'build/Outfit689/D-attachments.blend'),link=False) as (src,dst):
    dst.objects=list(spec['outfit'])
prior=list(dst.objects)
for ob in prior:
    sc.collection.objects.link(ob)
    ob.hide_render=False
# Orthographic views with matching scale, lens and light direction.
sc.render.engine='CYCLES'
sc.cycles.samples=12
sc.cycles.use_denoising=True
sc.cycles.max_bounces=4
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.world=b.data.worlds.new('Studio')
sc.world.color=(.109,.116,.165)
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
lights=[]
for location,power,color,size in [
    ((-140,-165,114),458000,(1,.85,.79),120),
    ((111,-129,24),294000,(.73,.83,1),119),
    ((-102,64,33),360000,(.60,.68,1),75),
    ((75,93,52),490000,(1,.64,.47),74)]:
    b.ops.object.light_add(type='AREA')
    lamp=b.context.object
    lamp.data.energy=power*16
    lamp.data.color=color
    lamp.data.size=size*4
    lamp.data.use_shadow=True
    lights.append((lamp,V(location)*4))
b.ops.object.camera_add()
camera=b.context.object
sc.camera=camera
camera.data.type='ORTHO'
camera.data.clip_end=1750
camera.data.ortho_scale=116
sc.render.resolution_x,sc.render.resolution_y=1740,1120
focus=V((0,-.7,119.75))
import bmesh
source={ob:ob.data for ob in latest+prior}
def label(name,x,color):
    mat=b.data.materials.new('Title '+name)
    if not mat.use_nodes:mat.use_nodes=True
    tree=mat.node_tree
    node=tree.nodes.new('ShaderNodeEmission')
    node.inputs['Color'].default_value=(*color,1)
    tree.links.new(node.outputs[0],tree.nodes.get('Material Output').inputs[0])
    b.ops.object.text_add()
    ob=b.context.object
    ob.data.materials.append(mat)
    ob.data.body=name
    ob.data.size=1.45
    ob.data.space_character=1.13
    ob.parent=camera
    ob.location=(x,33.7,-136)
    ob.visible_shadow=False
label('V6.8.9',-55.4,(.67,.68,.75))
label('V6.9.0',2.6,(.47,.72,1.))
for degrees,tag in [(0,'Frente'),(84,'Perfil'),(154,'Costas'),(22,'Botas'),(166,'Meias'),(36,'Conjunto')]:
    focus.z={'Botas':16.5,'Meias':55.65}.get(tag,119.75)
    for obj in sc.objects:
        if obj.type=='FONT':
            obj.location.x=-55.4 if obj.location.x<0 else 2.6
            obj.location.y=-29 if tag=='Botas' else 33.7
    if tag=='Conjunto':
        focus.z=76.3
        camera.data.ortho_scale=190
        sc.render.resolution_x,sc.render.resolution_y=1750,1490
        for obj in sc.objects:
            if obj.type=='FONT':
                obj.location=((-91 if obj.location.x<0 else 4),76.3,-136)
                obj.data.size=2.36
    angle=math.radians(degrees)
    right=V((cos(angle),sin(angle),0))
    offset=V((200*sin(angle),-200*cos(angle),10))
    camera.location=focus+offset
    camera.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
    for lamp,loc in lights:
        diff=Matrix.Rotation(angle,3,'Z')@loc
        lamp.location=focus+diff
        lamp.rotation_euler=(-diff).to_track_quat('-Z','Y').to_euler()
    for collection,side in ((prior,-1),(latest,1)):
        for ob in collection:
            ob.location=right*(side*(47.5 if tag=="Conjunto" else 29))
            original=source[ob]
            if ob.data!=original:
                old=ob.data
                ob.data=original
                b.data.meshes.remove(old)
            if tag=="Conjunto":continue
            normal=-side*right
            if max(V(corner).dot(normal) for corner in ob.bound_box)<28.74:continue
            ob.data=original.copy()
            bm=bmesh.new()
            bm.from_mesh(ob.data)
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=.0001,
                                   plane_co=normal*28.74,plane_no=normal,clear_outer=True)
            bm.to_mesh(ob.data)
            bm.free()
            ob.data.update()
    sc.render.filepath=str(work/(tag+'.png'))
    b.ops.render.render(write_still=True)
