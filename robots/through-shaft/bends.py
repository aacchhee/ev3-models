from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    STEER = "A"
    DRIVE = "B"
    # Identify the rear shaft by an unpowered roll before enabling either output.
    robot.reset_degrees(STEER)
    robot.reset_degrees(DRIVE)
    robot.write("Back 4 cm", 1)
    robot.wait(5)
    rolled = robot.degrees(DRIVE)
    front = robot.degrees(STEER)
    good = 0
    if rolled >= 45 and rolled <= 135 and front >= -1 and front <= 1:
        robot.write("Stand clear", 1)
        robot.wait(3)
        still = robot.degrees(DRIVE) - rolled
        front = robot.degrees(STEER)
        if still >= -2 and still <= 2 and front >= -1 and front <= 1:
            good = 1
            robot.reset_degrees(DRIVE)
            robot.motor_brake(STEER, "hold")
            robot.motor_start_at(DRIVE, -13)
            robot.wait(0.18)
    previous = 0
    step = 0
    hits = 0
    # A motor may start late. Lengthen the pulse until the wheels turn.
    pulse = 0.06
    asked = 0
    was = 0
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
        if asked != 0 and (front - was) * asked < 1 and pulse < 0.18:
            pulse += 0.03
        elif asked != 0 and (front - was) * asked > 3 and pulse > 0.06:
            pulse -= 0.03
        asked = 0
        was = front
        if good == 1:
            if front < target - 1:
                asked = 1
                robot.motor_at(STEER, pulse, "seconds", 3)
            elif front > target + 1:
                asked = -1
                robot.motor_at(STEER, pulse, "seconds", -3)
            else:
                robot.wait(0.16)
        step += 1
    if good == 1:
        rear = robot.degrees(DRIVE)
        front = robot.degrees(STEER)
        if previous - rear < 2 or previous - rear > 42 or front < -1 or front > 1:
            good = 0
    if step > 0:
        robot.motor_stop(DRIVE)
        robot.motor_stop(STEER)
    if good == 1:
        robot.motor_at(DRIVE, 0.4, "seconds", 13)
        robot.write("Two bends", 2)
    elif step == 0:
        robot.write("Check A B", 2)
    else:
        robot.write("Check wheels", 2)
    robot.wait(3)
