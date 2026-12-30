from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = 'A'
    RIGHT = 'D'
    SKIP = 4

    robot.wait_button('center', 'pressed')
    held = False
    for _ in range(2):
        # One sample before each turn. A long press skips just the first one.
        down = robot.pressed(SKIP, 'pressed')
        if held or not down:
            robot.motor_at(LEFT, 245, 'degrees', -15)
            robot.wait(0.35)
        held = down
        down = robot.pressed(SKIP, 'pressed')
        if held or not down:
            robot.motor_at(RIGHT, 245, 'degrees', -15)
            robot.wait(0.35)
        held = down
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)


if __name__ == "__main__":
    lesson.run()
