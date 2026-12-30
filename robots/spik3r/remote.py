from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEGS = "B"
    CLAWS = "A"
    TAIL = "D"
    EYES = 4
    SPEED = 30

    # Open the claws and pull the tail back before you start. Keep the launcher empty for the first try.
    # A plus speed on B walks toward the claws. At a minus speed the off-centre wheel lifts the left
    # side and the robot turns to the right. Use channel 1 of the remote.
    robot.led("green")
    robot.write("Centre: stop", 1)
    robot.wait_button("center", "released")
    before = 0
    while robot.button_is("center", "released"):
        key = robot.remote(EYES, 1)
        if key == 1:
            robot.motor_start_at(LEGS, SPEED)
        elif key == 2:
            robot.motor_start_at(LEGS, 0 - SPEED)
        else:
            robot.motor_stop(LEGS)
        # The upper blue button snaps the claws shut and opens them again.
        if key == 3 and before != 3:
            robot.motor_start_at(CLAWS, 25)
            robot.wait(0.6)
            robot.motor_start_at(CLAWS, -25)
            robot.wait(0.6)
            robot.motor_stop(CLAWS)
        # The beacon button swings the tail. Aim away from people and animals.
        if key == 9 and before != 9:
            robot.led("red")
            robot.motor_start_at(TAIL, -20)
            robot.wait(1.1)
            robot.motor_start_at(TAIL, 20)
            robot.wait(1.1)
            robot.motor_stop(TAIL)
            robot.led("green")
        before = key
        robot.wait(0.05)
    robot.motor_stop(LEGS)
    robot.motor_stop(CLAWS)
    robot.motor_stop(TAIL)
    robot.led("off")


if __name__ == "__main__":
    lesson.run()
