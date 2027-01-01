"""Run offline with Brick Studio and its pinned ev3-libs on PYTHONPATH."""
from pathlib import Path
from studio.api import lesson, compiled

unit = lesson(dict(source=(Path(__file__).resolve().parents[5] / "robots" / "relay-rover" / "relay.py").read_text()))
_, image, ports = compiled(unit)
print("Compiled bytes", len(image))
lane = [[0, 250], [.67, 240], [.87, 225], [1.07, 210], [1.27, 195], [1.47, 178]]
tap = [[0, 1], [.20, 0]]


def trial(echo, success=False, floor=None, touch=None):
    inputs = {"touch1": tap if touch is None else touch,
              "reflection3": floor or [[0, 25], [.67, 65], [.87, 45]],
              "distance4": echo}
    result = unit.simulate(inputs, 15)
    if not (result["complete"]):
        raise AssertionError('result["complete"]')
    events = result["events"]
    if not (any(e[1:3] == ["write", "Pass baton"] for e in events) == success):
        raise AssertionError('any(e[1:3] == ["write", "Pass baton"] for e in events) == success')
    moves = [e for e in events if e[1] == "move"]
    if success:
        if not (len(moves) == 5 and moves[0][3] == [8.4, 14] and moves[1][3] == [14, 8.4]):
            raise AssertionError('len(moves) == 5 and moves[0][3] == [8.4, 14] and moves[1][3] == [14, 8.4]')
        if not (max(e[0] for e in events if e[1] == "stop") < next(
            e[0] for e in events if e[1:3] == ["write", "Lift flag"])):
            raise AssertionError('max(e[0] for e in events if e[1] == "stop") < next(')
    return moves


for rise in (45, 55, 60, 65, 75):
    for t in (1.7, 2, 2.8, 3.5):
        trial(lane + [[t, 178 + rise]], True)
for start in (0, 18, 210, 391, 2550):
    if not (not trial([[0, start]])):
        raise AssertionError('not trial([[0, start]])')
for t in (.6, .72, .84, .96, 1.08, 1.20, 1.32, 1.45, 1.7):
    trial([p for p in lane if p[0] < t] + [[t, 2550]])
for echo in (lane, [[0, 250]], lane + [[2.0, 222]], lane + [[2.0, 254]],
             lane + [[2.0, 238], [2.20, 178]], lane + [[2.0, 130]]):
    trial(echo)
if not (not trial(lane, touch=[[0, 0]])):
    raise AssertionError('not trial(lane, touch=[[0, 0]])')
if not (not trial(lane, touch=[[0, 1]])):
    raise AssertionError('not trial(lane, touch=[[0, 1]])')
if not (len(trial(lane + [[2.0, 238]], floor=[[0, 7]])) == 3):
    raise AssertionError('len(trial(lane + [[2.0, 238]], floor=[[0, 7]])) == 3')
for edge in (5, 21, 69, 83):
    for loss in (1.07, 1.27, 1.47, 1.60):
        trial(lane + [[2.0, 238]], floor=[[0, 45], [loss, edge]])
if not (len(trial([[0, 250]])) == 4):
    raise AssertionError('len(trial([[0, 250]])) == 4')
if not (len(trial(lane[:4]+[[1.27, 192]])) == 8):
    raise AssertionError('len(trial(lane[:4]+[[1.27, 192]])) == 8')
print("61 trials: 20 acknowledgments, 16 lost edges and 25 other rejections")


def drive(volts, grip, weight, mismatch, heading, offset, proportional, delay):
    """Roll on a straight edge. Millimetres, clockwise radians and a 0.20 s pulse."""
    import math
    x, y = offset - 66 * math.sin(heading), 0
    shots = 0
    lost = 0
    mark, slow = 250, 0
    while shots <= 30:
        sensor = x + 66 * math.sin(heading)
        light = round(max(9, min(81, 45 - sensor * 8)))
        lost = lost + 1 if light < 22 or light > 68 else 0
        if lost >= 4:
            return None
        distance = 250 - y + 76 * (1 - math.cos(heading))
        if round(distance) <= mark - 5:
            mark, slow = round(distance), 0
        if slow >= 4:
            return None
        slow += 1
        if 120 <= distance <= 180:
            if light < 22 or light > 68:
                return None
            # Both emitters and the beam axis should point into the face.
            footprint = abs(x + (76 + distance + 60) * math.tan(heading)) + 16
            return shots, distance, footprint
        if proportional:
            turn = max(-55, min(55, 2 * (45 - light)))
        else:
            turn = 40 if light < 35 else -40 if light > 55 else 0
        speed = 14 * .01 * 170 * math.pi * 56 / 60
        travel = speed * (.20 - delay) * min(volts / 7.4, 1.15) * grip * weight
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
                (-.0175, 0, .0175), (-1.5, 0, 1.5), (False, True), (0, .05, .10))
runs = [drive(*values) for values in cases]
print(len(runs), "courses", runs.count(None), "lost")
for label, metrics in zip(["pulses", "gap", "lateral reach"], zip(*(r for r in runs if r))):
    print(label, min(metrics), max(metrics))
if not (all(r and r[2] <= 80 for r in runs)):
    raise AssertionError('all(r and r[2] <= 80 for r in runs)')
