from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "B"
    RIGHT = "C"
    JAWS = "A"
    RECEIVER = 4

    # Claw only. Upper yellow peg 10 degrees left of vertical, viewed from
    # the front. Start empty with channel 1 quiet. Keep fingers clear.
    robot.wheels(LEFT, RIGHT)
    robot.motor_brake(JAWS, "hold")
    robot.reset_degrees(LEFT)
    robot.reset_degrees(RIGHT)
    robot.reset_degrees(JAWS)
    target = 0
    blue = 0
    idle = 0
    robot.write("Centre: stop", 1)
    robot.reset_timer()
    if JAWS != LEFT and JAWS != RIGHT and robot.remote(RECEIVER, 1) == 0:
        robot.led("green")
        ok = 1
        while ok == 1 and robot.timer() < 30 and idle < 50 and robot.button_is("center", "released"):
            key = robot.remote(RECEIVER, 1)
            if abs(robot.degrees(JAWS) - target) > 1 or robot.button_is("center"):
                ok = 0
            elif key == 9 and target == 0:
                # Latch once. Switching the beacon off must not drop the load.
                target = 10
                robot.motor_to(JAWS, target, 8)
                robot.led("orange")
                idle = 0
            elif key == 4 and target == 10:
                # Four deliberate samples of blue down alone open the grip.
                blue += 1
                if blue == 4:
                    idle = 0
                    target = 0
                    robot.motor_to(JAWS, target, 8)
                    robot.led("green")
            elif key == 5 or key == 1 or key == 3 or (key == 8 and target == 0):
                # Each request expires before the next IR read, including on signal loss.
                idle = 0
                left_start = robot.degrees(LEFT)
                right_start = robot.degrees(RIGHT)
                if key == 5:
                    robot.tank(0.15, "seconds", 12, 12)
                elif key == 1:
                    robot.tank(0.15, "seconds", 10, 0)
                elif key == 3:
                    robot.tank(0.15, "seconds", 0, 10)
                else:
                    robot.tank(0.15, "seconds", -12, -12)
                left = robot.degrees(LEFT) - left_start
                right = robot.degrees(RIGHT) - right_start
                # Stop on a stalled track, reversed turn or large mismatch.
                if key == 5 and (left < 2 or right < 2 or abs(left - right) > 5):
                    ok = 0
                if key == 8 and (left > -2 or right > -2 or abs(left - right) > 5):
                    ok = 0
                if key == 1 and (left < 2 or abs(right) > 2):
                    ok = 0
                if key == 3 and (right < 2 or abs(left) > 2):
                    ok = 0
            else:
                idle += 1
            if key != 4:
                blue = 0
            robot.wait(0.1)
    robot.stop_moving()
    robot.motor_stop(JAWS)
    robot.led("off")
    robot.write("Power off. Reset.", 2)


if __name__ == "__main__":
    lesson.run()
