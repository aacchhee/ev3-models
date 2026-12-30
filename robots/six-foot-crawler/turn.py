from studio import classroom, ClassroomRobot


LEFT = "C"
RIGHT = "B"
FORWARD = -15
EYES = 4


@classroom
def lesson(robot: ClassroomRobot):
    # The 40-tooth driver reverses the two 24-tooth cranks.
    # 216 motor degrees give one complete foot cycle towards the eyes.
    clear = True
    gap = robot.distance(EYES, "mm")
    if gap > 160 and gap < 2550:
        robot.reset_degrees(LEFT)
        robot.reset_degrees(RIGHT)
        robot.reset_timer()
        robot.motor_start_at(LEFT, FORWARD)
        robot.motor_start_at(RIGHT, FORWARD)
        while clear and robot.degrees(LEFT) > -648 and robot.degrees(RIGHT) > -648 and robot.timer() < 5.3 and gap > 160 and gap < 2550:
            leftBefore = robot.degrees(LEFT)
            rightBefore = robot.degrees(RIGHT)
            robot.wait(0.06)
            # A motor needs a moment to start. After that, no turning means something blocks it.
            clear = robot.timer() < 0.3 or (robot.degrees(LEFT) < leftBefore and robot.degrees(RIGHT) < rightBefore)
            gap = robot.distance(EYES, "mm")
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)

    # An invalid reading or a stalled leg stops the run.
    if clear and gap > 0 and gap <= 160:
        robot.wait(0.3)
        robot.reset_degrees(LEFT)
        robot.reset_timer()
        robot.motor_start_at(LEFT, FORWARD)
        while clear and robot.degrees(LEFT) > -432 and robot.timer() < 3.7:
            leftBefore = robot.degrees(LEFT)
            robot.wait(0.06)
            clear = robot.timer() < 0.3 or robot.degrees(LEFT) < leftBefore
        robot.motor_stop(LEFT)
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)


if __name__ == "__main__":
    lesson.run()
