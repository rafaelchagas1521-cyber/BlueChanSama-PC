"""Separate, clothed, non-destructive body study for D. Run in Blender 5.2."""
import json, sys, math
from pathlib import Path
import bpy as b
import numpy as np
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
out=root/'build/BodyStudy67'
native={row['z']:row for row in json.loads((out/'eve.json').read_text())}
source=root/'models/D-sculpt.blend'
b.ops.wm.open_mainfile(filepath=str(source))
sc=b.context.scene
meshes={ob.name:ob for ob in sc.objects if ob.type=='MESH'}

def points(ob):
    data=np.empty((len(ob.data.vertices),3),dtype=np.float32)
    ob.data.vertices.foreach_get('co',data.ravel())
    return data
def cuts(ob):
    p=points(ob)
    edges=np.empty((len(ob.data.edges),2),dtype=np.int32)
    ob.data.edges.foreach_get('vertices',edges.ravel())
    a,c=p[edges[:,0]],p[edges[:,1]]
    store={}
    for z in native:
        crossed=(a[:,2]>z)!=(c[:,2]>z)
        u,v=a[crossed],c[crossed]
        if len(u):
            store[z]=u[:,:2]+(v[:,:2]-u[:,:2])*((z-u[:,2,None])/(v[:,2,None]-u[:,2,None]))
    return store
# The native surface is a close-fitting suit. Keep D's costume allowance and
# a slightly straighter waist; using the bare ratio would pinch the corset.
def envelope(ob,z):
    line=sections[ob][z]
    return np.array([np.ptp(line[:,0]),-line[:,1].min(),line[:,1].max()],dtype=float)
def dims(sample):
    return {k:round(float(v),3) for k,v in zip(('width','front','back','depth'),[*sample,sample[1]+sample[2]])}
def base(z):
    return np.array([native[z][k] for k in ('width','front','back')])
def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
def curve(z,anchors):
    # Cubic Hermite between heights, with flat extrema to avoid overshoot.
    xx,yy=np.array(anchors).T
    assert np.all(np.diff(xx)>0)
    slope=np.diff(yy)/np.diff(xx)
    m=np.zeros(len(xx))
    for k,(a,c) in enumerate(zip(slope[:-1],slope[1:]),1):
        if a*c>0:m[k]=2*a*c/(a+c)
    j=np.clip(np.searchsorted(xx,z,side='right')-1,0,len(xx)-2)
    span=xx[j+1]-xx[j]
    t=np.clip((z-xx[j])/span,0,1)
    return yy[j]+(yy[j+1]-yy[j])*smooth(t)+span*t*(1-t)*((1-t)*m[j]-t*m[j+1])

regions=[('Legs',76),('Legs',80),('Skirt',88),('Skirt',100),('Corsetry',108),('Corsetry',116),
         ('Corsetry',120),('Corsetry',128),('Corsetry',132)]
moving=('Torso','Arms','Legs','Corsetry','Skirt')
sections={n:cuts(meshes[n]) for n in ('Legs','Skirt','Corsetry')}
def target_ratio(name,z,left,depth,axis):
    measured=envelope(name,z)
    if axis==0:return (base(z)[0]+left)/measured[0]
    return (sum(base(z)[1:])+depth)/sum(measured[1:])

def deform(name,p):
    x,y,z=p.astype(float).T
    lateral=np.abs(x)
    if name=='Legs':
        # Keep the ankle, the knee bend height and the existing joint axes.
        # Fit both stocking and exposed thigh through the same continuous map.
        cx=15.7-.066*z
        cy=5.93-.069*z
        dx=.67*smooth((z-49)/18)
        leg_scale=[]
        depth_scale=[]
        for h in [66,72,80]:
            native_w=base(h)[0]
            axis=15.7-.066*h
            current=envelope(name,h)[0]
            target=(native_w+1.1-2*(axis-.67))/(current-2*axis)
            leg_scale.append((h,np.clip(target,.806,.938)))
            depth_scale.append((h,np.clip(target_ratio(name,h,0,1.7,1),.808,.945)))
        sw=curve(z,[(30,1),(43,.992),(55,.945),*leg_scale,(90,.884)])
        sd=curve(z,[(30,1),(43,.982),(55,.941),*depth_scale,(90,.84)])
        x=np.sign(x)*(cx-dx+(lateral-cx)*sw)
        y=cy+(y-cy)*sd+smooth((z-50)/23)*1.05
    else:
        def wr(h,margin):return target_ratio('Corsetry',h,margin,0,0)
        # One displacement field for corset, lace, stays, upper torso and
        # connecting sleeves. Fade it before reaching the neck and wrists.
        sw=curve(z,[(79,.928),(92,.926),(104,.912),(108,wr(108,.95)),(116,wr(116,2.24)),
                    (120,wr(120,3.49)),(128,wr(128,4.94)),(132,wr(132,3.15)),
                    (136,.845),(140,.925),(144,.987),(147,1)])
        sd=curve(z,[(79,.848),(92,.838),(104,.857),(110,.909),(116,.93),
                    (122,.895),(128,.84),(132,.86),(137,.821),(142,.928),(147,1)])
        waist=curve(z,[(79,0),(99,-.29),(108,-.66),(117,-1.46),(125,-1.09),
                       (132,-.69),(137,-.44),(144,-.1),(147,0)])
        if name=='Skirt':
            influence=np.ones(len(z))
        else:
            influence=1-smooth((lateral-(15.6+6.8*smooth((121-z)/19)))/10.5)
            # Preserve shoulder sockets and avoid pulling arm vertices into
            # the torso when both share one remeshed skin.
            socket=smooth((lateral-10.8)/6.6)*smooth((y+7.1)/4)
            influence*=1-.43*socket*smooth((z-115)/20)
        # Bring the upper profile down toward the suit's peak instead of
        # leaving high, almost spherical cups on a slimmer rib cage.
        upper=curve(z,[(122,0),(125,.15),(131,-1.03),(137,-1.83),(142,-.82),(146,0)])
        upper*=smooth((-y-4.7)/7.6)*influence
        z+=upper
        x*=1+(sw-1)*influence
        y+=((sd-1)*y+waist)*influence
    result=np.array([x,y,z],dtype=np.float32).T.copy()
    assert np.isfinite(result).all() and np.array_equal(result[z>=147],p[z>=147])
    if name=='Legs':assert np.array_equal(result[z<=30],p[z<=30])
    return result

def measure():
    return {f'{n}-{z}':dims(envelope(n,z)) for n,z in regions}

# A single slider can be adjusted in Blender without rebaking the outfit.
control=b.data.objects.new('D • Proporções',None)
sc.collection.objects.link(control)
control['Estudo']=1.0
control.id_properties_ui('Estudo').update(min=0,max=1,description='0 = modelo D anterior. 1 = estudo a partir da EVE.')
control.empty_display_size=4
control.location=(0,0,-5)
report={'base':'CH_P_EVE_09','units':'cm','native':{f'{n}-{z}':dims(base(z)) for n,z in regions},
        'original':measure(),'quality':{}}
b.context.preferences.filepaths.save_version=0
pristine={n:points(obj) for n,obj in meshes.items()}
for n in moving:
    ob=meshes[n]
    old=pristine[n]
    new=deform(n,old)
    if np.array_equal(old,new):continue
    tri=np.empty((len(ob.data.loop_triangles),3),dtype=np.int32)
    ob.data.loop_triangles.foreach_get('vertices',tri.ravel())
    def normals(p):
        a,u,v=p[tri].transpose(1,0,2)
        return np.cross(u-a,v-a)
    a,c=normals(old),normals(new)
    l=np.linalg.norm(a,axis=1)
    idx=l>.0001
    relative=np.linalg.norm(c[idx],axis=1)/l[idx]
    reverse=int(((a[idx]*c[idx]).sum(axis=1)<0).sum())
    report['quality'][n]=dict(reversed=reverse,min_area_ratio=round(float(relative.min()),4),
                              max_area_ratio=round(float(relative.max()),4),vertices=len(old))
    assert reverse==0 and relative.min()>.24,(n,report['quality'][n])
    ob.shape_key_add(name='D • anterior')
    key=ob.shape_key_add(name='D • estudo EVE')
    key.data.foreach_set('co',new.ravel())
    key.value=1
    driver=key.driver_add('value').driver
    driver.type='AVERAGE'
    var=driver.variables.new()
    var.type='SINGLE_PROP'
    var.targets[0].id=control
    var.targets[0].data_path='["Estudo"]'

def evaluate(factor):
    control['Estudo']=float(factor)
    control.update_tag()
    b.context.view_layer.update()
    graph=b.context.evaluated_depsgraph_get()
    return {name:obj.evaluated_get(graph) for name,obj in meshes.items()}
for ratio in [0,.5,1]:
    evaluated=evaluate(ratio)
    for n,ob in evaluated.items():
        old=pristine[n]
        p=points(ob)
        if n not in moving or ratio==0:
            assert np.array_equal(p,old),n
        else:
            assert np.allclose(p,old+ratio*(deform(n,old)-old),atol=1e-5),n
            assert np.array_equal(old[old[:,2]>=147],p[old[:,2]>=147])
sections={n:cuts(evaluated[n]) for n in sections}
report['study']=measure()
for key,m in report['study'].items():
    print(key,'EVE, D, study',[(i['width'],i['depth']) for i in [report['native'][key],report['original'][key],m]])
    assert m['width']<report['original'][key]['width']
print(report['quality'])
(out/'medidas.json').write_text(json.dumps(report,indent=2))
b.ops.object.select_all(action='DESELECT')
control.select_set(True)
b.context.view_layer.objects.active=control
sc.render.filepath='//D-estudo.png'
b.ops.wm.save_as_mainfile(filepath=str(out/'D-estudo.blend'))
# Render two independent actors in a shared orthographic studio. Neither
# comparison objects nor cameras are saved in the editable single-actor file.
if '--render' in sys.argv:
    from mathutils import Matrix
    source_actors=[]
    for name,ob in meshes.items():
        copy=ob.copy()
        if ob.data.shape_keys:
            copy.data=ob.data.copy()
            copy.data.shape_keys.animation_data_clear()
            copy.data.shape_keys.key_blocks[1].value=0
        sc.collection.objects.link(copy)
        source_actors.append(copy)
    sc.cycles.samples=8
    sc.cycles.max_bounces=4
    sc.render.resolution_percentage=100
    sc.render.resolution_x=1400
    sc.render.resolution_y=1230
    sc.world.color=(.108,.123,.173)
    sc.cycles.use_denoising=True
    cam=sc.camera
    cam.data.type='ORTHO'
    cam.location=(0,-500,96)
    cam.rotation_euler=(math.pi/2,0,0)
    cam.data.ortho_scale=242
    for ob in sc.objects:
        if ob.type=='LIGHT':
            ob.location*=2.8
            ob.location.z-=145
            ob.rotation_euler=(Vector((0,0,111))-ob.location).to_track_quat('-Z','Y').to_euler()
            ob.data.energy*=6.85
            ob.data.size*=2.6
    def label(name,x,color):
        b.ops.object.text_add(location=(x,-110,194),rotation=(math.pi/2,0,0))
        ob=b.context.object
        ob.data.body=name
        ob.data.align_x='CENTER'
        ob.data.align_y='CENTER'
        ob.data.size=5.2
        ob.data.space_character=1.1
        m=b.data.materials.new(name)
        m.use_nodes=True
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value=(*color,1.)
        p.inputs['Emission Color'].default_value=(*color,1.)
        p.inputs['Emission Strength'].default_value=1.35
        ob.data.materials.append(m)
    label('D   /   ANTERIOR',-59,(.79,.67,.46))
    label('D   /   ESTUDO EVE',59,(.36,.81,.85))
    for key,angle in [('frente',0),('perfil',-math.pi/2),('tres-quartos',-.64)]:
        offset=-10 if key=='perfil' else 0
        for actor,x in [(source_actors,-59),(meshes.values(),59)]:
            for obj in actor:
                obj.location=(x+offset,0,0)
                obj.rotation_euler=(0,0,angle)
        sc.render.filepath=str(out/(key+'.png'))
        b.ops.render.render(write_still=True)
