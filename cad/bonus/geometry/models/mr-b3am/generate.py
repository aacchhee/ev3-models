"""Render the guide with a separate colour for each cable."""

import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, PngImagePlugin


def comparisons(draw):
    """Keep the seated section and show the reversed part at the same scale."""
    def pair(lib, parts, detail, file, fields):
        flip = {25: 33, 222: 223, 236: 241}.get(detail['axis'])
        if flip is None:
            return draw(lib, parts, detail, file, fields)
        rows = list(parts)
        if flip == 33:
            detail = {**detail, 'width': 140, 'show': [29, 33, 34]}
            detail.pop('hub')
        views = []
        for side in range(2):
            if side:
                for index in ((33, 34) if flip == 33 else (flip,)):
                    name, colour, at, mat = parts[index-1]
                    turn = np.reshape(mat, (3, 3)) @ np.diag([1, -1, -1])
                    # With its deep face in, the rim hub still meets the bush.
                    pos = [at[0]+20, *at[1:]] if flip == 33 else at
                    rows[index-1] = [name, colour, pos, turn.ravel().tolist()]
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



HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import bonus  # noqa: E402


def colour_routes():
    """Tint the ribbon. The transparent plugs and port labels stay unchanged."""
    import cables
    import holes
    import sections

    sections.draw = comparisons(sections.draw)
    inspect = holes.look

    def mouth(library, rows, drawn, new, moved, *args):
        result = inspect(library, rows, drawn, new, moved, *args)
        # The guide pivots about the long pin, so it has no straight pull.
        if any(rows[i][0] == '32054' and np.allclose(rows[i][2], [-100, -140, -190]) for i in moved):
            result[0].append([[-100, -140, -50], [0, 0, -1]])
        if any(rows[i][0] == '32054' and np.allclose(rows[i][2], [-100, -140, -61]) for i in moved):
            for i in moved:
                if rows[i][0] == '2780' and np.isclose(rows[i][2][0], -40):
                    result[0].append([[-40, rows[i][2][1], -70], [0, 0, -1]])
        return result

    holes.look = mouth

    colours = {"A": 1, "B": 4, "C": 14, "1": 0, "3": 25, "4": 2}

    class RoutedLeads(cables.Leads):
        def curve(self, name, way, rows, out=(0, 0)):
            if name == '3' and out[0]:
                out = 24, out[1]
            return super().curve(name, way, rows, out)

        def picture(self, *args, **kwargs):
            leads = super().picture(*args, **kwargs)
            for port, row, _, lines, tags, _ in leads:
                if port == '3' and args[0] == 125 and lines:
                    # Show the full movement beside the connector.
                    start, end = map(np.array, lines[0])
                    lines[0] = [(start+[21,-28,0]).tolist(), (end+[22,-28,0]).tolist()]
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
