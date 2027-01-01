"""Draw the two lower axles from the open rear of the tower."""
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



for number in (253,254,328,329):
    frame = frames[number-1]
    ids, delta = frame.pull[0]
    stock = [pose(i) for i in frame.step['draw'] if i not in ids]
    moving = [pose(i) for i in ids]
    rows = [[p, c, m[:3,3].tolist(), m[:3,:3].ravel().tolist()] for p,c,m in stock+moving]
    offset = np.zeros((len(rows),3))
    offset[len(stock):] = delta
    if number<300:
        from collections import namedtuple
        rail=pose(245 if number==253 else 302)[2]
        rim=namedtuple('Rim','arm radius')(None, 8)
        holes=[((rail @ [0,9,x,1])[:3], rail[:3,1],rim) for x in (0,40)]
        shift=delta/np.linalg.norm(delta)
        arrows=[(q+shift*43,q+shift*12) for q,_,_ in holes]
    else:
        # Show the open entry. The next socket lies inside this one.
        entry=286 if number==328 else 275
        holes=[h for h in draw.marks(rows,offset)
               if frame.step['draw'][h[2].row]==entry]
        arrows=pull.pull(assembly.lib, rows, [([len(stock)],delta)])[1]
    (root/'build').mkdir(exist_ok=True)
    for eye, suffix in ([('eye',''), ('second','-d')] if number>300 else [('eye','')]):
        path = root/'robots'/folder.name/'guide'/f'{number}{suffix}.webp'
        credits = Image.open(path).getexif()
        if suffix:
            group = (289,286,287,285,288,265) if number==328 else (277,275,276,274,278,298)
            stock=[pose(i) for i in group]
        plate = draw.step(root/'build'/'tower.png',number,stock,
                          [(*v,np.array(delta)) for v in moving],
                          frame.step[eye],arrows=arrows,rings=holes,
                          W=1250,H=925,boxparts=[v[:2] for v in moving] if not suffix else [])
        plate.save(path,quality=93,exif=credits)
