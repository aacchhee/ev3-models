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
    missed = 0
    opening = 0
    trim = 0.026
    testing = 0
    probe = 0
    centred = 0
    while step < 74 and centred == 0 and good == 1:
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
        if step == 31:
            if front < -1 or front > 1:
                good = 0
            hits = 0
        if step >= 63 and abs(front) == 1:
            centred = 1
        previous = rear
        # Do not keep pushing against a missing count. A late motor
        # gets one longer attempt. An uncommanded jump stops both motors.
        change = (front - was) * asked
        if asked == 0:
            if abs(front - was) > 1:
                good = 0
        elif change < 0 or change > 1 + 50 * pulse:
            good = 0
        elif probe > 0:
            # A disconnected counter can look centred. Seek a live reading
            # one degree from zero while rolling. Try a longer pulse only
            # after a miss, then shorten it to avoid rocking past centre.
            if change == 0:
                if probe >= 2:
                    good = 0
            else:
                probe = 0
                trim = pulse - 0.02
                if trim < 0.026:
                    trim = 0.026
        elif change == 0:
            missed += 1
            # One whole degree can hide a short move. Two misses in a row count.
            if missed >= 2:
                good = 0
            pulse = 0.14
            if step < 53 and abs(front) >= 3 and front * asked > 0:
                pulse = 0.11
        else:
            missed = 0
            if change >= 3 and pulse > 0.06:
                # A cold first start can be much slower than later moves.
                if change >= 6:
                    pulse = 0.06
                elif change == 5:
                    pulse = 0.09
                elif change == 4:
                    pulse -= 0.04
                elif pulse <= 0.08:
                    pulse = 0.06
                else:
                    pulse -= 0.01
                if pulse < 0.06:
                    pulse = 0.06
            elif change < 2 and pulse < 0.16:
                pulse += 0.02
        opening -= 1
        if step == 0 or step == 21 or step == 32 or step == 53:
            # A motor may need to start again after each long hold.
            opening = 2
            missed = 0
            pulse = 0.06
        asked = 0
        was = front
        if good == 1:
            if step > 53 and (front == 0 or (testing == 1 and abs(front) > 1)):
                testing = 1
                probe += 1
                pulse = trim
                if probe == 2:
                    pulse = 0.14
                asked = 1
                if front > 1:
                    asked = -1
            elif front < target - 1:
                asked = 1
            elif front > target + 1:
                asked = -1
            if asked == 0:
                robot.wait(0.16)
            else:
                # A long interval can hide an early stop. Check the last
                # 30 ms separately just before steering.
                robot.wait(0.03)
                previous = robot.degrees(DRIVE)
                if rear - previous < 2 or rear - previous > 8:
                    good = 0
                else:
                    robot.motor_at(STEER, pulse, "seconds", 3 * asked)
        step += 1
    if good == 1:
        rear = robot.degrees(DRIVE)
        front = robot.degrees(STEER)
        if previous - rear < 2 or previous - rear > 42 or abs(front) != 1 or centred == 0:
            good = 0
    if step > 0:
        robot.motor_stop(DRIVE)
        robot.motor_stop(STEER)
    if good == 1:
        robot.motor_at(DRIVE, 0.4, "seconds", 13)
        reverse = robot.degrees(DRIVE) - rear
        if reverse < 16 or reverse > 78:
            good = 0
    if good == 1:
        robot.write("Two bends", 2)
    elif step == 0:
        robot.write("Check A B", 2)
    else:
        robot.write("Check wheels", 2)
    robot.wait(3)
