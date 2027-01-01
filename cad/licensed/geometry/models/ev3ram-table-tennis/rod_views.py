"""Draw the crank and slider pins together with the carriage that supports them."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image

root = Path.cwd()
sys.path[:0] = [str(root/p) for p in ('cad/variants','cad','tools/hole-marks','tools')]
import step_plan, assembly, draw, pull

folder = Path(__file__).resolve().parent
plan, lines, frames = step_plan.load(folder)


def pose(i):
    fields = lines[i].split()
    code, matrix = assembly.reference(fields)
    return code[:-4], int(fields[1]), matrix


for number in (177, 178):
    frame = frames[number - 1]
    stock = [pose(i) for i in frame.before]
    ids, delta = frame.pull[0]
    moving = [pose(i) for i in ids]
    rows = [[p, c, m[:3,3].tolist(), m[:3,:3].ravel().tolist()] for p,c,m in stock+moving]
    offset = np.zeros((len(rows),3))
    offset[len(stock):] = delta
    arrows = pull.pull(assembly.lib, rows, [([len(stock)],delta)])[1]
    path = root / 'robots' / folder.name / 'guide' / f'{number}.webp'
    credits = Image.open(path).getexif()
    (root/'build').mkdir(exist_ok=True)
    plate = draw.step(root/'build'/'rod.png',number,stock,[(*v,np.array(delta)) for v in moving],
                      frame.step['eye'],arrows=arrows,rings=draw.marks(rows,offset), W=1400,H=1080,
                      boxparts=[v[:2] for v in moving])
    plate.save(path,quality=91,exif=credits)
