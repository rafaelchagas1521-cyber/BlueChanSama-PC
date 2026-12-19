"""Local fitting rig from the FBX add-on's reference pose. No game data in Git."""
from pathlib import Path
import bpy as b, json
from mathutils import Vector, Matrix, Quaternion
root=Path(__file__).resolve().parents[1]
source=root/'.local/FBX/addon/sb-json/CH_P_EVE_01_Skeleton.json'
skeleton=next(x['ReferenceSkeleton'] for x in json.loads(source.read_text()) if 'ReferenceSkeleton' in x)
info=skeleton['FinalRefBoneInfo']
poses=skeleton['FinalRefBonePose']
world=[]
pos={}
for bone,p in zip(info,poses,strict=True):
    q=Quaternion([p['Rotation'][k] for k in 'WXYZ'])
    v=Vector([p['Translation'][k] for k in 'XYZ'])
    scale=Vector([p['Scale3D'][k] for k in 'XYZ'])
    m=Matrix.LocRotScale(v,q,scale)
    parent=bone['ParentIndex']
    world.append(world[parent]@m if parent>=0 else m)
    x,y,z=world[-1].translation
    pos[bone['Name']]=Vector((-y,x,z))
print('BONES',len(world))
for key,p in pos.items():
    if key in ["Bip001-Pelvis","Bip001-Head"] and not any(t in key for t in ['Finger','Toe','-R-']):
        print(key,tuple(round(c,2) for c in p))

# Convert the reference's landmarks to the study's front (-Y).
b.ops.wm.open_mainfile(filepath=str(root/'models/D-study.blend'))
b.ops.object.armature_add(enter_editmode=True)
rig=b.context.object
rig.name='Eve_landmarks_preview_only'
rig.show_in_front=True
rig.data.display_type='STICK'
bones=rig.data.edit_bones
bones.remove(bones[0])
def add(name,end,parent=None):
    bone=bones.new(name)
    bone.head=pos[name]
    bone.tail=pos[end] if isinstance(end,str) else end
    if parent:bone.parent=bones[parent]
    assert bone.length>.01
spine=['Bip001-'+s for s in ('Pelvis','Spine','Spine1','Spine2','Neck','Head','HeadNub')]
for i,name in enumerate(spine[:-1]):
    add(name,spine[i+1],spine[i-1] if i else None)
for side in ['L','R']:
    prefix='Bip001-'+side+'-'
    for parts,parent,offset in [(('Clavicle','UpperArm','Forearm','Hand'),spine[3],(0,0,-10)),(('Thigh','Calf','Foot'),spine[0],(0,-12,-7))]:
        for i,part in enumerate(parts):
            name=prefix+part
            add(name,prefix+parts[i+1] if i+1<len(parts) else pos[name]+Vector(offset),parent)
            parent=name
b.ops.object.mode_set(mode='OBJECT')
def smooth(z,center,width):
    f=max(0,min(1,(z-center+width)/(2*width)))
    return f*f*(3-2*f)
def weights(z,start,transitions):
    result={start:1.}
    for dst,center,width in transitions:
        a=smooth(z,center,width)
        result={n:w*(1-a) for n,w in result.items()}
        result[dst]=a
    return result
for obj in list(b.context.scene.objects):
    if obj.type!='MESH' or obj.parent:continue
    part=obj.name.split('.')[0]
    verts=[obj.matrix_world@v.co for v in obj.data.vertices]
    mid=sum(verts,Vector())/len(verts)
    side='L' if mid.x>0 else 'R'
    prefix='Bip001-'+side+'-'
    inv=obj.matrix_world.inverted()
    arm=part in ('Arm','Sleeve','Cuff','Ruffle','Palm','Thumb','Finger','Ruffle trim')
    leg=part in ('Thigh','Stocking','Boot','Band','Platform','Toe','Boot lace','Garter','Lace band','Buckle')
    head=obj.users_collection[0].name in ('01_Face','02_Hair','03_Horns') or part=='Head form'
    for v,p in zip(obj.data.vertices,verts):
        z=p.z
        if arm:
            fore=prefix+'Forearm'
            upper=prefix+'UpperArm'
            hand=prefix+'Hand'
            w=weights(z,hand,[(fore,99,3),(upper,119,5)])
            s=1 if side=='L' else -1
            p+=sum(((pos[name]-Vector((x*s,y,h)))*w[name] for name,x,y,h in [(upper,16,0,142),(fore,30,0,120),(hand,42,-1,100)]),Vector())
        elif leg:
            w=weights(z,prefix+'Foot',[(prefix+'Calf',15,5),(prefix+'Thigh',54,6)])
            p.x+=(1 if side=='L' else -1)*max(0,5*(1-z/95))
            p.y+=min(0,-5+z*.063)
        elif head:
            w={spine[5]:1}
            p.z-=1.5
        else:
            w=weights(z,spine[0],[(spine[1],110,5),(spine[2],120,5),(spine[3],129,4),(spine[4],146,3)])
        v.co=inv@p
        for name,value in w.items():
            if value>0:
                vg=obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
                vg.add([v.index],value,'REPLACE')
    obj.modifiers.new('Fitting only','ARMATURE').object=rig
    obj.parent=rig
tail=b.data.objects['TailRig_Study']
constraint=tail.constraints.new('CHILD_OF')
constraint.target=rig
constraint.subtarget=spine[0]
constraint.inverse_matrix=(rig.matrix_world@rig.pose.bones[spine[0]].matrix).inverted()
b.context.view_layer.update()
for obj in b.context.scene.objects:
    if obj.type=='MESH':
        assert obj.find_armature(),obj.name
        assert all(abs(sum(g.weight for g in v.groups)-1)<1e-4 for v in obj.data.vertices),obj.name
print('Weighted meshes:',sum(o.type=='MESH' for o in b.context.scene.objects))
b.context.scene.render.filepath='//fit.png'
b.ops.wm.save_as_mainfile(filepath=str(root/'build/D-fit.blend'))
b.ops.render.render(write_still=True)

