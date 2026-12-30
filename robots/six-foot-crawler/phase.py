from studio import classroom, ClassroomRobot


LEFT = "C"
RIGHT = "B"
FORWARD = -15


@classroom
def lesson(robot: ClassroomRobot):
    # The 40-tooth driver reverses the two 24-tooth cranks.
    # 216 motor degrees give one complete foot cycle towards the eyes.
    clear = True
    # Begin with the grey pins on opposite corners, as drawn.
    robot.reset_degrees(LEFT)
    robot.reset_degrees(RIGHT)
    robot.reset_timer()
    robot.motor_start_at(LEFT, FORWARD)
    robot.motor_start_at(RIGHT, FORWARD)
    while clear and robot.degrees(LEFT) > -432 and robot.degrees(RIGHT) > -432 and robot.timer() < 3.7:
        leftBefore = robot.degrees(LEFT)
        rightBefore = robot.degrees(RIGHT)
        robot.wait(0.06)
        # A motor needs a moment to start. After that, no turning means something blocks it.
        clear = robot.timer() < 0.3 or (robot.degrees(LEFT) < leftBefore and robot.degrees(RIGHT) < rightBefore)
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)
    if robot.degrees(LEFT) > -420 or robot.degrees(RIGHT) > -420:
        clear = False

    # Advance just the right pair by half a foot cycle to line them up.

    if clear:
        robot.wait(1.2)
        robot.reset_degrees(RIGHT)
        robot.reset_timer()
        robot.motor_start_at(RIGHT, FORWARD)
        while clear and robot.degrees(RIGHT) > -108 and robot.timer() < 1.1:
            rightBefore = robot.degrees(RIGHT)
            robot.wait(0.06)
            clear = robot.timer() < 0.3 or robot.degrees(RIGHT) < rightBefore
        robot.motor_stop(RIGHT)
        if not (robot.degrees(RIGHT) <= -96):
            clear = False

    # Repeat the same two cycles, this time together.

    if clear:
        robot.wait(1.2)
        robot.reset_degrees(LEFT)
        robot.reset_degrees(RIGHT)
        robot.reset_timer()
        robot.motor_start_at(LEFT, FORWARD)
        robot.motor_start_at(RIGHT, FORWARD)
        while clear and robot.degrees(LEFT) > -432 and robot.degrees(RIGHT) > -432 and robot.timer() < 3.7:
            leftBefore = robot.degrees(LEFT)
            rightBefore = robot.degrees(RIGHT)
            robot.wait(0.06)
            clear = robot.timer() < 0.3 or (robot.degrees(LEFT) < leftBefore and robot.degrees(RIGHT) < rightBefore)
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        if not (robot.degrees(LEFT) <= -420 and robot.degrees(RIGHT) <= -420):
            clear = False

    # Restore the half-turn separation.

    if clear:
        robot.wait(1.2)
        robot.reset_degrees(RIGHT)
        robot.reset_timer()
        robot.motor_start_at(RIGHT, FORWARD)
        while clear and robot.degrees(RIGHT) > -108 and robot.timer() < 1.1:
            rightBefore = robot.degrees(RIGHT)
            robot.wait(0.06)
            clear = robot.timer() < 0.3 or robot.degrees(RIGHT) < rightBefore
        robot.motor_stop(RIGHT)
        if not (robot.degrees(RIGHT) <= -96):
            clear = False
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)


if __name__ == "__main__":
    lesson.run()
