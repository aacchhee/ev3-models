from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "B"
    RIGHT = "C"
    CLAW = "A"
    # Tune only with an empty claw. Repeat the 74 mm reset before every test.
    CLOSE = 40
    TOUCH = 1
    EYES = 4
    robot.wheels(LEFT, RIGHT)
    if CLOSE < 30 or CLOSE > 68 or LEFT == RIGHT or CLAW == LEFT or CLAW == RIGHT or TOUCH == EYES:
        robot.stop("exit program")
    # Set 74 mm with the power off. Approach this mark from the open side.
    # A positive turn closes both jaws. Use the practice sleeve in PYTHON.md.
    robot.led("orange")
    robot.write("74 mm / keys off", 1)
    robot.write("Hold Centre: stop", 2)
    robot.wait_button("center", "released")
    robot.reset_degrees(CLAW)
    robot.reset_timer()
    state = 0
    held = 1
    previous = 0
    target = 0
    safe = 1
    while safe == 1 and robot.button_is("center", "released") and robot.timer() < 120:
        drive = robot.remote(EYES, 1)
        key = robot.remote(EYES, 4)
        contact = robot.pressed(TOUCH, "pressed")
        if abs(robot.degrees(CLAW) - target) > 3:
            safe = 0
        elif state == 0:
            if contact:
                safe = 0
            elif drive == 0 and key == 0:
                state = 1
                held = 0
                robot.led("green")
        elif state == 1 and (contact or key == 1):
            # Brake the tracks before checking for a bounce. An empty test
            # stroke is allowed only at rest. Neither key can keep closing.
            robot.stop_moving()
            previous = 0
            robot.wait(0.03)
            held = 1
            if contact and robot.pressed(TOUCH, "released"):
                safe = 0
            elif not contact and drive != 0:
                safe = 0
            else:
                target = CLOSE
                robot.motor_to(CLAW, target, 12)
                if abs(robot.degrees(CLAW) - target) > 3:
                    safe = 0
                elif contact:
                    state = 2
                else:
                    state = 3
                robot.write("Keys off", 1)
        elif drive == 0 and key == 0:
            robot.stop_moving()
            previous = 0
            held = 0
        elif held == 0 and key == 2 and drive == 0 and (state == 2 or state == 3):
            robot.stop_moving()
            previous = 0
            target = -4
            robot.motor_to(CLAW, target, 12)
            if abs(robot.degrees(CLAW) - target) > 3:
                safe = 0
            state = 4
            held = 1
            robot.write("Back out", 1)
        elif held == 0 and key == 0 and ((state == 1 and (drive == 5 or drive == 8)) or
                (state == 2 and (drive == 8 or drive == 2 or drive == 4)) or
                (state == 4 and drive == 8)):
            # Both tracks must start together for a square approach.
            # Only reverse steering is allowed after the switch has fired.
            speed = 6
            if state == 2:
                speed = 15
            left = 0
            right = 0
            if drive == 5:
                left = speed
                right = speed
            if drive == 2 or drive == 8:
                left = 0 - speed
            if drive == 4 or drive == 8:
                right = 0 - speed
            # One stopped track makes a gentler turn than a spin in place.
            if left * right < 0 or (left == 0 and right == 0):
                robot.stop_moving()
                previous = 0
            elif drive != previous:
                robot.start_tank(left, right)
                previous = drive
        else:
            robot.stop_moving()
            previous = 0
        robot.wait(0.02)
    robot.stop_moving()
    robot.motor_stop(CLAW)
    if safe == 0:
        robot.led("red")
        robot.write("Check gap / switch", 1)
    else:
        robot.led("off")


if __name__ == "__main__":
    lesson.run()
