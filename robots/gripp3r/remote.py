from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "B"
    RIGHT = "C"
    CLAW = "A"
    TOUCH = 1
    EYES = 4
    SPEED = 25

    # Set a 48 mm gap between the rollers before you start. The touch sensor must be out.
    # Channel 1 drives. A plus speed drives the claw first.
    # Channel 4 moves the claw while you hold a red button. A plus speed closes it.
    robot.wheels(LEFT, RIGHT)
    robot.led("green")
    robot.write("Centre: stop", 1)
    robot.wait_button("center", "released")
    touched = 1
    hold = 0
    while robot.button_is("center", "released"):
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
        if left == 0 and right == 0:
            robot.stop_moving()
            hold = 0
        elif hold == 0:
            robot.start_tank(left, right)
        claw = robot.remote(EYES, 4)
        if claw == 1:
            robot.motor_start_at(CLAW, 10)
        elif claw == 2:
            robot.motor_start_at(CLAW, -10)
        else:
            robot.motor_stop(CLAW)
        # A new press by the load stops the robot and closes the claw a little.
        # The tracks then wait until you let go of the drive buttons.
        if robot.pressed(TOUCH, "pressed"):
            if touched == 0:
                hold = 1
                robot.stop_moving()
                robot.motor_start_at(CLAW, 10)
                robot.wait(0.3)
                robot.motor_stop(CLAW)
            touched = 1
        else:
            touched = 0
        robot.wait(0.05)
    robot.stop_moving()
    robot.motor_stop(CLAW)
    robot.led("off")


if __name__ == "__main__":
    lesson.run()
