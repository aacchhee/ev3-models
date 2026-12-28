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


# The clips of the battery and its lid spring past their catches in the last two degrees.
CLIPS = 800


def swing(pose):
    """One-degree positions about a fitted part or the hooks of the battery, with the overlap allowed."""
    pivot = pose["at"]
    for angle in np.linspace(0, pose["degrees"], abs(pose["degrees"]) + 1):
        limit = CLIPS if "clips" in pose and abs(angle) < 3 else insert.TOL
        yield angle, assembly.rotation(angle, pose["axis"], pivot), limit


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
            if "pivot" in pose:
                pose = {**pose, "at": placements[pose["pivot"]][-1][:3, 3]}
            # Lower the fitted link back to level, or swing the battery shut.
            # Check each degree against the stationary parts, allowing the
            # contact at the bearing.
            for angle, turn, limit in swing(pose):
                offsets.update(dict.fromkeys(pose.get("parts", step.get("join")), turn))
                tilted = scene(offsets)
                for i in moving:
                    for j in still:
                        if tilted.ov(i, j) - fixed.rest(i, j) > limit:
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


def battery(plan, parts, frames):
    """Take the beam off again and open the AA lid. Only the beam's own pins may rub on the way."""
    pieces = {}
    for key, text in parts.items():
        fields = text.split()
        name, matrix = insert.reference(fields)
        pieces[key] = [key, 1, Path(name).stem, int(fields[1]), matrix]
    frame, = [f for f in frames if f.step["id"] == "battery-beam"]
    (unit, way), = frame.step["spread"]
    # The beam lets go of the pins and pegs that stay, the red feet leave the EV3 and the rail.
    joints = {(16, 9), (16, 19), (16, 20), (17, 7), (18, 77)}
    others = set(frame.assembled) - set(unit)
    brick = pieces[7][-1]
    pose = plan["tilt"]["battery-lid"]
    down = brick[:3, 1]
    if not np.allclose(np.cross(way, down), 0) or np.dot(way, down) <= 0:
        raise ValueError("The beam must leave straight down from the EV3")

    def leave(world, moving, still, name, rub=(), way=way):
        reach = np.linalg.norm(way)
        for a in moving:
            for b in still:
                # 64 LDU³ is eight samples. Pins and hooks that slide in their own holes need more.
                limit = insert.TOL if (a, b) in rub else 64
                extra, *_, at = world.path([a], [b], way / reach, reach=reach, tol=limit)
                if extra > limit:
                    raise ValueError(f"{name}: {a} hits {b} at {at:g} LDU")

    leave(insert.World([tuple(p) for p in pieces.values()]), unit, others, "beam", joints)
    others -= {7, 276}
    for part in ("99143", "95656"):
        # Lid or rechargeable battery in the bay, with the beam gone.
        pieces[276] = [276, 1, part, 71, brick @ assembly.shift(0, 90, 0)]
        world = insert.World([tuple(p) for p in pieces.values()])
        leave(world, [276], others, part)
        # Open about the hooks as drawn, then draw the hooks out, away from their edge and down.
        for angle, turn, limit in swing(pose):
            pieces[276][-1] = turn @ brick @ assembly.shift(0, 90, 0)
            opened = insert.World([tuple(p) for p in pieces.values()])
            for other in others | {7}:
                if opened.ov(276, other) - world.rest(276, other) > (limit if other == 7 else 64):
                    raise ValueError(f"{part}: hits {other} at {angle:g} degrees")
        leave(opened, [276], others | {7}, f"{part} open", {(276, 7)}, np.array([-60., 104., 0.]))
        # The rechargeable battery is narrower and also passes the beam. The lid must need the section.
        if part == "99143" and world.path([276], unit, down, reach=np.linalg.norm(way), tol=64)[0] <= 64:
            raise ValueError("The lid is free with the beam on. Drop the section on changing batteries")
    print("beam 16 with feet 17 and 18, then AA lid or rechargeable battery: free to swing open and out")


if __name__ == "__main__":
    insert.g.setup(ROOT / "ldraw/used-parts.zip")
    plan = step_plan.load(HERE)
    sweep(*plan)
    battery(*plan)
