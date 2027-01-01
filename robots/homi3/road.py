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
        robot.write("Red card: down", 5)
        robot.wait_button("down", "pressed")
        robot.wait_button("down", "released")
        if robot.color_is(FLOOR, "red"):
            # Restore the spot so the builder can place it on the edge.
            sample = robot.reflection(FLOOR)
            robot.write("Edge: up", 5)
            robot.wait_button("up", "pressed")
            robot.wait_button("up", "released")
            robot.reset_timer()
            count = 0
            side = 0
            streak = 0
            red = False
            running = True
            while running and count < 90 and robot.timer() < 45:
                red = robot.color_is(FLOOR, "red")
                robot.wait(0.08)
                # Only finish on two red readings at this same position.
                if red:
                    red = robot.color_is(FLOOR, "red")
                    if not red:
                        robot.wait(0.02)
                        red = robot.color_is(FLOOR, "red")
                value = robot.reflection(FLOOR)
                if robot.button_is("center") or value < 0 or value > 100 or robot.timer() >= 45:
                    red = False
                    running = False
                elif red:
                    running = False
                else:
                    # Follow the left edge. A dark reading means turn left.
                    turn = round(45 * (2 * value - light - dark) / (light - dark))
                    current = 0
                    if turn > 34:
                        current = 1
                    if turn < -34:
                        current = -1
                    if current != side or current == 0:
                        streak = 0
                    side = current
                    if current != 0:
                        streak = streak + 1
                    if streak >= 5:
                        running = False
                    else:
                        robot.drive(max(-50, min(50, turn)), 20, "degrees", 15)
                        count = count + 1
            robot.motor_stop(LEFT)
            robot.motor_stop(RIGHT)
            if red:
                robot.write("Red", 6)
            else:
                robot.write("Find edge", 6)
        else:
            robot.motor_stop(LEFT)
            robot.motor_stop(RIGHT)
            robot.write("Check red card", 6)
    else:
        robot.write("Check contrast", 5)
