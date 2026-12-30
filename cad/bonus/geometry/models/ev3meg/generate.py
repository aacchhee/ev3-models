"""Render this guide with the central axle hole of the 24-tooth gear."""

import argparse
from functools import cache
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import bonus  # noqa: E402


class GearLibrary(bonus.Library):
    @cache
    def holes(self, part):
        found = super().holes(part)
        # The cross in 3648b uses faces. Its axis and depth match socket_marks.
        if Path(part).stem.lower() == "3648b" and not any(
            np.linalg.norm(a[:2]) < .01 and np.linalg.norm(b[:2]) < .01 for a, b in found
        ):
            return [*found, (np.array([0., 0, -10]), np.array([0., 0, 10]))]
        return found


def colour_routes():
    """Tint the ribbon. The transparent plugs and port labels stay unchanged."""
    import cables

    colours = {"A": 1, "B": 4, "C": 14, "1": 0, "3": 25, "4": 2}

    class RoutedLeads(cables.Leads):
        def curve(self, name, way, rows, out=(0, 0)):
            # Keep the ribbon behind the plug when the free lead for a
            # sensor moves with it on the way into the socket.
            if name in ("3", "4") and out[0]:
                shift = self.seat(rows[self.table[name]["device"]])[:3, 2] * out[0]
                points = np.asarray(way["points"], float)
                span = np.r_[0, np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()]
                weight = 1 - np.clip((span-90) / 145, 0, 1)
                way = way | {"points": points + weight[:, None] * shift}
            return super().curve(name, way, rows, out)

        def picture(self, *args, **kwargs):
            leads = super().picture(*args, **kwargs)
            for port, row, *_ in leads:
                row[1] = colours[port]
            return leads

    cables.Leads = RoutedLeads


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
    bonus.Library = GearLibrary
    colour_routes()
    wheel_sections()
    with TemporaryDirectory(prefix="bonus-ev3meg-") as temp:
        bonus.generate("ev3meg", Path(temp), args.render, args.check, args.draft.resolve() if args.draft else None, args.pictures)
