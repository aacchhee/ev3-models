from studio import classroom, ClassroomRobot


CAM = "D"
SLOT = 1
STOP = 2


@classroom
def lesson(robot: ClassroomRobot):
    # Begin at rear dead centre. One marked disk leads the row.
    robot.motor_stop(CAM)
    robot.wait_button("center", "pressed")
    robot.wait_button("center", "released")
    empty = robot.reflection(SLOT)
    safe = SLOT != STOP
    for tick in range(25):
        if robot.button_is("center") or robot.pressed(STOP):
            safe = False
        robot.wait(0.01)
    empty = robot.reflection(SLOT)
    if safe:
        robot.led("green")
    robot.reset_timer()
    if robot.pressed(STOP):
        safe = False
    latched = False
    clear = 0
    contrast = 0
    noticed = False
    while safe and clear < 5 and robot.timer() < 45:
        if robot.button_is("center") or robot.pressed(STOP):
            safe = False
        elif abs(robot.reflection(SLOT) - empty) >= 12:
            contrast = contrast + 1
            if not noticed:
                noticed = True
                robot.write("Hold in slot", 2)
            if contrast >= 5 and not latched:
                latched = True
                robot.clear()
                robot.write("Lower", 2)
            clear = 0
        else:
            contrast = 0
            if latched:
                clear = clear + 1
        robot.wait(0.02)
    armed = False
    if safe and robot.timer() < 45 and latched and clear >= 5 and robot.button_is("right", "released"):
        # The light pulse is remembered. The row must be flat before starting.
        robot.clear()
        robot.led("orange")
        robot.reset_timer()
        while safe and not armed and robot.timer() < 30:
            if robot.pressed(STOP) or robot.button_is("center") or abs(robot.reflection(SLOT) - empty) >= 12:
                safe = False
            elif robot.button_is("right") and not robot.pressed(STOP) and not robot.button_is("center") and robot.timer() < 30:
                armed = True
            robot.wait(0.02)
        robot.reset_timer()
        while robot.button_is("right") and robot.timer() < 1:
            if robot.button_is("center") or robot.pressed(STOP) or abs(robot.reflection(SLOT) - empty) >= 12:
                safe = False
            robot.wait(0.01)
    complete = False
    if safe and armed and abs(robot.reflection(SLOT) - empty) < 12 and robot.button_is("right", "released") and not robot.button_is("center") and not robot.pressed(STOP):
        robot.reset_degrees(CAM)
        robot.reset_timer()
        sample = 0
        previous = 0
        here = 0
        peak = 0
        # The brick expires each command before we poll any sensor.
        robot.motor_brake(CAM, "brake")
        # A motor can start up to 0.1 s late. Lengthen the burst until it turns.
        burst = 0.10
        while safe and here < 597:
            before = robot.timer()
            if robot.pressed(STOP) or robot.button_is("center") or abs(robot.reflection(SLOT) - empty) >= 12:
                safe = False
            if robot.pressed(STOP) or robot.button_is("center") or robot.timer() - before > 0.04 or robot.timer() >= 10.5:
                safe = False
            if safe:
                start = here
                if here < 570:
                    robot.motor_at(CAM, burst, "seconds", 19)
                else:
                    robot.motor_at(CAM, burst, "seconds", 6)
                robot.motor_stop(CAM)
                if robot.button_is("center") or robot.pressed(STOP):
                    safe = False
                here = robot.degrees(CAM)
                now = robot.timer()
                # The medium motor turns up to 296 degrees in a second at 19% and 94 at 6%.
                # Leave a third more for a full battery and rolling on.
                # Allow 2 more for drift and 2 for encoder rounding.
                if here - start > burst * 384 + 4 or (start >= 570 and here - start > burst * 122 + 4.4):
                    safe = False
                if (here - start < 8 and start < 570) or here - start < 2:
                    burst = min(0.20, burst + 0.05)
                elif here - start > 19 or (start >= 570 and here - start > 6):
                    burst = max(0.10, burst - 0.05)
                if here > peak:
                    peak = here
                if now >= 10.7 or now - before > 0.35 or here < peak - 3 or here > 608:
                    safe = False
                elif now - sample >= 0.48:
                    if here - previous < 3:
                        safe = False
                    sample = now
                    previous = here
        robot.motor_stop(CAM)
        for tick in range(15):
            if robot.pressed(STOP) or robot.button_is("center") or abs(robot.reflection(SLOT) - empty) >= 12:
                safe = False
            robot.wait(0.01)
        final = robot.degrees(CAM)
        complete = abs(final - 600) <= 10 and final >= peak - 3
    robot.motor_stop(CAM)
    # Only a fresh reading of the recovered disk and the observer's count
    # can score this round. The motor stays off even if the slot changes again.
    for tick in range(5):
        if robot.pressed(STOP) or robot.button_is("center") or abs(robot.reflection(SLOT) - empty) >= 12:
            safe = False
        robot.wait(0.02)
    paid = False
    if safe and complete and abs(robot.reflection(SLOT) - empty) < 12 and not robot.pressed(STOP) and not robot.button_is("center") and not robot.button_is("left"):
        robot.led("orange_pulse")
        robot.write("1 marked disk?", 2)
        robot.reset_timer()
        seen = 0
        fresh = False
        while safe and not paid and robot.timer() < 45:
            if robot.button_is("center") or robot.pressed(STOP):
                safe = False
            elif abs(robot.reflection(SLOT) - empty) >= 12:
                if seen == 0 and not robot.button_is("left"):
                    fresh = True
                seen = seen + 1
                if fresh and seen >= 5 and robot.button_is("left") and not robot.pressed(STOP) and not robot.button_is("center") and robot.timer() < 45:
                    paid = True
                    robot.clear()
                    robot.write("Lift out", 2)
            else:
                seen = 0
                fresh = False
            robot.wait(0.02)
        # The observer removes the marked disk. A stuck high reading
        # or another stop request must still cancel the score.
        if paid:
            clear = 0
            while safe and clear < 5 and robot.timer() < 45:
                if robot.pressed(STOP) or robot.button_is("center"):
                    safe = False
                elif abs(robot.reflection(SLOT) - empty) < 12:
                    clear = clear + 1
                else:
                    clear = 0
                robot.wait(0.02)
            if clear < 5 or robot.timer() >= 45:
                paid = False
    if safe and paid and not robot.pressed(STOP) and not robot.button_is("center"):
        robot.led("green")
        robot.write("1", 4)
    else:
        robot.led("red")
        robot.write("Check tray", 4)
    robot.wait(1)


if __name__ == "__main__":
    lesson.run()
