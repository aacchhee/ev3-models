"""Check the parked pose, rotating wheel and arm envelopes, and proposed cable paths."""
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
import open3d as o3d
from scipy.interpolate import CubicHermiteSpline
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[3]
sys.path[:0] = [str(CAD), str(CAD / 'variants')]
from assembly import lib, reference, placed
from step_plan import load

# Distances in LDraw units. One stud is 20 LDU, 1 cm is 25 LDU.
LENGTHS = {'A': 25, 'D': 25, 'C': 50, '1': 35, '2': 25, '3': 25, '4': 35}


def mesh(row):
    name, pose = reference(row.split())
    return placed(lib.triangles(name), pose)


def path(points):
    # Equivalent to the 24-sample Catmull-Rom segments in draw.tube.
    p = np.asarray(points, float)
    curve = CubicHermiteSpline(np.arange(len(p)), p, np.gradient(p, axis=0))
    return curve(np.linspace(0, len(p)-1, (len(p)-1)*24+1))


def check_cables(routes, model):
    triangles = np.concatenate(list(model.values())).astype(np.float32)
    scene = o3d.t.geometry.RaycastingScene()
    scene.add_triangles(o3d.core.Tensor(triangles.reshape(-1, 3)), o3d.core.Tensor(
        np.arange(len(triangles)*3, dtype=np.uint32).reshape(-1, 3)))
    paths = {}
    for port, stock in LENGTHS.items():
        q = paths[port] = path(routes[port]['points'])
        arc = np.r_[0, np.linalg.norm(np.diff(q, axis=0), axis=1).cumsum()]
        # Exclude only the plug lengths at either end.
        free = q[(arc >= 24) & (arc <= arc[-1]-24)]
        distance = scene.compute_distance(o3d.core.Tensor(free.astype(np.float32))).numpy().min()
        length = arc[-1]/25
        print(f'{port}: {length:.2f}/{stock} cm, least sampled cable surface gap {(distance-3.6)*.4:.2f} mm')
        if length > stock or distance <= 3.6:
            raise ValueError(f'Check cable {port}')
    gap, pair = min((cKDTree(paths[i]).query(paths[j])[0].min(), i+j)
                    for i, j in combinations(paths, 2))
    print(f'Closest cable centrelines {pair}: {gap*.4:.2f} mm')
    if gap <= 7.2:
        raise ValueError(f'Check crossing {pair}')


def check_stance(model):
    def points(indices):
        return np.concatenate([model[i] for i in indices]).reshape(-1, 3)

    # A full turn about each shoulder stays inside this cylinder. Compare its
    # bounding radius with the axle separation less the wheel swept radius.
    floor = points(range(1, 49))[:, 1].max()
    for side, tyre, start in [('right', 61, 252), ('left', 85, 216)]:
        wheel = points(range(tyre-3, tyre+5))
        rim = points([tyre])
        radius = np.linalg.norm(wheel[:, 1:], axis=1).max()
        arm = points(range(start, start+31))
        pivot = np.array([-240, -40])
        sweep = np.linalg.norm(arm[:, 1:]-pivot, axis=1).max()
        margin = np.linalg.norm(pivot)-sweep-radius
        print(f'{side}: diameter {radius*.8:.1f} mm, wheel/arm gap at least {margin*.4:.1f} mm, '
              f'floor offset {(rim[:, 1].max()-floor)*.4:+.2f} mm')
        if margin <= 0 or abs(rim[:, 1].max()-floor) > 3:
            raise ValueError(f'Check {side} wheel')
    post = points([42, 43, 46, 47, 48])
    sensor = points([136])
    gap = post[:, 1].min()-sensor[:, 1].max()
    print(f'Post and switch vertical envelope difference: {gap*.4:+.2f} mm')


def main():
    plan, rows, _ = load(HERE)
    model = {key: mesh(line) for key, line in rows.items()}
    right_edge = model[161][:, :, 0].max()
    left_edge = model[166][:, :, 0].min()
    if not np.allclose([right_edge, left_edge], [10, 10], atol=.001, rtol=0):
        raise ValueError('Check the flexible bumper against the right elbow')
    check_stance(model)
    check_cables(plan['routes'], model)


if __name__ == '__main__':
    main()
