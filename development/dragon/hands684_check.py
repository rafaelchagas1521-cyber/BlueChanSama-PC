"""Run after outfit684_check. Compare D's hands and exercise cooked finger weights.
blender -b -t 8 --python-exit-code 1 -P dragon/hands684_check.py -- preview
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import *
from body68 import coords
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import numpy as np

work=root/'build/Hands684'
work.mkdir(exist_ok=True)
src=root/'build/Outfit684'
prev=root/'build/Outfit683'
b.ops.wm.open_mainfile(filepath=str(src/'D-attachments.blend'))
ob=b.data.objects
hands=ob['Hands'].data
arms=ob['Arms'].data


def preview():
    sc=b.context.scene
    for o in list(sc.objects):o.hide_render=True
    with b.data.libraries.load(str(prev/'D-attachments.blend'),link=False) as (prior,dst):
        dst.objects=['Hands','Arms','Torso']
    for o in dst.objects:
        sc.collection.objects.link(o)
        o.hide_render=False
        o.location.y-=6.56
    for name in ('Hands','Arms','Torso'):
        ob[name].hide_render=False
        ob[name].location.y+=6.56
    sc.render.engine='CYCLES'
    sc.render.resolution_percentage=100
    sc.render.resolution_x=1280
    sc.render.resolution_y=896
    sc.cycles.samples=12
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=3
    sc.render.image_settings.file_format='PNG'
    sc.world=b.data.worlds.new('Hands684')
    sc.world.color=(.06,.074,.121)
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    focus=V((37.6,-2.9,90.6))
    b.ops.object.camera_add()
    camera=b.context.object
    sc.camera=camera
    camera.data.type='ORTHO'
    camera.data.clip_end=96
    camera.data.ortho_scale=28.7
    for loc,power,color,size in [((32,-57,20),33200,(1,.86,.84),20),
                                 ((-30,-5,32),12800,(.93,.95,1),31),
                                 ((14,40,16),18600,(.7,.83,1),24)]:
        b.ops.object.light_add(type='AREA',location=focus+V(loc))
        lamp=b.context.object
        lamp.data.energy=power
        lamp.data.color=color
        lamp.data.size=size
        lamp.rotation_euler=(focus-lamp.location).to_track_quat('-Z','Y').to_euler()
    for azimuth,label in ((0,'Dorso'),(166,'Palma')):
        # Frame both only from the same side of the character.
        angle=math.radians(azimuth)
        offset=V((80*cos(angle),-80*sin(angle),-9))
        camera.location=focus+offset
        camera.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
        if azimuth:
            camera.data.clip_start=60
            for o in dst.objects:o.location.y+=13.12
            for name in ('Hands','Arms','Torso'):ob[name].location.y-=13.12
        sc.render.filepath=str(work/(label+'-683-684.png'))
        b.ops.render.render(write_still=True)


def check():
    n=body
    read=lambda path:json.loads((src/(path+'-'+n+'.json')).read_text())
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
        transforms={}
        for side,sign in (('L',1),('R',-1)):
            prefix='Bip001-'+side+'-'
            transforms[prefix+'Hand']=rotation(prefix+'Hand',sign*(t*50-22) if t is not None else 0)
            transforms[prefix+'Forearm']=Matrix.Identity(4)
            for i in range(5):
                k=prefix+'Finger'+str(i)
                u=transforms[prefix+'Hand']
                for s,deg in zip(('','1','2'),((11,14,9) if not i else (33,39,17))):
                    transforms[k+s]=u=u@rotation(k+s,(t or 0)*(sign*deg if i else deg),'Y' if i else 'X')
        q=deform(p,w,keys,transforms)
        nearby=deform(vertices[others].astype(float),uw,other_keys,transforms)
        surface=BVHTree.FromPolygons(q,skin,all_triangles=True)
        hits=surface.overlap(surface)
        skin_contact=surface.overlap(BVHTree.FromPolygons(nearby,indices[:len(forearm)],all_triangles=True))
        fabric_contact=surface.overlap(BVHTree.FromPolygons(nearby,indices[len(forearm):],all_triangles=True))
        contact_sides={np.sign(q[skin[i,0],0]) for i,j in skin_contact}
        print('Grip',t,'self intersections',len(hits),'wrist',len(skin_contact),'fabric',len(fabric_contact))
        assert contact_sides=={-1,1}
        # Every nail must keep both embedded and exposed faces. Check
        # each separately to catch a detached plate on any digit.
        for j in np.unique(w[count:,0,0]):
            ring=caps[w[caps[:,0],0,0]==j]
            assert len(ring)==140
            assert surface.overlap(BVHTree.FromPolygons(q,ring,all_triangles=True))
        return dict(self_intersections=len(hits),fabric_intersections=len(fabric_contact),wrist_contact=True)

    results={str(t):test(t) for t in (None,0,.25,.5,.75,1.,1.22)}
    report=dict(vertices=count,joints=30,nails=10,skin_triangles=len(skin),
                max_error_mm=float(np.linalg.norm(p-ref,axis=1).max()*10),
                poses=results)
    (work/'validation.json').write_text(json.dumps(report,indent=2))
    print('Cooked hands',report)
    assert all(not r['self_intersections'] and not r['fabric_intersections'] for r in results.values())


if 'preview' in sys.argv:preview()
if 'preview-only' not in sys.argv:check()