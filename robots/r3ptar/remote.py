from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    DRIVE = "B"
    STEER = "A"
    NECK = "D"
    EYES = 4
    SPEED = 20

    # Set the steering straight and take the locking pin out of the neck before you start.
    # A plus speed on B drives the head first. A plus angle on A turns the head to the right.
    robot.reset_degrees(STEER)
    robot.reset_degrees(NECK)
    robot.led("green")
    robot.write("Centre: stop", 1)
    robot.wait_button("center", "released")
    turn = 0
    blue = 0
    head = 0
    while robot.button_is("center", "released"):
        key = robot.remote(EYES, 1)
        # The red buttons drive.
        if key == 1 or key == 5 or key == 6:
            robot.motor_start_at(DRIVE, SPEED)
        elif key == 2 or key == 7 or key == 8:
            robot.motor_start_at(DRIVE, 0 - SPEED)
        else:
            robot.motor_stop(DRIVE)
        # Each press on a blue button steers one step, at most two steps to each side.
        press = 0
        if key == 3 or key == 5 or key == 7:
            press = 15
        if key == 4 or key == 6 or key == 8:
            press = -15
        if press != blue:
            if press > 0 and turn < 30:
                turn = turn + 15
                robot.motor_to(STEER, turn, 15)
            if press < 0 and turn > -30:
                turn = turn - 15
                robot.motor_to(STEER, turn, 15)
        blue = press
        # The beacon button makes the neck strike once.
        if key == 9 and head == 0:
            robot.motor_to(NECK, 5, 15)
            robot.motor_to(NECK, 0, 15)
        if key == 9:
            head = 1
        else:
            head = 0
        robot.wait(0.05)
    robot.motor_stop(DRIVE)
    robot.motor_to(STEER, 0, 15)
    robot.motor_stop(STEER)
    robot.motor_stop(NECK)
    robot.led("off")


if __name__ == "__main__":
    lesson.run()
