"""Evaluate D's physical hair triangles against the fixed Outfit684 tail.
Blender 5.2 background script. Run after flux cook, layer scan and elbow684 build.
With -- Flux684 a local control is saved in Flux685, leaving Flux684 intact.
Simulates the relaxed, stationary head under gravity only at 60 Hz.
An exact overlap here is a diagnostic, not proof of in-game collision response.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
import os, sys, hashlib, subprocess, json

root=Path(__file__).resolve().parents[1]
work=root/'build/Flux685'
sys.path.insert(0,str(root/'dragon'))
sys.dont_write_bytecode=True
import elbow684 as e
from sprint_profile import PROBE

arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
version=arg[0] if arg else 'Flux685'
assert version in ('Flux684','Flux685','Flux686','Flux687')
if version in ('Flux686','Flux687'):work=root/'build'/version
directory=root/'build'/version
out=work/('tail-rest-'+version)
out.mkdir(exist_ok=True)
os.environ['PATH']=r'C:\GameDev\Unreal\UE_4.26\Engine\Binaries\ThirdParty\PhysX3\Win64\VS2015'+os.pathsep+os.environ['PATH']
stage=directory/'Stage/WindowsNoEditor/SB/Content/Paks'
inputs=stage/'pakchunk8245-WindowsNoEditor.ucas'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
hair_hash=digest(inputs)
report=e.read(directory,'layers')
assert report['ok'] and len(report['layers'])==3
e.OUT=root/'build'/('Collision'+version[-3:])
e.RUN=e.OUT/'elbow684.exe'
assert e.RUN.is_file(), 'Run dragon/elbow684.ps1 with -Arc for Flux687, -Drape for Flux686, -Hip for Flux685 or without it for Flux684'
solver_hash=digest(e.RUN)
lines=subprocess.check_output(['pwsh','-NoProfile','-NonInteractive','-Command',PROBE],
             cwd=root,env=dict(os.environ,DFLOW_STAGE=str(stage)),text=True,encoding='utf-8').splitlines()
cloth={o['Name']:o['Properties'] for o in map(json.loads,lines)}
inv=np.linalg.inv(e.read(directory,'exports')['hair_space'])
frames=120
outfit=root/'build/Outfit684/D-attachments.blend'
bpy.ops.wm.open_mainfile(filepath=str(outfit),load_ui=False)
graph=bpy.context.evaluated_depsgraph_get()
tail=bpy.data.objects['Tail'].evaluated_get(graph)
mesh=tail.data
mesh.calc_loop_triangles()
tail_xyz=np.empty(len(mesh.vertices)*3,dtype='f')
mesh.vertices.foreach_get('co',tail_xyz)
tail_xyz=tail_xyz.reshape(-1,3)
tail_xyz=tail_xyz@np.array(tail.matrix_world)[:3,:3].T+np.array(tail.matrix_world)[:3,3]
faces=np.empty(len(mesh.loop_triangles)*3,dtype='i')
mesh.loop_triangles.foreach_get('vertices',faces)
faces=faces.reshape(-1,3)
assert len(faces)>100
tail_bvh=BVHTree.FromPolygons(tail_xyz.tolist(),faces.tolist(),all_triangles=True)
tail_peak=float(np.max(tail_xyz[:,2]))
print('Tail triangles',len(faces),'peak cm',tail_peak,flush=True)
records=[]
for section in report['layers']:
    props=cloth[section['asset']]
    data=props['LodData'][0]['PhysicalMeshData']
    verts=np.array([[v['X'],-v['Y'],v['Z'],1.] for v in data['Vertices']])@inv.T
    particles=np.array(verts,dtype='<f',order='C')
    particles[:,3]=data['InverseMasses']
    motion=particles.copy()
    motion[:,3]=next(m['Value']['Values'] for m in data['WeightMaps'] if int(m['Key'])==1)
    assert (motion[:,3]==0).sum()==data['NumFixedVerts']
    assert len(particles)==section['topology']['particles']
    tri=np.array(data['Indices'],dtype='i').reshape(-1,3)
    assert len(tri)==section['topology']['triangles']
    layer=section['name']
    assert layer in ['DLayer0','DLayer1','DLayer2']
    shield=e.separation(data,particles,inv)
    if version in ('Flux685','Flux686','Flux687'):
        assert shield is not None and np.isclose(shield[:,3].max(),200. if version in ('Flux686','Flux687') else 72.)
        assert (shield[particles[:,2]>=122.1,3]==0).all()
    sim=e.solver(data,section['settings'],particles,motion,np.zeros((frames,0,4),dtype='<f'),shield)
    trace=np.concatenate([particles[None,:,:3],sim])
    np.save(out/(layer+'-xyz.npy'),trace)
    np.save(out/(layer+'-tri.npy'),tri)
    test=np.load(out/(layer+'-xyz.npy'),mmap_mode='r')
    trilis=tri.tolist()
    counts=[]
    hits=[]
    all_pairs=[]
    minima={}
    for frame,q in enumerate(test):
        hair_bvh=BVHTree.FromPolygons(q.tolist(),trilis,all_triangles=True)
        pairs=hair_bvh.overlap(tail_bvh)
        crossing={i for i,_ in pairs}
        counts.append(len(crossing))
        if crossing:
            all_pairs.extend((frame,i,j) for i,j in sorted(pairs))
            touched=q[tri[list(crossing)]].reshape(-1,3)
            hits.append(dict(frame=frame,pair_count=len(pairs),count=len(crossing),triangles=sorted(crossing),
                             lower=touched.min(0).round(2).tolist(),upper=touched.max(0).round(2).tolist()))
        if frame in (0,30,60,90,120):
            # Upper bound on true clearance. This vertex sample is not the collision test.
            near=min((tail_bvh.find_nearest(p)[3],i) for i,p in enumerate(q))
            minima[frame]=dict(gap_cm=round(near[0],3),index=near[1],xyz=q[near[1]].round(2).tolist())
    pair_path=out/(layer+'-pairs.npy')
    np.save(pair_path,np.asarray(all_pairs,dtype=np.int32).reshape(-1,3))
    assert len(all_pairs)==sum(h['pair_count'] for h in hits)
    row=dict(layer=layer,all_pair_count=len(all_pairs),pairs_file=pair_path.name,counts=counts,particles=len(particles),triangles=len(tri),gravity=section['settings']['gravity'],
             initial=counts[0],final=counts[-1],peak=max(counts),frames_with_hits=len(hits),
             tip_before_cm=float(trace[0,:,2].min()),tip_after_cm=float(trace[-1,:,2].min()),
             vertex_clearance_upper_bound=minima,hits=hits)
    records.append(row)
    print(layer,'rest/final/peak intersections',row['initial'],row['final'],row['peak'],
          'frames with hits',row['frames_with_hits'],'final nearest vertex',minima[120],flush=True)
assert digest(inputs)==hair_hash and digest(e.RUN)==solver_hash
result=dict(version=version,solver='UE4.26 NvCloth CPU, 2s at 60 Hz, stationary head, gravity, cooked constraints, no external colliders. '
            'Frame 0 is bind pose. Each hit counts one physical hair triangle crossing the fixed D tail mesh.',
            sha256=dict(hair=hair_hash,body_blend=digest(outfit),solver=solver_hash),tail_peak_cm=tail_peak,
            pair_file_columns=['frame','hair_triangle','tail_triangle'],
            clear_final=not any(row['final'] for row in records),clear_all=not any(row['peak'] for row in records),
            layers=records)
(out/'tail.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print('Result',out/'tail.json',result['clear_final'],result['clear_all'],flush=True)
if not result['clear_all']: raise RuntimeError('Intersections with the tail, see tail.json')
