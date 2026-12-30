"""Render KRAZ3 with the centre hole of both 24-tooth gears marked."""
import argparse
from functools import cache
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bonus
from connections import join_intervals


class Kraz3Library(bonus.Library):
    """The 24-tooth gear's central cross uses faces instead of a hole primitive."""

    @cache
    def holes(self, part):
        holes = super().holes(part)
        if Path(part).stem.lower() == "3648b":
            return join_intervals([*holes, (np.array([0., 0, -10]), np.array([0., 0, 10]))])
        return holes


def colour_routes():
    """Tint the ribbon. The transparent plugs and port labels stay unchanged."""
    import cables

    colours = {"A": 1, "B": 4, "C": 14, "1": 0, "3": 25, "4": 2}

    class RoutedLeads(cables.Leads):
        def curve(self, name, way, rows, out=(0, 0)):
            # Carry the adjacent bends with the plug and taper the displacement
            # to zero before the opposite end. Leave seated paths untouched.
            if any(out):
                points = np.array(way["points"], float)
                lead = self.table[name]
                for j, distance in enumerate(out):
                    if not distance:
                        continue
                    shift = self.seat(rows[lead[cables.ENDS[j]]],
                                      name if j else None)[:3, 2] * distance
                    tail = points[::-1] if j else points
                    span = np.r_[0, np.linalg.norm(np.diff(tail, axis=0), axis=1).cumsum()]
                    # The motor A cable is entirely free at its upper end.
                    # Carry the whole cable out as the robot tips back.
                    if name == "A" and not j:
                        tail += shift
                        continue
                    blends = {"A": (25, 100), "B": (90, 200), "3": (90, 200)}
                    keep, fade = blends.get(name, (48, 125)) if j else (48, 125)
                    amount = np.clip((span - keep) / fade, 0, 1)
                    tail += (1 - amount**2 * (3 - 2*amount))[:, None] * shift
                way = way | {"points": points}
            return super().curve(name, way, rows, out)

        def picture(self, *args, **kwargs):
            leads = super().picture(*args, **kwargs)
            for port, row, *_ in leads:
                row[1] = colours[port]
            return leads

    cables.Leads = RoutedLeads
    # The rear brace clears the wings by sliding in just above the motors.
    # The four socket mouths leave only 4 LDU below its pins. Indicate
    # lowering beside the brace instead of trying to fit arrows in that gap.
    common_pull = bonus.pull

    def brace_pull(library, rows, moves, names=None):
        if (len(moves) == 1 and moves[0][1] == [0, -24, 0]
                and len(moves[0][0]) == 15 and rows[moves[0][0][0]][0] == "40490"):
            ids, vector = moves[0]
            shifted = [[part, col, list(np.add(pos, vector)) if i in ids else pos, axes]
                       for i, (part, col, pos, axes) in enumerate(rows)]
            return shifted, []
        return common_pull(library, rows, moves, names)
    bonus.pull = brace_pull


def wheel_sections():
    """Show opposite orientations of the same asymmetric rim on its axle."""
    import sections
    from PIL import Image, ImageDraw, PngImagePlugin
    original = sections.draw

    def compare(library, parts, detail, file, fields):
        if "comparison" not in detail:
            return original(library, parts, detail, file, fields)
        wrong = list(parts)
        index = detail["comparison"] - 1
        pid, colour, pos, matrix = parts[index]
        assert pid == "56145"
        mirrored = np.asarray(matrix).reshape(3, 3) @ np.diag([1, -1, -1])
        wrong[index] = (pid, colour, pos, mirrored.ravel().tolist())
        def slice_view(scene):
            # The far barrel would hide the offset of the axle socket. Open
            # a window through the spokes and retain the full outer profile.
            outer = sections.cutaway(library, scene, detail).copy()
            inner = sections.cutaway(library, scene, detail | {"hub": index + 1})
            band = round(outer.shape[0] * 21 / detail.get("width", 64))
            mid = outer.shape[0] // 2
            outer[mid-band:mid+band] = inner[mid-band:mid+band]
            return Image.fromarray(outer)
        left, right = map(slice_view, (parts, wrong))
        w, h = left.size
        result = Image.new("RGB", (w*2+42, h+82), "white")
        draw = ImageDraw.Draw(result)
        for x, im, col in [(0, left, "#00894f"), (w+28, right, "#c93324")]:
            result.paste(im, (x+7, 7))
            draw.rectangle((x, 0, x+w+13, h+81), outline=col, width=5)
            mid = x+w//2+7
            if x == 0:
                draw.line([(mid-25,h+40), (mid-8,h+57), (mid+25,h+22)], fill=col, width=11)
            else:
                for sign in (1, -1):
                    draw.line([(mid-sign*18,h+23), (mid+sign*18,h+59)], fill=col, width=11)
        info = PngImagePlugin.PngInfo()
        for key, value in fields.items():
            info.add_text(key, value)
        file.parent.mkdir(parents=True, exist_ok=True)
        result.save(file, pnginfo=info)
    sections.draw = compare


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--render", type=Path, required=True, metavar="LIBRARY_DIR")
    cli.add_argument("--draft", type=Path, help="Output folder for selected pictures")
    cli.add_argument("pictures", nargs="*", help="Display numbers such as 17 17a")
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    bonus.Library = Kraz3Library
    colour_routes()
    wheel_sections()
    with TemporaryDirectory(prefix="bonus-kraz3-") as temp:
        bonus.generate("kraz3", Path(temp), args.render, args.check, args.draft.resolve() if args.draft else None, args.pictures)
