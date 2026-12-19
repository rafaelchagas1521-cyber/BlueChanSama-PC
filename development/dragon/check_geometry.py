"""Compare cooked D geometry with source meshes and exercise the local rig."""
import bpy as b
from mathutils.kdtree import KDTree
from mathutils import Vector
from pathlib import Path
import struct, json
root=Path(__file__).resolve().parents[1]
out=root/'build/dragon'
b.ops.wm.open_mainfile(filepath=str(out/'D-rig.blend'))
sc=b.context.scene
sc.frame_set(1)
objs={o.name:o for o in sc.objects if o.type=='MESH'}
keys=objs['Visage'].data.shape_keys.key_blocks
assert all(abs(k.value)<.0001 for k in list(keys)[1:])
spec=json.loads((out/'exports.json').read_text())
results={}
for part in spec['parts']:
    name=part['name']
    if name.startswith('EVE_HR'):names=['Hair']
    elif 'Face' in name:names=['Visage','Crystal']
    else:names=[k for k in objs if k not in ['Hair','Visage','Crystal']]
    src=[v.co for k in names for v in objs[k].data.vertices]
    tree=KDTree(len(src))
    for i,v in enumerate(src):tree.insert(v,i)
    tree.balance()
    data=(root/'.local'/('positions-'+name+'.bin')).read_bytes()
    dz=151.77 if name=='EVE_HR_01' else 0
    sign=1 if dz else -1
    errors=[tree.find((sign*y,sign*x,z+dz))[2] for x,y,z in struct.iter_unpack('<fff',data)]
    results[name]=dict(max_cm=max(errors),mean_cm=sum(errors)/len(errors),tested=len(errors),over_0_01_cm=sum(t>.01 for t in errors))
    print(name,results[name])
def sample():
    graph=b.context.evaluated_depsgraph_get()
    return {n:objs[n].evaluated_get(graph).data.vertices[-1].co.copy() for n in ('Tail','Hands','Visage','Boots')}
before=sample()
sc.frame_set(2)
after=sample()
sc.frame_set(1)
reset=sample()
for n in before:
    assert (before[n]-after[n]).length>.01,n
    assert (before[n]-reset[n]).length<.01,n
print('Neutral face and round-trip pose PASS')
(out/'deviations.json').write_text(json.dumps(results,indent=2))
assert all(r['max_cm']<.01 for r in results.values())
