from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "B"
    RIGHT = "C"
    ARM = "A"
    STOP = 1
    EYES = 4
    SPEED = 25

    # Channel 1 drives. The red buttons move the left track, the blue ones the right track.
    # The screen is on the front. The upper buttons and a plus speed drive forwards.
    # Channel 2 turns the tool on the arm while the robot stands still. Three motor turns are one shot with the launcher.
    # Point it away from people and animals.
    # Hold the touch sensor until the tool stops to end the program.
    robot.wheels(LEFT, RIGHT)
    robot.led("off")
    before = 0
    while robot.pressed(STOP, "released"):
        key = robot.remote(EYES, 1)
        left = 0
        right = 0
        if key == 1 or key == 5 or key == 6:
            left = SPEED
        if key == 2 or key == 7 or key == 8:
            left = 0 - SPEED
        if key == 3 or key == 5 or key == 7:
            right = SPEED
        if key == 4 or key == 6 or key == 8:
            right = 0 - SPEED
        if left + right > 0:
            robot.led("green")
        elif left + right < 0:
            robot.led("red")
        else:
            robot.led("off")
        tool = robot.remote(EYES, 2)
        if left == 0 and right == 0:
            robot.stop_moving()
            if before == 0:
                if tool == 1 or tool == 3:
                    robot.motor_at(ARM, 3, "rotations", -25)
                elif tool == 2 or tool == 4:
                    robot.motor_at(ARM, 3, "rotations", 25)
        else:
            robot.start_tank(left, right)
        before = tool
        robot.wait(0.05)
    robot.stop_moving()
    robot.motor_stop(ARM)
    robot.led("off")


if __name__ == "__main__":
    lesson.run()
