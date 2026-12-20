"""Join and smooth only the skin volumes before binding or UV baking."""
from geometry import *
import bmesh

def fuse(ob,voxel,hand=False):
    b.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    b.context.view_layer.objects.active=ob
    ob.data.remesh_voxel_size=voxel
    ob.data.remesh_voxel_adaptivity=0
    ob.data.use_remesh_preserve_volume=True
    if 'FINISHED' not in b.ops.object.voxel_remesh():raise RuntimeError(ob.name)
    me=ob.data
    bm=bmesh.new()
    bm.from_mesh(me)
    vs=list(bm.verts)
    def soften(verts,n):
        for _ in range(n):
            bmesh.ops.smooth_vert(bm,verts=verts,factor=.67,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    soften(vs,4 if hand else 6)
    if not hand:
        # Blend the collarbone and shoulder junction, retaining the fitted edge below.
        soften([v for v in vs if v.co.z>135.44 and abs(v.co.x)<18.65],12)
        soften([v for v in vs if 137<v.co.z<145.95 and v.co.y<0 and abs(v.co.x)<14],13)
        for v in vs:
            x,y,z=v.co
            f=smooth((-y-1.9)/3.96)
            a=abs(x)
            # The clavicle starts beside the suprasternal notch and tapers near the shoulder.
            ridge=143.71+.113*a+.47*sin(a*.398)
            v.co.y+=f*(.29*bell(x,1.3)*bell(z-144.28,.657)
                       -.211*bell(z-ridge,.46)*bell(a-5.97,3.27)
                       +.12*bell(z-ridge+.81,.55)*bell(a-6.31,3.69))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(b.data.materials[skin])
    for f in me.polygons:
        f.material_index=0
        f.use_smooth=True
    uv=me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    # Cylindrical projection with a rear seam. Each loop can cross U=1.
    coords=[]
    for v in me.vertices:
        x,y,z=v.co
        m=(x-(38 if x>0 else -38)) if hand else x
        coords.append((.5+atan2(m,-y-2 if hand else -y)/TAU,(z-78)/84))
    for f in me.polygons:
        values=[coords[i] for i in f.vertices]
        seam=max(v[0] for v in values)-min(v[0] for v in values)>.5
        for k,(u,v) in zip(f.loop_indices,values):
            uv.data[k].uv=(u+int(seam and u<.5),v)
    me.update()
    assert not me.validate(verbose=True)
    print('FUSED',ob.name,len(me.vertices),len(me.polygons))
    D[ob.name][-1][:]=[(0,len(me.vertices),'palm' if hand else 'upper')]

def finish(objects):
    fuse(objects['Torso'],.341)
    fuse(objects['Hands'],.137,True)
