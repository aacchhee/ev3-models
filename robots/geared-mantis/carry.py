from studio import classroom, ClassroomRobot


JAWS = "A"
WHEELS = "BC"
RIGHT = "B"
LEFT = "C"


@classroom
def lesson(robot: ClassroomRobot):
    # The right arm starts straight ahead. Keep fingers away from the gears.
    robot.reset_degrees(JAWS)
    if robot.degrees(JAWS) > -7:
        robot.reset_timer()
        robot.motor_start_at(JAWS, -4)
        while robot.degrees(JAWS) > -7 and robot.timer() < 0.22:
            robot.wait(0.01)
        robot.motor_stop(JAWS)

    # Roll a soft paper ball between the pads and withdraw the paper ramp.
    robot.wait(5)

    if robot.degrees(JAWS) < 0:
        robot.reset_timer()
        robot.motor_start_at(JAWS, 4)
        while robot.degrees(JAWS) < 0 and robot.timer() < 0.22:
            robot.wait(0.01)
        robot.motor_stop(JAWS)

    robot.wait(0.3)
    if robot.degrees(JAWS) >= -2:
        robot.reset_degrees(WHEELS)
        robot.reset_timer()
        robot.motor_start_at(WHEELS, -12)
        while abs(robot.degrees(LEFT)) < 100 and abs(robot.degrees(RIGHT)) < 100 and robot.timer() < 1.6:
            robot.wait(0.02)
        robot.motor_stop(WHEELS)

    if robot.degrees(JAWS) > -7:
        robot.reset_timer()
        robot.motor_start_at(JAWS, -4)
        while robot.degrees(JAWS) > -7 and robot.timer() < 0.22:
            robot.wait(0.01)
        robot.motor_stop(JAWS)

    # Leave the ball behind while the robot backs away.

    robot.reset_degrees(WHEELS)
    robot.reset_timer()
    robot.motor_start_at(WHEELS, -12)
    while abs(robot.degrees(LEFT)) < 100 and abs(robot.degrees(RIGHT)) < 100 and robot.timer() < 1.6:
        robot.wait(0.02)
    robot.motor_stop(WHEELS)

    if robot.degrees(JAWS) < 0:
        robot.reset_timer()
        robot.motor_start_at(JAWS, 4)
        while robot.degrees(JAWS) < 0 and robot.timer() < 0.22:
            robot.wait(0.01)
        robot.motor_stop(JAWS)
    robot.motor_stop("ABC")


if __name__ == "__main__":
    lesson.run()
