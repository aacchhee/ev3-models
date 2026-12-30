from studio import classroom, ClassroomRobot


JAWS = "A"
RIGHT = "B"
LEFT = "C"


@classroom
def lesson(robot: ClassroomRobot):
    # Start with the right arm straight ahead and the pads empty.
    robot.reset_degrees(JAWS)
    robot.reset_timer()
    robot.motor_start_at(JAWS, 3)
    while robot.degrees(JAWS) < 4 and robot.timer() < 0.45:
        robot.wait(0.01)
    robot.motor_stop(JAWS)
    angle = robot.degrees(JAWS)

    # Prove free travel beyond the accepted loaded range before pickup.
    ok = angle >= 4 and angle <= 5
    if ok:
        robot.reset_timer()
        robot.motor_start_at(JAWS, -4)
        while robot.degrees(JAWS) > -8 and robot.timer() < 0.45:
            robot.wait(0.01)
        robot.motor_stop(JAWS)
        angle = robot.degrees(JAWS)
        ok = angle >= -11 and angle <= -8
    if ok:
        robot.reset_degrees(LEFT)
        robot.reset_degrees(RIGHT)
        robot.reset_timer()
        robot.motor_start_at(LEFT, 10)
        robot.motor_start_at(RIGHT, 10)
        left = 0
        right = 0
        while ok and left < 80 and right < 80 and robot.timer() < 2.2:
            robot.wait(0.02)
            left = robot.degrees(LEFT)
            right = robot.degrees(RIGHT)
            ok = left >= 0 and right >= 0 and abs(left - right) <= 6
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        if ok:
            ok = left >= 74 and right >= 74
    if ok:
        # Take up play in the closing direction. Use a short, low-power squeeze.
        robot.wait(0.2)

        robot.reset_timer()
        robot.motor_start_at(JAWS, 3)
        while robot.degrees(JAWS) < -3 and robot.timer() < 0.45:
            robot.wait(0.01)
        robot.motor_stop(JAWS)
        angle = robot.degrees(JAWS)

        ok = angle >= -3 and angle <= -2
    if ok:
        robot.reset_timer()
        robot.motor_power(JAWS, 9)
        while robot.degrees(JAWS) < 3 and robot.timer() < 0.23:
            robot.wait(0.005)
        robot.motor_stop(JAWS)
        robot.wait(0.2)
        grip = robot.degrees(JAWS)
        ok = grip >= -1 and grip <= 2 and robot.button_is("right", "released")
    if ok:
        # Tug only the long paper tail. Press and release Right only if it holds.
        robot.led("orange")
        robot.reset_timer()
        held = False
        while not held and robot.timer() < 8:
            held = robot.button_is("right", "pressed")
            robot.wait(0.04)
        robot.reset_timer()
        while robot.button_is("right", "pressed") and robot.timer() < 2:
            robot.wait(0.04)
        robot.wait(0.4)
        ok = held and robot.button_is("right", "released") and robot.degrees(JAWS) == grip
    if ok:
        robot.led("green")

        robot.reset_degrees(LEFT)
        robot.reset_degrees(RIGHT)
        robot.reset_timer()
        robot.motor_start_at(LEFT, -10)
        robot.motor_start_at(RIGHT, -10)
        left = 0
        right = 0
        while ok and left < 118 and right < 118 and robot.timer() < 2.2:
            robot.wait(0.02)
            left = -robot.degrees(LEFT)
            right = -robot.degrees(RIGHT)
            ok = robot.degrees(JAWS) == grip and left >= 0 and right >= 0 and abs(left - right) <= 6
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        if ok:
            ok = left >= 112 and right >= 112
    if ok:
        robot.reset_timer()
        robot.motor_start_at(JAWS, -4)
        while robot.degrees(JAWS) > -8 and robot.timer() < 0.45:
            robot.wait(0.01)
        robot.motor_stop(JAWS)
        angle = robot.degrees(JAWS)
        ok = angle >= -11 and angle <= -8
    if ok:
        robot.reset_degrees(LEFT)
        robot.reset_degrees(RIGHT)
        robot.reset_timer()
        robot.motor_start_at(LEFT, -10)
        robot.motor_start_at(RIGHT, -10)
        left = 0
        right = 0
        while ok and left < 65 and right < 65 and robot.timer() < 2.2:
            robot.wait(0.02)
            left = -robot.degrees(LEFT)
            right = -robot.degrees(RIGHT)
            ok = left >= 0 and right >= 0 and abs(left - right) <= 6
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        if ok:
            ok = left >= 59 and right >= 59

    if not ok:
        robot.led("red")
    robot.motor_stop(JAWS)
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)


if __name__ == "__main__":
    lesson.run()
