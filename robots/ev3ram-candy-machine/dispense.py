from studio import classroom, ClassroomRobot


CRANK = "D"
SWITCH = 1
CHUTE = 4


@classroom
def lesson(robot: ClassroomRobot):
    # Start at the illustrated home position, with an empty coin slot.
    robot.wait_button("center", "pressed")
    robot.reset_degrees(CRANK)
    empty = robot.reflection(CHUTE)
    robot.reset_timer()
    ready = False
    while robot.timer() < 10 and not ready:
        # Press the switch for a dry run or pass a token in front of the lens.
        if robot.pressed(SWITCH) or abs(robot.reflection(CHUTE) - empty) >= 12:
            robot.motor_to(CRANK, 50, 8)
            robot.wait(0.3)
            robot.motor_to(CRANK, 0, 8)
            ready = True
        robot.wait(0.05)


if __name__ == "__main__":
    lesson.run()
