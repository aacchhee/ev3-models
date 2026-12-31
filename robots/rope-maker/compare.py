# SPDX-License-Identifier: GPL-3.0-or-later
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    HEAD = "B"
    SLED = "C"
    RANGE = 1
    robot.motor_stop(HEAD)
    robot.motor_stop(SLED)
    if HEAD == SLED:
        robot.write("Use two ports")
    else:
        twist = 14
        lay = 10
        robot.write("L 14/10  R 20/16")
        ok = True
        # Require release, a fresh selection and release again.
        arming = 0
        while ok and arming < 3:
            if robot.button_is("center", "pressed"):
                ok = False
            if (robot.button_is("right", "pressed") or robot.button_is("left", "pressed")):
                if arming == 1:
                    arming = 2
                    if robot.button_is("right", "pressed"):
                        twist = 20
                        lay = 16
            else:
                if arming == 0:
                    arming = 1
                elif arming == 2:
                    arming = 3
            if arming < 3:
                robot.wait(0.02)
        robot.clear()
        robot.write("STOP: centre")
        robot.reset_degrees(HEAD)
        robot.reset_degrees(SLED)
        phase = 0
        reason = "Stopped"
        first = robot.distance(RANGE, "mm")
        last = first
        if first < 225 or first > 335:
            ok = False
            reason = "Check echo"
        while phase < 2 and ok:
            goal = twist * 360
            if phase == 1:
                goal = lay * 360
                robot.reset_degrees(SLED)
            progress = 0
            previous = 0
            stamp = 0
            origin = last
            power = 16
            running = False
            robot.reset_timer()
            while ok and progress < goal:
                if robot.button_is("center", "pressed"):
                    ok = False
                    reason = "Stopped"
                elif robot.timer() >= 55:
                    ok = False
                    reason = "Time limit"
                elif phase == 0:
                    progress = robot.degrees(HEAD)
                else:
                    progress = robot.degrees(SLED)
                if ok:
                    gap = robot.distance(RANGE, "mm")
                    if abs(last - gap) > 4 or gap > first + 3 or first - gap >= 48:
                        ok = False
                        reason = "Check sled"
                    last = gap
                if ok and progress < goal:
                    elapsed = robot.timer() - stamp
                    if elapsed > 0.45:
                        if progress - previous < 5:
                            ok = False
                            reason = "Drive stalled"
                        elif progress - previous < 150 * elapsed and power < 24:
                            power = power + 2
                            running = False
                        previous = progress
                        stamp = robot.timer()
                    if ok and not running:
                        if phase == 0:
                            robot.motor_power(HEAD, power)
                        else:
                            robot.motor_power(SLED, power)
                        running = True
                    robot.wait(0.02)
            robot.motor_stop(HEAD)
            robot.motor_stop(SLED)
            if ok and phase == 1 and origin - last < 3:
                ok = False
                reason = "Check yarn"
            robot.write(robot.round(progress / 360), phase + 2)
            phase = phase + 1
        if ok:
            robot.write("OFF. Check lay", 4)
        else:
            robot.write(reason, 4)
    robot.wait(3)


if __name__ == "__main__":
    lesson.run()
