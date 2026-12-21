"""Fit original geometry to local compatibility metadata. Never stages game files."""
from geometry import *
import sys
from pathlib import Path
sys.path.insert(0,str(root/'tools'))
import plugins
from array import array

def distribution(z,first,steps):
    w={first:1.0}
    for name,h,r in steps:
        if z<h-r:break
        t=smooth((z-h+r)/(2*r))
        w={k:a*(1-t) for k,a in w.items() if a*(1-t)>.002}
        w[name]=t
    return w

digits={}
for side in ('L','R'):
    prefix='Bip001-'+side+'-'
    digits[side]=[]
    for i in range(5):
        key=prefix+'Finger'+str(i)
        from dress import finger_path
        a,bp,c=finger_path(key,1 if side=='L' else -1)
        d=c+(c-bp).normalized()*(2.7 if i<3 else 2.33)
        digits[side].extend((key,x,y-x) for x,y in ((a,bp),(bp,c),(c,d)))

def nearest_digit(side,p):
    def distance(segment):
        name,a,t=segment
        q=p-a
        return (q-t*clamp(q.dot(t)/t.length_squared)).length_squared
    return min(digits[side],key=distance)[0]

def mix(a,b,t):
    result={k:v*(1-t) for k,v in a.items()}
    for k,v in b.items():result[k]=result.get(k,0)+t*v
    return {k:v for k,v in result.items() if v>.002}

def bind_weights(bind,p):
    x,y,z=p
    if bind in ('palm','upper'):
        side='L' if x>0 else 'R'
        prefix='Bip001-'+side+'-'
        if bind=='palm':
            finger=nearest_digit(side,p)
            base=pos[finger]
            weight=smooth((base.z+1.65-z)/2.14)
            if finger.endswith('0'):
                weight*=smooth((-y-2.82)/1.16)
            return mix({prefix+'Hand':1},bind_weights(finger,p),weight)
        shoulder=smooth((abs(x)-8.92)/6.93)*smooth((y+8.93)/6.51)
        arm=smooth((abs(x)-12.83)/5.7)*smooth((136.86-z)/5.2)
        return mix(bind_weights('torso',p),bind_weights(prefix+'Arm',p),max(shoulder,arm))
    if bind=='head':return {'Bip001-Head':1}
    if bind=='tail':return {'Bip001-Pelvis':1}
    if bind=='skirt':
        a=.86*smooth((99-z)/14)*smooth(abs(x)/5.65)
        return {'Bip001-Pelvis':1-a,'Bip001-'+('L' if x>0 else 'R')+'-Thigh':a}
    if bind=='torso':
        return distribution(z,'Bip001-Pelvis',[('Bip001-Spine',109.5,5),('Bip001-Spine1',119,5),('Bip001-Spine2',128.5,5),('Bip001-Neck',146,4),('Bip001-Head',152,3)])
    prefix=bind[:9]
    if bind.endswith('Leg') or bind.endswith('Foot'):
        return distribution(z,prefix+'Foot',[(prefix+'Calf',17,5),(prefix+'Thigh',54,6)])
    if bind.endswith('Arm'):
        # The skin and both layers of the sleeve need the same, broad elbow falloff.
        return distribution(z,prefix+'Hand',[(prefix+'Forearm',98,4),(prefix+'UpperArm',119,8.5),(prefix+'Clavicle',143,4)])
    if 'Finger' in bind:
        return distribution(z,bind+'2',[(bind+'1',pos[bind+'2'].z,.92),(bind,pos[bind+'1'].z,.83),(prefix+'Hand',pos[bind].z,.7)])
    return {bind:1.}

import ocular

def morphs(obj,meta):
    # Approximate a subset of movement names over the newly sculpted face.
    obj.shape_key_add(name='Basis')
    for target in meta['morphs']:
        name=target.split(':')[-1][:-1]
        low=name.lower()
        if low.endswith(('_l','_r')):low=low[:-2]+('left' if low.endswith('_l') else 'right')
        low=low.replace('_','')
        side=1 if low.endswith('left') else -1 if low.endswith('right') else 0
        base=low.replace('left','').replace('right','')
        lid=base in ('upliddown','uplidup','loliddown','lolidup','eyeblink','squint','eyesquint','eyewide')
        if not lid and base not in ('jawopen','browup','browouterup','browdown','mouthsmile','lipcornerpull','lipcornerdown','mouthfrown','mouthpucker','lippucker','jawthrust','jawforward'):continue
        sk=obj.shape_key_add(name=name,from_mix=False)
        sk.value=0.0
        for idx,vert in enumerate(sk.data):
            x,y,z=vert.co
            if lid:
                ocular.move(idx,vert.co,base,side)
                continue
            if idx in ocular.motion or any(a<=idx<c for a,c in ocular.caps):continue
            sideweight=1 if not side else smooth(.5+side*x*.55)
            w=sideweight*smooth((-y-3)*.23)
            if not w:continue
            if base=='jawopen':
                a=smooth((156.15-z)*.9)*w
                vert.co+=V((0,.23*a,-1.26*a))
            elif base.startswith('jaw'):
                vert.co.y-=.57*w*smooth((157-z)*.55)
            elif 'brow' in base:
                vert.co.z+=w*.49*bell(z-164.3,.76)*bell(abs(x)-3.8,2.56)*(-1 if 'down' in base else 1)
            elif 'pucker' in base:
                a=w*bell(z-155.55,.89)*bell(x,1.45)
                vert.co+=V((-.22*x*a,-.62*a,0))
            else:
                a=w*bell(z-155.52,1.02)*bell(abs(x)-1.84,.98)
                vert.co+=V((.164*x*a,0,.68*a*(-1 if base in ('lipcornerdown','mouthfrown') else 1)))

def material_counts(objects,names):
    triangles=defaultdict(int)
    for name in names:
        mesh=objects[name].data
        slots=[mat.name for mat in mesh.materials]
        for p in mesh.polygons:
            triangles[slots[p.material_index]]+=len(p.vertices)-2
    return dict(triangles)

def export(objects,target,names,hair_space=None,hair_weights=None,rig_dir=local):
    meta=json.loads((rig_dir/(target+'.json')).read_text())
    info,world,_=skeleton(target,rig_dir)
    reflect=Matrix.Diagonal((1,-1,1,1))
    orient=Matrix.Rotation(pi/2,4,'Z')
    is_hair=target in ('EVE_HR_01','EVE_HR_Nikke_02','EVE_HR_Nier_03')
    b.ops.object.select_all(action='DESELECT')
    b.ops.object.armature_add(enter_editmode=True)
    rig=b.context.object
    rig.name='Armature'
    ed=rig.data.edit_bones
    ed.remove(ed[0])
    for i,(node,t) in enumerate(zip(info,world)):
        edit=ed.new(node['name'])
        edit.tail=(0,1,0)
        if node['parent']>=0:edit.parent=ed[info[node['parent']]['name']]
        m=reflect@t@reflect
        if m.to_3x3().determinant()<0:m=m@Matrix.Diagonal((-1,-1,-1,1))
        edit.matrix=m.normalized()
        edit.length=1.5
    b.ops.object.mode_set(mode='OBJECT')
    exports=[]
    for name in names:
        src=objects[name]
        ob=src.copy()
        ob.data=src.data.copy()
        b.context.scene.collection.objects.link(ob)
        ob.name='D_'+name
        exports.append(ob)
        if is_hair or name in ('Visage','Arms','Cheek'):
            # The FBX importer can drop part of a curved braid, eyelid or leaf quad.
            # Freeze the diagonal on the export copy, before assigning weights.
            import bmesh
            mesh=ob.data
            face_count=sum(p.loop_total-2 for p in mesh.polygons)
            bm=bmesh.new()
            try:
                bm.from_mesh(mesh)
                bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='EAR_CLIP')
                bm.to_mesh(mesh)
            finally:bm.free()
            mesh.update()
            assert len(mesh.polygons)==face_count and len(mesh.vertices)==len(src.data.vertices)
            assert all((p.co-ref.co).length<.00001 for p,ref in zip(mesh.vertices,src.data.vertices))
        if name=='Visage':morphs(ob,meta)
        refs={i['name']:ob.vertex_groups.new(name=i['name']) for i in info}
        buckets=defaultdict(list)
        for start,end,binding in D[name][-1]:
            for i in range(start,end):
                p=ob.data.vertices[i].co
                if is_hair:
                    weights=hair_weights(i,p) if name=='Hair' and hair_weights else {'Root':1}
                else:weights=bind_weights(binding,p)
                vals={k:round(v*255) for k,v in weights.items() if v>.002}
                for key,value in vals.items():buckets[key,value,sum(vals.values())].append(i)
        for (key,value,total),indices in buckets.items():
            refs[key].add(indices,value/total,'REPLACE')
        assert all(abs(sum(g.weight for g in v.groups)-1)<.001 for v in ob.data.vertices)
        # The first hairstyle attaches in head-local coordinates, facing -X in UE.
        mat=Matrix.Rotation(-pi/2,4,'Z')@Matrix.Translation((0,0,-151.77)) if is_hair else orient
        if is_hair and hair_space is not None:mat=hair_space
        if name=='Cheek':mat=mat@accessory_space(target)
        ob.data.transform(mat,shape_keys=True)
        ob.parent=rig
        ob.modifiers.new('Bind','ARMATURE').object=rig
        ob.select_set(True)
    b.context.view_layer.update()
    dest=out/(target+'.fbx')
    print('EXPORT',target,len(info),len(exports))
    result=b.ops.export_scene.stellar_blade_fbx(filepath=str(dest),use_selection=True,add_leaf_bones=False,
        use_mesh_modifiers=False,mesh_smooth_type='FACE',bake_anim=False,stellar_blade_show_log=False,
        axis_forward='-Z',axis_up='Y',use_tspace=False,path_mode='STRIP')
    assert 'FINISHED' in result
    for ob in exports:b.data.objects.remove(ob,do_unlink=True)
    b.data.objects.remove(rig,do_unlink=True)
    return dict(name=target,path=meta['path'].replace('SB/Content/','/Game/').split('.uasset')[0],
                skeleton=meta['skeleton'].split("'")[1].split('.')[0],bones=len(info),
                triangles=material_counts(objects,names))

def run(objects):
    parts=[]
    for tgt in [body,body+'_NoHair']:
        parts.append(export(objects,tgt,['Torso','Arms','Hands','Legs','Boots','Tail','Corsetry','Skirt']))
    for tgt in ['CH_P_EVE_Face_Jali3','CH_P_EVE_Face_003']:
        parts.append(export(objects,tgt,['Visage','Crystal']))
    parts.append(export(objects,'EVE_HR_01',['Hair']))
    (out/'exports.json').write_text(json.dumps(dict(parts=parts,materials=materials),indent=2))
