"""Compare cooked D geometry with source meshes and exercise the local rig."""
import bpy as b
from mathutils.kdtree import KDTree
from collections import defaultdict
from pathlib import Path
from array import array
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
def distances(samples,target):
    tree=KDTree(len(target))
    for i,v in enumerate(target):tree.insert(v,i)
    tree.balance()
    return [tree.find(co)[2] for co in samples]
results={}
for part in spec['parts']:
    name=part['name']
    if name.startswith('EVE_HR'):names=['Hair']
    elif 'Face' in name:names=['Visage','Crystal']
    else:names=[k for k in objs if k not in ['Hair','Visage','Crystal']]
    # Keep the sections separate, so a swap cannot pass on a nearby surface.
    source=defaultdict(list)
    for k in names:
        mesh=objs[k].data
        used=defaultdict(set)
        for p in mesh.polygons:used[p.material_index].update(p.vertices)
        for slot,indices in used.items():
            source[mesh.materials[slot].name].extend(mesh.vertices[i].co.copy() for i in indices)
    local=root/'.local'
    data=(local/('positions-'+name+'.bin')).read_bytes()
    dz=151.77 if name=='EVE_HR_01' else 0
    sign=1 if dz else -1
    coords=[(sign*y,sign*x,z+dz) for x,y,z in struct.iter_unpack('<fff',data)]
    slots=json.loads((local/('export-'+name+'.json')).read_text())['materials']
    sections=json.loads((local/('sections-'+name+'.json')).read_text())
    # Each triangle must reference vertices from its own material section.
    indices=array('I',(local/('indices-'+name+'.bin')).read_bytes())
    next_index=0
    for sec in sorted(sections,key=lambda s:s['index']):
        assert sec['index']==next_index and sec['triangles']>0,(name,sec)
        next_index+=sec['triangles']*3
        refs=indices[sec['index']:next_index]
        assert min(refs)>=sec['first'] and max(refs)<sec['first']+sec['vertices'],(name,sec)
    assert next_index==len(indices),name
    cooked=defaultdict(list)
    cursor=0
    for sec in sorted(sections,key=lambda s:s['first']):
        assert cursor==sec['first'] and sec['vertices']>0,(name,sec)
        key=slots[sec['slot']].split('.')[-1].rstrip("'")[3:]
        end=cursor+sec['vertices']
        cooked[key].extend(coords[cursor:end])
        cursor=end
    assert cursor==len(coords) and source.keys()==cooked.keys()==part['triangles'].keys(),name
    errors=[]
    reverse={}
    for key,points in cooked.items():
        errors.extend(distances(points,source[key]))
        reverse[key]=max(distances(source[key],points))
    results[name]=dict(max_cm=max(errors),mean_cm=sum(errors)/len(errors),tested=len(errors),
                       over_0_01_cm=sum(t>.01 for t in errors),source_to_cooked_max_cm=reverse)
    print(name,len(errors),'checked by material, maximum errors (cm)',max(errors),max(reverse.values()))
    for key,dist in reverse.items():
        assert dist<.01,(name,key,'lost source detail',dist)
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
