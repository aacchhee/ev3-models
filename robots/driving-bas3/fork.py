from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "B"
    RIGHT = "C"
    FORK = "A"
    WAY = 1.5
    LIFT = 60

    # Lower the fork until its tips are just above the floor before you start.
    # A plus speed drives the fork first. A plus angle lifts the fork.
    robot.wheels(LEFT, RIGHT)
    robot.led("orange")
    robot.write("Press centre", 1)
    robot.wait_button("center", "pressed")
    robot.wait_button("center", "released")
    robot.led("green")
    robot.reset_degrees(FORK)
    robot.drive(0, WAY, "rotations", 20)
    robot.motor_to(FORK, LIFT, 10)
    robot.wait(0.5)
    robot.drive(0, WAY, "rotations", -20)
    robot.motor_to(FORK, 0, 10)
    robot.motor_stop(FORK)
    robot.led("off")


if __name__ == "__main__":
    lesson.run()
