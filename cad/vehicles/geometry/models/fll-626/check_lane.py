"""Run offline with Brick Studio and its pinned ev3-libs on PYTHONPATH."""
from pathlib import Path
from studio.api import lesson, compiled

unit = lesson(dict(source=(Path(__file__).resolve().parents[5] / "robots" / "relay-rover" / "relay.py").read_text()))
_, image, ports = compiled(unit)
print("Compiled bytes", len(image))
lane = [[0, 250], [.60, 240], [.72, 225], [.84, 210], [.96, 195], [1.08, 178]]
tap = [[0, 1], [.20, 0]]


def trial(echo, success=False, floor=None, touch=None):
    inputs = {"touch1": tap if touch is None else touch,
              "reflection3": floor or [[0, 25], [.60, 65], [.72, 45]],
              "distance4": echo}
    result = unit.simulate(inputs, 15)
    assert result["complete"]
    events = result["events"]
    assert any(e[1:3] == ["write", "Pass baton"] for e in events) == success
    moves = [e for e in events if e[1] == "move"]
    if success:
        assert len(moves) == 5 and moves[0][3] == [8.4, 14] and moves[1][3] == [14, 8.4]
        assert max(e[0] for e in events if e[1] == "stop") < next(
            e[0] for e in events if e[1:3] == ["write", "Lift flag"])
    return moves


for rise in (45, 55, 60, 65, 75):
    for t in (1.4, 1.6, 2.8, 3.5):
        trial(lane + [[t, 178 + rise]], True)
for start in (0, 18, 210, 391, 2550):
    assert not trial([[0, start]])
for t in (.6, .72, .84, .96, 1.08, 1.20, 1.32, 1.45, 1.7):
    trial([p for p in lane if p[0] < t] + [[t, 2550]])
for echo in (lane, [[0, 250]], lane + [[1.6, 222]], lane + [[1.6, 254]],
             lane + [[1.60, 238], [1.80, 178]], lane + [[1.6, 130]]):
    trial(echo)
assert not trial(lane, touch=[[0, 0]])
assert not trial(lane, touch=[[0, 1]])
assert len(trial(lane + [[1.6, 238]], floor=[[0, 7]])) == 3
print("20 acknowledgments and 23 rejected cases")


def drive(volts, grip, weight, mismatch, heading, offset, proportional):
    """Roll on a straight edge. Millimetres, clockwise radians and a 0.12 s pulse."""
    import math
    x, y = offset - 66 * math.sin(heading), 0
    shots = 0
    lost = 0
    while shots <= 30:
        sensor = x + 66 * math.sin(heading)
        light = round(max(9, min(81, 45 - sensor * 8)))
        lost = lost + 1 if light < 22 or light > 68 else 0
        if lost >= 4:
            return None
        distance = 250 - y + 76 * (1 - math.cos(heading))
        if 120 <= distance <= 180:
            # Both emitters and the beam axis should point into the face.
            footprint = abs(x + (76 + distance + 60) * math.tan(heading)) + 16
            return shots, distance, footprint
        if proportional:
            turn = max(-55, min(55, 2 * (45 - light)))
        else:
            turn = 40 if light < 35 else -40 if light > 55 else 0
        speed = 14 * .01 * 170 * math.pi * 56 / 60
        travel = speed * .12 * min(volts / 7.4, 1.15) * grip * weight
        left = travel * (1 - max(0, turn) / 100) * (1 + mismatch)
        right = travel * (1 + min(0, turn) / 100) * (1 - mismatch)
        angle = (left - right) / 168
        y += .5 * (left + right) * math.cos(heading + angle / 2)
        x += .5 * (left + right) * math.sin(heading + angle / 2)
        heading += angle
        shots += 1
    return None


from itertools import product

cases = product((6.4, 7.4, 9.2), (.75, 1), (.68, 1), (-.04, 0, .04),
                (-.0175, 0, .0175), (-1.5, 0, 1.5), (False, True))
runs = [drive(*values) for values in cases]
print(len(runs), "courses", runs.count(None), "lost")
for label, metrics in zip(["pulses", "gap", "lateral reach"], zip(*(r for r in runs if r))):
    print(label, min(metrics), max(metrics))
assert all(r and r[2] <= 80 for r in runs)
