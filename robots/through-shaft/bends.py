from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    STEER = "A"
    DRIVE = "B"
    robot.write("Straight first", 1)
    robot.wait(1)
    robot.reset_degrees(STEER)
    robot.reset_degrees(DRIVE)
    robot.motor_brake(STEER, "hold")
    robot.motor_start_at(DRIVE, -13)
    robot.wait(0.18)
    previous = 0
    step = 0
    good = 1
    hits = 0
    while step < 64 and good == 1:
        rear = robot.degrees(DRIVE)
        front = robot.degrees(STEER)
        target = 0
        if step < 21:
            target = 8
        elif step >= 32 and step < 53:
            target = -8
        if previous - rear < 2 or previous - rear > 42:
            good = 0
        if front < -11 or front > 11:
            good = 0
        if front >= target - 1 and front <= target + 1:
            hits += 1
        if step == 20 or step == 52:
            if hits < 12:
                good = 0
            hits = 0
        if step == 31 or step == 63:
            if front < -1 or front > 1:
                good = 0
            hits = 0
        previous = rear
        if good == 1:
            if front < target - 1:
                robot.motor_at(STEER, 0.06, "seconds", 3)
            elif front > target + 1:
                robot.motor_at(STEER, 0.06, "seconds", -3)
            else:
                robot.wait(0.16)
        step += 1
    robot.motor_stop(DRIVE)
    robot.motor_stop(STEER)
    if good == 1:
        robot.motor_at(DRIVE, 0.4, "seconds", 13)
        robot.write("Two bends", 2)
    else:
        robot.write("Check wheels", 2)
    robot.wait(3)
