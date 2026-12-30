from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "B"
    RIGHT = "C"
    JAW = "A"
    EYES = 4
    SPEED = 20

    # Set the two outer cranks in opposite directions and close the jaw before you start.
    # A minus speed walks toward the head. A minus angle lowers the jaw.
    robot.wheels(LEFT, RIGHT)
    robot.reset_degrees(JAW)
    robot.led("green")
    robot.write("Centre: stop", 1)
    robot.wait_button("center", "released")
    before = 0
    while robot.button_is("center", "released"):
        key = robot.remote(EYES, 1)
        left = 0
        right = 0
        if key == 1 or key == 5 or key == 6:
            left = 0 - SPEED
        if key == 2 or key == 7 or key == 8:
            left = SPEED
        if key == 3 or key == 5 or key == 7:
            right = 0 - SPEED
        if key == 4 or key == 6 or key == 8:
            right = SPEED
        if left == 0 and right == 0:
            robot.stop_moving()
        else:
            robot.start_tank(left, right)
        # The beacon button holds the jaw open.
        if key == 9 and before != 9:
            robot.motor_to(JAW, -45, 15)
        if key != 9 and before == 9:
            robot.motor_to(JAW, 0, 15)
        before = key
        robot.wait(0.05)
    robot.stop_moving()
    if before == 9:
        robot.motor_to(JAW, 0, 15)
    robot.motor_stop(JAW)
    robot.led("off")


if __name__ == "__main__":
    lesson.run()
