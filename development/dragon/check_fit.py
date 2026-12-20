"""Exercise the lining and thigh fit in a small set of repeatable local poses."""
import bpy as b
from pathlib import Path
from math import radians
from mathutils import Matrix,Vector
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

def contacts():
    def tree(name):
        obj=b.data.objects[name].evaluated_get(b.context.evaluated_depsgraph_get())
        return BVHTree.FromPolygons([p.co for p in obj.data.vertices],[list(p.vertices) for p in obj.data.polygons])
    for frame in (1,2):
        sc.frame_set(frame)
        hand=tree('Hands')
        for name in ('Skirt','Legs','Corsetry','Hair'):
            pairs=hand.overlap(tree(name))
            print('HAND',frame,name,len(pairs))
            assert not pairs,(frame,name,len(pairs))
    sc.frame_set(1)

def check_blink():
    # Cast rays at the neutral corneal caps. At full blink it is the lids
    # that block the rays, never a collapsed or shrunken eye.
    obj=b.data.objects['Visage']
    keys=obj.data.shape_keys.key_blocks
    controls=[keys[k+'_'+s] for s in ('L','R') for k in ('upLid_down','loLid_up')]
    ids={i for poly in obj.data.polygons if obj.data.materials[poly.material_index].name=='Magenta' for i in poly.vertices}
    assert len(ids)>1000
    steps=[]
    try:
        for weight in (0,.5,1):
            for k in controls:k.value=weight
            b.context.view_layer.update()
            ob=obj.evaluated_get(b.context.evaluated_depsgraph_get())
            assert max((ob.data.vertices[i].co-obj.data.vertices[i].co).length for i in ids)<.001
            vis=[]
            for side in (-1,1):
                n=0
                for ix in range(15):
                    for iz in range(19):
                        origin=Vector((side*(2.86+.112*ix),-24,161.39+.099*iz))
                        hit,_,_,index=ob.ray_cast(origin,Vector((0,1,0)))
                        assert hit
                        slot=ob.data.materials[ob.data.polygons[index].material_index].name
                        n+=int(slot=='Magenta')
                vis.append(n)
            print('BLINK',weight,vis)
            steps.append(vis)
    finally:
        for k in controls:k.value=0
        b.context.view_layer.update()
    for a,m,c in zip(*steps):assert a>m>c and c==0,(a,m,c)
    print('Static cornea and lid coverage PASS')

contacts()
check_blink()
