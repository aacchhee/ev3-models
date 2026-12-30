from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    # Start with all three targets down. C lifts the one next to the EV3, A the middle one, B the last one.
    # Tap each target with the mallet before it goes down again.
    robot.wait_button('center', 'pressed')
    for _ in range(10):
        robot.wait(1)
        target = robot.random(1, 3)
        if target == 1:
            robot.motor_at('C', 25, 'degrees', 20)
            robot.wait(1)
            robot.motor_at('C', 25, 'degrees', -20)
        elif target == 2:
            robot.motor_at('A', 90, 'degrees', 40)
            robot.wait(1)
            robot.motor_at('A', 90, 'degrees', -40)
        else:
            robot.motor_at('B', 25, 'degrees', 20)
            robot.wait(1)
            robot.motor_at('B', 25, 'degrees', -20)
    robot.motor_stop('ABC')


if __name__ == "__main__":
    lesson.run()
