from studio import classroom, ClassroomRobot


JAWS = "A"
RIGHT = "B"
LEFT = "C"
EYES = 4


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
        robot.reset_timer()
        near = False
        while ok and not near and robot.timer() < 8:
            gap = robot.distance(EYES, "mm")
            near = gap >= 50 and gap <= 180
            if robot.button_is("left"):
                ok = False
            robot.wait(0.04)
        if not near or robot.button_is("left"):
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
        if angle < -1 or angle > 5 or robot.button_is("left"):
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
