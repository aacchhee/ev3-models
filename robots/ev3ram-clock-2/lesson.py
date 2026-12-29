from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    robot.wait_button('center', 'pressed')
    robot.reset_degrees('AB')
    robot.reset_timer()
    for tick in range(1, 6):
        robot.wait_until((not (robot.timer() < (tick * 10))))
        robot.motor_to('A', (tick * 40), 10)
        robot.motor_to('B', (0 - robot.round((tick * 2.8))), 8)
    robot.motor_stop('AB')


if __name__ == "__main__":
    lesson.run()
