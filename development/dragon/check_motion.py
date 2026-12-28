"""Pose the weights actually decoded from the optional cooked hair."""
import json
from pathlib import Path
import numpy as np
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from math import radians
out=Path(__file__).resolve().parents[1]/'build/Motion65/face6'
def read(name):return json.loads((out/(name+'.json')).read_text())
meta=read('export-EVE_HR_01')
bones=meta['bones']
pivots=read('pivots')
space=Matrix(read('exports')['hair_space']).inverted()
pos=np.fromfile(out/'positions-EVE_HR_01.bin','<f4').reshape(-1,3)
xyz=(pos*[1,-1,1])@np.array(space.to_3x3()).T+np.array(space.translation)
indices=np.fromfile(out/'indices-EVE_HR_01.bin','<u4').reshape(-1,3)
skin=np.fromfile(out/'weights.bin','u1').reshape(-1,4,2)
assert len(xyz)==len(skin)
joint=skin[:,:,0]
weights=skin[:,:,1]/255
root=(weights*(joint==0)).sum(axis=1)
assert root.min()>.488 and np.allclose(weights.sum(axis=1),1.)
assert sorted(np.unique(joint))==list(range(21))
for i,b in enumerate(bones):
    if i==0:continue
    ids=np.flatnonzero((joint==i).any(axis=1))
    assert len(ids)>5,(b['name'],len(ids))
    assert (xyz[ids,0]*pivots[b['name']][0]>0).all()
    assert (xyz[ids,1]<-3.55).all()

# Keep the braid, horn, ear, cap and gold sections fixed. Include ALL
# influenced triangles when checking ear intersections and the eye openings.
mobile=[]
ears=[]
ear_slot='MI_BaseAuricle' if 'MI_BaseAuricle' in read('instances') else 'MI_Auricle'
auricle_count=0
for sec in read('sections-EVE_HR_01'):
    slot=meta['materials'][sec['slot']].split('.')[-1].rstrip("'")
    start=sec['index']//3
    tri=indices[start:start+sec['triangles']]
    if slot in ('MI_Auricle','MI_BaseAuricle'):
        assert slot==ear_slot,slot
        auricle_count+=len(tri)
    if slot in (ear_slot,'MI_Porcelain'):ears.extend(tri.tolist())
    if slot not in ('MI_Ink','MI_IrisSilk'):
        assert np.all(root[tri]==1),slot
    else:mobile.extend(tri[(root[tri]<1).any(axis=1)].tolist())
assert mobile and ears and auricle_count>0
ear=BVHTree.FromPolygons(xyz.tolist(),ears,all_triangles=True)
def swing(axis,angle):
    transforms=[]
    for b in bones:
        pivot=Vector(pivots[b['name']])
        parent=b['parent']
        if parent==-1:transforms.append(Matrix.Identity(4));continue
        t=Matrix.Translation(pivot)
        turn=Matrix.Rotation(radians(angle),4,axis)
        transforms.append(transforms[parent]@t@turn@Matrix.Translation(-pivot))
    bent=xyz.copy()
    for i,m in enumerate(transforms[1:],1):
        influence=np.sum(weights*(joint==i),axis=1)
        moving=influence>0
        src=xyz[moving]
        target=src@np.array(m.to_3x3()).T+np.array(m.translation)
        bent[moving]+=(target-src)*influence[moving,None]
    delta=np.linalg.norm(bent-xyz,axis=1)
    assert np.isfinite(bent).all() and delta[root==1].max()==0.
    print('Stress',axis,angle,'peak displacement (mm)',round(delta.max()*10,3))
    if angle==0:assert delta.max()<.0001
    else:assert .03<delta.max()<2
    tree=BVHTree.FromPolygons(bent.tolist(),mobile,all_triangles=True)
    assert not tree.overlap(ear),(axis,angle,'ear')
    for sign in (-1,1):
        for x in (1.81,2.1,2.65,3.18,3.45,3.87,4.12):
            for z in (158.97,159.24,159.63):
                assert tree.ray_cast((sign*x,-8.12,z),(0,-1,0))[0] is None,(axis,angle,sign,x,z)
for axis in 'XYZ':
    for degrees in (-3,3):swing(axis,degrees)
swing('X',0)
print('Six independent stress poses and neutral PASS')
