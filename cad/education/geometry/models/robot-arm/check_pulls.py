"""Check the indicated approach of each unit, including temporary assembly poses."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT / "tools/routine-check"), str(ROOT / "cad/variants"), str(ROOT / "cad")]
import assembly
import insert
import step_plan


def sweep(plan, parts, frames):
    placements = {}
    for key, text in parts.items():
        fields = text.split()
        name, matrix = insert.reference(fields)
        placements[key] = (key, 1, Path(name).stem, int(fields[1]), matrix)

    def scene(offsets):
        return insert.World([(k, step, part, colour, offsets[k] @ mat if k in offsets else mat)
                             for k, step, part, colour, mat in placements.values()])

    fixed = scene({})
    count = 0
    for number, frame in enumerate(frames, 1):
        step = frame.step
        name = step["id"]
        offsets = {}
        for keys, vector in step.get("spread", []):
            offsets.update(dict.fromkeys(keys, assembly.shift(*vector)))
        groups = defaultdict(set)
        for keys, shift in frame.pull:
            groups[tuple(shift)].update(keys)
        moving = set().union(*groups.values())
        still = set(frame.assembled) - moving
        groups[(0, 0, 0)] = still
        if name in plan.get("tilt", {}):
            pose = plan["tilt"][name]
            pivot = placements[pose["pivot"]][-1][:3, 3]
            # Lower the fitted link back to level. Check each degree against
            # the stationary parts, allowing the contact at the bearing.
            for angle in np.linspace(0, pose["degrees"], abs(pose["degrees"]) + 1):
                turn = assembly.rotation(angle, pose["axis"], pivot)
                offsets.update(dict.fromkeys(step["join"], turn))
                tilted = scene(offsets)
                for i in moving:
                    for j in still:
                        if tilted.ov(i, j) - fixed.rest(i, j) > insert.TOL:
                            raise ValueError(f"{number} {name}: {i} hits {j} at {angle} degrees")
        world = scene(offsets) if offsets else fixed
        for (u, a), (v, b) in combinations(groups.items(), 2):
            if not a or not b:
                continue
            delta = np.subtract(u, v)
            span = np.linalg.norm(delta)
            volume, first, other, travel = world.path(a, b, delta / span, reach=span)
            if volume > insert.TOL:
                raise ValueError(f"{number} {name}: {first} hits {other} at {travel:g} LDU")
            count += 1
    print(f"{len(frames)} frames, {count} relative approaches, no excess sampled overlap")


if __name__ == "__main__":
    insert.g.setup(ROOT / "ldraw/used-parts.zip")
    sweep(*step_plan.load(HERE))
