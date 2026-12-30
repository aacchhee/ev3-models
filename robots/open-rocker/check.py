# SPDX-License-Identifier: GPL-3.0-or-later
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    SWITCH = 1
    robot.write("Motor out")
    robot.write("Hand test", 1)
    robot.reset_timer()
    count = 0
    ok = not robot.pressed(SWITCH)
    down = False
    robot.write("Open", 3)
    while ok and count < 3:
        if robot.timer() > 90 or robot.button_is("center", "pressed"):
            ok = False
        elif robot.pressed(SWITCH):
            if not down:
                down = True
                robot.write("Down", 3)
        elif down:
            down = False
            count = count + 1
            robot.write("Open", 3)
            robot.write(count, 4)
        robot.wait(0.02)
    if ok:
        robot.write("Check marks", 6)
    else:
        robot.write("Start free", 6)
    robot.wait(4)


if __name__ == "__main__":
    lesson.run()
