"""Verify the approved V688 hair against reader exports of 689 or 690.
Run in this order after the package readers have exported both variants.
  blender -b -t 4 --python-exit-code 1 -P dragon/compatibility690_check.py -- 689
  blender -b -t 4 --python-exit-code 1 -P dragon/compatibility690_check.py -- 690
Reports are saved under build/Compatibility690. Coordinates are in cm.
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
out=base/'Compatibility690'
out.mkdir(exist_ok=True)
hair=base/'Flux688'
old=base/'Outfit689'
version=sys.argv[sys.argv.index('--')+1]
assert version in ('689','690')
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
result['hair_buffers']={name:digest(hair/name) for name in
                        (f'positions-{rig}.bin',f'indices-{rig}.bin','weights.bin')}
if version=='689':
    assert result['outfit_sha256']=='007c749f5771d5e99d6e148bd749e693c97a01bd071b8c20f948058068ac26fd'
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
# Map the collar and both sets of straps from their authored points to
# cooked triangles. Spatial bins alone conflated straps with collar fabric
# and counted the sleeves behind the skirt instead of the skirt itself.
sys.path.insert(0,str(Path(__file__).resolve().parent))
import dress
dress.upper()
parts=dress.D['Corsetry'][-1]
bpy.ops.wm.open_mainfile(filepath=str(folder/'D-attachments.blend'),load_ui=False)

def source(name):
    v=bpy.data.objects[name].data.vertices
    data=np.empty((len(v),3),'f')
    v.foreach_get('co',data.ravel())
    return data

def index_of(points):
    kd=KDTree(len(points))
    for i,a in enumerate(points):
        kd.insert(a,i)
    kd.balance()
    return kd

result['mapping']={}
def mapped(name,points):
    # The FBX/Unreal import splits UV and material seams. Cover all those
    # duplicates, then check each source point against the reconstructed set.
    tolerance=.003
    lo,hi=points.min(axis=0)-tolerance,points.max(axis=0)+tolerance
    candidate=np.flatnonzero(((p>=lo)&(p<=hi)).all(axis=1))
    kd=index_of(points)
    selected=np.zeros(len(p),bool)
    for i in candidate:
        selected[i]=kd.find(p[i])[2]<tolerance
    mask=selected[t].all(axis=1)
    assert mask.any(),name
    cooked=p[np.unique(t[mask])]
    inverse=index_of(cooked)
    errors=np.array([inverse.find(a)[2] for a in points])
    result['mapping'][name]=dict(source_vertices=len(points),cooked_vertices=len(cooked),
                                max_point_error_mm=round(float(errors.max())*10,5),
                                missing=int((errors>=tolerance).sum()))
    announce(name,result['mapping'][name])
    assert errors.max()<tolerance,(name,errors.max(),points[errors.argmax()])
    return mask

corsetry=source('Corsetry')
# Stop at the end of the original trim block. The new side panels and
# their piping can also extend behind the shoulder line near the arm.
trim=read(folder,'trim')
rear=corsetry[trim['back_tape_-1'][0]:trim['leaf_1'][1]]
rear=rear[(rear[:,1]>0)&(rear[:,2]>130)]
assert len(rear)>0 and np.max(np.abs(rear[:,0]))<10
collar=mapped('collar',corsetry[:parts[26][1]])
straps=mapped('front_straps',corsetry[parts[27][0]:parts[30][1]])
tape=mapped('rear_straps_and_jewel',rear)
assert tape.sum()>4900 and not (straps&collar).any()
result['trim']=result['mapping']['rear_straps_and_jewel']
skirt=mapped('skirt',source('Skirt'))
tail=mapped('tail',source('Tail'))
shoulder=(abs(x)>=7.6)&(abs(x)<20)&(z>132)&~(straps|tape|collar)
chest=(abs(x)<10)&(z>=119)&(z<146)&~(straps|tape|collar)
regions=dict(collar=collar,front_straps=straps,shoulders=shoulder,
             upper_back=chest&(y>=0),chest=chest&(y<0),
             rear_straps_and_jewel=tape,skirt=skirt,tail=tail)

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
front_test=prepare('front',ft,['collar','front_straps','shoulders','chest'])
front_test('rest')
for opposed in (False,True):
    for axis in 'XYZ':
        for degree in ((-4,4) if opposed else (-4,-3,3,4)):
            front_test(('opposed_' if opposed else '')+axis+str(degree),axis,degree,opposed)
for step in range(21):
    front_test(f'sweep_{step/4}','X',step/4)
rear_test=prepare('rear',rt,[n for n in regions if n not in ('chest','front_straps')])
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
        key=n if n.startswith(part+'_') else part+'_'+n
        result['minimum'][key]=dict(pose=best['pose'],**best['gaps'][n])
result['records']=records
if version=='690':
    prior=read(out,'check689')
    assert prior['hair_sha256']==result['hair_sha256'] and not prior['total_overlap_pairs']
    assert prior['hair_buffers']==result['hair_buffers'] and prior['minimum'].keys()==result['minimum'].keys()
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
