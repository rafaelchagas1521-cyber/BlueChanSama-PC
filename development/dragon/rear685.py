"""Compare D's authored rear silhouettes in their saved rest pose.

Run Blender with -b --factory-startup --python-exit-code 1 -P dragon/rear685.py.
Add -- --drape for V685 vs V686 using the final frames of settle685.py.
Use -- --nape for a close-up at the same frame.
The D fibre proxy is a studio shader. The solver runs separately.
"""
from pathlib import Path
import sys, json, hashlib
import bpy as b
from mathutils.kdtree import KDTree
import numpy as np
from mathutils import Vector as V

build = Path(__file__).resolve().parents[1] / 'build'
close = '--nape' in sys.argv
settled = close or '--drape' in sys.argv
out = build / ('Flux686' if settled else 'Flux685')
surface = build / 'dragon/surfaces'
b.ops.wm.open_mainfile(filepath=str(build / 'Outfit684/D-attachments.blend'), load_ui=False)
sc = b.context.scene
body = [sc.objects[n] for n in ('Torso', 'Arms', 'Hands', 'Legs', 'Tail', 'Corsetry', 'Skirt')]
for obj in sc.objects:
    obj.hide_render = True

def drape(mesh,xyz,source):
    directory = source / ('tail-rest-'+source.name)
    report = json.loads((directory/'tail.json').read_text(encoding='utf-8'))
    pak = source/'DragonD_Noble_Experimental/DragonD_05_Noble_P.ucas'
    assert report['clear_all'] and report['sha256']['hair']==hashlib.sha256(pak.read_bytes()).hexdigest()
    def spans(points):
        result = {}
        for level in (120,110,100,95,90,85,80,75):
            band = points[np.abs(points[:,2]-level)<3,0]
            if len(band)>16:
                result[level] = round(float(np.ptp(np.percentile(band,[5,95]))),2)
        return result
    measurements = dict(hair=report['sha256']['hair'],layers={})
    groups = {'DLayer'+str(i):set() for i in range(3)}
    for poly in mesh.polygons:
        key = mesh.materials[poly.material_index].name.partition('.')[0]
        if key in groups:
            groups[key].update(poly.vertices)
    points = []
    for key,ids in groups.items():
        trace = np.load(directory/(key+'-xyz.npy'),mmap_mode='r')
        assert len(trace)==121 and len(ids)==len(trace[0]), (key,len(ids),len(trace[0]))
        tree = KDTree(len(ids))
        for i,p in enumerate(trace[0]):
            tree.insert(p,i)
        tree.balance()
        index = list(ids)
        match = [tree.find(xyz[i]) for i in index]
        mapped = [j for _,j,_ in match]
        distance = max(d for _,_,d in match)
        assert distance<.002 and len(set(mapped))==len(ids), (key,distance,len(set(mapped)),len(ids))
        xyz[index] = trace[-1,mapped]
        points.append(trace[-1])
        measurements['layers'][key] = dict(count=len(ids),match_max_cm=distance,width_cm=spans(trace[-1]))
    mesh.vertices.foreach_set('co',xyz.ravel())
    mesh.update()
    final = np.concatenate(points)
    measurements.update(width_cm=spans(final),lowest_cm=float(final[:,2].min()))
    return measurements

def image(path, raw=False):
    im = b.data.images.load(str(path), check_existing=True)
    if raw:
        im.colorspace_settings.name = 'Non-Color'
        im.alpha_mode = 'CHANNEL_PACKED'
    return im

atlas = image(build / 'face6/surfaces/T_Fibre_M.tga', True)

def shader(m):
    if not m.node_tree:
        m.use_nodes = True
    tree = m.node_tree
    bsdf = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    return bsdf.inputs, tree.nodes.new, tree.links.new

def clothe(m, folder=surface, alias=None):
    name = alias or m.name.partition('.')[0]
    p, node, link = shader(m)
    for channel in 'ANM':
        path = folder / f'T_{name}_{channel}.tga'
        if not path.is_file():
            continue
        tex = node('ShaderNodeTexImage')
        tex.image = image(path, channel != 'A')
        if channel == 'A':
            link(tex.outputs[0], p['Base Color'])
            if name == 'Prism':
                link(tex.outputs[0], p['Emission Color'])
        elif channel == 'N':
            normal = node('ShaderNodeNormalMap')
            normal.inputs['Strength'].default_value = .65
            link(tex.outputs[0], normal.inputs['Color'])
            link(normal.outputs[0], p['Normal'])
        else:
            split = node('ShaderNodeSeparateXYZ')
            link(tex.outputs[0], split.inputs[0])
            link(split.outputs[1], p['Roughness'])
            link(split.outputs[2], p['Metallic'])

for mat in {m for ob in body for m in ob.data.materials}:
    clothe(mat)

def fibre(mesh):
    # Same D proxy atlas and strand-ID lookup as the close-up previews.
    uv = mesh.uv_layers.active.data
    for face in mesh.polygons:
        if not mesh.materials[face.material_index].name.startswith(('DFringe','DLayer')):
            continue
        for j in face.loop_indices:
            a = uv[j].uv.x
            lo,hi,band = (.678,.792,2) if .675<a<.80 else (.426,.478,5) if a<.481 else (.483,.522,6) if a<.7 else (.818,.981,3)
            uv[j].uv.x = (band+.03+.94*min(1,max(0,(a-lo)/(hi-lo))))/8
    for m in mesh.materials:
        if m.name.startswith('AntiqueGold'):
            clothe(m)
            continue
        p,node,link = shader(m)
        color = (.021,.014,.034,1)
        p['Base Color'].default_value = color
        p['Roughness'].default_value = .44
        if not m.name.startswith(('Ink','IrisSilk','DLayer','DFringe')):
            continue
        tex = node('ShaderNodeTexImage')
        tex.image = atlas
        split = node('ShaderNodeSeparateXYZ')
        link(tex.outputs[0],split.inputs[0])
        link(split.outputs[0],p['Alpha'])
        ramp = node('ShaderNodeValToRGB')
        for k,scale in enumerate((.21,2.16)):
            ramp.color_ramp.elements[k].color = tuple(scale*v for v in color[:3])+(1,)
        link(split.outputs[2],ramp.inputs[0])
        link(ramp.outputs[0],p['Base Color'])
        bump = node('ShaderNodeBump')
        bump.inputs['Distance'].default_value = .017
        bump.inputs['Strength'].default_value = .6
        link(split.outputs[1],bump.inputs['Height'])
        link(bump.outputs[0],p['Normal'])
        tangent = node('ShaderNodeTangent')
        tangent.direction_type = 'UV_MAP'
        link(tangent.outputs[0],p['Tangent'])
        p['Anisotropic'].default_value = .54

sc.render.engine = 'CYCLES'
sc.cycles.samples = 24
sc.cycles.max_bounces = 4
sc.cycles.transparent_max_bounces = 28
sc.cycles.use_denoising = True
sc.cycles.use_adaptive_sampling = True
try:
    pref = b.context.preferences.addons['cycles'].preferences
    pref.compute_device_type = 'OPTIX'
    pref.refresh_devices()
    for dev in pref.devices:
        dev.use = dev.type == 'OPTIX'
    if any(d.use for d in pref.devices):
        sc.cycles.device = 'GPU'
except (TypeError, RuntimeError):
    pass

sc.world = b.data.worlds.new('Rear studio')
sc.world.color = (.136,.151,.188)
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
aim = V((0,0,148 if close else 119))
b.ops.object.camera_add()
cam = sc.camera = b.context.object
cam.data.type = 'ORTHO'
cam.data.clip_end = 750
cam.data.ortho_scale = 116 if close else 204
sc.render.resolution_x,sc.render.resolution_y = (1530,1140) if settled else (2040,1520)
if close:
    sc.render.resolution_x,sc.render.resolution_y = 1300,808
separation = 29 if close else 51
cam.location = aim + V((0,380,8))
cam.rotation_euler = (aim-cam.location).to_track_quat('-Z','Y').to_euler()

def label(line, x, z, size, font):
    b.ops.object.text_add(location=(x,80,z),rotation=cam.rotation_euler)
    ob = b.context.object
    ob.data.body = line
    ob.data.align_x = 'CENTER'
    ob.data.align_y = 'CENTER'
    ob.data.size = size
    ob.data.font = b.data.fonts.load(str(Path('C:/Windows/Fonts')/font))
    ob.visible_shadow = False
    ob.visible_glossy = False
    ob.visible_diffuse = False
    mat = b.data.materials.new('Caption')
    mat.use_nodes = True
    tree = mat.node_tree
    emit = tree.nodes.new('ShaderNodeEmission')
    emit.inputs[0].default_value = (.91,.93,1.,1.)
    emit.inputs[1].default_value = 3
    tree.links.new(emit.outputs[0], next(n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
    ob.data.materials.append(mat)

# From +Y, positive world X is on the LEFT of the image.
measure = dict(scope='Full P95 minus P05 X span (cm), all layers by world Z +/-3 cm at frame 120, gravity only.')
versions = ('685','686') if settled else ('684','685')
for x,ver in zip((separation,-separation),versions):
    source = build / ('Flux'+ver)
    with b.data.libraries.load(str(source/'D-attachments.blend')) as (_,dst):
        dst.objects = ['Hair','Points','Crystal']
    hair,ears,horns = dst.objects
    for obj in [*dst.objects,*(o.copy() for o in body)]:
        sc.collection.objects.link(obj)
        obj.hide_render = False
        obj.location.x += x
    for m in ears.data.materials:
        if m.name.startswith('Auricle'):
            clothe(m,source/'surfaces','NobleAuricle')
        else:
            clothe(m)
    for m in horns.data.materials:
        if m.name.startswith('Prism'):
            clothe(m)
    fibre(hair.data)
    xyz = np.empty((len(hair.data.vertices),3),np.float32)
    hair.data.vertices.foreach_get('co',xyz.ravel())
    if settled:
        measure[ver] = drape(hair.data,xyz,source)
        print(ver,measure[ver]['width_cm'],flush=True)
    low = float(xyz[:,2].min())
    width = float(np.ptp(xyz[:,0]))
    print(ver,'Hair (cm), lowest Z and max width:',low,width,flush=True)
    label('V6.8.'+ver[-1],x,177 if close else 186,4.8 if close else 7.6,'seguisb.ttf')

for x in (-separation,separation):
    for offset,power,size,color in [
        ((-17,72,78),128000,65,(1,.87,.77)),
        ((14,73,-28),78000,60,(.76,.83,1)),
        ((-42,-40,35),133000,46,(.66,.79,1)),
        ((40,-35,52),115000,37,(1,.67,.50)),
    ]:
        target = V((x,0,121))
        b.ops.object.light_add(type='AREA',location=target+V(offset))
        lamp = b.context.object
        lamp.rotation_euler = (target-lamp.location).to_track_quat('-Z','Y').to_euler()
        lamp.data.energy = power
        lamp.data.color = color
        lamp.data.size = size
if settled:
    (out/'queda.json').write_text(json.dumps(measure,indent=2),encoding='utf-8')
filename = 'Queda-685-686.png' if settled else 'Comprimento-684-685.png'
sc.render.filepath = str(out/('Nuca-685-686.png' if close else filename))
b.ops.render.render(write_still=True)
