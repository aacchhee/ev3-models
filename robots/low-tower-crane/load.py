from studio import classroom, ClassroomRobot


JAW = "A"
ARM = "D"


@classroom
def lesson(robot: ClassroomRobot):
    # Begin empty, with two wheels, arm level and red jaw hanging down.
    ready = True
    robot.clear()
    robot.write("Stand clear", 1)

    # Approach gently. A missing stop cancels the rest of the run.
    if ready:
        robot.reset_degrees(JAW)
        robot.reset_timer()
        still = 0
        robot.motor_start_at(JAW, -5)
        while still < 2 and abs(robot.degrees(JAW)) < 46 and robot.timer() < 1.25:
            before = robot.degrees(JAW)
            robot.wait(0.08)
            if abs(robot.degrees(JAW) - before) < 1:
                still = still + 1
            else:
                still = 0
        robot.motor_stop(JAW)
        ready = still == 2
        robot.reset_degrees(JAW)

    if ready and robot.degrees(JAW) < 38:
        robot.reset_timer()
        moving = True
        robot.motor_start_at(JAW, 5)
        while moving and robot.degrees(JAW) < 38 and robot.timer() < 0.95:
            previous = robot.degrees(JAW)
            robot.wait(0.04)
            # A motor needs a moment to start. After that, no turning means something blocks it.
            moving = robot.timer() < 0.3 or robot.degrees(JAW) != previous
        robot.motor_stop(JAW)
        ready = abs(robot.degrees(JAW) - 38) <= 5

    # Approach gently. A missing stop cancels the rest of the run.
    if ready:
        robot.reset_degrees(ARM)
        robot.reset_timer()
        still = 0
        robot.motor_start_at(ARM, 6)
        while still < 2 and abs(robot.degrees(ARM)) < 65 and robot.timer() < 1.65:
            before = robot.degrees(ARM)
            robot.wait(0.08)
            if abs(robot.degrees(ARM) - before) < 1:
                still = still + 1
            else:
                still = 0
        robot.motor_stop(ARM)
        ready = still == 2 and robot.degrees(ARM) >= 34
        if ready:
            robot.reset_degrees(ARM)

    if ready and robot.degrees(ARM) > -21:
        robot.reset_timer()
        moving = True
        robot.motor_start_at(ARM, -7)
        while moving and robot.degrees(ARM) > -21 and robot.timer() < 0.55:
            previous = robot.degrees(ARM)
            robot.wait(0.04)
            moving = robot.timer() < 0.3 or robot.degrees(ARM) != previous
        robot.motor_stop(ARM)
        ready = abs(robot.degrees(ARM) - -21) <= 5

    if ready:
        robot.clear()
        robot.write("Up to load", 1)
        robot.reset_timer()
        while robot.button_is("up", "released") and robot.timer() < 12:
            robot.wait(0.05)
        ready = robot.button_is("up", "pressed")

    # Grip a soft paper handle. Brake on contact, never keep pushing.
    if ready:
        robot.clear()
        robot.write("Lifting", 1)
        robot.wait(0.6)
        robot.reset_timer()
        moving = True
        robot.motor_start_at(JAW, -5)
        while moving and robot.degrees(JAW) > 2 and robot.timer() < 0.95:
            previous = robot.degrees(JAW)
            robot.wait(0.04)
            moving = robot.timer() < 0.3 or robot.degrees(JAW) < previous
        robot.motor_stop(JAW)
        ready = robot.degrees(JAW) <= 16

    if ready and robot.degrees(ARM) > -55:
        robot.reset_timer()
        moving = True
        robot.motor_start_at(ARM, -7)
        while moving and robot.degrees(ARM) > -55 and robot.timer() < 0.9:
            previous = robot.degrees(ARM)
            robot.wait(0.04)
            moving = robot.timer() < 0.3 or robot.degrees(ARM) != previous
        robot.motor_stop(ARM)
        ready = abs(robot.degrees(ARM) - -55) <= 5

    if ready:
        robot.clear()
        robot.write("Down to unload", 1)
        robot.reset_timer()
        while robot.button_is("down", "released") and robot.timer() < 12:
            robot.wait(0.05)
        ready = robot.button_is("down", "pressed")

    if ready and robot.degrees(JAW) < 38:
        robot.reset_timer()
        moving = True
        robot.motor_start_at(JAW, 5)
        while moving and robot.degrees(JAW) < 38 and robot.timer() < 1.05:
            previous = robot.degrees(JAW)
            robot.wait(0.04)
            moving = robot.timer() < 0.3 or robot.degrees(JAW) != previous
        robot.motor_stop(JAW)
        ready = abs(robot.degrees(JAW) - 38) <= 5

    if ready:
        robot.clear()
        robot.write("Unloaded", 1)
        robot.wait(1)
    robot.motor_stop(JAW)
    robot.motor_stop(ARM)


if __name__ == "__main__":
    lesson.run()
