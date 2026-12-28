"""Local Blender posing scene with the original design and separate tail controls."""
from geometry import *
from binding import bind_weights, morphs

def generate(objects,sc):
    b.ops.object.select_all(action='DESELECT')
    b.ops.object.armature_add(enter_editmode=True)
    rig=b.context.object
    rig.name='D · pose rig'
    rig.data.name='Fitting + tail controls'
    rig.data.display_type='STICK'
    rig.show_in_front=False
    ed=rig.data.edit_bones
    ed.remove(ed[0])
    convert=Matrix(((0,-1,0,0),(-1,0,0,0),(0,0,1,0),(0,0,0,1)))
    for i,(node,matrix) in enumerate(zip(bones,world)):
        edit=ed.new(node['name'])
        edit.tail=(0,1,0)
        if node['parent']>=0:edit.parent=ed[bones[node['parent']]['name']]
        m=convert@matrix
        if m.to_3x3().determinant()<0:m=m@Matrix.Diagonal((-1,-1,-1,1))
        edit.matrix=m.normalized()
        edit.length=1.65
    tailpts=tail_curve()
    for k in range(16):
        joint=ed.new('D_Tail_%02d'%k)
        joint.head=tailpts[k*7]
        joint.tail=tailpts[k*7+7]
        joint.parent=ed['D_Tail_%02d'%(k-1)] if k else ed['Bip001-Pelvis']
        joint.use_connect=k>0
    b.ops.object.mode_set(mode='OBJECT')
    from mathutils.kdtree import KDTree
    line=KDTree(len(tailpts))
    for i,t in enumerate(tailpts):line.insert(t,i)
    line.balance()
    for name,ob in objects.items():
        buckets=defaultdict(list)
        if name=='Visage':morphs(ob,json.loads((local/'CH_P_EVE_Face_Jali3.json').read_text()))
        for start,end,binding in D[name][-1]:
            for i in range(start,end):
                p=ob.data.vertices[i].co
                if binding=='tail':
                    _,idx,_=line.find(p)
                    x=min(15,max(0,idx/7-.5))
                    j=int(x)
                    weights={'D_Tail_%02d'%j:1-(x-j),'D_Tail_%02d'%(j+1):x-j}
                else:weights=bind_weights(binding,p)
                vals={k:round(v*255) for k,v in weights.items() if v>.002}
                for key,value in vals.items():buckets[key,value,sum(vals.values())].append(i)
        for (key,value,total),indices in buckets.items():
            assert key in rig.data.bones
            vg=ob.vertex_groups.get(key) or ob.vertex_groups.new(name=key)
            vg.add(indices,value/total,'REPLACE')
        assert all(abs(sum(g.weight for g in v.groups)-1)<.001 for v in ob.data.vertices)
        ob.parent=rig
        ob.modifiers.new('Pose','ARMATURE').object=rig
    b.context.view_layer.update()
    def turn(name,axis,degrees):
        pb=rig.pose.bones[name]
        m=pb.matrix.copy()
        center=Matrix.Translation(m.translation)
        pb.matrix=center@Matrix.Rotation(math.radians(degrees),4,axis)@center.inverted()@m
        b.context.view_layer.update()
    # Store two inspection poses; artist controls remain editable.
    sc.frame_start=1
    sc.frame_end=2
    moved=[]
    for side,s in [('L',1),('R',-1)]:
        prefix='Bip001-'+side+'-'
        moved.extend([(prefix+'UpperArm','Y',s*13),(prefix+'Forearm','Y',s*4),(prefix+'Hand','Y',-s*9),
                      (prefix+'Thigh','Y',s*6.8),(prefix+'Foot','Y',-s*6.8)])
    moved.extend([('Bip001-Head','Z',-6),('D_Tail_04','X',-3),('D_Tail_09','Z',-3)])
    sc.frame_set(1)
    for name,axis,degrees in moved:
        rig.pose.bones[name].keyframe_insert('rotation_quaternion',frame=1)
    sc.frame_set(2)
    for name,axis,degrees in moved:
        turn(name,axis,degrees)
        rig.pose.bones[name].keyframe_insert('rotation_quaternion',frame=2)
    sc.timeline_markers.new('Fitting pose',frame=1)
    sc.timeline_markers.new('Silhouette check',frame=2)
    sc.frame_set(2)
    cam=sc.camera
    cam.location=(36,-520,103)
    cam.data.ortho_scale=192
    cam.rotation_euler=(V((0,0,91))-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x,sc.render.resolution_y=900,1350
    sc.render.filepath=str(out/'posed.png')
    sc.cycles.samples=12
    for area in b.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.overlay.show_overlays=False
            space.shading.color_type='TEXTURE'
            space.shading.light='STUDIO'
    b.ops.object.select_all(action='DESELECT')
    b.ops.wm.save_as_mainfile(filepath=str(out/'D-rig.blend'))
    b.ops.render.render(write_still=True)
