"""DroidBot 2.0 ground and wiring checks using the drawing meshes and splines."""
from itertools import combinations
from math import asin, atan2, hypot, sin, cos, degrees

import numpy as np
import open3d as o3d
from scipy.spatial import cKDTree

import assembly
import draw


def clearances(rows, routes):
    geometry, origins = {}, {}
    for key, line in rows.items():
        part, matrix = assembly.reference(line.split())
        geometry[key] = assembly.placed(draw.coloured(part)[0], matrix)
        origins[key] = matrix[:3, 3]

    # Solve the common tangent for 56 mm tyres and the 18 mm caster ball.
    centre = origins[1]
    dx, dy, _ = origins[216] - centre
    tilt = asin((70 - 22.5) / hypot(dx, dy)) - atan2(dy, -dx)
    normal = np.array([-sin(tilt), cos(tilt), 0])
    gap = {key: (70 - ((part - centre) @ normal).max()) * .4
           for key, part in geometry.items()}
    if min(gap.values()) < -.06 or {k for k, g in gap.items() if g < .1} != {1, 137, 216}:
        raise ValueError('Check support plane and underside clearance')
    print(f'Pitch {degrees(tilt):.2f}°, sensor cases {gap[203]:.1f}, {gap[127]:.1f} mm above floor')

    # Use the centres of drawing tube rings, including the first and last.
    # The drawn plugs are schematic. Check the 3.6 LDU cable with a 4 LDU radius.
    triangles = np.concatenate(list(geometry.values())).astype(np.float32)
    scene = o3d.t.geometry.RaycastingScene()
    scene.add_triangles(o3d.core.Tensor(triangles.reshape(-1, 3)),
                        o3d.core.Tensor(np.arange(triangles.size // 3, dtype=np.uint32).reshape(-1, 3)))
    paths = {}
    for name, route in routes.items():
        part = draw.tube('route-' + name, route['points'])
        mesh = draw.TUBE[part + '.dat'][0]
        # draw.tube uses 14 sides, two triangles per quad and two end caps.
        lateral = mesh[:-28].reshape(-1, 14, 2, 3, 3)
        points = lateral[:, :, 0, 0].mean(axis=1)
        path = np.vstack([points, route['points'][-1]])
        paths[name] = path
        length = np.linalg.norm(np.diff(path, axis=0), axis=1).sum() * .04
        dist = scene.compute_distance(o3d.core.Tensor(path.astype(np.float32))).numpy()
        print(f"{name}: {length:.1f} / {route['lengthCm']} cm, nearest surface {dist.min()*.4:.2f} mm")
        if length > route['lengthCm'] or dist.min() < 4:
            raise ValueError('Check cable route ' + name)
    for a, b in combinations(paths, 2):
        if cKDTree(paths[a]).query(paths[b])[0].min() < 8:
            raise ValueError(f'Cables too close: {a}, {b}')
