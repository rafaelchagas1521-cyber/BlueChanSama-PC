"""Compare cooked D geometry with source meshes and exercise the local rig."""
import bpy as b
from mathutils.kdtree import KDTree
from collections import defaultdict
from pathlib import Path
from array import array
import struct, json, sys
from mathutils import Matrix, Vector
root=Path(__file__).resolve().parents[1]
native='--native' in sys.argv
out=root/('build/face6' if native else 'build/dragon')
b.ops.wm.open_mainfile(filepath=str(out/('D-attachments.blend' if native else 'D-rig.blend')))
sc=b.context.scene
sc.frame_set(1)
objs={o.name:o for o in sc.objects if o.type=='MESH'}
if not native:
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
    if native:names=spec['hair'] if name=='EVE_HR_01' else spec['outfit']
    elif name.startswith('EVE_HR'):names=['Hair']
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
    local=out if native else root/'.local'
    data=(local/('positions-'+name+'.bin')).read_bytes()
    dz=151.77 if name=='EVE_HR_01' else 0
    sign=1 if dz else -1
    if native and dz:
        inverse=Matrix(spec['hair_space']).inverted()
        coords=[inverse@Vector((x,-y,z)) for x,y,z in struct.iter_unpack('<fff',data)]
    else:
        coords=[(sign*y,sign*x,z+dz) for x,y,z in struct.iter_unpack('<fff',data)]
    if native and not dz:
        sys.path.insert(0,str(root/'dragon'))
        from landmarks import accessory_space
        to_face=accessory_space(name,out).inverted()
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
        if native and not dz and key=='CheekScale':
            physical=[to_face@Vector(p) for p in coords[cursor:end]]
            # UV0 must refer to the same scale island even after Unreal reorders
            # the vertices. Compare at the recovered position on each cheek.
            mesh=objs['Cheek'].data
            assert len(physical)==len(mesh.vertices)==5434
            by_vertex={loop.vertex_index:uv.uv.copy() for loop,uv in zip(mesh.loops,mesh.uv_layers.active.data)}
            tree=KDTree(len(mesh.vertices))
            for v in mesh.vertices:tree.insert(v.co,v.index)
            tree.balance()
            uv_bytes=(out/('uv-'+name+'.bin')).read_bytes()
            seen=set()
            for idx,p in enumerate(physical,cursor):
                _,original,delta=tree.find(p)
                seen.add(original)
                u,v=struct.unpack_from('<ff',uv_bytes,8*idx)
                expected=by_vertex[original]
                assert delta<.001 and abs(u-expected.x)<.00051 and abs(1-v-expected.y)<.00051,(name,idx,u,v,expected)
            assert len(seen)==len(physical)
            print(name,'scale UVs at all cheek vertices PASS')
            print(name,'corrected rest pose (max cm)',max((p-Vector(q)).length for p,q in zip(physical,coords[cursor:end])))
            # Use the actual cooked index buffer, including the diagonal
            # chosen by Unreal. Recheck both the corners and triangle centres.
            pts=[tuple(p) for p in physical]
            for j in range(sec['index'],sec['index']+3*sec['triangles'],3):
                p,q,r=(physical[index-sec['first']] for index in indices[j:j+3])
                pts.extend(tuple(v) for v in ((p+q+r)/3,(p+q)/2,(q+r)/2,(r+p)/2))
            (out/('check-'+name+'.json')).write_text(json.dumps(pts))
            cooked[key].extend(physical)
        else:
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
if native:
    from mathutils.bvhtree import BVHTree
    graph=b.context.evaluated_depsgraph_get()
    def surface(name):return BVHTree.FromObject(objs[name],graph)
    hair=surface('Hair')
    scales=surface('Cheek')
    assert not hair.overlap(scales)
    assert not hair.overlap(surface('Points'))
    assert not scales.overlap(scales)
    assert all(p.normal.y<0 for p in objs['Cheek'].data.polygons)
    for s in (-1,1):
        for x in (1.81,2.1,2.65,3.18,3.45,3.87,4.12):
            for z in (158.97,159.24,159.63):
                assert hair.ray_cast((s*x,-8.12,z),(0,-1,0))[0] is None,(s,x,z)
    print('Eye openings, ear and cheek clearance PASS')
    names=[k for k in spec['outfit'] if k!='Cheek']
    with b.data.libraries.load(str(root/'models/D-sculpt.blend'),link=False) as (src,dst):
        dst.objects=list(names)
    for name,reference in zip(names,dst.objects):
        a=reference.data
        c=objs[name].data
        assert (len(a.vertices),len(a.polygons),len(a.loops))==(len(c.vertices),len(c.polygons),len(c.loops))
        assert all(p.co==q.co for p,q in zip(a.vertices,c.vertices) if name!='Torso' or p.co.z<=147.1),name
        assert all(p.uv==q.uv for p,q in zip(a.uv_layers.active.data,c.uv_layers.active.data)),name
        for source,target,field in [(a.loops,c.loops,'vertex_index'),(a.polygons,c.polygons,'material_index')]:
            l=array('i',[0])*len(source)
            r=array('i',[0])*len(target)
            source.foreach_get(field,l)
            target.foreach_get(field,r)
            assert l==r,(name,field)
    print('V5 outfit, tail and body below neck unchanged PASS')
else:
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
