"""Draw both sensor routes before the motor lead with the installed coordinates."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[5]
sys.path[:0] = [str(root / p) for p in ('cad/variants', 'cad', 'tools/hole-marks', 'tools')]
import assembly
import draw
import keyed_leads
import step_plan

folder = Path(__file__).resolve().parent
out = root / 'robots' / folder.name / 'guide'
plan, rows, frames = step_plan.load(folder)
parts = {}
for i, line in rows.items():
    design, pose = assembly.reference(line.split())
    parts[i] = (design[:-4], int(line.split()[1]), pose)

for num in (270, 271, 275):
    spec = frames[num-1].step
    active = spec['routes'][-1]
    items = [(*part, False) for part in parts.values()]
    for key in spec['routes']:
        route = plan['routes'][key]
        shape = keyed_leads.solid(draw, 'lead-'+key, *keyed_leads.lead(route, parts))
        items.append((shape, route['colour'], np.eye(4), key == active))
    picture = draw.straight(items, spec['eye'], 1260, 1020)
    ink = '#'+draw.PAL[route['colour']]
    label = ImageDraw.Draw(picture)
    label.text((32, 18), str(num), fill=draw.DARK, font=draw.F(76))
    label.rounded_rectangle((35,129,324,214),13,fill=ink)
    label.text((180,169),f"{active}   {route['cm']} cm",font=draw.F(44),fill='white',anchor='mm')
    angles = keyed_leads.ends(route, parts)
    for suffix, image in [('', picture)] + [
        (suffix, draw.step(root/'build'/'socket.png', num, [parts[part]],
                           [('933c01',route['colour'],loc,loc[:3,2]*88)],
                           (loc[:3,2]+loc[:3,1]*.6+loc[:3,0]*.6).tolist(),
                           arrows=[(loc[:3,3]+loc[:3,2]*80,loc[:3,3]+loc[:3,2]*16)],
                           W=1020,H=810,boxparts=[]))
        for suffix, part, loc in zip(('-d','-d2'), (route['from'],route['to'][0]), angles)
    ]:
        meta = Image.open(out / '270.webp').getexif()
        image.save(out / f'{num}{suffix}.webp', quality=92, exif=meta)
    print(num, active, 'drawn', flush=True)
