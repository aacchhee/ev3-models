from studio import classroom, ClassroomRobot


JAW = "A"
ARM = "D"


@classroom
def lesson(robot: ClassroomRobot):
    # The paired port declaration rejects duplicate motor assignments.
    robot.wheels(JAW, ARM)
    # No motion commands. Support the arm throughout the comparison.
    robot.motor_stop(ARM)
    robot.motor_stop(JAW)
    robot.clear()
    robot.write("Hold arm level", 1)
    robot.write("Both wheels", 2)
    robot.write("Left if heavy", 3)
    robot.write("Right if light", 4)
    robot.reset_timer()
    while robot.button_is("left", "released") and robot.button_is("right", "released") and robot.timer() < 25:
        robot.wait(0.1)
    first = robot.button_is("left", "pressed")
    ready = first or robot.button_is("right", "pressed")
    if ready:
        robot.clear()
        robot.write("Hold the arm", 1)
        robot.write("One wheel off", 2)
        robot.write("Wait 3 seconds", 3)
        robot.wait(3)
        robot.reset_timer()
        while (robot.button_is("left") or robot.button_is("right")) and robot.timer() < 20:
            robot.wait(0.05)
        released = robot.button_is("left", "released") and robot.button_is("right", "released")
        robot.clear()
        robot.write("Left if heavy", 1)
        robot.write("Right if light", 2)
        robot.reset_timer()
        while released and robot.button_is("left", "released") and robot.button_is("right", "released") and robot.timer() < 45:
            robot.wait(0.1)
        second = released and robot.button_is("left", "pressed")
        robot.clear()
        if not released:
            robot.write("Release keys", 1)
        elif second and not first:
            robot.write("Heavier now", 1)
        elif robot.button_is("right", "pressed") and first:
            robot.write("Lighter now", 1)
        elif second or robot.button_is("right", "pressed"):
            robot.write("Feels the same", 1)
        else:
            robot.write("Time up", 1)
    robot.write("Refit wheel", 4)
    robot.wait(4)
    robot.motor_stop(JAW)
    robot.motor_stop(ARM)


if __name__ == "__main__":
    lesson.run()
