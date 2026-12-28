"""Draw battery access with the motor units supported and all three leads connected."""
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
import generate as render
from battery_views import power_panel

REAR = list(range(45, 56))
ELBOWS = [35, 36, 37, 38]
LEFT = [10, 12, 13, 33, 39, 40, 43, 73, 74, 77, 78, 81]
RIGHT = [11, 14, 15, 34, 41, 42, 44, 75, 76, 79, 80, 82]
SCOOP = list(range(16, 33))
TRAVEL = 60  # Three hole spacings, including the one occupied by the rail pin.


def service_routes(plan, travel):
    """Let each rear loop open out with its motor. Both plug axes stay fixed."""
    routes = plan["routes"].copy()
    for key, side, relax in (("left", -1, .4), ("right", 1, .3)):
        points = np.array(routes[key]["points"], float)
        points[:, 0] += side * travel * np.linspace(1, 0, len(points))
        points[:, 2] += relax * travel * np.array([0, .6, 1, 1, .6, 0])
        routes[key] = dict(routes[key], points=points, shift=[side * travel, 0, 0])
    return dict(plan, routes=routes)


def draw_service(output, selection):
    plan, rows, _ = render.step_plan.load(HERE)
    parts = {i: render.placement(line) for i, line in rows.items()}
    _, colour, brick = parts[1]
    parts[1] = "95646c01", colour, brick
    installed = dict(parts)
    output.mkdir(parents=True, exist_ok=True)
    cables = render.cables(plan, plan["cover"], parts)

    def save(number, image):
        path = output / f"{number}.png"
        render.save(image, path, path.with_suffix(".webp"), plan)
        print("Saved", number, flush=True)

    def panel(number, old, new, eye, arrows=(), marks=(), focus=None, size=(1400, 1100)):
        image = render.draw.step(output / f"{number}.png", None, old + cables, new, eye,
                                 arrows=arrows, rings=marks, boxparts=[], focus=focus,
                                 W=size[0], H=size[1])
        if render.draw.step.hidden:
            raise ValueError(f"Hidden socket in image {number}")
        return render.trim(image)

    for number, eye in ((1, [-1.1, -.72, 1]), (12, [.75, .47, -1])):
        if not selection or number in selection:
            full = [(*part, np.zeros(3)) for part in [*parts.values(), *cables]]
            page = render.draw.step(output / f"{number}.png", None, [], full, eye,
                                    boxparts=[], W=1300, H=1040)
            save(number, render.trim(page))

    def unit(remove, groups, eye, holes):
        """Render the same pin lines in opposite directions for refitting."""
        for group, delta in groups:
            for i in group:
                installed.pop(i)
        if selection and not selection & {remove, 13 - remove}:
            return
        keys = list(installed)
        moves = []
        for group, delta in groups:
            moves.append((list(range(len(keys), len(keys) + len(group))), delta))
            keys.extend(group)
        rows = render.unpack([installed.get(i, parts[i]) for i in keys])
        lib = render.assembly.lib
        _, arrows = render.pull.pull(lib, rows, moves, keys)
        offsets = np.zeros((len(keys), 3))
        for indices, delta in moves:
            offsets[indices] = delta
        marks = render.socket_marks.marks(lib, rows, offsets, render.pull.joints(lib, rows))
        if len(marks) != 2 * holes or len(arrows) != holes:
            raise ValueError(f"Check the {holes} joints in image {remove}")
        new = [(*parts[i], delta) for group, delta in groups for i in group]
        removal = [(b, a) for a, b in arrows]
        if len(groups) == 2:
            # Stop in the visible gap before the bracket masks the arrowhead.
            removal = [(b, np.asarray(a) + .32 * np.subtract(b, a)) for a, b in arrows]
        for n, lines in ((remove, removal), (13 - remove, arrows)):
            if selection and n not in selection:
                continue
            if len(groups) == 1:
                page = panel(n, list(installed.values()), new, eye, lines, marks)
            else:
                views = []
                for side in (-1, 1):
                    active = [item for item in new if item[3][0] * side > 0]
                    old = list(installed.values()) + [
                        (part, c, render.assembly.shift(*delta) @ pose)
                        for part, c, pose, delta in new if delta[0] * side < 0]
                    views.append(panel(n, old, active, [side * eye[0], *eye[1:]],
                                       [a for a in lines if a[0][0] * side > 0],
                                       [m for m in marks if m[2].centre[0] * side > 0],
                                       "new", (920, 940)))
                page = render.beside(*views)
            save(n, page)

    unit(2, [(REAR, [0, 0, -125])], [.03, 1, .45], 6)
    unit(3, [(ELBOWS, [0, 90, 0])], [.21, .98, -1], 4)
    cables = render.cables(service_routes(plan, TRAVEL), plan["cover"], parts)
    motors = [(LEFT, [-TRAVEL, 0, 0]), (RIGHT, [TRAVEL, 0, 0])]
    unit(4, motors, [.8, -.29, -.96], 2)
    for group, delta in motors:
        for i in group:
            part, c, pose = parts[i]
            installed[i] = part, c, render.assembly.shift(*delta) @ pose
    unit(5, [(SCOOP, [0, 96, 0])], [-.28, .78, 1], 4)

    for n in (6, 7):
        if selection and n not in selection:
            continue
        path = output / f"{n}.png"
        options = render.beside(*(power_panel(path, brick, aa=aa, opening=n == 6)
                                  for aa in (False, True)))
        if n == 6:
            old = [item for i, item in installed.items() if i != 1] + [("99141c01", 15, brick)]
            lid = brick @ render.assembly.shift(0, 90, 0)
            press = panel(n, old, [("95656", 71, lid, [0, 0, 0])], [-.53, 1, -.12],
                          [([-138, 85, z], [-86, 85, z]) for z in (-50, 50)],
                          focus="new", size=(1340, 900))
            options = render.stack(press, options)
        save(n, options)


if __name__ == "__main__":
    draw_service(Path(sys.argv[1]), set(map(int, sys.argv[2:])))
