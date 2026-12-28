"""Check the D 690 stocking fit using exported locations and bone weights.
Run with Blender from the project root after reading both cooked variants.
"""
from pathlib import Path
import sys
import hashlib

sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import dress
from geometry import *
from joints689_check import read, moving_weights, array

src = root/'build/Outfit690'
dest = root/'build/Boots690'
angles = (-32,-25,0,25,32)


def references():
    """Label the individual boot and stocking components in the D scene."""
    dress.lower()
    regions = {}
    for name,count in [('Boots',192),('Legs',111)]:
        mesh = b.data.objects[name].data
        points = array(mesh.vertices,'co',dtype=np.float32)
        groups = D[name][-1]
        assert len(points)>groups[-1][1]
        for offset,side in [(0,'R'),(count,'L')]:
            def group_points(i):
                a,c,_ = groups[offset+i]
                return points[a:c]
            if name=='Legs':
                regions['Hose'+side] = tulle,group_points(1)
            else:
                regions['Upper'+side] = onyx,group_points(99)
                regions['Tongue'+side] = onyx,group_points(191)
                regions['Cord'+side] = gold,np.concatenate([group_points(i) for i in range(164,191,2)])
    return regions


def read_faces(name,regions):
    # Resolve the exact cooked triangles by material and position. Multiple
    # vertices at UV seams must follow the same bone and quantized weight.
    raw = read(src,'export-'+name)
    def binary(kind,dtype):
        return np.fromfile(src/f'{kind}-{name}.bin',dtype)
    xyz = binary('positions','<f4').reshape(-1,3)
    tris = binary('indices','<u4').reshape(-1,3)
    skin = binary('weights','u1').reshape(len(xyz),8,2)
    sections = read(src,'sections-'+name)
    components = {}
    for material in (tulle,onyx,gold):
        faces = []
        for sec in sections:
            key = raw['materials'][sec['slot']].split('.')[-1].rstrip("'")[3:]
            if key==material:
                i = sec['index']//3
                faces.extend(tris[i:i+sec['triangles']])
        faces = np.asarray(faces)
        pool = np.unique(faces)
        pool = pool[(xyz[pool,2]<=72.1)&(np.abs(xyz[pool,0])<22)]
        for label,(slot,ref) in regions.items():
            if slot!=material:continue
            kd = KDTree(len(ref))
            for i,p in enumerate(ref):kd.insert(p,i)
            kd.balance()
            indices = np.full(len(xyz),-1,dtype=int)
            for i in pool:
                _,target,error = kd.find(xyz[i])
                if error<.001:indices[i] = target
            ix = pool[indices[pool]>=0]
            original,first = np.unique(indices[ix],return_index=True)
            assert len(original)==len(ref),(name,label,len(original),len(ref))
            remap = ix[first]
            assert np.array_equal(skin[ix],skin[remap[indices[ix]]]),(label,'split weight')
            local = indices[faces]
            local = local[local.min(axis=1)>=0]
            assert len(local)>0 and np.all(skin[remap,:,1].sum(axis=1)==255)
            components[label] = xyz[remap].astype(float),skin[remap],local
    return components


def audit(side,nodes,positions,parts):
    key = 'Bip001-'+side+'-Foot'
    pivot = positions[key]
    axis = (pivot-positions['Bip001-'+side+'-Calf']).cross(V((0,1,0))).normalized()
    moving = moving_weights(nodes,key)
    measures = []
    for angle in angles:
        rotation = np.asarray(Matrix.Rotation(math.radians(angle),3,axis))
        def skin(label):
            xyz,w,tris = parts[label+side]
            u = xyz-np.asarray(pivot)
            influence = (moving[w[:,:,0]]*w[:,:,1]).sum(axis=1)/255.
            return xyz+(u@rotation.T-u)*influence[:,None],tris

        upper,ut = skin('Upper')
        stocking,st = skin('Hose')
        tongue,tt = skin('Tongue')
        cords,_ = skin('Cord')
        # The flat top cap intentionally closes around the leg. Only the
        # sidewall and not that horizontal face must clear the stocking.
        leather = ut[~np.all(upper[ut,2]>28.67,axis=1)]
        inside = st[np.min(stocking[st,2],axis=1)<29]
        shell = BVHTree.FromPolygons(upper,leather,all_triangles=True)
        hose = BVHTree.FromPolygons(stocking,inside,all_triangles=True)
        flap = BVHTree.FromPolygons(tongue,tt,all_triangles=True)
        collisions = len(shell.overlap(hose))
        clearance = min(shell.find_nearest(p)[3] for p in stocking[stocking[:,2]<28.67])
        mids = cords.reshape(14,7,7,3).mean(axis=2)[:,1:-1].reshape(-1,3)
        # Insertion points are recessed by design. Test every intermediate
        # section of the 14 gold cords against both leather layers.
        distances = []
        for p in mids:
            for layer in [flap,shell]:
                q,n,_,_ = layer.find_nearest(p)
                distances.append(n.dot(V(p)-q))
        measures.append(dict(angle=angle,wall_contacts=collisions,
                             min_stocking_sample_mm=round(10*clearance,3),
                             min_lace_axis_mm=round(10*min(distances),3)))
        assert collisions==0 and clearance>.25 and min(distances)>.035,(side,measures[-1])
    return measures


def main():
    dest.mkdir(exist_ok=True)
    scene = src/'D-attachments.blend'
    b.ops.wm.open_mainfile(filepath=str(scene))
    spec = read(src,'exports')
    assert spec['fit']=='690'
    regions = references()
    checks = {}
    for part in spec['parts']:
        name = part['name']
        nodes,_,positions = skeleton('export-'+name,src)
        parts = read_faces(name,regions)
        checks[name] = {s:audit(s,nodes,positions,parts) for s in 'LR'}
    assert set(checks)=={body,body+'_NoHair'}
    report = dict(version='690',scene_sha256=hashlib.sha256(scene.read_bytes()).hexdigest(),
                  variants=checks,cords_per_boot=14,ankle_tests=len(angles)*4)
    (dest/'check690.json').write_text(json.dumps(report,indent=2))
    print('D 690 boot fit',report)


if __name__=='__main__':
    main()
