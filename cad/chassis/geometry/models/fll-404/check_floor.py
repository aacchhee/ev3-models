"""Compile the classroom file offline and play its decisions against a simple floor model."""
import ast
from itertools import product
from math import degrees, pi, radians, tan
from pathlib import Path

from studio.api import compiled, lesson

SOURCE = (Path(__file__).resolve().parents[5] / "robots/through-shaft/bends.py").read_text()
program = lesson(dict(source=SOURCE))
_, image, ports = compiled(program)
# A stationary model or a crossed plug must never command a motor.
from ev3libs.machine import Machine, Simulator


class Push(Simulator):
    def __init__(self, moved, angle, settle=0):
        super().__init__()
        self.push = moved, angle, settle

    def read(self, kind, port=0):
        result = super().read(kind, port)
        if kind == "degrees" and self.now > 2:
            rear, front, settle = self.push
            result += rear + (settle if self.now > 6 else 0) if port == "B" else front
        return result


def trial(device, project=program):
    simulation = Machine(project.program, device).run(30)
    if not (simulation["complete"]):
        raise AssertionError('simulation["complete"]')
    return simulation["events"]


for offset in (45, 82, 135):
    events = trial(Push(offset, 0))
    if not (events[-1][2] == "Two bends"):
        raise AssertionError('events[-1][2] == "Two bends"')
    moves = [e for e in events if e[1] == "move"]
    if not (moves[0][1:5] == ["move", "B", [-13], None] and moves[0][0] >= 8):
        raise AssertionError('moves[0][1:5] == ["move", "B", [-13], None] and moves[0][0] >= 8')
    if not (moves[1][0] - moves[0][0] > .17):
        raise AssertionError('moves[1][0] - moves[0][0] > .17')
    if not (not any(e[1:3] == ["stop", "B"] for e in events[:-5])):
        raise AssertionError('not any(e[1:3] == ["stop", "B"] for e in events[:-5])')
for motion in [(0, 0), (0, 82), (82, 82), (-82, 0), (44, 0), (136, 0),
               (82, 2), (82, -2), (82, 0, 3), (82, 0, -3)]:
    events = trial(Push(*motion))
    if not (events[-1][2] == "Check A B" and not any(e[1] == "move" for e in events)):
        raise AssertionError('events[-1][2] == "Check A B" and not any(e[1] == "move" for e in events)')
for source in [SOURCE.replace('STEER = "A"', 'STEER = "B"'),
               SOURCE.replace('DRIVE = "B"', 'DRIVE = "A"')]:
    duplicate = lesson(dict(source=source))
    compiled(duplicate)
    if not (not any(e[1] == "move" for e in trial(Push(82, 0), duplicate))):
        raise AssertionError('not any(e[1] == "move" for e in trial(Push(82, 0), duplicate))')


# Simulate the same function body with a test double. Skip imports and Studio decoration.
body = ast.parse(SOURCE)
body.body = [n for n in body.body if isinstance(n, ast.FunctionDef)]
body.body[0].decorator_list = []
sandbox = {"ClassroomRobot": object}
exec(compile(body, "bends.py", "exec"), sandbox)


class Car:
    def __init__(self, steer=2.7, rate=133, slip=.15, play=1, gain=.75, drift=.3, late=0, fault=None):
        self.a = self.b = self.v = self.elapsed = 0
        self.display = 0
        self.increment, self.rate = steer, rate
        self.slip, self.play, self.gain, self.drift = slip, play, gain, drift
        self.late = late
        self.fault, self.reverse = fault, False
        self.bends, self.length = [0., 0.], [0., 0.]
        self.readings, self.path = 0, 0

    def write(self, message, line):
        if not (not self.v):
            raise AssertionError('not self.v')
        self.message = message
        self.display = 0

    def reset_degrees(self, port):
        if not (not self.v):
            raise AssertionError('not self.v')
        if port == "B":
            self.b = 0

    def motor_brake(self, port, mode):
        if not (port == "A" and mode == "hold"):
            raise AssertionError('port == "A" and mode == "hold"')

    def motor_start_at(self, port, speed):
        if not (port == "B" and speed == -13):
            raise AssertionError('port == "B" and speed == -13')
        self.v = -self.rate

    def degrees(self, port):
        if port == "A":
            if self.v:
                self.readings += 1
            return round(self.a)
        if not self.v:
            return round(self.b)
        if self.fault == "leap" and self.readings == 5:
            return -180
        return round(self.b)

    def wait(self, duration):
        if not self.v:
            if self.message == "Back 4 cm":
                self.b = 82
            self.display += duration
            return
        self.elapsed += duration
        if self.fault == "last" and self.readings == 64:
            return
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
            if not (not self.v and speed == 13):
                raise AssertionError('not self.v and speed == 13')
            if self.fault != "counterloss" and abs(self.a) > 1.51:
                raise AssertionError(self.a)
            self.reverse = True
            if self.fault != "reverse":
                self.b += self.rate * (amount - self.late)
            return
        if not (self.v < 0 and self.b <= -2 and 0 < amount < .22 and abs(speed) == 3):
            raise AssertionError('self.v < 0 and self.b <= -2 and 0 < amount < .22 and abs(speed) == 3')
        da = self.increment * speed / 3 * max(0, amount - self.late) / .06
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
                        (0, .25), (0, 1.5), (.65, 1), (-.4, 0, .4), (0, .02, .03, .04, .06, .08, .1)):
    car = Car(*settings)
    sandbox["lesson"](car)
    if not (car.display >= 3):
        raise AssertionError('car.display >= 3')
    if not (car.reverse and not car.v and car.message == "Two bends"):
        raise AssertionError((settings,car.readings,car.a))
    if not (car.bends[0] > 0 > car.bends[1]):
        raise AssertionError('car.bends[0] > 0 > car.bends[1]')
    for angle, dx in zip(car.bends, car.length):
        if not (abs(angle) > 2 * abs(car.drift) * dx / 100):
            raise AssertionError('abs(angle) > 2 * abs(car.drift) * dx / 100')
        angles.append(abs(angle))
    paths.append(car.path)
# A cold motor may lose time only on its first pulse.
class Cold(Car):
    def motor_at(self, port, amount, unit, speed):
        super().motor_at(port, amount, unit, speed)
        self.late = 0


class Restart(Car):
    last_motion = -1

    def motor_at(self, port, amount, unit, speed):
        delay = self.late
        if self.elapsed - self.last_motion < .2:
            self.late = 0
        super().motor_at(port, amount, unit, speed)
        self.late = delay
        self.last_motion = self.elapsed


for motor, speed, delay in product((Cold, Car, Restart), range(150, 296, 5), range(101)):
    car = motor(steer=speed/100, late=delay/1000)
    sandbox["lesson"](car)
    if not car.reverse or car.message != "Two bends" or not car.bends[0] > 0 > car.bends[1]:
        raise AssertionError((motor, speed, delay, car.a))
print("9090 cold, restarted and repeated delays")

car = Car(fault="reverse")
sandbox["lesson"](car)
if not car.reverse or car.message != "Check wheels":
    raise AssertionError("missing reverse count")

for fault in ("jam", "last", "late", "wrong", "leap", "stuck", "overshoot", "backwards"):
    car = Car(fault=fault)
    sandbox["lesson"](car)
    if not (car.display >= 3):
        raise AssertionError('car.display >= 3')
    if not (not car.v and not car.reverse and car.message == "Check wheels"):
        raise AssertionError('not car.v and not car.reverse and car.message == "Check wheels"')


# Count loss at any steering sample, including a value held at zero.
class LostSteering(Car):
    def degrees(self, port):
        if port == "A" and self.v and self.readings + 1 >= self.cut:
            self.readings += 1
            if self.frozen is None:
                self.frozen = self.last if self.hold else 0
            return self.frozen
        if port == "A":
            self.last = round(self.a)
        return super().degrees(port)


peak = overruns = 0
for cut, hold, steer, delay in product(range(1, 76), (True, False), (1.5, 1.95, 2.3, 2.7, 2.95), (0, .02, .03, .04, .06, .08, .10)):
    car = LostSteering(steer=steer, late=delay, fault="counterloss")
    car.cut, car.hold, car.frozen, car.last = cut, hold, None, 0
    sandbox["lesson"](car)
    peak = max(peak, abs(car.a))
    if car.reverse:
        overruns += 1
        if abs(car.a) > 1.51:
            raise AssertionError((cut, hold, steer, delay, car.a, car.last))
    elif car.message != "Check wheels" or car.v:
        raise AssertionError((cut, hold, car.message))
print("5250 steering losses, maximum final deflection", peak, "already straight", overruns)
print(len(image), "bytes,", len(paths), "floor cases, 12 start faults and eight drive faults and one reverse fault")
print("mm", min(paths), max(paths), "degrees", min(angles), max(angles))


class LateReturn(Car):
    """One missed start after a long hold, followed by a normal response."""
    def motor_at(self, port, amount, unit, speed):
        self.late = amount if port == "A" and self.readings == 54 else 0
        super().motor_at(port, amount, unit, speed)


class RestartLoss(Restart, LostSteering):
    """After each hold the steering needs time to start again."""


for speed in range(25, 50):
    car = LateReturn(steer=.06*speed, rate=130)
    sandbox["lesson"](car)
    if not car.reverse or car.message != "Two bends" or abs(car.a) > 1.51:
        raise AssertionError(("single missed return", speed, car.a))

# The front can jump from -5 to a false zero while the shaft is still at -2.61.
car = RestartLoss(steer=.06*29, late=.029, fault="counterloss")
car.cut, car.hold, car.frozen, car.last = 57, False, None, 0
sandbox["lesson"](car)
if car.v or car.reverse or car.message != "Check wheels":
    raise AssertionError(("zero during restart", car.a, car.message))
print("25 late return starts completed, false zero on restart stopped")

class UnevenStart(LostSteering):
    def motor_at(self, port, amount, unit, speed):
        self.late = .1 if port == "A" and self.readings in (1, 22, 33, 54, 55) else 0
        super().motor_at(port, amount, unit, speed)


class WarmReturn(Car):
    def motor_at(self, port, amount, unit, speed):
        self.late = .02 if self.readings < 54 else 0
        super().motor_at(port, amount, unit, speed)


class EarlyStall(Car):
    def wait(self, duration):
        if self.v:
            duration = min(duration, max(0, .02 - self.elapsed))
        super().wait(duration)

    def motor_at(self, port, amount, unit, speed):
        raise AssertionError("steering after a rear stall")


for cut in (56, 100):
    car = UnevenStart(steer=.06*48, rate=131, fault="counterloss")
    car.cut, car.hold, car.frozen, car.last = cut, False, None, 0
    sandbox["lesson"](car)
    if car.v or car.reverse != (cut == 100) or (car.reverse and abs(car.a) > 1.51):
        raise AssertionError(("delayed count", cut, car.a, car.message))
    if car.message != ("Two bends" if car.reverse else "Check wheels"):
        raise AssertionError(car.message)

car = WarmReturn(steer=.06*44, rate=131)
sandbox["lesson"](car)
if car.v or not car.reverse or car.message != "Two bends" or abs(car.a) > 1.51:
    raise AssertionError(("warm return", car.a, car.message))
car = EarlyStall(rate=131)
sandbox["lesson"](car)
if car.v or car.reverse or car.a or car.message != "Check wheels":
    raise AssertionError(("early rear stall", car.a, car.message))
print("delayed zero, matched control, warm return and early rear stall passed")
