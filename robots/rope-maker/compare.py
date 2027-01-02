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
        twist = 16
        lay = 14
        robot.write("L 16/14  R 18/16")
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
                        twist = 18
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
                    if abs(last - gap) > 4 or gap > first + 3 or first - gap >= 48:
                        ok = False
                        reason = "Check sled"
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
            # Wait for the brakes. Keep the middle of five echoes at each end
            # of the lay. A single bounce must not imitate shortening.
            if ok:
                low = 3000
                high = 0
                total = 0
                for sample in range(5):
                    if ok:
                        robot.wait(0.06)
                        gap = robot.distance(RANGE, "mm")
                        if robot.button_is("center", "pressed"):
                            ok = False
                            reason = "Stopped"
                        elif first - gap >= 48 or gap > first + 3 or abs(last - gap) > 4:
                            ok = False
                            reason = "Check sled"
                        low = min(low, gap)
                        high = max(high, gap)
                        total = total + gap
                        last = gap
                last = robot.round((total - low - high) / 3)
            if ok and phase == 1 and origin - last < 3:
                ok = False
                reason = "Check yarn"
            robot.write(robot.round(progress / 360), phase + 2)
            phase = phase + 1
        if ok:
            robot.write("OFF. Check lay", 4)
            robot.write("At bar? Gap <=25", 5)
        else:
            robot.write(reason, 4)
    robot.wait(10)


if __name__ == "__main__":
    lesson.run()
