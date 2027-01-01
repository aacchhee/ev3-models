from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "B"
    RIGHT = "C"
    FLOOR = 1
    robot.wheels(LEFT, RIGHT)
    # Light the spot before asking the builder to position it.
    sample = robot.reflection(FLOOR)
    robot.write("Black: left", 1)
    robot.wait_button("left", "pressed")
    dark = robot.reflection(FLOOR)
    robot.wait_button("left", "released")
    robot.write("White: right", 2)
    robot.wait_button("right", "pressed")
    light = robot.reflection(FLOOR)
    robot.wait_button("right", "released")
    robot.write(dark, 3)
    robot.write(light, 4)
    if dark >= 0 and light <= 100 and light - dark >= 25:
        robot.write("Edge: up", 5)
        robot.wait_button("up", "pressed")
        robot.wait_button("up", "released")
        robot.reset_timer()
        count = 0
        running = True
        while running and count < 5 and robot.timer() < 3:
            value = robot.reflection(FLOOR)
            if robot.button_is("center") or value < 0 or value > 100:
                running = False
            else:
                # Follow the left edge. A dark reading means turn left.
                turn = round(45 * (2 * value - light - dark) / (light - dark))
                robot.drive(max(-50, min(50, turn)), 20, "degrees", 15)
                count = count + 1
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        robot.write(count, 6)
    else:
        robot.write("Check contrast", 5)
