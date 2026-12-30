from studio import classroom, ClassroomRobot


JAWS = "A"
RIGHT = "B"
LEFT = "C"
EYES = 4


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
        robot.reset_timer()
        near = False
        while not near and robot.timer() < 8:
            gap = robot.distance(EYES, "mm")
            near = gap >= 50 and gap <= 180
            robot.wait(0.04)
        ok = near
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
