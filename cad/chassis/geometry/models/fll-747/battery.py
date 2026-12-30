"""Remove just the cable clip and EV3. All motor and gyro plugs stay seated."""
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "vehicles"))
import generate as render
from battery_views import power_panel
from connectors import append_wiring

target = Path(sys.argv[1])
target.mkdir(exist_ok=True, parents=True)
plan, rows, _ = render.step_plan.load(HERE)
parts = {i: render.placement(line) for i, line in rows.items()}
_, colour, brick = parts[54]
parts[54] = "95646c01", colour, brick
for route in plan["routes"].values():
    route["ends"] = [1]
leads = render.cables(plan, plan["cover"], parts)
back = [-.62, -.52, -1]
side = [.96, -.45, .66]


def save(n, image):
    path = target / f"{n}.png"
    render.save(image, path, path.with_suffix(".webp"), plan)
    print(n, flush=True)


def panel(n, fixed, moving, eye, arrows=(), rings=()):
    image = render.draw.step(target / f"{n}.png", None, fixed, moving, eye,
                             arrows=arrows, rings=rings, boxparts=[], W=1550, H=1220)
    page = render.trim(image)
    if n in (3, 6):
        underside = render.draw.step(target / f"{n}.png", None, fixed, moving, [-.46, 1.3, .47],
                                      arrows=arrows, rings=rings, boxparts=[], W=1450, H=1170)
        page = render.beside(page, render.trim(underside))
    return page


def unit(first, last, ids, vector, eye, other=(), with_leads=False):
    keys = [i for i in parts if i not in ids and i not in other]
    fixed = [parts[i] for i in keys]
    moving = [(*parts[i], vector) for i in ids]
    items = render.unpack([parts[i] for i in keys + ids])
    moves = [(list(range(len(keys), len(items))), vector)]
    lib = render.assembly.lib
    _, arrows = render.pull.pull(lib, items, moves, keys + ids)
    offsets = np.zeros((len(items), 3))
    offsets[len(keys):] = vector
    rings = render.socket_marks.marks(lib, items, offsets, render.pull.joints(lib, items))
    if with_leads:
        fixed += leads
    save(first, panel(first, fixed, moving, eye, [(b, a) for a, b in arrows], rings))
    save(last, panel(last, fixed, moving, eye, arrows, rings))


unit(1, 8, [57], [80, 0, 0], side, with_leads=True)
for n in (2, 7):
    shown = [parts[i] for i in parts if i != 57]
    plugs = [(*wire, np.zeros(3)) for wire in leads]
    view = render.beside(panel(n, shown, plugs, side), panel(n, shown, plugs, back))
    save(n, append_wiring(view, plan, parts, plan["cover"]["routes"], [], unplug=n == 2))
unit(3, 6, [54, 55, 56], [0, -135, 0], [.9, -.44, 1], [57])
for n in (4, 5):
    save(n, render.beside(*(power_panel(target / f"{n}.png", np.eye(4), aa=aa, opening=n == 4)
                              for aa in (False, True))))
