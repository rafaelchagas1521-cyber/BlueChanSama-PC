"""Render the settled D hair on the same clothed body and fixed tail.

Blender -b --factory-startup --python-exit-code 1 -P dragon/rear687.py
Run after the 686 and 687 settle jobs. Append -- --prototype to check
framing at lower resolution using the 686 inputs on both sides.
Append -- --pitch for the 15 degree hip comparison only (pitch-Flux*/DLayer*-xyz.npy).
"""
from pathlib import Path
import hashlib
import json
import sys

import bpy as b
import numpy as np
from mathutils import Vector as V
from mathutils.kdtree import KDTree

build = Path(__file__).resolve().parents[1] / 'build'
prototype = '--prototype' in sys.argv
pitch = '--pitch' in sys.argv
out = build / 'Rear687'
if prototype:
    out /= 'prototype'
out.mkdir(exist_ok=True, parents=True)
surface = build / 'dragon/surfaces'
outfit = build / 'Outfit684/D-attachments.blend'
b.ops.wm.open_mainfile(filepath=str(outfit), load_ui=False)
sc = b.context.scene
body = [sc.objects[n] for n in ('Torso', 'Arms', 'Hands', 'Legs', 'Tail', 'Corsetry', 'Skirt')]
for obj in sc.objects:
    obj.hide_render = True


def coords(mesh):
    xyz = np.empty((len(mesh.vertices), 3), np.float32)
    mesh.vertices.foreach_get('co', xyz.ravel())
    return xyz


def world(name):
    evaluated = sc.objects[name].evaluated_get(b.context.evaluated_depsgraph_get())
    mat = np.array(evaluated.matrix_world)
    return coords(evaluated.data) @ mat[:3, :3].T + mat[:3, 3]


tail = world('Tail')
skirt = world('Skirt')
body_hash = hashlib.sha256(outfit.read_bytes()).hexdigest()


def profile(hair):
    # Project onto the YZ plane (same viewing axis as Perfil). Compare
    # the inner percentile of the hair and outer percentile of the tail
    # to avoid single outlying fibres. This is not a collision test.
    result = {}
    for z in (140, 130, 120, 115, 110, 105, 102, 100, 98, 95, 90, 85, 80, 75, 70, 65, 60):
        band = hair[np.abs(hair[:, 2] - z) <= 1.5]
        if len(band) < 10:
            continue
        lo, center, hi = np.percentile(band[:, 1], [5, 50, 95])
        width = np.ptp(np.percentile(band[:, 0], [5, 95]))
        row = dict(hair_y_cm=[round(float(a), 2) for a in (lo, center, hi)],
                   width_cm=round(float(width), 2))
        # Ignore the upturned tip on the far side of the model.
        cut = tail[(np.abs(tail[:, 2] - z) <= 1.5) & (tail[:, 1] < 48)]
        if len(cut):
            edge = np.percentile(cut[:, 1], 99)
            row.update(tail_y_cm=round(float(edge), 2), projected_gap_cm=round(float(lo - edge), 2))
        result[z] = row
    return result


def drape(mesh, source):
    pak = source / 'Stage/WindowsNoEditor/SB/Content/Paks/pakchunk8245-WindowsNoEditor.ucas'
    digest = hashlib.sha256(pak.read_bytes()).hexdigest()
    if pitch:
        directory = build / 'Rear687' / ('pitch-' + source.name)
        report = json.loads((directory / 'pitch.json').read_text(encoding='utf-8'))
        solver = build / ('Collision' + source.name[-3:]) / 'elbow684.exe'
        if (report['pitch_degrees'] != 15 or report['flex_degrees'] != 0
                or report['sha256']['solver'] != hashlib.sha256(solver.read_bytes()).hexdigest()):
            raise ValueError(f'{directory} has unexpected pitch or solver')
    else:
        directory = source / ('tail-rest-' + source.name)
        report = json.loads((directory / 'tail.json').read_text(encoding='utf-8'))
    if (report['version'] != source.name or report['sha256']['hair'] != digest
            or report['sha256']['body_blend'] != body_hash):
        raise ValueError(f'{directory} was not simulated with the current D hair and body')
    xyz = coords(mesh)
    groups = {'DLayer' + str(i): set() for i in range(3)}
    for poly in mesh.polygons:
        key = mesh.materials[poly.material_index].name.partition('.')[0]
        if key in groups:
            groups[key].update(poly.vertices)
    points = []
    layers = {}
    for key, ids in groups.items():
        path = directory / (key + '-xyz.npy')
        if pitch and report['layers'][key]['trace_sha256'] != hashlib.sha256(path.read_bytes()).hexdigest():
            raise ValueError(f'{path} does not match the pitch report')
        trace = np.load(path, mmap_mode='r')
        if (len(trace) != report.get('samples', 121) or not ids
                or trace.shape[1:] != (len(ids), 3) or not np.isfinite(trace[-1]).all()):
            raise ValueError(f'{key} has an incomplete simulation')
        tree = KDTree(len(ids))
        for i, point in enumerate(trace[0]):
            tree.insert(point, i)
        tree.balance()
        index = sorted(ids)
        match = [tree.find(xyz[i]) for i in index]
        mapped = [j for _, j, _ in match]
        distance = max(d for _, _, d in match)
        if distance >= .002 or len(set(mapped)) != len(ids):
            raise ValueError(f'{key} mismatched with physical vertices ({distance} cm)')
        xyz[index] = trace[-1, mapped]
        points.append(trace[-1])
        layers[key] = dict(vertices=len(ids), frame=len(trace)-1, match_max_cm=distance,
                           final_sha256=hashlib.sha256(trace[-1].tobytes()).hexdigest())
    if len({entry['frame'] for entry in layers.values()}) != 1:
        raise ValueError(f'{directory} has mismatched frame counts')
    mesh.vertices.foreach_set('co', xyz.ravel())
    mesh.update()
    final = np.concatenate(points)
    return dict(hair_sha256=digest, solver=report['solver'], clear_all=report['clear_all'],
                layers=layers, lowest_cm=round(float(final[:, 2].min()), 2),
                by_z_cm=profile(final))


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
sc.cycles.samples = 10 if prototype else 40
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

sc.world = b.data.worlds.new('D • Estúdio')
sc.world.color = (.103, .122, .165)
sc.render.resolution_percentage = 56 if prototype else 100
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
b.ops.object.camera_add()
cam = sc.camera = b.context.object
cam.data.type = 'ORTHO'
cam.data.clip_end = 750
cam.rotation_euler = V((-1, 0, 0)).to_track_quat('-Z', 'Y').to_euler()


def display_mat(color):
    mat = b.data.materials.new('Lettering')
    mat.use_nodes = True
    tree = mat.node_tree
    emit = tree.nodes.new('ShaderNodeEmission')
    emit.inputs[0].default_value = (*color, 1)
    emit.inputs[1].default_value = 2
    tree.links.new(emit.outputs[0], next(n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
    return mat


font = b.data.fonts.load('C:/Windows/Fonts/seguisb.ttf')
white = display_mat((1.55, 1.55, 1.7))
dim = display_mat((.36, .46, .62))
aqua = display_mat((.16, .82, .93))
rule = display_mat((.106, .14, .19))


def caption(group, line, y, z, size, material, spacing=1):
    b.ops.object.text_add(location=(120, y, z))
    ob = b.context.object
    ob.rotation_euler = cam.rotation_euler
    ob.data.body = line
    ob.data.align_x = 'CENTER'
    ob.data.align_y = 'CENTER'
    ob.data.size = size
    ob.data.space_character = spacing
    ob.data.font = font
    ob.visible_shadow = False
    ob.visible_glossy = False
    ob.visible_diffuse = False
    ob.data.materials.append(material)
    group.append(ob)


def light(group, y, z, offset, power, size, color):
    center = V((0, y, z))
    b.ops.object.light_add(type='AREA', location=center + V(offset))
    lamp = b.context.object
    lamp.rotation_euler = (center - lamp.location).to_track_quat('-Z', 'Y').to_euler()
    lamp.data.energy = power
    lamp.data.size = size
    lamp.data.color = color
    group.append(lamp)


versions = ('686', '686' if prototype else '687')
models, measure = {}, {}
for version in dict.fromkeys(versions):
    source = build / ('Flux' + version)
    with b.data.libraries.load(str(source / 'D-attachments.blend')) as (_, dst):
        dst.objects = ['Hair', 'Points', 'Crystal']
    hair, ears, horns = dst.objects
    for m in ears.data.materials:
        if m.name.startswith('Auricle'):
            clothe(m, source / 'surfaces', 'NobleAuricle')
        else:
            clothe(m)
    for m in horns.data.materials:
        if m.name.startswith('Prism'):
            clothe(m)
    fibre(hair.data)
    measure[version] = drape(hair.data, source)
    models[version] = [*body, hair, ears, horns]
    print('D', version, measure[version]['lowest_cm'], measure[version]['by_z_cm'].get(90, 'no vertices at 90 cm'), flush=True)


def background(group, cz, height, side):
    # Lighten the side view behind the fine, almost edge-on tips. Keep
    # this gradient visible only to camera rays, not the materials.
    b.ops.mesh.primitive_plane_add(size=1, location=(-155, 0, cz))
    plane = b.context.object
    plane.rotation_euler = cam.rotation_euler
    plane.scale = (240, height + .1, 1)
    plane.visible_shadow = plane.visible_diffuse = plane.visible_glossy = False
    plane.visible_transmission = False
    plane.visible_volume_scatter = False
    mat = display_mat((1, 1, 1))
    mat.cycles.emission_sampling = 'NONE'
    tree = mat.node_tree
    node = tree.nodes.new
    link = tree.links.new
    uv = node('ShaderNodeTexCoord')
    split = node('ShaderNodeSeparateXYZ')
    ramp = node('ShaderNodeValToRGB')
    colors = ramp.color_ramp.elements
    colors[0].color = (.055, .065, .1, 1)
    colors[1].color = (.022, .026, .045, 1)
    shade = (.205, .235, .30, 1) if side else (.087, .104, .15, 1)
    colors.new(.35).color = shade
    ramp.color_ramp.interpolation = 'EASE'
    link(uv.outputs['UV'], split.inputs[0])
    link(split.outputs[1], ramp.inputs[0])
    emission = next(n for n in tree.nodes if n.type == 'EMISSION')
    link(ramp.outputs[0], emission.inputs[0])
    plane.data.materials.append(mat)
    group.append(plane)


def pair(profile_view):
    # Camera always points along -X. Rotate the entire rear study by
    # -90 degrees so original +Y (towards the back) points at the lens.
    from mathutils import Matrix
    from math import pi
    if pitch:
        frame, cy, cz, height = 110, 26, 94, 74
    elif profile_view:
        frame, cy, cz, height = 98, 20, 99, 96
    else:
        frame, cy, cz, height = 106, 0, 122, 148
    cam.location = (380, 0, cz)
    cam.data.ortho_scale = 2 * frame
    sc.render.resolution_x = 20 * frame
    sc.render.resolution_y = 10 * height
    group = []
    background(group, cz, height, profile_view)
    b.ops.mesh.primitive_plane_add(size=1, location=(110, 0, cz))
    divider = b.context.object
    divider.rotation_euler = cam.rotation_euler
    divider.scale = (.27, height, 1)
    divider.data.materials.append(rule)
    divider.visible_shadow = divider.visible_diffuse = divider.visible_glossy = False
    group.append(divider)
    for i, version in enumerate(versions):
        receivers = b.data.collections.new('Local receivers')
        y = (i - .5) * frame - cy
        transform = Matrix.Translation((0, y, 0)) @ Matrix.Rotation(0 if profile_view else -pi / 2, 4, 'Z')
        for source in models[version]:
            ob = source.copy()
            ob.matrix_world = transform @ source.matrix_world
            ob.hide_render = False
            sc.collection.objects.link(ob)
            receivers.objects.link(ob)
            group.append(ob)
        title_y = y + 48 if profile_view else y
        title_z = 132 if profile_view else 187
        line = 'PERFIL' if profile_view else 'COSTAS'
        if pitch:
            title_y, title_z = y + 60, 116
            line = 'INCLINAÇÃO 15°'
        if prototype:
            line = 'ESTUDO'
        caption(group, line, title_y, title_z + 4.7, 3.0, dim if not i else aqua, 1.26)
        caption(group, 'V6.8.' + version[-1], title_y, title_z, 5.55, white)
        for offset, power, size, color in [
            ((72, -26, 70), 110000, 61, (1, .88, .82)),
            ((77, 22, -29), 54500, 59, (.72, .82, 1)),
            ((-54, -31, 41), 102000, 43, (.54, .74, 1)),
            ((-38, 59, 48), 132000, 48, (.98, .72, .58)),
        ]:
            light(group, y + (8 if profile_view else 0), 110, offset, power, size, color)
            group[-1].light_linking.receiver_collection = receivers
    sc.view_layers[0].update()
    label = 'Perfil' if profile_view else 'Costas'
    if pitch:
        label = 'Perfil-15graus'
    sc.render.filepath = str(out / f'{label}-{versions[0]}-{versions[1]}.png')
    b.ops.render.render(write_still=True)
    for ob in group:
        ob.hide_render = True


report = dict(scope='Projection on the YZ plane, centimetres. Bins +/-1.5 cm around Z. '
                    'Hair Y percentiles 5/50/95. Hair width is P95 minus P05 of X. '
                    'Projected gap = hair P05 minus tail P99 of Y (Y < 48 excludes the return tip), not a 3D distance. '
                    'Fixed body, final DLayer state, unanimated DFringe and preview fibre shader.',
              prototype=prototype, pitch_degrees=15 if pitch else 0, body_sha256=body_hash,
              tail_peak_cm=round(float(tail[:, 2].max()), 2),
              skirt_min_cm=round(float(skirt[:, 2].min()), 2), versions=measure)
(out / ('perfil-15graus.json' if pitch else 'perfil.json')).write_text(json.dumps(report, indent=2), encoding='utf-8')
pair(True)
if not pitch:
    pair(False)
