"""Local V6.8.7 fringe check, using the actual cooked weights and triangles.

Run from Blender after flux687 has been verified. Optional arguments:
--preview   studio comparison in the same view with an oval head proxy
--angle     three-quarter view of the temple arcs
--profile   true profile of D and the lock behind her cheek
--top       elevated view of the outside edges of the cheek locks
--draft     preview only, skip the check until the final package is available

The imposed rotations are stress tests of the rig, not a game simulation.
"""
import json
import sys
from math import radians
from pathlib import Path

import bpy as b
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from landmarks import skeleton, root

out=root/'build/Front687'
out.mkdir(parents=True,exist_ok=True)
latest=root/'build/Flux687'
prior=root/'build/Flux686'
rig='EVE_HR_Nikke_02'


def read(directory,name):
    return json.loads((directory/(name+'.json')).read_text())


def unpack(folder):
    # Convert data exported by the package reader back to D's head space.
    spec=read(folder,'exports')
    space=Matrix(spec['hair_space']).inverted()
    pos=np.fromfile(folder/('positions-'+rig+'.bin'),'<f4').reshape(-1,3)
    xyz=(pos*[1,-1,1])@np.array(space.to_3x3()).T+np.array(space.translation)
    tri=np.fromfile(folder/('indices-'+rig+'.bin'),'<u4').reshape(-1,3)
    skin=np.fromfile(folder/'weights.bin','u1').reshape(-1,4,2)
    ix=skin[:,:,0]
    ws=skin[:,:,1]/255
    assert np.allclose(ws.sum(axis=1),1.)
    bones,rest,_=skeleton('export-'+rig,folder)
    names=[node['name'] for node in bones]
    assert names[0]=='Root'
    flip=Matrix.Diagonal((1,-1,1,1))
    pivots=[space@flip@m.translation for m in rest]
    face=np.array([x.startswith(('Ab-Front-','Ab-Side-')) for x in names])
    driven=(ws*face[ix]).sum(axis=1)
    moving=driven>0
    ears=[]
    front=[]
    slots=read(folder,'export-'+rig)['materials']
    for sec in read(folder,'sections-'+rig):
        start=sec['index']//3
        group=tri[start:start+sec['triangles']]
        slot=slots[sec['slot']].split('.')[-1].rstrip("'")[3:]
        if slot in ('Porcelain','NobleAuricle'):
            ears.extend(group.tolist())
        if slot in ('Ink','IrisSilk','DFringe'):
            front.extend(group[moving[group].any(axis=1)].tolist())
    assert ears and front
    ear=BVHTree.FromPolygons(xyz.tolist(),ears,all_triangles=True)
    indices,remap=np.unique(np.asarray(front).ravel(),return_inverse=True)
    return (xyz[indices],remap.reshape(-1,3).tolist(),ix[indices],ws[indices],
            driven[indices],names,bones,pivots,ear)


def regions(xyz):
    x,y,z=xyz.T
    return dict(brow=(abs(x)<5.2)&(y< -7.5)&(z>=159)&(z<162),
                cheek=(abs(x)>4.4)&(y< -4.5)&(z<154))


def profile(xyz,tri):
    # Head-space geometry only. The grid covers the brow, independent of alpha.
    x,y,z=xyz.T
    centre=(abs(x)<1.55)&(y<-8.7)
    mid=(abs(x)<4.25)&(y<-7.7)&(z>=162)&(z<165)
    bvh=BVHTree.FromPolygons(xyz.tolist(),tri,all_triangles=True)
    grid=[(float(a),-17,float(h)) for a in np.linspace(-4.25,4.25,101) for h in np.linspace(159.5,161.4,39)]
    covered=sum(bvh.ray_cast(q,(0,1,0),9.3)[0] is not None for q in grid)
    side=(abs(x)>4.6)&(y<-4.7)&(z>=156)&(z<159.65)
    line=np.array([np.percentile(abs(x[side&(abs(z-h)<.48)]),95) for h in np.linspace(156.3,159.3,9)])
    return dict(outer_cheek_cm=round(float(np.median(line)),3),
                cheek_span_change_cm=round(float(np.ptp(line)),3),
                tip_z_cm=round(float(np.percentile(z[centre],.2)),3),
                forward_cm=round(float(np.percentile(-y[mid],95)),3),
                projected_brow_fraction=round(covered/len(grid),4))

def check():
    import hashlib
    previous,old_tris,_,_,old,*_=unpack(prior)
    xyz,tris,ix,ws,weight,names,bones,pivots,ear=unpack(latest)
    old_shape=profile(previous,old_tris)
    shape=profile(xyz,tris)
    print('Profiles V686 and V687',old_shape,shape,flush=True)
    assert abs(shape['tip_z_cm']-old_shape['tip_z_cm'])<.14
    assert 10.67<shape['forward_cm']<11.22 and shape['forward_cm']+.82<old_shape['forward_cm']
    assert abs(shape['projected_brow_fraction']-old_shape['projected_brow_fraction'])<.04
    assert shape['outer_cheek_cm']<old_shape['outer_cheek_cm']
    assert shape['cheek_span_change_cm']<.25
    before={k:round(float(np.max(old[a])),4) for k,a in regions(previous).items()}
    areas=regions(xyz)
    now={k:round(float(np.max(weight[a])),4) for k,a in areas.items()}
    assert all(.8<now[k]<.93 and abs(now[k]-before[k])<.018 for k in now)
    assert weight.max()<.93 and np.max(weight[xyz[:,2]>168.4],initial=0)==0
    seen=sorted({names[i][:-2] for i in np.unique(ix[ws>0]) if i})
    assert all('Ab-Front-'+a+'-' in seen for a in 'ABCD')
    assert all('Ab-Side-'+s+'-'+a+'-' in seen for s in 'LR' for a in 'AB')
    b.ops.wm.open_mainfile(filepath=str(root/'build/Outfit684/D-attachments.blend'),load_ui=False)
    graph=b.context.evaluated_depsgraph_get()
    targets={n:BVHTree.FromObject(b.data.objects[n],graph) for n in ('Torso','Arms','Corsetry')}
    targets['ear']=ear
    src=np.column_stack((xyz,np.ones(len(xyz))))
    eye_x=sorted(set([1.81,2.1,2.65,3.18,3.45,3.87,4.12]+np.linspace(1.57,4.24,35).tolist()))
    eyes=[(s*x,-8.12,h) for s in (-1,1) for x in eye_x
          for h in (158.97,159.24,159.63)]

    def test(axis,degrees):
        mats=[]
        for k,node in enumerate(bones):
            if node['parent']<0:
                mats.append(Matrix.Identity(4))
                continue
            p=pivots[k]
            # Apply full rotations across each chain to test the available
            # margin, independent of the nominal KawaiiPhysics node alphas.
            angle=degrees if names[k][:-2] in seen else 0
            turn=Matrix.Rotation(radians(angle),4,axis)
            mats.append(mats[node['parent']]@Matrix.Translation(p)@turn@Matrix.Translation(-p))
        mat=np.array(mats)[:,:3,:]
        bent=sum(np.einsum('ijk,ik->ij',mat[ix[:,i]],src)*ws[:,i,None] for i in range(4))
        tree=BVHTree.FromPolygons(bent.tolist(),tris,all_triangles=True)
        hits={n:len(h) for n,t in targets.items() if (h:=tree.overlap(t))}
        eyes_hit=[q for q in eyes if tree.ray_cast(q,(0,-1,0))[0] is not None]
        delta=np.linalg.norm(bent-xyz,axis=1)*10
        mm={k:round(float(np.median(delta[a])),3) for k,a in areas.items()}
        assert not hits and not eyes_hit,(axis,degrees,hits,eyes_hit)
        if degrees:
            assert min(mm.values())>0
        else:
            assert np.max(delta)<1e-4
        return dict(axis=axis,degrees=degrees,hits=hits,eyes_hit=eyes_hit,median_mm=mm)

    tests=[test('X',0)]+[test(axis,d) for axis in 'XYZ' for d in (-4,-3,3,4)]
    archive=latest/'DragonD_Noble_Experimental/DragonD_05_Noble_P.ucas'
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    report=dict(method='Cooked fringe and side weights, imposed rotations in head space. No runtime physics.',
                hair_sha256=digest,drivers=seen,eye_rays_per_pose=len(eyes),poses=tests,
                profile_686=old_shape,profile_687=shape,
                peak_influence_686=before,peak_influence_687=now,
                moving_vertices=int((weight>0).sum()))
    (out/'front.json').write_text(json.dumps(report,indent=2))
    print('Front bend tests',len(tests),'drivers',seen,'peak before',before,'peak after',now,flush=True)


def preview(angle=False,top=False,profile=False,*,prior=prior,latest=latest,out=out,draft=False,overhead=False):
    # The two versions use the same D preview fibres, a neutral oval head
    # and unshaded test horns. This compares geometry, not salon colour.
    V=Vector
    b.ops.wm.open_mainfile(filepath=str(latest/'D-attachments.blend'),load_ui=False)
    sc=b.context.scene
    for obj in sc.objects:
        obj.hide_render=True
    tag=prior.name[-3:]+'-'+latest.name[-3:]
    taller=latest.name.endswith('688')
    aim=V((0,-3,166 if top else 159. if taller else 163.2))
    look=V((-30,-44,4.2)) if angle else V((0,-44,0))
    if top:look=V((0,-42,34))
    if profile:
        look=V((-44,0,0))
        aim=V((0,-1,159. if taller else 162.5))
    if overhead:
        # Keep the brow at the bottom of the frame.
        look=V((0,-.0001,44))
        aim=V((0,.24,166))
    step=V((-look.y,look.x,0)).normalized()*15.
    atlas=b.data.images.load(str(root/'build/face6/surfaces/T_Fibre_M.tga'))
    atlas.colorspace_settings.name='Non-Color'
    atlas.alpha_mode='CHANNEL_PACKED'
    for prev in (True,False):
        names=('Hair','Points','Crystal')
        if prev:
            with b.data.libraries.load(str(prior/'D-attachments.blend')) as (src,dst):
                dst.objects=list(names)
            o,ear,horns=dst.objects
            for ob in dst.objects:
                sc.collection.objects.link(ob)
        else:
            o,ear,horns=(b.data.objects[name] for name in names)
        offset=-step if prev else step
        for ob in (o,ear,horns):
            ob.hide_render=False
            ob.location+=offset
        b.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,location=V((0,-1,161.12))+offset)
        oval=b.context.object
        oval.scale=(6.75,8.17,9.72)
        b.ops.object.shade_smooth()
        m=b.data.materials.new('Test contour')
        m.diffuse_color=(.52,.264,.19,1)
        oval.data.materials.append(m)
        for m in ear.data.materials:
            bsdf=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            if not m.name.startswith('Auricle'):
                bsdf.inputs['Base Color'].default_value=(.52,.27,.21,1.)
                continue
            nodes=m.node_tree.nodes
            link=m.node_tree.links.new
            bsdf.inputs['Roughness'].default_value=.54
            diffuse=nodes.new('ShaderNodeTexImage')
            folder=prior if prev else latest
            diffuse.image=b.data.images.load(str(folder/'surfaces/T_NobleAuricle_A.tga'))
            link(diffuse.outputs[0],bsdf.inputs['Base Color'])

        # Use the D strand preview atlas as a proxy for the game shader.
        mesh=o.data
        uv=mesh.uv_layers.active.data
        for face in mesh.polygons:
            if not mesh.materials[face.material_index].name.startswith(('DFringe','DLayer')):continue
            for j in face.loop_indices:
                a=uv[j].uv.x
                lo,hi,band=(.678,.792,2) if .675<a<.80 else (.426,.478,5) if a<.481 else (.483,.522,6) if a<.7 else (.818,.981,3)
                uv[j].uv.x=(band+.03+.94*min(1,max(0,(a-lo)/(hi-lo))))/8
        image=atlas
        for mat in o.data.materials:
            color=(.015,.010,.027,1)
            if not mat.node_tree:mat.use_nodes=True
            tree=mat.node_tree
            nodes=tree.nodes
            link=tree.links.new
            p=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
            p.inputs['Base Color'].default_value=color
            p.inputs['Roughness'].default_value=.43
            if mat.name=='AntiqueGold':p.inputs['Metallic'].default_value=.86
            if not mat.name.startswith(('Ink','IrisSilk','DLayer','DFringe')):continue
            tex=nodes.new('ShaderNodeTexImage')
            tex.image=image
            split=nodes.new('ShaderNodeSeparateXYZ')
            link(tex.outputs[0],split.inputs[0])
            link(split.outputs[0],p.inputs['Alpha'])
            ramp=nodes.new('ShaderNodeValToRGB')
            for k,scale in enumerate((.21,2.16)):
                ramp.color_ramp.elements[k].color=tuple(scale*v for v in color[:3])+(1,)
            link(split.outputs[2],ramp.inputs[0])
            link(ramp.outputs[0],p.inputs['Base Color'])
            bump=nodes.new('ShaderNodeBump')
            bump.inputs['Distance'].default_value=.017
            bump.inputs['Strength'].default_value=.6
            link(split.outputs[1],bump.inputs['Height'])
            link(bump.outputs[0],p.inputs['Normal'])
            tangent=nodes.new('ShaderNodeTangent')
            tangent.direction_type='UV_MAP'
            link(tangent.outputs[0],p.inputs['Tangent'])
            p.inputs['Anisotropic'].default_value=.54


    sc.render.engine='CYCLES'
    sc.cycles.samples=5 if draft else 14
    sc.cycles.max_bounces=4
    sc.cycles.transparent_max_bounces=24
    sc.cycles.use_denoising=True
    sc.world=b.data.worlds.new('Fringe')
    sc.world.color=(.34,.32,.31)
    sc.render.resolution_percentage=72 if draft else 100
    sc.render.image_settings.file_format='PNG'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    for pos,power,size,color in [((0,-36,183),34700,40,(1.,.88,.86)),
                                 ((0,5,204),21100,40,(1.,.94,.91)),
                                 ((-40,-3,164),15400,23,(.73,.81,1)),
                                 ((40,-3,164),15400,23,(.73,.81,1)),
                                 ((0,-32,146),8900,29,(.9,.82,1))]:
        b.ops.object.light_add(type='AREA',location=pos)
        light=b.context.object
        light.rotation_euler=(aim-light.location).to_track_quat('-Z','Y').to_euler()
        light.data.energy=power
        light.data.color=color
        light.data.size=size
    b.ops.object.camera_add()
    cam=sc.camera=b.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=60
    sc.render.resolution_x,sc.render.resolution_y=1760,676
    cam.location=aim+look
    cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(out/('Angulo-'+tag+'.png' if angle else 'Franja-'+tag+'.png'))
    if top:
        sc.render.filepath=str(out/f'Topo-{tag}.png')
        sc.render.resolution_y=784
    if profile:
        sc.render.filepath=str(out/f'Perfil-{tag}.png')
        sc.render.resolution_y=817
    if taller and not top:
        sc.render.resolution_y=1072
    if overhead:
        sc.render.filepath=str(out/f'Vertical-{tag}.png')
        sc.render.resolution_x,sc.render.resolution_y=2064,1040
    b.ops.render.render(write_still=True)


if __name__=='__main__':
    if '--draft' not in sys.argv:
        check()
    if '--preview' in sys.argv:
        preview()
    if '--angle' in sys.argv:
        preview(True)
    if '--top' in sys.argv:
        preview(top=True)

    if '--profile' in sys.argv:
        preview(profile=True)
