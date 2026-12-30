from studio import classroom, ClassroomRobot


FINGER = "A"
JAW = "B"
TAIL = "C"


@classroom
def lesson(robot: ClassroomRobot):
    # Start empty, tail upright, finger level and jaw near the post.
    ready = True

    # Approach gently. A missing stop cancels the rest of the run.
    if ready:
        robot.reset_degrees(FINGER)
        robot.reset_timer()
        still = 0
        robot.motor_start_at(FINGER, 4)
        while still < 2 and abs(robot.degrees(FINGER)) < 43 and robot.timer() < 1.45:
            before = robot.degrees(FINGER)
            robot.wait(0.08)
            if abs(robot.degrees(FINGER) - before) < 1:
                still = still + 1
            else:
                still = 0
        robot.motor_stop(FINGER)
        ready = still == 2
        robot.reset_degrees(FINGER)

    if ready and robot.degrees(FINGER) > -19:
        robot.reset_timer()
        robot.motor_start_at(FINGER, -5)
        while robot.degrees(FINGER) > -19 and robot.timer() < 0.54:
            robot.wait(0.01)
        robot.motor_stop(FINGER)
        ready = abs(robot.degrees(FINGER) - -19) <= 3

    # Approach gently. A missing stop cancels the rest of the run.
    if ready:
        robot.reset_degrees(JAW)
        robot.reset_timer()
        still = 0
        robot.motor_start_at(JAW, -4)
        while still < 2 and abs(robot.degrees(JAW)) < 40 and robot.timer() < 1.5:
            before = robot.degrees(JAW)
            robot.wait(0.08)
            if abs(robot.degrees(JAW) - before) < 1:
                still = still + 1
            else:
                still = 0
        robot.motor_stop(JAW)
        ready = still == 2
        robot.reset_degrees(JAW)

    if ready and robot.degrees(JAW) < 28:
        robot.reset_timer()
        robot.motor_start_at(JAW, 5)
        while robot.degrees(JAW) < 28 and robot.timer() < 0.78:
            robot.wait(0.01)
        robot.motor_stop(JAW)
        ready = abs(robot.degrees(JAW) - 28) <= 3

    # Approach gently. A missing stop cancels the rest of the run.
    if ready:
        robot.reset_degrees(TAIL)
        robot.reset_timer()
        still = 0
        robot.motor_start_at(TAIL, -4)
        while still < 2 and abs(robot.degrees(TAIL)) < 68 and robot.timer() < 2.1:
            before = robot.degrees(TAIL)
            robot.wait(0.08)
            if abs(robot.degrees(TAIL) - before) < 1:
                still = still + 1
            else:
                still = 0
        robot.motor_stop(TAIL)
        ready = still == 2
        robot.reset_degrees(TAIL)

    if ready and robot.degrees(TAIL) < 27:
        robot.reset_timer()
        robot.motor_start_at(TAIL, 5)
        while robot.degrees(TAIL) < 27 and robot.timer() < 0.75:
            robot.wait(0.01)
        robot.motor_stop(TAIL)
        ready = abs(robot.degrees(TAIL) - 27) <= 3
    robot.motor_stop(FINGER)
    robot.motor_stop(JAW)
    robot.motor_stop(TAIL)


if __name__ == "__main__":
    lesson.run()
