"""Measure the walker's two flat cables and the clearance for the charger."""
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE.parent), str(ROOT / "cad")]
from buildsteps import piece, plug
from lesson import LessonLibrary, check_leads, lead, surface
from step_plan import part_rows
import ribbon


def check(routes):
    library = LessonLibrary(ROOT / "ldraw/used-parts.zip")
    parts = {i: piece(line) for i, line in part_rows((HERE / "model.ldr").read_text().splitlines())}
    for i, socket in ((238, "1"), (239, "231:A"), (240, "81"), (241, "231:4")):
        expected = plug({k-1: row for k, row in parts.items()}, socket)
        if not all(np.allclose(v, w, atol=.05) for v, w in zip(parts[i][2:], expected[2:])):
            raise ValueError(f"Wrong placement for plug {i}")

    def solid(row):
        name, _, at, turn = row
        return library.triangles(name + ".dat") @ np.reshape(turn, (3, 3)).T + np.array(at)

    assembly = [solid(row) for row in parts.values() if row[0] != "933c01"]
    _, _, at, turn = parts[231]
    assembly.append(solid(["95656", 71, np.add(at, [0, 90, 0]), turn]))
    # A 36 mm by 11.2 mm square channel encloses the 30 mm by 8 mm charging plug.
    corners = np.array([[x, y, z] for x in (-14, 14) for y in (-14, 14) for z in (-90, 0)])
    corners += np.array(at, int) + [0, 80, -111]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    assembly.append(np.array([corners[[i, j, k]] for a, b, c, d in faces for i, j, k in ((a, b, c), (a, c, d))]))
    for a in ("A", "A-fit"):
        for b in ("4", "4-fit"):
            check_leads([a, b], {"routes": routes}, parts, assembly, library.triangles("933c01.dat"))

    def near(view, points):
        import open3d as o3d
        return float(view.compute_distance(o3d.core.Tensor(
            np.reshape(points, (-1, 3)).astype(np.float32))).numpy().min()) * .4

    shell = library.triangles("933c01.dat")
    body = {i: solid(row) for i, row in parts.items() if row[0] != "933c01"}
    for key, device, start, end in (("A", 1, 238, 239), ("4", 81, 240, 241)):
        _, rings, poses = lead(routes[key], parts)
        other = "4" if key == "A" else "A"
        _, wire, plugs = lead(routes[other], parts)
        for i, owner, pose in ((start, device, poses[0]), (end, 231, poses[1])):
            placed = [mesh for ref, mesh in body.items() if ref != owner and
                      (owner == 231 or ref not in (231, 236, 237))]
            if owner == 231 or key == "4":
                placed.extend([surface(wire), *(shell @ q[:3, :3].T + q[:3, 3] for q in plugs)])
            view = ribbon.scene(placed)
            points = np.unique((shell @ pose[:3, :3].T + pose[:3, 3]).reshape(-1, 3), axis=0)
            way = near(view, points[None] + np.arange(0, 51, 2)[:, None, None]*pose[:3, 2])
            clip = np.array([[x, y, z] for x in range(-7, 8, 2) for y in range(13, 23, 2) for z in range(11, 21, 2)])
            latch = near(view, clip @ pose[:3, :3].T + pose[:3, 3])
            print(f"Plug {i} insertion {way:.2f} mm, latch {latch:.2f} mm")
            if min(way, latch) <= .3:
                raise ValueError(f"Check plug {i}")
        # Sweep the outer legs about their upper axles beyond the normal rocking angle.
        gap = float("inf")
        for x, group in ((-100, [88, 91, 106, 107, 110]), (100, [100, 103, 108, 109, 111])):
            axis = np.array([x, 0, 0])
            view = ribbon.scene([body[i] for i in group])
            for angle in np.deg2rad(np.arange(-35, 36, 5)):
                c, s = np.cos(angle), np.sin(angle)
                rotation = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
                gap = min(gap, near(view, (rings - axis) @ rotation + axis))
        print(f"{key} outer leg clearance over ±35 degrees: {gap:.1f} mm")
        if gap <= .5:
            raise ValueError(f"Check leg travel at {key}")


if __name__ == "__main__":
    check(json.loads((HERE / "plan.json").read_text())["routes"])
