from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "B"
    RIGHT = "C"
    SWITCH = 1
    FLOOR = 3
    RANGE = 4
    robot.wheels(LEFT, RIGHT)
    robot.write("Tap bumper", 1)
    ticks = 0
    active = 0
    while active == 0 and ticks < 60:
        ticks += 1
        if robot.pressed(SWITCH):
            active = 1
        robot.wait(0.08)
    arrived = 0
    if active == 1:
        robot.wait(0.4)
        start = robot.distance(RANGE, "mm")
        if start >= 220 and start <= 390 and not robot.pressed(SWITCH):
            last = start
            mark = start
            slow = 0
            lost = 0
            hops = 0
            while active == 1 and hops < 30:
                hops += 1
                mm = robot.distance(RANGE, "mm")
                light = robot.reflection(FLOOR)
                # Four moves must bring the flag at least 5 mm closer.
                if mm <= mark - 5:
                    mark = mm
                    slow = 0
                if slow >= 4 or mm < 120 or mm > last + 18 or mm < last - 35:
                    active = 0
                else:
                    if light < 22 or light > 68:
                        lost += 1
                    else:
                        lost = 0
                    if lost >= 4:
                        active = 0
                    elif mm <= 180:
                        active = 0
                        robot.wait(0.18)
                        rest = robot.distance(RANGE, "mm")
                        edge = robot.reflection(FLOOR)
                        if edge >= 22 and edge <= 68 and rest >= mm - 8 and rest <= mm + 8 and start - rest >= 35:
                            arrived = rest
                    else:
                        last = mm
                        slow = slow + 1
                        if light < 35:
                            robot.drive(seconds=0.20, speed=14, turn=40)
                        elif light > 55:
                            robot.drive(seconds=0.20, speed=14, turn=-40)
                        else:
                            robot.drive(seconds=0.20, speed=14)
    votes = 0
    if arrived > 0:
        robot.write("Lift flag", 2)
        tries = 0
        while tries < 30 and votes < 3:
            tries += 1
            robot.wait(0.1)
            gap = robot.distance(RANGE, "mm") - arrived
            if gap < -12 or gap > 75:
                tries = 30
            elif gap >= 45:
                votes += 1
            else:
                votes = 0
    if votes == 3:
        robot.write("Pass baton", 3)
        robot.led("green")
    else:
        robot.write("No handoff", 3)
        robot.led("red")
    robot.wait(3)
