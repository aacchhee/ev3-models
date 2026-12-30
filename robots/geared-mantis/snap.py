from studio import classroom, ClassroomRobot


JAWS = "A"
RIGHT = "B"
LEFT = "C"


@classroom
def lesson(robot: ClassroomRobot):
    # Start with the right arm straight ahead and the pads empty.
    robot.reset_degrees(JAWS)
    robot.reset_timer()
    robot.motor_start_at(JAWS, -4)
    while robot.degrees(JAWS) > -8 and robot.timer() < 0.45:
        robot.wait(0.01)
    robot.motor_stop(JAWS)
    angle = robot.degrees(JAWS)
    ok = angle >= -11 and angle <= -8
    if ok:
        robot.reset_degrees(LEFT)
        robot.reset_degrees(RIGHT)
        robot.reset_timer()
        robot.motor_start_at(LEFT, 10)
        robot.motor_start_at(RIGHT, 10)
        left = 0
        right = 0
        while ok and left < 102 and right < 102 and robot.timer() < 2.2:
            robot.wait(0.02)
            left = robot.degrees(LEFT)
            right = robot.degrees(RIGHT)
            ok = left >= 0 and right >= 0 and abs(left - right) <= 6
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        if ok:
            ok = left >= 96 and right >= 96
    if ok:
        robot.reset_timer()
        robot.motor_start_at(JAWS, 3)
        while robot.degrees(JAWS) < 0 and robot.timer() < 0.45:
            robot.wait(0.01)
        robot.motor_stop(JAWS)
        angle = robot.degrees(JAWS)
    robot.motor_stop(JAWS)
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)


if __name__ == "__main__":
    lesson.run()
