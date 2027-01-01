"""One bounded exercise per additional EV3Lessons design. Simulated inputs only."""

import ev3lessons as build
from examples.community import follow_stripe, out_and_back, rover_lesson
from robot import brick_lesson


droidbot_2 = rover_lesson("droidbot-2", follow_stripe)
nxt_driving_base = brick_lesson(out_and_back, robot=build.NxtDrivingBase)


@brick_lesson(robot=build.Cor3)
def cor3(robot):
    robot.test_cycle()


@brick_lesson(robot=build.DroidBotJr)
def droidbot_jr(robot):
    # The infrared sensor sits at the rear, so the robot reverses towards what it sees.
    for _ in range(4):
        proximity = robot.proximity(4)
        robot.log(proximity)
        if proximity <= 25:
            robot.show("Blocked", proximity)
            break
        robot.drive(0.15, speed=-15)


@brick_lesson(robot=build.Homi3)
def homi3(robot):
    for _ in range(5):
        light = robot.reflection(1)
        turn = max(-55, min(55, 2 * (45 - light)))
        robot.log(light, turn)
        robot.drive(0.15, speed=15, turn=turn)


def endeavour(robot):
    """Check both front sensors between short, braked moves."""
    contact = 0
    mm = 2550
    for _ in range(5):
        contact = robot.pressed()
        mm = robot.distance_mm()
        robot.log(contact, mm)
        if contact or mm <= 200 or mm == 2550:
            break
        robot.drive(0.15, speed=15)
    robot.stop_all()
    if contact or mm <= 200 or mm == 2550:
        robot.show("Stop", contact, mm)
    else:
        robot.show("Approach timeout")


endeavour = rover_lesson("endeavour", endeavour)


@brick_lesson(robot=build.DrivingBas3)
def driving_bas3(robot):
    if robot.button(2):
        robot.try_fork()
        robot.drive(degrees=60, speed=-15)


@brick_lesson(robot=build.CompactBot)
def compact_bot(robot):
    if robot.button(2):
        robot.drive(degrees=40, speed=-15)
        robot.wait(0.2)
        robot.try_attachment()


@brick_lesson(robot=build.Cyberbot)
def cyberbot(robot):
    # Needs the color sensor on 3, which takes the place of the front motor.
    hit = robot.pressed(1)
    light = robot.reflection(3)
    robot.log(hit, light)
    if hit:
        robot.back_away()
    elif light < 40:
        robot.show("Dark", light)
    else:
        robot.drive(degrees=60, speed=15)


@brick_lesson(robot=build.NxtRov3r)
def nxt_rov3r(robot):
    for _ in range(4):
        left = robot.pressed(1)
        right = robot.pressed(2)
        robot.log(left, right)
        if left or right:
            robot.clear_bumper()
            break
        robot.drive(0.2, speed=15)


@brick_lesson(robot=build.NxtBot)
def nxtbot(robot):
    front = robot.pressed(1)
    rear = robot.pressed(2)
    robot.log(front, rear)
    if front and rear:
        robot.show("Both ends")
    elif front:
        robot.back_out()
    elif rear:
        robot.pull_away()


@brick_lesson(robot=build.NxtCampBot)
def nxt_camp_bot(robot):
    if robot.button(2):
        robot.nudge()
    else:
        robot.show("Enter to move")


@brick_lesson(robot=build.DomaBot)
def domabot(robot):
    contact = robot.pressed(1)
    robot.log(contact)
    if contact:
        robot.reverse()


@brick_lesson(robot=build.TripleTorque)
def triple_torque(robot):
    robot.mission()


@brick_lesson(robot=build.SimpleSuGo)
def simple_sugo(robot):
    """Use the configured downward colour sensors, independently of their sockets."""
    robot.mission()


@brick_lesson(robot=build.SimpleSuGoStandard)
def simple_sugo_standard(robot):
    """Standard with both downward sensors. The flag stays parked."""
    robot.mission()


def sambot(robot):
    # Arm from the centre button only. Allow time to take hands away.
    running = 0
    ticks = 0
    while running == 0 and ticks < 25:
        ticks += 1
        if robot.button(2):
            running = 1
            robot.wait(1)
        else:
            robot.wait(0.2)
    # A single near echo and one distant backdrop select the first turn.
    inside = 0
    first = 0
    left = 0
    right = 0
    if running == 1:
        left = robot.distance_mm(2)
        robot.wait(0.08)
        right = robot.distance_mm(4)
        first = min(left, right)
        if first < 120 or max(left, right) >= 2550:
            running = 0
        elif left <= 240 and right > 450:
            robot.drive(degrees=52, speed=15, turn=200)
        elif right <= 240 and left > 450:
            robot.drive(degrees=52, speed=15, turn=-200)
        elif max(left, right) > 240 or abs(left - right) > 15:
            running = 0

    # A box leaves opposite eyes looking past it on opposite headings.
    # A wide wall or two frozen values cannot satisfy this scan.
    if running == 1:
        robot.drive(degrees=52, speed=15, turn=200)
        robot.wait(0.1)
        outside = robot.distance_mm(2)
        robot.wait(0.08)
        inside = robot.distance_mm(4)
        if outside <= 450 or outside >= 2550 or inside < 100 or inside > 270 or abs(first - inside) > 25:
            robot.drive(degrees=52, speed=15, turn=-200)
            running = 0
        else:
            robot.drive(degrees=104, speed=15, turn=-200)
            robot.wait(0.1)
            opposite = robot.distance_mm(2)
            robot.wait(0.08)
            far = robot.distance_mm(4)
            robot.drive(degrees=52, speed=15, turn=200)
            if far <= 450 or far >= 2550 or opposite < 100 or opposite > 270 or abs(opposite - inside) > 25:
                running = 0
        # A failed sector check returns to the original heading.
        if running == 0 and right > 450:
            robot.drive(degrees=52, speed=15, turn=-200)
        elif running == 0 and left > 450:
            robot.drive(degrees=52, speed=15, turn=200)

    previous_left = 0
    previous_right = 0
    steps = 0
    while running == 1 and steps < 26:
        steps += 1
        robot.wait(0.1)
        left = robot.distance_mm(2)
        robot.wait(0.08)
        right = robot.distance_mm(4)
        mm = min(left, right)
        # Both returns must advance together. Stop on a stale eye.
        if mm < 51 or max(left, right) > 260 or abs(left - right) > 8:
            running = 0
        elif previous_left == 0 and (mm < 90 or abs(first - mm) > 20 or abs(inside - mm) > 25):
            running = 0
        elif previous_left > 0 and (min(previous_left - left, previous_right - right) < 1 or
                                    max(previous_left - left, previous_right - right) > 20 or
                                    abs(previous_left - left - previous_right + right) > 4):
            running = 0
        else:
            previous_left = left
            previous_right = right
            # The lip sticks out 20 mm so the sensor leads stay clear.
            if mm > 78:
                robot.drive(degrees=42, speed=18)
            elif mm > 59:
                robot.drive(degrees=14, speed=12)
            else:
                running = 0


sambot = rover_lesson("sambot", sambot, max_iterations=27)


@brick_lesson(robot=build.FourWheelSumo)
def four_wheel_sumo(robot):
    light = robot.reflection(3)
    mm = robot.distance_mm(4)
    robot.log(light, mm)
    if light >= 60:
        robot.retreat()
    elif 200 < mm and mm < 2550:
        robot.drive(degrees=45, speed=15)


def flipper_sumo_core(robot):
    # Arm from the centre button only. Allow time to take hands away.
    running = 0
    ticks = 0
    while running == 0 and ticks < 23:
        ticks += 1
        if robot.button(2):
            running = 1
            robot.wait(1)
        else:
            robot.wait(0.22)
    turns = 0
    last = 0
    steps = 0
    while running == 1 and steps < 23:
        steps += 1
        robot.wait(0.1)
        # Read the floor first. A bad echo must never suppress escape.
        if robot.reflection(3) >= 60:
            running = 2
        else:
            mm = robot.distance_mm(4)
            if mm < 44 or mm >= 2550:
                running = 0
            elif last == 0 and mm > 250 and mm <= 1200 and turns < 4:
                # Search a small sector only while we have a valid background echo.
                robot.drive(degrees=24, speed=10, turn=200)
                turns += 1
            elif mm > 240 or (last == 0 and mm < 90):
                running = 0
            elif last > 0 and (mm >= last or last - mm > 17):
                # Lost target, frozen reading, slip or obstruction.
                running = 0
            elif mm > 67:
                last = mm
                robot.drive(degrees=26, speed=15)
            elif mm > 51:
                last = mm
                robot.drive(degrees=8, speed=12)
            else:
                # Confirm the overlap with the wheels stopped.
                robot.wait(0.1)
                if robot.reflection(3) >= 60:
                    running = 2
                else:
                    check = robot.distance_mm(4)
                    if check >= 44 and check <= 51 and abs(mm - check) <= 2:
                        running = 3
                    else:
                        running = 0
    # The last permitted move can still reach the white strip.
    if running == 1:
        robot.wait(0.1)
        if robot.reflection(3) >= 60:
            running = 2
    if running == 3:
        robot.motor("A", degrees=8, speed=-10)
        if robot.reflection(3) >= 60:
            robot.motor("A", degrees=8, speed=10)
        else:
            robot.motor("A", degrees=7, speed=-10)
            robot.wait(0.15)
            robot.motor("A", degrees=15, speed=10)
    # Lower before reversing. Three short moves free the tool.
    # Keep checking the floor until all eyes see dark or the limit is hit.
    if running == 2 or running == 3:
        backs = 0
        floor = 100
        while backs < 11 and (backs < 3 or floor >= 40):
            backs += 1
            robot.drive(degrees=29, speed=-12)
            robot.wait(0.1)
            floor = robot.reflection(3)
        if floor >= 40:
            robot.led("red")
            robot.wait(2)


flipper_sumo_core = rover_lesson("flipper-sumo-core", flipper_sumo_core, max_iterations=24)


def flipper_sumo(robot):
    light = robot.reflection()
    key = robot.remote()
    robot.log(light, key)
    if light >= 60:
        robot.drive(degrees=45, speed=-15)
    elif key == 9:
        robot.try_flipper()
    elif key == 5:
        robot.drive(degrees=45, speed=15)


flipper_sumo = rover_lesson("flipper-sumo", flipper_sumo)


@brick_lesson(robot=build.Quadcopter)
def quadcopter(robot):
    """Simulated mixer. Keep both bricks off and every cable unplugged."""
    for _ in range(5):
        pitch = 0
        roll = 0
        if robot.button(1):
            pitch = 5
        elif robot.button(3):
            pitch = -5
        elif robot.button(5):
            roll = 5
        elif robot.button(4):
            roll = -5
        front = 20 - pitch
        rear = 20 + pitch
        left = 20 - roll
        right = 20 + roll
        robot.log(pitch, roll, front, rear, left, right)
        if roll != 0:
            robot.show("Left right", left, right)
        else:
            robot.show("Front rear", front, rear)
        robot.wait(0.2)


@brick_lesson(robot=build.Wytch3)
def wytch3(robot):
    key = robot.remote(4)
    robot.log(key)
    if key == 9:
        robot.twirl()
    elif key == 5:
        robot.ride()


@brick_lesson(robot=build.Seesaw)
def seesaw(robot):
    if robot.button(2):
        for _ in range(5):
            robot.rock_once()


@brick_lesson(robot=build.Porter, max_iterations=24)
def porter(robot):
    # Accept a launch press or a new press. Require release before motion.
    robot.led("orange")
    arm = 0
    ticks = 0
    while arm < 2 and ticks < 24:
        ticks += 1
        if robot.button(2):
            arm = 1
        elif arm == 1:
            arm = 2
        if arm < 2:
            robot.wait(0.2)
    if arm == 2:
        robot.led("green")
        robot.wait(1)
        robot.reset_motor_angle("A")
        robot.reset_motor_angle("D")
        side = 0
        steps = 0
        while steps < 24:
            heading, distance = robot.beacon()
            if distance < 15 or distance > 85:
                break
            target = 0
            # Drag only on the forward stroke of the opposite foot.
            if heading < -4 and steps % 6 == 4:
                target = 1
            elif heading > 4 and steps % 6 == 1:
                target = -1
            # A neutral phase always separates the two contact phases.
            if target != side:
                if target == 1:
                    robot.motor_to("A", 87, speed=20, tolerance=2)
                elif target == -1:
                    robot.motor_to("A", -87, speed=20, tolerance=2)
                else:
                    robot.motor_to("A", 0, speed=20, tolerance=2)
            side = target
            check, present = robot.beacon()
            if present < 15 or present > 85:
                break
            # Correct encoder error instead of accumulating it over 24 moves.
            remaining = robot.motor_angle("D") + (steps + 1) * 60
            if remaining < 52 or remaining > 68:
                break
            robot.drive(degrees=remaining, speed=-20)
            steps += 1


@brick_lesson(robot=build.ImPossibleToo)
def im_possible_too(robot):
    if robot.button(2):
        for _ in range(5):
            robot.advance_crank()


@brick_lesson(robot=build.Roost3r)
def roost3r(robot):
    proximity = robot.proximity(4)
    robot.log(proximity)
    if proximity <= 25:
        robot.advance_crank()


@brick_lesson(robot=build.East3rBunny)
def east3r_bunny(robot):
    if robot.button(2):
        robot.twitch()
        robot.flex()
