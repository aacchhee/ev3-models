"""Steer the paired roller skis while both track belts are moving."""
from examples.checked_motors import CheckedMotors
from fllcasts import Rolling
from model_base import Model
from robot import command


class TwinTrail(CheckedMotors, Rolling):
    """One track motor and a separate steering head."""

    _motor_families = (("A", "medium"), ("B", "large"))

    @command
    def adjust(self, direction=1):
        """Steer 2 to 6 degrees without releasing B. A motor can start up to 0.1 s late."""
        if direction not in (1, -1):
            raise ValueError("Choose one steering direction")
        self.motors(self.roles["drive"], self.roles["steering"], seconds=.14,
                    first_speed=self.speed, second_speed=3 * direction)

    @command
    def coast_forward(self):
        """Keep A braked through a measurable bend."""
        self.motor(self.roles["drive"], seconds=.46, speed=self.speed)


def example(robot):
    """Keep both belts moving through each bend. Check forward travel before steering."""
    robot.mark()
    robot.advance()
    last = 0
    ticks = 0
    hits = 0
    while ticks < 32:
        wheel = robot.motor_angle("B")
        angle = robot.motor_angle("A")
        goal = 0
        if ticks < 11:
            goal = 9
        elif ticks >= 16 and ticks < 27:
            goal = -9
        if wheel - last < 1 or wheel - last > 86 or abs(angle) > 13:
            break
        if abs(angle - goal) <= 3:
            hits = hits + 1
        if ticks == 10 or ticks == 26:
            if hits < 5:
                break
            hits = 0
        if ticks == 15:
            if abs(angle) > 3:
                break
            hits = 0
        last = wheel
        if angle < goal - 3:
            robot.adjust(1)
        elif angle > goal + 3:
            robot.adjust(-1)
        else:
            robot.coast_forward()
        ticks = ticks + 1
    # Validate the interval just completed before allowing a reverse.
    final = robot.motor_angle("B") - last
    if ticks == 32 and final >= 1 and final <= 86 and abs(robot.motor_angle("A")) <= 3:
        robot.back_out()
    else:
        robot.show("Check axles")


def samples():
    """Encoder samples for the longer drive windows of this sled."""
    t, angle = 0, 0
    for tick in range(-1, 33):
        target = 9 if 0 <= tick < 11 else -9 if 16 <= tick < 27 else 0
        sign = 1 if target > angle + 3 else -1 if target < angle - 3 else 0
        duration = 140 if tick < 0 else 400 if tick == 32 else 140 if sign else 460
        for _ in range(duration // 20):
            t += 20
            yield t, "B", -3 if tick == 32 else 3
        if sign:
            angle += sign * 4
            yield t, "A", sign * 4


MODEL = Model(45544, "Twin Trail", TwinTrail, "twin-trail",
              {"A": "medium", "B": "large"}, roles=TwinTrail.roles)
DESCRIPTION = "Take two opposite bends with the skis held over, then back up straight"
MAX_ITERATIONS = 32
INPUTS = None
ENCODER_TRAVEL = tuple(samples())
