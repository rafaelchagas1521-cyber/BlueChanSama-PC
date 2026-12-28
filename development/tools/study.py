"""Build the D fitting study. All measurements are provisional centimeters."""
import bpy as b
from math import sin, cos, pi, exp, sqrt
from mathutils import Vector
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plugins import root

b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=.01
scene.tool_settings.use_keyframe_insert_auto=False
scene.render.fps=30
scene.world=b.data.worlds.new("Studio")
scene.world.color=(.035,.045,.08)
groups={}
def group(name):
    global col
    col=b.data.collections.new(name)
    scene.collection.children.link(col)
    groups[name]=col

def link(obj):
    for old in list(obj.users_collection): old.objects.unlink(obj)
    col.objects.link(obj)
    return obj

def mat(name,rgb,metal=0,rough=.4,glow=0):
    m=b.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',m.diffuse_color),('Metallic',metal),('Roughness',rough),
                ('Emission Color',m.diffuse_color),('Emission Strength',glow)]:
        p.inputs[k].default_value=v
    return m

black=mat('Onyx leather',(.012,.011,.028),.28,.3)
blue=mat('Satin',(.021,.025,.088),.1,.38)
edge=mat('Cobalt',(.025,.09,.65),.48,.24)
gold=mat('Antique gold',(.78,.42,.13),.86,.27)
horn=mat('Azure',(.008,.18,.96),.5,.17,.45)
ice=mat('Ice',(.015,.65,1),.32,.18,1.2)
hair=mat('Indigo',(.009,.012,.055),.24,.27)
proxy=mat('Fit dummy',(.34,.29,.32),0,.65)
mesh=mat('Mesh',(.087,.06,.095),.04,.6)
pink=mat('Iris',(.85,.01,.26),.1,.18,.45)
def ball(name,pos,size,m):
    b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=pos)
    o=link(b.context.object)
    o.scale=size
    o.name=name
    o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o

def surface(name,rows,m,closed=True):
    n=len(rows[0])
    verts=[v for row in rows for v in row]
    faces=[(k+j,k+(j+1)%n,k+n+(j+1)%n,k+n+j)
           for k in range(0,len(verts)-n,n) for j in range(n)]
    if closed: faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    data=b.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    assert not data.validate(),name
    data.update()
    o=link(b.data.objects.new(name,data))
    data.materials.append(m)
    uv=data.uv_layers.new(name='UVMap')
    for p in data.polygons:
        if p.index>=n*(len(rows)-1):
            for i in p.loop_indices:
                a=2*pi*data.loops[i].vertex_index/n
                uv.data[i].uv=(.5+.45*cos(a),.5+.45*sin(a))
            continue
        p.use_smooth=True
        y,x=divmod(p.index,n)
        for i,(u,v) in zip(p.loop_indices,[(0,0),(1,0),(1,1),(0,1)]):
            uv.data[i].uv=((x+u)/n,(y+v)/(len(rows)-1))
    return o

def lathe(name,rings,m,x=0,y=0,fold=0):
    rows=[]
    for z,w,d in rings:
        row=[]
        for j in range(160 if fold else 48):
            a=2*pi*j/(160 if fold else 48)
            f=1+fold*cos(20*a+.05*z)
            row.append((x+w*f*cos(a),y+d*f*sin(a),z+fold*6*cos(20*a)))
        rows.append(row)
    return surface(name,rows,m,not fold)

def tube(name,points,radii,m,n=12):
    pts=list(map(Vector,points))
    rows=[]
    u=Vector((0,1,0))
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        if abs(u.dot(t))>.99:u=Vector((1,0,0))
        v=t.cross(u).normalized()
        u=v.cross(t).normalized()
        r=radii[i] if isinstance(radii,list) else radii
        rows.append([p+r*(u*cos(2*pi*j/n)+v*sin(2*pi*j/n)) for j in range(n)])
    return surface(name,rows,m)

group('00_Fit_Dummy')
lathe('Form',[(85,16,10),(98,17,12),(113,11,8),(136,16,11),(144,18,9),(148,6,5),(157,5,5)],proxy)
# Narrow the jaw and slope the forehead on the neutral fitting form.
lathe('Head form',[(152.6,1.5,3),(154,4.3,6.5),(156,6,7.6),(160,8,8.7),(164,8.9,9),(169,9.2,9.2),(173,7,7),(175,3,3)],proxy)
for s in [-1,1]:
    tube('Thigh',[(s*9,0,91),(s*9,0,83),(s*10,0,69)], [9,9.3,8],proxy,32)
    tube('Arm',[(s*16,0,142),(s*22,0,135),(s*30,0,120),(s*42,-1,100)], [5,5.4,4,2.4],proxy)
    ball('Palm',(s*44,-1,96),(3,2,5),proxy).rotation_euler.y=-s*.45

    for i in range(4):
        tube('Finger',[(s*(44+i-1),-1,94),(s*(45.5+i-1),-1.5,89+abs(1-i)*.55)],[.59,.39],proxy)
    tube('Thumb',[(s*42,-1,96),(s*40,-2,92)],[.9,.55],proxy)
group('01_Face')
ball('Nose guide',(0,-8.74,162),(.85,.86,1.28),proxy)
for s in [-1,1]:
    tube('Ear',[(s*7,0,163),(s*10,0,164),(s*14,1,166)],[2.5,1.8,.08],proxy)
    ball('Eye guide',(s*3.7,-8.15,164),(1.9,.54,.87),black).rotation_euler.z=s*.38
    tube('Lid',[(s*1.95,-8.96,164),(s*3.7,-8.5,164.85),(s*5.3,-7.35,164.65),(s*6,-7.1,165.2)],[.1,.23,.24,.015],black)
    ball('Iris',(s*3.6,-8.6,164),(.7,.23,.7),pink)
    ball("Pupil",(s*3.6,-8.81,164),(.34,.16,.53),black)
    for j in range(4):
        ball('Cheek scale',(s*(5.8-.48*j),-6.85-.31*j,162-.63*j),(.48,.36,.55),edge if j%2 else ice)
ball('Lip guide',(0,-8.4,158.5),(1.63,.46,.47),edge)

group('02_Hair')
ball('Crown',(0,2,167),(10.3,9.7,11),hair)

for i in range(-5,6):
    a=i/5
    tube('Fringe',[(a*3,-2,177),(a*6,-7,174),(a*8,-9+3*a*a,169),(a*8+.6,-9.4+3*a*a,165.8+sin(i))],[1,2,1.4,.06],hair)
    tube('Lock',[(a*8,4,171),(a*10,7,159),(a*14,12,139),(a*20,16,118),(a*21+2*sin(i),17,99),(a*17,19,79+6*cos(i))],[2,3,3.5,3,2,.06],hair)
for s in [-1,1]:
    ball('Bun',(11*s,3,173),(4,4,4),hair)
    tube('Temple',[(7*s,-5,172),(8*s,-6,163),(9*s,-5,156),(7*s,-7,151)],[2,1.6,1,.05],hair)

group('03_Horns')
for s in [-1,1]:
    obj=tube('Crystal',[(s*x,-5+y,z) for x,y,z in [(7,1,168),(9,0,171),(10,0,174),(9.5,0,177),(8,1,180),(7.5,2,183),(8,3,185)]],[2,2.7,2.5,2,1.3,.65,.06],horn,10)
    obj.data.materials.append(ice)
    obj.data.materials.append(edge)
    for p in obj.data.polygons:
        p.use_smooth=False
        p.material_index=1 if p.index<11 else 2 if p.index>=32 else 0

group('04_Outfit')
lathe('Choker',[(146,7,6.5),(150,5.9,5.6),(153,5.7,5.4)],black)
lathe('Corset',[(101,17.3,12.5),(107,14.4,11),(113,12.2,9.5),(119,13.3,10),(128,16.5,12),(131,17,12)],black)
for z,w,d in [(80,25,21),(89,22,18)]:
    lathe('Pleats',[(z,w,d),(z+5,w-1.8,d-1.7),(100,17,13),(105,15,11.6)],blue,fold=.075)
    lathe('Hem',[(z,w+.18,d+.18),(z+1.1,w-.2,d-.18)],edge,fold=.075)
for s in [-1,1]:
    ball('Bodice',(s*7.3,-7,130),(8.9,7,7.4),black)
    for j in range(11):
        a=(j/10-.5)*2.55
        ball('Scallop',(s*(7.3+8.7*sin(a)),-8.3,130+7.3*cos(a)),(1.31,1.45,.98),blue)
    for j in range(2):
        z=148+j*2.4
        tube('Clasp',[(0,-6.5,z),(s*1.65,-6.3,z)],.18,gold)
    tube('Halter',[(s*5,-4,149),(-s*2,-9,144),(-s*11,-11,136)],.6,black)
    tube("Piping",[(s*11,-10,104),(s*8,-7.6,113),(s*10,-9.3,124)],.31,gold)
    for j in range(6):
        z=104+j*3.5
        y=lambda h:-10-.021*(h-113)**2
        tube('Lace',[(s*2.4,y(z),z),(-s*2.4,y(z+3.5),z+3.5)],.19,gold)
        ball('Grommet',(s*2.4,y(z),z),(.46,.37,.46),gold)
    x=s*10
    tube('Sleeve',[(s*22,0,135),(s*30,0,120),(s*39,0,106),(s*42,-1,100)], [6,5,5,3],mesh,24)
    tube('Ruffle',[(s*21,0,136),(s*24,0,131)],[6,8],blue)
    for j in range(12):
        a=pi*j/6
        ball('Ruffle trim',(s*(24+6.3*cos(a)),7.4*sin(a),131+3.8*cos(a)),(1.65,1.8,1.25),edge)
        ball('Lace band',(x+8.1*cos(a),8.13*sin(a),71),(1.9,1.8,1.36),black)
    tube('Cuff',[(s*41,-1,102),(s*43,-1,99)],[3.6,3.8],black)
    for j in range(3):
        z=73+3*j
        ball('Buckle',(s*10,-9.7-(z-73)*.33,z),(.91,.3,.4),gold)
    tube('Garter',[(s*10,-8,68),(s*11,-13,83)],.58,black)
    lathe('Stocking',[(17,4.3,5),(30,6,6.6),(39,5.5,6),(49,5,5.5),(59,6.7,7.2),(70,8.2,8.3)],mesh,x)
    lathe('Band',[(67,8,8.2),(71,8.6,8.7)],black,x)
    lathe('Boot',[(5,5.7,7),(14,4.8,5.7),(25,5.9,6.6)],black,x)
    lathe('Platform',[(0,5.9,11),(4,6,11),(6,5.9,10)],black,x,-4)
    ball('Toe',(x,-5,6),(5.9,10,4.5),black)
    for j in range(5):
        for k in (-1,1):
            tube('Boot lace',[(x+k*2,-6.6,10+j*3),(x-k*2,-6.6,13+j*3)],.14,gold)

group('05_Tail')
def path(t):
    return Vector((42*sin(1.52*pi*t)*(1-exp(-7*t)),14+27*sin(2.4*t),94-83*sin(2.45*t)))
N=16
pts=[path(i/64) for i in range(65)]
tail=tube('Tail',pts,[7.4-5.9*i/64 for i in range(65)],blue,20)
b.ops.object.armature_add(enter_editmode=True)
rig=link(b.context.object)
rig.name='TailRig_Study'
bones=rig.data.edit_bones
bones.remove(bones[0])
names=[]
for i in range(N):
    bone=bones.new('Tail_%02d'%i)
    bone.head,bone.tail=pts[4*i],pts[4*i+4]
    if i:
        bone.parent=bones[names[-1]]
        bone.use_connect=True
    names.append(bone.name)
b.ops.object.mode_set(mode='OBJECT')
def bind(o,positions):
    groups=[o.vertex_groups.new(name=name) for name in names]
    for i,t in enumerate(positions):
        a=max(0,min(N-1,t*N-.5))
        j=int(a)
        groups[j].add([i],1-(a-j),'REPLACE')
        if a>j:groups[j+1].add([i],a-j,'REPLACE')
    o.modifiers.new('Tail deform','ARMATURE').object=rig
    o.parent=rig
    assert all(abs(sum(g.weight for g in v.groups)-1)<.0001 for v in o.data.vertices)
bind(tail,[(v.index//20)/64 for v in tail.data.vertices])
for i in range(3,32):
    t=i/32
    p=path(t)
    d=(path(t+.01)-p).normalized()
    normal=Vector((-d.z,0,d.x)).normalized()
    r=7.4-5.9*t
    for s in [-1,1]:
        u=(normal*s+Vector((0,-.55,0))).normalized()
        scale=tube('Keel',[p+u*r*.75,p+u*r+d*2,p+u*(r+2+6*t**8)+d*6],[r*.5,r*.44,.05],horn if t>.87 else blue,6)
        bind(scale,[t]*len(scale.data.vertices))
for s in [-1,1]:
    for i in range(3):
        p=pts[-1]-d*(i*4)
        fin=tube('Crystal barb',[p,p+4*d+s*3*normal,p+9*d+s*(6-i)*normal],[1.7,2,.05],edge if i==2 else horn,8)
        bind(fin,[1-i*.016]*len(fin.data.vertices))
tip=tube('Fin',[pts[-1],pts[-1]+d*6,pts[-1]+d*15+normal*3],[2,3,.05],horn,8)
bind(tip,[1]*len(tip.data.vertices))

group('06_Studio')
for x,y,z,power,color in [(-120,-180,240,800000,(1,.84,.72)),(160,-60,160,490000,(.55,.67,1)),(-65,90,190,1100000,(.4,.55,1))]:
    b.ops.object.light_add(type='AREA',location=(x,y,z))
    l=link(b.context.object)
    l.data.energy=power
    l.data.color=color
    l.data.size=110
    l.rotation_euler=(Vector((0,0,105))-l.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(100,-440,130))
cam=link(b.context.object)
cam.data.type='ORTHO'
cam.data.ortho_scale=205
cam.data.clip_end=2000
cam.rotation_euler=(Vector((0,0,92))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.camera=cam
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.shading.color_type='MATERIAL'
        area.spaces.active.overlay.show_overlays=False
scene.render.engine='CYCLES'
scene.cycles.samples=4
scene.render.resolution_x=512
scene.render.resolution_y=768
scene.render.resolution_percentage=100
scene.render.filepath='//study.png'
b.context.preferences.filepaths.save_version=0
b.ops.object.select_all(action='DESELECT')
b.ops.wm.save_as_mainfile(filepath=str(root/'models'/'D-study.blend'))
# UE 4.26 ignores the Blender container only when it is named Armature.
rig.name='Armature'
for key,c in groups.items():
    if key.startswith(('00','06')):continue
    b.ops.object.select_all(action='DESELECT')
    for ob in c.objects:ob.select_set(True)
    b.context.view_layer.objects.active=c.objects[0]
    dest=root/'build'/(key+'.fbx')
    result=b.ops.export_scene.stellar_blade_fbx(filepath=str(dest),use_selection=True,add_leaf_bones=False,bake_anim=False,stellar_blade_show_log=False,stellar_blade_fix=False)
    assert 'FINISHED' in result and dest.stat().st_size>1000
b.ops.render.render(write_still=True)

