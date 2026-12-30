from studio import classroom, ClassroomRobot


ARM = "A"
SWITCH = 1


@classroom
def lesson(robot: ClassroomRobot):
    # Park the arm clear of the switch before starting.
    robot.motor_stop(ARM)
    robot.wait_button("center", "pressed")
    robot.wait_button("center", "released")
    robot.reset_degrees(ARM)
    robot.reset_timer()
    safe = True
    mood = 0
    ready = False
    cycles = 0
    while safe and cycles < 8 and robot.timer() < 50:
        if robot.button_is("center"):
            safe = False
        elif not robot.pressed(SWITCH):
            ready = True
        elif ready:
            robot.wait(0.035)
            if robot.pressed(SWITCH):
                strength = 22
                reach = 88
                goal = reach
                start = robot.timer()
                here = robot.degrees(ARM)
                previous = here
                sample = start
                sign = 1
                if goal < here:
                    sign = -1
                while safe and (goal - here) * sign > 3:
                    now = robot.timer()
                    if now - start >= 1.55 or here < -11 or here > 91 or robot.button_is("center"):
                        safe = False
                    elif now - sample >= 0.24:
                        if (here - previous) * sign < 3:
                            safe = False
                        sample = now
                        previous = here
                    if safe:
                        robot.motor_power(ARM, sign * strength)
                        robot.wait(0.012)
                        here = robot.degrees(ARM)
                robot.motor_stop(ARM)
                robot.wait(0.09)
                if abs(robot.degrees(ARM) - goal) > 10:
                    safe = False
                if safe:
                    # The arm may have rolled on to 98 degrees after braking.
                    goal = 0
                    start = robot.timer()
                    here = robot.degrees(ARM)
                    previous = here
                    sample = start
                    sign = 1
                    if goal < here:
                        sign = -1
                    while safe and (goal - here) * sign > 3:
                        now = robot.timer()
                        if now - start >= 1.5 or here < -11 or here > 99 or robot.button_is("center"):
                            safe = False
                        elif now - sample >= 0.24:
                            if (here - previous) * sign < 3:
                                safe = False
                            sample = now
                            previous = here
                        if safe:
                            robot.motor_power(ARM, sign * 20)
                            robot.wait(0.012)
                            here = robot.degrees(ARM)
                    robot.motor_stop(ARM)
                    robot.wait(0.09)
                    if abs(robot.degrees(ARM) - goal) > 10:
                        safe = False
                ready = False
                cycles = cycles + 1
        robot.wait(0.03)
    robot.motor_stop(ARM)


if __name__ == "__main__":
    lesson.run()
