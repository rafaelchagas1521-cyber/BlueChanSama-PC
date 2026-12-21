"""Offline quality gate for D V6.8.4, V6.8.9 and V6.9.0. Uses cooked triangles and normalized weights."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from geometry import *
from body68 import coords
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import dress
refit690='--refit690' in sys.argv
refit=refit690 or '--refit689' in sys.argv
source=root/('build/Outfit689' if refit690 else 'build/Outfit684' if refit else 'build/Outfit683')
work=root/('build/Outfit690' if refit690 else 'build/Outfit689' if refit else 'build/Outfit684')
def read(folder,key):return json.loads((folder/(key+'.json')).read_text())
b.ops.wm.open_mainfile(filepath=str(work/'D-attachments.blend'))
spec=read(work,'exports')
assert spec['fit']==('690' if refit690 else '689' if refit else '684')
dress.create()
objects={n:b.data.objects[n] for n in spec['outfit']}
with b.data.libraries.load(str(source/'D-attachments.blend'),link=True) as (src,dst):
    dst.objects=list(spec['outfit'])
def quality(mesh,old,new):
    tri=np.empty((len(mesh.loop_triangles),3),dtype=np.int32)
    mesh.loop_triangles.foreach_get('vertices',tri.ravel())
    def normals(p):
        a,u,v=p[tri].transpose(1,0,2)
        return np.cross(u-a,v-a)
    a,c=normals(old),normals(new)
    l=np.linalg.norm(a,axis=1)
    idx=l>.0001
    ratio=np.linalg.norm(c[idx],axis=1)/l[idx]
    flip=(a[idx]*c[idx]).sum(axis=1)<0
    report=dict(reversed=int(flip.sum()),min_area_ratio=round(float(ratio.min()),4),
                max_area_ratio=round(float(ratio.max()),4),vertices=len(old))
    print(mesh.name,report)
    assert not report['reversed'] and report['min_area_ratio']>.32
    return report

def cut(mesh,points,z):
    e=np.empty((len(mesh.edges),2),dtype=np.int32)
    mesh.edges.foreach_get('vertices',e.ravel())
    m,n=points[e].transpose(1,0,2)
    where=(m[:,2]>z)!=(n[:,2]>z)
    a,c=m[where],n[where]
    v=a+(c-a)*((z-a[:,2:3])/(c[:,2:3]-a[:,2:3]))
    return [round(float(t),3) for t in (np.ptp(v[:,0]),-v[:,1].min(),v[:,1].max())]
quality_data={}
measurements={}
for prev in dst.objects:
    name=prev.name
    mesh=objects[name].data
    a=coords(prev.data.vertices)
    c=coords(mesh.vertices)
    assert np.isfinite(c).all()
    if refit690:
        if name in ('Hands','Arms','Tail'):
            assert np.array_equal(a,c),name
            continue
        if name in ('Legs','Boots','Skirt'):
            # Remade shoe fittings and lace have their own radial/pose
            # tests in boots690_check, the new lining in coverage690_check.
            assert len(c)>len(a)
            if name=='Legs':
                for i in (0,1,111,112):
                    start,end,_=D[name][-1][i]
                    assert np.array_equal(a[start:end],c[start:end])
            if name=='Skirt':
                quality_data[name]=quality(prev.data,a,c[:len(a)])
                assert np.array_equal(a[a[:,2]<82],c[:len(a)][a[:,2]<82])
            continue
    if name=='Hands':
        assert (len(a)==len(c))==refit
        continue
    if name=='Arms':
        nail=np.zeros(len(a),dtype=bool)
        for i,j,k in D['Arms'][-1]:
            if 'Finger' in k:nail[i:j]=True
        assert nail.sum()==720 and np.all(np.any(a[nail]!=c[nail],axis=1))
        # The newly placed nails are checked with the articulated hands.
        a[nail]=c[nail]
    frozen=a[:,2]<=108
    if refit and name in ('Torso','Arms'):frozen&=np.abs(a[:,0])<=19.
    if refit690 and name=='Corsetry':
        frozen[:]=False
    elif refit and name=='Corsetry':
        # Only the bottom crossing of the rear lacing extends below 108.
        for i in (235,277):
            start,end,_=D[name][-1][i]
            frozen[start:end]=False
    assert np.array_equal(a[frozen],c[:len(a)][frozen])
    if name not in ('Torso','Arms','Corsetry'):
        assert np.array_equal(a,c),name
        continue
    quality_data[name]=quality(prev.data,a,c[:len(a)])
    if name=='Corsetry':
        new=c.copy()
        end=D[name][-1][26][1]
        if refit690:
            def proportions(v):
                def region(index):
                    i,j,_=D[name][-1][index]
                    return v[i:j]
                collar=region(0).reshape(-1,64,3)
                height=collar[:,0,2]
                waist=region(199).reshape(-1,108,3)
                underwire=region(31)[:,2].min()
                levels=[region(i)[:,2].mean() for i in (212,215,218,221,224,227,230,232)]
                return dict(collar_cm=float(np.ptp(height)),lower_edge_cm=float(height[0]),
                            flare_cm=float(np.ptp(collar[0,:,0])-np.ptp(collar[-1,:,0])),
                            bodice_cm=float(underwire-waist[0,0,2]),
                            eyelet_pitch_std=float(np.std(np.diff(levels))))
            early,now=proportions(a),proportions(c)
            measurements['proportions']=dict(before=early,after=now)
            print('Dimensions',early,now)
            assert 2.9<now['collar_cm']<early['collar_cm']-1.5
            assert now['lower_edge_cm']>early['lower_edge_cm']+1.5
            assert now['flare_cm']<early['flare_cm']*.4
            assert 13<now['bodice_cm']<early['bodice_cm']-3
            assert now['eyelet_pitch_std']<.01
        else:
            assert np.array_equal(a[:end],c[:end]),'Collar/pendant changed'
    if name=='Arms':continue
    for h in ([137,140,142,144,145,146] if name=='Torso' else [115,120,126,128,130,132]):
        prior,now=cut(prev.data,a,h),cut(mesh,c,h)
        measurements[f'{name}-{h}']=dict(before=prior,after=now)
        print(name,h,'width/front/back cm',prior,now)
        if not refit or (not refit690 and name=='Corsetry' and h in (120,126,128,130,132)):
            assert now[0]<prior[0]
if refit:
    for h,ref in [(120,17.76),(128,20.625),(132,22.705)]:
        section=measurements[f'Corsetry-{h}']
        if refit690:
            assert ref<=section['after'][0]<section['before'][0]+2.1
        else:
            assert ref<=section['after'][0]<section['before'][0]
assert measurements['Corsetry-132']['after'][0]<24.5
assert measurements['Torso-145']['after'][0]<21
assert measurements['Corsetry-120']['after'][2]<5.5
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
            skin.extend(tri[np.max(p[tri,2],1)>108])
    assert active.keys()==part['triangles'].keys() and sum(active.values())==len(t)
    for k,m in part['triangles'].items():assert 0<=m-active[k]<.01*m,(n,k)
    print('Cooked',n,len(p),'vertices',len(nodes),'bones, slots and bind transforms compared with',source.name)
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
    "back":sub(198).reshape(-1,64)[7:,24:41].ravel(),
    "collar":sub(0),
    "straps":np.concatenate([sub(i) for i in (27,28,29,30)]),
    "cup_side":np.concatenate([sub(i).reshape(-1,48)[12:,7:17].ravel() for i in (31,114)]),
    "cup_front":visible(np.concatenate([panel(i) for i in (31,114)])),
    "rim":visible(np.concatenate([sub(i) for i in (108,191)])),
    "scallops":visible(np.concatenate([sub(i) for i in (*range(36,108,8),*range(119,191,8))])),
}
if refit:
    for key,(a,c) in read(work,'trim').items():
        checks[key]=np.arange(a,c)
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
# Carry the entire arm from shoulder to fingertips in each shoulder test.
# The separate hand validator exercises local rotations of the wrist and fingers.
for tag in ('L','R'):
    prefix='Bip001-'+tag+'-'
    weights[prefix+'UpperArm']=sum(w for n,w in weights.items() if n.startswith(
        tuple(prefix+k for k in ('UpperArm','Forearm','Hand','Finger'))))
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
for name in ('Hands','Torso','Arms'):
    v=coords(objects[name].data.vertices)
    idx=np.array([kd.find(t)[1] for t in v])
    distances=np.linalg.norm(p[idx]-v,axis=1)
    assert distances.max()<.01,(name,distances.max())
    if name=='Hands':
        for s in ('R','L'):
            for i in range(5):
                for suffix in ('','1','2'):
                    key=f'Bip001-{s}-Finger{i}'+suffix
                    assert weights[key][idx].max()>110,key
# Compare the upper veil, including the tucked underarm seam, to its
# earlier rigid arm binding. Interior contact can occur under the flounce
# when the arm presses against the ribs. Track it separately from the bodice.
arms=coords(objects['Arms'].data.vertices)
upper=np.concatenate([arms[a:c].reshape(57,80,3)[:13].reshape(-1,3)
                      for a,c,k in D['Arms'][-1] if c-a==80*57])
upper=upper[upper[:,2]>124.5]
seam=np.array([kd.find(v)[1] for v in upper])
def crossing(surf,points):
    count=0
    for v in points:
        hit,n,_,_=surf.find_nearest(v)
        if (V(v)-hit).dot(n)<0:
            count+=1
    return count
sleeves={}
result={}
for angles in ((0,0,0),(14,-4,9),(-14,4,9),(24,-7,12),(-24,7,12),(37,-5,14),(-37,5,14),(0,6,-18),
              (0,0,18),(15,3,19),(-15,-3,19),(45,-6,16),(-45,6,16),(55,-10,12),(-55,10,12)):
    q=pose(*angles)
    surf=surface(q)
    result[str(angles)]=evaluate(q[clothing],surf)
    prior=p[seam].copy()
    for side,sign in [('L',1),('R',-1)]:
        select=p[seam,0]*sign>0
        prior[select]=rotate(p[seam[select]],'Bip001-'+side+'-UpperArm',
                             angles[0]*sign,angles[2]*sign,0)
    sleeves[str(angles)]=dict(rigid=crossing(surf,prior),refit=crossing(surf,q[seam]))
print('Inner sleeves',len(seam),'samples/pose; total contacts with rigid arm vs refit:',
      [sum(v[k] for v in sleeves.values()) for k in ('rigid','refit')])
assert sleeves['(0, 0, 0)']['refit']==0
if refit:assert all(not v['refit'] for v in sleeves.values()),sleeves
assert sum(v['refit'] for v in sleeves.values())<sum(v['rigid'] for v in sleeves.values())
for region in checks:
    rows=[r[region] for r in result.values()]
    print(region,'minimum clearance mm',min(i['min_mm'] for i in rows),'intersections',sum(i['below'] for i in rows))
(work/'fit.json').write_text(json.dumps(dict(quality=quality_data,measurements_cm=measurements,
        axes=['width','front','back'],current=result,sleeves=sleeves),indent=2))
assert all(x['below']==0 for row in result.values() for x in row.values())
if 'preview' in sys.argv:
    sc=b.context.scene
    for ob in list(sc.objects):
        ob.hide_render=ob.name not in spec['outfit']
    sc.render.engine='CYCLES'
    sc.cycles.samples=6
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=3
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.world=b.data.worlds.new('Preview')
    sc.world.color=(.092,.106,.158)
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    for loc,power,color,size in [
        ((-116,-152,225),460000,(1,.81,.74),100),
        ((118,-90,146),255000,(.72,.78,1),110),
        ((-90,58,170),400000,(.64,.73,1),75),
        ((54,70,202),490000,(1,.57,.38),65)]:
        b.ops.object.light_add(type='AREA',location=loc)
        lamp=b.context.object
        lamp.data.energy=power
        lamp.data.color=color
        lamp.data.size=size
        lamp.rotation_euler=(V((0,0,138))-lamp.location).to_track_quat('-Z','Y').to_euler()
    b.ops.object.camera_add()
    camera=b.context.object
    sc.camera=camera
    camera.data.type='ORTHO'
    camera.data.clip_end=750
    camera.data.ortho_scale=66
    sc.render.resolution_x,sc.render.resolution_y=900,720
    for azimuth in (0,145,78,180,37):
        if azimuth==37:
            q=pose(37,-5,14)
            for name in ('Torso','Hands','Arms','Corsetry'):
                mesh=objects[name].data
                idx=[kd.find(t)[1] for t in coords(mesh.vertices)]
                mesh.vertices.foreach_set('co',np.ascontiguousarray(q[idx],dtype='f').ravel())
                mesh.update()
            b.context.view_layer.update()
        angle=math.radians(azimuth)
        focus=V((0,-2,127))
        offset=V((200*sin(angle),-200*cos(angle),14))
        camera.location=focus+offset
        camera.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str(work/f'Roupa-{azimuth}.png')
        b.ops.render.render(write_still=True)
