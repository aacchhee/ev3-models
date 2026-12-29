from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    robot.wait_button('center', 'pressed')
    for _ in range(2):
        if (not robot.pressed(4, 'pressed')):
            robot.motor_at('A', 245, 'degrees', -15)
        if (not robot.pressed(4, 'pressed')):
            robot.motor_at('D', 245, 'degrees', -15)
    robot.motor_stop('AD')


if __name__ == "__main__":
    lesson.run()
