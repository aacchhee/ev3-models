# SPDX-License-Identifier: GPL-3.0-or-later
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    SELECTOR = "B"
    HEADING = 2
    FLOOR = 3
    # Measure pickup on each side and free tyre travel on the floor.
    left_slack = 60
    right_slack = 60
    left_min = 0
    right_min = 0
    rate = 185
    stand = True
    pairs = 12
    coast = 0
    robot.motor_stop(SELECTOR)
    safe = True
    if HEADING == FLOOR:
        safe = False
    if rate < 155 or rate > 210 or left_slack < 0 or right_slack < 0:
        safe = False
    if left_min < 0 or right_min < 0 or left_min > left_slack or right_min > right_slack:
        safe = False
    if left_slack > 110 or right_slack > 110:
        safe = False
    if pairs < 3 or pairs > 12 or coast < 0 or coast > 12:
        safe = False
    count = 0
    last_side = 0
    if safe:
        if stand:
            robot.write("Wheels up? RIGHT")
        else:
            robot.write("Ready? RIGHT")
        # Require release, a fresh selection and release again.
        arming = 0
        while safe and arming < 3:
            if robot.button_is("center", "pressed"):
                safe = False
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
        robot.write("Keep still")
        robot.reset_angle(HEADING)
        for sample in range(50):
            if robot.button_is("center", "pressed") or abs(robot.angle(HEADING)) > 1:
                safe = False
            robot.wait(0.02)
        robot.reset_angle(HEADING)
        robot.write("Hold centre to stop")
    robot.reset_timer()
    # A gyro reading changes at the edge of each degree bin.
    # Spread fractional targets over successive pairs.
    residue = 0
    side = 1
    strokes = 2 * pairs
    if stand:
        strokes = 12
    while safe and count < strokes:
        useful = 900 / pairs
        limit = robot.round(useful + 55)
        target = 0
        if side == 1:
            arc = useful * 28 / (3 * 128) * (100 - coast) / (100 + coast)
            target = robot.round(arc + residue + 0.5)
            residue = residue + arc + 0.5 - target
        # Limit the input even if the wheel never engages.
        allowance = 0
        if side != last_side:
            if side == 1:
                allowance = left_slack
            else:
                allowance = right_slack
        last_side = side
        limit = limit + allowance
        before = robot.angle(HEADING)
        span = side * (target - before)
        if stand:
            # Sample five phases of the 45 degree tooth pitch after the first pair.
            pair = count // 2
            if pair == 5:
                pair = 0
            span = 141 + pair * 9
            limit = span
        if span < 2 or (span > 94 and not stand) or robot.button_is("center", "pressed"):
            safe = False
        if safe:
            attempt = 0
            retry = True
            while safe and retry and attempt < 2:
                attempt = attempt + 1
                retry = False
                robot.reset_degrees(SELECTOR)
                start = robot.timer()
                stamp = start
                old = 0
                reading = 0
                if stand:
                    robot.clear()
                    robot.write("Hold centre to stop")
                    if side == 1:
                        robot.write("Left degrees", 2)
                    else:
                        robot.write("Right degrees", 2)
                    robot.write(0, 3)
                    start = robot.timer()
                    stamp = start
                slow = False
                best = span
                moved_at = 0
                remaining = span
                while safe and not retry and remaining > 0:
                    # A delayed gyro read must never extend a powered pulse.
                    robot.motor_stop(SELECTOR)
                    now = robot.timer()
                    angle = side * robot.degrees(SELECTOR)
                    heading = robot.angle(HEADING)
                    remaining = side * (target - heading)
                    if stand:
                        if abs(heading - before) > 3:
                            safe = False
                        remaining = limit - 1 - angle
                        if angle >= reading + 4 or remaining <= 0:
                            robot.wait(0.04)
                            reading = side * robot.degrees(SELECTOR)
                            robot.write(reading, 3)
                            robot.wait(0.14)
                            pause_time = robot.timer() - now
                            start = start + pause_time
                            stamp = stamp + pause_time
                            now = robot.timer()
                            angle = reading
                            remaining = limit - 1 - angle
                    demand = (now - start) * rate
                    if demand > angle + 32:
                        demand = angle + 32
                    if demand > limit:
                        demand = limit
                    if robot.button_is("center", "pressed") or now > 125:
                        safe = False
                    if stand and demand > angle + 12:
                        demand = angle + 12
                    if angle < -5 or angle > limit + 9 or demand - angle > 45:
                        safe = False
                    if not stand and (remaining > span + 2 or remaining < -2):
                        safe = False
                    if not stand and angle > allowance + 60 and remaining >= span:
                        if attempt == 1 and remaining == span:
                            retry = True
                        else:
                            safe = False
                    # On the floor require continued heading progress after pickup.
                    if not stand:
                        if remaining < best:
                            best = remaining
                            moved_at = angle
                        elif best < span and angle - max(moved_at, allowance) >= 90 and remaining > 0:
                            safe = False
                    if angle >= limit - 1 and remaining > 0:
                        safe = False
                    if now - stamp >= 0.32:
                        if angle - old < 3 and remaining > 0:
                            safe = False
                        old = angle
                        stamp = now
                    power = robot.round((demand - angle) * 3)
                    if demand >= limit - 1 and remaining > 0 and power < 16:
                        power = 16
                    if stand and power > 24:
                        power = 24
                    if power > 38:
                        power = 38
                    if safe and not retry and power > 0 and remaining > 0:
                        robot.motor_power(SELECTOR, side * power)
                        robot.wait(0.02)
                        # A slow start may recur after every brake. Measure the
                        # shaft locally. Always brake before reading the gyro.
                        # A partial start also needs help if progress falls behind.
                        travel = side * robot.degrees(SELECTOR) - angle
                        if power >= 16 and (slow or travel == 0 or (stand and travel == 1) or demand - angle >= 14):
                            slow = True
                            step = 28
                            if remaining <= 2 or stand:
                                step = 5
                            stop_at = min(limit, angle + step)
                            extra = 0
                            while safe and side * robot.degrees(SELECTOR) < stop_at and extra < 21:
                                if robot.button_is("center", "pressed") or side * robot.degrees(SELECTOR) < angle - 2:
                                    safe = False
                                else:
                                    robot.wait(0.01)
                                    extra = extra + 1
                            robot.motor_stop(SELECTOR)
                    else:
                        robot.motor_stop(SELECTOR)
                        robot.wait(0.02)
                robot.motor_stop(SELECTOR)
                # Reserve 12 degrees for the last pulse and braking,
                # then 10 more for variation between measured pickups.
                opposite = right_slack
                if side == -1:
                    opposite = left_slack
                floor_pickup = right_min
                if side == -1:
                    floor_pickup = left_min
                if retry and (opposite < 40 or floor_pickup < 40):
                    safe = False
                if safe and retry:
                    # Unload tooth tips. Stay inside the free travel of the other side.
                    robot.wait(0.10)
                    robot.reset_degrees(SELECTOR)
                    start = robot.timer()
                    relief = 0
                    while safe and relief < 18:
                        if robot.button_is("center", "pressed") or robot.timer() - start > 0.36:
                            safe = False
                        if abs(robot.angle(HEADING) - before) > 1 or relief < -3:
                            safe = False
                        if safe:
                            robot.motor_power(SELECTOR, 0 - side * 20)
                            robot.wait(0.02)
                            extra = 0
                            while safe and 0 - side * robot.degrees(SELECTOR) < 18 and extra < 14:
                                if robot.button_is("center", "pressed"):
                                    safe = False
                                else:
                                    robot.wait(0.01)
                                    extra = extra + 1
                            robot.motor_stop(SELECTOR)
                        relief = 0 - side * robot.degrees(SELECTOR)
                    robot.wait(0.10)
                    if 0 - side * robot.degrees(SELECTOR) > 30 or abs(robot.angle(HEADING) - before) > 1:
                        safe = False
                    # The next stroke changes side even after consecutive turns.
                    limit = limit - allowance
                    allowance = left_slack
                    if side == -1:
                        allowance = right_slack
                    limit = limit + allowance
            robot.motor_stop(SELECTOR)
            robot.wait(0.06)
            heading = robot.angle(HEADING)
            if stand and abs(heading - before) > 3:
                safe = False
            if (not stand and abs(heading - target) > 1) or side * robot.degrees(SELECTOR) > limit + 9:
                safe = False
            if robot.button_is("center", "pressed"):
                safe = False
            if safe:
                count = count + 1
        side = 0 - side

    robot.motor_stop(SELECTOR)
    robot.clear()
    if safe:
        if stand:
            robot.write("Stand test only")
        else:
            robot.write("Check tyre marks")
    else:
        robot.write("Stopped. Check setup")
    robot.write("Strokes", 2)
    robot.write(count, 3)
    robot.wait(5)


if __name__ == "__main__":
    lesson.run()
