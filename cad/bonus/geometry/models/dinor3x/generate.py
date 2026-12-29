"""Render the guide with a separate colour for each cable."""

import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import bonus  # noqa: E402


def colour_routes():
    """Tint the ribbon. The transparent plugs and port labels stay unchanged."""
    import cables
    import holes
    import sections
    import numpy as np

    # The slot in 32009 is continuous. Mark the centre used by the second
    # blue pin, on the face that actually faces the camera.
    standard_look = holes.look

    def slot_marks(library, rows, drawn, new, moved, eye, *args):
        result = standard_look(library, rows, drawn, new, moved, eye, *args)
        walls = [i for i, r in enumerate(rows) if r[0] == "32009"]
        if walls and len(rows) <= 9:
            for pin, r in enumerate(rows):
                if r[0] != "6558" or abs(r[2][2]+402.7849) > .01:
                    continue
                for wall in walls:
                    if wall not in new and pin not in new:
                        continue
                    normal = 1 if eye[0] > 0 else -1
                    centre = [drawn[wall][2][0]+10*normal, *r[2][1:]]
                    result[0].append([centre, [normal, 0, 0]])
        return result

    holes.look = slot_marks

    # In the blade definition the shaft is local Z. Use it as local X
    # only for the cutaway and crop around the two cheeks.
    standard_section = sections.draw

    def blade_section(library, parts, detail, file, fields):
        i = detail["axis"]-1
        name, colour, centre, matrix = parts[i]
        if name != "98568":
            return standard_section(library, parts, detail, file, fields)

        class Blade:
            def male(self, part):
                return part == "98568.dat" or library.male(part)

            def pin_axis(self, part):
                return np.array([[-25, 0, 0], [25, 0, 0]])

            def triangles(self, part):
                shape = library.triangles(part)
                return shape[..., [2, 0, 1]] if part == "98568.dat" else shape

        parts = parts.copy()
        axes = np.array(matrix).reshape(3, 3)[:, [2, 0, 1]]
        parts[i] = name, colour, centre, axes.ravel()
        return standard_section(Blade(), parts, detail, file, fields)

    sections.draw = blade_section

    colours = {"A": 1, "B": 4, "C": 14, "1": 0, "3": 25, "4": 2}

    class RoutedLeads(cables.Leads):
        def curve(self, name, way, rows, out=(0, 0)):
            if name in ("1", "4") and out[1]:
                out = out[0], 27
            return super().curve(name, way, rows, out)

        def picture(self, *args, **kwargs):
            leads = super().picture(*args, **kwargs)
            for port, row, _, arrows, tags, _ in leads:
                # Show the pull beside the plug, parallel to its travel.
                # The motor close-up and the sensor close-up complement each other.
                for line in arrows:
                    if args[0] == 162 or (args[0] in (85, 156) and port in ("1", "4") and line[0][2] < -120):
                        for k, (x, y, z) in enumerate(line):
                            line[k] = (x, -158, -155 if z < -128 else z)
                row[1] = colours[port]
            return leads

    cables.Leads = RoutedLeads


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--render", type=Path, required=True, metavar="LIBRARY_DIR")
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--draft", type=Path)
    cli.add_argument("--only", nargs="+", default=[])
    options = cli.parse_args()
    if options.only and not options.draft:
        cli.error("--only requires --draft")
    colour_routes()
    with TemporaryDirectory() as temp:
        bonus.generate(HERE.name, Path(temp), options.render, options.check, options.draft, options.only)
