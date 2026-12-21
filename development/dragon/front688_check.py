"""Verify D's cooked side locks with symmetric and opposing rotations."""
import hashlib
import json
import sys
from math import radians
from pathlib import Path

import bpy as b
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from front687_check import unpack, profile, regions, preview, root

out=root/'build/Front688'
out.mkdir(parents=True,exist_ok=True)
latest=root/'build/Flux688'
prior=root/'build/Flux687'


def crown_profile(folder):
    b.ops.wm.open_mainfile(filepath=str(folder/'D-attachments.blend'),load_ui=False)
    tree=BVHTree.FromObject(b.data.objects['Hair'],b.context.evaluated_depsgraph_get())
    mesh=b.data.objects['Hair'].data
    # Sample the two exposed smooth patches between the plaits and the crown.
    # The original solid Raven layer should sit under the strands everywhere.
    def exposed(xs,ys):
        flat=0
        for x in xs:
            for y in ys:
                p,_,i,_=tree.ray_cast((x,y,181),(0,0,-1))
                assert p is not None
                flat+=int(mesh.materials[mesh.polygons[i].material_index].name=='Raven')
        return flat
    depths=[]
    for x in np.linspace(-2.,2.,17):
        arc=np.array([tree.ray_cast((x,y,181),(0,0,-1))[0].z for y in np.linspace(-7.1,-2.,52)])
        depths.append(np.max(np.maximum.accumulate(arc)-arc))
    buns=[s*x for s in (-1,1) for x in np.linspace(7.25,10.25,31)]
    return dict(exposed_cap_samples=exposed(np.linspace(-1,1,21),np.linspace(-.7,1.6,24)),
                exposed_bun_samples=exposed(buns,np.linspace(.6,2.6,21)),
                median_dip_mm=round(float(np.median(depths))*10,3),
                max_dip_mm=round(float(max(depths))*10,3))


def pose(data,axis,degrees,opposed):
    xyz,_,ix,ws,_,names,bones,pivots,_=data
    mats=[]
    for k,node in enumerate(bones):
        if node['parent']<0:
            mats.append(Matrix.Identity(4))
            continue
        p=pivots[k]
        name=names[k]
        angle=degrees if name.startswith(('Ab-Front-','Ab-Side-')) else 0
        if opposed:
            # A and B start in opposite directions and reverse after joint 02.
            angle=0
            if name.startswith('Ab-Side-'):
                angle=degrees*(1 if '-A-' in name else -1)*(1 if int(name[-2:])<=2 else -1)
        turn=Matrix.Rotation(radians(angle),4,axis)
        mats.append(mats[node['parent']]@Matrix.Translation(p)@turn@Matrix.Translation(-p))
    mat=np.array(mats)[:,:3,:]
    src=np.column_stack((xyz,np.ones(len(xyz))))
    return sum(np.einsum('ijk,ik->ij',mat[ix[:,i]],src)*ws[:,i,None] for i in range(4))


def assess(data):
    xyz,tris,ix,ws,weight,names,_,_,_=data
    x,y,z=xyz.T
    # Compare the same two halves of each cheek lock through every pose.
    group_a=np.array([name.startswith('Ab-Side-') and '-A-' in name for name in names])
    group_b=np.array([name.startswith('Ab-Side-') and '-B-' in name for name in names])
    a=(ws*group_a[ix]).sum(axis=1)
    side=a+(ws*group_b[ix]).sum(axis=1)
    cheek=(side>0)&(z<159)&(y<-2.2)
    extent=cheek&(z>156)
    span=np.percentile(y[extent],[5,95])
    cheek_tip=cheek&(z<147)
    areas=dict(regions(xyz),jaw=cheek&(z>=149)&(z<=154),ends=cheek_tip)
    assert all(np.count_nonzero(v)>50 for v in areas.values())
    metrics=profile(xyz,tris)
    metrics.update(depth_cm=round(float(np.ptp(span)),3),
                   temple_x_cm=round(float(np.median(abs(x[extent]))),3),
                   tip_x_cm=round(float(np.median(abs(x[cheek_tip]))),3),
                   tip_influence=round(float(np.median(weight[cheek_tip])),4))
    bands=[]
    for sign in (-1,1):
        for h in range(149,159):
            band=cheek&(x*sign>0)&(abs(z-h)<.48)
            first=np.flatnonzero(band&(a>.61*side))
            last=np.flatnonzero(band&(a<=.61*side))
            assert len(first)>8 and len(last)>8,(h,len(first),len(last))
            bands.append((first,last))
    def spacing(points):
        # Projected separation on Y can change sign when strips cross in profile.
        return round(float(min(np.median(points[v,1])-np.median(points[u,1]) for u,v in bands))*10,3)
    return metrics,areas,spacing


def check():
    prev=unpack(prior)
    current=unpack(latest)
    xyz,tris,ix,ws,weight,names,bones,pivots,ear=current
    old,_,old_spacing=assess(prev)
    new,areas,spacing=assess(current)
    old.update(crown_profile(prior))
    new.update(crown_profile(latest))
    print('Profiles',old,new,flush=True)
    seen=sorted({names[i][:-2] for i in np.unique(ix[ws>0]) if i})
    assert all('Ab-Front-'+a+'-' in seen for a in 'ABCD')
    assert all('Ab-Side-'+s+'-'+a+'-' in seen for s in 'LR' for a in 'AB')
    assert np.max(weight[xyz[:,2]>168.4],initial=0)==0
    b.ops.wm.open_mainfile(filepath=str(root/'build/Outfit684/D-attachments.blend'),load_ui=False)
    graph=b.context.evaluated_depsgraph_get()
    targets={n:BVHTree.FromObject(b.data.objects[n],graph) for n in ('Torso','Arms','Corsetry')}
    targets['ear']=ear
    eye_x=sorted(set([1.81,2.1,2.65,3.18,3.45,3.87,4.12]+np.linspace(1.57,4.24,35).tolist()))
    eyes=[(s*x,-8.12,h) for s in (-1,1) for x in eye_x for h in (158.97,159.24,159.63)]
    tests=[]
    for opposed in (False,True):
        motions=[(axis,d) for axis in 'XYZ' for d in ((-4,4) if opposed else (-4,-3,3,4))]
        if not opposed:
            motions.insert(0,('X',0))
        for axis,d in motions:
            bent=pose(current,axis,d,opposed)
            tree=BVHTree.FromPolygons(bent.tolist(),tris,all_triangles=True)
            hits={n:len(h) for n,t in targets.items() if (h:=tree.overlap(t))}
            eyes_hit=[q for q in eyes if tree.ray_cast(q,(0,-1,0))[0] is not None]
            delta=np.linalg.norm(bent-xyz,axis=1)*10
            mm={k:round(float(np.median(delta[a])),3) for k,a in areas.items()}
            if d:
                assert mm['ends']>0 and mm['jaw']>0
            else:
                assert np.max(delta)<1e-4
            item=dict(axis=axis,degrees=d,opposed=opposed,hits=hits,eyes_hit=eyes_hit,median_mm=mm,
                      separation_mm=spacing(bent))
            if opposed or (axis=='X' and d==4):
                previous=pose(prev,axis,d,opposed)
                item['old_separation_mm']=old_spacing(previous)
                old_tip=(prev[0][:,2]<147)&(prev[0][:,1]<-2.2)
                item['old_ends_mm']=round(float(np.median(np.linalg.norm(previous[old_tip]-prev[0][old_tip],axis=1)))*10,3)
            print(axis,d,opposed,mm,hits,len(eyes_hit),item.get('old_separation_mm'),item['separation_mm'],flush=True)
            tests.append(item)
    assert abs(new['tip_z_cm']-old['tip_z_cm'])<.14
    assert abs(new['forward_cm']-old['forward_cm'])<.20
    assert abs(new['projected_brow_fraction']-old['projected_brow_fraction'])<.04
    assert new['outer_cheek_cm']>old['outer_cheek_cm']+.60
    assert new['depth_cm']>old['depth_cm']+.7
    assert new['tip_x_cm']<new['temple_x_cm']-.75
    assert new['tip_influence']>.99
    assert new['exposed_cap_samples']==0<old['exposed_cap_samples']
    assert new['exposed_bun_samples']==0<old['exposed_bun_samples']
    assert new['median_dip_mm']<old['median_dip_mm']*.5
    assert all(not p['hits'] and not p['eyes_hit'] for p in tests)
    assert all(p['separation_mm']>0 for p in tests if p['opposed'])
    # A single swing can pass right through a thin collar between two end poses.
    sweep=[step*.25 for step in range(21)]
    for degrees in sweep:
        bent=pose(current,'X',degrees,False)
        tree=BVHTree.FromPolygons(bent.tolist(),tris,all_triangles=True)
        for name,target in targets.items():
            assert not tree.overlap(target),('backward swing',degrees,name)
    print('Collar sweep passed',len(sweep),flush=True)
    archive=latest/'DragonD_Noble_Experimental/DragonD_05_Noble_P.ucas'
    report=dict(method='Cooked D weights and triangles, imposed joint rotations. No runtime playback.',
                hair_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                drivers=seen,eye_rays_per_pose=len(eyes),poses=tests,profile_687=old,profile_688=new,
                collar_sweep_x_degrees=sweep)
    (out/'front.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('Front checks passed',len(tests),flush=True)


if __name__=='__main__':
    draft='--draft' in sys.argv
    if not draft:
        check()
    for name in ('overhead','profile','angle','preview','top'):
        if '--'+name in sys.argv:
            target=out/'draft' if draft else out
            target.mkdir(parents=True,exist_ok=True)
            preview(angle=name=='angle',top=name=='top',profile=name=='profile',overhead=name=='overhead',
                    prior=prior,latest=latest,out=target,draft=draft)