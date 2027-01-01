# SPDX-License-Identifier: GPL-3.0-or-later
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "A"
    RIGHT = "D"
    TABLE = "C"
    # Set both crank pins one hole forward, parallel to the rails. Whole turns from 1 to 7.
    left = robot.random(1, 7)
    right = robot.random(1, 7)
    table = robot.random(1, 7)
    rate = 90
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)
    robot.motor_stop(TABLE)
    robot.clear()
    safe = True
    if LEFT == RIGHT or LEFT == TABLE or RIGHT == TABLE:
        safe = False
    if left < 1 or right < 1 or table < 1 or left > 7 or right > 7 or table > 7:
        safe = False
    if left != robot.round(left) or right != robot.round(right) or table != robot.round(table):
        safe = False
    if rate < 70 or rate > 105:
        safe = False
    if safe:
        # Stop after the first common return to the starting angles.
        divisor = 1
        trial = 2
        while trial <= 7:
            if left % trial == 0 and right % trial == 0 and table % trial == 0:
                divisor = trial
            trial = trial + 1
        left = left / divisor
        right = right / divisor
        table = table / divisor
        fastest = max(left, right)
        fastest = max(fastest, table)
        robot.write("Left", 1)
        robot.write(left, 2)
        robot.write("Right", 4)
        robot.write(right, 5)
        robot.write("Table", 7)
        robot.write(table, 8)
        # Forward circle intersection in pitches. Rotate back into the paper frame.
        last_x = 114
        last_y = 31
        sample = 1
        while sample <= 420 and safe:
            phase = 360 * sample / 420
            ax = robot.math("sin", left * phase)
            az = robot.math("cos", left * phase)
            dx = 12 - robot.math("sin", right * phase) - ax
            dz = robot.math("cos", right * phase) - az
            k = robot.math("sqrt", 100 / (dx * dx + dz * dz) - 0.25)
            ux = (0.5 * dx - k * dz) / 10
            uz = (0.5 * dz + k * dx) / 10
            px = ax + 13 * ux - uz - 7
            pz = az + 13 * uz + ux - 11
            c = robot.math("cos", table * phase)
            s = robot.math("sin", table * phase)
            x = robot.round(114 + 24 * (px * c - pz * s))
            y = robot.round(55 - 24 * (px * s + pz * c))
            robot.line(last_x, last_y, x, y)
            last_x = x
            last_y = y
            sample = sample + 1
            if robot.button_is("center", "pressed"):
                safe = False
    if safe:
        robot.write("Ready? RIGHT", 12)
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
        robot.write("Hold centre to stop")
        robot.reset_degrees(LEFT)
        robot.reset_degrees(RIGHT)
        robot.reset_degrees(TABLE)
        robot.reset_timer()
        phase = 0
        high_a = 0
        high_d = 0
        high_c = 0
        old_a = 0
        old_d = 0
        old_c = 0
        stamp = 0
        done = False
        while safe and not done:
            now = robot.timer()
            a = robot.degrees(LEFT)
            d = robot.degrees(RIGHT)
            c = robot.degrees(TABLE)
            if robot.button_is("center", "pressed") or now > 48:
                safe = False
            # Check each shaft against its own furthest position.
            if a < high_a - 3 or d < high_d - 3 or c < high_c - 3:
                safe = False
            high_a = max(a, high_a)
            high_d = max(d, high_d)
            high_c = max(c, high_c)
            if a > left * 360 + 4 or d > right * 360 + 4 or c > table * 360 + 4:
                safe = False
            # The slowest shaft can delay the other two.
            target = min(360, now * rate / fastest)
            phase = min(target, (a + 10) / left)
            phase = min(phase, (d + 10) / right)
            phase = min(phase, (c + 10) / table)
            if (target - phase) * fastest > 30:
                safe = False
            if now - stamp >= 0.5:
                if a < left * 360 - 1 and a - old_a < 2:
                    safe = False
                if d < right * 360 - 1 and d - old_d < 2:
                    safe = False
                if c < table * 360 - 1 and c - old_c < 2:
                    safe = False
                old_a = a
                old_d = d
                old_c = c
                stamp = now
            done = a >= left * 360 - 1 and d >= right * 360 - 1 and c >= table * 360 - 1
            demand = robot.round(4 * (phase * left - a))
            if demand > 35:
                demand = 35
            if phase == 360 and demand < 10:
                demand = 10
            if safe and demand > 0 and a < left * 360 - 1:
                robot.motor_power(LEFT, demand)
            else:
                robot.motor_stop(LEFT)
            demand = robot.round(4 * (phase * right - d))
            if demand > 35:
                demand = 35
            if phase == 360 and demand < 10:
                demand = 10
            if safe and demand > 0 and d < right * 360 - 1:
                robot.motor_power(RIGHT, demand)
            else:
                robot.motor_stop(RIGHT)
            demand = robot.round(4 * (phase * table - c))
            if demand > 35:
                demand = 35
            if phase == 360 and demand < 10:
                demand = 10
            if safe and demand > 0 and c < table * 360 - 1:
                robot.motor_power(TABLE, demand)
            else:
                robot.motor_stop(TABLE)
            robot.wait(0.02)
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)
    robot.motor_stop(TABLE)
    overrun = False
    # Verify the braked shafts before asking the builder to lift the pen.
    if safe:
        for tick in range(10):
            robot.wait(0.02)
            if robot.button_is("center", "pressed"):
                safe = False
            a = robot.degrees(LEFT)
            d = robot.degrees(RIGHT)
            c = robot.degrees(TABLE)
            if a > left * 360 + 4 or d > right * 360 + 4 or c > table * 360 + 4:
                overrun = True
            if a < high_a - 3 or d < high_d - 3 or c < high_c - 3:
                safe = False
            high_a = max(a, high_a)
            high_d = max(d, high_d)
            high_c = max(c, high_c)
            if a < left * 360 - 1 or a > left * 360 + 4:
                safe = False
            if d < right * 360 - 1 or d > right * 360 + 4:
                safe = False
            if c < table * 360 - 1 or c > table * 360 + 4:
                safe = False
    robot.clear()
    if safe:
        robot.write("Lift pen")
        robot.write("Left", 2)
        robot.write(left, 3)
        robot.write("Right", 5)
        robot.write(right, 6)
        robot.write("Table", 8)
        robot.write(table, 9)
        robot.write("Centre to close", 12)
        while not robot.button_is("center", "pressed"):
            robot.wait(0.05)
    elif overrun:
        robot.write("Check overrun")
    else:
        robot.write("Stopped")
    if not safe:
        robot.wait(5)


if __name__ == "__main__":
    lesson.run()
