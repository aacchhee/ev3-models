# SPDX-License-Identifier: GPL-3.0-or-later
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    CRANK = "A"
    GATE = 1
    goal = 5
    rate = 68

    # The crank pin starts straight down. Never reset the index between laps.
    robot.motor_stop(CRANK)
    robot.write("Empty: RIGHT")
    robot.wait_button("right", "pressed")
    robot.wait_button("right", "released")
    dark = 0
    for _ in range(5):
        dark = dark + robot.reflection(GATE)
        robot.wait(0.01)
    dark = dark / 5
    robot.clear()
    robot.write("Marble: RIGHT")
    robot.wait_button("right", "pressed")
    robot.wait_button("right", "released")
    bright = 0
    for _ in range(5):
        bright = bright + robot.reflection(GATE)
        robot.wait(0.01)
    bright = bright / 5
    robot.clear()
    robot.write("Step 1: RIGHT")
    robot.write("Empty", 2)
    robot.write(dark, 3)
    robot.write("Marble", 4)
    robot.write(bright, 5)
    if dark < 2:
        robot.write("Empty too low", 6)
    elif bright - dark < 12:
        robot.write("Gap below 12", 6)
    robot.wait_button("right", "pressed")
    robot.wait_button("right", "released")
    robot.clear()
    robot.write("Centre stops")
    safe = True
    if dark < 2 or bright > 100 or bright - dark < 12:
        safe = False
    if goal < 1 or goal > 6 or goal != robot.round(goal):
        safe = False
    low = dark + (bright - dark) * 0.35
    high = dark + (bright - dark) * 0.6
    light = robot.reflection(GATE)
    if light <= 0 or light > 100:
        safe = False
    # The exercise also allows a deliberately empty first step.
    if light >= low and light < high:
        safe = False
    empty_trial = light < low
    used = False
    moved = False
    count = 0
    measured = 0
    previous = 0
    lap = 0
    turn = 1
    home = 360
    origin = 0
    demand = 0
    old = 0
    stamp = 0
    sample = 0
    arrived = 0
    seen = 0
    clear = 0
    parked = False
    loaded = False
    last_dark = 0
    before_exit = 0
    early_light = False
    catching = False
    robot.reset_degrees(CRANK)
    robot.reset_timer()
    while safe and count < goal:
        robot.wait(0.02)
        now = robot.timer()
        angle = robot.degrees(CRANK)
        light = robot.reflection(GATE)
        trouble = False
        if light <= 0 or light > 100 or robot.button_is("center", "pressed"):
            safe = False
        if now > 150 or angle > 8500 or angle < origin - 6 or angle > home + 6:
            safe = False
        if empty_trial and light >= low:
            safe = False
        if now - lap > 36:
            safe = False
        # Allow for the full return path after the fourth tread rises.
        # Once too early, light stays suspect until a genuinely dark reading.
        if turn == 1 or angle < home - 90:
            before_exit = now
        if turn == 1 or light < low:
            last_dark = now
            early_light = False
        elif light >= high:
            if turn == 2 and (not parked or now - before_exit < 1.06):
                early_light = True
            if turn == 3 and not catching and angle >= home - 260 and angle < home - 108:
                early_light = True
        if early_light and now - last_dark >= 0.32:
            safe = False
        # A late arrival can still roll onto the low tread as turn three starts.
        # Brake before lifting it. Keep the index for the rest of this turn.
        if safe and turn == 3 and not parked and angle < home - 260 and light >= high:
            robot.motor_stop(CRANK)
            catching = True
            parked = True
            arrived = now
            seen = now
            clear = now
            old = angle
            loaded = False
        if safe and not parked:
            # Park the second stroke before the fastest return. Keep the 16 degree power limit.
            speed = rate
            if turn >= 2 and angle >= home - 112:
                speed = 102
            if home - angle < 13 or turn != 2 and home - angle < 16:
                speed = 30
            demand = demand + speed * (now - sample)
            if demand > home + 3:
                demand = home + 3
            sample = now
            if angle < old - 6 or angle > demand + 24:
                safe = False
            if demand - angle > 26 or now - stamp >= 0.36 and angle - old < 3:
                trouble = True
            if now - stamp >= 0.36:
                old = angle
                stamp = now
            if safe and not trouble and angle >= home - 2:
                robot.motor_stop(CRANK)
                parked = True
                arrived = now
                seen = now
                clear = now
                old = angle
                loaded = False
            if safe and not trouble and not parked:
                power = robot.round((demand - angle) * 3)
                if power > 27:
                    power = 27
                if home - angle < 16 and power > 14:
                    power = 14
                if power > 0:
                    robot.motor_power(CRANK, power)
                else:
                    robot.motor_stop(CRANK)
        if safe and parked:
            # The high front face of step 2 holds the marble on the dark seat.
            if (not catching and angle < home - 5) or angle > old + 5 or angle < old - 3:
                safe = False
            if light < high or now - arrived < 0.1:
                seen = now
            if light >= low or now - arrived < 0.1:
                clear = now
            advance = False
            if turn == 1:
                # A stationary target or an unsuccessful lift cannot count again.
                if now - clear >= 0.2:
                    advance = True
                if now - arrived > 0.8:
                    safe = False
            else:
                if loaded and light < low:
                    safe = False
                # Wait through a rebound even if several samples miss its dark phase.
                if safe and not loaded and now - seen >= 0.32:
                    loaded = True
                    if count > 0:
                        measured = 60 / (now - previous)
                    previous = now
                    count = count + 1
                    robot.write(count, 3)
                    robot.write(robot.round(measured * 10) / 10, 5)
                if loaded and now - lap >= 15 and light >= high:
                    advance = True
                    turn = 0
                    lap = now
                if catching and not loaded:
                    if now - clear >= 0.32:
                        # A flash cleared. Resume toward the same absolute index.
                        demand = angle
                        old = angle
                        sample = now
                        stamp = now
                        parked = False
                        catching = False
                    elif now - arrived > 1.2:
                        safe = False
                if not catching and parked and not loaded and now - arrived > 3.02:
                    if now - clear >= 0.25:
                        if turn == 2:
                            advance = True
                        else:
                            trouble = True
                    if now - arrived > 3.63:
                        safe = False
            if safe and advance and count < goal:
                turn = turn + 1
                if not catching:
                    home = home + 360
                catching = False
                demand = angle
                sample = now
                old = angle
                stamp = now
                parked = False
        if safe and trouble:
            robot.motor_stop(CRANK)
            if used or light >= low or loaded:
                safe = False
            else:
                used = True
                for _ in range(6):
                    robot.wait(0.02)
                    light = robot.reflection(GATE)
                    if light <= 0 or light >= low or robot.button_is("center", "pressed"):
                        safe = False
                start = robot.degrees(CRANK)
                if start > angle + 5 or start < angle - 3:
                    safe = False
                begin = robot.timer()
                back = 0
                request = 0
                sample = begin
                while safe and back < 32:
                    now = robot.timer()
                    back = start - robot.degrees(CRANK)
                    light = robot.reflection(GATE)
                    if light <= 0 or light >= low or robot.button_is("center", "pressed"):
                        safe = False
                    if now > 150 or now - begin > 0.8 or back < -4 or back > 40:
                        safe = False
                    if now - begin > 0.24 and back < 3:
                        safe = False
                    # Slow down before the stop, then measure the settled displacement.
                    speed = 62
                    if back >= 23:
                        speed = 34
                    request = request + speed * (now - sample)
                    sample = now
                    power = robot.round(3 * (request - back))
                    if power > 16:
                        power = 16
                    if back >= 23 and power > 12:
                        power = 12
                    if safe and back < 32 and power > 0:
                        robot.motor_power(CRANK, -power)
                    else:
                        robot.motor_stop(CRANK)
                    robot.wait(0.01)
                robot.motor_stop(CRANK)
                stop = start - robot.degrees(CRANK)
                for _ in range(8):
                    robot.wait(0.02)
                    light = robot.reflection(GATE)
                    back = start - robot.degrees(CRANK)
                    if light <= 0 or light >= low or robot.button_is("center", "pressed"):
                        safe = False
                    if back > stop + 4 or back < stop - 3 or back > 40 or back < 28:
                        safe = False
                if safe and back >= 28 and back <= 40:
                    moved = True
                else:
                    safe = False
                sample = robot.timer()
                if sample > 150:
                    safe = False
                # Keep the same absolute crank index. Retry a missing lap just once.
                if parked:
                    turn = 1
                    home = home + 360
                parked = False
                origin = robot.degrees(CRANK)
                old = origin
                demand = origin
                stamp = sample
                lap = sample
    robot.motor_stop(CRANK)
    robot.clear()
    if safe:
        robot.write("Done")
    else:
        robot.write("Stopped")
    robot.write("Returns", 2)
    robot.write(count, 3)
    robot.write("Per minute", 4)
    robot.write(robot.round(measured * 10) / 10, 5)
    if used and not moved:
        robot.write("Check reverse", 6)
    if moved:
        robot.write("Backed off", 6)
    robot.wait(5)


if __name__ == "__main__":
    lesson.run()
