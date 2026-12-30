from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    SCREEN = "B"
    OTHER = "C"

    # Put equal 22 mm platforms under both pairs of shoes. Set both links
    # 16 degrees below the beam. The limit at each end must still be free.
    robot.write("Check platforms", 1)
    robot.write("Set both legs", 2)
    robot.write("Press centre", 3)
    robot.wait_button("center", "pressed")
    robot.wait_button("center", "released")
    robot.reset_degrees(SCREEN)
    robot.reset_degrees(OTHER)
    for cycle in range(5):
        robot.motor_to(SCREEN, 32, 10)
        robot.wait(0.2)
        robot.motor_to(SCREEN, 0, 10)
        robot.wait(0.4)
        robot.motor_to(OTHER, 32, 10)
        robot.wait(0.2)
        robot.motor_to(OTHER, 0, 10)
        robot.wait(0.4)
    robot.motor_stop(SCREEN)
    robot.motor_stop(OTHER)


if __name__ == "__main__":
    lesson.run()
