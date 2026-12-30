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


@brick_lesson(robot=build.SamBot)
def sambot(robot):
    left = robot.distance_mm(2)
    right = robot.distance_mm(4)
    robot.log(left, right)
    if max(left, right) == 2550 or min(left, right) < 150:
        robot.show("Check range")
    elif left + 50 < right:
        robot.face_left()
    elif right + 50 < left:
        robot.face_right()
    else:
        robot.show("Centered")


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
    running = 0
    for _ in range(25):
        if running == 0:
            if robot.button(2):
                running = 1
            else:
                robot.wait(0.2)
    turns = 0
    while running == 1 and turns < 15:
        turns += 1
        light = robot.reflection(3)
        mm = robot.distance_mm(4)
        if light >= 60:
            robot.drive(degrees=70, speed=-12)
            robot.drive(degrees=364, speed=12, turn=200)
            running = 0
        elif mm < 30:
            running = 0
        elif mm <= 55:
            robot.motor("A", degrees=15, speed=-10)
            robot.wait(0.2)
            robot.motor("A", degrees=15, speed=10)
            running = 0
        elif mm <= 600:
            robot.drive(degrees=35, speed=12)
        else:
            robot.drive(degrees=36, speed=10, turn=200)
        robot.wait(0.05)


flipper_sumo_core = rover_lesson("flipper-sumo-core", flipper_sumo_core, max_iterations=16)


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


@brick_lesson(robot=build.Porter, max_iterations=16)
def porter(robot):
    # Channel 1. beacon() returns bearing and presence from one IR-SEEK frame.
    if robot.button(2):
        side = 0
        steps = 0
        while steps < 16:
            heading, distance = robot.beacon()
            robot.log(heading, distance)
            if distance < 15 or distance > 85:
                break
            target = 0
            if heading < -4:
                target = 1
            elif heading > 4:
                target = -1
            if target != side:
                if side == 1:
                    robot.turn_roller(-1)
                elif side == -1:
                    robot.turn_roller(1)
                if target == 1:
                    robot.turn_roller(1)
                elif target == -1:
                    robot.turn_roller(-1)
                side = target
            check, present = robot.beacon()
            if present < 15 or present > 85:
                break
            robot.step()
            steps += 1
        if steps == 16:
            if side == 1:
                robot.turn_roller(-1)
            elif side == -1:
                robot.turn_roller(1)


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
