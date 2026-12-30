from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEGS = "B"
    EYES = 4
    SPEED = 30
    NEAR = 35

    # A plus speed walks toward the infrared sensor. The rooster stops while something is near.
    robot.led("orange")
    robot.write("Press centre", 1)
    robot.wait_button("center", "pressed")
    robot.wait_button("center", "released")
    robot.clear()
    robot.write("Centre: stop", 1)
    while robot.button_is("center", "released"):
        if robot.proximity(EYES) < NEAR:
            robot.motor_stop(LEGS)
            robot.led("red")
        else:
            robot.motor_start_at(LEGS, SPEED)
            robot.led("green")
        robot.wait(0.1)
    robot.motor_stop(LEGS)
    robot.led("off")


if __name__ == "__main__":
    lesson.run()
