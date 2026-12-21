"""Evaluate D's hair under a controlled 15 degree head tilt.

Blender -b --factory-startup --python-exit-code 1 -P dragon/pitch687.py
Use both versions by default or append -- 686 or -- 687 to isolate one.
The solvers must already exist in build/Collision686 and build/Collision687.
"""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import elbow684 as e
import sprint_profile as sp
from run685 import digest, trial


BUILD = sp.ROOT / 'build'
OUT = BUILD / 'Rear687'
OUTFIT = BUILD / 'Outfit684/D-attachments.blend'
PITCH = 15


def obstacles():
    # Use the actual tessellated attachments after modifiers and world transforms.
    bpy.ops.wm.open_mainfile(filepath=str(OUTFIT), load_ui=False)
    graph = bpy.context.evaluated_depsgraph_get()
    result = {}
    for name in ('Tail', 'Skirt'):
        obj = bpy.data.objects[name].evaluated_get(graph)
        mesh = obj.data
        mesh.calc_loop_triangles()
        verts = np.empty((len(mesh.vertices), 3), dtype=np.float32)
        mesh.vertices.foreach_get('co', verts.ravel())
        world = np.asarray(obj.matrix_world)
        verts = verts @ world[:3, :3].T + world[:3, 3]
        tri = np.empty((len(mesh.loop_triangles), 3), dtype=np.int32)
        mesh.loop_triangles.foreach_get('vertices', tri.ravel())
        if not len(tri) or not np.isfinite(verts).all():
            raise ValueError(f'Invalid geometry in {name}')
        result[name] = BVHTree.FromPolygons(verts.tolist(), tri.tolist(), all_triangles=True)
        print(name, len(tri), 'triangles', flush=True)
    return result


def intersections(frames, indices, targets):
    triangles = np.asarray(indices, dtype=int).reshape(-1, 3).tolist()
    hits = {key: [] for key in targets}
    for frame, xyz in enumerate(frames):
        mesh = BVHTree.FromPolygons(xyz.tolist(), triangles, all_triangles=True)
        for key, other in targets.items():
            pairs = mesh.overlap(other)
            if pairs:
                hits[key].append([frame, len({i for i, _ in pairs}), len(pairs)])
    return {key: dict(frames_tested=len(frames), frames_hit=len(rows),
                      peak_triangles=max((row[1] for row in rows), default=0),
                      pairs=sum(row[2] for row in rows), hits=rows)
            for key, rows in hits.items()}


def mobility(layer, points, guide):
    # Choose the last 10 cm separately for each ribbon along its bind centreline.
    # A world-Z cut would omit shorter ribbons and change membership as D tilts.
    ends = []
    for rows in layer['strips']:
        centers = points[0, rows].mean(axis=1)[::-1]
        s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(centers, axis=0), axis=1))]
        ends.extend(rows[::-1][s <= 10].ravel())
    z = points[0, :, 2]
    middle = np.flatnonzero((120 <= z) & (z <= 130))

    def stats(index):
        offset = points[:, index] - guide[:, index]
        deviation = np.linalg.norm(offset, axis=2)
        # RMS change after subtracting the guide's motion, so the head rotation
        # itself does not register as a response of the lower strands.
        step = np.diff(offset, axis=0)
        return dict(vertices=len(index),
                    peak_departure_median_cm=round(float(np.median(deviation.max(axis=0))), 3),
                    final_departure_median_cm=round(float(np.median(deviation[-1])), 3),
                    steady_departure_median_cm=round(float(np.median(deviation[-sp.RATE:])), 3),
                    relative_rms_cm_s=round(float(np.sqrt(np.mean((step * step).sum(axis=2))) * sp.RATE), 3))

    return dict(last_10cm=stats(ends), middle=stats(middle))


def evaluate(number, targets, body_hash):
    name = 'Flux' + number
    source = BUILD / name
    folder = OUT / ('pitch-' + name)
    folder.mkdir(parents=True, exist_ok=True)
    package = source / 'Stage/WindowsNoEditor/SB/Content/Paks/pakchunk8245-WindowsNoEditor.ucas'
    e.OUT = BUILD / ('Collision' + number)
    e.RUN = e.OUT / 'elbow684.exe'
    fingerprint = dict(hair=digest(package), body_blend=body_hash, solver=digest(e.RUN))
    bones, pivots, depths, layers = sp.read_mesh(name, include_physics=True)
    a, b, stride = sp.drivers(bones, pivots, depths, 0)
    turn = np.exp(1j * np.deg2rad(PITCH * sp.ramp(np.arange(len(stride)) / sp.RATE)))
    rows = {}
    for layer in layers:
        key = layer['name']
        saved = []
        metrics = trial(layer, a, b, turn, trace=saved)
        points, guide = saved.pop()
        if len(points) != len(turn) or not np.allclose(points[0], guide[0], atol=.0001):
            raise ValueError(f'Unexpected start pose for {name} {key}')
        path = folder / f'{key}-xyz.npy'
        np.save(path, points, allow_pickle=False)
        contact = intersections(points, layer['data']['Indices'], targets)
        movement = mobility(layer, points, guide)
        rows[key] = dict(trace_sha256=digest(path), metrics=metrics, contacts=contact,
                         mobility=movement, lowest_final_cm=round(float(points[-1, :, 2].min()), 3))
        print(name, key, 'frames with hits', {k: v['frames_hit'] for k, v in contact.items()},
              'median peak departure, cm [ends / middle]',
              [v['peak_departure_median_cm'] for v in movement.values()], flush=True)
    if fingerprint != dict(hair=digest(package), body_blend=digest(OUTFIT), solver=digest(e.RUN)):
        raise RuntimeError('Pitch inputs changed during the simulation')
    report = dict(version=name, pitch_degrees=PITCH, flex_degrees=0, ramp_s=.5, fps=sp.RATE,
                  samples=len(turn), sha256=fingerprint,
                  solver='UE4.26 NvCloth CPU. Fixed pivot. Smooth 15 degree rotation in 0.5 s, then held. '
                         'Gravity and cooked constraints only. No external colliders.',
                  scope='Post-step overlap of D physical hair triangles with fixed Outfit684 tail and skirt. '
                        'Frame 0 is bind pose. Hits list [frame, distinct hair triangles, triangle pairs]. '
                        'Mobility is displacement from the skinned guide, not a material stiffness estimate. '
                        'Middle is bind Z 120..130 cm. Tips follow each ribbon for its last 10 cm.',
                  clear_all=all(not test['frames_hit'] for row in rows.values()
                                for test in row['contacts'].values()), layers=rows)
    (folder / 'pitch.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('version', nargs='?', choices=('686', '687'))
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    versions = [args.version] if args.version else ['686', '687']
    body_hash = digest(OUTFIT)
    targets = obstacles()
    for version in versions:
        report = evaluate(version, targets, body_hash)
        print(version, 'all frames clear', report['clear_all'], flush=True)


if __name__ == '__main__':
    main()
