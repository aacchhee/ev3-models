"""Education set 45544. Manually index mechanisms before any future bench work."""

from models import ColorSorter, DrivingBase, GyroBoy, Puppy, RobotArmH25
from robot import brick_lesson


@brick_lesson(robot=DrivingBase)
def driving_base(robot):
    """Use the two wheel motors alone. Measure the actual wheel track before use."""
    robot.drive_straight(0.2, speed=20)
    robot.drive_turn(90, 0, speed=15)
    robot.drive_straight(0.1, speed=20)


@brick_lesson(robot=ColorSorter)
def color_sorter(robot):
    """One-piece diagnostic at first click. Use robots/color-sorter/batch.py for a queue."""
    robot.sort_if_home()
    robot.wait(1)


@brick_lesson(robot=Puppy, max_iterations=10)
def puppy(robot):
    """One gesture per touch or new color. Start sitting with the head raised."""
    last_touch = 0
    last_color = 0
    tick = 0
    while tick < 10:
        tick += 1
        pet = robot.pressed(1)
        treat = robot.color(4)
        robot.log(pet, treat)
        if pet and not last_touch:
            robot.show("Hello!")
            robot.led("green")
            robot.stretch()
        elif treat > 1 and treat != last_color:
            robot.show("Snack", treat)
            robot.led("orange")
            robot.nod()
        else:
            robot.wait(0.2)
        last_touch = pet
        last_color = treat
    robot.led("off")
    robot.show("Asleep")


@brick_lesson(robot=RobotArmH25)
def robot_arm(robot):
    """One unloaded switch and linkage check from a manually indexed start."""
    home = robot.pressed()
    light = robot.reflection()
    robot.log(home, light)
    if not home or light < 32:
        robot.show("Check arm home")
    elif not robot.button(2):
        robot.show("Restart holding Enter")
    else:
        robot.index_arm()
        robot.swivel(10)
        if robot.pressed():
            robot.show("Base switch stayed on")
        else:
            robot.home_base()
            robot.empty_stroke(6)
            # The base can move while the wrist and fingers are cycling.
            home = robot.pressed()
            light = robot.reflection()
            if not home:
                robot.show("Check arm home")
            elif light >= 32:
                robot.show("Returned")
            else:
                robot.show("Check elbow")
    robot.stop_all()
    robot.wait(1)


@brick_lesson(robot=RobotArmH25)
def arm_transfer(robot):
    """Adults only. Complete the separate empty check and follow robots/robot-arm/START.md."""
    robot.transfer_foam()


@brick_lesson(robot=GyroBoy, max_iterations=12)
def gyro_boy(robot):
    """Log rate and requests. Only a separate PC model consumes the commands."""
    tick = 0
    while tick < 12:
        tick += 1
        rate = robot.gyro_rate()
        color = robot.color()
        mm = robot.distance_mm()
        if color == 5 or mm == 2550:
            key = 0
            robot.led("red")
        elif mm < 250:
            key = 8
            robot.obstacle()
        else:
            key = (0, 0, 6, 5, 7, 0, 8, 0)[color]
            robot.led("green")
        robot.log(rate, color, mm, key)
        robot.wait(0.5)
    robot.led("off")
