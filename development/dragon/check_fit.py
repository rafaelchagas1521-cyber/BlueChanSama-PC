"""Exercise the lining and thigh fit in a small set of repeatable local poses."""
import bpy as b
from pathlib import Path
from math import radians
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

out=Path(__file__).resolve().parents[1]/'build/dragon'
b.ops.wm.open_mainfile(filepath=str(out/'D-rig.blend'))
sc=b.context.scene
rig=b.data.objects['D · pose rig']

def evaluate(name,slot):
    group=b.data.objects[name]
    ob=group.evaluated_get(b.context.evaluated_depsgraph_get())
    me=ob.data
    verts=[v.co.copy() for v in me.vertices]
    faces=[tuple(f.vertices) for f in me.polygons if slot==me.materials[f.material_index].name]
    assert len(faces)>100
    return BVHTree.FromPolygons(verts,faces)

def test(label):
    skin=evaluate('Legs','Porcelain')
    hits={}
    for slot in ['Brocade','Satin','Embroidery','Lace']:
        fabric=evaluate('Skirt',slot)
        hits[slot]=len(skin.overlap(fabric))
    print('FIT',label,hits)
    return hits

def turn(joint,axis,angle):
    bone=rig.pose.bones[joint]
    pivot=Matrix.Translation(bone.matrix.translation)
    bone.matrix=pivot@Matrix.Rotation(radians(angle),4,axis)@pivot.inverted()@bone.matrix
    b.context.view_layer.update()

sc.frame_set(1)
data=[test('fit')]
sc.frame_set(2)
data.append(test('standing'))
for angle in (9,16,25,38,-9,-16,-25,-38):
    sc.frame_set(1)
    sc.frame_set(2)
    leg,other=('L','R') if angle>0 else ('R','L')
    turn('Bip001-'+leg+'-Thigh','X',-abs(angle))
    turn('Bip001-'+other+'-Thigh','X',abs(angle)*.52)
    data.append(test('stride '+str(angle)))
sc.frame_set(1)
sk=b.data.objects['Visage'].data.shape_keys.key_blocks
for s in ('L','R'):
    lid=sk['upLid_down_'+s]
    points=[(v.co-u.co).length for v,u in zip(lid.data,sk[0].data)]
    assert max(points)>1 and sum(i>.2 for i in points)>40
    print('LID',s,'max cm',round(max(points),3))
assert len(data)==10 and all(not any(row.values()) for row in data)
print('Ten local fit tests, including lining, PASS')
