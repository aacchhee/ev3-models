from studio import classroom, ClassroomRobot


JAW = "A"
ARM = "D"


@classroom
def lesson(robot: ClassroomRobot):
    # The paired port declaration rejects duplicate motor assignments.
    robot.wheels(JAW, ARM)
    # Begin level on the one-way support. Set A 60 degrees from closed.
    robot.motor_stop(JAW)
    robot.motor_stop(ARM)
    robot.motor_brake(ARM, "brake")
    robot.motor_brake(JAW, "brake")
    robot.reset_degrees(JAW)
    robot.reset_degrees(ARM)
    ready = True

    if ready:
        robot.clear()
        robot.write("Bar in? center", 1)
        robot.led("orange")
        robot.reset_timer()
        fresh = False
        pressed = False
        while ready and not pressed and robot.timer() < 25:
            if not (abs(robot.degrees(ARM)) <= 1 and abs(robot.degrees(JAW)) <= 1) or robot.button_is("left"):
                ready = False
            if robot.button_is("center", "released"):
                fresh = True
            elif fresh:
                pressed = True
            robot.wait(0.04)
        while ready and robot.button_is("center") and robot.timer() < 25:
            ready = abs(robot.degrees(ARM)) <= 1 and abs(robot.degrees(JAW)) <= 1 and not robot.button_is("left")
            robot.wait(0.04)
        if not (pressed and robot.timer() < 25 and robot.button_is("center", "released")):
            ready = False
        if not (abs(robot.degrees(ARM)) <= 1 and abs(robot.degrees(JAW)) <= 1 and not robot.button_is("left")):
            ready = False

    # Only a stop nearly a full stroke from the gauge can close the gate.
    if ready:
        robot.clear()
        robot.write("Closing", 1)
        robot.led("off")
        robot.reset_timer()
        still = 0
        while ready and still < 2 and robot.timer() < 7.5:
            before = robot.degrees(JAW)
            if robot.button_is("left") or abs(robot.degrees(ARM)) > 1 or before < -64:
                ready = False
            else:
                robot.motor_at(JAW, 0.11, "seconds", -5)
                after = robot.degrees(JAW)
                ready = after >= -64 and after <= before + 1
                if before == after and robot.timer() > 0.35:
                    still = still + 1
                else:
                    still = 0
        robot.motor_stop(JAW)
        shut = robot.degrees(JAW)
        if not (still == 2 and shut >= -63 and shut <= -57):
            ready = False

    if ready:
        robot.clear()
        robot.write("Seated? right", 1)
        robot.led("orange")
        robot.reset_timer()
        fresh = False
        pressed = False
        while ready and not pressed and robot.timer() < 25:
            if not (abs(robot.degrees(ARM)) <= 1 and abs(robot.degrees(JAW) - shut) <= 2) or robot.button_is("left"):
                ready = False
            if robot.button_is("right", "released"):
                fresh = True
            elif fresh:
                pressed = True
            robot.wait(0.04)
        while ready and robot.button_is("right") and robot.timer() < 25:
            ready = abs(robot.degrees(ARM)) <= 1 and abs(robot.degrees(JAW) - shut) <= 2 and not robot.button_is("left")
            robot.wait(0.04)
        if not (pressed and robot.timer() < 25 and robot.button_is("right", "released")):
            ready = False
        if not (abs(robot.degrees(ARM)) <= 1 and abs(robot.degrees(JAW) - shut) <= 2 and not robot.button_is("left")):
            ready = False

    if ready:
        robot.clear()
        robot.write("Lifting", 1)
        robot.led("off")
        robot.reset_timer()
        still = 0
        while ready and robot.degrees(ARM) > -15 and robot.timer() < 3:
            before = robot.degrees(ARM)
            if abs(robot.degrees(JAW) - shut) > 2 or robot.button_is("left") or before > 1:
                ready = False
            else:
                robot.motor_at(ARM, 0.11, "seconds", -4)
                after = robot.degrees(ARM)
                ready = after <= before + 1 and after >= -21
                if after >= before:
                    still = still + 1
                else:
                    still = 0
                if still >= 2 and robot.timer() > 0.35:
                    ready = False
        robot.motor_stop(ARM)
        raised = robot.degrees(ARM)
        if not (raised <= -15 and raised >= -21):
            ready = False
    if ready:
        robot.clear()
        robot.write("Check catch", 1)
        for check in range(50):
            if abs(robot.degrees(ARM) - raised) > 1 or abs(robot.degrees(JAW) - shut) > 2:
                ready = False
            if robot.button_is("left"):
                ready = False
            robot.wait(0.04)

    if ready:
        robot.clear()
        robot.write("On tray? down", 1)
        robot.led("orange")
        robot.reset_timer()
        fresh = False
        pressed = False
        while ready and not pressed and robot.timer() < 40:
            if not (abs(robot.degrees(ARM) - raised) <= 1 and abs(robot.degrees(JAW) - shut) <= 2) or robot.button_is("left"):
                ready = False
            if robot.button_is("down", "released"):
                fresh = True
            elif fresh:
                pressed = True
            robot.wait(0.04)
        while ready and robot.button_is("down") and robot.timer() < 40:
            ready = abs(robot.degrees(ARM) - raised) <= 1 and abs(robot.degrees(JAW) - shut) <= 2 and not robot.button_is("left")
            robot.wait(0.04)
        if not (pressed and robot.timer() < 40 and robot.button_is("down", "released")):
            ready = False
        if not (abs(robot.degrees(ARM) - raised) <= 1 and abs(robot.degrees(JAW) - shut) <= 2 and not robot.button_is("left")):
            ready = False

    if ready:
        robot.clear()
        robot.write("Opening", 1)
        robot.led("off")
        robot.reset_timer()
        still = 0
        while ready and robot.degrees(JAW) - shut < 61 and robot.timer() < 7.5:
            if abs(robot.degrees(ARM) - raised) > 1 or robot.button_is("left"):
                ready = False
            else:
                before = robot.degrees(JAW)
                robot.motor_at(JAW, 0.11, "seconds", 5)
                after = robot.degrees(JAW)
                if after < before or after - shut > 68:
                    ready = False
                if after == before:
                    still = still + 1
                else:
                    still = 0
                if still >= 2 and robot.timer() > 0.35:
                    ready = False
        robot.motor_stop(JAW)
        if not (robot.degrees(JAW) - shut >= 61 and robot.degrees(JAW) - shut <= 68):
            ready = False
        if not (abs(robot.degrees(ARM) - raised) <= 1 and not robot.button_is("left")):
            ready = False
    robot.motor_stop(JAW)
    robot.motor_stop(ARM)
    robot.clear()
    if ready:
        robot.led("orange")
        robot.write("Check tray", 1)
        # Reject readings outside 61–68 degrees. Removal also needs the open pin.
        for check in range(25):
            stroke = robot.degrees(JAW) - shut
            if stroke < 61 or stroke > 68 or abs(robot.degrees(ARM) - raised) > 1 or robot.button_is("left"):
                ready = False
            robot.wait(0.04)
        stroke = robot.degrees(JAW) - shut
        if stroke < 61 or stroke > 68 or abs(robot.degrees(ARM) - raised) > 1:
            ready = False
    if not ready:
        robot.clear()
        robot.led("red")
        robot.write("Support arm", 1)
        robot.write("Check motors", 2)
        robot.wait(1)


if __name__ == "__main__":
    lesson.run()
