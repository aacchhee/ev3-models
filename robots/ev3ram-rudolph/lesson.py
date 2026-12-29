from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    robot.wait_button('center', 'pressed')
    if (not robot.pressed(1, 'pressed')):
        robot.motor_at('B', 6, 'degrees', 8)
        robot.wait(0.3)
        robot.motor_at('B', 12, 'degrees', -8)
        robot.wait(0.3)
        robot.motor_at('B', 6, 'degrees', 8)
    robot.motor_stop('B')


if __name__ == "__main__":
    lesson.run()
