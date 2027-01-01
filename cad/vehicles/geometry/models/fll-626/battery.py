"""Draw the unobstructed battery opening, both lid choices and the finished caster."""
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
import generate as render
from battery_views import power_panel

plan, rows, _ = render.step_plan.load(HERE)
parts = {i: render.placement(line) for i, line in rows.items()}
_, colour, brick = parts[1]
parts[1] = "95646c01", colour, brick
target = Path(sys.argv[1])
target.mkdir(exist_ok=True, parents=True)
route_parts = render.cables(plan, plan["cover"], parts)
for n, opening in [(1, True), (2, False)]:
    path = target / f"{n}.png"
    # Turn the entire rover and both service panels into the same side view.
    turn = np.diag([-1, 1, -1, 1])
    whole = [(name, c, turn @ pose, np.zeros(3)) for name, c, pose in [*parts.values(), *route_parts]]
    underside = render.draw.step(path, None, [], whole, [-.55, 1, -.48], boxparts=[], W=1500, H=985)
    # The AA lid can only tip a little beside the caster cradle.
    choices = render.beside(*(power_panel(path, turn @ brick, aa=aa, opening=opening, angle=8 if aa else 38)
                              for aa in (False, True)))
    page = render.stack(render.trim(underside), choices)
    render.save(page, path, path.with_suffix(".webp"), plan)
