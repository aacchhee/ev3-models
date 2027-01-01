from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "B"
    RIGHT = "C"
    GYRO = 2
    robot.wheels(LEFT, RIGHT, "turned")
    robot.write("Keep still", 1)
    robot.wait(1)
    # Check the entire stationary interval, including any swing back to zero.
    zero = robot.angle(GYRO)
    low = zero
    high = zero
    samples = 0
    while samples < 10:
        robot.wait(0.5)
        zero = robot.angle(GYRO)
        if zero < low:
            low = zero
        if zero > high:
            high = zero
        samples += 1
    stage = 0
    if high - low <= 1:
        target = 0
        stable = 0
        count = 0
        old = 0
        stuck = 0
        best = 99
        stale = 0
        left = robot.degrees(LEFT)
        right = robot.degrees(RIGHT)
        # A motor may start late. Lengthen the pulse until the skiff turns.
        extra = 0
        while count < 34 and stage < 3:
            count += 1
            yaw = robot.angle(GYRO) - zero
            error = yaw - target
            if (error < -2 or error > 2) and yaw == old:
                stuck += 1
                if extra < 0.2:
                    extra += 0.04
            else:
                stuck = 0
            old = yaw
            # A flickering gyro is not evidence of a turn. Compare the
            # requested correction with both actual shaft displacements.
            if abs(error) <= 2 or abs(error) <= best - 2:
                best = abs(error)
                stale = 0
                left = robot.degrees(LEFT)
                right = robot.degrees(RIGHT)
            else:
                stale += 1
            if (abs(yaw) > 32 or stale >= 6 or abs(error) > best + 3 or
                    abs(robot.degrees(LEFT) - left) >= 16 or abs(robot.degrees(RIGHT) - right) >= 16):
                count = 34
            elif error >= -2 and error <= 2:
                stable += 1
                best = 99
                robot.wait(0.12)
                if stable == 3:
                    stage += 1
                    stable = 0
                    old = 99
                    best = 99
                    if stage == 1:
                        target = 12
                        robot.write("Turn 12", 2)
                    elif stage == 2:
                        target = 0
                        robot.write("Return", 3)
            else:
                stable = 0
                if error > 5:
                    robot.drive(seconds=0.08 + extra, speed=10, turn=200)
                elif error < -5:
                    robot.drive(seconds=0.08 + extra, speed=10, turn=-200)
                elif error > 0:
                    robot.drive(seconds=0.05 + extra, speed=7, turn=200)
                else:
                    robot.drive(seconds=0.05 + extra, speed=7, turn=-200)
                robot.wait(0.12)
    if stage == 3:
        robot.write("Back at zero", 4)
        robot.led("green")
    else:
        robot.write("Check heading", 4)
        robot.led("red")
    robot.wait(3)
