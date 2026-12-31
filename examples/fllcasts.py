"""Finite classroom exercises shared by the named FLLCasts builds."""

from fllcasts import FAMILIES
from robot import brick_lesson


def drive(robot):
    if robot.button(2):
        robot.roll()
        robot.wait(0.2)
        robot.retreat()


def competition(robot):
    if robot.button(2):
        robot.drive(degrees=90, speed=15)
        robot.wait(0.2)
        robot.drive(degrees=90, speed=-15)


def align(robot):
    """Read a dark cross-line. High clearance limits the SUV's line tracking."""
    start = robot.angle(2)
    for _ in range(5):
        left = robot.reflection(1)
        right = robot.reflection(3)
        heading = robot.angle(2) - start
        robot.log(left, right, heading)
        if abs(heading) > 15:
            robot.show("Check heading")
            break
        if max(left, right) <= 35:
            robot.show("Aligned", heading)
            break
        if left <= 35:
            robot.drive(0.12, speed=15, turn=100)
        elif right <= 35:
            robot.drive(0.12, speed=15, turn=-100)
        else:
            robot.drive(0.12, speed=15)


def xy(robot):
    if robot.button(2):
        robot.test_plate()
        robot.show("Plate checked")


def triple(robot):
    start = robot.angle(2)
    for _ in range(4):
        left = robot.reflection(1)
        middle = robot.reflection(3)
        right = robot.reflection(4)
        heading = robot.angle(2) - start
        robot.log(left, middle, right, heading)
        if max(left, max(middle, right)) <= 35 or abs(heading) > 15:
            robot.show("Check line", heading)
            break
        robot.drive(0.12, speed=15)


def three_light(robot):
    left = robot.reflection(1)
    middle = robot.reflection(3)
    right = robot.reflection(4)
    robot.log(left, middle, right)
    if max(left, max(middle, right)) <= 35:
        robot.show("Crossing")
    elif min(left, min(middle, right)) > 35:
        robot.show("Line missing")
    else:
        robot.drive(0.15, speed=15, turn=max(-50, min(50, right - left)))


def line(robot):
    for _ in range(6):
        light = robot.reflection(3)
        turn = max(-60, min(60, 2 * (45 - light)))
        robot.log(light, turn)
        robot.drive(0.15, speed=15, turn=turn)


def relay(robot):
    # The receiver lifts a flag 60 mm in front of a second reflecting face.
    # Only the moving flag can acknowledge a stopped runner.
    if robot.pressed():
        robot.wait(0.4)
        start = robot.distance_mm()
        if start < 220 or start > 390 or robot.pressed():
            robot.show("Check start")
        else:
            last = start
            lost = 0
            arrived = 0
            hops = 0
            while hops < 30:
                hops = hops + 1
                mm = robot.distance_mm()
                light = robot.reflection()
                robot.log(mm, light)
                if mm < 120 or mm > last + 18 or mm < last - 35:
                    break
                if light < 22 or light > 68:
                    lost = lost + 1
                else:
                    lost = 0
                if lost >= 4:
                    break
                if mm <= 180:
                    robot.wait(0.18)
                    rest = robot.distance_mm()
                    if abs(rest - mm) <= 8 and start - rest >= 35:
                        arrived = rest
                    break
                last = mm
                robot.drive(0.12, speed=14, turn=max(-55, min(55, 2 * (45 - light))))
            if arrived == 0:
                robot.show("No runner")
            else:
                robot.show("Lift flag")
                votes = 0
                tries = 0
                while tries < 30:
                    tries = tries + 1
                    robot.wait(0.1)
                    gap = robot.distance_mm() - arrived
                    if gap < -12 or gap > 75:
                        break
                    if gap >= 45:
                        votes = votes + 1
                    else:
                        votes = 0
                    if votes >= 3:
                        break
                if votes == 3:
                    robot.show("Pass baton")
                else:
                    robot.show("No reply")
    else:
        robot.show("Waiting")


def dual(robot):
    left = robot.reflection(1)
    right = robot.reflection(3)
    robot.log(left, right)
    if left > 35 and right > 35:
        robot.roll()
    else:
        robot.show("Mark", left, right)


def gyro(robot):
    start = robot.angle(2)
    for _ in range(5):
        angle = robot.angle(2) - start
        robot.log(angle)
        if abs(angle) > 30:
            robot.show("Check heading", angle)
            break
        robot.drive(0.15, speed=15, turn=angle)


def paddle(robot):
    # Both shafts point backwards. Positive yaw is clockwise. With
    # negative speed a positive error needs a left turn.
    first = robot.angle()
    robot.wait(0.4)
    zero = robot.angle()
    if abs(zero - first) > 1:
        robot.show("Keep still")
    else:
        target = 0
        stage = 0
        stable = 0
        count = 0
        old = 0
        stuck = 0
        while count < 25:
            count = count + 1
            yaw = robot.angle() - zero
            error = yaw - target
            robot.log(target, yaw)
            if abs(error) > 2 and abs(yaw - old) < 1:
                stuck = stuck + 1
            else:
                stuck = 0
            old = yaw
            if abs(yaw) > 32 or stuck >= 4:
                break
            if abs(error) <= 2:
                stable = stable + 1
                robot.wait(0.12)
                if stable == 3:
                    stage = stage + 1
                    stable = 0
                    if stage == 1:
                        target = 12
                    elif stage == 2:
                        target = 0
                    else:
                        break
            else:
                stable = 0
                if error > 5:
                    robot.pivot(1)
                elif error < -5:
                    robot.pivot(-1)
                elif error > 0:
                    robot.trim(1)
                else:
                    robot.trim(-1)
                robot.wait(0.12)
        if stage == 3:
            robot.show("Back at zero")
        else:
            robot.show("Check heading")


def light_gyro(robot):
    start = robot.angle(2)
    for _ in range(5):
        angle = robot.angle(2) - start
        light = robot.reflection(3)
        robot.log(angle, light)
        if abs(angle) > 30:
            robot.show("Outside course")
            break
        robot.drive(0.15, speed=15, turn=max(-50, min(50, 45 - light)))


def turtle(robot):
    start = robot.angle(2)
    for _ in range(4):
        angle = robot.angle(2) - start
        mm = robot.distance_mm(4)
        robot.log(angle, mm)
        if mm == 2550 or mm <= 200 or abs(angle) > 30:
            robot.show("Course ended", mm)
            break
        robot.drive(0.15, speed=15, turn=angle)


def reverse(robot):
    if robot.button(2):
        robot.roll()


def approach(robot):
    for _ in range(5):
        mm = robot.distance_mm(4)
        robot.log(mm)
        if mm <= 250 or mm == 2550:
            robot.show("Hold", mm)
            break
        robot.drive(0.15, speed=15)


def three_range(robot):
    left = robot.distance_mm(1)
    right = robot.distance_mm(2)
    front = robot.distance_mm(4)
    robot.log(left, right, front)
    if max(left, max(right, front)) == 2550 or min(left, min(right, front)) <= 200:
        robot.show("Check clearance")
    elif left > right + 50:
        robot.drive(0.15, speed=15, turn=40)
    elif right > left + 50:
        robot.drive(0.15, speed=15, turn=-40)
    else:
        robot.roll()


def tracks(robot):
    if robot.button(2):
        robot.drive(degrees=60, speed=15)
        robot.drive(degrees=45, speed=15, turn=200)
        robot.drive(degrees=45, speed=15, turn=-200)


def ring(robot):
    light = robot.reflection(3)
    robot.log(light)
    if light >= 60:
        robot.retreat()
    else:
        robot.show("Inside")


def track_tool(robot):
    if robot.button(2):
        robot.test_tool()
    elif robot.button(3):
        robot.retreat()


def rack(robot):
    if robot.button(2):
        robot.test_tool()
    elif robot.button(1):
        robot.roll()


def car(robot):
    if robot.button(2):
        robot.test_steering()
    elif robot.button(1):
        robot.roll()


def rolling(robot):
    # Logical A is the steering encoder, B the propulsion encoder.
    # The physical sockets are selected on the model. Start straight.
    robot.mark()
    robot.advance()
    last = 0
    valid = 1
    ticks = 0
    hits = 0
    while ticks < 32:
        wheel = robot.motor_angle("B")
        angle = robot.motor_angle("A")
        goal = 0
        if ticks < 11:
            goal = 8
        elif ticks >= 16 and ticks < 27:
            goal = -8
        robot.log(wheel, angle, goal)
        if abs(wheel - last) < 1 or abs(wheel - last) > 86 or abs(angle) > 11:
            valid = 0
            break
        if abs(angle - goal) <= 1:
            hits = hits + 1
        if ticks == 10 or ticks == 26:
            if hits < 5:
                valid = 0
                break
            hits = 0
        if ticks == 15:
            hits = 0
            if abs(angle) > 2:
                valid = 0
                break
        last = wheel
        if angle < goal - 1:
            robot.adjust(1)
        elif angle > goal + 1:
            robot.adjust(-1)
        else:
            robot.coast_forward()
        ticks = ticks + 1
    if valid == 1 and abs(robot.motor_angle("A")) <= 2:
        robot.back_out()
    else:
        robot.show("Check axles")


def bike(robot):
    if robot.button(2):
        robot.test_steering()


def gait(robot):
    if robot.button(2):
        robot.drive(degrees=25, speed=15)
        robot.drive(degrees=25, speed=-15)


def linkage(robot):
    if robot.button(2):
        robot.check_linkage()


def touch(robot):
    for _ in range(5):
        state = robot.pressed(1)
        robot.log(state)
        if state:
            robot.led("orange")
        else:
            robot.led("green")
        robot.wait(0.1)
    robot.led("off")


def goal(robot):
    left = robot.pressed(1)
    right = robot.pressed(2)
    robot.log(left, right)
    if left and not right:
        robot.show("Left")
    elif right and not left:
        robot.show("Right")
    else:
        robot.show("Hold")


def signal(robot):
    mm = robot.distance_mm(4)
    robot.log(mm)
    if mm == 2550:
        robot.show("No echo")
    elif mm < 400:
        robot.show("Near", mm)
    else:
        robot.show("Far", mm)


def color_wheel(robot):
    shade = robot.color(3)
    robot.log(shade)
    if shade == 0:
        robot.show("No color")
    elif robot.button(2):
        robot.motor("A", degrees=30, speed=15)


def sort(robot):
    mm = robot.distance_mm(4)
    shade = robot.color(3)
    robot.log(mm, shade)
    if mm <= 150 and shade != 0:
        robot.show("Candidate", shade)
    else:
        robot.show("Waiting")


def atm(robot):
    inserted = robot.pressed(1)
    shade = robot.color(3)
    robot.log(inserted, shade)
    if inserted and shade != 0:
        robot.show("Card color", shade)
        if robot.button(2):
            robot.check_linkage()
    else:
        robot.show("Waiting")


def light(robot):
    baseline = robot.reflection(3)
    for _ in range(5):
        sample = robot.reflection(3)
        robot.log(baseline, sample)
        if abs(sample - baseline) > 15:
            robot.show("Plate changed")
            break
        robot.wait(0.1)


def rate(robot):
    for _ in range(5):
        rate = robot.gyro_rate(2)
        robot.log(rate)
        if abs(rate) > 10:
            robot.show("Vibration", rate)
            break
        robot.wait(0.1)


def angle(robot):
    start = robot.angle(2)
    for _ in range(4):
        degrees = robot.angle(2) - start
        robot.log(degrees)
        robot.show("Displacement", degrees)
        robot.wait(0.1)


def clock(robot):
    if robot.button(2):
        robot.motor("B", degrees=12, speed=15)
        robot.motor("C", degrees=24, speed=15)


def chase(robot):
    if robot.button(2):
        robot.motor("C", degrees=60, speed=15)
        robot.wait(0.2)
        robot.motor("B", degrees=45, speed=15)


def barcode(robot):
    for _ in range(5):
        shade = robot.color(3)
        robot.log(shade)
        if shade == 0:
            robot.show("End")
            break
        robot.motor("B", degrees=20, speed=15)


def memory(robot):
    target = robot.color(3)
    robot.show("Remember", target)
    robot.wait(0.3)
    current = robot.color(3)
    pressed = robot.pressed(1)
    robot.log(target, current, pressed)
    if pressed and target != 0 and target == current:
        robot.show("Match")
    else:
        robot.show("Try again")


def lock(robot):
    if robot.button(5):
        robot.wait(0.2)
        if robot.button(4):
            robot.show("Sequence OK")
        else:
            robot.show("Try again")
    else:
        robot.show("Try again")


def measure(robot):
    """Use Enter edges to count manually marked intervals on the measuring wheel."""
    count = 0
    held = 0
    for _ in range(8):
        if robot.button(2):
            if not held:
                count += 1
            held = 1
        else:
            held = 0
        robot.log(count)
        robot.wait(0.1)
    robot.show("Intervals", count)


def panel(robot):
    """Model a resettable interlock on the screen without actuating anything."""
    state = 0
    for _ in range(5):
        if robot.button(3):
            state = 0
        elif robot.button(2):
            state = 1
        robot.log(state)
        robot.show("Model state", state)
        robot.wait(0.1)


def range_log(robot):
    nearest = 2550
    for _ in range(6):
        mm = robot.distance_mm(4)
        nearest = min(nearest, mm)
        robot.log(mm, nearest)
        robot.wait(0.1)
    if nearest == 2550:
        robot.show("No echo")
    else:
        robot.show("Closest mm", nearest)


def gesture(robot):
    if robot.button(2):
        robot.led("green")
        robot.show("Gesture")
        robot.wait(0.25)
        robot.led("off")


def steering_samples(key):
    """Synthetic, signed encoder steps at 20 ms polls for a rolling S."""
    elapsed = 0
    angle = 0
    direction = -1 if key == "shaft" else 1
    samples = []
    for tick in range(-1, 33):
        goal = 8 if 0 <= tick < 11 else -8 if 16 <= tick < 27 else 0
        correction = 4 if goal > angle else -4 if goal < angle else 0
        duration = 140 if tick < 0 else 400 if tick == 32 else 60 if correction else 320
        for _ in range(duration // 20):
            elapsed += 20
            samples.append((elapsed, "B", direction * (-3 if tick == 32 else 3)))
        if correction:
            samples.append((elapsed, "A", correction))
            angle += correction
    return tuple(samples)


def cases(demo):
    """Pair each shared exercise with a reproducible offline input sequence."""
    enter = (2,)
    floor = (29, (65, 50, 30, 20, 50, 60))
    heading = (32, (0, 2, 5, 3, 0, -2))
    echoes = (30, (600, 440, 260, 200, 2550, 500))
    edges = {1: (29, (65, 20, 25)), 3: (29, (55, 60, 25))}
    stripe = {**edges, 4: (29, (60, 60, 20))}
    exercises = {
        "drive": (drive, "Equal travel out and back", None, enter),
        "competition": (competition, "Quarter rotation out and back", None, enter),
        "align": (align, "Square to a cross-line with a heading limit", {**edges, 2: heading}),
        "xy": (xy, "Test centered X then Y axes separately", None, enter),
        "triple": (triple, "Three dark readings or excessive yaw stop travel",
            {**stripe, 2: heading}),
        "three-light": (three_light, "Differentiate line, gap and crossing",
            {1: (29, (25,)), 3: (29, (35,)), 4: (29, (75,))}),
        "line": (line, "Follow a single edge", {3: floor}),
        "relay": (relay, "Start by touch, follow an edge and hand off",
            {1: (16, (100, 0)), 3: floor,
             4: (30, (225, 223, 214, 205, 196, 187, 178, 177, 177, 237, 236, 237))}),
        "dual": (dual, "Check for a mark on either side", edges),
        "paddle": (paddle, "Check zero, turn twelve degrees and return",
            {2: (32, (0, 0, 5, 1, 0, 0, 0, 5, 10, 12, 12, 12, 7, 2, 0, 0))}),
        "trail": (rolling, "Check the skis under drive in both directions", None),
        "shaft": (rolling, "Steer only while rolling", None),
        "gyro": (gyro, "Bounded heading corrections", {2: heading}),
        "light-gyro": (light_gyro, "Check yaw while following a line",
            {2: heading, 3: floor}),
        "turtle": (turtle, "Heading with a front range check", {2: heading, 4: echoes}),
        "reverse": (reverse, "Opposite motor mounting", None, enter),
        "range": (approach, "Stop near a target or on no echo", {4: echoes}),
        "three-range": (three_range, "Select space from three range samples",
            {1: (30, (550,)), 2: (30, (350,)), 4: echoes}),
        "tracks": (tracks, "Two opposite track pivots", None, enter),
        "ring": (ring, "Retreat on a bright perimeter", {3: floor}),
        "track-tool": (track_tool, "Check an empty tool or reverse", None, enter),
        "rack": (rack, "Check steering separately from two drive motors", None, enter),
        "car": (car, "Medium steering and large drive", None, enter),
        "diff": (car, "Large steering and medium drive", None, enter),
        "small-car": (car, "Two medium motors for steering and drive", None, enter),
        "bike": (bike, "Steering excursion only", None, enter),
        "small-bike": (bike, "Steering only with two medium motors", None, enter),
        "gait": (gait, "Small paired limb excursion and return", None, enter),
        "link": (linkage, "Check an empty linkage", None, enter),
        "crane": (linkage, "Small unloaded lift excursion", None, enter),
        "touch": (touch, "Indicator and touch history", {1: (16, (0, 100, 100, 0, 0))}),
        "goal": (goal, "Choose a side from two switches", {1: (16, (100,)), 2: (16, (0,))}),
        "signal": (signal, "Observe an object without moving", {4: (30, (350,))}),
        "color-wheel": (color_wheel, "Color-gated wheel or belt increment",
            {3: (29, (5,))}, enter),
        "sort": (sort, "Classify a close object", {3: (29, (2,)), 4: (30, (125,))}),
        "atm": (atm, "Touch and color before a roller check",
            {1: (16, (100,)), 3: (29, (3,))}, enter),
        "light": (light, "Watch for a reflection change", {3: floor}),
        "rate": (rate, "Vibration threshold", {2: (32, (1, -1, -15))}),
        "angle": (angle, "Measure displacement relative to the first angle", {2: heading}),
        "clock": (clock, "Index each clock hand separately", None, enter),
        "chase": (chase, "Lead and follow on different outputs", None, enter),
        "barcode": (barcode, "Scan color bands in fixed steps", {3: (29, (1, 6, 1, 6, 0))}),
        "memory": (memory, "Remember and compare two colors",
            {1: (16, (100,)), 3: (29, (5, 5))}),
        "lock": (lock, "Try a two-button sequence", None, (5, 4)),
        "measure": (measure, "Count manual interval markers", None, (0, 2, 2, 0, 2, 0, 2, 0)),
        "panel": (panel, "Model a latch using the screen only", None, (0, 2, 0, 0, 3)),
        "range-log": (range_log, "Log range and nearest valid sample", {4: echoes}),
        "gesture": (gesture, "Silent gesture cue on the panel", None, enter),
    }
    for key, (body, description, inputs, *buttons) in exercises.items():
        lesson = brick_lesson(body, robot=FAMILIES[key].robot,
                              max_iterations=25 if key == "paddle" else 32 if key in ("relay", "trail", "shaft") else 100)
        travel = steering_samples(key) if key in ("shaft", "trail") else ()
        yield "fll-" + key, demo(lesson, "https://www.fllcasts.com/materials?tag=ev3",
                                 description, inputs, *buttons, encoder_travel=travel)
