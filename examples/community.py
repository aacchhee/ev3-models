"""EV3Lessons Enterprise and Discovery. Use python -m examples community for wiring."""

from functools import wraps

from models import robot_for
from outcomes import MOTION_LIMIT
from robot import brick_lesson


def _mission(robot):
    robot.mission()


def rover_lesson(profile, body, *, max_iterations=MOTION_LIMIT):
    """Bind a rover demo to the same wiring setup as a custom lesson."""
    @wraps(body)
    def lesson(**settings):
        return brick_lesson(_mission, robot=robot_for(profile, **settings))()

    lesson.max_iterations = max_iterations
    return lesson


def out_and_back(robot):
    """The bare chassis needs only its drive pair. Travel is in wheel rotations."""
    robot.drive(rotations=0.5, speed=20)
    robot.wait(0.3)
    robot.drive(rotations=0.5, speed=-20)


enterprise = rover_lesson("enterprise", out_and_back)
discovery = rover_lesson("discovery", out_and_back)


def enterprise_range(robot):
    """Infrared proximity is relative. A low value indicates a nearby object."""
    for _ in range(8):
        proximity = robot.proximity()
        robot.log(proximity)
        if proximity <= 25:
            robot.show("Object near", proximity)
            break
        robot.drive(0.2, speed=15)


def discovery_range(robot):
    """Stop on no echo as well as on a nearby object."""
    for _ in range(8):
        mm = robot.distance_mm()
        robot.log(mm)
        if mm == 2550:
            robot.show("No echo")
            break
        if mm <= 200:
            robot.show("Distance in mm", mm)
            break
        robot.drive(0.2, speed=15)


enterprise_range = rover_lesson("enterprise-range", enterprise_range)
discovery_range = rover_lesson("discovery-range", discovery_range)


def follow_stripe(robot):
    """Assume a broad dark stripe, with one sensor near each edge."""
    for _ in range(8):
        left = robot.left_reflection()
        right = robot.right_reflection()
        if min(left, right) >= 70 or max(left, right) <= 20:
            # Log the reason for the last sample without requesting zero-speed motion.
            speed = 0
            steering = 0
        else:
            speed = 20
            steering = max(-60, min(60, 2 * (right - left)))
        robot.log(left, right, speed, steering)
        if speed == 0:
            robot.show("Check stripe", left, right)
            break
        robot.drive(0.15, speed=speed, turn=steering)


enterprise_dual = rover_lesson("enterprise-dual", follow_stripe)
discovery_dual = rover_lesson("discovery-dual", follow_stripe)
