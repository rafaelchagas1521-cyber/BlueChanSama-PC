"""Offline quality gate for D V6.8.3. Uses cooked triangles and normalized weights."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from geometry import *
from body68 import coords
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import dress
source=root/'build/face6'
work=root/'build/Outfit683'
def read(folder,key):return json.loads((folder/(key+'.json')).read_text())
b.ops.wm.open_mainfile(filepath=str(work/'D-attachments.blend'))
spec=read(work,'exports')
assert spec['fit']=='683'
dress.create()
objects={n:b.data.objects[n] for n in spec['outfit']}
with b.data.libraries.load(str(source/'D-attachments.blend'),link=True) as (src,dst):
    dst.objects=list(spec['outfit'])
for prev in dst.objects:
    obj=objects[prev.name]
    a=coords(prev.data.vertices)
    c=coords(obj.data.vertices)
    if prev.name=='Corsetry':
        changed=np.any(a!=c,axis=1)
        count=int(changed.sum())
        assert count>10000 and not changed[17166:].any()
        old=a.copy()
        new=c.copy()
    else:assert np.array_equal(a,c),prev.name
print('Garment vertices refitted',count,'all V6.8 body vertices and lower garment unchanged')
ranges=D['Corsetry'][-1]
def sub(n):
    a,c,_=ranges[n]
    return np.arange(a,c)
def load(part):
    n=part['name']
    data=read(work,'export-'+n); prior=read(source,'export-'+n)
    for f in ('path','skeleton','materials','bones'):assert data[f]==prior[f],(n,f)
    nodes=data['bones']
    assert len(nodes)==part['bones']
    p=np.fromfile(work/f'positions-{n}.bin','<f').reshape(-1,3)
    t=np.fromfile(work/f'indices-{n}.bin','<I').reshape(-1,3)
    w=np.fromfile(work/f'weights-{n}.bin','u1').reshape(len(p),8,2)
    assert np.isfinite(p).all() and np.all(w[:,:,1].sum(1)==255)
    assert w[:,:,0].max()<len(nodes) and not w[:,4:,1].any()
    skin=[]
    active=defaultdict(int)
    names=np.array([node['name'] for node in nodes])
    for sec in read(work,'sections-'+n):
        key=data['materials'][sec['slot']].split('.')[-1].rstrip("'")[3:]
        active[key]+=sec['triangles']
        j=sec['index']//3
        tri=t[j:j+sec['triangles']]
        assert tri.min()>=sec['first'] and tri.max()<sec['first']+sec['vertices']
        if key=='Porcelain':
            skin.extend(tri[np.max(p[tri,2],1)>121])
    assert active.keys()==part['triangles'].keys() and sum(active.values())==len(t)
    for k,m in part['triangles'].items():assert 0<=m-active[k]<.01*m,(n,k)
    print('Cooked',n,len(p),'vertices',len(nodes),'bones, slots and bind transforms compared with V6.8')
    # Resolve section-local indices to the same names on both skeletons.
    weighted={}
    for i in np.unique(w[:,:,0]):
        if not i:continue
        weighted[names[i]]=np.sum((w[:,:,0]==i)*w[:,:,1],1)
    return p.astype(float),np.array(skin),weighted
p,skin,weights=load(spec['parts'][0])
p2,skin2,weights2=load(spec['parts'][1])
assert np.array_equal(p,p2) and np.array_equal(skin,skin2)
assert weights.keys()==weights2.keys()
for k in weights:
    assert np.array_equal(weights[k],weights2[k]),k
# Match the edited sections to the actual cooked vertex set (FBX can split seams).
kd=KDTree(len(p))
for i,q in enumerate(p):kd.insert(q,i)
kd.balance()
clothing=np.array([kd.find(q)[1] for q in new])
err=np.linalg.norm(p[clothing]-new,axis=1)
assert err.max()<.01,err.max()
print("Corsetry source-to-cooked maximum deviation in cm",err.max())
def panel(n):
    j=sub(n).reshape(-1,48)
    return np.concatenate((j[11:,:17].ravel(),j[11:,40:].ravel()))
# Exclude the inner seam, deliberately turned into the central bridge.
def visible(j):
    return j[np.abs(new[j,0])>.98]
checks={
    "straps":np.concatenate([sub(i) for i in (27,28,29,30)]),
    "cup_side":np.concatenate([sub(i).reshape(-1,48)[12:,7:17].ravel() for i in (31,114)]),
    "cup_front":visible(np.concatenate([panel(i) for i in (31,114)])),
    "rim":visible(np.concatenate([sub(i) for i in (108,191)])),
    "scallops":visible(np.concatenate([sub(i) for i in (*range(36,108,8),*range(119,191,8))])),
}
def evaluate(q,surface):
    # Use a normal-facing signed distance on the actual triangulation.
    def distance(p):
        hit,n,f,d=surface.find_nearest(p)
        return d if (V(p)-hit).dot(n)>0 else -d
    result={}
    for name,j in checks.items():
        a=np.array([distance(p) for p in q[j]])
        result[name]={'min_mm':round(float(a.min()*10),3),'below':int((a<0).sum()),'count':len(j)}
    return result
def rotate(points,bone,rx,ry,rz):
    pivot=pos[bone]
    m=Matrix.Translation(pivot)
    mat=m@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Rotation(math.radians(ry),4,'Y')@Matrix.Rotation(math.radians(rx),4,'X')@m.inverted()
    matrix=np.array(mat)
    return points@matrix[:3,:3].T+matrix[:3,3]
def pose(arm,neck,swing):
    q=p.copy()
    changes={'Bip001-Neck':(neck,0,neck)}
    for s,tag in [(1,'L'),(-1,'R')]:
        key='Bip001-'+tag+'-'
        changes[key+'UpperArm']=(s*arm,s*swing,0)
        changes[key+'Clavicle']=(s*arm*.12,s*swing*.18,s*arm*.14)
    for key,angles in changes.items():
        active=weights[key]>0
        q[active]+=(rotate(p[active],key,*angles)-p[active])*(weights[key][active,None]/255)
    return q
def surface(p):
    return BVHTree.FromPolygons(p,skin,all_triangles=True)
def old_pose(neck):
    # The former garment assigned the entire neckline and cup to
    # the torso distribution alone. z=132..141 is rigid Spine2.
    pts=old.copy()
    t=np.clip((pts[:,2]-142)/8,0.,1.)
    t=t*t*(3-2*t)
    pt=rotate(pts,'Bip001-Neck',neck,0,neck)
    return pts+(pt-pts)*t[:,None]
result={}
before={}
for angles in ((0,0,0),(14,-4,9),(-14,4,9),(24,-7,12),(-24,7,12),(37,-5,14),(-37,5,14),(0,6,-18)):
    q=pose(*angles)
    surf=surface(q)
    result[str(angles)]=evaluate(q[clothing],surf)
    before[str(angles)]=evaluate(old_pose(angles[1]),surf)
for tag,regions in result.items():print(tag,[(k,x['min_mm'],x['below']) for k,x in regions.items()])
for tag,regions in before.items():print('PRIOR',tag,[(k,x['min_mm'],x['below']) for k,x in regions.items()])
print("COLLAR",np.round(old[sub(0)[-64:]].min(0),3),np.round(old[sub(0)[-64:]].max(0),3),
    np.round(new[sub(0)[-64:]].min(0),3),np.round(new[sub(0)[-64:]].max(0),3))
(work/'fit.json').write_text(json.dumps({'current':result,'prior_estimate':before},indent=2))

assert all(x['below']==0 for row in result.values() for x in row.values())
assert np.isclose(np.ptp(new[sub(0)[-64:],0]),.8*np.ptp(old[sub(0)[-64:],0]))
assert np.isclose(old[sub(0)[-1],2]-new[sub(0)[-1],2],.8,atol=1.e-4)
if 'preview' in sys.argv:
    sc=b.context.scene
    for ob in list(sc.objects):
        ob.hide_render=ob.name not in spec['outfit']
    sc.render.engine='CYCLES'
    sc.cycles.samples=9
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=3
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.world=b.data.worlds.new('Preview')
    sc.world.color=(.080,.087,.131)
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    for loc,power,color,size in [
        ((-116,-152,225),460000,(1,.81,.74),100),
        ((118,-90,146),235000,(.72,.78,1),110),
        ((-90,58,170),400000,(.64,.73,1),75),
        ((54,70,202),460000,(1,.57,.38),65)]:
        b.ops.object.light_add(type='AREA',location=loc)
        lamp=b.context.object
        lamp.data.energy=power
        lamp.data.color=color
        lamp.data.size=size
        lamp.rotation_euler=(V((0,0,135))-lamp.location).to_track_quat('-Z','Y').to_euler()
    b.ops.object.camera_add()
    camera=b.context.object
    sc.camera=camera
    camera.data.type='ORTHO'
    camera.data.clip_end=750
    camera.data.ortho_scale=42
    sc.render.resolution_x,sc.render.resolution_y=1008,864
    angle=math.radians(59)
    focus=V((3,-3,135))
    offset=V((200*sin(angle),-200*cos(angle),6))
    camera.location=focus+offset
    camera.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
    def remesh(name,pts):
        m=objects[name].data
        m.vertices.foreach_set('co',np.ascontiguousarray(pts,dtype='f').ravel())
        m.update()
    front='forward' in sys.argv
    tag='Frente' if front else '37'
    q=pose(-37,5,14) if front else pose(37,-5,14)
    for key in ('Arms','Hands','Torso'):
        raw=coords(objects[key].data.vertices)
        idx=[kd.find(t)[1] for t in raw]
        remesh(key,q[idx])
    for state,positions in [('Antes',old_pose(5 if front else -5)),('Ajuste',q[clothing])]:
        remesh('Corsetry',positions)
        b.context.view_layer.update()
        sc.render.filepath=str(work/f'Roupa-{tag}-{state}.png')
        b.ops.render.render(write_still=True)
