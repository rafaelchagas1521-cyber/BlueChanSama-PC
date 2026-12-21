"""Verify the approved V688 hair against reader exports of 684 or 689.
Run in this order after the package readers have exported both variants.
  blender -b -t 4 --python-exit-code 1 -P dragon/compatibility689_check.py -- 684
  blender -b -t 4 --python-exit-code 1 -P dragon/compatibility689_check.py -- 689
Reports are saved under build/Compatibility689. Coordinates are in cm.
The pose sweep repeats the character's prescribed rig tests with a static
outfit. Contact means triangle overlap. Gaps are sampled hair vertex to
outfit triangle distances. In-game cloth movement requires separate testing.
"""
from pathlib import Path
from math import sin, tau, radians
import json, sys, hashlib
import numpy as np
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import bpy

base=Path(__file__).resolve().parents[1]/'build'
out=base/'Compatibility689'
out.mkdir(exist_ok=True)
hair=base/'Flux688'
old=base/'Outfit684'
version=sys.argv[sys.argv.index('--')+1]
assert version in ('684','689')
folder=base/('Outfit'+version)
rig='EVE_HR_Nikke_02'
body='CH_P_EVE_09'
def read(d,key):
    return json.loads((d/(key+'.json')).read_text(encoding='utf-8-sig'))
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def announce(*a):
    print(*a,flush=True)
def transform(nodes):
    world=[]
    for bone in nodes:
        p=Vector([bone['pos'][k] for k in 'XYZ'])
        q=Quaternion([bone['rot'][k] for k in 'WXYZ'])
        s=Vector([bone['scale'][k] for k in 'XYZ'])
        local=Matrix.LocRotScale(p,q,s)
        parent=bone['parent']
        world.append(local if parent<0 else world[parent]@local)
    return world
def head(d,n):
    nodes=read(d,'export-'+n)['bones']
    return next(m for a,m in zip(nodes,transform(nodes)) if a['name']=='Bip001-Head')
def load(d,n):
    p=np.fromfile(d/f'positions-{n}.bin','<f4').reshape(-1,3)
    t=np.fromfile(d/f'indices-{n}.bin','<u4').reshape(-1,3)
    m=read(d,'export-'+n)['materials']
    labels=np.full(len(t),'',dtype='<U32')
    for s in read(d,'sections-'+n):
        name=m[s['slot']].split('.')[-1].rstrip("'")[3:]
        i=s['index']//3
        labels[i:i+s['triangles']]=name
    assert np.isfinite(p).all() and t.max()<len(p) and all(labels!='')
    return p,t,labels

def tree(points,tris):
    # Compact only the relevant vertices. Resulting faces stay in source order.
    idx,t=np.unique(tris.ravel(),return_inverse=True)
    return BVHTree.FromPolygons(points[idx].tolist(),t.reshape(-1,3).tolist(),all_triangles=True)

hair_file=hair/'DragonD_Noble_Experimental/DragonD_05_Noble_P.ucas'
cloth_file=folder/'DragonD_Experimental/DragonD_02_Outfit_P.ucas'
result=dict(version=version,hair_sha256=digest(hair_file),outfit_sha256=digest(cloth_file),
            method='Reader-exported triangle overlaps, prescribed hair rotations, neutral outfit. Gaps sample hair vertices against triangles. No live cloth simulation.')
assert result['hair_sha256']=='71d0a3c83049f7ea9e650b8d4b52634730fa89f5734237021b1b4780322e1831'
if version=='684':
    assert result['outfit_sha256']=='a52aace19c8274dc254857a750646ba57ff4cfff1078497241fef6e6fa934cd5'
spec=read(folder,'exports')
assert str(spec['fit'])==version
names=[a['name'] for a in spec['parts']]
assert names==[body,body+'_NoHair']
p,t,labels=load(folder,body)
for n in names:
    assert np.array_equal(np.array(head(old,n)),np.array(head(folder,n)))
    delta=np.max(np.abs(np.array(head(old,body))-np.array(head(folder,n))))
    announce('Head transform vs. primary',n,delta)
    assert delta < .0001
    if n!=body:
        assert all(np.array_equal(a,b) for a,b in zip((p,t,labels),load(folder,n)))
result.update(variants=names,same_geometry=True,same_head_transform=True)
announce('Outfit',version,len(p),len(t),'both variants identical, approved head transform.')
overall=tree(p,t)
x,y,z=p[t].mean(axis=1).T
collar=(z>=145.0)&(abs(x)<7.6)&(labels!='Porcelain')
shoulder=(abs(x)>=7.6)&(abs(x)<20)&(z>132)
chest=(abs(x)<10)&(z>=119)&(z<146)&~collar
regions=dict(collar=collar,shoulders=shoulder,upper_back=chest&(y>=0),
             chest=chest&(y<0),skirt_and_tail=(z<119)&(y>0))
if version=='689':
    # Trace the new rear straps and centre ornament from source vertex
    # ranges to the cooked geometry, including vertices split at UV seams.
    start=read(folder,'trim')['back_tape_-1'][0]
    bpy.ops.wm.open_mainfile(filepath=str(folder/'D-attachments.blend'),load_ui=False)
    v=bpy.data.objects['Corsetry'].data.vertices
    vertices=np.empty((len(v),3),'f')
    v.foreach_get('co',vertices.ravel())
    extra=vertices[start:]
    # The trim also contains lower stays, the clasp and both front motifs.
    # Only the upper rear trim belongs to the strap/ornament comparison.
    extra=extra[(extra[:,1]>0)&(extra[:,2]>130)]
    assert len(extra)>0 and np.max(np.abs(extra[:,0]))<10
    kd=KDTree(len(extra))
    for i,a in enumerate(extra):
        kd.insert(a,i)
    kd.balance()
    candidate=np.where((np.abs(p[:,0])<10)&(p[:,1]>0)&(p[:,2]>130))[0]
    on_trim=np.zeros(len(p),bool)
    for i in candidate:
        on_trim[i]=kd.find(p[i])[2]<.003
    regions['new_straps_and_jewel']=on_trim[t].all(axis=1)
    announce('Trim',len(extra),int(on_trim.sum()),int(regions['new_straps_and_jewel'].sum()))
    # Each authoring point must survive the cook. Seam duplicates mean
    # that counting cooked vertices alone can miss holes in the mapping.
    cooked_trim=p[on_trim]
    reverse_tree=KDTree(len(cooked_trim))
    for i,a in enumerate(cooked_trim):
        reverse_tree.insert(a,i)
    reverse_tree.balance()
    errors=np.array([reverse_tree.find(a)[2] for a in extra])
    result['trim']=dict(source_vertices=len(extra),cooked_vertices=len(cooked_trim),
                        max_point_error_mm=round(float(errors.max())*10,5))
    assert errors.max()<.003 and regions['new_straps_and_jewel'].sum()>4900

targets={}
for name,mask in regions.items():
    ids=np.flatnonzero(mask)
    coords=p[t[ids]].reshape(-1,3)
    targets[name]=(tree(p,t[ids]),coords.min(axis=0),coords.max(axis=0),ids)
    announce(name,len(ids))
result['triangles_by_region']={n:int(k.sum()) for n,k in regions.items()}

raw,tri,slot=load(hair,rig)
space=Matrix(read(hair,'exports')['hair_space']).inverted()
flip=Matrix.Diagonal((1,-1,1,1))
xyz=(raw*[1,-1,1])@np.array(space.to_3x3()).T+np.array(space.translation)
bones=read(hair,'export-'+rig)['bones']
pivots=[space@flip@m.translation for m in transform(bones)]
bn=[b['name'] for b in bones]
skin=np.fromfile(hair/'weights.bin','u1').reshape(-1,4,2)
ix=skin[:,:,0]
wt=skin[:,:,1]/255
assert np.allclose(wt.sum(axis=1),1.) and ix.max()<len(bones)
used=set(ix[wt>0].tolist())-{0}
def influenced(prefix):
    select=np.array([s.startswith(prefix) for s in bn])
    return (wt*select[ix]).sum(axis=1)>0
front=influenced(('Ab-Side-','Ab-Front-'))
rear=influenced('Ab-Long-')
assert not np.any(front&rear)
ft=front[tri].any(axis=1)
rt=rear[tri].any(axis=1)
assert not (ft&rt).any() and set(slot[ft])=={'DFringe'}
assert set(slot[rt])=={'DFringe','DLayer0','DLayer1','DLayer2'}
records=[]
def prepare(name,mask,check):
    subset=tri[mask]
    idx,t2=np.unique(subset.ravel(),return_inverse=True)
    faces=t2.reshape(-1,3).tolist()
    source=np.column_stack((xyz[idx],np.ones(len(idx))))
    joints=ix[idx]
    weights=wt[idx]
    announce(name,len(idx),len(faces))
    def test(tag,axis='X',degree=0,opposed=False,frame=None,sprint=False):
        mats=[]
        for k,node in enumerate(bones):
            parent=node['parent']
            if parent<0:
                mats.append(Matrix.Identity(4))
                continue
            a=0.
            n=bn[k]
            if name=='front':
                if opposed:
                    if n.startswith('Ab-Side-'):
                        a=degree*(1 if '-A-' in n else -1)*(1 if int(n[-2:])<=2 else -1)
                elif n.startswith(('Ab-Front-','Ab-Side-')):
                    a=degree
            elif name=='rear' and n.startswith('Ab-Long-'):
                depth=int(n[-2:])+(5 if n.startswith('Ab-Long-R-BB-') else 6 if n.startswith('Ab-Long-Bk-BB-') else 0)
                offset=pivots[bn.index(n[:-2]+'01')].x
                a=degree*(.89+.21*sin(offset*.29+depth*.38))
                if sprint:
                    a*=(1,-.40,-.19,-.10,-.09,-.08,-.04,.01,.08,.11,.03,0,0,0)[depth-1]
                if frame is not None:
                    a*=sin(frame*tau/60-depth*.125+offset*.037)
            elif name=='rear' and k in used:
                a=0 if degree==0 else 3 if degree>0 else -3
                if frame is not None:
                    a=1.4*sin(frame*tau/60)
            q=pivots[k]
            mats.append(mats[parent]@Matrix.Translation(q)@Matrix.Rotation(radians(a),4,axis)@Matrix.Translation(-q))
        mat=np.asarray(mats)[:,:3,:]
        new=sum(np.einsum('ijk,ik->ij',mat[joints[:,i]],source)*weights[:,i,None] for i in range(4))
        assert np.isfinite(new).all()
        if name=='rear' and (sprint or axis=='Y' and frame is None):
            ref=hair/(f'sprint-{degree}.npy' if sprint else f'pose-{degree}.npy')
            err=np.max(np.abs(new-np.load(ref)[idx]))
            assert err<.00002,(ref,err)
        probe=BVHTree.FromPolygons(new.tolist(),faces,all_triangles=True)
        hits=probe.overlap(overall)
        gaps={}
        for region in check:
            target,lo,hi,ids=targets[region]
            # Start near the region, then use the current distance as an
            # upper bound to prune vertices farther than its bounding box.
            bound=np.linalg.norm(np.maximum(np.maximum(lo-new,new-hi),0),axis=1)
            best=1e9
            best_index=-1
            best_face=-1
            for i in np.argsort(bound):
                if bound[i]>best+1e-4:
                    break
                _,_,face,d=target.find_nearest(new[i],best+.0001)
                if d is not None and d<best:
                    best=d
                    best_index=i
                    best_face=ids[face]
            assert best_index>=0
            gaps[region]=dict(mm=round(float(best*10),4),material=str(labels[best_face]),
                              hair_vertex=int(idx[best_index]),outfit_face=int(best_face),
                              location_cm=new[best_index].round(4).tolist())
        row=dict(part=name,pose=tag,hits=len(hits),gaps=gaps)
        if hits:
            row['contact_samples']=[dict(hair=str(slot[mask][i]),outfit=str(labels[j]),face=int(j),
                location_cm=p[t[j]].mean(axis=0).round(4).tolist()) for i,j in hits[:4]]
            announce('CONTACT',tag,row['contact_samples'][0])
        records.append(row)
        if tag=='rest' or len(records)%10==0:
            announce(name,tag,len(records),{n:g['mm'] for n,g in gaps.items()})
    return test

static=prepare('fixed',~(ft|rt),[])
static('rest')
front_test=prepare('front',ft,['collar','shoulders','chest'])
front_test('rest')
for opposed in (False,True):
    for axis in 'XYZ':
        for degree in ((-4,4) if opposed else (-4,-3,3,4)):
            front_test(('opposed_' if opposed else '')+axis+str(degree),axis,degree,opposed)
for step in range(21):
    front_test(f'sweep_{step/4}','X',step/4)
rear_test=prepare('rear',rt,[n for n in regions if n!='chest'])
rear_test('rest','Y',0)
for axis,d in [('Y',1.5),('X',.68),('Z',1.05)]:
    for sign in (-1,1):
        rear_test(axis+str(d*sign),axis,d*sign)
for d in (30,42):
    rear_test('sprint_'+str(d),'X',d,sprint=True)
for frame in range(60):
    rear_test('cycle_'+str(frame),'Y',1.5,frame=frame)
result['samples']={k:sum(r['part']==k for r in records) for k in ('fixed','front','rear')}
assert result['samples']==dict(fixed=1,front=40,rear=69)
result['total_overlap_pairs']=sum(r['hits'] for r in records)
result['minimum']={}
for part in ('front','rear'):
    for n in next(r for r in records if r['part']==part)['gaps']:
        best=min((r for r in records if r['part']==part),key=lambda r:r['gaps'][n]['mm'])
        result['minimum'][part+'_'+n]=dict(pose=best['pose'],**best['gaps'][n])
result['records']=records
if version=='689':
    prior=read(out,'check684')
    assert prior['hair_sha256']==result['hair_sha256'] and not prior['total_overlap_pairs']
    assert prior['outfit_sha256']==digest(old/'DragonD_Experimental/DragonD_02_Outfit_P.ucas')
    result['baseline_sha256']=prior['outfit_sha256']
    result['deltas_mm']={n:round(result['minimum'][n]['mm']-g['mm'],4) for n,g in prior['minimum'].items()}
    assert all((a['part'],a['pose'])==(b['part'],b['pose']) for a,b in zip(prior['records'],records,strict=True))
    announce('Minimum deltas, mm',result['deltas_mm'])
assert result['hair_sha256']==digest(hair_file) and result['outfit_sha256']==digest(cloth_file)
(out/f'check{version}.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
announce(version,'minimum sampled distances (mm)',{n:(g['mm'],g['pose']) for n,g in result['minimum'].items()})
announce('Overlap pairs',result['total_overlap_pairs'])
assert not result['total_overlap_pairs']
