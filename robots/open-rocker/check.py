# SPDX-License-Identifier: GPL-3.0-or-later
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    SWITCH = 1
    robot.write("Motor out")
    robot.write("Hand test", 2)
    robot.reset_timer()
    count = 0
    ok = not robot.pressed(SWITCH)
    down = False
    if ok:
        robot.write("Open", 3)
    else:
        robot.write("Down", 3)
    stable = 0
    waiting = False
    tap = 0
    message = "Start free"
    while ok and count < 3:
        if robot.button_is("center", "pressed"):
            ok = False
            message = "Stopped"
        elif robot.timer() > 90:
            ok = False
            message = "Time out"
        elif robot.pressed(SWITCH) != down:
            stable = stable + 1
            if waiting and stable >= 2:
                ok = False
                message = "Check switch"
            elif stable >= 6:
                stable = 0
                if down:
                    down = False
                    waiting = True
                    tap = 0
                    robot.write("Open", 3)
                    robot.write("28 mm? Right", 5)
                else:
                    down = True
                    robot.write("Down", 3)
        else:
            if stable >= 2:
                ok = False
                message = "Check switch"
            elif waiting:
                if robot.button_is("right", "pressed"):
                    if tap == 1:
                        tap = 2
                elif tap == 0:
                    tap = 1
                elif tap == 2:
                    waiting = False
                    count = count + 1
                    robot.write(count, 4)
                    robot.write("            ", 5)
            stable = 0
        robot.wait(0.02)
    if ok:
        robot.write("Check marks", 6)
    else:
        robot.write(message, 6)
    robot.wait(4)


if __name__ == "__main__":
    lesson.run()
