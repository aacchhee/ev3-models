from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "B"
    RIGHT = "C"
    FORK = "A"
    EDGE = 3
    RANGE = 4
    robot.wheels(LEFT, RIGHT)

    # Arm from the centre button only. Allow time to take hands away.
    running = 0
    ticks = 0
    while running == 0 and ticks < 23:
        ticks += 1
        if robot.button_is("center"):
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
        if robot.reflection(EDGE) >= 60:
            running = 2
        else:
            mm = robot.distance(RANGE, "mm")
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
                if robot.reflection(EDGE) >= 60:
                    running = 2
                else:
                    check = robot.distance(RANGE, "mm")
                    if check >= 44 and check <= 51 and abs(mm - check) <= 2:
                        running = 3
                    else:
                        running = 0
    # The last permitted move can still reach the white strip.
    if running == 1:
        robot.wait(0.1)
        if robot.reflection(EDGE) >= 60:
            running = 2
    if running == 3:
        robot.motor(FORK, degrees=8, speed=-10)
        if robot.reflection(EDGE) >= 60:
            robot.motor(FORK, degrees=8, speed=10)
        else:
            robot.motor(FORK, degrees=7, speed=-10)
            robot.wait(0.15)
            robot.motor(FORK, degrees=15, speed=10)
    # Lower before reversing. Three short moves free the tool.
    # Keep checking the floor until all eyes see dark or the limit is hit.
    if running == 2 or running == 3:
        backs = 0
        floor = 100
        while backs < 11 and (backs < 3 or floor >= 40):
            backs += 1
            robot.drive(degrees=29, speed=-12)
            robot.wait(0.1)
            floor = robot.reflection(EDGE)
        if floor >= 40:
            robot.led("red")
            robot.wait(2)


if __name__ == "__main__":
    lesson.run()
