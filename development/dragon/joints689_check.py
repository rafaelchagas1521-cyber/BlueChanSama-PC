"""Joint audit of D's two locally built outfit variants.

Run with Blender from the project root, after reading the cooked outfit:
    blender -b --factory-startup --python-exit-code 1 -P dragon/joints689_check.py -- 689
Use 684 for the reference. No game access or scene writes.
"""
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from landmarks import body, root, skeleton


RAYS = [Vector(v).normalized() for v in (
    (1, .133, .271), (-1, -.21, .349), (.18, 1, -.094), (.46, -1, .264),
    (.145, .24, 1), (-.36, -.25, -1), (.91, -.68, -.78))]
RADIAL = [Vector((math.cos(i*math.tau/64), math.sin(i*math.tau/64), 0)) for i in range(64)]


def softened_weights(standard):
    """Wrap the base binding once, *before* outfit684 applies its seam fitting.

    Only the inside of each fold needs extra space. Transfer influence between
    the two halves of the limb without changing the arm/torso blend, shoulder,
    wrist or ankle. Sleeves, embroidery and skin share one continuous field.
    """
    from geometry import smooth

    def bind(tag, point):
        x, y, z = point
        if tag in ('Bip001-L-Arm','Bip001-R-Arm') and 106.1 < z < 131.9:
            # The sleeve needs more space on the front of a fully bent elbow.
            # Exclude the tucked edge under the upper arm on both sides.
            t = smooth((3.7-y)/4.4) * smooth((abs(x)-14.25)/2.75)
            center, radius = 119., 8.5 + 4.4*t
            distal, proximal = 'Forearm', 'UpperArm'
        elif tag in ('Bip001-L-Leg','Bip001-R-Leg') and 41.1 < z < 69.1:
            # Recenter only the posterior crease on the knee at z=55.1 cm.
            t = smooth((y-2.7)/4.4)
            center, radius = 54. + 1.1*t, 6. + 8.*t
            distal, proximal = 'Calf', 'Thigh'
        else:
            return standard(tag,point)
        if t == 0 or abs(z-center) >= radius:
            return standard(tag,point)
        a = smooth(.5 + (z-center)/(2*radius))
        return {tag[:9]+distal: 1-a, tag[:9]+proximal: a}
    return bind


def read(src, key):
    return json.loads((src/(key+'.json')).read_text(encoding='utf-8-sig'))


def array(items, attr, dim=3, dtype=np.int32):
    result = np.empty((len(items), dim), dtype=dtype)
    items.foreach_get(attr, result.ravel())
    return result


def islands(tris):
    """Separate the closed shoe upper, sole and heel instead of ray-testing their overlap."""
    parent = list(range(int(tris.max())+1))

    def find(k):
        while k != parent[k]:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    for a, b, c in tris.tolist():
        parent[find(b)] = parent[find(c)] = find(a)
    group = np.array([find(i) for i in parent])[tris[:, 0]]
    for k in np.unique(group):
        yield tris[group == k]


def remap(tris):
    ids, inv = np.unique(tris.ravel(), return_inverse=True)
    return ids, inv.reshape((-1, 3))


def authored_regions():
    # Only the skin assigned to each body part can resolve a skin pivot.
    # Around the knee the stocking replaces the skin. Boots have several
    # closed, overlapping volumes. Skirt and corset are open at their ends.
    regions = {}
    for name, material in [('Torso','Porcelain'), ('Hands','Porcelain'),
                           ('Legs','Porcelain'), ('Legs','Tulle'), ('Boots','Onyx'),
                           ('Arms',None),('Legs trim',None),('Corsetry',None), ('Skirt',None)]:
        mesh = bpy.data.objects[name.split(' ')[0]].data
        points = array(mesh.vertices, 'co', dtype=np.float32)
        tris = array(mesh.loop_triangles, 'vertices')
        if material:
            tags = array(mesh.loop_triangles, 'material_index', 1).ravel()
            tris = tris[tags == mesh.materials.find(material)]
            assert len(tris)
        if name in ('Arms','Legs trim'):
            tags = array(mesh.loop_triangles,'material_index',1).ravel()
            skip = ['Blush'] if name=='Arms' else ['Porcelain','Tulle']
            tris = tris[~np.isin(tags,[mesh.materials.find(k) for k in skip])]
        groups = islands(tris) if name == 'Boots' else [tris]
        for group in groups:
            ids, local = remap(group)
            p = points[ids]
            label = name
            if name == 'Legs':
                label = 'Stockings' if material == 'Tulle' else 'Thighs'
            if name == 'Boots':
                # The main shoe reaches the ankle. The broad platform spans
                # almost the full shoe length, unlike the heel or vamp.
                if np.ptp(p[:,2]) > 20 and np.ptp(p[:,1]) > 16:
                    label = 'Upper'
                elif np.ptp(p[:,1]) > 17 and 4.5 < np.ptp(p[:,2]) < 7:
                    label = 'Platform'
                elif len(p)==88 and np.ptp(p[:,2])>9 and p[:,1].min()>1 and p[:,2].min()<.31:
                    # V690 has a separate, closed heel behind the raised arch.
                    label = 'Heel'
                else:
                    continue
                label += 'L' if p[:,0].mean() > 0 else 'R'
            if material:
                edges = np.concatenate([local[:,[0,1]], local[:,[1,2]], local[:,[2,0]]])
                _, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
                assert np.all(counts == 2), (label, 'open shell')
            assert label not in regions
            regions[label] = (material, p, local)
    return regions


def cooked(src, part, regions):
    """Resolve D-space skin positions, weights and sections. Do not assume shared bone indices."""
    name = part['name']
    raw = read(src, 'export-'+name)
    nodes, _, pos = skeleton('export-'+name, src)
    names = [n['name'] for n in nodes]
    assert len(names) == part['bones'] and len(set(names)) == len(names)
    def binary(kind, dtype):
        return np.fromfile(src/f'{kind}-{name}.bin', dtype)
    xyz = binary('positions', '<f4').reshape(-1,3)
    tris = binary('indices', '<u4').reshape(-1,3)
    skin = binary('weights', 'u1').reshape(len(xyz),8,2)
    assert np.isfinite(xyz).all() and skin[:,:,0].max() < len(nodes)
    assert np.all(skin[:,:,1].sum(axis=1) == 255)
    unique, counts = np.unique(skin[:,:,0][skin[:,:,1] != 0], return_counts=True)
    used = {names[i]: int(n) for i, n in zip(unique, counts)}
    slots = {}
    for section in read(src, 'sections-'+name):
        key = raw['materials'][section['slot']].split('.')[-1].rstrip("'")[3:]
        a = section['index']//3
        tri = tris[a:a+section['triangles']]
        assert tri.min() >= section['first'] and tri.max() < section['first']+section['vertices']
        slots.setdefault(key, []).append(tri)
    assert sum(len(t) for group in slots.values() for t in group) == len(tris)
    trees, errors, refs = {}, {}, {}
    for material in dict.fromkeys(m for m, _, _ in regions.values()):
        # Match by material across duplicated FBX seams. Retain the authored
        # connectivity for the shoe components and the open garment panels.
        ix = np.unique(np.concatenate(slots[material])) if material else np.arange(len(xyz))
        kd = KDTree(len(ix))
        for i in ix.tolist():
            kd.insert(xyz[i], i)
        kd.balance()
        for label, (key, p, local) in regions.items():
            if key != material:
                continue
            indices = np.fromiter((kd.find(q)[1] for q in p), int, count=len(p))
            actual = xyz[indices]
            error = float(np.linalg.norm(p-actual, axis=1).max())
            errors[label] = round(error*10, 6)
            assert error < .01, (name, label, error)
            refs[label] = actual.astype(float), skin[indices], local
            trees[label] = BVHTree.FromPolygons(actual.tolist(), local.tolist(), all_triangles=True)
    return nodes, pos, used, trees, errors, refs


def moving_weights(nodes, key):
    moving = np.zeros(len(nodes), bool)
    for i,node in enumerate(nodes):
        parent = node['parent']
        moving[i] = node['name'] == key or (parent >= 0 and moving[parent])
    return moving


def local_surface(refs, label, pivot, radius, moving):
    xyz, skin, tris = refs[label]
    # Keep adjacent triangles around the selected fold, ignoring the opposite side.
    nearby = (np.linalg.norm(xyz-np.asarray(pivot),axis=1) <= radius) & (xyz[:,0]*pivot.x > 0)
    ids, tris = remap(tris[nearby[tris].any(axis=1)])
    points, weights = xyz[ids], skin[ids]
    influence = (moving[weights[:,:,0]]*weights[:,:,1]).sum(axis=1)/255.
    return points, influence, tris


def bent(surface, pivot, r):
    xyz, w, tris = surface
    u = xyz-np.asarray(pivot)
    q = xyz + (u @ r.T-u)*w[:,None]
    return BVHTree.FromPolygons(q,tris,all_triangles=True)


def flex(nodes, pos, refs):
    """Apply a single rotation to the joint and every descendant.

    The closed surface test remains separate from this cropped overlap test.
    Lace can already touch the underlying skin, so compare triangle pairs
    against the undeformed seam at 0 degrees.
    """
    result = {}
    for side in 'LR':
        prefix = 'Bip001-'+side+'-'
        for joint, parent, target, angles, region, trim in [
               ('Forearm','UpperArm',-1,[0,45,75,90,105,115,120],'Torso','Arms'),
               ('Calf','Thigh',1,[0,45,75,90,105,115,120],'Stockings','Legs trim'),
               ('Foot','Calf',1,[0,-25,25],'Upper'+side,'Stockings')]:
            key = prefix+joint
            pivot = pos[key]
            axis = (pivot-pos[prefix+parent]).cross(Vector((0,target,0))).normalized()
            moving = moving_weights(nodes,key)
            base = local_surface(refs,region,pivot,19,moving)
            layer = local_surface(refs,trim,pivot,19,moving)
            tris = base[2]
            # The sleeve is tucked into the upper arm, well above the elbow.
            # Count that attachment separately from pinching at the crease.
            if joint == 'Forearm':
                x, _, z = layer[0][layer[2]].mean(axis=1).T
                tucked = (np.abs(x) < 14.5) & (z > 122.)
            rows = []
            for angle in angles:
                r = np.asarray(Matrix.Rotation(math.radians(angle),3,axis))
                tree = bent(base,pivot,r)
                hits = [(i,j) for i,j in tree.overlap(tree)
                        if i < j and set(tris[i]).isdisjoint(tris[j])]
                contact = set(tree.overlap(bent(layer,pivot,r)))
                if angle == 0:
                    prior = contact
                row = dict(degrees=angle, fold_pairs=len(hits),
                           local_distance_mm=round(10*tree.find_nearest(pivot)[3],4),
                           layer_pairs=len(contact), new_layer_pairs=len(contact-prior))
                if joint == 'Forearm':
                    row['sleeve_seam_pairs'] = sum(int(tucked[j]) for _,j in contact)
                    row['sleeve_outside_seam'] = len(contact)-row['sleeve_seam_pairs']
                rows.append(row)
            result[key] = dict(surface=region, local_layer=trim, poses=rows)
            print(key, 'folds and layer pairs:',
                  [(a['degrees'],a['fold_pairs'],a.get('sleeve_outside_seam',a['layer_pairs'])) for a in rows])
    return result


def odd_crossings(tree, pivot, direction):
    start = pivot
    for i in range(64):
        point, _, _, _ = tree.ray_cast(start, direction)
        if point is None:
            return i % 2
        start = point + direction*.0001
    raise RuntimeError("Ray failed to leave shell")


def closed(tree, pivot):
    votes = sum(odd_crossings(tree, pivot, d) for d in RAYS)
    _, _, _, distance = tree.find_nearest(pivot)
    inside = votes > len(RAYS)//2
    return dict(inside=inside, votes_inside=votes,
                signed_mm=round(distance*10*(-1 if inside else 1), 4))


def panel(tree, pivot):
    distances = [tree.ray_cast(pivot, d)[3] for d in RADIAL]
    hits = [d for d in distances if d is not None]
    return dict(covered=len(hits) == len(RADIAL), radial_hits=len(hits),
                min_radius_mm=round(min(hits)*10,3) if hits else None)


def audit(src, part, regions):
    nodes, pos, used, trees, errors, refs = cooked(src, part, regions)
    tests = flex(nodes, pos, refs)
    records = {}

    def check(suffix, kind, *parts):
        name = 'Bip001-'+suffix
        p = pos[name]
        test = panel if kind == 'garment' else closed
        samples = {k: test(trees[k], p) for k in parts}
        passed = all(r.get('inside', r.get('covered')) for r in samples.values())
        records[name] = dict(kind=kind, part_tests=samples, passed=passed,
                             position_cm=[round(v,5) for v in p],
                             weighted_vertices=used.get(name,0))
    check('Pelvis','garment','Skirt')
    for key in ('Spine','Spine1'):
        check(key,'garment','Corsetry')
    for key in ('Spine2','Neck','Head'):
        check(key,'skin','Torso')
    for s in 'LR':
        for key in ('Clavicle','UpperArm','Forearm'):
            check(s+'-'+key,'skin','Torso')
        check(s+'-Hand','join','Hands','Torso')
        for i in range(5):
            for k in ('','1','2'):
                check(f'{s}-Finger{i}{k}','skin','Hands')
        check(s+'-Thigh','garment','Skirt')
        check(s+'-Calf','stocking','Stockings')
        check(s+'-Foot','boot','Upper'+s)
        marker = 'Heel' if src.name=='Outfit690' else 'Platform'
        check(s+'-Toe0','sole_marker',marker+s)

    # Count only the anatomical joints for the visible body. Other bones
    # include helper controls, attachments, props, clothing and hair chains.
    assert len(records) == 52
    missing = [k for k,v in records.items() if not v['weighted_vertices']
               and v['kind'] != 'sole_marker']
    extras = sorted(set(used)-set(records))
    failed = [k for k,v in records.items() if not v['passed']]
    groups = {}
    for k,v in records.items():
        group = 'fingers' if 'Finger' in k else v['kind']
        summary = groups.setdefault(group, dict(checked=0, passed=0))
        summary['checked'] += 1
        summary['passed'] += int(v['passed'])

    # Probe both arms and legs in the appropriate shell. The hip-to-thigh
    # span begins under the skirt. The fitted lining belongs to Skirt too.
    segments = {}
    thigh_top = regions['Thighs'][1][:,2].max()
    for s in 'LR':
        for start, end, labels in [
                ('UpperArm','Forearm',['Torso']), ('Forearm','Hand',['Torso']),
                ('Thigh','Calf',['Thighs','Stockings']), ('Calf','Foot',['Stockings','Upper'+s]),
                ('Foot','Toe0',['Upper'+s,'Platform'+s]+(['Heel'+s] if src.name=='Outfit690' else []))]:
            a, b = [pos[f'Bip001-{s}-{k}'] for k in (start,end)]
            values, counts = [], {}
            for i in range(1,100):
                p = a.lerp(b,i/100)
                if start == 'Thigh' and p.z > thigh_top:
                    hit = panel(trees['Skirt'],p)
                    group = 'Skirt' if hit['covered'] else 'uncovered'
                else:
                    results = {k:closed(trees[k],p) for k in labels}
                    group = '+'.join(k for k,r in results.items() if r['inside']) or 'uncovered'
                    values.append(min(r['signed_mm'] for r in results.values()))
                counts[group] = counts.get(group,0)+1
            segments[s+'-'+start] = dict(outside=counts.get('uncovered',0), samples=sum(counts.values()),
                                         shell_samples=counts, min_clearance_mm=-max(values))
    print(part['name'], groups, flush=True)
    print('Outside:', failed, 'unweighted:', missing, 'additional:', extras, flush=True)
    print('Outside along limb segments:', sum(r['outside'] for r in segments.values()), flush=True)
    hashes = {}
    for key in ('weights','indices','positions'):
        binary = src / f"{key}-{part['name']}.bin"
        hashes[key] = hashlib.sha256(binary.read_bytes()).hexdigest()
    return dict(bones=len(nodes), used_bones=len(used), binary_sha256=hashes,
                ignored_unweighted=len(set(pos)-set(records)-set(used)),
                additional_weighted_bones=extras, missing_weights=missing, failed=failed,
                groups=groups, pivots=records, segments=segments, max_mesh_delta_mm=errors,
                synthetic_flexion=tests)


def main():
    version, = sys.argv[sys.argv.index('--')+1:]
    assert version in ('684','689','690')
    src = root/'build'/('Outfit'+version)
    out = root/'build'/('Joints690' if version=='690' else 'Joints689')
    out.mkdir(parents=True,exist_ok=True)
    spec = read(src,'exports')
    assert str(spec['fit']) == version
    scene = src/'D-attachments.blend'
    bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False)
    regions = authored_regions()
    checks = {p['name']:audit(src,p,regions) for p in spec['parts']}
    assert set(checks) == {body,body+'_NoHair'}
    report = dict(version=version, scene_sha256=hashlib.sha256(scene.read_bytes()).hexdigest(),
                  rest_pose=True, synthetic_flexion=True, ray_count=len(RAYS), panel_ray_count=len(RADIAL),
                  description='Signed distances in mm, positive outside. The head pivot is tested against '
                              'the neck end. Test both volumes at the wrist. Lower spine, pelvis and hip '
                              'coverage is radial on the garment, not a skin test. Test knees in the stocking, '
                              'ankles in the boot and unweighted toe markers in the sole. Segment clearance '
                              'excludes open garment probes. Flexion rotates one joint and descendants via '
                              'the cooked blend weights. Report non-adjacent surface intersections and contact '
                              'with nearby clothing within 19 cm. Contact pairs include authored overlaps. '
                              'No runtime playback.',
                  variants=checks)
    (out/f'joints-{version}.json').write_text(json.dumps(report,indent=2)+'\n', encoding='utf-8')
    for result in checks.values():
        assert not result['missing_weights'], result['missing_weights']
        assert not result['additional_weighted_bones'], result['additional_weighted_bones']
        assert not any(v['outside'] for v in result['segments'].values())
        if version == '684':
            assert len(result['failed']) == 24 and all('Finger' in k for k in result['failed'])
        else:
            assert not result['failed'], result['failed']
            for name, test in result['synthetic_flexion'].items():
                assert not any(row['fold_pairs'] or row.get('sleeve_outside_seam',0)
                               for row in test['poses']), (name,test)
    print('Joint audit complete', version)


if __name__ == '__main__':
    main()
