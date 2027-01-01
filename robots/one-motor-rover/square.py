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
    corner = 1510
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
    if corner < 1000 or corner > 1510 or coast < 0 or coast > 12:
        safe = False
    count = 0
    last_side = 0
    moved = False
    if safe:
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
        # Four absolute headings share one zero. Check for drift first.
        robot.write("Keep still 5 s")
        robot.reset_angle(HEADING)
        robot.reset_timer()
        while safe and robot.timer() < 5:
            if robot.button_is("center", "pressed"):
                safe = False
            elif abs(robot.angle(HEADING)) > 1:
                moved = True
                safe = False
            robot.wait(0.02)
        if safe:
            robot.reset_angle(HEADING)
            robot.clear()
            robot.write("Hold centre to stop")
    robot.reset_timer()
    # A gyro reading changes at the edge of each degree bin.
    # Spread fractional targets over successive pairs.
    residue = 0
    side = 1
    while safe and count < 52:
        edge = count // 13
        stroke = count - edge * 13
        target = 90 * edge
        limit = 192
        if stroke == 0:
            side = 1
        if stroke == 12:
            # Aim for an absolute heading. The shaft limit still wins.
            target = target + 90
            limit = corner
        if side == 1 and stroke < 12:
            arc = 120 * 28 / (3 * 128) * (100 - coast) / (100 + coast)
            extra = robot.round(arc + residue + 0.5)
            residue = residue + arc + 0.5 - extra
            target = target + extra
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
        if span < 2 or span > 94 or robot.button_is("center", "pressed"):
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
                last = start
                demand = 0
                old = 0
                slow = False
                best = span
                moved_at = 0
                remaining = span
                while safe and not retry and remaining > 0:
                    # A delayed gyro read must never extend a powered pulse.
                    robot.motor_stop(SELECTOR)
                    now = robot.timer()
                    angle = side * robot.degrees(SELECTOR)
                    remaining = side * (target - robot.angle(HEADING))
                    pace = rate
                    if stroke == 12 and remaining <= 4:
                        pace = 76
                    demand = demand + (now - last) * pace
                    last = now
                    if demand > limit:
                        demand = limit
                    if robot.button_is("center", "pressed") or now > 125:
                        safe = False
                    if demand > angle + 36:
                        demand = angle + 36
                    if angle < -5 or angle > limit + 9:
                        safe = False
                    if remaining > span + 2 or remaining < -2:
                        safe = False
                    if angle > allowance + 60 and remaining >= span:
                        if attempt == 1 and remaining == span:
                            retry = True
                        else:
                            safe = False
                    # A single good reading cannot vouch for the rest of a turn.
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
                    if power > 38:
                        power = 38
                    if stroke == 12 and remaining <= 4 and power > 21:
                        power = 21
                    if safe and not retry and power > 0 and remaining > 0:
                        robot.motor_power(SELECTOR, side * power)
                        robot.wait(0.02)
                        # A slow start may recur after every brake. Measure the
                        # shaft locally. Always brake before reading the gyro.
                        # A partial start also needs help if progress falls behind.
                        if power >= 16 and (slow or side * robot.degrees(SELECTOR) == angle or demand - angle >= 14):
                            slow = True
                            step = 28
                            if remaining <= 2:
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
            if abs(robot.angle(HEADING) - target) > 1 or side * robot.degrees(SELECTOR) > limit + 9:
                safe = False
            if robot.button_is("center", "pressed"):
                safe = False
            if safe:
                count = count + 1
        side = 0 - side

    robot.motor_stop(SELECTOR)
    robot.clear()
    if safe:
        robot.write("Check tyre marks")
    elif moved:
        robot.write("Gyro moved")
    else:
        robot.write("Stopped. Check setup")
    robot.write("Strokes", 2)
    robot.write(count, 3)
    robot.wait(5)


if __name__ == "__main__":
    lesson.run()
