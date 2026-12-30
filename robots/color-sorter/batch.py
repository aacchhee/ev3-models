from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    FEEDER = "A"
    BELT = "D"
    HOME = 1
    SCANNER = 3

    def fresh_key():
        robot.reset_timer()
        while robot.button() != 0 and robot.timer() < 5:
            robot.wait(0.02)
        if robot.button() != 0:
            robot.stop("exit program")
        robot.reset_timer()
        pressed = 0
        while pressed == 0 and robot.timer() < 30:
            robot.wait(0.02)
            pressed = robot.button()
        return pressed

    # Begin at the first click, arm down, empty chute. Back stops the EV3.
    # Keep the same origin throughout both batches, including after each click.
    if BELT == FEEDER or HOME == SCANNER:
        robot.write("Check ports", 1)
        robot.stop("exit program")
    robot.reset_degrees(BELT)
    robot.reset_degrees(FEEDER)
    for batch in range(2):
        bins = []
        loading = True
        while loading:
            if not robot.pressed(HOME) or abs(robot.degrees(BELT)) > 2 or abs(robot.degrees(FEEDER)) > 2:
                robot.write("Check home", 1)
                robot.stop("exit program")
            robot.clear()
            robot.write("Scan: centre", 1)
            robot.write("Run: right", 2)
            robot.write(len(bins), 3)
            key = fresh_key()
            if key == 2 and len(bins) < 6:
                shade = robot.color(SCANNER)
                robot.wait(0.1)
                if shade < 2 or shade > 5 or robot.color(SCANNER) != shade:
                    robot.clear()
                    robot.write("Reject. Empty.", 1)
                    robot.stop("exit program")
                slot = shade - 1
                robot.clear()
                robot.write("Load for bin", 1)
                robot.write(slot, 2)
                robot.write("Loaded: centre", 3)
                if fresh_key() != 2:
                    robot.stop("exit program")
                bins.append(slot)
            else:
                if key != 3 or len(bins) == 0:
                    robot.stop("exit program")
                loading = False

        robot.clear()
        robot.write("Hands clear", 1)
        robot.wait(2)
        # The first sample loaded is against the stop at the bottom.
        for slot in bins:
            if not robot.pressed(HOME) or abs(robot.degrees(BELT)) > 2 or abs(robot.degrees(FEEDER)) > 2:
                robot.stop("exit program")
            target = 18 + 144 * (slot - 1)
            robot.clear()
            robot.write("Watch bin", 1)
            robot.write(slot, 2)
            robot.motor_to(BELT, target, 15)
            robot.wait(0.2)
            if robot.pressed(HOME) or abs(robot.degrees(BELT) - target) > 2 or abs(robot.degrees(FEEDER)) > 2:
                robot.stop("exit program")
            robot.motor_to(FEEDER, 180, 15)
            robot.wait(0.5)
            if abs(robot.degrees(FEEDER) - 180) > 2 or abs(robot.degrees(BELT) - target) > 2:
                robot.stop("exit program")
            robot.motor_to(FEEDER, 0, 15)
            robot.wait(0.5)
            if abs(robot.degrees(FEEDER)) > 2 or abs(robot.degrees(BELT) - target) > 2:
                robot.stop("exit program")

            # No search beyond zero. Check each 6 mm step, then three 2 mm steps.
            while target > 0:
                if robot.pressed(HOME) or abs(robot.degrees(BELT) - target) > 2:
                    robot.stop("exit program")
                if target > 18:
                    target = target - 18
                else:
                    target = target - 6
                robot.motor_to(BELT, target, 10)
                robot.wait(0.05)
                if abs(robot.degrees(BELT) - target) > 2:
                    robot.stop("exit program")
            if not robot.pressed(HOME):
                robot.stop("exit program")

            # The switch measures home only. Confirm one correct deposit by eye.
            robot.write("One? Centre", 3)
            if fresh_key() != 2:
                robot.stop("exit program")
    robot.clear()
    robot.write("Home", 1)
    robot.wait(2)


if __name__ == "__main__":
    lesson.run()
