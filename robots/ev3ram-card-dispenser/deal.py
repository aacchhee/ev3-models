from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    BASE = "C"
    ROLLERS = "D"
    CARD = 1
    SKIP = 2

    # Start with the chute straight ahead. Never wind the cables around the base.
    robot.clear()
    robot.write("Centre the chute", 1)
    robot.write("Load two cards", 2)
    robot.write("Press centre", 3)
    robot.wait_button("center", "pressed")
    robot.reset_degrees(BASE)
    robot.reset_degrees(ROLLERS)
    robot.clear()
    robot.write("Light below card", 1)
    # Two absolute targets keep the chute within eight degrees of centre.
    angle = -8
    feed = 0
    for player in range(2):
        robot.motor_to(BASE, angle, 5)
        robot.wait(0.3)
        robot.write(robot.reflection(CARD), 2)
        # Hold the touch sensor to skip a feed.
        if robot.pressed(SKIP, "released"):
            feed = feed - 245
            robot.motor_to(ROLLERS, feed, 10)
            robot.wait(0.8)
        robot.wait(0.4)
        angle = 8
    robot.motor_to(BASE, 0, 5)
    robot.motor_stop(ROLLERS)
    robot.motor_stop(BASE)


if __name__ == "__main__":
    lesson.run()
