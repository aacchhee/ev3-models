"""After buildsteps.py --draw LIB --output OUT, run draw_options.py LIB OUT.

Start from freshly rendered steps 60, 62, 64 and 89. Use the same
CAD archive and renderer. These variants do not alter the main inventory.
"""
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[3])]
import buildsteps as sheets
from step_plan import part_rows


def soles(parts):
    """Bottom view, sensor ahead. Loaded pad footprints centred on holes 2 and 6."""
    sheet = np.full((422, 900, 3), 255, dtype=np.uint8)
    y, x = np.mgrid[:422, :900]
    for ref in (115, 121, 128, 134):
        _, _, at, _ = parts[ref]
        u = int(450+2.5*at[0])
        sheet[(abs(x-u) < 25) & (abs(y-211) < 175)] = [189, 201, 210]
        for hole in range(1, 8):
            v = 211+50*(hole-4)
            sheet[(x-u)**2+(y-v)**2 < 14**2] = 255
            if hole not in (2, 6):
                continue
            inner = abs(at[0]) < 100
            sheet[(abs(x-u) <= 19) & (abs(y-v) <= 25)] = [0, 128, 92] if inner else [22, 98, 200]
            if inner:
                arrow = [((u, v+14), (u, v-14)), ((u, v-14), (u+10, v-2)), ((u, v-14), (u-10, v-2))]
                sheets.mark(sheet, arrow, (255, 255, 255), 3.2)
    # Mark the sensor end of the bottom view using the same port number as the wiring.
    from PIL import Image, ImageDraw, ImageFont
    panel = Image.new("RGB", (900, 518), "white")
    panel.paste(Image.fromarray(sheet), (0, 96))
    pen = ImageDraw.Draw(panel)
    pen.rounded_rectangle((355, 6, 545, 88), 14, fill="#344257")
    for x in (388, 512):
        pen.ellipse((x-21, 26, x+21, 68), fill="#172035", outline="#d4e4ef", width=4)
    pen.text((450, 49), "4", font=ImageFont.truetype("DejaVuSans-Bold.ttf", 44),
             anchor="mm", fill="white")
    return np.asarray(panel)


def main(lib, output):
    parts = {i: sheets.piece(line) for i, line in part_rows((HERE/'model.ldr').read_text().splitlines())}
    # 3713 has its bore along Z, parallel to the 3L axle in the first bar.
    parts[173] = ["3713", 71, parts[173][2], [1, 0, 0, 0, 1, 0, 0, 0, 1]]
    folder = output / "steps"

    def plate(n):
        return folder / f"im-possible-too-step-{n}.png"

    for n, refs in ((60, [172, 174, 173]), (62, [172, 174, 173, 177, 175, 178]), (64, list(range(172, 180)))):
        rows = [parts[i] for i in refs]
        eye, arrows = [-1, -.7, .65], []
        if n == 64:
            rows = [parts[154]] + [[p, c, [at[0]+95, *at[1:]], turn] for p, c, at, turn in rows]
            arrows = [[[25, 200, z], [-48, 200, z]] for z in (60, 140)]
            eye = [1, -.6, 1.4]
        f = folder / f"im-possible-too-step-{n}-second.png"
        sheets.render([[str(f), eye, rows, int(n == 64), True, arrows, False, [], None, 720]],
                      lib.resolve() / "im-possible-too-cad.json")
        sheets.beside(plate(n), [sheets.framed(sheets.read(f)[0])])
        f.unlink()
    sheets.beside(plate(89), [sheets.framed(soles(parts))])


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
