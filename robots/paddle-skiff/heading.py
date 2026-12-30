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
        while count < 25 and stage < 3:
            count += 1
            yaw = robot.angle(GYRO) - zero
            error = yaw - target
            if (error < -2 or error > 2) and yaw == old:
                stuck += 1
            else:
                stuck = 0
            old = yaw
            if yaw < -32 or yaw > 32 or stuck >= 4:
                count = 25
            elif error >= -2 and error <= 2:
                stable += 1
                robot.wait(0.12)
                if stable == 3:
                    stage += 1
                    stable = 0
                    if stage == 1:
                        target = 12
                        robot.write("Turn 12", 2)
                    elif stage == 2:
                        target = 0
                        robot.write("Return", 3)
            else:
                stable = 0
                if error > 5:
                    robot.drive(seconds=0.08, speed=10, turn=200)
                elif error < -5:
                    robot.drive(seconds=0.08, speed=10, turn=-200)
                elif error > 0:
                    robot.drive(seconds=0.05, speed=7, turn=200)
                else:
                    robot.drive(seconds=0.05, speed=7, turn=-200)
                robot.wait(0.12)
    if stage == 3:
        robot.write("Back at zero", 4)
        robot.led("green")
    else:
        robot.write("Check heading", 4)
        robot.led("red")
    robot.wait(3)
