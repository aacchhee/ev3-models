# SPDX-License-Identifier: GPL-3.0-or-later
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    DRIVE = "B"
    GYRO = 1
    RANGE = 2
    HALT = 3
    rate = 42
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
    gap = 0
    wall = False
    sample = 0
    next_mark = 0
    start_gap = 0
    cycles = 5
    target = cycles * 360
    if cycles < 1 or cycles > 5 or rate < 30 or rate > 45:
        safe = False
    position = 0
    stamp = 0
    previous = 0
    finish = 0
    robot.reset_timer()
    while safe and robot.timer() < 1:
        if robot.pressed(HALT) or robot.button_is("center", "pressed"):
            safe = False
        robot.wait(0.02)
    robot.reset_degrees(DRIVE)
    robot.reset_timer()
    while safe and position < target - 1:
        now = robot.timer()
        position = robot.degrees(DRIVE)
        if now > 62 or position < -4 or position > 1805:
            safe = False
        if robot.pressed(HALT) or robot.button_is("center", "pressed"):
            robot.motor_stop(DRIVE)
            safe = False
        # A stop request goes straight to the brake, without another sensor read.
        if safe:
            gap = robot.distance(RANGE, "mm")
            if gap < 30 or gap > 2400:
                safe = False
            if safe and gap < 180:
                wall = True
                safe = False
            # A slow false echo can still pass the half-turn change check.
            # Budget 0.36 mm per degree and retain room in front of the eyes.
            if safe and start_gap == 0:
                # Keep the measured setup as a second, independent ceiling.
                start_gap = min(gap, 400)
            if safe and position * 0.36 + 110 >= start_gap:
                safe = False
            if safe and position >= next_mark:
                if next_mark > 0 and sample - gap < 12:
                    safe = False
                sample = gap
                next_mark = position + 180
        if now - stamp > 0.5:
            if position - previous < 4:
                safe = False
            previous = position
            stamp = now
        expected = now * rate
        if expected > target:
            expected = target
        duty = robot.round((expected - position) * 3)
        if expected == target and position < target - 1:
            if finish < 28:
                finish = finish + 2
            if duty < finish:
                duty = finish
        if duty > 48:
            duty = 48
        if safe and position < target - 1:
            if duty > 0:
                robot.motor_power(DRIVE, duty)
            else:
                robot.motor_stop(DRIVE)
            robot.wait(0.02)
    robot.motor_stop(DRIVE)
    if wall:
        robot.write("Wall mm", 2)
        robot.write(gap, 3)
    else:
        if safe:
            robot.write("Turn limit", 2)
        else:
            robot.write("Check stop/echo", 2)
    robot.wait(3)


if __name__ == "__main__":
    lesson.run()
