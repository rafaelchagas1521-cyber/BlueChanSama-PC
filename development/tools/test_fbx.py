import bpy as b
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
files=sorted((root/'build').glob('0?_*.fbx'))
assert len(files)==5
for f in files:
    b.ops.wm.read_factory_settings(use_empty=True)
    assert 'FINISHED' in b.ops.import_scene.fbx(filepath=str(f))
    objects=list(b.context.scene.objects)
    meshes=[o for o in objects if o.type=='MESH']
    assert meshes and all(len(o.data.uv_layers)>0 for o in meshes)
    print(f.name,len(meshes),'meshes')
    if not f.name.startswith('05'):continue
    rig=next(o for o in objects if o.type=='ARMATURE')
    assert len(rig.pose.bones)==16
    assert all(o.find_armature()==rig for o in meshes)
    tip=next(o for o in meshes if o.name.startswith('Fin'))
    def position():
        b.context.view_layer.update()
        ob=tip.evaluated_get(b.context.evaluated_depsgraph_get())
        return ob.matrix_world @ ob.data.vertices[-1].co
    p=position()
    joint=rig.pose.bones['Tail_06']
    joint.rotation_mode='XYZ'
    joint.rotation_euler.x=.25
    delta=(position()-p).length
    assert delta>.001
    print('Tail displacement',delta)
    joint.rotation_euler.x=0
    assert (position()-p).length<.001
print('PASS')
