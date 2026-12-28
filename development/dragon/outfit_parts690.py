"""Assembly utilities for the 690 outfit. Existing UVs and rigid fittings stay intact."""
from geometry import *
import numpy as np
from body68 import coords
from outfit684 import fade
import binding

def append_geometry(ob,key):
    # Preserve the existing topology, UV seams, material order and rig ranges.
    old=ob.data
    v,f,u,m,ranges=D.pop(key)
    offset=len(old.vertices)
    mesh=b.data.meshes.new(key)
    mesh.from_pydata([tuple(q.co) for q in old.vertices]+v,[],
        [tuple(poly.vertices) for poly in old.polygons]+[tuple(j+offset for j in poly) for poly in f])
    for mat in old.materials:mesh.materials.append(mat)
    for mat in dict.fromkeys(m):
        if mat not in mesh.materials.keys():mesh.materials.append(b.data.materials[mat])
    slots=mesh.materials.keys()
    ids=[p.material_index for p in old.polygons]+[slots.index(k) for k in m]
    mesh.polygons.foreach_set('material_index',np.array(ids,dtype='i'))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(ids),dtype=bool))
    uv=mesh.uv_layers.new(name=old.uv_layers.active.name)
    data=[tuple(q.uv) for q in old.uv_layers.active.data]+u
    uv.data.foreach_set('uv',np.array(data,dtype='f').ravel())
    mesh.update()
    assert not mesh.validate(verbose=True)
    D[ob.name][-1].extend((a+offset,c+offset,k) for a,c,k in ranges)
    ob.data=mesh
    if not old.users:b.data.meshes.remove(old)

def raise_waist(objects):
    # Keep the tail keeper and the bottom hem at their original stations.
    # The point of the bodice and the front skirt tab move up together.
    for name in ('Corsetry','Skirt'):
        mesh=objects[name].data
        points=coords(mesh.vertices)
        x,y,z=points.astype(float).T
        lift=(4.65-2.3*fade(y,2,13))*(1-fade(z,106,125.3))
        if name=='Skirt':
            lift*=fade(z,82,104)
            lift[D['Skirt'][-1][-2][0]:]=0
        points[:,2]+=lift
        mesh.vertices.foreach_set('co',points.ravel())
        mesh.update()
    # Lock the lower stays and the waist opening to the same pelvic anchor.
    standard=binding.bind_weights
    def waistband(tag,p):
        if tag=='waist690' or (tag=='torso' and p.z<117):
            return binding.mix({'Bip001-Pelvis':1.},standard('torso',p),smooth((p.z-111.)/6.))
        return standard(tag,p)
    binding.bind_weights=waistband
    b.context.view_layer.update()
