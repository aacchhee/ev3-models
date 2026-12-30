from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "C"
    RIGHT = "B"
    STOP = 1
    EYES = 4
    SPEED = 25

    # Channel 1 drives. The red buttons move the left wheel, the blue ones the right wheel.
    # The display is on the front. A minus speed drives that way.
    # The top button turns the light orange until you press it again. The head stays still.
    robot.wheels(LEFT, RIGHT)
    robot.led("off")
    while robot.pressed(STOP, "released"):
        key = robot.remote(EYES, 1)
        left = 0
        right = 0
        if key == 1 or key == 5 or key == 6:
            left = 0 - SPEED
        if key == 2 or key == 7 or key == 8:
            left = SPEED
        if key == 3 or key == 5 or key == 7:
            right = 0 - SPEED
        if key == 4 or key == 6 or key == 8:
            right = SPEED
        if key == 9:
            robot.led("orange")
        elif left + right < 0:
            robot.led("green")
        elif left + right > 0:
            robot.led("red")
        else:
            robot.led("off")
        if left == 0 and right == 0:
            robot.stop_moving()
        else:
            robot.start_tank(left, right)
        robot.wait(0.05)
    robot.stop_moving()
    robot.led("off")


if __name__ == "__main__":
    lesson.run()
