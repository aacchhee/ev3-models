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
        while ok and left < 102 and right < 102 and robot.timer() < 2.2:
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
        if left < 96 or right < 96 or left > 108 or right > 108 or abs(left - right) > 6:
            ok = False
        if robot.button_is("left") or robot.degrees(JAWS) < -12 or robot.degrees(JAWS) > -7:
            ok = False
    if ok:
        robot.reset_timer()
        robot.motor_start_at(JAWS, 3)
        while ok and robot.degrees(JAWS) < 0 and robot.timer() < 0.65:
            if robot.button_is("left"):
                ok = False
            robot.wait(0.005)
        robot.motor_stop(JAWS)
        robot.wait(0.16)
        angle = robot.degrees(JAWS)
        if angle < 0 or angle > 5 or robot.button_is("left"):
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
