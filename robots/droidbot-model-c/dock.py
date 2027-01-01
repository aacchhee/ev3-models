from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT_WHEEL = "B"
    RIGHT_WHEEL = "C"
    LEFT_SOCKET = "D"
    RIGHT_SOCKET = "A"
    LEFT_FLOOR = 1
    RIGHT_FLOOR = 3
    GYRO = 2
    BUMPER = 4

    # Set a tested, non-slip carton 5 cm ahead on a level floor (see PYTHON.md).
    # Leave the two red tool sockets empty.
    robot.wheels(LEFT_WHEEL, RIGHT_WHEEL)
    if (len(LEFT_SOCKET) != 1 or len(RIGHT_SOCKET) != 1 or
            LEFT_WHEEL == RIGHT_WHEEL or LEFT_SOCKET == RIGHT_SOCKET or
            LEFT_SOCKET == LEFT_WHEEL or LEFT_SOCKET == RIGHT_WHEEL or
            RIGHT_SOCKET == LEFT_WHEEL or RIGHT_SOCKET == RIGHT_WHEEL):
        robot.write("Check motors", 1)
        robot.stop("exit program")
    if (LEFT_FLOOR == RIGHT_FLOOR or GYRO == BUMPER or
            LEFT_FLOOR == GYRO or LEFT_FLOOR == BUMPER or
            RIGHT_FLOOR == GYRO or RIGHT_FLOOR == BUMPER):
        robot.write("Check sensors", 1)
        robot.stop("exit program")
    robot.write("Press center", 1)
    ready = robot.pressed(BUMPER, "released")
    robot.wait_button("center", "pressed")
    robot.wait_button("center", "released")
    robot.reset_angle(GYRO)
    robot.wait(0.5)
    robot.clear()
    if not ready or robot.pressed(BUMPER, "pressed"):
        robot.write("Check bumper", 1)
    else:
        # Raw B/C speeds. Stop short of the mark, then creep about 1 mm per check.
        hit = False
        early = False
        for step in range(26):
            if not hit:
                if robot.pressed(BUMPER, "pressed"):
                    hit = True
                    if step <= 15:
                        early = True
                elif step < 8:
                    robot.drive(0, 10, "degrees", -10)
                else:
                    robot.drive(0, 2, "degrees", -6)
        robot.stop_moving()
        # Read again even when the last step used up the distance allowance.
        # At 94 degrees the wheels have covered only 46 mm of a 49–51 mm gap.
        if not hit:
            hit = robot.pressed(BUMPER, "pressed")
        if hit and not early:
            robot.wait(0.08)
            if not robot.pressed(BUMPER, "pressed"):
                early = True
        if early:
            robot.write("Check bumper", 1)
        elif hit:
            robot.drive(0, 24, "degrees", 10)
            robot.stop_moving()
            released = robot.pressed(BUMPER, "released")
            robot.wait(0.15)
            if released and robot.pressed(BUMPER, "released"):
                robot.motor_at(LEFT_SOCKET, 45, "degrees", 10)
                if robot.pressed(BUMPER, "released"):
                    robot.motor_at(RIGHT_SOCKET, 45, "degrees", -10)
                    robot.write("Docked", 1)
                else:
                    robot.write("Check bumper", 1)
            else:
                robot.write("Check bumper", 1)
        else:
            robot.write("Limit", 1)
    robot.write(robot.reflection(LEFT_FLOOR), 2)
    robot.write(robot.reflection(RIGHT_FLOOR), 3)
    robot.write(robot.angle(GYRO), 4)
