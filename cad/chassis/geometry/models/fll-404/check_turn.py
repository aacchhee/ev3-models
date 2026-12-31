"""Offline motor traces and ground-plane limits. Millimetres, degrees and seconds."""
from itertools import product
from math import degrees, radians, tan

from ev3libs.testing import simulate
from examples.catalog import DEMOS
from examples.encoder_samples import encoder_counts

NAME = "through-shaft"
DRIVE = -13
MM_PER_TURN = 175.929  # 56 mm diameter
WHEELBASE = 168.0
MODEL = DEMOS[NAME].lesson()


def feedback(steer, rate):
    t, a, b = 140, 0, .14 * rate
    rows = [(t, "A", 0), (t, "B", round(b))]
    sections = []
    for tick in range(32):
        target = 8 if tick < 11 else -8 if 16 <= tick < 27 else 0
        d = target - round(a)
        sign = 1 if d > 1 else -1 if d < -1 else 0
        duration = 60 if sign else 460
        t += duration
        before = a
        a += sign * steer
        travel = rate * duration / 1000
        rows += [(t, "A", round(a)-round(before)), (t, "B", round(b+travel)-round(b))]
        b += travel
        sections.append((target, sign, (a + before) / 2, travel))
    # Supply each 20 ms sample to the firmware stall detector, including reverse.
    rows = [r for r in rows if r[1] == "A"]
    for j in range(20, t+401, 20):
        sign = -1 if j > t else 1
        rows.append((j, "B", sign * (round(j*rate/1000) - round((j-20)*rate/1000))))
    return sorted(rows), sections


def run(rows):
    return simulate(MODEL, counts=encoder_counts(rows), motor_types={0: 8, 1: 7})[0]


def test():
    cases = 0
    min_yaw, max_yaw, min_run, max_run = 1000, 0, 1000, 0
    for increment, voltage, drag in product((1.65, 1.9, 2.25, 2.5, 2.7, 2.9), (6.4, 7.8, 9.2), (.75, 1)):
        rate = 170 * 6 * DRIVE / 100 * min(1, voltage / 7.8) * drag
        samples, curve = feedback(increment, rate)
        events = run(samples)
        moves = [e for e in events if e[0] == "time"]
        assert moves[-1][2:4] == (2, -DRIVE), (increment, voltage, drag)
        expect = [(2, DRIVE, 140)]
        for target, sign, _, _ in curve:
            expect.append((2, DRIVE, 60 if sign else 460))
            if sign:
                expect.append((1, sign * 3, 60))
        expect.append((2, -DRIVE, 400))
        assert [(e[2], e[3], e[5]) for e in moves] == expect
        assert all(e[7] == 1 for e in moves)
        for slip, play, bias, gain in product((0, .25), (0, 1.5), (-.4, 0, .4), (.65, 1)):
            bends = {8: 0., -8: 0.}
            travel = {8: 0., -8: 0.}
            length = .14 * abs(rate) * MM_PER_TURN / 360 * (1-slip)
            for target, sign, angle, step in curve:
                dx = abs(step) / 360 * MM_PER_TURN * (1-slip)
                length += dx
                if target:
                    effective = max(0, abs(angle) - play) * (1 if angle >= 0 else -1)
                    bends[target] += degrees(dx * tan(radians(effective)) / WHEELBASE) * gain + dx*bias/100
                    travel[target] += dx
            for side, angle in bends.items():
                assert angle * side > 0
                assert abs(angle) > 2 * abs(bias) * travel[side] / 100
                min_yaw, max_yaw = min(min_yaw, abs(angle)), max(max_yaw, abs(angle))
            min_run, max_run = min(min_run, length), max(max_run, length)
            cases += 1

    # Sudden loss, excessive shaft changes, stalled steering, reversed A and absent propulsion.
    nominal, _ = feedback(2.7, DRIVE * 9)
    for failure in ([(0, "A", 0), (0, "B", 0)], [(0, "A", 0)] + [r for r in nominal if r[1] == "B"],
                    [r for r in nominal if r[0] < 400], nominal + [(400, "A", 15)], nominal + [(400, "B", 120)], nominal + [(400, "B", -120)],
                    [(t, p, -v if p == "A" else v) for t, p, v in nominal]):
        events = run(failure)
        assert ("show", "Check axles", 0) in events or any(e[0] == "stop" for e in events)
        assert not any(e[0] == "time" and e[2:4] == (2, -DRIVE) for e in events)
    print(cases, "two-bend runs and seven faults. Bend angles", round(min_yaw, 2), round(max_yaw, 2),
          "degrees. Travel before reversing", round(min_run), round(max_run), "mm")


if __name__ == "__main__":
    test()
