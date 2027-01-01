# SPDX-License-Identifier: GPL-3.0-or-later
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    DRIVE = "B"
    GYRO = 1
    RANGE = 2
    HALT = 3
    stride_mm = 128
    rate = 32
    robot.motor_stop(DRIVE)
    safe = True
    if GYRO == RANGE or RANGE == HALT or GYRO == HALT:
        safe = False
        robot.write("Separate ports")
    else:
        robot.write("Flat? RIGHT")
        # Require release, a fresh selection and release again.
        arming = 0
        while safe and arming < 3:
            if robot.button_is("center", "pressed") or robot.pressed(HALT):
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
        robot.write("STOP red or OK")
        robot.reset_angle(GYRO)
    peak = 0
    cycles = 2
    target = cycles * 360
    if stride_mm <= 0 or cycles < 1 or cycles > 5 or rate < 30 or rate > 45:
        safe = False
    position = 0
    stamp = 0
    previous = 0
    finish = 0
    robot.reset_timer()
    while safe and robot.timer() < 4:
        if robot.pressed(HALT) or robot.button_is("center", "pressed"):
            safe = False
        robot.wait(0.02)
    if safe:
        zero = robot.angle(GYRO)
        if zero > 1 or zero < -1:
            safe = False
            robot.write("Keep still", 1)
    robot.reset_degrees(DRIVE)
    robot.reset_timer()
    while safe and position < target:
        now = robot.timer()
        position = robot.degrees(DRIVE)
        if now > 62 or position < -4 or position > 1805:
            safe = False
        if robot.pressed(HALT) or robot.button_is("center", "pressed"):
            robot.motor_stop(DRIVE)
            safe = False
        # A stop request goes straight to the brake, without another sensor read.
        if safe:
            slope = robot.angle(GYRO)
            if slope < 0:
                slope = 0 - slope
            if slope > peak:
                peak = slope
            if peak > 6:
                safe = False
        if now - stamp > 0.5:
            if position - previous < 4:
                safe = False
            previous = position
            stamp = now
        expected = now * rate
        if expected > target:
            expected = target
        duty = robot.round((expected - position) * 3)
        if expected == target and position < target:
            if finish < 28:
                finish = finish + 2
            if duty < finish:
                duty = finish
        if duty > 48:
            duty = 48
        if safe and position < target:
            if duty > 0:
                robot.motor_power(DRIVE, duty)
            else:
                robot.motor_stop(DRIVE)
            robot.wait(0.02)
    robot.motor_stop(DRIVE)
    if safe:
        robot.write("Est. mm", 2)
    else:
        robot.write("Stopped mm", 2)
    robot.write(robot.round(position * stride_mm / 360), 3)
    robot.write("Peak deg", 4)
    robot.write(peak, 5)
    robot.wait(25)


if __name__ == "__main__":
    lesson.run()
