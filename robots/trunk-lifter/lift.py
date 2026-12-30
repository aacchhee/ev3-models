from studio import classroom, ClassroomRobot


EARS = "A"
TRUNK = "B"
EYES = 4


@classroom
def lesson(robot: ClassroomRobot):
    # Before every start, set the trunk rails level and both ears upright.
    robot.reset_degrees(TRUNK)
    robot.reset_degrees(EARS)
    ready = True
    robot.clear()
    robot.write("Hands clear", 1)
    robot.wait(1.5)

    if ready and robot.degrees(TRUNK) < 18:
        robot.reset_timer()
        moving = True
        robot.motor_start_at(TRUNK, 5)
        while moving and robot.degrees(TRUNK) < 18 and robot.timer() < 1.20:
            before = robot.degrees(TRUNK)
            robot.wait(0.04)
            # A motor needs a moment to start. After that, no turning means something blocks it.
            moving = robot.timer() < 0.3 or robot.degrees(TRUNK) > before
        robot.motor_stop(TRUNK)
        ready = abs(robot.degrees(TRUNK) - 18) <= 4

    if ready and robot.degrees(TRUNK) > -19:
        robot.reset_timer()
        moving = True
        robot.motor_start_at(TRUNK, -5)
        while moving and robot.degrees(TRUNK) > -19 and robot.timer() < 1.20:
            before = robot.degrees(TRUNK)
            robot.wait(0.04)
            moving = robot.timer() < 0.3 or robot.degrees(TRUNK) < before
        robot.motor_stop(TRUNK)
        ready = abs(robot.degrees(TRUNK) - -19) <= 4

    if ready:
        robot.wait(2)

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
