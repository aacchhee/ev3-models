from studio import classroom, ClassroomRobot


RIGHT = "B"
LEFT = "C"
TRAVEL = 1080


@classroom
def lesson(robot: ClassroomRobot):
    # The two motors share one axle. Always use the same speed and sign.
    # Three turns give six steps, about 68 mm before slip.
    robot.clear()
    robot.write("Speed 9", 1)
    robot.reset_degrees(RIGHT)
    robot.reset_degrees(LEFT)
    robot.reset_timer()
    moving = True
    robot.motor_start_at(RIGHT, 9)
    robot.motor_start_at(LEFT, 9)
    while moving and robot.degrees(RIGHT) < TRAVEL and robot.degrees(LEFT) < TRAVEL and robot.timer() < 16.0:
        rightBefore = robot.degrees(RIGHT)
        leftBefore = robot.degrees(LEFT)
        robot.wait(0.08)
        # A motor needs a moment to start. After that, no turning means something blocks it.
        moving = robot.timer() < 0.3 or (robot.degrees(RIGHT) > rightBefore and robot.degrees(LEFT) > leftBefore)
        if abs(robot.degrees(LEFT) - robot.degrees(RIGHT)) > 20:
            moving = False
    robot.motor_stop(RIGHT)
    robot.motor_stop(LEFT)

    if moving and robot.degrees(LEFT) >= TRAVEL - 20 and robot.degrees(RIGHT) >= TRAVEL - 20:
        robot.write("Mark beside me", 2)
        robot.wait(5)
        robot.clear()
        robot.write("Speed 12", 1)
        robot.reset_degrees(RIGHT)
        robot.reset_degrees(LEFT)
        robot.reset_timer()
        moving = True
        robot.motor_start_at(RIGHT, 12)
        robot.motor_start_at(LEFT, 12)
        while moving and robot.degrees(RIGHT) < TRAVEL and robot.degrees(LEFT) < TRAVEL and robot.timer() < 12.0:
            rightBefore = robot.degrees(RIGHT)
            leftBefore = robot.degrees(LEFT)
            robot.wait(0.08)
            moving = robot.timer() < 0.3 or (robot.degrees(RIGHT) > rightBefore and robot.degrees(LEFT) > leftBefore)
            if abs(robot.degrees(LEFT) - robot.degrees(RIGHT)) > 20:
                moving = False
        robot.motor_stop(RIGHT)
        robot.motor_stop(LEFT)

if __name__ == "__main__":
    lesson.run()
