"""Geometry specific to stable EV3Lessons plans."""
from functools import cache
import json

import numpy as np

from connections import Library, placed, unit


class LessonLibrary(Library):
    @cache
    def holes(self, part):
        """Include the hub's countersunk pin mouths, beyond the narrow bore."""
        holes = super().holes(part)
        if part != "99617c01.dat":
            return holes
        # 54725.dat has a cylindrical bore from 12 to 28 and a 2 LDU
        # recess at each end. The central axle hole already spans the hub.
        return [(a - unit(b-a)*2, b + unit(b-a)*2) if abs(np.linalg.norm(b-a)-16) < .01
                else (a, b) for a, b in holes]

    @cache
    def pin_axes(self, part):
        """A corner connector has four separate, moulded 1L pins."""
        if part == "55615.dat":
            return [placed(np.array([[0, 0, 0], [0, -20, 0]]), transform)
                    for name, transform in self.refs(part) if name == "connect7.dat"]
        return [self.pin_axis(part)] if self.male(part) else []


def cable_path(points):
    """Round each bend without changing the socket positions or exit tangents."""
    points = np.asarray(points, float)
    path = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        start = b + .45 * (a-b)
        end = b + .45 * (c-b)
        path.extend((1-t)**2*start + 2*t*(1-t)*b + t*t*end for t in np.linspace(0, 1, 9))
    return np.array([*path, points[-1]])


def tubes(points, radius=5):
    """A black cord with smooth bends, depth-tested by the normal renderer."""
    previous = None
    path = cable_path(points)
    radial = unit(np.cross(path[1]-path[0], np.eye(3)[np.argmin(abs(path[1]-path[0]))]))
    for point, tangent in zip(path, np.gradient(path, axis=0), strict=True):
        across = unit(np.cross(tangent, radial))
        radial = unit(np.cross(across, tangent))
        angles = np.linspace(0, 2*np.pi, 13)[:, None]
        ring = point + radius*(np.cos(angles)*radial + np.sin(angles)*across)
        if previous is not None:
            for i in range(12):
                quad = np.array([previous[i], previous[i+1], ring[i+1], ring[i]])
                yield "4 16 " + " ".join(f"{v:.4f}" for v in quad.ravel())
        previous = ring


def add_routes(source, routes, ends=None):
    """Extend the disposable renderer input only. Cords never enter the parts count."""
    if not routes:
        return
    data = json.loads(source.read_bytes())
    for key, points in routes.items():
        lines = list(tubes(points))
        # Show a loose plug before its numbered part is seated in a socket.
        if ends and key in ends:
            plug = ends[key]
            if len(plug.split()) != 15 or not plug.startswith("1 "):
                raise ValueError(f"Expected a type-1 plug reference for {key}")
            lines.append(plug)
        data[f"cord-{key}.dat"] = lines
    source.write_text(json.dumps(data, separators=(",", ":")), encoding="utf8")


def routed(rows, names):
    return rows + [[f"cord-{name}", 0] for name in names]


def annotate(pixels, labels):
    """Put socket letters on the matching pulled-out plugs or their cables."""
    from PIL import Image, ImageDraw, ImageFont
    image = Image.fromarray(pixels)
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
    for label, (x, y) in labels.items():
        size = 22
        x = min(max(x, size+2), image.width-size-2)
        y = min(max(y, size+2), image.height-size-2)
        draw.rounded_rectangle([x-size, y-size, x+size, y+size], radius=6,
                               fill="white", outline="#253541", width=2)
        draw.text((x, y), label, font=font, anchor="mm", fill="#253541")
    return np.asarray(image)


def visibility(library, jobs, plan):
    """Test the actual cameras, including exposed pin tips on both halves of a join."""
    from importlib.util import module_from_spec, spec_from_file_location
    from pathlib import Path
    import pull
    import sight
    path = Path(__file__).resolve().parents[4] / "tools/hole-marks/sight.py"
    spec = spec_from_file_location("hole_marks", path)
    checker = module_from_spec(spec)
    spec.loader.exec_module(checker)
    failed = []
    for n, _, eye, _, before, new, arrows, more in jobs:
        if not more:
            continue
        step = plan[n-1]
        rows, shift, solo = more
        joints = list(pull.joints(library, rows))
        tips = checker.tips(joints, shift, [i for i in range(len(rows)) if i not in solo])
        # Downstream mouths in a stack are checked by the side section.
        marked = sight.marks(library, rows, shift)
        rings = [(c, normal, checker.socket_marks.Socket(k[0], rows[k[0]][0], k[1], arm))
                 for c, normal, k, arm in marked if k]
        solids = [library.triangles(p+".dat") @ np.reshape(m, (3, 3)).T + at + s
                  for (p, _, at, m), s in zip(rows, shift, strict=True)]
        check = checker.Sight(solids, solo, rings, tips=tips)
        holes, hidden = check.look(eye)
        if "second" in step:
            h, p = check.look(step["second"])
            holes &= h
            hidden &= p
        if holes or hidden:
            print(n, step["id"], "hidden", sorted(holes), sorted(hidden))
            print("  try", checker.plan(check, eye))
            failed.append(n)
        else:
            print(n, step["id"], len(rings), "mouths,", len(tips), "tips")
    if failed:
        raise SystemExit(f"Check visibility at {failed}")
