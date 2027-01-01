"""Offline Studio trace and short-pulse yaw model. Angle increases clockwise."""
from itertools import product
from math import degrees, radians, sin
from pathlib import Path

from studio.api import compiled, lesson

ROOT = Path(__file__).resolve().parents[5]
source = (ROOT / 'robots/paddle-skiff/heading.py').read_text()
project = lesson(dict(source=source))
_, image, ports = compiled(project)


def run(trace):
    result = project.simulate({'angle2': trace}, 20)
    if not (result['complete']):
        raise AssertionError("result['complete']")
    return result['events']


def outputs(events):
    return [e[3] for e in events if e[1] == "move"]


def success(events):
    return any(e[1:3] == ["write", "Back at zero"] for e in events)


for yaw in (5, -5):
    steps = run([[0, 0], [6.01, yaw], [6.4, 0], [6.8, 6], [7.1, 12], [7.6, 6], [7.9, 0]])
    if not (success(steps)):
        raise AssertionError('success(steps)')
    if not (outputs(steps)[0] == ([7, -7] if yaw > 0 else [-7, 7])):
        raise AssertionError('outputs(steps)[0] == ([7, -7] if yaw > 0 else [-7, 7])')
for fault in ([[0, 0]], [[0, 0], [1.2, 3]], [[0, 0], [6.01, 40]], [[0, 0], [6.01, -6]]):
    events = run(fault)
    if not (not success(events) and len(outputs(events)) <= 7):
        raise AssertionError('not success(events) and len(outputs(events)) <= 7')
for drift in (-3, -1, 1, 3):
    rising = [[n/10, round(drift*n/10)] for n in range(61)]
    for trace in (rising, [[0, 0], [2.8, drift*3], [4.1, 0]]):
        steps = run(trace)
        if success(steps) or outputs(steps):
            raise RuntimeError(("drifting start", drift, steps))
for fault in ([[0, 0]], [[0, 0]] + [[6.37+i*.2, (i+1)%2] for i in range(23)],
              [[0, 0]] + [[6.45+i*.2, -5*(i+1)] for i in range(8)]):
    events = run(fault)
    if not (not success(events) and len(outputs(events)) <= 3):
        raise AssertionError('not success(events) and len(outputs(events)) <= 3')
print("Eight drifting starts and three stuck or wrong-way turns stopped.")
print(len(image), "bytes. Both disturbances corrected. Four faults stopped.")


def course(voltage, friction, load, offset, backlash, drift, lever, pitch, late=0):
    # The rounded end rolls at a 48 mm arm radius plus a 4 mm end radius.
    # Gear and beam are on the same shaft. The first pulse after reversal takes up play.
    gain = voltage / 7.4 * friction * load
    yaw = offset
    target = hits = stage = travel = peak = old = stuck = direction = extra = 0
    best, stale, anchor = 99, 0, 0
    speed = 170 * 6
    for index in range(34):
        observed = round(yaw + drift * index / 24)
        error = observed - target
        stuck = stuck + 1 if abs(error) > 2 and observed == old else 0
        if stuck and extra < .2:
            extra += .04
        old = observed
        if abs(error) <= 2 or abs(error) <= best - 2:
            best, stale, anchor = abs(error), 0, round(travel)
        else:
            stale += 1
        if abs(observed) > 32 or stale >= 6 or abs(error) > best + 3 or abs(round(travel) - anchor) >= 16:
            return False, index, peak, yaw
        if abs(error) <= 2:
            hits += 1
            best = 99
            if hits == 3:
                stage += 1
                if stage == 3:
                    return True, index + 1, peak, yaw
                target = 12 if stage == 1 else 0
                hits = 0
                old = 99
                best = 99
            continue
        hits = 0
        sign = -1 if error > 0 else 1
        time, power = (.08, .10) if abs(error) > 5 else (.05, .07)
        pulse = max(0, time + extra - late) * power
        slack = backlash if sign != direction else 0
        rotation = sign * max(0, speed * pulse * gain - slack)
        before = radians(travel + pitch)
        travel += rotation / friction
        peak = max(peak, abs(travel))
        after = radians(travel + pitch)
        run_mm = 48 * (sin(after) - sin(before)) + 4 * (after - before)
        yaw += degrees(friction * run_mm / lever)
        direction = sign
    return False, 34, peak, yaw


if __name__ == "__main__":
    args = product((6.4, 7.4, 9.2), (.75, .90, 1), (.68, .85, 1),
                   (-5, 0, 5), (0, 1.5), (-1, 0, 1), (56, 60, 64), (-5, 0, 5),
                   (0, .04, .1))
    runs = [course(*v) for v in args]
    print(len(runs), sum(not v[0] for v in runs), max(v[1] for v in runs),
          max(v[2] for v in runs), max(abs(v[3]) for v in runs if v[0]))
    if not all(passed and peak < 32 and abs(end) < 3.6
               for passed, _, peak, end in runs):
        raise RuntimeError("Outside the assumed short-turn envelope")
