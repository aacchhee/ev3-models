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
        robot.write("Start: up", 5)
        robot.wait_button("up", "pressed")
        robot.wait_button("up", "released")
        robot.reset_timer()
        hits = 0
        moves = 0
        limit = 10
        armed = False
        running = True
        while running and hits < 3 and robot.timer() < 14:
            value = robot.reflection(FLOOR)
            if robot.button_is("center") or value < 0 or value > 100:
                running = False
            else:
                # Stay on the same mark for a second sample. A single
                # white flash must not arm a second count on one stripe.
                # Clear the 20 mm tape before trusting white again.
                # Six 14 degree pulses cover about 32 mm without slip.
                if not armed and (hits == 0 or moves >= 6) and value > dark + (light - dark) * 0.65:
                    robot.wait(0.02)
                    again = robot.reflection(FLOOR)
                    if robot.button_is("center") or again < 0 or again > 100:
                        running = False
                    elif again > dark + (light - dark) * 0.65:
                        armed = True
                elif armed and value < dark + (light - dark) * 0.35:
                    robot.wait(0.02)
                    again = robot.reflection(FLOOR)
                    if robot.button_is("center") or again < 0 or again > 100:
                        running = False
                    elif again < dark + (light - dark) * 0.35 and robot.timer() < 14:
                        hits = hits + 1
                        moves = 0
                        limit = 20
                        robot.beep(660, 0.08)
                        armed = False
                if running and hits < 3:
                    if moves >= limit or robot.timer() >= 14 or robot.button_is("center"):
                        running = False
                    else:
                        robot.drive(0, 14, "degrees", 15)
                        moves = moves + 1
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        if hits == 3:
            robot.write(hits, 6)
        else:
            robot.write("Check stripes", 6)
    else:
        robot.write("Check contrast", 5)
