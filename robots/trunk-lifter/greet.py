from studio import classroom, ClassroomRobot


EARS = "A"
TRUNK = "B"
EYES = 4


@classroom
def lesson(robot: ClassroomRobot):
    # Before every start, set the trunk rails level and both ears upright.
    robot.reset_degrees(TRUNK)
    robot.reset_degrees(EARS)
    ready = False
    robot.reset_timer()
    while not ready and robot.timer() < 10:
        gap = robot.distance(EYES, "mm")
        ready = gap >= 70 and gap <= 250
        robot.wait(0.08)

    if ready and robot.degrees(TRUNK) > -19:
        robot.reset_timer()
        moving = True
        robot.motor_start_at(TRUNK, -5)
        while moving and robot.degrees(TRUNK) > -19 and robot.timer() < 1.20:
            before = robot.degrees(TRUNK)
            robot.wait(0.04)
            # A motor needs a moment to start. After that, no turning means something blocks it.
            moving = robot.timer() < 0.3 or robot.degrees(TRUNK) < before
        robot.motor_stop(TRUNK)
        ready = abs(robot.degrees(TRUNK) - -19) <= 4

    if ready and robot.degrees(EARS) < 22:
        robot.reset_timer()
        moving = True
        robot.motor_start_at(EARS, 6)
        while moving and robot.degrees(EARS) < 22 and robot.timer() < 1.20:
            before = robot.degrees(EARS)
            robot.wait(0.04)
            moving = robot.timer() < 0.3 or robot.degrees(EARS) > before
        robot.motor_stop(EARS)
        ready = abs(robot.degrees(EARS) - 22) <= 4

    if ready and robot.degrees(EARS) > -19:
        robot.reset_timer()
        moving = True
        robot.motor_start_at(EARS, -6)
        while moving and robot.degrees(EARS) > -19 and robot.timer() < 1.20:
            before = robot.degrees(EARS)
            robot.wait(0.04)
            moving = robot.timer() < 0.3 or robot.degrees(EARS) < before
        robot.motor_stop(EARS)
        ready = abs(robot.degrees(EARS) - -19) <= 4

    if ready and robot.degrees(EARS) < 0:
        robot.reset_timer()
        moving = True
        robot.motor_start_at(EARS, 6)
        while moving and robot.degrees(EARS) < 0 and robot.timer() < 1.20:
            before = robot.degrees(EARS)
            robot.wait(0.04)
            moving = robot.timer() < 0.3 or robot.degrees(EARS) > before
        robot.motor_stop(EARS)
        ready = abs(robot.degrees(EARS) - 0) <= 4

    if ready and robot.degrees(TRUNK) < 0:
        robot.reset_timer()
        moving = True
        robot.motor_start_at(TRUNK, 5)
        while moving and robot.degrees(TRUNK) < 0 and robot.timer() < 1.20:
            before = robot.degrees(TRUNK)
            robot.wait(0.04)
            moving = robot.timer() < 0.3 or robot.degrees(TRUNK) > before
        robot.motor_stop(TRUNK)
        ready = abs(robot.degrees(TRUNK) - 0) <= 4
    robot.motor_stop(TRUNK)
    robot.motor_stop(EARS)


if __name__ == "__main__":
    lesson.run()
