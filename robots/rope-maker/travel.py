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
        twist = 20
        lay = 16
        robot.write("Clear? RIGHT")
        ok = True
        # Require release, a fresh selection and release again.
        arming = 0
        while ok and arming < 3:
            if robot.button_is("center", "pressed"):
                ok = False
            if robot.button_is("right", "pressed"):
                if arming == 1:
                    arming = 2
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
            power = 16
            running = False
            matches = 0
            origin = last
            if phase == 1:
                robot.write("Read both scales", 5)
                for sample in range(30):
                    if ok:
                        robot.wait(0.05)
                        gap = robot.distance(RANGE, "mm")
                        if robot.button_is("center", "pressed"):
                            ok = False
                            reason = "Stopped"
                        elif first - gap >= 48:
                            ok = False
                            reason = "Check sled"
                        elif gap > first + 3 or abs(gap - origin) > 2:
                            ok = False
                            reason = "Check echo"
                        last = gap
            robot.reset_timer()
            while ok and progress < goal and matches < 3:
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
                    if first - gap >= 48:
                        ok = False
                        reason = "Check sled"
                    elif abs(last - gap) > 3 or gap > first + 3:
                        ok = False
                        reason = "Check echo"
                    elif phase == 1 and (gap > origin + 3 or origin - gap > 20):
                        ok = False
                        reason = "Check echo"
                    elif phase == 1 and origin - gap >= 15:
                        if progress < 8 * 360:
                            ok = False
                            reason = "Check sled"
                        matches = matches + 1
                    else:
                        matches = 0
                    last = gap
                if ok and progress < goal and matches < 3:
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
            robot.write(robot.round(progress / 360), phase + 2)
            if ok and phase == 1:
                if matches < 3:
                    ok = False
                    reason = "Turn cap"
                else:
                    robot.write("Both 13-17 mm?", 5)
                    robot.write("R yes, L no", 6)
                    robot.reset_timer()
                    confirmed = False
                    released = False
                    while ok and not confirmed:
                        if robot.button_is("left", "pressed") or robot.button_is("center", "pressed") or robot.timer() > 20:
                            ok = False
                            reason = "Check sled"
                        elif not robot.button_is("right", "pressed"):
                            released = True
                        elif released:
                            confirmed = True
                        robot.wait(0.02)
            phase = phase + 1
        if ok:
            robot.write("OFF. Check lay", 4)
        else:
            robot.write(reason, 4)
    robot.wait(3)


if __name__ == "__main__":
    lesson.run()
