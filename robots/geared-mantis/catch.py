from studio import classroom, ClassroomRobot


JAWS = "A"
WHEELS = "BC"
EYES = 4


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

    # Use a tall card at eye level. The ball is below the beam.
    robot.reset_timer()
    near = False
    while not near and robot.timer() < 8:
        gap = robot.distance(EYES, "mm")
        near = gap >= 50 and gap <= 180
        robot.wait(0.04)
    if near:
        if robot.degrees(JAWS) < 0:
            robot.reset_timer()
            robot.motor_start_at(JAWS, 4)
            while robot.degrees(JAWS) < 0 and robot.timer() < 0.22:
                robot.wait(0.01)
            robot.motor_stop(JAWS)
    robot.motor_stop("ABC")


if __name__ == "__main__":
    lesson.run()
