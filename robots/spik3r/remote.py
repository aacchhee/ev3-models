from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEGS = "B"
    CLAWS = "A"
    TAIL = "D"
    EYES = 4

    # Power off first. Empty launcher, cam pins level, red tip joint ABOVE the tail hub.
    # After checking both marks, press and release Right with the remote idle.
    if LEGS == CLAWS or LEGS == TAIL or CLAWS == TAIL:
        robot.write("Check motors", 1)
        robot.stop("exit program")
    robot.led("orange")
    robot.write("Empty? Marks? Right", 1)
    robot.write("Centre: stop", 2)
    robot.reset_timer()
    ready = 0
    neutral = 0
    locked = False
    drive = 0
    action = 0
    safe = 1
    while safe == 1 and robot.button_is("center", "released") and robot.timer() < 120:
        if ready < 3:
            if robot.remote(EYES, 1) != 0:
                ready = 0
            elif ready == 0 and robot.button_is("right", "released"):
                ready = 1
            elif ready == 1 and robot.button_is("right", "pressed"):
                ready = 2
            elif ready == 2 and robot.button_is("right", "released"):
                robot.reset_degrees(CLAWS)
                robot.reset_degrees(TAIL)
                robot.reset_degrees(LEGS)
                robot.write("Remote 1 ready", 1)
                robot.led("green")
                ready = 3
        elif action == 0:
            if abs(robot.degrees(CLAWS)) > 5 or abs(robot.degrees(TAIL)) > 5:
                safe = 0
            else:
                key = robot.remote(EYES, 1)
                if key == 0:
                    drive = 0
                    neutral = neutral + 1
                elif key == 4:
                    # Loss of IR also reads as zero. Only a deliberate blue-down
                    # request can permit another movement after a stop.
                    drive = 0
                    neutral = 0
                    locked = False
                elif drive == key or (not locked and neutral >= 5):
                    neutral = 0
                    locked = True
                    if key == 1 or key == 2:
                        if drive == 0:
                            drive = key
                            started = robot.timer()
                        if robot.timer() - started >= 5:
                            drive = 0
                        else:
                            # B can never run beyond one short slice on lost IR.
                            sign = 1
                            if key == 2:
                                sign = -1
                            leg = robot.degrees(LEGS)
                            robot.motor_at(LEGS, 0.06, "seconds", sign * 30)
                            if sign * (robot.degrees(LEGS) - leg) < 1:
                                safe = 0
                    elif key == 3 or key == 9:
                        action = key
                        direction = 1
                        goal = 102
                        if action == 9:
                            goal = 80
                        phase = 1
                        robot.led("orange")
                else:
                    drive = 0
                    neutral = 0
        else:
            # One outward stroke and one return to the SAME zero. No IR reads
            # during a stroke. The centre key remains live even while settling.
            position = robot.degrees(CLAWS)
            idle = robot.degrees(TAIL)
            if action == 9:
                position = idle
                idle = robot.degrees(CLAWS)
            if abs(idle) > 5 or position < -5 or position > 110:
                safe = 0
            elif phase == 1:
                started = robot.timer()
                progress = started
                last = position
                if action == 3:
                    robot.motor_power(CLAWS, direction * 15)
                else:
                    robot.motor_start_at(TAIL, direction * 10)
                phase = 2
            elif phase == 2:
                if direction * (goal - position) <= 2:
                    robot.motor_stop(CLAWS)
                    robot.motor_stop(TAIL)
                    phase = 3
                    stopped = robot.timer()
                elif direction * (position - last) < -2 or robot.timer() - started > 2:
                    safe = 0
                elif direction * (position - last) >= 2:
                    progress = robot.timer()
                    last = position
                elif robot.timer() - progress > 0.16:
                    safe = 0
            elif robot.timer() - stopped >= 0.25:
                if abs(goal - position) > 5:
                    safe = 0
                elif direction == 1:
                    direction = -1
                    goal = 0
                    phase = 1
                else:
                    action = 0
                    robot.led("green")
        robot.wait(0.01)
    robot.motor_stop(LEGS)
    robot.motor_stop(CLAWS)
    robot.motor_stop(TAIL)
    robot.led("off")
    robot.write("Off. Reset marks.", 1)


if __name__ == "__main__":
    lesson.run()
