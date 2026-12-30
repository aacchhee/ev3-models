"""Sample the actual H25 plugs and flat runs at assembly and during both programs."""
import numpy as np
import open3d as o3d

from plates_h25 import HERE, assembly, draw, leads
from flat_cable import surface, unit
import step_plan


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


class Mesh:
    """Distances to nearby LDraw triangles. Ignore objects farther away than 10 LDU."""

    def __init__(self, triangles):
        self.vertices = triangles.reshape(-1, 3).astype("float32")
        self.lo = self.vertices.min(axis=0)
        self.hi = self.vertices.max(axis=0)
        self.scene = None

    def gap(self, points):
        if np.any((points.min(0) > self.hi+10) | (points.max(0) < self.lo-10)):
            return 10.
        near = points[np.all((points > self.lo-10) & (points < self.hi+10), axis=1)]
        if not len(near):
            return 10.
        if self.scene is None:
            self.scene = o3d.t.geometry.RaycastingScene(nthreads=1)
            indices = np.arange(len(self.vertices), dtype="uint32").reshape(-1, 3)
            self.scene.add_triangles(self.vertices, indices)
        return self.scene.compute_distance(near.astype("float32"), nthreads=1).numpy().min()


def clearance(points, objects, label, minimum=.5):
    gap = 10.
    lo, hi = points.min(0), points.max(0)
    for key, mesh in objects.items():
        if np.any((lo > mesh.hi+10) | (hi < mesh.lo-10)):
            continue
        value = mesh.gap(points)
        require(value > minimum, (label, key, "clearance in LDU", value))
        gap = min(gap, value)
    return gap


def inspect(port, spec, cable):
    centres, rings, shells = leads.geometry(*cable)
    width = unit(rings[:, 4] - centres)
    for i, pose in zip((0, -1), cable[1:], strict=True):
        frame = pose[:3, :3]
        require(np.allclose(frame.T @ frame, np.eye(3)), (port, "plug distortion"))
        profile = (rings[i] - pose[:3, 3]) @ frame
        require(np.allclose(profile.min(0), [-8, -3, 14]) and
                np.allclose(profile.max(0), [8, 3, 14]), (port, "cable exit"))
        require(np.allclose(width[i], frame[:, 0]), (port, "plug clocking"))
    # Check the full width, including the straight faces between the rounded edges.
    samples = np.concatenate([rings, (rings[:, [8, 17]]+rings[:, [9, 0]])/2], axis=1)
    step = np.diff(centres, axis=0)
    lengths = np.linalg.norm(step, axis=1)
    # Both plugs run from nose at z=-19 to the cable face at z=14.
    length = .4 * (lengths.sum() + 2*33)
    require(length < 10*spec["cm"], (port, "lead too short", length))
    tangent = unit(step)
    radius = .4 * lengths[:-1] / np.linalg.norm(np.diff(tangent, axis=0), axis=1)
    advance = np.sum(np.diff(rings, axis=0) * tangent[:, None], axis=2)
    require(advance.min() > 0, (port, "folded edge"))
    # Isolate roll from changes of heading by projecting each wide axis onto
    # the next normal plane. Check for sudden changes along the curve.
    normals = unit(np.gradient(centres, axis=0))
    projection = np.sum(width[:-1]*normals[1:], axis=1)[:, None]
    carried = unit(width[:-1]-projection*normals[1:])
    cosine = np.sum(carried*width[1:], axis=1)
    require(cosine.min() > .99, (port, "abrupt roll"))
    roll = np.degrees(np.arccos(cosine.clip(-1, 1))).sum()
    points = samples.reshape(-1, 3)
    plugs = [np.unique(mesh.reshape(-1, 3), axis=0) for mesh in shells]
    return points, plugs, Mesh(np.concatenate([surface(rings), *shells])), length, radius.min(), roll


def approaches(port, spec, cable, plugs, frames, model, fitted):
    n = {"C": 43, "1": 43, "A": 161, "B": 175, "3": 178}[port]
    for i, host in enumerate((spec["device"], 7)):
        step = 44 if i and n == 43 else n
        stage = frames[step-1].assembled
        pose = cable[i+1]
        require(host in stage and model[host].gap(plugs[i]) < .1, (port, "plug misses socket"))
        # The switch is approached sideways from the open edge. Its nose
        # clears the socket at 28 LDU. Pulling farther would meet motor C.
        reach = 30 if host == 37 else 40
        offsets = np.linspace(0, reach*pose[:3, 2], reach+1)
        if host == 37:
            side = offsets[-1] + np.linspace([0, 0, -80], [0, 0, 0], 81)
            lateral = (plugs[i]+side[:, None]).reshape(-1, 3)
            clearance(lateral, {host: model[host]}, "switch side feed")
            offsets = np.vstack([side, offsets])
        path = (plugs[i] + offsets[:, None]).reshape(-1, 3)
        nearby = {k: model[k] for k in stage if k != host}
        if step != 43:
            nearby.update(fitted)
        gap = clearance(path, nearby, (port, step, "plug approach"))
        clearance(plugs[i], {k: mesh for k, mesh in model.items() if k != host},
                  (port, "seated shell"))
        # Estimate space for pressing the exposed end of the offset tab.
        # This does not model finger size, spring force or latch compression.
        access = assembly.placed(np.array([[5.5, d, 15] for d in range(20, 49)]), pose)
        free = clearance(access, {**model, **fitted}, (port, "latch access"), minimum=5)
        print(f"{port} at {host} step {step}, insertion ≥{gap:.2f}, latch axis ≥{free:.2f} LDU")


def loose(plan, pieces, frames, model):
    """The two 25 cm leads stay with the moving half during step 44."""
    fitted = {}
    for port in ("1", "C"):
        spec = plan["routes"][port]
        cable = leads.route(spec, pieces, loose=True)
        points, plugs, mesh, length, radius, roll = inspect(port, spec, cable)
        nearby = {k: model[k] for k in frames[42].assembled}
        clearance(np.vstack([points, plugs[1]]), {**nearby, **fitted}, (port, "loose end"))
        fitted[port] = mesh
        (_, pull), = frames[43].pull
        fixed = {k: model[k] for k in frames[43].before}
        sweep = np.vstack([points, *plugs])
        gap = min(clearance(sweep+delta, fixed, (port, "base join"))
                  for delta in np.linspace(pull, np.zeros(3), 91))
        print(f"{port} loose {length:.1f} mm, bend {radius:.1f} mm, roll {roll:.1f}°, "
              f"join clearance ≥{gap:.2f} LDU")
    # Feed the loose switch plug straight up through the open frame.
    pose = assembly.shift(-146, -65, -66)
    pose[:3, :3] = [[1, 0, 0], [0, 0, 1], [0, -1, 0]]
    plug = assembly.placed(np.unique(draw.coloured("933c01.dat")[0].reshape(-1, 3), axis=0), pose)
    path = plug + np.linspace([0, 0, 0], [0, -125, 0], 126)[:, None]
    gap = clearance(path.reshape(-1, 3), nearby, "frame feed")
    print(f"Switch lead through frame ≥{gap:.2f} LDU")


def travel(plan, pieces, model):
    """Move the device end rigidly, taper the loop displacement to zero at the EV3."""
    groups = {name: {} for name in ("fixed", "swivel", "lower", "upper", "wrist")}
    for i, mesh in model.items():
        if 160 <= i <= 177 or 251 <= i <= 254 or i == 269 or i >= 279:
            group = "lower"
        elif 178 <= i <= 185 or 255 <= i <= 260:
            group = "upper"
        elif 186 <= i <= 250:
            group = "wrist"
        elif 111 <= i <= 275 or 39 <= i <= 43 or i == 91:
            group = "swivel"
        else:
            group = "fixed"
        groups[group][i] = mesh

    routes = plan["routes"]
    anchors = {"C": "fixed", "1": "fixed", "A": "wrist", "B": "swivel", "3": "upper"}
    worst = {port: [0., 100., 0.] for port in anchors}
    gap = 10.
    # The empty check covers an initial 10° yaw and a dip at home. The
    # transfer adds a longer arc and dips at the destination too.
    # Include the B +34 set-down and adjacent endpoint poses for play.
    poses = [(yaw, 0) for yaw in range(0, -29, -1)]
    poses.extend((yaw, dip) for yaw in (0, -1, -24, -26, -28) for dip in range(1, 9))
    for yaw, dip in poses:
        swivel = assembly.rotation(yaw, "y", [0, 0, 0])
        lower = assembly.rotation(dip, "x", [0, -402, 176])
        upper = assembly.rotation(dip, "x", [0, -462, 176])
        span = np.array([0., 0., -420.])
        wrist = assembly.shift(*(lower[:3, :3] @ span - span))
        move = {"fixed": np.eye(4), "swivel": swivel, "lower": swivel @ lower,
                "upper": swivel @ upper, "wrist": swivel @ wrist}
        fitted = {}
        for port, anchor in anchors.items():
            spec = routes[port]
            controls, first, last = leads.route(spec, pieces)
            effect = move[anchor]
            weight = np.r_[1, np.linspace(1, 0, len(controls)-2), 0][:, None]
            curve = controls + weight * (assembly.placed(controls, effect) - controls)
            cable = (curve, effect @ first, last)
            points, plugs, mesh, length, radius, roll = inspect(port, spec, cable)
            high, low, twist = worst[port]
            worst[port] = [max(length, high), min(radius, low), max(roll, twist)]
            label = (port, yaw, dip)
            all_points = np.vstack([points, *plugs])
            gap = min(gap, clearance(all_points, fitted, label))
            fitted[port] = mesh
            for name, parts in groups.items():
                back = np.linalg.inv(move[name])
                local = assembly.placed(points, back)
                gap = min(gap, clearance(local, parts, label))
                for host, plug in zip((spec["device"], 7), plugs, strict=True):
                    nearby = {k: m for k, m in parts.items() if k != host}
                    gap = min(gap, clearance(assembly.placed(plug, back), nearby, label))
                if name == "wrist":
                    # Bound the full swivel of each finger in its working
                    # plane, independently of the programmed crank angle.
                    for i in (233, 237, 241, 245):
                        centre = pieces[i][2][:3, 3]
                        reach = np.linalg.norm((model[i].vertices-centre)[:, :2], axis=1).max()
                        delta = assembly.placed(all_points, back) - centre
                        outside = np.maximum(np.abs(delta[:, 2])-11,
                                             np.linalg.norm(delta[:, :2], axis=1)-reach)
                        require(outside.min() > 1, (port, "finger sweep", i))
    print(f"{len(poses)} positions, minimum sampled separation ≥{gap:.2f} LDU")
    for port, (length, radius, roll) in worst.items():
        spare = 10*routes[port]["cm"] - length
        print(f"{port} minimum spare {spare:.1f} mm, bend {radius:.1f} mm, max roll {roll:.1f}°")


def battery(plan, pieces, model, fitted):
    """All five leads stay plugged in while the beam, the lid and either battery go straight down."""
    step, = [s for s in plan["steps"] if s["id"] == "battery-beam"]
    (unit, way), = step["spread"]
    bay = pieces[7][2] @ assembly.shift(0, 90, 0)
    moving = [model[i].vertices for i in unit]
    moving += [assembly.placed(draw.coloured(part)[0].reshape(-1, 3), bay) for part in ("99143.dat", "95656.dat")]
    for points in moving:
        lo, hi = np.minimum(points.min(0), points.min(0)+way), np.maximum(points.max(0), points.max(0)+way)
        for port, cable in fitted.items():
            require(not np.any(np.all((cable.vertices > lo) & (cable.vertices < hi), axis=1)),
                    (port, "crosses the way to the battery"))
    print("battery change: all five leads clear")


def main():
    plan, rows, frames = step_plan.load(HERE)
    pieces = {i: (s.split()[-1][:-4], int(s.split()[1]), assembly.reference(s.split())[1])
              for i, s in rows.items()}
    model = {i: Mesh(assembly.placed(draw.coloured(name+".dat")[0], pose))
             for i, (name, _, pose) in pieces.items()}
    loose(plan, pieces, frames, model)
    fitted = {}
    for port in ("C", "1", "A", "B", "3"):
        spec = plan["routes"][port]
        cable = leads.route(spec, pieces)
        points, plugs, mesh, length, radius, roll = inspect(port, spec, cable)
        gap = clearance(points, model, (port, "wire"))
        clearance(np.vstack([points, *plugs]), fitted, (port, "fitted leads"))
        approaches(port, spec, cable, plugs, frames, model, fitted)
        fitted[port] = mesh
        print(f"{port} {length:.1f}/{10*spec['cm']} mm, bend {radius:.1f} mm, "
              f"roll {roll:.1f}°, gap ≥{gap:.2f} LDU")
    travel(plan, pieces, model)
    battery(plan, pieces, model, fitted)


if __name__ == "__main__":
    main()
