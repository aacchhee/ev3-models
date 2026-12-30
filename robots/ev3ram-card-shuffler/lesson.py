from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    robot.wait_button('center', 'pressed')
    held = False
    for _ in range(2):
        # One sample before each turn. A long press skips just the first one.
        down = robot.pressed(4, 'pressed')
        if held or not down:
            robot.motor_at('A', 245, 'degrees', -15)
        held = down
        down = robot.pressed(4, 'pressed')
        if held or not down:
            robot.motor_at('D', 245, 'degrees', -15)
        held = down
    robot.motor_stop('AD')


if __name__ == "__main__":
    lesson.run()
