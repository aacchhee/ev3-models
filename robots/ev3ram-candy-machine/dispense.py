from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    CRANK = "D"
    SWITCH = 1
    CHUTE = 4

    # Step 170, power off first. Set both gaps to 3 mm. Test empty before loading.
    if SWITCH == CHUTE:
        robot.stop("exit program")
    robot.write("Center: test or 1")
    robot.write("Up: 2   Right: 3", 2)
    robot.reset_timer()
    left = 0
    while robot.timer() < 10 and left == 0:
        if robot.button_is("center"):
            left = 1
        elif robot.button_is("up"):
            left = 2
        elif robot.button_is("right"):
            left = 3
        robot.wait(0.02)

    robot.reset_degrees(CRANK)
    empty = robot.reflection(CHUTE)
    while left > 0:
        # Require a quiet slot and a fresh press, even after a confirmed exit.
        robot.clear()
        robot.write("Release switch")
        robot.led("orange")
        robot.reset_timer()
        released = 0
        pressed = 0
        while robot.timer() < 10 and pressed < 6:
            if abs(robot.reflection(CHUTE) - empty) >= 12 or robot.button() != 0:
                if released == 6:
                    robot.led("orange")
                    robot.write("Release switch")
                released = 0
                pressed = 0
            elif not robot.pressed(SWITCH):
                pressed = 0
                if released < 6:
                    released += 1
                    if released == 6:
                        robot.led("green")
                        robot.write("Press switch")
            elif released == 6:
                pressed += 1
            else:
                released = 0
            robot.wait(0.02)

        if pressed < 6 or robot.timer() >= 10:
            break
        if abs(robot.degrees(CRANK)) > 1:
            break
        robot.led("orange")
        robot.write("Hands clear")
        robot.motor_to(CRANK, 50, 8)
        robot.wait(0.3)
        if abs(robot.degrees(CRANK) - 50) > 1:
            break
        robot.motor_to(CRANK, 0, 6)
        robot.wait(0.3)
        if abs(robot.degrees(CRANK)) > 1:
            break
        left -= 1

        # Only the player can see an exit. Do not feed again on a held input.
        robot.clear()
        robot.write("Check tray and gate")
        if left > 0:
            robot.write("One out? Center", 2)
            robot.reset_timer()
            clear = False
            confirmed = False
            while robot.timer() < 10 and not confirmed:
                if robot.pressed(SWITCH):
                    clear = False
                elif robot.button() == 0:
                    clear = True
                elif clear and robot.button_is("center"):
                    confirmed = True
                robot.wait(0.05)
            if not confirmed:
                break

    robot.motor_stop(CRANK)
    if left > 0:
        robot.led("red")
        robot.clear()
        robot.write("Stop. Power off")
        robot.write("Check home and load", 2)
    robot.wait(1)


if __name__ == "__main__":
    lesson.run()
