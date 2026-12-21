"""Bake the approved clothed study at 100%, only on the dedicated body build."""
from pathlib import Path
import bpy as b
import numpy as np

STUDY=Path(__file__).resolve().parents[1]/'build/BodyStudy67/D-estudo.blend'
MOVING=('Torso','Arms','Legs','Corsetry','Skirt')
LOCKED=('Hands','Boots','Tail')

def coords(vertices):
    p=np.empty((len(vertices),3),dtype=np.float32)
    vertices.foreach_get('co',p.ravel())
    return p

def approved():
    # Link only for reading arrays. Keep the drivers, study materials and
    # other dependencies out of the saved assembly and FBX.
    assert STUDY.is_file(),STUDY
    assert all(Path(b.path.abspath(lib.filepath)).resolve()!=STUDY for lib in b.data.libraries)
    with b.data.libraries.load(str(STUDY),link=True) as (src,dst):
        assert set(MOVING)<=set(src.objects)
        dst.objects=list(MOVING)
    library=dst.objects[0].library
    assert library is not None
    try:
        result={}
        for ob in dst.objects:
            keys=ob.data.shape_keys.key_blocks
            assert len(keys)==2 and keys[1].name=='D • estudo EVE'
            old=coords(keys[0].data)
            new=coords(keys[1].data)
            assert np.isfinite(new).all() and np.any(new!=old),ob.name
            same=(old[:,2]>=147)|(old[:,2]<=30)
            assert np.array_equal(old[same],new[same]),ob.name
            result[ob.name]=(old,new)
        assert set(result)==set(MOVING)
        return result
    finally:
        b.data.batch_remove(ids=[library])

def recessed(name,points):
    if name!='Torso':return points
    p=points.copy()
    # Mirror the existing face6 neck recess for validation only.
    for i in np.flatnonzero(points[:,2]>147.1):
        x,y,z=map(float,points[i])
        t=min(1,(z-147.1)/2.83)
        t=t*t*(3-2*t)
        p[i]=(x*(1-.51*t),(y-.42)*(1-.52*t)+.42-.58*t,z-max(z-150,0)*.677)
    return p

def apply(objects):
    targets=approved()
    for name,(old,new) in targets.items():
        mesh=objects[name].data
        assert mesh.shape_keys is None
        assert np.array_equal(coords(mesh.vertices),recessed(name,old)),(name,'Unexpected source or neck')
    for name,(old,new) in targets.items():
        mesh=objects[name].data
        p=coords(mesh.vertices)
        change=np.any(old!=new,axis=1)
        p[change]=new[change]
        mesh.vertices.foreach_set('co',p.ravel())
        mesh.update()
        print('Body68',name,int(change.sum()),'vertices at full study strength')
    b.context.view_layer.update()

def validate(objs,refs):
    from mathutils.bvhtree import BVHTree
    targets=approved()
    graph=b.context.evaluated_depsgraph_get()
    surfaces={}
    for n in MOVING+LOCKED:
        original=coords(refs[n].data.vertices)
        if n in targets:
            old,new=targets[n]
            assert np.array_equal(original,old),(n,'Study source changed')
            expected=recessed(n,new)
        else:
            expected=original
        current=coords(objs[n].data.vertices)
        assert np.array_equal(current,expected),(n,'Body68 mismatch')
        surfaces[n]=BVHTree.FromObject(objs[n],graph)
    checks={}
    for a,c,contact in [('Arms','Hands',True),('Torso','Hands',True),('Legs','Boots',True),
                        ('Tail','Skirt',True),('Skirt','Corsetry',True),('Skirt','Legs',False),
                        ('Tail','Legs',False),('Tail','Corsetry',False)]:
        count=len(surfaces[a].overlap(surfaces[c]))
        assert bool(count)==contact,(a,c,count)
        checks[a+'-'+c]=count
    print('Body68 full study, original neck recess and fixed hands, boots and tail PASS',checks)
    return checks
