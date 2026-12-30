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

    # Put both wheels on the floor with the bumper facing a cardboard box.
    # Leave the two red tool sockets empty.
    robot.wheels(LEFT_WHEEL, RIGHT_WHEEL)
    robot.write("Press center", 1)
    robot.wait_button("center", "pressed")
    robot.wait_button("center", "released")
    robot.reset_angle(GYRO)
    robot.wait(0.5)
    robot.clear()
    ready = robot.pressed(BUMPER, "released")
    stopped = False
    for _ in range(16):
        if robot.pressed(BUMPER, "pressed"):
            stopped = True
        if ready and not stopped:
            # With the motors upright, negative power runs toward the bumper.
            robot.drive(0, 12, "degrees", -10)
    robot.stop_moving()
    robot.write(robot.reflection(LEFT_FLOOR), 2)
    robot.write(robot.reflection(RIGHT_FLOOR), 3)
    robot.write(robot.angle(GYRO), 4)
    if not ready:
        robot.write("Check bumper", 1)
    elif stopped or robot.pressed(BUMPER, "pressed"):
        robot.write("Docked", 1)
        robot.drive(0, 36, "degrees", 10)
        robot.motor_at(LEFT_SOCKET, 45, "degrees", 10)
        robot.motor_at(RIGHT_SOCKET, 45, "degrees", -10)
    else:
        robot.write("Limit", 1)
