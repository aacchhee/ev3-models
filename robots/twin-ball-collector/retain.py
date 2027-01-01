from studio import classroom, ClassroomRobot


LEFT = "B"
RIGHT = "C"
GATE = "D"


@classroom
def lesson(robot: ClassroomRobot):
    # Check all three port pairs before any command.
    robot.wheels(LEFT, GATE)
    robot.wheels(RIGHT, GATE)
    robot.wheels(LEFT, RIGHT)
    robot.move_brake("brake")
    robot.motor_brake(GATE, "brake")
    robot.motor_brake(LEFT, "brake")
    robot.motor_brake(RIGHT, "brake")
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)
    robot.motor_stop(GATE)
    robot.reset_degrees(GATE)
    robot.reset_degrees(LEFT)
    robot.reset_degrees(RIGHT)
    start_l = 0
    start_r = 0
    ready = True
    closed = False

    # Approach, sweep, carry, test retention, reseat, open and withdraw.
    for phase in range(7):
        if ready:
            # Keep the last accepted positions through prompts and gate moves.
            if abs(robot.degrees(LEFT) - start_l) > 2 or abs(robot.degrees(RIGHT) - start_r) > 2:
                ready = False
            if phase == 0 or phase == 3 or phase == 4 or phase == 5:
                robot.clear()
                if phase == 0:
                    robot.write("Open 120? Two?", 1)
                if phase == 3:
                    robot.write("Two inside?", 1)
                if phase == 4:
                    robot.write("Both held?", 1)
                if phase == 5:
                    robot.write("Both at back?", 1)
                robot.write("Centre to go", 3)
                robot.write("Hold Left to stop", 4)
                robot.led("orange")
                robot.reset_timer()
                fresh = False
                press = False
                while ready and not press and robot.timer() < 20:
                    if robot.button_is("left"):
                        ready = False
                    if robot.button_is("center", "released"):
                        fresh = True
                    elif fresh:
                        press = True
                    robot.wait(0.025)
                while ready and robot.button_is("center") and robot.timer() < 20:
                    if robot.button_is("left"):
                        ready = False
                    robot.wait(0.025)
                if not press or robot.timer() >= 20 or robot.button_is("left"):
                    ready = False
                if abs(robot.degrees(LEFT) - start_l) > 2 or abs(robot.degrees(RIGHT) - start_r) > 2:
                    ready = False
                robot.led("off")
            held = 0
            if closed:
                held = -120
            if abs(robot.degrees(GATE) - held) > 6:
                ready = False

            if ready and (phase == 1 or phase == 5):
                direction = -1
                stop = -120
                if phase == 5:
                    direction = 1
                    stop = 0
                robot.reset_timer()
                total = 0
                anchor = robot.degrees(GATE)
                # Start once and keep turning. A motor can start up to 0.1 s late.
                robot.motor_start_at(GATE, 6 * direction)
                while ready and (stop - robot.degrees(GATE)) * direction > 2 and robot.timer() < 5:
                    if robot.button_is("left") or abs(robot.degrees(LEFT) - start_l) > 2 or abs(robot.degrees(RIGHT) - start_r) > 2:
                        ready = False
                    else:
                        robot.wait(0.025)
                        total = total + 1
                        if total % 16 == 0:
                            if (robot.degrees(GATE) - anchor) * direction < 5:
                                ready = False
                            anchor = robot.degrees(GATE)
                robot.motor_stop(GATE)
                # Poll while the paddles settle.
                robot.reset_timer()
                while ready and robot.timer() < 0.2:
                    if robot.button_is("left") or abs(robot.degrees(LEFT) - start_l) > 2 or abs(robot.degrees(RIGHT) - start_r) > 2:
                        ready = False
                    robot.wait(0.025)
                if abs(robot.degrees(LEFT) - start_l) > 2 or abs(robot.degrees(RIGHT) - start_r) > 2:
                    ready = False
                if abs(robot.degrees(GATE) - stop) > 5 or robot.button_is("left"):
                    ready = False
                closed = phase == 1
            elif ready:
                goal = 94
                direction = 1
                if phase == 2:
                    goal = 108
                if phase == 3:
                    goal = 102
                    direction = -1
                if phase == 4:
                    goal = 140
                if phase == 6:
                    goal = 306
                    direction = -1
                robot.reset_timer()
                count = 0
                last_l = 0
                last_r = 0
                done = False
                while ready and not done and robot.timer() < 11:
                    left = (robot.degrees(LEFT) - start_l) * direction
                    right = (robot.degrees(RIGHT) - start_r) * direction
                    if abs(left - right) > 8 or min(left, right) < -2 or max(left, right) > goal + 8:
                        ready = False
                    if abs(robot.degrees(GATE) - held) > 6 or robot.button_is("left"):
                        ready = False
                    if min(left, right) >= goal - 2:
                        done = True
                    if count % 16 == 15:
                        if left - last_l < 4 or right - last_r < 4:
                            ready = False
                        last_l = left
                        last_r = right
                    if ready and not done:
                        slow = min(8, count + 4)
                        if max(left, right) >= goal - 15:
                            slow = 4
                        a = max(2, min(slow, slow + right - left))
                        b = max(2, min(slow, slow + left - right))
                        robot.motor_start_at(LEFT, a * direction)
                        robot.motor_start_at(RIGHT, b * direction)
                        robot.wait(0.025)
                        count = count + 1
                robot.motor_stop(LEFT)
                robot.motor_stop(RIGHT)
                # The wheels can roll on a little before the brakes hold.
                robot.reset_timer()
                while ready and robot.timer() < 0.1:
                    if robot.button_is("left"):
                        ready = False
                    robot.wait(0.025)
                left = (robot.degrees(LEFT) - start_l) * direction
                right = (robot.degrees(RIGHT) - start_r) * direction
                # Keep these samples. Do not hide drift by resetting the
                # encoder at the next phase boundary.
                robot.reset_timer()
                while ready and robot.timer() < 0.3:
                    settled_l = (robot.degrees(LEFT) - start_l) * direction
                    settled_r = (robot.degrees(RIGHT) - start_r) * direction
                    if abs(settled_l - settled_r) > 8 or abs(settled_l - left) > 2 or abs(settled_r - right) > 2:
                        ready = False
                    if robot.button_is("left") or abs(robot.degrees(GATE) - held) > 6:
                        ready = False
                    robot.wait(0.025)
                if not done or robot.button_is("left") or abs(robot.degrees(GATE) - held) > 6:
                    ready = False
                if ready:
                    settled_l = (robot.degrees(LEFT) - start_l) * direction
                    settled_r = (robot.degrees(RIGHT) - start_r) * direction
                    if abs(settled_l - settled_r) > 8 or abs(settled_l - left) > 2 or abs(settled_r - right) > 2:
                        ready = False
                    if abs(settled_l - goal) > 7 or abs(settled_r - goal) > 7:
                        ready = False
                    start_l = start_l + left * direction
                    start_r = start_r + right * direction

    robot.motor_stop(GATE)
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)
    robot.clear()
    if ready:
        robot.led("orange")
        robot.write("Count two out", 1)
    else:
        robot.led("red")
        robot.write("Check lanes", 1)
    robot.wait(2)


if __name__ == "__main__":
    lesson.run()
