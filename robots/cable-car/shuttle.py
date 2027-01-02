# SPDX-License-Identifier: GPL-3.0-or-later
from studio import ClassroomRobot, classroom

DRIVE = "A"
LEFT = 1
RIGHT = 3


@classroom
def lesson(robot: ClassroomRobot):
    robot.motor_stop(DRIVE)
    robot.wait_button("center", "pressed")
    robot.wait_button("center", "released")
    safe = not robot.pressed(LEFT) and not robot.pressed(RIGHT)
    direction = -1
    for leg in range(2):
        if safe:
            robot.reset_degrees(DRIVE)
            robot.reset_timer()
            sample = 0
            last = 0
            moving = True
            leaving = leg == 1
            robot.motor_start_at(DRIVE, direction * 14)
            while moving:
                robot.wait(0.025)
                left = robot.pressed(LEFT)
                right = robot.pressed(RIGHT)
                travel = robot.degrees(DRIVE) * direction
                sample = sample + 1
                if not right:
                    leaving = False
                if robot.button_is("center") or travel < -3 or (leg == 0 and travel >= 1500) or travel >= 2700 or robot.timer() >= 30:
                    safe = False
                elif (left and right) or (leg == 0 and left) or (leg == 1 and right and (not leaving or travel > 45)):
                    safe = False
                elif (leg == 0 and right) or (leg == 1 and left):
                    moving = False
                elif sample >= 12:
                    if travel - last < 4:
                        safe = False
                    sample = 0
                    last = travel
                if not safe:
                    moving = False
            robot.motor_stop(DRIVE)
            direction = 1
            if safe and leg == 0:
                for pause in range(20):
                    robot.wait(0.025)
                    if robot.button_is("center") or robot.pressed(LEFT):
                        safe = False
    robot.motor_stop(DRIVE)


if __name__ == "__main__":
    lesson.run()
