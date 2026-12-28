"""Check sight lines and available cable space for Endeavour's named steps."""
import numpy as np

import generate
import pull
import ribbon
import sight
from connections import placed
from details import lead, triangles
from flat_cable import surface


def shaft_slice(faces, start, end):
    """Clip the long sides of an axle even if none of their centres lies in the joint."""
    direction = sight.unit(end-start)
    for origin, normal in [(start, direction), (end, -direction)]:
        clipped = []
        for triangle in faces:
            signed = (triangle-origin) @ normal
            polygon = []
            for i, b in enumerate(signed):
                a = signed[i-1]
                if (a < 0) != (b < 0):
                    polygon.append(triangle[i-1]+a/(a-b)*(triangle[i]-triangle[i-1]))
                if b >= 0:
                    polygon.append(triangle[i])
            for k in range(2, len(polygon)):
                clipped.append([polygon[0], polygon[k-1], polygon[k]])
        faces = np.array(clipped)
    return faces


def hidden(library, drawing, arrows, step):
    """Require a clear view of each receiving hole, new piece and exposed pin tip."""
    home, shift, moving = drawing
    solids = [triangles(library, part)+v for part, v in zip(home, shift, strict=True)]
    rings = sight.marks(library, home, shift)
    spots = [(c, n, key, 9, sight.FACE) for c, n, key, _ in rings]
    plugs = [np.array(home[i][2])+shift[i] for i in moving if home[i][0] == "933c01"]
    for k, (start, tip) in enumerate(np.array(arrows, float).reshape(-1, 2, 3)):
        if any(np.linalg.norm(start-p) < 30 for p in plugs):
            axis = sight.unit(start-tip)
            spots.append((tip+axis*6, axis, ("plug", k), 2, .05))
    view = sight.Sight(solids, moving, spots, [arm for *_, arm in rings])
    # A pin already on the robot may be almost invisible as a whole. Require
    # visibility of the section between the two mouths of the future joint.
    count = 0
    for i, hole, _, _, ends in pull.joints(library, home):
        if i in moving or np.linalg.norm(shift[i]-shift[hole]) < .1:
            continue
        a, b = np.array(ends)+shift[i]
        target = shaft_slice(solids[i], a, b)
        if not len(target):
            raise ValueError(f"Missing shaft surface in {step['id']}")
        short = sight.Sight([target], [0], [])
        view.solo.append((("tip", i, hole), *short.solo[0][1:]))
        count += 1

    def missing(eye):
        obscured, parts = view.hidden(eye)
        return obscured | parts

    unseen = missing(step["eye"])
    if second := step.get("second"):
        unseen &= missing(second)
    print(f"{step['id']}: {len(rings)//2} holes, {count} fixed shafts, hidden {unseen or '-'}")
    return unseen


def routes(library, parts, leads):
    """Check the flat cables with their plugs against the parts, the larger battery back and each other."""
    plug = library.triangles("933c01.dat")
    chassis = [triangles(library, p) for i, p in parts.items() if i != 0]
    brick = triangles(library, ["95646c01", *parts[0][1:]])
    loose = [name for name, lead in leads.items() if "port" not in lead]
    fitted = [name for name in leads if name not in loose]
    # Loose cables wait in the chassis before the brick is lowered onto them.
    for names, solids in ((loose, chassis), (fitted, [*chassis, brick])):
        around, bodies = ribbon.scene(solids), {}
        for name in names:
            centres, rings, plugs = lead(leads[name], parts)
            length, flat, edge = ribbon.bends(centres, rings)
            gap = ribbon.gap(around, rings)
            print(f"{name}: {length:.1f} of {leads[name]['cm']} cm from tip to tip, bends {flat:.1f} mm over the "
                  f"flat and {edge:.1f} mm on edge, {gap:.1f} mm from the parts")
            if length > leads[name]["cm"] or flat < 3.5 or edge < 8 or gap <= .5:
                raise ValueError(f"{name}: cable length or route")
            body = ribbon.scene([surface(rings), *(placed(plug, pose) for pose in plugs)])
            for other, (scene, line) in bodies.items():
                if min(ribbon.gap(scene, rings), ribbon.gap(body, line)) <= .5:
                    raise ValueError(f"{name} touches {other}")
            bodies[name] = body, rings


def gyro_plug(library, parts, drawing):
    """Sample the drawn plug along its approach past the bent support."""
    plug = generate.sheets.plug(parts, "76")
    home, shifts, moving = drawing
    delta, = [shifts[i] for i in moving if home[i][0] == plug[0]
              and np.allclose(home[i][2], plug[2])]
    brace = sight.scene(triangles(library, parts[78-1]))
    faces = triangles(library, plug)
    surface = np.vstack([faces.reshape(-1, 3), faces.mean(axis=1),
                         ((faces+np.roll(faces, 1, axis=1))/2).reshape(-1, 3)])
    offsets = np.linspace(np.zeros(3), delta, int(np.ceil(np.linalg.norm(delta)))+1)
    cloud = (surface[None, :, :] + offsets[:, None, :]).astype(np.float32)
    gap = brace.compute_distance(cloud).numpy().min()
    print(f"Gyro plug to support during insertion: {gap*.4:.2f} mm")
    if gap < 1:
        raise ValueError("Gyro plug crosses support 78")


def main():
    book, lines, _ = generate.step_plan.load(generate.HERE)
    parts = {key-1: generate.sheets.piece(line) for key, line in lines.items()}
    plan, _ = generate.guide(book)
    library = generate.Library(generate.prepare.source("ldraw-library.zip"))
    routes(library, parts, book["routes"])
    failures = []
    for job in generate.sheets.pictures(plan, parts, "endeavour"):
        step = plan[job[0]-1]
        *_, arrows, drawing = generate.sheets.pulled(library, job, step)
        if step["id"] == "gyro-lead":
            gyro_plug(library, parts, drawing)
        if drawing and hidden(library, drawing, arrows, step):
            failures.append(step["id"])
    if failures:
        raise SystemExit("Check " + ", ".join(failures))


if __name__ == "__main__":
    main()
