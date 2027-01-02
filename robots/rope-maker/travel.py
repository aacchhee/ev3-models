# SPDX-License-Identifier: GPL-3.0-or-later
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    HEAD = "B"
    SLED = "C"
    FEED = "D"
    RANGE = 1
    GATE = 2
    MM_PER_TURN = 18
    robot.motor_brake(FEED, "float")
    robot.motor_stop(FEED)
    robot.motor_stop(HEAD)
    robot.motor_stop(SLED)
    if HEAD == SLED or HEAD == FEED or SLED == FEED or RANGE == GATE:
        robot.write("Check ports")
    else:
        twist = 20
        lay = 18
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
        robot.reset_degrees(FEED)
        phase = 0
        reason = "Stopped"
        first = robot.distance(RANGE, "mm")
        last = first
        if first < 225 or first > 335:
            ok = False
            reason = "Check echo"
        if robot.reflection(GATE) >= 35:
            ok = False
            reason = "Check flag"
        if MM_PER_TURN < 15 or MM_PER_TURN > 20:
            ok = False
            reason = "Check pace"
        while phase < 2 and ok:
            goal = twist * 360
            progress = 0
            previous = 0
            pulled = 0
            previous_pull = 0
            stamp = 0
            origin = last
            matches = 0
            if phase == 1:
                goal = lay * 360
                robot.reset_degrees(SLED)
                robot.write("Read both scales", 5)
                for sample in range(60):
                    if ok:
                        robot.wait(0.025)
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
            # Both large motors use regulated speed. Eight turns take up
            # 237 mm. Round once to a whole EV3 speed point.
            winding = False
            feeding = False
            if robot.button_is("center", "pressed"):
                ok = False
                reason = "Stopped"
            robot.reset_timer()
            if ok:
                winding = True
                if phase == 0:
                    robot.motor_start_at(HEAD, 16)
                else:
                    robot.motor_start_at(SLED, robot.round(10 * 237 / (8 * MM_PER_TURN)))
                    robot.motor_start_at(FEED, -10)
                    feeding = True
            while ok and (winding or feeding):
                robot.wait(0.025)
                if robot.button_is("center", "pressed"):
                    ok = False
                    reason = "Stopped"
                elif robot.timer() >= 55:
                    ok = False
                    reason = "Time limit"
                if phase == 0:
                    progress = robot.degrees(HEAD)
                else:
                    progress = robot.degrees(SLED)
                    pulled = -robot.degrees(FEED)
                if ok:
                    gap = robot.distance(RANGE, "mm")
                    if first - gap >= 48:
                        ok = False
                        reason = "Check sled"
                    elif abs(last - gap) > 3 or gap > first + 3:
                        ok = False
                        reason = "Check echo"
                    elif phase == 1 and (gap > origin + 3 or origin - gap > 24):
                        ok = False
                        reason = "Check echo"
                    elif phase == 1 and winding and origin - gap >= 21:
                        if progress < 12 * 360:
                            ok = False
                            reason = "Check sled"
                        matches = matches + 1
                    elif winding:
                        matches = 0
                    last = gap
                if ok and winding and (progress >= goal or matches >= 3):
                    if phase == 0:
                        robot.motor_stop(HEAD)
                    else:
                        robot.motor_stop(SLED)
                    winding = False
                if ok and feeding:
                    # One degree covers encoder rounding at the bar.
                    if pulled >= 2881:
                        robot.motor_stop(FEED)
                        feeding = False
                        if robot.reflection(GATE) < 35:
                            ok = False
                            reason = "Check thread"
                    elif robot.timer() >= 34:
                        ok = False
                        reason = "Feed timeout"
                if robot.timer() - stamp >= 0.25:
                    if ok and winding and progress - previous < 5:
                        ok = False
                        reason = "Drive stalled"
                    if ok and feeding and pulled - previous_pull < 4:
                        ok = False
                        reason = "Feed stalled"
                    previous = progress
                    previous_pull = pulled
                    stamp = robot.timer()
            robot.motor_stop(FEED)
            robot.motor_stop(HEAD)
            robot.motor_stop(SLED)
            robot.write(robot.round(progress / 360), phase + 2)
            if ok and phase == 1:
                if matches < 3:
                    ok = False
                    reason = "Turn cap"
                else:
                    robot.clear()
                    robot.write("Check after B")
                    robot.write("Both 19-23 mm?", 2)
                    robot.write("Differ <=2 mm?", 3)
                    robot.write("At bar? Gap <=25", 5)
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
                    robot.clear()
            phase = phase + 1
        if ok:
            robot.write("OFF. Check lay", 4)
        else:
            robot.write(reason, 4)
    robot.wait(10)


if __name__ == "__main__":
    lesson.run()
