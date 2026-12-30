"""Bounded robot adaptations. One command finishes before the next sensor poll."""

from examples.community import rover_lesson
from models import Ev3rstorm, Explor3r, Gripp3r, R3ptar, Spik3r
from robot import brick_lesson, command


def tracks(robot):
    """Build this lesson for different machines by selecting the class below."""
    previous = 0
    ticks = 0
    while ticks < 10:
        ticks += 1
        key = robot.remote()
        robot.log(key)
        if previous == 9 and key != 9:
            robot.release()
        if key == 9:
            if previous != 9:
                robot.engage()
            else:
                robot.held()
        elif 0 < key and key <= 8:
            # IR codes 1..4 use one track, 5..8 use both tracks.
            speed = (0, 25, -25, 25, -25, 25, 25, 25, -25)[key]
            turn = (0, -100, -100, 100, 100, 0, -200, 200, 0)[key]
            robot.drive(0.2, speed=speed, turn=turn)
        else:
            robot.wait(0.1)
        previous = key
    robot.led("off")


def carry(robot):
    """Ten-sample replay of the Claw controls. Use carry.py for a full run."""
    closed = 0
    blue = 0
    ticks = 0
    while ticks < 10:
        ticks += 1
        if robot.button(2):
            break
        key = robot.remote()
        robot.log(key)
        if key != 4:
            blue = 0
        if key == 9 and closed == 0:
            robot.engage()
            closed = 1
        elif key == 4 and closed == 1:
            blue += 1
            if blue == 4:
                robot.release()
                closed = 0
        elif key == 5:
            robot.drive(0.15, speed=12)
        elif key == 1:
            robot.drive(0.15, speed=10, turn=-100)
        elif key == 3:
            robot.drive(0.15, speed=10, turn=100)
        elif key == 8 and closed == 0:
            robot.drive(0.15, speed=-12)
        robot.wait(0.1)
    robot.led("off")


tracker = rover_lesson("track3r", tracks, max_iterations=10)
claw = rover_lesson("track3r-claw", carry, max_iterations=10)
spinner = rover_lesson("track3r-spinner", tracks, max_iterations=10)
hammer = rover_lesson("track3r-hammer", tracks, max_iterations=10)
ball = rover_lesson("track3r-ball", tracks, max_iterations=10)
droid = rover_lesson("ev3d4", tracks, max_iterations=10)


@brick_lesson(robot=Explor3r, max_iterations=12)
def explore(robot):
    """Slow down near an object. Alternate turn direction on successive impacts."""
    ticks = 0
    turn = 200
    while ticks < 12:
        ticks += 1
        if robot.button(2):
            break
        hit = robot.pressed(1)
        distance = robot.proximity(4)
        robot.log(hit, distance)
        if hit:
            robot.led("red")
            robot.drive(1.5, speed=-20)
            robot.drive(0.4, speed=20, turn=turn)
            turn = -turn
        elif distance > 60:
            robot.led("green")
            robot.drive(0.2, speed=35)
        else:
            robot.led("orange")
            robot.drive(0.2, speed=15)
    robot.led("off")


@brick_lesson(robot=Explor3r, max_iterations=10)
def explorer_remote(robot):
    ticks = 0
    while ticks < 10:
        ticks += 1
        if robot.button(2):
            break
        key = robot.remote(4)
        hit = robot.pressed(1)
        robot.log(key, hit)
        if hit:
            robot.led("red")
            robot.show("Bumper")
            robot.drive(0.5, speed=-20)
        elif 0 < key and key <= 8:
            robot.led("green")
            speed = (0, 25, -25, 25, -25, 25, 25, 25, -25)[key]
            turn = (0, -100, -100, 100, 100, 0, -200, 200, 0)[key]
            robot.drive(0.2, speed=speed, turn=turn)
        else:
            robot.led("off")
            robot.wait(0.1)
    robot.led("off")


@brick_lesson(robot=Gripp3r, max_iterations=10)
def gripper(robot):
    """Start at the 48 mm gap. Command one short stroke per change of state."""
    ticks = 0
    previous = 1
    closed = 0
    while ticks < 10:
        ticks += 1
        key, ch2, ch3, claw = robot.remote_channels(4)
        hit = robot.pressed(1)
        robot.log(key, claw, hit)
        if claw == 2:
            if closed:
                robot.open_claw()
                closed = 0
            else:
                robot.wait(0.1)
        elif claw == 1 or (hit and not previous):
            if not closed:
                robot.close_claw()
                closed = 1
            else:
                robot.wait(0.1)
        elif 0 < key and key <= 8:
            speed = (0, 25, -25, 25, -25, 25, 25, 25, -25)[key]
            turn = (0, -100, -100, 100, 100, 0, -200, 200, 0)[key]
            robot.drive(0.2, speed=speed, turn=turn)
        else:
            robot.wait(0.1)
        previous = hit


@brick_lesson(robot=Ev3rstorm, max_iterations=10)
def storm(robot):
    """Channel 2 selects the direction of the attachment. Touch ends the lesson."""
    robot.show("   (o)   (o)   ")
    ticks = 0
    previous = 0
    while ticks < 10:
        ticks += 1
        if robot.pressed(1):
            break
        key, tool, ch3, ch4 = robot.remote_channels(4)
        robot.log(key, tool)
        if tool != previous and (tool == 1 or tool == 3):
            robot.cycle_tool(-1)
        elif tool != previous and (tool == 2 or tool == 4):
            robot.cycle_tool(1)
        elif 0 < key and key <= 8:
            speed = (0, 25, -25, 25, -25, 25, 25, 25, -25)[key]
            turn = (0, -100, -100, 100, 100, 0, -200, 200, 0)[key]
            if speed > 0:
                robot.led("green")
            else:
                robot.led("red")
            robot.drive(0.2, speed=speed, turn=turn)
        else:
            robot.led("off")
            robot.wait(0.1)
        previous = tool
    robot.led("off")


def dinosaur(robot):
    """Walk with the remote. Press the beacon button to open the jaw, press it again to close it."""
    ticks = 0
    speed = 20
    previous = 0
    while ticks < 10:
        ticks += 1
        key = robot.remote(4)
        robot.log(key, speed)
        if previous == 9 and key != 9:
            robot.close_jaw()
        if key == 9 and previous != 9:
            robot.open_jaw()
            robot.show("Roar!")
        elif key == 5:
            robot.drive(0.2, speed=speed)
        elif key == 8:
            robot.drive(0.2, speed=-speed)
        elif key == 1 or key == 3:
            turn = (0, -200, 0, 200)[key]
            robot.drive(0.2, speed=speed, turn=turn)
        elif key == 4:
            robot.show("Check leg switch")
            if robot.pressed(1):
                robot.show("Leg index")
        else:
            robot.wait(0.1)
        previous = key
    if previous == 9:
        robot.close_jaw()


dinosaur = rover_lesson("dinor3x", dinosaur, max_iterations=10)


@brick_lesson(robot=R3ptar, max_iterations=8)
def snake(robot):
    """Centre the steering before each run. One IR sensor alternates proximity and remote modes."""
    ticks = 0
    near = 0
    # Count signed 15° motor steps from straight. Two steps turn the front about 18°.
    steering_steps = 0
    while ticks < 8:
        ticks += 1
        distance = robot.proximity(4)
        key = robot.remote(4)
        robot.log(distance, key)
        if distance < 30:
            if not near:
                robot.show("Strike")
                robot.strike()
            near = 1
        else:
            near = 0
            if key == 1 or key == 5 or key == 6:
                robot.slither(20)
            elif key == 2 or key == 7 or key == 8:
                robot.slither(-20)
            if key == 3 or key == 5 or key == 7:
                if steering_steps < 2:
                    robot.steer(15)
                    steering_steps += 1
            elif key == 4 or key == 6 or key == 8:
                if steering_steps > -2:
                    robot.steer(-15)
                    steering_steps -= 1
        robot.wait(0.1)


@brick_lesson(robot=Spik3r, max_iterations=3)
def scorpion(robot):
    """Confirm both start marks with Right. Accept up to three fresh requests."""
    robot.index_scorpion()
    ticks = 0
    while ticks < 3:
        ticks += 1
        robot.await_request()
        hit = robot.pressed()
        key = robot.remote()
        robot.log(hit, key)
        if robot.button(2):
            break
        if hit and key == 0:
            robot.snap()
        elif not hit and key == 9:
            robot.tail()
        elif not hit and (key == 1 or key == 2):
            robot.follow_red()
        robot.wait(0.1)
