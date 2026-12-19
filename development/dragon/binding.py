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

def bind_weights(bind,p):
    x,y,z=p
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
        return distribution(z,prefix+'Hand',[(prefix+'Forearm',98,4),(prefix+'UpperArm',119,5),(prefix+'Clavicle',143,4)])
    if 'Finger' in bind:
        return distribution(z,bind+'2',[(bind+'1',pos[bind+'2'].z,.92),(bind,pos[bind+'1'].z,.83),(prefix+'Hand',pos[bind].z,.7)])
    return {bind:1.}

def eyelid(p,kind):
    # Arc around the orbit while keeping the lashes on the lid surface.
    from head import depth
    x,y,z=p
    a=abs(x)
    if y>-4.2 or not (1.36<a<6.85 and 159.4<z<165.42):return
    t=clamp((a-1.91)/4.38)
    edge=smooth((a-1.37)/1.08)*smooth((6.79-a)/1.18)
    mid=161.54+.875*t
    top=mid+.53+.92*sin(pi*t)
    bottom=mid-.16-.59*sin(pi*t)
    gap=top-bottom
    f=clamp((z-bottom)/gap)
    upper=f*smooth((165.42-z)/(165.42-top))
    lower=(1-f)*smooth((z-159.4)/(bottom-159.4))
    dz={'upliddown':-.91*gap*upper,'lolidup':.09*gap*lower,'eyeblink':gap*(.09-f)*min(1,upper+lower),
        'squint':gap*(.28*lower-.13*upper),'eyesquint':gap*(.28*lower-.13*upper),
        'uplidup':.32*upper,'loliddown':-.22*lower,'eyewide':.32*upper-.19*lower}[kind]*edge
    p.y+=depth(x,z+dz)-depth(x,z)
    p.z+=dz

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
        for vert in sk.data:
            x,y,z=vert.co
            if lid:
                if side*x>=0:eyelid(vert.co,base)
                continue
            sideweight=1 if not side else smooth(.5+side*x*.55)
            w=sideweight*smooth((-y-3)*.23)
            if not w:continue
            if base=='jawopen':
                a=smooth((156.15-z)*.9)*w
                vert.co+=V((0,.23*a,-1.26*a))
            elif base.startswith('jaw'):
                vert.co.y-=.57*w*smooth((157-z)*.55)
            elif 'brow' in base:
                vert.co.z+=w*.7*bell(z-164.3,1.04)*bell(abs(x)-3.8,2.56)*(-1 if 'down' in base else 1)
            elif 'pucker' in base:
                a=w*bell(z-155.55,.89)*bell(x,1.45)
                vert.co+=V((-.22*x*a,-.62*a,0))
            else:
                a=w*bell(z-155.52,1.02)*bell(abs(x)-1.84,.98)
                vert.co+=V((.164*x*a,0,.68*a*(-1 if base in ('lipcornerdown','mouthfrown') else 1)))

def export(objects,target,names):
    meta=json.loads((local/(target+'.json')).read_text())
    info,world,_=skeleton(target)
    reflect=Matrix.Diagonal((1,-1,1,1))
    orient=Matrix.Rotation(pi/2,4,'Z')
    is_hair=target=='EVE_HR_01'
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
        if name=='Visage':morphs(ob,meta)
        refs={i['name']:ob.vertex_groups.new(name=i['name']) for i in info}
        buckets=defaultdict(list)
        for start,end,binding in D[name][-1]:
            for i in range(start,end):
                p=ob.data.vertices[i].co
                weights={'Root':1} if is_hair else bind_weights(binding,p)
                vals={k:round(v*255) for k,v in weights.items() if v>.002}
                for key,value in vals.items():buckets[key,value,sum(vals.values())].append(i)
        for (key,value,total),indices in buckets.items():
            refs[key].add(indices,value/total,'REPLACE')
        assert all(abs(sum(g.weight for g in v.groups)-1)<.001 for v in ob.data.vertices)
        # The first hairstyle attaches in head-local coordinates, facing -X in UE.
        mat=Matrix.Rotation(-pi/2,4,'Z')@Matrix.Translation((0,0,-151.77)) if is_hair else orient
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
                skeleton=meta['skeleton'].split("'")[1].split('.')[0],bones=len(info))

def run(objects):
    parts=[]
    for tgt in [body,body+'_NoHair']:
        parts.append(export(objects,tgt,['Torso','Arms','Hands','Legs','Boots','Tail','Corsetry','Skirt']))
    for tgt in ['CH_P_EVE_Face_Jali3','CH_P_EVE_Face_003']:
        parts.append(export(objects,tgt,['Visage','Crystal']))
    parts.append(export(objects,'EVE_HR_01',['Hair']))
    (out/'exports.json').write_text(json.dumps(dict(parts=parts,materials=materials),indent=2))
