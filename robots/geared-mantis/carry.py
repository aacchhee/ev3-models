from studio import classroom, ClassroomRobot


JAWS = "A"
RIGHT = "B"
LEFT = "C"


@classroom
def lesson(robot: ClassroomRobot):
    # Check distinct motor ports before the first move.
    robot.wheels(LEFT, JAWS)
    robot.wheels(RIGHT, JAWS)
    robot.wheels(LEFT, RIGHT)
    robot.move_brake("brake")
    robot.motor_brake(JAWS, "brake")
    # Set the right arm straight ahead with empty pads before starting.
    robot.write("Right arm straight?", 1)
    robot.write("Pads empty?", 2)
    robot.write("Centre if ready", 3)
    robot.write("Hold Left to stop", 4)
    robot.reset_timer()
    ok = robot.button_is("left", "released")
    fresh = False
    ready = False
    while ok and not ready and robot.timer() < 15:
        if robot.button_is("center", "released"):
            fresh = True
        elif fresh:
            ready = True
        if robot.button_is("left"):
            ok = False
        robot.wait(0.025)
    while ok and robot.button_is("center") and robot.timer() < 17:
        if robot.button_is("left"):
            ok = False
        robot.wait(0.025)
    if not ready or robot.button_is("center") or robot.button_is("left"):
        ok = False
    robot.clear()
    robot.reset_degrees(JAWS)
    # Stop early and check the settled reading before opening.
    if ok:
        robot.reset_timer()
        robot.motor_start_at(JAWS, 3)
        while ok and robot.degrees(JAWS) < 3 and robot.timer() < 0.65:
            if robot.button_is("left"):
                ok = False
            robot.wait(0.005)
        robot.motor_stop(JAWS)
        robot.wait(0.16)
        angle = robot.degrees(JAWS)
        if angle < 3 or angle > 7 or robot.button_is("left"):
            ok = False
    if ok:
        robot.reset_timer()
        robot.motor_start_at(JAWS, -4)
        while ok and robot.degrees(JAWS) > -7 and robot.timer() < 0.65:
            if robot.button_is("left"):
                ok = False
            robot.wait(0.005)
        robot.motor_stop(JAWS)
        robot.wait(0.16)
        angle = robot.degrees(JAWS)
        if angle < -12 or angle > -7 or robot.button_is("left"):
            ok = False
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
            if robot.button_is("left") or robot.degrees(JAWS) < -12 or robot.degrees(JAWS) > -7:
                ok = False
            if left < 0 or right < 0 or abs(left - right) > 6:
                ok = False
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        robot.wait(0.16)
        left = robot.degrees(LEFT)
        right = robot.degrees(RIGHT)
        if left < 74 or right < 74 or left > 86 or right > 86 or abs(left - right) > 6:
            ok = False
        if robot.button_is("left") or robot.degrees(JAWS) < -12 or robot.degrees(JAWS) > -7:
            ok = False
    # Take up play well before reaching the paper.
    if ok:
        robot.reset_timer()
        robot.motor_start_at(JAWS, 3)
        while ok and robot.degrees(JAWS) < -5 and robot.timer() < 0.65:
            if robot.button_is("left"):
                ok = False
            robot.wait(0.005)
        robot.motor_stop(JAWS)
        robot.wait(0.16)
        angle = robot.degrees(JAWS)
        if angle < -5 or angle > -1 or robot.button_is("left"):
            ok = False
    if ok:
        robot.reset_timer()
        robot.motor_power(JAWS, 9)
        while ok and robot.timer() < 0.23:
            if robot.degrees(JAWS) >= 3 or robot.button_is("left"):
                robot.motor_stop(JAWS)
                ok = False
            else:
                robot.wait(0.005)
        # The last wait can cross the timer limit. Read once more under load.
        if ok:
            if robot.degrees(JAWS) >= 3:
                ok = False
            robot.motor_stop(JAWS)
        # Keep any observed empty reading through the brake and settling time.
        for sample in range(20):
            if robot.degrees(JAWS) >= 3 or robot.button_is("left"):
                ok = False
            robot.wait(0.01)
        grip = robot.degrees(JAWS)
        if grip < -1 or grip > 2 or robot.button_is("right") or robot.button_is("left"):
            ok = False
    if ok:
        # Require a fresh press after the paper passes a gentle pull.
        robot.write("Tug tail. Holds?", 2)
        robot.led("orange")
        # Give the pull its own interval before offering confirmation.
        for sample in range(20):
            if robot.button_is("left") or robot.button_is("right") or robot.degrees(JAWS) != grip:
                ok = False
            robot.wait(0.025)
        if robot.button_is("left") or robot.button_is("right") or robot.degrees(JAWS) != grip:
            ok = False
    if ok:
        robot.write("Right if yes", 3)
        robot.reset_timer()
        held = False
        while ok and not held and robot.timer() < 8:
            if robot.button_is("left") or robot.degrees(JAWS) != grip:
                ok = False
            held = robot.button_is("right")
            robot.wait(0.025)
        robot.reset_timer()
        while ok and robot.button_is("right") and robot.timer() < 2:
            if robot.button_is("left") or robot.degrees(JAWS) != grip:
                ok = False
            robot.wait(0.025)
        if not held or robot.button_is("right"):
            ok = False
        # Latch even a temporary opening or stop request before motion.
        for sample in range(16):
            if robot.button_is("left") or robot.button_is("right") or robot.degrees(JAWS) != grip:
                ok = False
            robot.wait(0.025)
        if ok:
            robot.clear()
            robot.led("green")
        if robot.button_is("left") or robot.button_is("right") or robot.degrees(JAWS) != grip:
            ok = False
    if ok:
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
            if robot.button_is("left") or robot.degrees(JAWS) != grip:
                ok = False
            if left < 0 or right < 0 or abs(left - right) > 6:
                ok = False
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        robot.wait(0.16)
        left = -robot.degrees(LEFT)
        right = -robot.degrees(RIGHT)
        if left < 112 or right < 112 or left > 124 or right > 124 or abs(left - right) > 6:
            ok = False
        if robot.button_is("left") or robot.degrees(JAWS) != grip:
            ok = False
    if ok:
        robot.reset_timer()
        robot.motor_start_at(JAWS, -4)
        while ok and robot.degrees(JAWS) > -7 and robot.timer() < 0.65:
            if robot.button_is("left"):
                ok = False
            robot.wait(0.005)
        robot.motor_stop(JAWS)
        robot.wait(0.16)
        angle = robot.degrees(JAWS)
        if angle < -12 or angle > -7 or robot.button_is("left"):
            ok = False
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
            if robot.button_is("left") or robot.degrees(JAWS) < -12 or robot.degrees(JAWS) > -7:
                ok = False
            if left < 0 or right < 0 or abs(left - right) > 6:
                ok = False
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        robot.wait(0.16)
        left = -robot.degrees(LEFT)
        right = -robot.degrees(RIGHT)
        if left < 59 or right < 59 or left > 71 or right > 71 or abs(left - right) > 6:
            ok = False
        if robot.button_is("left") or robot.degrees(JAWS) < -12 or robot.degrees(JAWS) > -7:
            ok = False
    robot.motor_stop(JAWS)
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)
    if ok:
        robot.led("green")
    else:
        robot.led("red")
        robot.write("Stop. Check setup", 2)


if __name__ == "__main__":
    lesson.run()
