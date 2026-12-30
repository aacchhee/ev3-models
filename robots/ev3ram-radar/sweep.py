from studio import classroom, ClassroomRobot


HEAD = "A"
RANGE = 4
HALT = 2


@classroom
def lesson(robot: ClassroomRobot):
    # Turn the head by hand so that the sensor looks straight ahead.
    robot.motor_stop(HEAD)
    robot.wait_button("center", "pressed")
    robot.wait_button("center", "released")
    robot.reset_degrees(HEAD)
    robot.clear()
    robot.reset_timer()
    running = True
    index = 0
    while running and index < 15 and robot.timer() < 25:
        goal = -60 + index * 10
        if index == 13:
            goal = 30
        if index == 14:
            goal = 0
        start = robot.timer()
        error = goal - robot.degrees(HEAD)
        sign = 1
        if error < 0:
            sign = -1
        while running and sign * error > 2:
            if robot.pressed(HALT) or robot.button_is("center") or abs(robot.degrees(HEAD)) > 68 or robot.timer() - start > 2:
                running = False
            else:
                robot.motor_power(HEAD, 14 * sign)
                robot.wait(0.015)
                error = goal - robot.degrees(HEAD)
        robot.motor_stop(HEAD)
        robot.wait(0.13)
        angle = robot.degrees(HEAD)
        if abs(angle - goal) > 8 or robot.pressed(HALT):
            running = False
        if running and index < 13:
            cm = robot.distance(RANGE, "cm")
            if cm >= 3 and cm < 250:
                radius = min(110, cm)
                # Plus degrees turn the head to your left.
                x = round(89 - radius * robot.math("sin", angle) * 0.85)
                y = round(124 - radius * robot.math("cos", angle))
                robot.line(89, 124, x, y)
        index = index + 1
    robot.motor_stop(HEAD)
    if not running:
        robot.write("Recenter", 1)
    # Time to look at the picture.
    robot.wait(10)


if __name__ == "__main__":
    lesson.run()
