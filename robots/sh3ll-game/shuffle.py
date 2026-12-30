from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LIFT = "A"
    LEFT = "B"
    RIGHT = "C"

    # Face the screen. Start with the claw down and open and the bars parallel.
    # Each choice needs a fresh button press. Back stops the program at any time.
    if LEFT == RIGHT or LIFT == LEFT or LIFT == RIGHT:
        robot.stop("exit program")
    robot.reset_degrees(LIFT)
    robot.reset_degrees(LEFT)
    robot.reset_degrees(RIGHT)
    robot.write("Hide L / M / R", 1)
    robot.reset_timer()
    while robot.button() != 0 and robot.timer() < 10:
        robot.wait(0.05)
    hidden = 0
    while hidden == 0 and robot.timer() < 10:
        hidden = robot.button()
        robot.wait(0.05)
    if hidden < 1 or hidden > 3:
        robot.stop("exit program")
    robot.clear()
    robot.write("Hands clear!", 1)
    robot.wait(1)
    predicted = hidden
    guess = 0
    left = 0
    right = 0
    turn = 0
    while turn < 3:
        # Shuffle B, C. Only after the guess, bring an outside cup to A.
        if turn == 0 or (turn == 2 and predicted == 1):
            left += 180
            robot.motor_to(LEFT, left + 57, 8)
            robot.wait(0.2)
            if abs(robot.degrees(LEFT) - left - 57) > 2:
                robot.stop("exit program")
            robot.motor_to(LEFT, left, 8)
            if predicted < 3:
                predicted = 3 - predicted
        elif turn == 1 or predicted == 3:
            right += 180
            robot.motor_to(RIGHT, right + 57, 8)
            robot.wait(0.2)
            if abs(robot.degrees(RIGHT) - right - 57) > 2:
                robot.stop("exit program")
            robot.motor_to(RIGHT, right, 8)
            if predicted > 1:
                predicted = 5 - predicted
        robot.wait(0.25)
        if abs(robot.degrees(LEFT) - left) > 2 or abs(robot.degrees(RIGHT) - right) > 2:
            robot.stop("exit program")
        robot.clear()
        robot.write("Cups on marks?", 1)
        robot.write("Up yes / Down no", 2)
        if turn == 1:
            answer = predicted
            robot.write("Guess L / M / R", 2)
        robot.reset_timer()
        while robot.button() != 0 and robot.timer() < 10:
            robot.wait(0.05)
        key = 0
        while key == 0 and robot.timer() < 10:
            key = robot.button()
            robot.wait(0.05)
        if turn == 1:
            if key < 1 or key > 3:
                robot.stop("exit program")
            guess = key
        elif key != 4:
            robot.stop("exit program")
        robot.clear()
        robot.write("Hands clear!", 1)
        if abs(robot.degrees(LEFT) - left) > 2 or abs(robot.degrees(RIGHT) - right) > 2:
            robot.stop("exit program")
        turn += 1
    if predicted != 2 or abs(robot.degrees(LIFT)) > 2:
        robot.stop("exit program")
    robot.motor_to(LIFT, 133, 7)
    robot.wait(0.25)
    if abs(robot.degrees(LIFT) - 133) > 3:
        robot.stop("exit program")
    # The encoders cannot see the token. Only the referee can confirm a reveal.
    robot.clear()
    robot.write("See token?", 1)
    robot.write("Up yes / Down no", 2)
    robot.reset_timer()
    while robot.button() != 0 and robot.timer() < 5:
        robot.wait(0.05)
    seen = 0
    while seen == 0 and robot.timer() < 5:
        seen = robot.button()
        robot.wait(0.05)
    if abs(robot.degrees(LIFT) - 133) > 3:
        robot.stop("exit program")
    robot.motor_to(LIFT, 0, 7)
    robot.wait(0.25)
    robot.motor_stop(LIFT)
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)
    robot.clear()
    if abs(robot.degrees(LIFT)) > 3 or seen != 4:
        robot.write("No result", 1)
    elif guess == answer:
        robot.write("Correct", 1)
    else:
        robot.write("Miss", 1)
    robot.write("Power off. Reset.", 2)
    robot.wait(3)


if __name__ == "__main__":
    lesson.run()
