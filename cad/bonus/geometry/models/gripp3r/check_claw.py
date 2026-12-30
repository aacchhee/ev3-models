"""Turn the claw motor from fully open to fully closed and look for parts in the way.

The tan bevel gear on the motor drives three pairs of 12 and 20 teeth. A knob wheel on each
end of the last axle turns one jaw. Angles are in degrees, lengths in LDU (0.4 mm).
"""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE.parents[1]), str(ROOT/"cad"), str(HERE.parent/"ev3rstorm")]
from check_launcher import crossings, turn
from connections import Library, placed, reference
import step_plan

RATIO = 12/20
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
# Axis, turn for each degree of the motor and start angle. The drawings show the first
# crosses upright. The start angles bring their teeth into mesh.
SHAFTS = {
    (13, 14, 15): (Z, 1, -5/9),
    (16, 17, 18, 23): (X, -RATIO, 28/3),
    (19, 20, 21, 22): (X, RATIO**2, 3.4),
    (24, 25, 26, 27, 42, 44): (X, -RATIO**3, 0),
}
# Each jaw with its axle, the knob wheel that drives it, its own knob wheel and its direction.
JAWS = {(*range(73, 84), 96): (83, 44, 82, -1), tuple(range(84, 96)): (94, 42, 93, 1)}
# Driver, driven gear and the room between their teeth. The drawn teeth fit without any
# play, so two pairs move 0.2 mm apart. The bevel gears need no room.
MESHES = {(15, 23): 0, (18, 21): .5, (20, 25): .5}
TEETH = 12
# Knob wheels at right angles turn a little unevenly, so a jaw may lag by up to 2 degrees.
# The drawn knobs overlap by up to 0.7 mm in each direction.
LAG = (0, .5, -.5, 1, -1, 1.5, -1.5, 2, -2)
KNOB = 1.75
# Axles in their own holes.
JOINTS = {(13, 5), (13, 10), (24, 41), (24, 43), (81, 43), (83, 43), (92, 41), (94, 41),
          *((axle, frame) for axle in (16, 19, 24) for frame in (3, 28))}
OPEN = {(73, 53), (75, 53), (84, 52), (86, 52)}  # jaws against the red blocks behind them
CLOSED = {(77, 88)}  # the two rollers touch


def rows():
    """Part name and placement by stable ID."""
    return {i: reference(line.split()) for i, line in step_plan.part_rows((HERE/"model.ldr").read_text().splitlines())}


def box(mesh):
    return mesh.min(axis=(0, 1)), mesh.max(axis=(0, 1))


class Claw:
    def __init__(self, library, parts=None):
        parts = parts or rows()
        self.mesh = {i: placed(library.triangles(name), at) for i, (name, at) in parts.items()}
        self.at = {i: at[:3, 3] for i, (_, at) in parts.items()}
        self.box = {i: box(m) for i, m in self.mesh.items()}
        self.group = {i: g for g in (*SHAFTS, *JAWS) for i in g}
        self.fixed = [i for i in parts if i not in self.group]

    def turned(self, i, angle, axis, centre):
        return (self.mesh[i]-self.at[centre])@turn(angle, axis).T + self.at[centre]

    def shaft(self, i, motor, lead=0):
        axis, ratio, start = SHAFTS[self.group[i]]
        return self.turned(i, start+ratio*motor+lead, axis, self.group[i][0])

    def lag(self, group, motor, now):
        """The smallest lag that leaves the knob wheel of a jaw free, or None."""
        pivot, driver, wheel, side = JAWS[group]
        room = (-side*KNOB, -KNOB, 0)
        return next((lag for lag in LAG if not len(crossings(
            self.turned(wheel, side*(lag-RATIO**3*motor), Y, pivot)+room, now[driver]))), None)

    def clashes(self, motor):
        now, found, skip = {i: self.shaft(i, motor) for g in SHAFTS for i in g}, set(), set(JOINTS)
        for group, (pivot, driver, wheel, side) in JAWS.items():
            lag = self.lag(group, motor, now)
            if lag is None:
                found.add((driver, wheel))
            skip.add((driver, wheel))
            now.update({i: self.turned(i, side*((lag or 0)-RATIO**3*motor), Y, pivot) for i in group})
        boxes = {**self.box, **{i: box(m) for i, m in now.items()}}
        moving = list(now)
        pairs = [(i, j) for i in moving for j in self.fixed]
        pairs += [(i, j) for k, i in enumerate(moving) for j in moving[k+1:] if self.group[i] != self.group[j]]
        for i, j in pairs:
            if (i, j) in skip or (boxes[i][0] > boxes[j][1]).any() or (boxes[j][0] > boxes[i][1]).any():
                continue
            pair = (i, j) if (i, j) in MESHES else (j, i)
            room = (0, 0, MESHES.get(pair, 0)*(1 if pair == (i, j) else -1))
            if len(crossings(now[i]-room, now.get(j, self.mesh[j]))):
                found.add(pair if pair in MESHES else (i, j))
        return found

    def travel(self, step=3):
        """Motor angles with the claw fully open and fully closed, and every clash on the way."""
        ends, clash = [], {}
        for way, stops in ((step, OPEN), (-step, CLOSED)):
            for motor in range(0, 360*way, way):
                found = self.clashes(motor)
                for pair in found-stops:
                    clash.setdefault(pair, set()).add(motor)
                if found & stops:
                    break
            else:
                raise ValueError("The claw turns without a stop")
            ends.append(motor)
        return ends, clash

    def play(self, pair, motor=0, step=.25):
        """How far the driver turns between the teeth of the other gear, held still. None if it does not fit."""
        (driver, driven), room = pair, (0, 0, MESHES[pair])
        still, half = self.shaft(driven, motor), round(180/TEETH/step)
        free = [k*step for k in range(-half, half)
                if not len(crossings(self.shaft(driver, motor, k*step)-room, still))]
        return max(free)-min(free) if free else None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--step", type=int, default=3, help="degrees between two positions of the motor")
    args = parser.parse_args()
    claw = Claw(Library(ROOT/"ldraw/used-parts.zip"))
    (wide, shut), clash = claw.travel(args.step)
    if clash:
        raise SystemExit("Parts in the way at these motor angles: " + str({k: sorted(v) for k, v in clash.items()}))
    play = {pair: [claw.play(pair, motor) for motor in range(shut, wide, 15)] for pair in MESHES}
    if not all(p is not None and p < 90/TEETH for found in play.values() for p in found):
        raise SystemExit(f"These gears do not mesh: {play}")
    count = len(range(shut, wide, args.step)) - 1
    print(f"Clear in {count} positions between the stops. The motor turns {wide-shut} degrees from open to closed, each jaw {(wide-shut)*RATIO**3:.0f}.")
    print("Play at the teeth: " + ", ".join(f"{a} and {b} at most {max(p):.1f} degrees" for (a, b), p in play.items()))
