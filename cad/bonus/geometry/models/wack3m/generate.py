"""Render the guide with a separate colour for each cable."""

import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import bonus  # noqa: E402


import numpy as np
from PIL import Image, ImageDraw, PngImagePlugin


def comparisons(draw):
    """Keep the seated section and show the reversed part at the same scale."""
    def pair(lib, parts, detail, file, fields):
        if detail['axis'] != 93 or 100 in detail['show']:
            return draw(lib, parts, detail, file, fields)
        rows = list(parts)
        detail = dict(detail, hub=97 if 97 in detail["show"] else 94)
        views = []
        for side in range(2):
            if side:
                index = 97 if 97 in detail["show"] else 94
                name, colour, at, mat = parts[index-1]
                turn = np.reshape(mat, (3, 3)) @ np.diag([1, -1, -1])
                rows[index-1] = [name, colour, at, turn.ravel().tolist()]
            draw(lib, rows, detail, file, fields)
            with Image.open(file) as image:
                views.append(image.copy())
        width, height = views[0].size
        canvas = Image.new('RGB', (2*width+28, height+78), 'white')
        pen = ImageDraw.Draw(canvas)
        for i, view in enumerate(views):
            canvas.paste(view, (i*(width+28), 78))
            x = width//2 + i*(width+28)
            if i:
                for d in (-1, 1):
                    pen.line((x-21,38-d*21,x+21,38+d*21), fill='#c52c37', width=10)
            else:
                pen.line((x-25,39,x-7,56,x+26,18), fill='#008257', width=10, joint='curve')
        info = PngImagePlugin.PngInfo()
        for k, value in fields.items():
            info.add_text(k, value)
        canvas.save(file, pnginfo=info)
    return pair



def colour_routes():
    """Tint the ribbon. The transparent plugs and port labels stay unchanged."""
    import cables
    import sections
    sections.draw = comparisons(sections.draw)

    colours = {"A": 1, "B": 4, "C": 14, "1": 0, "3": 25, "4": 2}

    class RoutedLeads(cables.Leads):
        def picture(self, *args, **kwargs):
            leads = super().picture(*args, **kwargs)
            for port, row, *_ in leads:
                row[1] = colours[port]
            return leads

    cables.Leads = RoutedLeads


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--render", type=Path, required=True, metavar="LIBRARY_DIR")
    cli.add_argument("--check", action="store_true")
    options = cli.parse_args()
    colour_routes()
    with TemporaryDirectory() as temp:
        bonus.generate(HERE.name, Path(temp), options.render, options.check)
