from studio import classroom, ClassroomRobot


STRIKER = "A"
PIVOT = "B"
LINKAGE = "D"
TRIGGER = 1
REMOTE = 4


@classroom
def lesson(robot: ClassroomRobot):
    # Adult setup. One enclosed ball, base strapped and all moving parts
    # behind a fixed guard. Only the hold switch is outside. Park B and D.
    robot.motor_stop(STRIKER)
    robot.write("Release key", 2)
    robot.reset_timer()
    safe = not robot.pressed(TRIGGER)
    # Discard the button held while starting the program.
    while safe and robot.button_is("center"):
        if robot.timer() >= 10 or robot.pressed(TRIGGER):
            safe = False
        robot.wait(0.02)
    if safe:
        robot.write("Tap Centre ", 2)
    while safe and not robot.button_is("center"):
        if robot.timer() >= 10 or robot.pressed(TRIGGER):
            safe = False
        robot.wait(0.02)
    while safe and robot.button_is("center"):
        if robot.timer() >= 10 or robot.pressed(TRIGGER):
            safe = False
        robot.wait(0.02)
    if robot.timer() >= 10:
        safe = False
    first = robot.remote(REMOTE, 1)
    robot.write("Wait      ", 2)
    # Let the infrared mode settle. Require a released switch throughout.
    for tick in range(110):
        if robot.button_is("center") or robot.pressed(TRIGGER):
            safe = False
        robot.wait(0.02)
    robot.reset_timer()
    # The adult secures the hood and checks the external switch by
    # tapping it once. A jam on first contact must never start A.
    armed = False
    if safe:
        robot.write("Close guard", 2)
    while safe and not armed and robot.timer() < 45:
        if robot.button_is("center") or robot.remote(REMOTE, 1) != 0:
            safe = False
        elif robot.pressed(TRIGGER):
            down = robot.timer()
            while safe and robot.pressed(TRIGGER):
                if robot.button_is("center") or robot.remote(REMOTE, 1) != 0:
                    safe = False
                if robot.timer() - down >= 1 or robot.timer() >= 45:
                    safe = False
                robot.wait(0.02)
            if robot.timer() - down < 0.08 or robot.timer() - down >= 1:
                safe = False
            for tick in range(15):
                if robot.button_is("center") or robot.remote(REMOTE, 1) != 0 or robot.pressed(TRIGGER):
                    safe = False
                robot.wait(0.02)
            if safe and robot.timer() < 45:
                armed = True
        else:
            robot.wait(0.02)
    fire = False
    robot.reset_timer()
    if safe and armed:
        robot.write("Hold 1     ", 2)
        robot.led("green")
    while safe and armed and not fire and robot.timer() < 15:
        if robot.button_is("center") or robot.remote(REMOTE, 1) != 0:
            safe = False
        elif robot.pressed(TRIGGER):
            fire = True
            for tick in range(20):
                robot.wait(0.02)
                if robot.button_is("center") or robot.remote(REMOTE, 1) != 0:
                    safe = False
                if not robot.pressed(TRIGGER) or robot.timer() >= 15:
                    safe = False
        else:
            robot.wait(0.02)
    if fire and safe:
        robot.reset_degrees(STRIKER)
        robot.motor_brake(STRIKER, "brake")
        robot.reset_timer()
        ticks = 0
        previous = 0
        here = 0
        peak = 0
        while safe and here < 358:
            before = robot.timer()
            if robot.button_is("center") or robot.remote(REMOTE, 1) != 0 or not robot.pressed(TRIGGER):
                safe = False
            if robot.button_is("center") or not robot.pressed(TRIGGER) or ticks >= 120 or robot.timer() >= 15 or robot.timer() - before > 0.04:
                safe = False
            if safe:
                if here < 332:
                    robot.motor_at(STRIKER, 0.12, "seconds", 13)
                else:
                    robot.motor_at(STRIKER, 0.10, "seconds", 5)
                robot.motor_stop(STRIKER)
                ticks = ticks + 1
                here = robot.degrees(STRIKER)
                if here > peak:
                    peak = here
                if here < peak - 3 or here > 368 or robot.timer() > 15.14:
                    safe = False
                if ticks % 3 == 0:
                    if here - previous < 3:
                        safe = False
                    previous = here
        robot.motor_stop(STRIKER)
        for tick in range(15):
            if robot.button_is("center") or robot.remote(REMOTE, 1) != 0 or not robot.pressed(TRIGGER):
                safe = False
            robot.wait(0.01)
        if abs(robot.degrees(STRIKER) - 360) > 8:
            safe = False
    robot.motor_stop(STRIKER)
    robot.write("Release 1  ", 2)
    if fire and safe:
        robot.led("orange")
        robot.write("Wait outside", 3)
    else:
        robot.led("red")
        robot.write("Stop. Wait.", 3)
    robot.wait(1)


if __name__ == "__main__":
    lesson.run()
