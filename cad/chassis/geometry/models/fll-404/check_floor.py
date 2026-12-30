"""Compile the classroom file offline and play its decisions against a simple floor model."""
import ast
from itertools import product
from math import degrees, pi, radians, tan
from pathlib import Path

from studio.api import compiled, lesson

SOURCE = (Path(__file__).resolve().parents[5] / "robots/through-shaft/bends.py").read_text()
program = lesson(dict(source=SOURCE))
_, image, ports = compiled(program)
simulation = program.simulate({}, 20)
assert simulation["complete"]
events = simulation["events"]
assert events[-1][2] == "Two bends"
assert events[1][1:5] == ["move", "B", [-13], None]
assert events[2][0] - events[1][0] > .17
assert not any(e[1:3] == ["stop", "B"] for e in events[2:-5])

# Simulate the same function body with a test double. Skip imports and Studio decoration.
body = ast.parse(SOURCE)
body.body = [n for n in body.body if isinstance(n, ast.FunctionDef)]
body.body[0].decorator_list = []
sandbox = {"ClassroomRobot": object}
exec(compile(body, "bends.py", "exec"), sandbox)


class Car:
    def __init__(self, steer=2.7, rate=133, slip=.15, play=1, gain=.75, drift=.3, fault=None):
        self.a = self.b = self.v = self.elapsed = 0
        self.increment, self.rate = steer, rate
        self.slip, self.play, self.gain, self.drift = slip, play, gain, drift
        self.fault, self.reverse = fault, False
        self.bends, self.length = [0., 0.], [0., 0.]
        self.readings, self.path = 0, 0

    def write(self, message, line):
        assert not self.v
        self.message = message
        self.display = 0

    def reset_degrees(self, port):
        assert not self.v

    def motor_brake(self, port, mode):
        assert port == "A" and mode == "hold"

    def motor_start_at(self, port, speed):
        assert port == "B" and speed == -13
        self.v = -self.rate

    def degrees(self, port):
        if port == "A":
            return round(self.a)
        self.readings += 1
        if self.fault == "leap" and self.readings == 5:
            return -180
        return round(self.b)

    def wait(self, duration):
        if not self.v:
            self.display += duration
            return
        self.elapsed += duration
        if self.fault == "jam" or (self.fault == "late" and self.readings > 25):
            return
        db = self.v * duration
        self.b += -db if self.fault == "wrong" else db
        dx = -db * 56 * pi / 360 * (1-self.slip)
        self.path += dx
        if self.readings in range(1, 22) or self.readings in range(33, 54):
            side = int(self.readings > 32)
            angle = max(0, abs(self.a) - self.play) * (1 if self.a > 0 else -1)
            self.bends[side] += self.gain * degrees(dx * tan(radians(angle)) / 168) + dx*self.drift/100
            self.length[side] += dx

    def motor_at(self, port, amount, unit, speed):
        if port == "B":
            assert not self.v and abs(self.a) < 1.51 and speed == 13
            self.reverse = True
            return
        assert self.v < 0 and self.b <= -2 and amount == .06 and abs(speed) == 3
        da = self.increment * speed / 3
        if self.fault == "stuck":
            da = 0
        if self.fault == "overshoot":
            da = 14
        if self.fault == "backwards":
            da = -da
        self.a += da / 2
        self.wait(amount)
        self.a += da / 2

    def motor_stop(self, port):
        if port == "B":
            self.v = 0


angles = []
paths = []
for settings in product((1.5, 1.95, 2.3, 2.7, 2.95), (81, 109, 133, 160),
                        (0, .25), (0, 1.5), (.65, 1), (-.4, 0, .4)):
    car = Car(*settings)
    sandbox["lesson"](car)
    assert car.display >= 3
    assert car.reverse and not car.v and car.message == "Two bends"
    assert car.bends[0] > 0 > car.bends[1]
    for angle, dx in zip(car.bends, car.length):
        assert abs(angle) > 2 * abs(car.drift) * dx / 100
        angles.append(abs(angle))
    paths.append(car.path)
for fault in ("jam", "late", "wrong", "leap", "stuck", "overshoot", "backwards"):
    car = Car(fault=fault)
    sandbox["lesson"](car)
    assert car.display >= 3
    assert not car.v and not car.reverse and car.message == "Check wheels", fault
print(len(image), "bytes,", len(paths), "floor cases and seven faults")
print("mm", min(paths), max(paths), "degrees", min(angles), max(angles))
