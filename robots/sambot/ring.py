from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "B"
    RIGHT = "C"
    LEFT_EYE = 2
    RIGHT_EYE = 4
    robot.wheels(LEFT, RIGHT)

    # Arm from the centre button only. Allow time to take hands away.
    running = 0
    ticks = 0
    while running == 0 and ticks < 25:
        ticks += 1
        if robot.button_is("center"):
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
        left = robot.distance(LEFT_EYE, "mm")
        robot.wait(0.08)
        right = robot.distance(RIGHT_EYE, "mm")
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
        outside = robot.distance(LEFT_EYE, "mm")
        robot.wait(0.08)
        inside = robot.distance(RIGHT_EYE, "mm")
        if outside <= 450 or outside >= 2550 or inside < 100 or inside > 270 or abs(first - inside) > 25:
            robot.drive(degrees=52, speed=15, turn=-200)
            running = 0
        else:
            robot.drive(degrees=104, speed=15, turn=-200)
            robot.wait(0.1)
            opposite = robot.distance(LEFT_EYE, "mm")
            robot.wait(0.08)
            far = robot.distance(RIGHT_EYE, "mm")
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
        left = robot.distance(LEFT_EYE, "mm")
        robot.wait(0.08)
        right = robot.distance(RIGHT_EYE, "mm")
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


if __name__ == "__main__":
    lesson.run()
