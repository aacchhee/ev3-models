from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    STEERING = "A"
    # Keep B and C for the rear pair. Parallel stop monitors require both.
    LEFT = "B"
    RIGHT = "C"
    EYES = 4

    # With power off set both wheels straight, approaching from a left turn.
    # Use channel 1. Release every button before starting. Back is the EV3 stop.
    def brake():
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)

    def finish():
        brake()
        robot.motor_stop(STEERING)
        robot.led("off")
        robot.stop("exit program")

    def position(goal):
        # Never seek a mechanical stop. Check the result after the gears settle.
        if abs(goal) > 31 or abs(robot.degrees(STEERING)) > 35:
            finish()
        if abs(robot.degrees(STEERING) - goal) > 1:
            robot.motor_to(STEERING, goal, 12)
        robot.wait(0.08)
        if abs(robot.degrees(STEERING) - goal) > 3:
            finish()

    with robot.start():
        # Keep this stop active even during a steering move.
        robot.wait_button("center", "released")
        robot.wait_button("center", "pressed")
        finish()

    with robot.start():
        robot.motor_brake(STEERING, "brake")
        robot.motor_brake(LEFT, "brake")
        robot.motor_brake(RIGHT, "brake")
        brake()
        robot.motor_stop(STEERING)
        if STEERING == LEFT or STEERING == RIGHT or LEFT == RIGHT:
            finish()
        # A zero-speed pair checks the rear motors match before steering moves.
        robot.wheels(LEFT, RIGHT)
        robot.start_tank(0, 0)
        robot.reset_degrees(LEFT)
        robot.reset_degrees(RIGHT)
        robot.reset_degrees(STEERING)
        robot.reset_timer()
        robot.led("orange")
        while robot.button_is("center") and robot.timer() < 2:
            robot.wait(0.02)
        if robot.button_is("center"):
            finish()
        trim = 0
        previous = -1
        stable = 0
        enabled = True
        ready = False
        driving = False
        last_read = 0
        target = 0
        # Zero may be signal loss. After a command use the beacon, then release.
        while robot.timer() < 90:
            key = robot.remote(EYES, 1)
            last_read = robot.timer()
            if key != previous:
                brake()
                driving = False
                previous = key
                stable = 0
            stable = stable + 1
            # Brake on the first change. Give the other thumb 140 ms to join.
            settle = 4
            if key >= 1 and key <= 4:
                settle = 8
            if stable == settle:
                if key == 0:
                    # Always take up the free play in the same direction.
                    if target > trim:
                        position(trim - 12)
                    position(trim)
                    target = trim
                    ready = enabled
                    if ready:
                        robot.led("green")
                    else:
                        robot.led("red")
                elif key == 9:
                    enabled = True
                    ready = False
                    robot.led("orange")
                elif ready:
                    enabled = False
                    ready = False
                    robot.led("orange")
                    if key == 2 or key == 4:
                        # Lower red or blue trims the marked centre by two degrees.
                        if key == 2 and trim > -6:
                            trim = trim - 2
                        if key == 4 and trim < 6:
                            trim = trim + 2
                        position(trim - 12)
                        position(trim)
                        target = trim
                    if key == 1 or key == 3 or key == 5 or key == 8:
                        target = trim
                        left = -24
                        right = -24
                        if key == 1:
                            target = trim - 25
                            left = -20
                        if key == 3:
                            target = trim + 25
                            right = -20
                        if key == 8:
                            left = 24
                            right = 24
                        position(target)
                        if robot.remote(EYES, 1) == key:
                            last_read = robot.timer()
                            robot.reset_degrees(LEFT)
                            robot.reset_degrees(RIGHT)
                            robot.motor_start_at(LEFT, left)
                            robot.motor_start_at(RIGHT, right)
                            driving = True
                            start = robot.timer()
                            checked = start
                            last_left = 0
                            last_right = 0
            if driving:
                now = robot.timer()
                b = robot.degrees(LEFT)
                c = robot.degrees(RIGHT)
                if abs(robot.degrees(STEERING) - target) > 4:
                    finish()
                if now - checked >= 0.3:
                    # Wrong direction, a jam, or a wheel left behind.
                    if (b - last_left) * left < 80 or (c - last_right) * right < 80:
                        finish()
                    if abs(b * right - c * left) > 1200:
                        finish()
                    last_left = b
                    last_right = c
                    checked = now
                if abs(b) >= 980 or abs(c) >= 980 or now - start >= 6:
                    brake()
                    driving = False
            robot.wait(0.02)
        finish()

    with robot.start():
        # An IR read can wait for the sensor. Brake even while it is waiting.
        while robot.timer() < 90:
            if driving and robot.timer() - last_read > 0.15:
                finish()
            robot.wait(0.02)
        finish()


if __name__ == "__main__":
    lesson.run()
