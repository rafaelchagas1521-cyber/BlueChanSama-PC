"""Compare the settled nape of the two authored D builds (NumPy only).

Run with Blender's bundled python.exe -B dragon/nape686_check.py after
settle685.py generated tail-rest-Flux685 and tail-rest-Flux686.
"""
import hashlib
import json
from pathlib import Path

import numpy as np


BUILD = Path(__file__).resolve().parents[1] / 'build'
X = np.linspace(-8, 8, 161)
HEIGHTS = (158, 155, 153, 152, 151, 150, 149, 148, 147, 145, 143, 141, 139, 137, 135, 133, 131, 129)
LAYERS = ('DLayer0', 'DLayer1', 'DLayer2')
GROUPS = ('nape', 'legacy', 'otherFringe', *LAYERS)


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def fringe_groups(xyz, tri):
    # Count triangles per connected island on D's cooked render section.
    # Keep the same labels even after the strands are tucked under the fall.
    parent = np.arange(len(xyz))
    while True:
        before = parent
        parent = before.copy()
        np.minimum.at(parent, tri.ravel(), np.repeat(before[tri].min(axis=1), 3))
        parent = parent[parent]
        if np.array_equal(before, parent):
            break
    islands = parent[tri[:, 0]]
    count = np.bincount(islands, minlength=len(xyz))
    low = np.full(len(xyz), np.inf)
    high = np.full(len(xyz), -np.inf)
    np.minimum.at(low, parent, xyz[:, 2])
    np.maximum.at(high, parent, xyz[:, 2])
    # D's 32 x 2 nape quads, and the older 18-row locks behind the crown.
    rear = (low < 150) & (high > 160)
    nape = rear & (count == 128)
    legacy = rear & np.isin(count, [36, 72, 144, 324])
    labels = [nape, legacy, ~(nape | legacy)]
    faces = [xyz[tri[mask[islands]]] for mask in labels]
    return faces, [int(nape.sum()), int(legacy.sum())]


def load(version):
    name = 'Flux' + version
    src = BUILD / name
    rest = src / ('tail-rest-' + name)
    record = read_json(rest / 'tail.json')
    pak = src / 'DragonD_Noble_Experimental/DragonD_05_Noble_P.ucas'
    digest = hashlib.sha256(pak.read_bytes()).hexdigest()
    if record['version'] != name or record['sha256']['hair'] != digest:
        raise ValueError(f'{name}: settle data does not match the packaged D hair')
    data = read_json(src / 'exports.json')
    mesh = data['parts'][0]
    ident = mesh['name']
    sections = read_json(src / f'sections-{ident}.json')
    vertices = np.fromfile(src / f'positions-{ident}.bin', '<f4').reshape(-1, 3)
    triangles = np.fromfile(src / f'indices-{ident}.bin', '<i4').reshape(-1, 3)
    # Reverse the UE Y flip and hair socket transform, matching settle685.py.
    vertices[:, 1] *= -1
    local = np.linalg.inv(data['hair_space'])
    xyz = vertices @ local[:3, :3].T + local[:3, 3]
    section = sections[2]
    first = section['index'] // 3
    if section['triangles'] != mesh['triangles']['DFringe']:
        raise ValueError(f'{name}: unexpected DFringe section')
    tri = triangles[first:first + section['triangles']]
    faces, counts = fringe_groups(xyz, tri)
    for slot, key in enumerate(LAYERS, 3):
        section = sections[slot]
        trace = np.load(rest / f'{key}-xyz.npy', mmap_mode='r')
        tri = np.load(rest / f'{key}-tri.npy')
        start = section['first']
        bind = xyz[start:start + section['vertices']]
        if (len(trace) < 2 or len(tri) != mesh['triangles'][key]
                or trace[0].shape != bind.shape
                or not np.allclose(trace[0], bind, atol=.002, rtol=0)):
            raise ValueError(f'{name}: {key} trace mismatch, regenerate settle data')
        faces.append(trace[-1][tri].astype(float))
    return faces, counts, digest


def projected(faces):
    # Orthographic view of rear685.py: camera offset (0, 380, 8).
    faces[:, :, 2] -= (8 / 380) * faces[:, :, 1]
    return faces, faces[:, :, 2].min(1), faces[:, :, 2].max(1)


def nearest(geometry, z):
    # Intersect the row plane with each triangle, then sample its segment.
    # Half-open bounds assign an exact edge to just one triangle.
    faces, lo, hi = geometry
    b = faces[(lo <= z) & (hi > z)]
    a = np.roll(b, 1, axis=1)
    cut = (a[:, :, 2] <= z) != (b[:, :, 2] <= z)
    a, b = a[cut], b[cut]
    t = (z - a[:, 2]) / (b[:, 2] - a[:, 2])
    lines = (a + t[:, None] * (b - a)).reshape(-1, 2, 3)
    a, b = lines[:, 0], lines[:, 1]
    hit = (a[:, 0, None] <= X) != (b[:, 0, None] <= X)
    delta = b[:, 0, None] - a[:, 0, None]
    t = (X - a[:, 0, None]) / np.where(delta == 0, 1, delta)
    depth = a[:, 1, None] + t * (b[:, 1, None] - a[:, 1, None])
    return np.where(hit, depth, -np.inf).max(axis=0, initial=-np.inf)


def measure(version):
    faces, counts, digest = load(version)
    geometry = [projected(f) for f in faces]
    rows = []
    for z in HEIGHTS:
        depths = np.stack([nearest(g, z) for g in geometry])
        valid = np.isfinite(depths.max(axis=0))
        visible = np.bincount(depths[:, valid].argmax(axis=0), minlength=len(GROUPS))
        # One closest surface per ray, plus independent incursions ahead
        # of DLayer0. The latter may overlap each other on the same ray.
        base = np.isfinite(depths[3])
        ahead = depths[:2, base] - depths[3, base]
        n = (ahead > 0).sum(axis=1)
        peak = ahead.max(axis=1, initial=0)
        row = [z, *visible.tolist(), int((~valid).sum()), int(base.sum()),
               *n.tolist(), *np.round(peak, 3).tolist()]
        rows.append(row)
        if z in (151, 149, 147, 137):
            print(f'{version} Z={z}: nape/legacy ahead of DLayer0 {n[0]}/{n[1]} of {base.sum()}, '
                  f'all long layers closest on {visible[3:].sum()}/{len(X)}')
    return dict(ucas_sha256=digest, short_islands=counts, rows=rows)


if __name__ == '__main__':
    result = dict(
        method='D only. Opaque ray intersections from +Y, ignoring shader alpha. '
               'DFringe bind pose and final settled DLayer frames as in rear685.py. '
               'Height is projected Z minus 8/380 times Y, cm. Closest columns are exclusive '
               'counts. Ahead columns compare each group independently with DLayer0.',
        x_cm=[float(X[0]), float(X[-1])], rays=len(X),
        short_island_order=['nape', 'legacy'],
        columns=['height_cm', *('closest_' + g for g in GROUPS), 'miss', 'DLayer0_hits',
                 'nape_ahead', 'legacy_ahead', 'nape_peak_cm', 'legacy_peak_cm'],
        versions={v: measure(v) for v in ('685', '686')})
    target = BUILD / 'Standard686/nape.json'
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(result, allow_nan=False) + '\n', encoding='utf-8')
    print(target)
