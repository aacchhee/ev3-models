from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "B"
    RIGHT = "C"
    HEAD = "A"
    TIMES = 4

    # Set the head level and both hind legs alike before you start.
    # A plus angle on A lifts the nose. A plus speed on B and C pushes toward the head.
    robot.wheels(LEFT, RIGHT)
    robot.led("orange")
    robot.write("Press centre", 1)
    robot.wait_button("center", "pressed")
    robot.wait_button("center", "released")
    robot.led("green")
    robot.reset_degrees(HEAD)
    for _ in range(TIMES):
        robot.motor_to(HEAD, 20, 15)
        robot.motor_to(HEAD, -20, 15)
        robot.motor_to(HEAD, 0, 15)
        robot.drive(0, 20, "degrees", 15)
        robot.drive(0, 20, "degrees", -15)
        robot.wait(0.3)
    robot.motor_stop(HEAD)
    robot.led("off")


if __name__ == "__main__":
    lesson.run()
