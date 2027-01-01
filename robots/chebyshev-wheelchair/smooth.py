# SPDX-License-Identifier: GPL-3.0-or-later
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "C"
    RIGHT = "B"
    EYES = 2
    # Both wheel cranks point forward. Negative hand angles roll the wheels forward.
    rate = 45
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)
    ports_ok = LEFT != RIGHT
    safe = ports_ok and rate >= 35 and rate <= 50
    stopped = False
    echo_fault = False
    at_wall = False
    if safe:
        robot.write("Ready? RIGHT")
        # Require release, a fresh selection and release again.
        arming = 0
        while safe and arming < 3:
            if robot.button_is("center", "pressed"):
                safe = False
                stopped = True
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
        robot.write("STOP centre")
        for tick in range(50):
            if robot.button_is("center", "pressed"):
                stopped = True
                safe = False
            if safe:
                robot.wait(0.02)
    robot.reset_degrees(LEFT)
    robot.reset_degrees(RIGHT)
    robot.reset_timer()
    stamp = 0
    old_left = 0
    old_right = 0
    finish_left = 8
    finish_right = 8
    left = 0
    right = 0
    gap = 0
    reference = 0
    checkpoint = 0
    end_left = 720
    end_right = 720
    first = 0
    # Use a trimmed starting range as well as trimmed moving readings.
    total = 0
    low = 2401
    high = 0
    for tick in range(9):
        if safe:
            gap = robot.distance(EYES, "mm")
            if gap < 600 or gap > 850:
                safe = False
                echo_fault = True
            if robot.button_is("center", "pressed"):
                safe = False
                stopped = True
            low = min(low, gap)
            high = max(high, gap)
            total = total + gap
            if safe:
                robot.wait(0.02)
    if safe:
        first = robot.round((total - low - high) / 7)
    robot.reset_timer()
    a = 0
    b = 0
    c = 0
    d = 0
    mark = 0
    sample = 0
    boundary = 90
    seen = 0
    total = 0
    low = 2401
    high = 0
    while safe and (left < end_left - 1 or right < end_right - 1):
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        now = robot.timer()
        left = 0 - robot.degrees(LEFT)
        right = 0 - robot.degrees(RIGHT)
        if robot.button_is("center", "pressed"):
            stopped = True
            safe = False
        if now > 34:
            safe = False
        if left < -4 or right < -4 or left > end_left + 6 or right > end_right + 6:
            safe = False
        if now - stamp >= 0.35:
            if left < end_left - 1 and left - old_left < 2:
                safe = False
            if right < end_right - 1 and right - old_right < 2:
                safe = False
            stamp = now
            old_left = left
            old_right = right
        demand = now * rate
        gap = robot.distance(EYES, "mm")
        if gap <= 0 or gap > 2400:
            echo_fault = True
            safe = False
        if gap > 0 and gap <= 180:
            at_wall = True
            safe = False
        # Even the slowest indexed 55-degree interval advances over 18 mm.
        # A frozen, receding or implausible echo cannot certify a clear path.
        if safe and reference == 0:
            reference = gap
        if safe and left >= checkpoint + 55:
            if reference - gap < 7 or reference - gap > 65:
                echo_fault = True
                safe = False
            reference = gap
            checkpoint = left
        # Estimate each shared boundary from a centred 200 ms window.
        # Only the display uses this estimate. The wall checks use every raw echo.
        if safe and sample < 5 and demand >= boundary - rate * 0.1:
            if demand <= boundary + rate * 0.1:
                seen = seen + 1
                total = total + gap
                low = min(low, gap)
                high = max(high, gap)
            elif seen < 3:
                safe = False
                echo_fault = True
            else:
                mean_gap = robot.round((total - low - high) / (seen - 2))
                if sample == 0:
                    a = first - mean_gap
                if sample == 1:
                    b = mark - mean_gap
                if sample == 3:
                    c = mark - mean_gap
                if sample == 4:
                    d = mark - mean_gap
                mark = mean_gap
                sample = sample + 1
                boundary = boundary + 90
                if sample == 2:
                    boundary = 360
                seen = 0
                total = 0
                low = 2401
                high = 0
        # Second turn. Convert desired wheel angle into hand angle every 15 degrees.
        if demand > 360:
            phase = demand - 360
            if phase >= 0:
                demand = 360 + 0.0 + (phase - 0) * 14.9 / 15
            if phase >= 15:
                demand = 360 + 14.9 + (phase - 15) * 9.4 / 15
            if phase >= 30:
                demand = 360 + 24.3 + (phase - 30) * 5.7 / 15
            if phase >= 45:
                demand = 360 + 30.0 + (phase - 45) * 4.8 / 15
            if phase >= 60:
                demand = 360 + 34.8 + (phase - 60) * 7.2 / 15
            if phase >= 75:
                demand = 360 + 42.0 + (phase - 75) * 12.6 / 15
            if phase >= 90:
                demand = 360 + 54.6 + (phase - 90) * 18.7 / 15
            if phase >= 105:
                demand = 360 + 73.3 + (phase - 105) * 20.1 / 15
            if phase >= 120:
                demand = 360 + 93.4 + (phase - 120) * 17.2 / 15
            if phase >= 135:
                demand = 360 + 110.6 + (phase - 135) * 13.9 / 15
            if phase >= 150:
                demand = 360 + 124.5 + (phase - 150) * 12.8 / 15
            if phase >= 165:
                demand = 360 + 137.3 + (phase - 165) * 14.9 / 15
            if phase >= 180:
                demand = 360 + 152.2 + (phase - 180) * 19.7 / 15
            if phase >= 195:
                demand = 360 + 171.9 + (phase - 195) * 22.5 / 15
            if phase >= 210:
                demand = 360 + 194.4 + (phase - 210) * 21.2 / 15
            if phase >= 225:
                demand = 360 + 215.6 + (phase - 225) * 17.7 / 15
            if phase >= 240:
                demand = 360 + 233.3 + (phase - 240) * 14.6 / 15
            if phase >= 255:
                demand = 360 + 247.9 + (phase - 255) * 12.3 / 15
            if phase >= 270:
                demand = 360 + 260.2 + (phase - 270) * 10.8 / 15
            if phase >= 285:
                demand = 360 + 271.0 + (phase - 285) * 11.2 / 15
            if phase >= 300:
                demand = 360 + 282.2 + (phase - 300) * 14.7 / 15
            if phase >= 315:
                demand = 360 + 296.9 + (phase - 315) * 20.0 / 15
            if phase >= 330:
                demand = 360 + 316.9 + (phase - 330) * 22.8 / 15
            if phase >= 345:
                demand = 360 + 339.7 + (phase - 345) * 20.3 / 15
        if demand > end_right:
            demand = end_right
        if demand - right > 30 or right - demand > 10:
            safe = False
        left_goal = demand
        if left_goal > end_left:
            left_goal = end_left
        if left_goal - left > 30 or left - left_goal > 10:
            safe = False
        if demand <= end_left:
            if left - right > 9 or right - left > 9:
                safe = False
        power_left = robot.round((left_goal - left) * 3)
        power_right = robot.round((demand - right) * 3)
        # Add power step by step if the last degrees need more to overcome friction.
        if left_goal == end_left and left < end_left - 1:
            if finish_left < 26:
                finish_left = finish_left + 2
            if power_left < finish_left:
                power_left = finish_left
        else:
            finish_left = 8
        if (demand == end_right or demand == 360) and right < demand - 1:
            if finish_right < 26:
                finish_right = finish_right + 2
            if power_right < finish_right:
                power_right = finish_right
        else:
            finish_right = 8
        if power_left > 40:
            power_left = 40
        if power_right > 40:
            power_right = 40
        if safe and left < end_left - 1 and power_left > 0:
            robot.motor_power(LEFT, 0 - power_left)
        else:
            robot.motor_stop(LEFT)
        if safe and right < end_right - 1 and power_right > 0:
            robot.motor_power(RIGHT, 0 - power_right)
        else:
            robot.motor_stop(RIGHT)
        robot.wait(0.02)
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)
    if safe:
        for tick in range(10):
            robot.wait(0.02)
            if robot.button_is("center", "pressed"):
                stopped = True
                safe = False
            left = 0 - robot.degrees(LEFT)
            right = 0 - robot.degrees(RIGHT)
            if left < end_left - 2 or left > end_left + 6 or right < end_right - 2 or right > end_right + 6:
                safe = False
    robot.clear()
    if not ports_ok:
        robot.write("Two motor ports")
    elif stopped:
        robot.write("Operator stop")
    elif echo_fault:
        robot.write("Check echo/range")
    elif at_wall:
        robot.write("Wall mm")
        robot.write(gap, 2)
    elif not safe:
        robot.write("Drive fault")
    elif sample == 5:
        robot.write("Even hand mm")
        robot.write(a, 2)
        robot.write(b, 3)
        robot.write("Even wheel mm", 4)
        robot.write(c, 5)
        robot.write(d, 6)
    robot.wait(5)


if __name__ == "__main__":
    lesson.run()
