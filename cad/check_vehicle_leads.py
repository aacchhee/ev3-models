"""Check the fitted flat leads of an independent vehicle against its LDraw assembly.

Run python cad/check_vehicle_leads.py ROBOT from the repository root.
Distances are sampled estimates in LDraw units, not a test of cable flexibility.
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
import open3d as o3d

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "variants"))
import assembly
import step_plan
import vehicle_leads as leads


def require(valid, message):
    if not valid:
        raise ValueError(message)


def add(scene, mesh):
    vertices = np.ascontiguousarray(mesh.reshape(-1, 3), dtype=np.float32)
    faces = np.arange(len(vertices), dtype=np.uint32).reshape(-1, 3)
    return scene.add_triangles(vertices, faces)


def clearance(scene, labels, samples):
    query = np.ascontiguousarray(samples.reshape(-1, 3), dtype=np.float32)
    hits = scene.compute_closest_points(query, nthreads=1)
    gap = np.linalg.norm(query - hits["points"].numpy(), axis=1)
    index = gap.argmin()
    return gap[index], labels[hits["geometry_ids"].numpy()[index]], query[index].round(1)


def check(folder):
    plan, rows, frames = step_plan.load(folder)
    items = {}
    labels = {}
    scene = o3d.t.geometry.RaycastingScene(nthreads=1)
    for key, row in rows.items():
        name, matrix = assembly.reference(row.split())
        items[key] = (Path(name).stem, int(row.split()[1]), matrix)
        labels[add(scene, assembly.placed(assembly.lib.triangles(name), matrix))] = key

    fitted = plan["cover"]["routes"]
    expected = plan["reader"]["ports"]
    require(len(fitted) == len(expected), "Check the leads in the final assembly")
    ports, devices, issues = set(), set(), []
    for key in fitted:
        route = plan["routes"][key]
        device, port = route["device"], route["port"]
        require(not route.get("loose") and not route.get("shift"), f"{key} is not seated")
        require(port in expected and port not in ports, f"Check port {port}")
        require(device not in devices and items[device][0] ==
                {"large": "95658", "ultrasonic": "95652"}[expected[port]], f"Check device {device}")
        require(any(key in f.step.get("routes", []) for f in frames), f"Missing route {key}")
        ports.add(port)
        devices.add(device)
        cable = leads.lead(route, items, plan["brick"])
        centres, rings = leads.profile(cable)
        width = rings[:, 4] - rings[:, 13]
        thick = rings[:, 8] - rings[:, 0]
        require(np.allclose(np.linalg.norm(width, axis=1), 16), f"{key} width")
        require(np.allclose(np.linalg.norm(thick, axis=1), 6), f"{key} thickness")
        for index, pose in zip((0, -1), cable[1]):
            require(np.allclose(width[index], 16 * pose[:3, 0]), f"{key} latch alignment")
            require(np.allclose(centres[index], leads.wire_end(pose)), f"{key} end")
        segments = np.diff(centres, axis=0)
        lengths = np.linalg.norm(segments, axis=1)
        tangent = segments / lengths[:, None]
        change = np.linalg.norm(np.diff(tangent, axis=0), axis=1)
        radius = np.min((lengths[:-1] + lengths[1:]) / (2 * np.maximum(change, 1e-9)))
        # Allow 33 LDU per plug from cable exit to plug nose.
        used = (lengths.sum() + 66) / 25
        slack = route["cm"] - used
        t = np.arange(.1, 1, .1)[None, :, None]
        sides = [rings[:, a, None] * (1-t) + rings[:, b, None] * t for a, b in ((8, 9), (17, 0))]
        samples = np.concatenate([rings, *sides, centres[:, None]], axis=1)
        gap, other, location = clearance(scene, labels, samples)
        print(f"{key} to {port} uses {used:.2f} cm, spare {slack:.2f} cm, "
              f"minimum radius {radius:.1f} LDU, gap {gap:.2f} LDU to {other} at {location}")
        if slack <= 0 or radius <= 8 or gap <= .5:
            issues.append(key)
        mesh, plugs = leads.cable_mesh(cable)
        labels[add(scene, np.concatenate([mesh, *plugs]))] = key
    require(not issues, f"Inspect cable length, bend or clearance on {issues}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("robot")
    record = HERE.parent / "robots" / parser.parse_args().robot / "robot.json"
    check((HERE.parent / json.loads(record.read_text())["model"]).parent)
