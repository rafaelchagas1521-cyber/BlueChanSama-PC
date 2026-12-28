"""Check the V6.8.9 hand silhouettes in both cooked suit variants.

Run in background Blender from the project root after the package reader.
Append -- lateral for 24 additional off-axis poses in lateral.json.
Finger rotations are imposed in centimetre space, not game playback.
"""
from pathlib import Path
import sys
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import *
from body68 import coords
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import numpy as np

refit690='--refit690' in sys.argv
work=root/('build/Hands690' if refit690 else 'build/Hands689')
work.mkdir(exist_ok=True)
src=root/('build/Outfit690' if refit690 else 'build/Outfit689')
b.ops.wm.open_mainfile(filepath=str(src/'D-attachments.blend'))
ob=b.data.objects
hands=ob['Hands'].data
arms=ob['Arms'].data


def check(n,frames=None,sample=None):
    _,_,pos=skeleton('export-'+n,src)
    read=lambda path:json.loads((src/(path+'-'+n+'.json')).read_text())
    if refit690:
        # Cooked sections may change order as material counts change.
        # Check every distal vertex and all eight weights, independent of order.
        def distal(folder):
            xyz=np.fromfile(folder/f'positions-{n}.bin','<f4').reshape(-1,3)
            wt=np.fromfile(folder/f'weights-{n}.bin','u1').reshape(-1,16)
            values=np.column_stack([xyz,wt])[abs(xyz[:,0])>28]
            return values[np.lexsort(values.T[::-1])]
        baseline=distal(root/'build/Outfit689')
        assert len(baseline)>0 and np.array_equal(baseline,distal(src)),n
    raw=read('export')
    names=[node['name'] for node in raw['bones']]
    vertices=np.fromfile(src/f'positions-{n}.bin','<f').reshape(-1,3)
    triangles=np.fromfile(src/f'indices-{n}.bin','<I').reshape(-1,3)
    weights=np.fromfile(src/f'weights-{n}.bin','u1').reshape(len(vertices),8,2)
    # Weld only FBX seams by projecting onto the authored vertex index.
    nail=sorted({j for f in arms.polygons if arms.materials[f.material_index].name==cheek for j in f.vertices})
    assert len(nail)==720
    ref=np.concatenate((coords(hands.vertices),coords(arms.vertices)[nail]))
    count=len(hands.vertices)
    tree=KDTree(len(ref))
    for i,p in enumerate(ref):tree.insert(p,i)
    tree.balance()
    mapping=np.full(len(vertices),-1,dtype=int)
    inverse=np.full(len(ref),-1,dtype=int)
    for i in np.flatnonzero((abs(vertices[:,0])>31)&(vertices[:,2]<102)):
        _,j,d=tree.find(vertices[i])
        if d<.002:
            if inverse[j]!=-1:assert np.array_equal(weights[i],weights[inverse[j]])
            inverse[j]=i
            mapping[i]=j
    assert inverse.min()>=0
    mapped=mapping[triangles]
    skin=mapped[(mapped.min(1)>=0)&(mapped.max(1)<count)]
    caps=mapped[mapped.min(1)>=count]
    assert len(caps)==1400 and len(skin)==len(hands.loop_triangles),(len(caps),len(skin),len(hands.loop_triangles))
    w=weights[inverse]
    p=vertices[inverse].astype(float)
    assert (w[:,:,1].sum(axis=1)==255).all()
    assert np.all(w[:,4:,1]==0)
    keys={names[i] for i in w[:,:,0].ravel() if i}
    assert len([k for k in keys if 'Finger' in k])==30
    assert np.all(w[count:,0,1]==255)
    assert all(names[i].endswith('2') for i in w[count:,0,0])
    assert len(set(w[count:,0,0]))==10

    # Isolate forearm and fabric strictly below the elbow and away from
    # the nails. These are separate surfaces with matching wrist weights.
    near=(vertices[:,2]<105)&(vertices[:,2]>92)&(np.abs(vertices[:,0])>28)&(mapping<0)
    forearm=[]
    cuff=[]
    for sec in read('sections'):
        offset=sec['index']//3
        tri=triangles[offset:offset+sec['triangles']]
        tri=tri[near[tri].all(axis=1)]
        out=forearm if 'Porcelain' in raw['materials'][sec['slot']] else cuff
        out.extend(tri)
    assert len(forearm)>1000 and len(cuff)>1000
    neighbors=np.concatenate((forearm,cuff))
    others,indices=np.unique(neighbors.ravel(),return_inverse=True)
    indices=indices.reshape(-1,3)
    uw=weights[others]
    other_keys={names[i] for i in uw[:,:,0].ravel() if i}
    assert all(k.endswith(('Hand','Forearm')) for k in other_keys)
    def deform(points,bones,keys,transforms):
        q=np.zeros(points.shape)
        for k in keys:
            mat=np.array(transforms[k])
            factor=np.sum((bones[:,:,0]==names.index(k))*bones[:,:,1],axis=1)
            q+=(points@mat[:3,:3].T+mat[:3,3])*(factor[:,None]/255)
        return q

    def rotation(k,angle,axis='Y'):
        pivot=Matrix.Translation(pos[k])
        return pivot@Matrix.Rotation(math.radians(angle),4,axis)@pivot.inverted()
    def test(t):
        # Optional sample tuple for off-axis flexion, spreading and wrist roll.
        tilt=splay=twist=0.
        if isinstance(t,tuple):t,tilt,splay,twist=t
        transforms={}
        for side,sign in (('L',1),('R',-1)):
            prefix='Bip001-'+side+'-'
            transforms[prefix+'Hand']=rotation(prefix+'Hand',sign*(t*50-22) if t is not None else 0)
            if tilt or twist:
                transforms[prefix+'Hand']@=rotation(prefix+'Hand',tilt,'X')@rotation(prefix+'Hand',sign*twist,'Z')
            transforms[prefix+'Forearm']=Matrix.Identity(4)
            for i in range(5):
                k=prefix+'Finger'+str(i)
                u=transforms[prefix+'Hand']
                if splay:u=u@rotation(k,(i-2.5)*splay if i else -splay,'X')
                for s,deg in zip(('','1','2'),((11,14,9) if not i else (33,39,17))):
                    transforms[k+s]=u=u@rotation(k+s,(t or 0)*(sign*deg if i else deg),'Y' if i else 'X')
        q=deform(p,w,keys,transforms)
        near_src=vertices[others].astype(float)
        nearby=deform(near_src,uw,other_keys,transforms)
        if frames is not None:
            frames[t]=(q,near_src,nearby)
        surface=BVHTree.FromPolygons(q,skin,all_triangles=True)
        nails=BVHTree.FromPolygons(q,caps,all_triangles=True)
        nail_hits=nails.overlap(nails)
        moved=pivots(surface,transforms)
        hits=surface.overlap(surface)
        fore=BVHTree.FromPolygons(nearby,indices[:len(forearm)],all_triangles=True)
        garment=BVHTree.FromPolygons(nearby,indices[len(forearm):],all_triangles=True)
        skin_contact=surface.overlap(fore)
        fabric_contact=surface.overlap(garment)
        wrist_depths={}
        for side in ('L','R'):
            joint=pos['Bip001-'+side+'-Hand']
            for key,obj in (('hand',surface),('forearm',fore)):
                wrist_depths[side+'-'+key]=signed_depth(obj,joint)
        contact_sides={np.sign(q[skin[i,0],0]) for i,j in skin_contact}
        before=p[edges[:,0]]-p[edges[:,1]]
        after=q[edges[:,0]]-q[edges[:,1]]
        factors=np.linalg.norm(after,axis=1)/np.linalg.norm(before,axis=1)
        nail_ok=sum(bool(surface.overlap(BVHTree.FromPolygons(q,caps[w[caps[:,0],0,0]==j],all_triangles=True))) for j in np.unique(w[count:,0,0]))
        return dict(self_hits=len(hits),fabric=len(fabric_contact),wrists=len(contact_sides),nails=nail_ok,
                    nail_hits=len(nail_hits),max_pivot_mm=max(moved.values()),
                    wrists_mm=wrist_depths,forearm_cuff=len(fore.overlap(garment)),
                    p99=round(float(np.percentile(factors,99)),4),stretched=int(np.sum(factors>1.5)))
    edges=np.unique(np.sort(np.concatenate((skin[:,[0,1]],skin[:,[1,2]],skin[:,[2,0]])),axis=1),axis=0)
    def signed_depth(mesh,pivot):
        # Signed distance in millimetres. Positive means outside the surface.
        hit,norm,_,d=mesh.find_nearest(pivot)
        return round((-1 if (pivot-hit).dot(norm)<0 else 1)*d*10,3)

    def pivots(mesh,mats=None):
        result={}
        for k in sorted(keys):
            if not 'Finger' in k: continue
            pivot=pos[k] if mats is None else mats[k]@pos[k]
            result[k]=signed_depth(mesh,pivot)
        return result
    pd=pivots(BVHTree.FromPolygons(p,skin,all_triangles=True))
    poses=[None]+[j/20. for j in range(25)]+[1.22]
    results={str(t):test(t) for t in (poses if sample is None else sample)}
    return dict(pivots_mm=pd,outside=sum(x>0 for x in pd.values()),
                edges=len(edges),poses=results,
                hand_sha256=sha256(vertices[inverse].tobytes()+w.tobytes()).hexdigest(),
                wrist_sha256=sha256(vertices[others].tobytes()+uw.tobytes()).hexdigest(),
                max_rest_error_mm=float(np.linalg.norm(p-ref,axis=1).max()*10))


def run_suite(filename,samples=None):
    data={name: check(name,sample=samples) for name in (body,body+'_NoHair')}
    (work/filename).write_text(json.dumps(data,indent=2))
    for name,r in data.items():
        assert len(r['poses'])==(27 if samples is None else 24)
        print(name,'outside',r['outside'],'poses',len(r['poses']),
              'minimum margin in mm',-max(p['max_pivot_mm'] for p in r['poses'].values()))
        assert len(r['pivots_mm'])==30 and max(r['pivots_mm'].values())<0
        assert r['max_rest_error_mm']<.02
        for t,pose in r['poses'].items():
            assert not pose['self_hits'] and not pose['fabric'],(name,t,pose)
            assert pose['max_pivot_mm']<0,(name,t,pose)
            assert max(pose['wrists_mm'].values())<=-1 and pose['forearm_cuff']==0,(name,t,pose)
            assert pose['wrists']==2 and pose['nails']==10 and not pose['nail_hits'],(name,t,pose)
        if samples is None:
            grip=r['poses']['1.0']
            print('Grip',grip)
            assert grip['p99']<1.32
            assert grip['stretched']<120
    print(filename,'both suits passed',flush=True)


if __name__=='__main__':
    run_suite('validation.json')
    if 'lateral' in sys.argv or '--lateral' in sys.argv:
        # Grip fraction, wrist X rotation, finger separation, wrist Z rotation.
        side_poses=[(t,r,s,l) for t in (0.,.5,1.) for r in (-9,9)
                    for s in (0,2.) for l in (-6,6)]
        run_suite('lateral.json',side_poses)