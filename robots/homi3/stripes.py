from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "B"
    RIGHT = "C"
    FLOOR = 1
    robot.wheels(LEFT, RIGHT)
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
        armed = False
        running = True
        while running and hits < 3 and robot.timer() < 14:
            value = robot.reflection(FLOOR)
            if robot.button_is("center") or value < 0 or value > 100:
                running = False
            else:
                if value > dark + (light - dark) * 0.65:
                    armed = True
                if armed and value < dark + (light - dark) * 0.35:
                    hits = hits + 1
                    robot.beep(660, 0.08)
                    armed = False
                if hits < 3:
                    robot.drive(0, 14, "degrees", 15)
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        robot.write(hits, 6)
    else:
        robot.write("Check contrast", 5)
