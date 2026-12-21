"""Controlled CPU NvCloth A/B test of the actual cooked D particles.

Run dragon/elbow684.ps1. The head is stationary to isolate the effect of the
arms; the shoulders drive alternating synthetic arm swings. The game resolves
its own attach-parent component, animation and LOD. We check the collision tags
separately and feed capsule proxies directly to the local UE4.26 solver.
"""
import sys
import hashlib
import json
import os
import struct
import subprocess
from pathlib import Path

import numpy as np
from sprint_profile import PROBE, ROOT

VERSION = '687' if '--arc' in sys.argv else '686' if '--drape' in sys.argv else '685' if '--hip' in sys.argv else '684'
OUT = ROOT/('build/Collision'+VERSION)
HAIR = ROOT/('build/Flux'+VERSION)
RUN = OUT/'elbow684.exe'
PROFILE = r"""
$game = [CUE4Parse.FileProvider.DefaultFileProvider]::new($env:D_CONTACT_GAME,[IO.SearchOption]::TopDirectoryOnly,$v,[StringComparer]::OrdinalIgnoreCase)
try {
    $game.Initialize()
    [void]$game.Mount()
    $game.MappingsContainer=$p.MappingsContainer
    $ids='CH_P_EVE_01/Eve01_Mes_PhysicsAsset','CH_P_EVE_09/CH_P_EVE_09_Physics','CH_P_EVE_09/CH_P_EVE_09_NoHair_PhysicsAsset'
    foreach ($id in $ids) {
        $allBodies=$game.LoadPackage('SB/Content/Art/Character/PC/'+$id+'.uasset').ExportsLazy.Value
        foreach ($entry in $allBodies) {
            if ($entry.ExportType -ne 'SkeletalBodySetup') {continue}
            $bone=$entry.Properties.Where({$_.Name -eq 'BoneName'}).Tag.Value.ToString()
            if ($bone -notmatch '^Bip001-[LR]-(UpperArm|Forearm)$') {continue}
            $s=([Newtonsoft.Json.JsonConvert]::SerializeObject($entry) | ConvertFrom-Json -AsHashtable).Properties.AggGeom.SphylElems
            if ($s.Count -ne 1) {throw 'Unexpected capsule profile.'}
            @{id=$id;bone=$bone;radius=$s[0].Radius;length=$s[0].Length;mid=-$s[0].Center.Y} | ConvertTo-Json -Compress
        }
    }
} finally { $game.Dispose() }
"""


def read(folder,name):
    return json.loads((folder/(name+'.json')).read_text(encoding='utf-8-sig'))


def landmarks(folder):
    # Resolve the body rig in the same X/right, Y/back, Z/up cm frame as D.
    data = read(folder, 'export-CH_P_EVE_09_NoHair')
    frames = []
    joints = {}
    for bone in data['bones']:
        q = np.array([bone['rot'][c] for c in 'XYZW'])
        x,y,z,w = q / np.linalg.norm(q)
        skew = np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
        local = np.eye(4)
        local[:3,:3] = (np.eye(3)+2*(w*skew+skew@skew)) @ np.diag([bone['scale'][c] for c in 'XYZ'])
        local[:3,3] = [bone['pos'][c] for c in 'XYZ']
        parent = bone['parent']
        world = local if parent < 0 else frames[parent]@local
        frames.append(world)
        joints[bone['name']] = np.array([-world[1,3],-world[0,3],world[2,3]])
    return joints


def capsules(joints, measures, spread, f):
    # 24 cm arm length from rig. Extend/retract in the sagittal plane at
    # 3.2 steps/sec with an 84 deg elbow bend and a short settling interval.
    t = np.maximum(f/60-.35,0.)
    stride = np.sin(2*np.pi*1.6*t)*np.minimum(1.,4*t)
    result = []
    for side,sign in [('L',1),('R',-1)]:
        prefix='Bip001-'+side+'-'
        upper,fore,hand = [joints[prefix+k] for k in ('UpperArm','Forearm','Hand')]
        pivot = np.broadcast_to(upper,(len(t),3))
        swing = np.deg2rad(47*sign*stride)
        for key,segment,angle,dx in [
            ('UpperArm',fore-upper,swing,spread),('Forearm',hand-fore,swing-np.deg2rad(84),1.2)
        ]:
            distance = np.linalg.norm(segment)
            assert 22 < distance < 26
            plane = np.sqrt(distance**2-dx**2)
            axis = np.column_stack((np.full(len(t),sign*dx),plane*np.sin(angle),-plane*np.cos(angle)))/distance
            # Centreline approximation, using the measured radius, span and
            # axial centre. Omit any extra hand, tapered or garment shapes.
            r,span,mid = measures[prefix+key]
            for end in (-.5,.5):
                pos = pivot + axis*(mid+end*span)
                result.append(np.column_stack((pos,np.full(len(t),r))))
            pivot = pivot + axis*distance
    return np.ascontiguousarray(np.stack(result,axis=1),dtype='<f')


def separation(data,particles,inv):
    # UE4.26 NvCloth keeps the separation sphere offset along the
    # skinned normals (ClothingSimulationNv.cpp). Here the head is still.
    maps={int(m['Key']):np.asarray(m['Value']['Values']) for m in data['WeightMaps']}
    if not maps.get(3,np.empty(0)).size:return None
    assert len(maps[2])==len(maps[3])==len(particles)
    assert (maps[3]>=0).all() and (maps[2]>=maps[3]).all()
    directions=np.array([[v['X'],-v['Y'],v['Z']] for v in data['Normals']])@inv[:3,:3].T
    centers=particles[:,:3]-directions*maps[2][:,None]
    return np.ascontiguousarray(np.column_stack((centers,maps[3])),dtype='<f')


def solver(data,cfg,particles,motion,caps,backstop=None):
    n=len(particles)
    indices=np.array(data['Indices'],'<u4')
    assert indices.size%3==0 and indices.max()<n
    gravity=cfg['gravity']
    damping=cfg['damping'][0]
    assert cfg['damping']==[damping]*3 and cfg['shear']==[.1]*3
    assert n<=16000
    flag=65536 if backstop is not None else 0
    header=struct.pack('<4I6f',n+flag,indices.size//3,len(caps),caps.shape[1]//2,
                       gravity,damping,cfg['solverHz'],cfg['stiffnessHz'],cfg['thickness'],cfg['shear'][0])
    if motion.ndim==3:
        assert motion.shape==(len(caps),n,4) and backstop.shape==motion.shape
        assert motion.dtype==backstop.dtype==np.dtype('<f')
        frames=b''.join(m.tobytes()+s.tobytes()+row.tobytes() for m,s,row in zip(motion,backstop,caps))
    else:
        static=motion.tobytes()+(backstop.tobytes() if backstop is not None else b'')
        frames=b''.join(static+row.tobytes() for row in caps)
    output=subprocess.check_output([str(RUN)],input=header+particles.tobytes()+indices.tobytes()+frames,
                                   cwd=OUT)
    xyz=np.frombuffer(output,'<f').reshape(len(caps),n,4)[:,:,:3]
    assert np.isfinite(xyz).all()
    return xyz


def signed_distance(xyz,spheres):
    values=[]
    for a,b in zip(spheres[:,::2].transpose(1,0,2),spheres[:,1::2].transpose(1,0,2)):
        axis=(b[:,:3]-a[:,:3])[:,None,:]
        off=xyz-a[:,None,:3]
        d=(axis*off).sum(-1)/(axis*axis).sum(-1)
        delta=off-axis*np.clip(d,0,1)[:,:,None]
        values.append(np.linalg.norm(delta,axis=2)-a[:,None,3])
    return np.minimum.reduce(values)



def triangle_contact(xyz,tri,spheres):
    # Capsule/triangle distance. Clipping can occur between the particles,
    # so test all edges, endpoint projections and segment-face crossings.
    def dot(x,y):
        return np.einsum('ij,ij->i',x,y)

    tri=tri.reshape(-1,3)
    count=0
    depth=0.
    for q,frame in zip(xyz,spheres):
        mesh=q[tri]
        lo=np.minimum(np.minimum(mesh[:,0],mesh[:,1]),mesh[:,2])
        hi=np.maximum(np.maximum(mesh[:,0],mesh[:,1]),mesh[:,2])
        hits=np.zeros(len(tri),bool)
        for p,r in zip(frame[::2],frame[1::2]):
            a,b=p[:3],r[:3]
            radius=p[3]
            selected=np.where(((hi>=np.minimum(a,b)-radius)&(lo<=np.maximum(a,b)+radius)).all(axis=1))[0]
            if not len(selected):
                continue
            v=mesh[selected].astype(np.float64)
            a=np.broadcast_to(a,v[:,0].shape).astype(np.float64)
            b=np.broadcast_to(b,a.shape).astype(np.float64)
            axis=b-a
            edges=np.roll(v,-1,axis=1)-v
            norm=np.cross(edges[:,0],edges[:,1])
            norm/=np.maximum(np.linalg.norm(norm,axis=1),1e-18)[:,None]
            h0=dot(norm,a-v[:,0])
            h1=dot(norm,b-v[:,0])
            t=np.divide(-h0,h1-h0,out=np.zeros_like(h0),where=abs(h1-h0)>1e-10).clip(0,1)
            point=a+t[:,None]*axis
            inside=np.ones(len(v),bool)
            best=np.full(len(v),np.inf)
            length2=dot(axis,axis)
            for j in range(3):
                e=edges[:,j]
                o=a-v[:,j]
                inside &= dot(norm,np.cross(e,point-v[:,j]))>=0
                ee=np.maximum(dot(e,e),1e-12)
                xe=dot(axis,e)
                oe=dot(o,e)
                ox=dot(o,axis)
                det=length2*ee-xe*xe
                k=np.divide(xe*oe-ee*ox,det,out=np.zeros_like(ee),where=det>1e-10).clip(0,1)
                u=((oe+xe*k)/ee).clip(0,1)
                k=((xe*u-ox)/length2).clip(0,1)
                d=o+k[:,None]*axis-u[:,None]*e
                best=np.minimum(best,dot(d,d))
            best[inside]=np.minimum(best[inside],(h0+t*(h1-h0))[inside]**2)
            hits[selected] |= best < radius**2
            depth=max(depth,radius-np.sqrt(best.min()))
        count+=int(hits.sum())
    return count,round(float(depth),4)

def trial():
    if not __debug__:
        raise RuntimeError('Verification requires Python assertions')
    report=read(HAIR,'layers')
    assert report['ok'] and len(report['layers'])==3
    outfit=ROOT/'build/Outfit684'
    joints=landmarks(outfit)
    paths=HAIR/'Stage/WindowsNoEditor/SB/Content/Paks'
    # Include only the local arm dimensions. Cross-check all three potential
    # parent profiles including the standard EVE component override.
    probe=PROBE.replace('    foreach ($obj in $all)',PROFILE+'\n    foreach ($obj in $all)')
    assert PROFILE in probe and len(report['layers'])==3
    env=dict(os.environ,DFLOW_STAGE=str(paths))
    lines=subprocess.check_output(['pwsh','-NoProfile','-NonInteractive','-Command',probe],
                                  cwd=ROOT,env=env,text=True,encoding='utf-8').splitlines()
    cloth={}
    samples={}
    for val in map(json.loads,lines):
        if 'bone' in val:
            samples.setdefault(val['id'],{})[val['bone']]=[val['radius'],val['length'],val['mid']]
        else:
            cloth[val['Name']]=val['Properties']
    assert len(samples)==3
    measured=list(samples.values())[0]
    for table in samples.values():
        assert len(table)==4 and all(np.allclose(table[k],measured[k],atol=.01) for k in table)
    inv=np.linalg.inv(read(HAIR,'exports')['hair_space'])
    f=np.arange(121)
    rec=[]
    all_particles=0
    inputs={name:hashlib.sha256(src.read_bytes()).hexdigest() for name,src in [
        ('body',outfit/'Stage/WindowsNoEditor/SB/Content/Paks/pakchunk8242-WindowsNoEditor.ucas'),
        ('hair',paths/'pakchunk8245-WindowsNoEditor.ucas')]}
    for section in report['layers']:
        props=cloth[section['asset']]
        master=props['UsedMasterBoneIndices']
        assert props['bUseAttachParentCollisions'] is True and not any(master)
        assert len(master)==len(props['UsedBoneIndices'])==len(props['UsedBoneNames'])
        data=props['LodData'][0]['PhysicalMeshData']
        verts=np.array([[v['X'],-v['Y'],v['Z'],1.] for v in data['Vertices']])@inv.T
        n=len(verts)
        all_particles+=n
        particles=np.asarray(verts,dtype='<f',order='C')
        particles[:,3]=data['InverseMasses']
        motion=particles.copy()
        motion[:,3]=next(m['Value']['Values'] for m in data['WeightMaps'] if int(m['Key'])==1)
        assert (motion[:,3]==0).sum()==data['NumFixedVerts'] and (particles[:,3]>=0).all()
        settings=section['settings']
        shield=separation(data,particles,inv)
        if VERSION in ('685','686','687'):
            assert shield is not None and np.isclose(shield[:,3].max(),200. if VERSION in ('686','687') else 72.)
        free=solver(data,settings,particles,motion,np.zeros((len(f),0,4),dtype='<f'),shield)
        for spread in (5.5,6.,6.5,7.,7.5,8.):
            sweep=capsules(joints,measured,spread,f)
            contact=solver(data,settings,particles,motion,sweep,shield)
            d0=signed_distance(free,sweep)
            d1=signed_distance(contact,sweep)
            delta=np.linalg.norm(contact-free,axis=2)
            faces,penetration=triangle_contact(contact,np.array(data['Indices']),sweep)
            side={}
            for i,name in enumerate(('L','R')):
                arm=sweep[:,i*4:i*4+4]
                mask=signed_distance(free,arm)<0
                side[name]=[int(mask.sum()),int((signed_distance(contact,arm)<0).sum())]
            row=dict(layer=section['name'],spread_cm=spread,particles=n,triangles=len(data['Indices'])//3,
                     thickness_cm=settings['thickness'],solver_hz=settings['solverHz'],
                     penetrations_without=int((d0<0).sum()),penetrations_with=int((d1<0).sum()),
                     peak_depth_without_cm=round(float(max(0,-d0.min())),3),
                     peak_depth_with_cm=round(float(max(0,-d1.min())),3),
                     triangle_hits_with=faces,triangle_peak_cm=penetration,
                     per_arm=side,displaced_gt_1cm=int((delta.max(axis=0)>1).sum()))
            rec.append(row)
            print(section['name'],spread,'cm, no contact / contact / triangles',row['penetrations_without'],
                  row['penetrations_with'],row['triangle_hits_with'],flush=True)
    final=dict(method='UE4.26 NvCloth CPU, head stationary. Synthetic alternating elbow sweep with and without arm capsules. '
                      'Counts are particle-frame samples inside unpadded arm capsules, with separate physical triangle checks. '
                      'Tests direct solver input independently of the game attach-parent path, LOD, gravity changes, Kawaii and animation.',
               sha256=inputs,particles=all_particles,frame_rate=60,frames_per_case=len(f),steps_per_second=3.2,
               rig=outfit.name,hair=HAIR.name,arm_profiles=len(samples),layers_with_parent_flag=len(cloth),cases=rec)
    final['total_without']=sum(r['penetrations_without'] for r in rec)
    final['total_with']=sum(r['penetrations_with'] for r in rec)
    final['total_triangles_with']=sum(r['triangle_hits_with'] for r in rec)
    # The asymmetric fall can clear the far arm even without contact at
    # larger spreads. Keep the tight two-arm control on every layer, require
    # a live control at every spread, and test both arms in every case.
    tight=[r for r in rec if r['spread_cm']==5.5]
    final['both_arms_exercised']=len(tight)==3 and all(
        all(pair[0]>0 for pair in r['per_arm'].values()) for r in tight)
    final['passed']=len(rec)==18 and final['both_arms_exercised'] and all(
        r['penetrations_with']==0 and r['triangle_hits_with']==0 and r['displaced_gt_1cm']>0
        and r['penetrations_without']>0 and all(pair[1]==0 and (VERSION=='687' or pair[0]>0)
                                               for pair in r['per_arm'].values()) for r in rec)
    (OUT/f'elbow{VERSION}.json').write_text(json.dumps(final,indent=2),encoding='utf-8')
    assert final['passed'], f'Contact test failed, see elbow{VERSION}.json'
    print('Particle-frame intersects without and with arm capsules',final['total_without'],final['total_with'])


if __name__=='__main__':
    trial()
