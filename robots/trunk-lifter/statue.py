from studio import classroom, ClassroomRobot


EARS = "A"
TRUNK = "B"
EYES = 4


@classroom
def lesson(robot: ClassroomRobot):
    # Before every start, set the trunk rails level and both ears upright.
    robot.reset_degrees(TRUNK)
    robot.reset_degrees(EARS)
    # Compare two successive echoes with the first valid distance.
    robot.reset_timer()
    reference = 0
    changed = 0
    while changed < 2 and robot.timer() < 12:
        gap = robot.distance(EYES, "mm")
        if gap >= 70 and gap <= 1000:
            if reference == 0:
                reference = gap
            if abs(reference - gap) >= 50:
                changed = changed + 1
            else:
                changed = 0
        else:
            changed = 0
        robot.wait(0.10)
    ready = changed == 2

    if ready and robot.degrees(EARS) > -22:
        robot.reset_timer()
        moving = True
        robot.motor_start_at(EARS, -6)
        while moving and robot.degrees(EARS) > -22 and robot.timer() < 1.20:
            before = robot.degrees(EARS)
            robot.wait(0.04)
            # A motor needs a moment to start. After that, no turning means something blocks it.
            moving = robot.timer() < 0.3 or robot.degrees(EARS) < before
        robot.motor_stop(EARS)
        ready = abs(robot.degrees(EARS) - -22) <= 4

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

    if ready and robot.degrees(TRUNK) > -16:
        robot.reset_timer()
        moving = True
        robot.motor_start_at(TRUNK, -5)
        while moving and robot.degrees(TRUNK) > -16 and robot.timer() < 1.20:
            before = robot.degrees(TRUNK)
            robot.wait(0.04)
            moving = robot.timer() < 0.3 or robot.degrees(TRUNK) < before
        robot.motor_stop(TRUNK)
        ready = abs(robot.degrees(TRUNK) - -16) <= 4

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
